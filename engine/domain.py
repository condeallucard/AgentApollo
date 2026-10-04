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
    renda, despesa = int(d.get("renda_estacao", 0)), int(d.get("despesa_estacao", 0))
    saldo = renda - despesa
    floor = rules["population_floor"].get(d.get("escala_populacao") or "", None)
    sentiment = d.get("sentimento") or {}
    out = {
        "domain": domain_id, "nome": d.get("nome"), "populacao": pop, "prosperidade": band,
        "producao_anual_ouros": [round(production[0]), round(production[1])],
        "arrecadacao_anual_esperada_ouros": [round(production[0] * tax_lo), round(production[1] * tax_hi)],
        "estacao": {"renda_copper": renda, "despesa_copper": despesa, "saldo_copper": saldo,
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
    return out


def domain_text(r: dict) -> str:
    e = r["estacao"]
    lines = [f"🏛️ {r['nome']} ({r['domain']}) · população {r['populacao']} · prosperidade {r['prosperidade']}",
             f"   PIB anual {r['producao_anual_ouros'][0]}–{r['producao_anual_ouros'][1]} Ouros · arrecadação esperada "
             f"{r['arrecadacao_anual_esperada_ouros'][0]}–{r['arrecadacao_anual_esperada_ouros'][1]} Ouros/ano (rules/domain.json#gdp)",
             f"   estação: renda {e['renda_copper']} − despesa {e['despesa_copper']} = {e['saldo_copper']} cobres → tesouro {e['tesouro_apos_copper']}"]
    for region, s in r["sentimento"].items():
        lines.append(f"   {region}: aprovação {s.get('aprovacao')} · devoção {s.get('devocao')}")
    lines.append("   ciclo: " + " → ".join(r["ciclo_da_estacao"]))
    lines += [f"   ⚠️ {a}" for a in r["alertas"]]
    return "\n".join(lines)


def fame_text(c: Campaign) -> str:
    data = c.load("world/fame.json", {"regions": {}}).get("regions", {})
    if not data:
        return "(sem fama registrada — fama é local e viaja a pé, SM §28)"
    return "\n".join(f"📢 {loc}: renome {r.get('renome')} · reputação {r.get('reputacao')}"
                     + (f" · epítetos: {', '.join(r.get('epithets', []))}" if r.get("epithets") else "")
                     for loc, r in sorted(data.items()))
