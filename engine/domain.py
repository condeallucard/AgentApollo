"""Domínio, fama e governo (SM §24-A, §28, §30, §30-B, §30-C).

Ferramentas de DECISÃO, não de narrativa: o engine faz a conta (saldo da
estação, PIB de domínio, piso de população, régua entre tronos) com os
números de ``rules/domain.json``; o GM narra o que a conta significa. A
ficha vive em ``world/domains/<id>.json``; a fama, em ``world/fame.json``.
"""

from __future__ import annotations

from .campaign import Campaign
from .errors import EngineError

COPPER_PER_GOLD = 2000  # SM §24: 1 Ouro = 20 pratas = ~2.000 cobres


def season_charges(d: dict) -> dict:
    """O que a estação cobra além da despesa declarada. O relatório e o fechamento fazem a mesma conta (piloto j3, T000011:
    o `domain` dava 149 Ouros de sobra, sem os juros de Shirone, e o fechamento daria 89)."""
    return {"juros": sum(round(int(x.get("principal_copper", 0)) * float(x.get("juros_estacao", 0))) for x in d.get("divida", []) or []),
            "tributo": round(int(d.get("renda_estacao", 0)) * float(d.get("tributo", 0) or 0)),
            "projetos": sum(int(p.get("custo_estacao_copper", 0)) for p in d.get("projetos", []) or []
                            if int(p.get("estacoes_restantes", 0)) > 0 and p.get("status", "andamento") == "andamento"),
            "mesadas": sum(m["copper"] for m in d.get("mesadas", []) or []
                           if isinstance(m, dict) and isinstance(m.get("copper"), int) and m["copper"] > 0)}


def faceless_opposition(c: Campaign) -> list[str]:
    """Potência hostil, rival ou fria do mapa sem um rosto que o mundo vivo alcance: um NPC com ficha e agent_state, no
    `face` (id) ou entre os membros de entities/factions/<id>.json. Achado D4 do Designer, j3 T07–T12: as casas antigas,
    Markien e Valdren não reagiram a 6 atos públicos que as atingiam, porque ninguém delas tinha ficha."""
    out = []
    for p in c.load("world/political_map.json", {"powers": []}).get("powers", []):
        if p.get("relation_to_pc") not in ("hostile", "rival", "cold"):
            continue
        ids = [p.get("face"), *((c.faction(p.get("id") or "") or {}).get("members") or [])]
        if not any(isinstance(x, str) and x.startswith("npc_") and c.character(x) and c.exists(f"agent_state/{x}.json") for x in ids):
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
    out["projetos"] = [f"{p.get('nome')}: {p.get('estacoes_restantes')} estação(ões), {p.get('status', 'andamento')}" for p in d.get("projetos", []) or []]
    return out


def domain_text(r: dict) -> str:
    e = r["estacao"]
    season = f"   estação: renda {e['renda_copper']} − despesa {e['despesa_copper']} = {e['saldo_copper']} cobres → tesouro {e['tesouro_apos_copper']}"
    charges = [f"{k} {e[f'{k}_copper']}" for k in ("juros", "tributo", "projetos", "mesadas") if e[f"{k}_copper"]]
    if charges:
        season += f" (declarada {e['despesa_declarada_copper']} + {' + '.join(charges)})"
    lines = [f"🏛️ {r['nome']} ({r['domain']}) · população {r['populacao']} · prosperidade {r['prosperidade']}",
             f"   PIB anual {r['producao_anual_ouros'][0]}–{r['producao_anual_ouros'][1]} Ouros · arrecadação esperada "
             f"{r['arrecadacao_anual_esperada_ouros'][0]}–{r['arrecadacao_anual_esperada_ouros'][1]} Ouros/ano (rules/domain.json#gdp)",
             season]
    for region, s in r["sentimento"].items():
        lines.append(f"   {region}: aprovação {s.get('aprovacao')} · devoção {s.get('devocao')}")
    lines.append("   ciclo: " + " → ".join(r["ciclo_da_estacao"]))
    lines += [f"   ⚠️ {a}" for a in r["alertas"]]
    return "\n".join(lines)


def pc_names(c: Campaign) -> set[str]:
    """Outros nomes do PC (profile.aliases, guild.alias): a fama sob cada um fica em world/fame.json#names (SM §28)."""
    pc = c.character(c.meta.get("player_character") or "") or {}
    return set((pc.get("profile") or {}).get("aliases") or []) | ({(pc.get("guild") or {}).get("alias")} - {None, ""})


def fame_records(data: dict) -> list[tuple[str | None, str, dict]]:
    """(nome, região, registro): None é o nome verdadeiro do PC (regions); os outros vêm de names.<nome>.regions."""
    out = [(None, loc, rec) for loc, rec in (data.get("regions") or {}).items()]
    return out + [(name, loc, rec) for name, n in (data.get("names") or {}).items() for loc, rec in ((n or {}).get("regions") or {}).items()]


def fame_text(c: Campaign) -> str:
    data = fame_records(c.load("world/fame.json", {"regions": {}}))
    if not data:
        return "(sem fama registrada — fama é local e viaja a pé, SM §28)"
    return "\n".join(f"📢 {loc}{f' (como {name})' if name else ''}: renome {r.get('renome')} · reputação {r.get('reputacao')}"
                     + (f" · epítetos: {', '.join(r.get('epithets', []))}" if r.get("epithets") else "")
                     for name, loc, r in sorted(data, key=lambda x: (x[0] or "", x[1])))


# ---------------------------------------------------------------- fechamento da estação (SM §30, §30-A-2)
def season_index(c: Campaign) -> tuple[int, str]:
    """Índice absoluto da estação corrente (ano × estações + posição) e o rótulo."""
    cal = c.universe.calendar()
    clock = c.clock
    idx = int(clock["year"]) * len(cal["seasons"]) + cal["seasons"].index(clock["season"])
    return idx, season_label(c, idx)


def season_label(c: Campaign, idx: int) -> str:
    cal = c.universe.calendar()
    n = len(cal["seasons"])
    season = cal["seasons"][idx % n]
    return f"{(cal.get('season_labels') or {}).get(season, season)} de {idx // n}"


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
        raise EngineError("DOMAIN_SEASON_TWICE", f"{domain_id}: a estação {label} já foi fechada (SM §30: uma vez por estação)")
    label = season_label(c, idx)
    renda = int(d.get("renda_estacao", 0))
    declared = int(d.get("despesa_estacao", 0))
    charges = season_charges(d)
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
    # mesada de quem é da casa, decidida pelo chefe (rules/domain.json#household)
    mesadas = [(m.get("para"), m["copper"]) for m in d.get("mesadas", []) or []
               if isinstance(m, dict) and isinstance(m.get("copper"), int) and m["copper"] > 0]
    despesa = declared + juros + tributo + custo_proj + sum(v for _, v in mesadas)
    saldo = renda - despesa
    tesouro = int(d.get("tesouro_copper", 0))
    delegados = [{"pasta": m.get("pasta"), "ministro": m.get("npc"), "verba_copper": int(m.get("verba_estacao_copper", 0)),
                  "modo": m.get("delegacao", "verba")}
                 for m in d.get("ministros", []) or [] if int(m.get("verba_estacao_copper", 0) or 0) > 0]
    behind = current - idx
    record = {"domain": domain_id, "season_index": idx, "label": label, "renda": renda, "despesa_declarada": declared,
              "juros": juros, "tributo": tributo, "projetos_custo": custo_proj, "mesadas": sum(v for _, v in mesadas),
              "despesa": despesa, "saldo": saldo,
              "tesouro_antes": tesouro, "tesouro_depois": tesouro + saldo, "concluidos": concluidos, "delegados": delegados}
    reason = f"domain_season:{domain_id}"
    ops = [{"by": "rules", "op": "set", "file": rel, "path": "tesouro_copper", "value": tesouro + saldo, "reason": reason},
           {"by": "rules", "op": "set", "file": rel, "path": "estacao_processada", "value": idx, "reason": reason},
           {"by": "rules", "op": "append", "file": rel, "path": "historico",
            "value": {"estacao": idx, "label": label, "renda": renda, "despesa": despesa, "saldo": saldo}, "reason": reason}]
    if projetos:
        ops.append({"by": "rules", "op": "set", "file": rel, "path": "projetos", "value": projetos, "reason": reason})
    ops += [{"by": "rules", "op": "inc", "file": c.character_path(who), "path": "money.copper", "value": v, "reason": reason}
            for who, v in mesadas]
    if "historico" not in d:
        ops.insert(2, {"by": "rules", "op": "set", "file": rel, "path": "historico", "value": [], "reason": reason})
    pending = [f"≥ 1 evento de domínio com \"domain\": \"{domain_id}\" (colheita, disputa, vizinho, bandidos, oportunidade — SM §30)"]
    pending += [f"relatório da pasta {x['pasta']} ({x['ministro']}, verba {x['verba_copper']} c, {x['modo']}) em domain_reports — o que fez sozinha"
                for x in delegados]
    pending += [f"projeto concluído: {n} → evento e consequência" for n in concluidos]
    if tesouro + saldo < 0:
        pending.append("tesouro negativo: registrar dívida que o cubra (Fazenda, SM §30-A-2) ou cortar despesa")
    pending += c.universe.rules("domain").get("season_close", {}).get("reminders", [])
    if behind:
        pending.insert(0, f"atraso: esta é a {label}; ainda faltam {behind} estação(ões) até a atual — feche uma por vez, em ordem")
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


def season_text(plan: dict) -> str:
    r = plan["record"]
    lines = [f"🏛️ Fechamento da estação — {r['domain']} · {r['label']}",
             f"   renda {r['renda']} − despesa {r['despesa']} (declarada {r['despesa_declarada']} + juros {r['juros']} + tributo {r['tributo']}"
             f" + projetos {r['projetos_custo']} + mesadas {r['mesadas']}) = saldo {r['saldo']:+d} · tesouro {r['tesouro_antes']} → {r['tesouro_depois']} cobres"]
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
