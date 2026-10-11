"""Mundo de partida do piloto da rodada 3 (programa.md §3), numa cópia isolada do workspace.

Uso: python3 dev/playtest/rodada3/mundo.py <base> [--force]
  <base>  pasta FORA do repositório (o scratchpad do chat Dev); a cópia fica em <base>/rpg-playtest-rodada3_rei
Lê escolhas.json (a ficha que o jogador cego fechou na sessão zero) e abertura.md (a narração e o menu da
primeira cena). A moldura fixa do programa (mapa político, ministros leais, herdeiro, tesouro que mal fecha)
fica aqui. Recusa remontar uma cópia que já tem turno de jogador: ela é o registro do piloto.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from driver import E, REPO, apply, character, fill, sandbox, turn  # noqa: E402

C = "rei_que_delega"
SETUP_TURNS = 2
START = 162000  # K450 Primavera 1 (preset mundo_pleno_v7)


def op(by, kind, rel, path, value, **extra):
    return {"by": by, "op": kind, "file": rel, "path": path, "value": value, **extra}


def create(by, rel, value):
    return {"by": by, "op": "create", "file": rel, "value": value}


def slug(name: str) -> str:
    return re.sub(r"[^a-z]", "", name.split()[0].lower())


def blessing(bid: str) -> dict:
    tiers = json.loads((REPO / "universes/mushoku_tensei/rules/origins.json").read_text(encoding="utf-8"))
    for tier, items in tiers["traits"]["origin_blessings"].items():
        for b in items if isinstance(items, list) else []:
            if b["id"] == bid:
                return {"id": bid, "kind": "origin_blessing", "tier": tier, **{k: v for k, v in b.items() if k != "id"},
                        "last_relevant_turn": None}
    raise SystemExit(f"bênção desconhecida: {bid}")


def edge(to, bond, why, tid, **kw):
    return {"to": to, "bond": bond, "attitude": "friendly", "romance": False, "wants": kw.pop("wants", ""), "wound": kw.pop("wound", ""),
            "last_scene": None, "history": [{"turn": tid, "change": bond, "why": why}], **kw}


def opening(text: str) -> tuple[str, list[str]]:
    options = [m.group(1).strip() for m in re.finditer(r"^[1-5]\. (.+)$", text, re.M)]
    return text.strip(), options


def build(base: str, force: bool) -> Path:
    root = Path(base) / "rpg-playtest-rodada3_rei"
    turns = root / "campaigns" / C / "turns"
    if turns.exists() and len(list(turns.glob("T*.json"))) > SETUP_TURNS and not force:
        raise SystemExit(f"❌ {root} já tem turnos de jogador: o piloto mora ali. Use --force só para descartá-lo de propósito.")
    ch = json.loads((HERE / "escolhas.json").read_text(encoding="utf-8"))
    p, rn, kid, mom, mins = ch["pc"], ch["reino"], ch["herdeiro"], ch["mae_do_herdeiro"], ch["ministros"]
    sandbox("rodada3_rei", base=base)
    PC = f"pc_{slug(p['nome'])}"
    E("new", C, "--preset", "mundo_pleno_v7", "--pc", PC, "--title", f"O Rei de {rn['nome']}")

    K = rn["nome"].lower()
    L = {"reino": f"loc_{K}", "capital": f"loc_{slug(rn['capital'])}", "paco": f"loc_paco_{slug(rn['capital'])}",
         "vale": "loc_vale_thal", "vau": "loc_vau_kessel", "muralha": "loc_muralha", "valdren": "loc_valdren"}
    HILDA, ISOLDE, KURT = (f"npc_{slug(mins[k])}" for k in ("fazenda", "inteligencia", "marechal"))
    MOM, KID = f"npc_{slug(mom['nome'])}", f"npc_{slug(kid['nome'])}"
    t1 = turn(C, "sessão zero (moldura do programa.md §3 + escolhas do jogador)", "creation.setup")

    # ---------------------------------------------------------------- o rei
    mtt = "mestre_de_todas_as_artes" in p["dadivas_supremas"]
    magic = json.loads((REPO / "universes/mushoku_tensei/rules/magic.json").read_text(encoding="utf-8"))["disciplines"]
    disc = {d: "avancado" for g in magic.values() if isinstance(g, list) for d in g} if mtt else {}
    disc.update(p["magia_santo"])
    pc = character(PC, kind="pc", name=p["nome"], birth=tuple(p["nascimento"]), attrs=p["atributos"], mana=(p["mana"], p["mana"]),
                   disciplines=disc, money=400000, origin="reincarnated", location=L["paco"], faction_ids=["fac_reino"])
    pc["profile"].update(sex=p["sexo"], appearance=p["aparencia"], personality=p["personalidade"], voice=p["voz"],
                         background=p["historia"], earth_background=p["vida_anterior"], wants=p["quer"], wound=p["ferida"])
    pc["abilities"].update(sword=p["espada"], touki=p["touki"], silent_casting=sorted(disc),
                           traits=[blessing(b) for b in p["dadivas_supremas"] + p["bencaos"]])
    pc["stats"]["physical_milestones"] = p["marcos_fisicos"]
    pc["stats"]["hp"] = {"current": 160, "max": 160}  # piso de PV do Santo (rules/attributes.json#derived.hp_max.rank_floor)
    pc["stats"]["ac"] = 10 + (p["atributos"]["AGI"] - 10) // 2
    pc["stats"]["casual_feats"] = p["feitos_casuais"]
    pc["titles"] = [f"Rei de {rn['nome']}", rn["epiteto"]]

    # ---------------------------------------------------------------- a casa e o conselho
    def npc(cid, name, **kw):
        extra = {k: kw.pop(k) for k in ("appearance", "personality", "voice", "background", "wants", "wound") if k in kw}
        s = character(cid, name=name, location=kw.pop("location", L["paco"]), faction_ids=["fac_reino"], **kw)
        s["profile"].update(extra)
        return s

    hilda = npc(HILDA, mins["fazenda"], birth=(412, "outono", 2), attrs={"INT": 17, "CON": 14, "CAR": 10}, money=3000,
                appearance="38 anos, magra e miúda, cabelo grisalho preso num coque duro; dedos manchados de tinta; um ábaco de osso no cinto; a marca apagada do selo de escrava no pulso esquerdo",
                personality="avarenta, exata, desconfiada de todo gasto; protege o tesouro como se fosse dela", voice="seca, em números; diz 'não' antes de 'talvez'",
                background="contadora de um mercador do Vau de Kessel, vendida por dívida; Benedikt pagou a dívida e a libertou em K447",
                wants="um tesouro que nunca mais dependa de credor", wound="já foi coisa com preço")
    isolde = npc(ISOLDE, mins["inteligencia"], birth=(424, "inverno", 9), attrs={"INT": 16, "CAR": 15, "AGI": 15, "CON": 14}, money=5000,
                 disciplines={"vento": "intermediario"},
                 appearance="26 anos, alta, cabelo prateado cortado à altura do queixo, olhos verdes de raposa; roupa escura de casa menor, sem joia; anda sem fazer barulho",
                 personality="fria, leal acima de tudo; diz a verdade ao rei mesmo quando irrita", voice="baixa, frases completas, nunca ri da própria piada",
                 background="caçula de uma casa menor arruinada pela guerra; jurou lealdade a Benedikt antes da coroa, na véspera da Noite da Muralha",
                 wants="uma rede que veja o reino inteiro antes do inimigo", wound="a casa dela caiu porque ninguém avisou a tempo")
    kurt = npc(KURT, mins["marechal"], birth=(410, "primavera", 22), attrs={"FOR": 17, "VIT": 16, "AGI": 14, "CON": 13}, hp=20,
               sword_rank="avancado", money=2500,
               appearance="40 anos, largo, barba ruiva com fios brancos, nariz quebrado duas vezes; cota de malha por baixo do gibão até no paço; a mão direita sem o dedo mínimo",
               personality="impaciente, leal, quer guerra cedo; engole a ordem quando o rei diz não", voice="alta, palavrão de quartel, chama o rei pelo nome em particular",
               background="veterano de Markien que desertou para lutar ao lado de Benedikt na Noite da Muralha",
               wants="esmagar Markien antes que Markien se arme", wound="deixou os irmãos de armas do outro lado da muralha")
    kurt["abilities"]["sword"]["school"] = "deus_espada"
    kurt["abilities"]["touki"] = "desperto"
    kurt["stats"]["hp"] = {"current": 22, "max": 22}  # o Touki desperto soma na VIT efetiva (18): 10 + 2×4 + 2×2 marcos
    mom_s = npc(MOM, mom["nome"], birth=tuple(mom["nascimento"]), attrs={"CON": 15, "CAR": 14, "VIT": 12}, hp=12,
                appearance=mom["aparencia"], personality="firme, prática, sem paciência para a corte; protege o filho de tudo",
                voice="direta, com o sotaque do vale", background=mom["origem"], wants="que o filho cresça sem medo",
                wound="viu a vila queimar uma vez e não quer ver de novo", status="alive" if mom["viva"] else "dead")
    mom_s["profile"]["sex"] = "f"
    kid_s = npc(KID, kid["nome"], birth=tuple(kid["nascimento"]), attrs={"CON": 12}, hp=10, money=0,
                appearance="6 anos, magro e alto para a idade, o cabelo ruivo da mãe e os olhos cinza do pai; joelhos ralados",
                personality="curioso, desmonta tudo o que pega", voice="pergunta 'por quê' três vezes seguidas", wants="ver a muralha de perto")
    kid_s["profile"].update(sex="m", parents=[PC, MOM])
    for s, sex, unique in ((hilda, "f", "conta moedas de olhos fechados, pelo som que fazem na mesa"),
                           (isolde, "f", "assobia uma nota só, baixinho, quando alguém mente na frente dela"),
                           (kurt, "m", "leva o dedo que perdeu num saquinho de couro no pescoço"),
                           (mom_s, "f", "tece enquanto ouve e para de tecer quando discorda"),
                           (kid_s, "m", "anda com um parafuso de ferro no bolso, o primeiro que o pai forjou para ele")):
        s["profile"].update(sex=sex, unique=unique)

    # ---------------------------------------------------------------- relações (lealdade alta: programa.md §10.2)
    rel_pc = [edge(HILDA, 3, "libertou-a e confiou-lhe o tesouro", t1), edge(ISOLDE, 3, "a primeira a jurar", t1),
              edge(KURT, 3, "lutaram juntos na Noite da Muralha", t1), edge(KID, 5, "filho", t1)]
    rels = [create("rules", f"relationships/{HILDA}.json", {"from": HILDA, "edges": [edge(PC, 4, "ele a tirou da escravidão por dívida", t1,
                    wants="que o rei não gaste o que não tem", wound="medo de voltar a ser coisa")]}),
            create("rules", f"relationships/{ISOLDE}.json", {"from": ISOLDE, "edges": [edge(PC, 4, "jurou lealdade antes da coroa", t1,
                    wants="ser ouvida antes da decisão, não depois")]}),
            create("rules", f"relationships/{KURT}.json", {"from": KURT, "edges": [edge(PC, 4, "lutaram lado a lado na fundação", t1,
                    wants="a guerra contra Markien")]}),
            create("rules", f"relationships/{KID}.json", {"from": KID, "edges": [edge(PC, 5, "o pai", t1), edge(MOM, 5, "a mãe", t1)]})]
    events = [
        {"type": "creation", "summary": f"K447, a Noite da Muralha: {p['nome']} ergue sozinho uma muralha de pedra de nove quilômetros entre três "
                                         f"exércitos que disputavam o vale sem rei e, ao amanhecer, vence em duelo o capitão de Markien",
         "actors": [PC, KURT, ISOLDE], "location": L["muralha"], "witnesses": [], "importance": 9},
        {"type": "creation", "summary": f"K447: {p['nome']} paga a dívida de {mins['fazenda']} e a liberta no Vau de Kessel",
         "actors": [PC, HILDA], "location": L["vau"], "witnesses": [], "importance": 6},
        {"type": "creation", "summary": f"K448: coroação de {p['nome_regnal']} em {rn['capital']}; as casas antigas comparecem e não se ajoelham",
         "actors": [PC, HILDA, ISOLDE, KURT] + ([MOM] if mom["viva"] else []), "location": L["capital"], "witnesses": [], "importance": 8},
    ]
    decisions = []
    if mom["viva"]:
        cj = {"costume": "plebe_central", "desde_turn": t1}
        rel_pc.append(edge(MOM, 5, "casaram em K443", t1, romance=True, conjuge=cj))
        rels.append(create("rules", f"relationships/{MOM}.json", {"from": MOM, "edges": [
            edge(PC, 5, "casou com ele em K443", t1, romance=True, conjuge=dict(cj), wants="que ele fique, ou que leve os dois"),
            edge(KID, 5, "o filho", t1)]}))
        events.append({"type": "creation", "summary": f"K443: {p['nome']} e {mom['nome']} casam-se no moinho do Vale de Thal",
                       "actors": [PC, MOM], "location": L["vale"], "witnesses": [], "importance": 7})
        decisions.append({"npc": MOM, "decision": "casou por escolha própria", "consent": True, "uses_knowledge": [], "perceived": []})
    rels.insert(0, create("rules", f"relationships/{PC}.json", {"from": PC, "edges": rel_pc}))

    # ---------------------------------------------------------------- terra, potências, fios
    loc = lambda i, name, kind, parent, desc, **kw: create("world", f"world/locations/{i}.json",  # noqa: E731
                                                           {"id": i, "canon_ref": None, "name": name, "kind": kind, "parent": parent,
                                                            "fauna_band": None, "description": desc, **kw})
    locs = [loc(L["reino"], f"Reino de {rn['nome']}", "reino", "loc_zona_conflito", "o vale sem rei que a Muralha fechou; três regiões"),
            loc(L["capital"], rn["capital"], "cidade", L["reino"], "capital de pedra cinza na curva do rio; muralha velha remendada",
                size="cidade_pequena", population=14000),
            loc(L["paco"], f"Paço de {rn['capital']}", "edificio", L["capital"], "o antigo castelo do barão morto; salão de audiências com vigas negras"),
            loc(L["vale"], "Vale de Thal", "regiao", L["reino"], "o celeiro do reino; vilas de moinho"),
            loc(L["vau"], "Vau de Kessel", "vila", L["reino"], "a passagem do rio na fronteira com Valdren; pedágio", size="vila_grande", population=2600),
            loc(L["muralha"], "A Muralha", "marco", L["vale"], "nove quilômetros de pedra lisa, erguidos numa noite"),
            loc(L["valdren"], "Reino de Valdren", "reino", "loc_zona_conflito", "vizinho a leste do Vau; vive do equilíbrio entre Markien e Shirone")]

    def fac(i, name, kind, sov, agenda, canon=None, **kw):
        return create("world", f"entities/factions/{i}.json", {"id": i, "canon_ref": canon, "name": name, "kind": kind, "sovereignty": sov,
                                                               "agenda": agenda, "members": kw.pop("members", []), "clocks": kw.pop("clocks", []), **kw})

    sob = lambda why: {"kind": "soberana", "justification": why}  # noqa: E731
    facs = [fac("fac_reino", f"Reino de {rn['nome']}", "reino", sob(f"fundado pela força na região sem rei da Zona de Conflito ({rn['feito']}); "
                                                                    "reconhecido por Shirone em tratado; ninguém ao redor tem força para anexá-lo enquanto o rei vive"),
                f"durar além do rei que o fundou", members=[PC, HILDA, ISOLDE, KURT] + ([MOM] if mom["viva"] else [])),
            fac("fac_markien", "Markien", "reino", sob("Estado-mercenário histórico da Zona de Conflito (cânone)"),
                f"a paz de {rn['nome']} secou o mercado de mercenários na região: devolver a guerra armando as casas antigas e Valdren",
                canon="org_markien_mercenarios",
                clocks=[{"id": "clk_markien_guerra", "name": "Markien devolve a guerra", "segments": 8, "filled": 1, "cadence_days": 14,
                         "next_tick_day": START + 14, "on_complete": f"uma companhia de Markien, paga por Valdren e pelas casas antigas, cruza o Vau de Kessel"}]),
            fac("fac_shirone", "Reino de Shirone", "reino", {"kind": "vassala", "of": "loc_reino_rei_dragao"},
                f"um vizinho estável ao norte que segure Markien longe de Latakia", canon="loc_shirone"),
            fac("fac_rei_dragao", "Reino do Rei Dragão", "reino", sob("terceira potência do mundo (cânone)"),
                "a Zona de Conflito como tampão: nenhum poder novo que a unifique", canon="loc_reino_rei_dragao"),
            fac("fac_valdren", "Reino de Valdren", "reino", sob("pequeno reino da Zona de Conflito que sobrevive no equilíbrio entre Markien e Shirone"),
                "o Vau de Kessel era deles antes da guerra: querem a rota de volta, por tratado ou pela mão de Markien"),
            fac("fac_igreja_milis", "Igreja de Milis", "igreja", sob("a maior fé organizada do mundo (cânone)"),
                "uma coroa sem unção é coroa pela metade: oferecer a bênção em troca de templos, dízimo e o príncipe educado na fé",
                canon="org_igreja_milis"),
            fac("fac_casas_antigas", "As cinco casas antigas (Casa Blackboar à frente)", "casa", {"kind": "subordinada", "of": "fac_reino"},
                "um conselho de nobres com voto sobre impostos, ou outro rei", members=[],
                heraldry={"animal": "javali", "color": "negro", "blazon": "javali negro em campo de ouro velho (Casa Blackboar, a primeira das cinco)"})]
    power = lambda i, name, scale, cap, pop, pros, rel, agenda: {"id": i, "name": name, "scale": scale, "capital": cap, "population": pop,  # noqa: E731
                                                                 "prosperity": pros, "relation_to_pc": rel, "agenda": agenda}
    pmap = [power("fac_reino", f"Reino de {rn['nome']}", "reino_pequeno", L["capital"], 160000, "mediano", "self",
                  "durar além do rei; força indiscutível, legitimidade baixa entre as casas antigas"),
            power("fac_markien", "Markien", "reino_pequeno", "loc_markien", 350000, "mediano", "hostile",
                  f"devolver a guerra a {rn['nome']} para vender mercenários de novo"),
            power("fac_shirone", "Reino de Shirone", "reino_pequeno", "loc_latakia", 400000, "prospero", "ally",
                  "tratado de comércio e defesa mútua; cobra a dívida da fundação"),
            power("fac_rei_dragao", "Reino do Rei Dragão", "grande_reino", "loc_reino_rei_dragao", 6000000, "potencia", "neutral",
                  "a Zona de Conflito como tampão; observa o rei novo"),
            power("fac_valdren", "Reino de Valdren", "reino_pequeno", L["valdren"], 120000, "pobre", "rival",
                  "o Vau de Kessel de volta"),
            power("fac_igreja_milis", "Igreja de Milis", "fé mundial", "loc_millishion", None, "potencia", "neutral",
                  "a unção do rei em troca de templos, dízimo e o príncipe"),
            power("fac_casas_antigas", "As cinco casas antigas (Blackboar à frente)", "casa", L["capital"], 900, "prospero", "cold",
                  "um conselho de nobres com voto sobre impostos; tratam o rei como parvenu")]

    th = lambda i, title, nature, hook, related, clock=None, on_complete="": {"id": i, "title": title, "nature": nature, "status": "active",  # noqa: E731
                                                                              "hook": hook, "clock": clock or {"segments": 4, "filled": 0, "cadence_days": None, "next_tick_day": None},
                                                                              "on_complete": on_complete, "related": related}
    threads = [th("th_tesouro", "O tesouro mal fecha", "politico", f"{mins['fazenda']} chega à audiência com o livro aberto", ["dom_reino", HILDA],
                  {"segments": 6, "filled": 1, "cadence_days": 30, "next_tick_day": START + 30}, "falta o soldo da guarda de verão: a guarda murmura"),
               th("th_casas_antigas", "As casas antigas não se ajoelharam", "politico", "a cadeira da Casa Blackboar vazia na audiência",
                  ["fac_casas_antigas", "fac_reino", "dom_reino"], {"segments": 8, "filled": 1, "cadence_days": 30, "next_tick_day": START + 30},
                  "as casas antigas exigem um conselho de nobres com voto sobre impostos e acenam a outro pretendente"),
               th("th_markien", "Markien quer a guerra de volta", "politico", f"{mins['inteligencia']} fala de agentes de Markien no Vau",
                  ["fac_markien", "dom_reino", ISOLDE]),
               th("th_herdeiro", f"{kid['nome']}, seis anos", "pessoal", "o menino escondido atrás do trono durante a audiência", [KID, PC]),
               th("th_igreja", "A Igreja quer ungir o rei", "politico", "um cônego de Milis pede lugar na próxima audiência",
                  ["org_igreja_milis", "fac_igreja_milis", "fac_reino"]),
               th("th_continente_demonio", "Ruínas além do Mar de Ringus", "aventura",
                  "mercadores do Porto do Vento falam de ruínas da Primeira Guerra abertas a aventureiros em Rikaris", ["loc_rikaris"])]
    agents = [create("world", f"agent_state/{n}.json", {"npc": n, "goals": [{"id": "G1", "text": g, "priority": 4, "status": "active"}], "plan": None,
                                                        "intentions": [], "mood": mood, "next_initiative": {"day": START + d}, "last_decision": None,
                                                        "reflections": [], "trajectory": traj})
              for n, g, mood, d, traj in (
                  (HILDA, "fechar a estação sem pedir dinheiro a Shirone", "tensa", 2, "gratidão que vira zelo: leal, mas briga por cada moeda"),
                  (ISOLDE, "achar o agente de Markien dentro das casas antigas", "atenta", 3, "lealdade jurada; quer ser a primeira a saber de tudo"),
                  (KURT, "convencer o rei a atacar Markien antes do verão", "impaciente", 4, "irmão de armas; a paciência dele é finita"),
                  (KID, "ver a Muralha de perto", "curioso", 6, "admira o pai e quase não o vê"))
              + (((MOM, "manter o filho longe da corte", "firme", 5, "ama o marido; não perdoa ausência longa sem aviso"),) if mom["viva"] else ())]
    knowledge = [
        {"holder": HILDA, "item": {"belief": "o tesouro fecha a primavera com sobra de menos de 200 Ouros, e os juros de Shirone vencem todo fim de estação",
                                   "about": ["dom_reino"], "source": "deduced", "confidence": "high"}},
        {"holder": ISOLDE, "item": {"belief": "um homem de Markien foi visto duas vezes na casa de campo dos Blackboar", "about": ["fac_markien"],
                                    "source": "witnessed", "via": None, "confidence": "medium", "secret": True}},
        {"holder": KURT, "item": {"belief": "Valdren reforçou a margem leste do Vau de Kessel", "about": ["fac_valdren"], "source": "witnessed",
                                  "confidence": "medium"}},
        {"holder": f"_region_{L['reino']}", "item": {"belief": "o rei ergueu a Muralha numa noite só e matou o campeão de Markien com um golpe",
                                                    "about": [PC], "source": "rumor", "confidence": "high"}},
        {"holder": "_faction_fac_markien", "item": {"belief": "a Casa Blackboar aceita prata de Markien", "about": ["fac_markien"],
                                                     "source": "witnessed", "confidence": "high", "secret": True}},
    ]
    ops = [create("rules", f"entities/characters/{PC}.json", pc)] + [create("rules", f"entities/characters/{s['id']}.json", s)
                                                                       for s in (hilda, isolde, kurt, mom_s, kid_s)]
    ops += locs + facs + rels + agents + [
        op("world", "set", "world/political_map.json", "powers", pmap),
        op("world", "set", "threads.json", "threads", threads),
        op("world", "set", "world/fame.json", "regions", {
            L["reino"]: {"renome": 70, "reputacao": 60, "epithets": [rn["epiteto"]]},
            "loc_zona_conflito": {"renome": 40, "reputacao": 45, "epithets": [rn["epiteto"]]}}, reason=f"lenda da fundação: {rn['feito']}")]
    cfg = {"origin": "reincarnated_no_patron", "starting_power": "overpower", "travel": "canonico", "patron": p["patrono"],
           "supreme_gifts": p["dadivas_supremas"], "blessings": p["bencaos"], "heritage": "off", "pace": "acelerado_total",
           "difficulty": "narrativa", "background": {"previous_life": p["vida_anterior"], "profile": p["perfil"],
                                                    "domains": list(p["dominios"]), "domain_skills": p["dominios"]}}
    fill(C, t1, intent={"type": "creation.setup", "actor": None, "targets": [], "summary": "moldura do piloto e ficha do rei"},
         config=cfg, state_changes=ops, knowledge_changes=knowledge, events=events, npc_decisions=decisions,
         mentions=[PC, HILDA, ISOLDE, KURT, MOM, KID, L["capital"]], narrative="",
         scene={"location": L["paco"], "time_label": "manhã", "present": [PC], "situation": "setup", "last_image": ""},
         memory={"episodic": "", "persistent": [{"kind": "goal", "text": f"{p['nome']} quer {p['quer']}", "importance": 8},
                                                {"kind": "wound", "text": p["ferida"], "importance": 6}], "resolve_persistent": [], "chronicle": None},
         menu={"options": ["—", "—", "—", "—", "—"], "free": "6. Outra ação (descreva)"})
    r = apply(C, t1)
    if not r["ok"]:
        raise SystemExit(json.dumps(r["errors"], ensure_ascii=False, indent=1))

    # ---------------------------------------------------------------- o domínio (ministros já apresentados no T1)
    t2 = turn(C, "sessão zero: ficha do domínio e primeira cena", "creation.domain")
    dom = {"id": "dom_reino", "nome": f"Reino de {rn['nome']}", "escala": "reino", "escala_populacao": "reino_pequeno", "populacao": 160000,
           "capital": L["capital"], "prosperidade": "mediano", "imposto": 0.15,
           "tesouro_copper": 1_600_000, "renda_estacao": 14_400_000, "despesa_estacao": 14_100_000,
           "fontes": ["trigo e moinhos do Vale de Thal", "pedágio do Vau de Kessel", "pedreiras da Muralha"],
           "militar": {"guarda": 1800, "cavaleiros": 120, "leva": 6000},
           "faccoes_internas": ["fac_casas_antigas: as cinco casas antigas, a Casa Blackboar à frente; tratam o rei como parvenu"],
           "vizinhos": {"fac_markien": "hostil", "fac_valdren": "frio", "fac_shirone": "aliado"},
           "problemas_abertos": ["o tesouro mal fecha", "legitimidade baixa entre as casas antigas", "Markien perdeu o mercado de mercenários"],
           "projetos": [], "divida": [{"credor": "fac_shirone", "principal_copper": 6_000_000, "juros_estacao": 0.02}],
           "tratados": [{"com": "fac_shirone", "tipo": "comércio e defesa mútua", "desde": "K448",
                         "termos": "pedágio reduzido no Vau de Kessel para Shirone; Shirone emprestou 3.000 Ouros na fundação"}],
           "casa": "fac_reino",
           "ministros": [{"npc": HILDA, "pasta": "fazenda", "traco": "avarenta", "origem_da_confianca": "ele a libertou da escravidão por dívida",
                          "verba_estacao_copper": 1_200_000, "delegacao": "verba"},
                         {"npc": ISOLDE, "pasta": "inteligencia", "traco": "fala a verdade que irrita", "origem_da_confianca": "a primeira a jurar, antes da coroa",
                          "verba_estacao_copper": 900_000, "delegacao": "verba"},
                         {"npc": KURT, "pasta": "marechal", "traco": "impaciente, quer guerra cedo", "origem_da_confianca": "lutaram juntos na Noite da Muralha",
                          "verba_estacao_copper": 6_000_000, "delegacao": "verba"}],
           "sentimento": {L["capital"]: {"aprovacao": 58, "devocao": 62}, L["vale"]: {"aprovacao": 64, "devocao": 72},
                          L["vau"]: {"aprovacao": 45, "devocao": 40}}}
    text_path = HERE / "abertura.md"
    narrative, options = opening(text_path.read_text(encoding="utf-8")) if text_path.exists() else ("(abertura pendente)", ["—"] * 5)
    present = [PC, HILDA, ISOLDE, KURT, KID] + ([MOM] if mom["viva"] else [])
    fill(C, t2, intent={"type": "creation.domain", "actor": None, "targets": [], "summary": "ficha do domínio e primeira audiência"},
         state_changes=[create("rules", "world/domains/dom_reino.json", dom)],
         events=[{"type": "domain", "domain": "dom_reino", "summary": "A primeira audiência pública da primavera de K450 abre no Paço; o tesouro mal fecha",
                  "actors": [PC, HILDA, ISOLDE, KURT], "location": L["paco"], "witnesses": [KID], "importance": 4}],
         mentions=present + [L["paco"]], narrative=narrative,
         scene={"location": L["paco"], "time_label": "manhã", "present": present,
                "situation": "primeira audiência pública da primavera: o salão cheio de peticionários; a Fazenda com o livro do tesouro aberto",
                "last_image": "a cadeira da Casa Blackboar vazia"},
         memory={"episodic": "Abre a primeira audiência da primavera de K450", "persistent": [], "resolve_persistent": [], "chronicle": None},
         menu={"options": options, "free": "6. Outra ação (descreva)"})
    r = apply(C, t2)
    if not r["ok"]:
        raise SystemExit(json.dumps(r["errors"], ensure_ascii=False, indent=1))
    dna = (HERE / "narration_dna.md").read_text(encoding="utf-8").replace("{PESSOA}", p["pessoa_narrativa"])
    (root / "campaigns" / C / "memory" / "narration_dna.md").write_bytes(dna.encode("utf-8"))
    return root


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        raise SystemExit(__doc__)
    root = build(args[0], "--force" in sys.argv)
    v = E("validate", C, ok=False)
    print("📁", root)
    print("validate:", "✅" if v["ok"] else "❌", json.dumps(v["errors"], ensure_ascii=False)[:1500])
    print("avisos:", sorted({w["code"] for w in v.get("warnings") or []}))
