"""Domínio, fama e governo (SM §24-A, §28, §30, §30-B, §30-C).

Ferramentas de DECISÃO, não de narrativa: o engine faz a conta (saldo da
estação, PIB de domínio, piso de população, régua entre tronos) com os
números de ``rules/domain.json``; o GM narra o que a conta significa. A
ficha vive em ``world/domains/<id>.json``; a fama, em ``world/fame.json``.
"""

from __future__ import annotations

import re

from . import rules as R
from .campaign import Campaign
from .errors import EngineError

COPPER_PER_GOLD = 2000  # SM §24: 1 Ouro = 20 pratas = ~2.000 cobres


def fund_after(f: dict, frac: float = 1.0) -> int:
    """Saldo do fundo de uma instituição depois do fechamento, antes do garantidor (rules/domain.json#institutions); o fluxo
    vem na fração do período (rules/calendar.json#world_pace)."""
    return int(f.get("saldo_copper", 0)) + round(int(f.get("entrada_estacao_copper", 0)) * frac) \
        - sum(round(int(s.get("copper_estacao", 0)) * frac) for s in f.get("saidas") or [] if isinstance(s, dict))


def season_charges(d: dict, frac: float = 1.0) -> dict:
    """O que o fechamento cobra além da despesa declarada. O relatório e o fechamento fazem a mesma conta (piloto j3, T000011:
    o `domain` dava 149 Ouros de sobra, sem os juros de Shirone, e o fechamento daria 89). O fluxo (juros, tributo, mesada,
    custo de instituição) vem na fração do período; o projeto cobra a parcela inteira por fechamento (rules/calendar.json#world_pace)."""
    insts = [i for i in d.get("instituicoes", []) or [] if isinstance(i, dict)]
    funds = [i["fundo"] for i in insts if isinstance(i.get("fundo"), dict) and i["fundo"].get("garantidor") == "tesouro"]
    return {"juros": sum(round(int(x.get("principal_copper", 0)) * float(x.get("juros_estacao", 0)) * frac) for x in d.get("divida", []) or []),
            "tributo": round(int(d.get("renda_estacao", 0)) * float(d.get("tributo", 0) or 0) * frac),
            "projetos": sum(int(p.get("custo_estacao_copper", 0)) for p in d.get("projetos", []) or []
                            if int(p.get("estacoes_restantes", 0)) > 0 and p.get("status", "andamento") == "andamento"),
            "mesadas": sum(round(m["copper"] * frac) for m in d.get("mesadas", []) or []
                           if isinstance(m, dict) and isinstance(m.get("copper"), int) and m["copper"] > 0),
            "instituicoes": sum(round(int(i.get("custo_estacao_copper", 0)) * frac) for i in insts),
            "garantia": sum(max(0, -fund_after(f, frac)) for f in funds)}  # o rombo do fundo sai do tesouro que o garante


def close_period(c: Campaign) -> dict:
    """O fechamento do domínio no ritmo do mundo: dias, nome e a fração da estação (rules/calendar.json#world_pace)."""
    pace = R.world_pace(c.universe, c.meta.get("config"))
    days = int(pace["close_days"])
    return {"days": days, "name": pace["close_name"], "frac": days / int(c.universe.calendar()["days_per_season"])}


def place_gdp_copper(c: Campaign, lid: str, band: str) -> int:
    """PIB anual de uma praça, em cobres: população × o meio da faixa per capita (rules/domain.json#gdp; a prosperidade do
    lugar, se gravada, senão a do domínio)."""
    loc = c.location(lid) or {}
    per = c.universe.rules("domain")["gdp"]["per_capita_gold_per_year"]
    lo, hi = per.get(loc.get("prosperidade") or band) or per["mediano"]
    return round(int(loc.get("population") or 0) * (lo + hi) / 2 * COPPER_PER_GOLD)


def investment_income(c: Campaign, d: dict, days: int) -> list[dict]:
    """O que cada investimento rende em `days` dias (rules/domain.json#investment). Comum: o retorno do mundo sobre o capital,
    até o teto anti-inflação do domínio. Inovação: mín(capital × giro, procura das praças) × margem, sem
    faixa: o teto é a praça (decisão do autor, 2026-11-13: o primeiro banco do mundo enriquece)."""
    rules = c.universe.rules("domain")
    inv = rules["investment"]
    band = d.get("prosperidade", "mediano")
    lo_hi = rules["gdp"]["per_capita_gold_per_year"].get(band, [0, 0])
    ceiling = round(int(d.get("populacao", 0)) * lo_hi[1] * rules["gdp"]["tax_share"][1] * 1.5 * COPPER_PER_GOLD / 4)
    room = max(0, ceiling - int(d.get("renda_estacao", 0))) * 4 / 360 * days  # o que o teto ainda deixa à melhoria comum
    out = []
    for x in d.get("investimentos") or []:
        if not isinstance(x, dict):
            continue
        cap = int(x.get("capital_copper", 0) or 0)
        if x.get("tipo") == "comum":
            got = min(cap * float(inv["comum"]["return_per_year"]) * days / 360, room)
            room -= got
            out.append({"id": x.get("id"), "nome": x.get("nome"), "copper": round(got)})
            continue
        nat = (inv["inovacao"]["natures"] or {}).get(x.get("natureza")) or {}
        demand = sum(place_gdp_copper(c, lid, band) for lid in x.get("pracas") or []) * float(nat.get("share", 0))
        volume = min(cap * float(nat.get("turns", 1)), demand)
        out.append({"id": x.get("id"), "nome": x.get("nome"), "copper": round(volume * float(x.get("margem", 0) or 0) * days / 360),
                    "procura_ano": round(demand), "volume_ano": round(volume)})
    return out


def faced(c: Campaign, ids) -> bool:
    """Algum dos ids é NPC com ficha e agent_state: um rosto que o mundo vivo e o 🫂 alcançam."""
    return any(isinstance(x, str) and x.startswith("npc_") and c.character(x) and c.exists(f"agent_state/{x}.json") for x in ids)


def face_ids(c: Campaign, x: str) -> list:
    """Quem dá rosto a x: o próprio NPC, ou o `face` e os membros do poder (ou facção) x."""
    if x.startswith("npc_"):
        return [x]
    p = next((p for p in c.load("world/political_map.json", {"powers": []}).get("powers", []) if p.get("id") == x), {})
    return [p.get("face"), *((c.faction(x) or {}).get("members") or [])]


def faceless_opposition(c: Campaign) -> list[str]:
    """Potência hostil, rival ou fria do mapa sem um rosto que o mundo vivo alcance: um NPC com ficha e agent_state, no
    `face` (id) ou entre os membros de entities/factions/<id>.json. Achado D4 do Designer, j3 T07–T12: as casas antigas,
    Markien e Valdren não reagiram a 6 atos públicos que as atingiam, porque ninguém delas tinha ficha."""
    out = []
    for p in c.load("world/political_map.json", {"powers": []}).get("powers", []):
        if p.get("relation_to_pc") not in ("hostile", "rival", "cold"):
            continue
        if not faced(c, [p.get("face"), *((c.faction(p.get("id") or "") or {}).get("members") or [])]):
            out.append(f"{p.get('name') or p.get('id')} ({p.get('relation_to_pc')})")
    return out


def domain_report(c: Campaign, domain_id: str) -> dict:
    rel = f"world/domains/{domain_id}.json"
    if not c.exists(rel):
        raise EngineError("FILE_NOT_FOUND", f"domínio inexistente: {rel}")
    d = c.load(rel)
    rules = c.universe.rules("domain")
    gdp = rules["gdp"]
    band = d.get("prosperidade", "mediano")
    if band not in gdp["per_capita_gold_per_year"]:
        raise EngineError("BAD_BAND", f"prosperidade deve ser uma de {list(gdp['per_capita_gold_per_year'])} (SM §30-B)")
    lo, hi = gdp["per_capita_gold_per_year"][band]
    pop = int(d.get("populacao", 0))
    production = (pop * lo, pop * hi)
    tax_lo, tax_hi = gdp["tax_share"]
    charges = season_charges(d)
    renda, despesa = int(d.get("renda_estacao", 0)), int(d.get("despesa_estacao", 0)) + sum(charges.values())
    saldo = renda - despesa
    floor = rules["population_floor"].get(d.get("escala_populacao") or "", None)
    sentiment = d.get("sentimento") or {}
    out = {
        "domain": domain_id, "nome": d.get("nome"), "populacao": pop, "prosperidade": band,
        "producao_anual_ouros": [round(production[0]), round(production[1])],
        "arrecadacao_anual_esperada_ouros": [round(production[0] * tax_lo), round(production[1] * tax_hi)],
        "estacao": {"renda_copper": renda, "despesa_copper": despesa, "despesa_declarada_copper": int(d.get("despesa_estacao", 0)),
                    **{f"{k}_copper": v for k, v in charges.items()}, "saldo_copper": saldo,
                    "tesouro_apos_copper": int(d.get("tesouro_copper", 0)) + saldo},
        "ciclo_da_estacao": rules["season_cycle"]["steps"],
        "verba_aprovada_executa_sozinha": rules["season_cycle"].get("approved_budget_executes"),
        "sentimento": sentiment,
        "alertas": [],
    }
    if isinstance(floor, list) and pop < floor[0]:
        out["alertas"].append(f"população {pop} abaixo do piso {floor[0]} para '{d.get('escala_populacao')}' (SM §24-A)")
    for region, s in sentiment.items():
        a, v = s.get("aprovacao", 50), s.get("devocao", 50)
        if a < 30 and v < 30:
            out["alertas"].append(f"{region}: aprovação e devoção baixas — terreno de revolta (SM §30-C)")
        elif a < 30 <= v:
            out["alertas"].append(f"{region}: 'o rei é bom, os ministros são maus' (SM §30-C)")
    if not d.get("ministros"):
        out["alertas"].append("nenhum ministro: toda pasta é um NPC de confiança apresentado em cena (SM §30-A)")
    if renda is not None and int(renda) * 4 / COPPER_PER_GOLD < production[0] * tax_lo * 0.5:
        out["alertas"].append("renda da estação muito abaixo da arrecadação esperada pela população: conferir (anti-miséria, SM §24/§30-B)")
    if renda is not None and int(renda) * 4 / COPPER_PER_GOLD > production[1] * tax_hi * 1.5:
        out["alertas"].append("renda da estação acima do que a população produz e o imposto alcança: fonte extra registrada? (anti-inflação, SM §24/§30-B)")
    pc = c.character(c.meta.get("player_character")) or {}
    if d.get("capital") and d["capital"] not in c.location_chain(pc.get("location")) and not d.get("regente"):
        out["alertas"].append("o governante está fora do domínio e não há regente: quem governa? (SM §30 — regente é NPC com vontade)")
    out["divida_copper"] = sum(int(x.get("principal_copper", 0)) for x in d.get("divida", []) or [])
    out["projetos"] = [f"{p.get('nome')}: {p.get('estacoes_restantes')} fechamento(s), {p.get('status', 'andamento')}" for p in d.get("projetos", []) or []]
    out["instituicoes"] = [f"{i.get('nome')} ({i.get('tipo')}, {i.get('dono')}): {i.get('estado', 'nova')}"
                           + (f", vale em {i['maturacao']} fechamento(s)" if i.get("maturacao") else "")
                           + (f", fundo {i['fundo'].get('saldo_copper', 0)} c" if isinstance(i.get("fundo"), dict) else "")
                           for i in d.get("instituicoes", []) or [] if isinstance(i, dict)]
    per = close_period(c)
    out["fechamento"] = {"nome": per["name"], "dias": per["days"]}
    out["investimentos"] = investment_income(c, d, int(c.universe.calendar()["days_per_season"]))
    out["legitimidade"] = legitimacy(c, d.get("trono"), d.get("tratados") or [])
    out["tronos"] = [f"{p.get('name') or p.get('id')} {lg['pontos']}/{lg['de']}" for p in c.load("world/political_map.json", {"powers": []})
                     .get("powers", []) if (lg := legitimacy(c, p.get("trono")))]
    return out


def legitimacy(c: Campaign, trono, tratados=None) -> dict | None:
    """Régua entre tronos (SM §30): a legitimidade sai dos insumos, nunca da cabeça (rules/domain.json#legitimacy). Com
    `tratados` (o domínio), o reconhecimento são os poderes de reino ou mundo com tratado; sem (um poder do mapa), o campo."""
    if not isinstance(trono, dict):
        return None
    t = c.universe.rules("domain")["legitimacy"]
    years = int(c.clock["year"]) - int(trono.get("desde_ano", c.clock["year"]))
    if tratados is None:
        rec = int(trono.get("reconhecimento", 0) or 0)
    else:
        scales = {p.get("id"): p.get("scale") for p in c.load("world/political_map.json", {"powers": []}).get("powers", [])}
        rec = len({x.get("com") for x in tratados if scales.get(x.get("com")) in t["recognition"]["scales"]})
    points = t["recognition"]["points"]
    axis = t.get("endorsement") or {}  # o eixo de aval é do universo (rules/domain.json#legitimacy.endorsement)
    insumos = {"anos": t["dynasty"] if trono.get("dinastia") else next((p for lim, p in t["years"] if years < lim), t["years_else"]),
               "direito": t["right"].get(trono.get("direito"), 0),
               "reconhecimento": points[min(rec, len(points) - 1)]}
    if axis.get("field"):
        insumos[axis["field"]] = t.get(axis["field"], {}).get(trono.get(axis["field"], axis.get("default")), 0)
    return {"pontos": sum(insumos.values()), "de": t["max"], "insumos": insumos}


def domain_text(r: dict, label: str = "cobres") -> str:
    e = r["estacao"]
    season = f"   estação: renda {e['renda_copper']} − despesa {e['despesa_copper']} = {e['saldo_copper']} {label} → tesouro {e['tesouro_apos_copper']}"
    label = {"instituicoes": "instituições"}
    charges = [f"{label.get(k, k)} {e[f'{k}_copper']}" for k in ("juros", "tributo", "projetos", "mesadas", "instituicoes", "garantia")
               if e[f"{k}_copper"]]
    if charges:
        season += f" (declarada {e['despesa_declarada_copper']} + {' + '.join(charges)})"
    lines = [f"🏛️ {r['nome']} ({r['domain']}) · população {r['populacao']} · prosperidade {r['prosperidade']}",
             f"   PIB anual {r['producao_anual_ouros'][0]}–{r['producao_anual_ouros'][1]} Ouros · arrecadação esperada "
             f"{r['arrecadacao_anual_esperada_ouros'][0]}–{r['arrecadacao_anual_esperada_ouros'][1]} Ouros/ano (rules/domain.json#gdp)",
             season]
    for region, s in r["sentimento"].items():
        lines.append(f"   {region}: aprovação {s.get('aprovacao')} · devoção {s.get('devocao')}")
    lines += [f"   instituição {i}" for i in r["instituicoes"]]
    lines += [f"   investimento {x['nome']}: +{x['copper']} c/estação" + (f" (procura {x['procura_ano']} c/ano)" if "procura_ano" in x else "")
              for x in r.get("investimentos") or []] or         ["   investir numa linha: investimentos[] na ficha e o capital pago com reason investimento:<id>; a pasta executa em "
         "montagem (rules/domain.json#investment)"]
    if r.get("fechamento"):
        f = r["fechamento"]
        lines.append(f"   fecha a cada {f['nome']} ({f['dias']} dias): renda e despesa na fração do período "
                     f"(domain --season; rules/calendar.json#world_pace)")
    lg = r.get("legitimidade")
    if lg:
        lines.append(f"   legitimidade {lg['pontos']} de {lg['de']} (" + " · ".join(f"{k} {v}" for k, v in lg["insumos"].items())
                     + "; rules/domain.json#legitimacy)" + (f" · régua entre tronos: {', '.join(r['tronos'])}" if r.get("tronos") else ""))
    lines.append("   ciclo: " + " → ".join(r["ciclo_da_estacao"]))
    lines += [f"   ⚠️ {a}" for a in r["alertas"]]
    return "\n".join(lines)


def pc_names(c: Campaign) -> set[str]:
    """Outros nomes do PC (profile.aliases, guild.alias): a fama sob cada um fica em world/fame.json#names (SM §28)."""
    pc = c.character(c.meta.get("player_character") or "") or {}
    return set((pc.get("profile") or {}).get("aliases") or []) | ({(pc.get("guild") or {}).get("alias")} - {None, ""})


def pc_true_names(c: Campaign) -> set[str]:
    """O nome verdadeiro do PC (inteiro e o primeiro): no rumor, 'as' com ele é o mesmo que sem 'as' (rules/social.json#fame.names)."""
    name = str((((c.character(c.meta.get("player_character") or "") or {}).get("profile") or {}).get("name") or "")).strip()
    return {name, name.split()[0]} - {""} if name else set()


def names_in_text(c: Campaign, text: str) -> list[str]:
    """Outros nomes do PC que o texto cita (palavra inteira, com o plural): 'os Quincy', 'o Wyn'."""
    return sorted(n for n in pc_names(c) if re.search(rf"(?<!\w){re.escape(n)}(?:e?s)?(?!\w)", text or ""))


def group_title(c: Campaign, text: str, name: str | None) -> str | None:
    """'o líder dos Quincy': o PC pelo título do grupo, quando o rumor está na conta do grupo (rules/social.json#fame.names.title;
    achado dante T000191). Artigo singular + uma palavra + 'do(s)/da(s)' + o nome: uma pessoa do grupo, quase sempre o PC."""
    if not name or name not in pc_names(c):
        return None
    m = re.search(rf"(?<!\w)(?:o|a)\s+\w+\s+d[oa]s?\s+{re.escape(name)}(?:e?s)?(?!\w)", text or "", re.IGNORECASE)
    return m.group(0) if m else None


def fame_records(data: dict) -> list[tuple[str | None, str, dict]]:
    """(nome, região, registro): None é o nome verdadeiro do PC (regions); os outros vêm de names.<nome>.regions."""
    out = [(None, loc, rec) for loc, rec in (data.get("regions") or {}).items()]
    return out + [(name, loc, rec) for name, n in (data.get("names") or {}).items() for loc, rec in ((n or {}).get("regions") or {}).items()]


def fame_text(c: Campaign) -> str:
    data = fame_records(c.load("world/fame.json", {"regions": {}}))
    if not data:
        return "(sem fama registrada — fama é local e viaja a pé, SM §28)"
    party = ((c.character(c.meta.get("player_character") or "") or {}).get("guild") or {}).get("party_name")
    tag = lambda n: f" (grupo {n})" if n and n == party else f" (como {n})" if n else ""  # noqa: E731 — a casa e o disfarce (fame.names)
    return "\n".join(f"📢 {loc}{tag(name)}: renome {r.get('renome')} · reputação {r.get('reputacao')}"
                     + (f" · epítetos: {', '.join(r.get('epithets', []))}" if r.get("epithets") else "")
                     for name, loc, r in sorted(data, key=lambda x: (x[0] or "", x[1])))


# ---------------------------------------------------------------- fechamento da estação (SM §30, §30-A-2)
def season_index(c: Campaign) -> tuple[int, str]:
    """Índice absoluto do período de fechamento corrente (dia absoluto ÷ dias do período; no realista, ano × estações +
    posição) e o rótulo (rules/calendar.json#world_pace)."""
    idx = c.today() // close_period(c)["days"]
    return idx, season_label(c, idx)


def season_label(c: Campaign, idx: int) -> str:
    cal = c.universe.calendar()
    per = close_period(c)
    n = len(cal["seasons"])
    if per["days"] == int(cal["days_per_season"]):
        season = cal["seasons"][idx % n]
        return f"{(cal.get('season_labels') or {}).get(season, season)} de {idx // n}"
    from .calendar import from_absolute

    year, season, day = from_absolute(cal, idx * per["days"])
    return f"{per['name']} de {day} de {(cal.get('season_labels') or {}).get(season, season)} de {year}"


def season_plan(c: Campaign, domain_id: str) -> dict:
    """Conta determinística da estação: renda − (despesa declarada + juros + tributo + projetos); projetos avançam.

    Não decide nada da ficção: o evento da estação, o que cada pasta fez e o sentimento são do GM."""
    rel = f"world/domains/{domain_id}.json"
    if not c.exists(rel):
        raise EngineError("FILE_NOT_FOUND", f"domínio inexistente: {rel}")
    d = c.load(rel)
    current, label = season_index(c)
    done = d.get("estacao_processada")
    idx = current if done is None else int(done) + 1  # fecha a mais antiga em aberto: skip não apaga estação (SM §30)
    if idx > current:
        raise EngineError("DOMAIN_SEASON_TWICE", f"{domain_id}: {label} já foi fechada (SM §30: um fechamento por período, "
                                                 f"rules/calendar.json#world_pace)")
    label = season_label(c, idx)
    per = close_period(c)
    frac = per["frac"]
    renda = round(int(d.get("renda_estacao", 0)) * frac)
    declared = round(int(d.get("despesa_estacao", 0)) * frac)
    charges = season_charges(d, frac)
    juros, tributo = charges["juros"], charges["tributo"]
    projetos, custo_proj, concluidos = [], 0, []
    for p in d.get("projetos", []) or []:
        p = dict(p)
        if int(p.get("estacoes_restantes", 0)) > 0 and p.get("status", "andamento") == "andamento":
            custo_proj += int(p.get("custo_estacao_copper", 0))
            p["estacoes_restantes"] = int(p["estacoes_restantes"]) - 1
            if p["estacoes_restantes"] == 0:
                p["status"] = "concluido"
                concluidos.append(p.get("nome") or p.get("id"))
        projetos.append(p)
    # instituição: custa, move o fundo e amadurece; o que ela fez vem do relatório do dono (rules/domain.json#institutions)
    maturation = (c.universe.rules("domain").get("institutions") or {}).get("maturation_seasons") or {}
    instituicoes, maduras, faltas = [], [], []
    for inst in d.get("instituicoes", []) or []:
        inst = dict(inst)
        inst["maturacao"] = max(0, int(inst.get("maturacao", maturation.get(inst.get("tipo"), 1))) - 1)
        if inst.get("estado", "nova") == "nova" and inst["maturacao"] == 0:
            maduras.append(inst.get("nome") or inst.get("id"))
            inst["estado"] = "funcionando"
        inst.setdefault("estado", "nova")
        if isinstance(inst.get("fundo"), dict):
            fundo, after = dict(inst["fundo"]), fund_after(inst["fundo"], frac)
            if after < 0 and fundo.get("garantidor") != "tesouro":
                faltas.append(f"{inst.get('nome')}: faltaram {-after} c")
            fundo["saldo_copper"] = max(0, after)
            inst["fundo"] = fundo
        instituicoes.append(inst)
    # mesada de quem é da casa, decidida pelo chefe (rules/domain.json#household)
    mesadas = [(m.get("para"), round(m["copper"] * frac)) for m in d.get("mesadas", []) or []
               if isinstance(m, dict) and isinstance(m.get("copper"), int) and m["copper"] > 0]
    despesa = declared + juros + tributo + custo_proj + sum(v for _, v in mesadas) + charges["instituicoes"] + charges["garantia"]
    invest = investment_income(c, d, per["days"])
    renda += sum(x["copper"] for x in invest)
    # T-011: o suserano paga a verba (o Daimyō à vila); só o universo com rules/domain.json#suzerain
    verba = 0
    if c.universe.rules("domain").get("suzerain"):
        verba = round(int((d.get("suserano") or {}).get("verba_estacao_copper", 0) or 0) * frac)
    renda += verba
    saldo = renda - despesa
    tesouro = int(d.get("tesouro_copper", 0))
    delegados = [{"pasta": m.get("pasta"), "ministro": m.get("npc"), "verba_copper": int(m.get("verba_estacao_copper", 0)),
                  "modo": m.get("delegacao", "verba")}
                 for m in d.get("ministros", []) or [] if int(m.get("verba_estacao_copper", 0) or 0) > 0]
    behind = current - idx
    record = {"domain": domain_id, "season_index": idx, "label": label, "renda": renda, "despesa_declarada": declared,
              "juros": juros, "tributo": tributo, "projetos_custo": custo_proj, "mesadas": sum(v for _, v in mesadas),
              "instituicoes_custo": charges["instituicoes"], "garantia": charges["garantia"],
              "despesa": despesa, "saldo": saldo,
              "tesouro_antes": tesouro, "tesouro_depois": tesouro + saldo, "concluidos": concluidos, "delegados": delegados,
              "instituicoes": [{"id": i.get("id"), "dono": i.get("dono")} for i in instituicoes]}
    if invest:
        record["investimentos"] = invest
    if verba:
        record["verba_suserano"] = verba
    reason = f"domain_season:{domain_id}"
    ops = [{"by": "rules", "op": "set", "file": rel, "path": "tesouro_copper", "value": tesouro + saldo, "reason": reason},
           {"by": "rules", "op": "set", "file": rel, "path": "estacao_processada", "value": idx, "reason": reason},
           {"by": "rules", "op": "append", "file": rel, "path": "historico",
            "value": {"estacao": idx, "label": label, "renda": renda, "despesa": despesa, "saldo": saldo}, "reason": reason}]
    if projetos:
        ops.append({"by": "rules", "op": "set", "file": rel, "path": "projetos", "value": projetos, "reason": reason})
    if instituicoes:
        ops.append({"by": "rules", "op": "set", "file": rel, "path": "instituicoes", "value": instituicoes, "reason": reason})
    # mesada a quem está fora da bolsa do PC sai do tesouro e não credita saldo (economy.json#npc_money.household)
    purse = {who for who, _ in mesadas if "money" in (c.character(who) or {})}
    ops += [{"by": "rules", "op": "inc", "file": c.character_path(who), "path": "money.copper", "value": v, "reason": reason}
            for who, v in mesadas if who in purse]
    if "historico" not in d:
        ops.insert(2, {"by": "rules", "op": "set", "file": rel, "path": "historico", "value": [], "reason": reason})
    pending = [f"≥ 1 evento de domínio com \"domain\": \"{domain_id}\" (colheita, disputa, vizinho, bandidos, oportunidade — SM §30)"]
    pending += [f"relatório da pasta {x['pasta']} ({x['ministro']}, verba {x['verba_copper']} c, {x['modo']}) em domain_reports — o que fez sozinha"
                for x in delegados]
    pending += [f"projeto concluído: {n} → evento e consequência" for n in concluidos]
    weighs = int(((c.universe.rules("economy") or {}).get("npc_money") or {}).get("weighs_copper", 300))
    pending += [f"mesada de {who} ({v} c), fora da bolsa: o que faz com ela é decisão dele no agent_state (economy.json#npc_money)"
                for who, v in mesadas if who not in purse and v >= weighs]
    pending += [f"instituição {i.get('nome')} ({i.get('dono')}, {i['estado']}"
                + (f", vale em {i['maturacao']} fechamento(s)" if i["maturacao"] else "")
                + f"): produziu, falhou ou nada? domain_reports {{domain, instituicao: {i.get('id')}, dono, resultado, relatorio}};"
                  f" com risco, o resultado sai do check do dono" for i in instituicoes]
    pending += [f"instituição madura: {n} passa a valer → evento e consequência" for n in maduras]
    if charges["garantia"]:
        pending.append(f"o tesouro garantiu {charges['garantia']} c de rombo de fundo (na despesa): quem lê o livro do fundo vê")
    pending += [f"fundo sem garantidor, {x}: quem ficou sem receber?" for x in faltas]
    if tesouro + saldo < 0:
        pending.append("tesouro negativo: registrar dívida que o cubra (Fazenda, SM §30-A-2) ou cortar despesa")
    pending += c.universe.rules("domain").get("season_close", {}).get("reminders", [])
    pending += [f"investimento {x['nome']}: +{x['copper']} c" + (f" (procura {x['procura_ano']} c/ano, volume {x['volume_ano']} c/ano)"
                                                                if "procura_ano" in x else "") for x in invest]
    if behind:
        pending.insert(0, f"atraso: esta é a {label}; ainda faltam {behind} fechamento(s) até o atual — feche um por vez, em ordem")
    return {"record": record, "ops": ops, "pending": pending}


def attach_season(c: Campaign, turn: str, plan: dict) -> None:
    from .apply import turn_rel

    rel = turn_rel(c, turn)
    data = c.load_copy(rel)
    if data.get("status") != "proposed":
        raise EngineError("TURN_NOT_PROPOSED", f"só se anexa fechamento de estação a turno proposto ({turn})")
    if any(r.get("domain") == plan["record"]["domain"] for r in data.get("domain_seasons", []) or []):
        raise EngineError("DOMAIN_SEASON_TWICE", f"{plan['record']['domain']} já está fechado neste turno")
    data.setdefault("domain_seasons", []).append(plan["record"])
    data.setdefault("state_changes", []).extend(plan["ops"])
    c.write_now(rel, data)


def _br(n: int) -> str:
    return f"{int(n):,}".replace(",", ".")


def treasury_line(d: dict, treasury: int | None = None) -> str:
    """A 🏛️ que vai à prosa ao nascer o domínio e a cada estação (recado nº 39 F: o Vale nasceu com renda 506.250 e a mesa
    nunca mostrou a conta)."""
    renda, despesa = int(d.get("renda_estacao", 0)), int(d.get("despesa_estacao", 0))
    t = int(d.get("tesouro_copper", 0)) if treasury is None else int(treasury)
    return (f"🏛️ {d.get('nome') or d.get('id')}: tesouro {_br(t)} · renda {_br(renda)} · despesa {_br(despesa)} · "
            f"saldo {'+' if renda >= despesa else '−'}{_br(abs(renda - despesa))}/estação")


def season_text(plan: dict, label: str = "cobres") -> str:
    r = plan["record"]
    lines = [f"🏛️ Fechamento — {r['domain']} · {r['label']}",
             f"   renda {r['renda']} − despesa {r['despesa']} (declarada {r['despesa_declarada']} + juros {r['juros']} + tributo {r['tributo']}"
             f" + projetos {r['projetos_custo']} + mesadas {r['mesadas']} + instituições {r['instituicoes_custo']} + garantia {r['garantia']})"
             f" = saldo {r['saldo']:+d} · tesouro {r['tesouro_antes']} → {r['tesouro_depois']} {label}"]
    lines += [f"   ▶ {p}" for p in plan["pending"]]
    return "\n".join(lines)


def check_seasons(c: Campaign, turn: dict, rep) -> None:
    """O apply recomputa o fechamento sobre o estado anterior (como o cast) e exige evento e relatórios."""
    for i, rec in enumerate(turn.get("domain_seasons", []) or []):
        where = f"domain_seasons[{i}]"
        dom = rec.get("domain")
        try:
            fresh = season_plan(c, dom)
        except EngineError as exc:
            rep.error(exc.code, f"{where}: {exc.message}")
            continue
        if fresh["record"] != rec:
            rep.error("DOMAIN_SEASON_MISMATCH", f"{where}: conta da estação divergente do estado (refaça com `domain {dom} --season --turn`)")
        reason = f"domain_season:{dom}"
        have = [o for o in turn.get("state_changes", []) or [] if o.get("reason") == reason]
        if [{k: o.get(k) for k in ("op", "path", "value")} for o in have] != [{k: o.get(k) for k in ("op", "path", "value")} for o in fresh["ops"]]:
            rep.error("DOMAIN_SEASON_MISMATCH", f"{where}: operações do fechamento alteradas ou ausentes (reason {reason})")
        if not any(e.get("domain") == dom for e in turn.get("events", []) or []):
            rep.error("DOMAIN_EVENT_REQUIRED", f"{where}: a estação exige ≥ 1 evento de domínio com \"domain\": \"{dom}\" (SM §30)")
        reports = {(x.get("domain"), x.get("pasta")) for x in turn.get("domain_reports", []) or [] if x.get("relatorio")}
        for x in rec.get("delegados", []):
            if (dom, x["pasta"]) not in reports:
                rep.error("DELEGATION_REPORT", f"{where}: pasta {x['pasta']} tem verba aprovada e executa sozinha — falta o relatório "
                                               f"em domain_reports (SM §30: o relatório mostra o que foi feito)")
        # instituição: o dono responde "produziu, falhou ou nada?", e a resposta move o estado (rules/domain.json#institutions)
        results = (c.universe.rules("domain").get("institutions") or {}).get("results") or []
        said = {x.get("instituicao"): x for x in turn.get("domain_reports", []) or [] if x.get("domain") == dom and x.get("instituicao")}
        after = {i.get("id"): i for o in fresh["ops"] if o["path"] == "instituicoes" for i in o["value"]}
        for x in fresh["record"]["instituicoes"]:
            r = said.get(x["id"]) or {}
            if r.get("resultado") not in results or not r.get("relatorio"):
                rep.error("INSTITUTION_REPORT", f"{where}: instituição {x['id']} ({x['dono']}) sem relatório com resultado ∈ {results} "
                                                f"em domain_reports {{domain, instituicao, dono, resultado, relatorio}} (rules/domain.json#institutions)")
                continue
            inst = after.get(x["id"]) or {}
            state = {"falhou": "falhando", "produziu": "funcionando" if inst.get("maturacao") == 0 else "nova"}.get(r["resultado"], inst.get("estado"))
            op = {"by": "rules", "op": "set", "file": f"world/domains/{dom}.json", "path": f"instituicoes[id={x['id']}].estado",
                  "value": state, "reason": f"domain_report:{dom}"}
            if state != inst.get("estado") and op not in turn.get("state_changes", []):
                turn.setdefault("state_changes", []).append(op)
        _institution_effects(c, dom, turn, after, said)


def _institution_effects(c: Campaign, dom: str, turn: dict, after: dict, said: dict) -> None:
    """A instituição madura que produziu dá o passo de região onde opera e a fatia da fonte que toca; a que falhou os tira
    (rules/domain.json#institutions.effects; leva B do plano do motor de instituição). O engine escreve, o Mestre não conta."""
    rules = c.universe.rules("domain")
    rel = f"world/domains/{dom}.json"
    d = c.load(rel)
    step = int(rules["popular_sentiment"]["approval"]["steps"]["regiao"])
    lo_hi = rules["gdp"]["per_capita_gold_per_year"].get(d.get("prosperidade", "mediano"), [0, 0])
    ceiling = round(int(d.get("populacao", 0)) * lo_hi[1] * rules["gdp"]["tax_share"][1] * 1.5 * COPPER_PER_GOLD / 4)  # anti-inflação
    approval = {k: int((v or {}).get("aprovacao", 50)) for k, v in (d.get("sentimento") or {}).items()}
    fontes = [dict(f) if isinstance(f, dict) else f for f in d.get("fontes") or []]  # a fonte em texto fica como está
    renda = int(d.get("renda_estacao", 0))
    ops = []
    for iid, inst in after.items():
        sign = {"produziu": 1, "falhou": -1}.get((said.get(iid) or {}).get("resultado"), 0)
        if not sign or inst.get("maturacao") != 0:
            continue
        for region in inst.get("regioes") or []:
            if region in approval:
                new = max(0, min(100, approval[region] + sign * step))
                if new != approval[region]:
                    ops.append({"by": "rules", "op": "inc", "file": rel, "path": f"sentimento.{region}.aprovacao",
                                "value": new - approval[region], "reason": "alcance:regiao"})
                    approval[region] = new
        f = next((f for f in fontes if isinstance(f, dict) and f.get("nome") == inst.get("fonte")), None)
        if f:
            delta = sign * round(int(f["renda_estacao_copper"]) * float(rules["sources"]["source_step"]))
            delta = min(delta, max(0, ceiling - renda)) if delta > 0 else max(delta, -int(f["renda_estacao_copper"]))
            f["renda_estacao_copper"] = int(f["renda_estacao_copper"]) + delta
            renda += delta
    if renda != int(d.get("renda_estacao", 0)):
        ops += [{"by": "rules", "op": "set", "file": rel, "path": "fontes", "value": fontes, "reason": f"domain_report:{dom}"},
                {"by": "rules", "op": "set", "file": rel, "path": "renda_estacao", "value": renda, "reason": f"domain_report:{dom}"}]
    turn.setdefault("state_changes", []).extend(op for op in ops if op not in turn["state_changes"])


def org_qualities(rule: dict, ins: dict) -> dict:
    """Demiurgus T-033: as cinco qualidades de uma organização (REIGN) saem dos insumos pela régua do universo
    (rules/domain.json#organization_qualities): a nota não se escreve, muda quem muda o insumo."""
    def note(score: float, thresholds: list) -> int:
        return max([n for lim, n in thresholds if score >= lim] or [0])

    out = {}
    for q, r in rule.items():
        if not isinstance(r, dict) or q == "source":
            continue
        got = ins.get(q)
        if "base" in r:  # lealdade: quem fica porque quer, contra quem fica preso
            got = got or {}
            score = r["base"].get(got.get("adesao"), 0) + (r.get("queue_bonus", 0) if got.get("fila") else 0) \
                - sum(int(f.get("peso", 1)) for f in got.get("fissuras") or [])
            lo, hi = r.get("limits", [0, 6])
            out[q] = {"note": max(lo, min(hi, score)), "score": score}
            continue
        if "holding_multiplier" in r:  # patrimônio: o que se possui, pela posse (obra só conta pronta)
            score = sum(r["weights"].get(h.get("tipo"), 0) * float(h.get("qtd", 1)) * r["holding_multiplier"].get(h.get("posse"), 1)
                        for h in got or [] if h.get("estado", "pronta") == "pronta")
        elif "weights" in r:
            score = sum(r["weights"].get(k, 0) * float(v) for k, v in (got or {}).items())
        else:
            score = float(got or 0)
        out[q] = {"note": note(score, r["thresholds"]), "score": score}
    return out
