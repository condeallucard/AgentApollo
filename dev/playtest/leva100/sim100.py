"""Leva 100 (recado nº 32): simulação numa cópia da dante. Uso: RPG_ROOT=<worktree> python3 -X utf8 sim100.py <cópia>.

0. O OOC do passo 4 num meta.config (as fichas do Dante, da Pernida e do Rolf); o ninho fecha antes, a mantícora adiada;
1. o Rolf treina com o Gerard diante do Dante e usa o Roubo de Ritmo: a entrada no grimoire, as semanas até o marco e a
   técnica com source grimorio:Roubo de Ritmo;
2. um NPC de teste prende o Dante (controle): a primeira pega e entra com control true; a segunda é recusada;
3. a Pernida numa luta: o golpe que a zeraria a refaz; o dedo cortado vira cópia, luta e se desfaz quando o encontro fecha;
4. o Sankt Altar num NPC de teste com um dom: o dom passa ao Dante, o NPC fica sem, e a marca vai para o appearance.
"""
import contextlib
import copy
import io
import json
import os
import sys

sys.path.insert(0, os.environ["RPG_ROOT"])
from engine import cli, combat, turns as turns_mod  # noqa: E402
from engine.apply import ValidationFailed, apply_turn  # noqa: E402
from engine.campaign import Campaign  # noqa: E402

PATH = sys.argv[1]
PC, ROLF, GER, PER = "pc_dante", "npc_rolf", "npc_gerard", "npc_pernida"
F = lambda cid: f"entities/characters/{cid}.json"  # noqa: E731
ENC = "world/encounter.json"
MENU = {"options": ["Seguir", "Olhar em volta", "Falar com o grupo"], "free": "4. Outra ação (descreva)"}


def out(*a):
    print(*a, flush=True)


def run(*argv):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            cli.main(list(argv))
        except SystemExit:
            pass
    return buf.getvalue().rstrip()


def new(inp, typ):
    return json.loads(run("turn", "new", PATH, "--input", inp, "--type", typ, "--json"))["data"]["turn"]


def play(inp, typ, *, pieces=(), show=(), **fields):
    tid = new(inp, typ)
    if pieces:
        turns_mod.add_pieces(Campaign.open(PATH), list(pieces))
    c = Campaign.open(PATH)
    t = c.load_copy(f"turns/{tid}.json")
    for k, v in fields.items():
        t[k] = (t.get(k) or []) + v if k in ("state_changes", "events") else v
    if not t.get("narrative"):
        t["narrative"] = inp
    if typ.startswith(("meta.", "combat.end")):
        t["menu"] = None
    else:
        t.setdefault("menu", MENU)
    c.write_now(f"turns/{tid}.json", t)
    try:
        r = apply_turn(Campaign.open(PATH), tid)
        out(f"✅ {tid} ({typ}) aplicado; avisos: {sorted({w['code'] for w in r['warnings']})}")
        return tid
    except ValidationFailed as e:
        for x in e.report.errors:
            out(f"❌ [{x['code']}] {x['message'][:330]}")
        run("turn", "discard", PATH, tid)
        return None


def ch(cid):
    return Campaign.open(PATH).character(cid)


# ── 0 ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
out("## 0. O ninho fecha; o OOC do passo 4 (meta.config)")
play("o ninho acaba (simulação)", "combat.end", state_changes=[{"by": "world", "op": "set", "file": ENC, "path": "active", "value": False}],
     resolution="fim do ninho na cópia")
dante = ch(PC)
gi = next(i for i, t in enumerate(dante["abilities"]["traits"]) if t.get("id") == "grimorio_da_alma")
hi = next(i for i, h in enumerate(dante["abilities"]["heritage"]) if h.get("name") == "Sankt Altar")
pi = next(i for i, t in enumerate(ch(PER)["abilities"]["traits"]) if t.get("id") == "o_progresso")
grim = dict(dante["abilities"]["traits"][gi])
grim.pop("narrative_only", None)
grim.update(effect="memoriza todo feitiço e técnica que vê; aprender ainda exige treino, mas nunca falta o manual. Com o Vislumbre, "
                   "memoriza também o que é rápido, escondido ou ia sair; controle que ele já entendeu não o afeta mais",
            mechanics={"memorize_on_sight": True, "memorize_unseen": True, "understood_control_immune": True})
prog = copy.deepcopy(ch(PER)["abilities"]["traits"][pi])
prog["mechanics"].update(revives_at_zero=True, clones_on_cut=True)
prog["mechanics"]["limits"].append({"id": "auswahlen", "kills": True, "only": PC, "means": "o Auswählen do Rei"})
techs = [{"name": t["name"], "source": "marco:formação de Rei do Deus do Norte, antes da campanha"}
         for t in Campaign.open(PATH).universe.rules("swordsmanship")["techniques"]["deus_norte"]]
altar_fx = ("cinco orbes em pentagrama sobre o alvo (no cânone, o Altar da Usurpação): toma o poder do alvo de rank igual ou menor que "
            "o dele e o faz seu, e o alvo fica sem ele (o Ichibei perde o Preto e fica de cabelo branco); o feitiço ou a técnica no ar "
            "morre, e a mana vai para ele")
R = "ooc:recado nº 32 do Designer (leva 100)"
play("OOC: leva 100 — Grimório, Pernida, Sankt Altar e o Rolf", "meta.config", resolution="migração do recado nº 32",
     state_changes=[
         {"by": "gm", "op": "set", "file": F(PC), "path": f"abilities.traits[{gi}]", "value": grim, "reason": R},
         {"by": "gm", "op": "set", "file": F(PC), "path": "abilities.grimoire", "value": [], "reason": R},
         {"by": "gm", "op": "set", "file": F(PC), "path": f"abilities.heritage[{hi}].effect", "value": altar_fx, "reason": R},
         {"by": "gm", "op": "set", "file": F(PC), "path": f"abilities.heritage[{hi}].mechanics", "value": {"steals_power": True}, "reason": R},
         {"by": "gm", "op": "set", "file": F(PER), "path": f"abilities.traits[{pi}]", "value": prog, "reason": R},
         {"by": "gm", "op": "set", "file": F(ROLF), "path": "abilities.techniques", "value": techs, "reason": R}])
out(f"   Rolf: {[t['name'] for t in ch(ROLF)['abilities']['techniques']]}")

# ── 1 ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
out("\n## 1. O Rolf treina com o Gerard e usa o Roubo de Ritmo diante do Dante")
seen = {"type": "training", "summary": "Rolf finta duas vezes e, quando Gerard compra a segunda, entra com o Roubo de Ritmo; Dante olha",
        "actors": [ROLF, GER], "witnesses": [PC], "importance": 4}
entry = {"name": "Roubo de Ritmo", "art": "espada", "rank": "avancado", "from": ROLF, "event": "@0"}
play("Dante assiste ao treino de Rolf e Gerard", "social.treino", events=[seen],
     reward_deferred="a mantícora se paga no Palácio (simulação)",
     state_changes=[{"by": "gm", "op": "append", "file": F(PC), "path": "abilities.grimoire", "value": entry, "reason": "grimorio:visto"}])
out(f"   grimoire: {ch(PC)['abilities']['grimoire']}")
weeks = 0
while weeks < 24:
    tid = new("Dante treina o que viu", "training.espada")
    line = run("train", PATH, "--actor", PC, "--art", "espada", "--weeks", "4", "--turn", tid)
    weeks += 4
    c = Campaign.open(PATH)
    t = c.load_copy(f"turns/{tid}.json")
    t.update(narrative="Dante treina o Roubo de Ritmo no pátio.\n" + line, menu=MENU)  # o relógio do mundo anda no /skip; aqui só o treino
    c.write_now(f"turns/{tid}.json", t)
    try:
        apply_turn(Campaign.open(PATH), tid)
    except ValidationFailed as e:
        out("   ❌", [x["code"] for x in e.report.errors])
        run("turn", "discard", PATH, tid)
        break
    clock = (ch(PC).get("training") or {}).get("espada", {}).get("clock") or {}
    out(f"   +4 semanas ({weeks}): {line.splitlines()[0][:150]} → relógio {clock}")
    if clock.get("pendentes"):
        break
pend = ((ch(PC).get("training") or {}).get("espada", {}).get("clock") or {}).get("pendentes", 0)
play("Dante fecha o Roubo de Ritmo", "social.treino", state_changes=[
    {"by": "gm", "op": "append", "file": F(PC), "path": "abilities.techniques",
     "value": {"name": "Roubo de Ritmo", "source": "grimorio:Roubo de Ritmo"}, "reason": "grimorio:Roubo de Ritmo"},
    {"by": "rules", "op": "set", "file": F(PC), "path": "training.espada.clock.pendentes", "value": pend - 1, "reason": "treino:espada"}])
out(f"   técnica: {[t for t in ch(PC)['abilities']['techniques'] if t['name'] == 'Roubo de Ritmo']}")

# ── 2 ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
out("\n## 2. Um controle no Dante: a primeira pega, a segunda escorrega")
sel = copy.deepcopy(ch(ROLF))
sel.update(id="npc_selador_sim")
sel.pop("money", None)
sel["stats"]["hp"] = {"current": 160, "max": 160}
sel["profile"].update(name="Selador (teste)", marks=["cicatriz no queixo", "anel de ferro no polegar"])
sel["abilities"].update(sword=None, techniques=[], disciplines={"barreira": "santo"})
play("um selador entra no pátio", "creation.npc", state_changes=[{"by": "world", "op": "create", "file": F("npc_selador_sim"), "value": sel}])
cond = {"id": "controlado", "source": "Corrente de Selo", "by": "npc_selador_sim"}
cast = {"type": "combat", "summary": "o selador fecha a Corrente de Selo em volta de Dante", "actors": ["npc_selador_sim"], "witnesses": [PC], "importance": 5}
play("a corrente fecha em Dante", "combat.attack", events=[cast], state_changes=[
    {"by": "rules", "op": "append", "file": F(PC), "path": "conditions", "value": cond, "reason": "tecnica:Corrente de Selo"},
    {"by": "gm", "op": "append", "file": F(PC), "path": "abilities.grimoire", "reason": "grimorio:visto",
     "value": {"name": "Corrente de Selo", "art": "barreira", "rank": "santo", "from": "npc_selador_sim", "event": "@0", "control": True}}])
play("Dante rompe a corrente", "combat.attack", state_changes=[
    {"by": "rules", "op": "remove", "file": F(PC), "path": "conditions[id=controlado]", "reason": "tecnica:Corrente de Selo rompida"}])
play("o selador fecha a corrente de novo", "combat.attack", state_changes=[
    {"by": "rules", "op": "append", "file": F(PC), "path": "conditions", "value": cond, "reason": "tecnica:Corrente de Selo"}])
out("   narração: a corrente se fecha em volta do peito de Dante e escorrega pela pele como água por vidro; ele já a leu inteira.")

# ── 3 ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
out("\n## 3. A Pernida numa luta: refaz-se e o dedo vira cópia")
play("a luta começa", "combat.start", state_changes=[{"by": "world", "op": "create", "file": ENC, "value": {
    "id": "enc_sim_pernida", "active": True, "round": 1, "order": ["npc_selador_sim", PER],
    "participants": [{"id": "npc_selador_sim", "side": "rival", "initiative": 15, "engaged": [PER], "far": []},
                     {"id": PER, "side": "quincy", "initiative": 12, "engaged": ["npc_selador_sim"], "far": []}],
    "terms": {"nonlethal": False, "finish": "simulação"}}}])
hp = ch(PER)["stats"]["hp"]
tid = new("o golpe que zeraria a Pernida", "combat.attack")
c = Campaign.open(PATH)
t = c.load_copy(f"turns/{tid}.json")
t.update(narrative="O golpe abre Pernida ao meio; os nervos costuram tudo de volta.", menu=MENU, state_changes=[
    {"by": "rules", "op": "inc", "file": F(PER), "path": "stats.hp.current", "value": -hp["current"], "reason": "golpe do selador (simulação)"},
    {"by": "rules", "op": "inc", "file": F(PER), "path": "stats.hp.current", "value": hp["max"], "reason": "renasce:o_progresso"}])
c.write_now(f"turns/{tid}.json", t)
try:
    apply_turn(Campaign.open(PATH), tid)
    out(f"✅ {tid}: PV {hp['current']} → 0 → {ch(PER)['stats']['hp']['current']} (renasce:o_progresso)")
except ValidationFailed as e:
    out("❌", [(x["code"], x["message"][:200]) for x in e.report.errors])
play("o selador corta um dedo de Pernida", "combat.attack", pieces=[f"clone {PER} dedo"])
cp = ch(f"{PER}_copia1")
out(f"   cópia: {cp['id']} clone_of={cp['clone_of']} PV {cp['stats']['hp']['current']}/{cp['stats']['hp']['max']}")
out(f"   appearance: …{cp['profile']['appearance'][-90:]}")
tid = new("a cópia ataca o selador", "combat.attack")
res = combat.run_attack(Campaign.open(PATH), f"{PER}_copia1", "npc_selador_sim", weapon="desarmado", turn=tid)
out("   " + res["line"].splitlines()[0][:160])
c = Campaign.open(PATH)
t = c.load_copy(f"turns/{tid}.json")
t.update(narrative="A cópia de uma pupila só avança.\n" + res["line"].replace("🗡️", "🎲"), menu=MENU)
c.write_now(f"turns/{tid}.json", t)
try:
    apply_turn(Campaign.open(PATH), tid)
    out(f"✅ {tid}: a cópia luta")
except ValidationFailed as e:
    out("❌", [(x["code"], x["message"][:200]) for x in e.report.errors])
    run("turn", "discard", PATH, tid)
play("a luta acaba", "combat.end", pieces=[f"op set {ENC} active false --by world"])
out(f"   cópia: status {ch(f'{PER}_copia1')['status']}; na cena: {f'{PER}_copia1' in (Campaign.open(PATH).load('scene.json').get('present') or [])}")

# ── 4 ────────────────────────────────────────────────────────────────────────────────────────────────────────────────
out("\n## 4. O Sankt Altar toma o dom do selador")
dom = {"id": "corrente_de_selo", "kind": "dom", "name": "Corrente de Selo", "effect": "correntes de luz que prendem", "narrative_only": True}
play("o selador mostra o dom", "meta.config", state_changes=[{"by": "gm", "op": "append", "file": F("npc_selador_sim"), "path": "abilities.traits", "value": dom}])
took = {"by": "rules", "op": "remove", "file": F("npc_selador_sim"), "path": "abilities.traits[id=corrente_de_selo]", "reason": f"sankt_altar:{PC}"}
gave = {"by": "rules", "op": "append", "file": F(PC), "path": "abilities.traits", "value": dict(dom, source="sankt_altar:npc_selador_sim"),
        "reason": "sankt_altar:npc_selador_sim"}
mark = {"by": "gm", "op": "set", "file": F("npc_selador_sim"), "path": "profile.appearance",
        "value": (ch("npc_selador_sim")["profile"].get("appearance") or "") + " Depois do Altar: o cabelo ficou branco de uma vez.",
        "reason": f"sankt_altar:{PC}"}
out("só tirar, sem pôr:")
play("cinco orbes sobre o selador", "combat.attack", state_changes=[took])
out("tirar e pôr:")
play("cinco orbes sobre o selador", "combat.attack", state_changes=[took, gave, mark])
out(f"   selador: {[t['id'] for t in ch('npc_selador_sim')['abilities']['traits']]} · {ch('npc_selador_sim')['profile']['appearance'][-50:]}")
out(f"   Dante: {[t for t in ch(PC)['abilities']['traits'] if t['id'] == 'corrente_de_selo']}")
out("   narração: as cinco chamas descem em pentagrama, a sombra engole o selador e, quando sobe, o cabelo dele está branco.")
