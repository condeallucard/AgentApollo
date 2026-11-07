"""Leva 101 (recado nº 33): simulação numa cópia da dante. Uso: RPG_ROOT=<worktree> python3 -X utf8 sim101.py <cópia>.

0. O ninho fecha na cópia (o T000186 ao vivo, ainda proposto, sai da cópia);
1. a volta à guilda de Ars: o local muda e todos os presentes saem na linha do turn add, com a roupa ou o aviso;
   a Frida entra com a ficha antiga (casaco de couro) e o apply avisa OUTFIT_MISSING;
2. no turno seguinte a ficha dela ganha o branco dos Quincy no outfit, as duas marcas e a silhueta no build; o casaco sai
   do appearance e do build; o retrato sai pela regra nova (idade, silhueta, roupa, uma marca, presos ao gesto);
3. uma elfa nova de 120 anos que aparenta uns 25 nasce pelo create: sem outfit é recusada; com ele, a linha a mostra.
"""
import contextlib
import copy
import io
import json
import os
import sys

sys.path.insert(0, os.environ["RPG_ROOT"])
from engine import cli, turns as turns_mod  # noqa: E402
from engine.apply import ValidationFailed, apply_turn  # noqa: E402
from engine.campaign import Campaign  # noqa: E402

PATH = sys.argv[1]
PC, FRIDA, ELNA = "pc_dante", "npc_frida", "npc_elna"
F = lambda cid: f"entities/characters/{cid}.json"  # noqa: E731
ENC = "world/encounter.json"
MENU = {"options": ["Perguntar à Frida o que ela quer pedir", "Ir ao balcão entregar as cabeças", "Subir ao quarto"],
        "free": "4. Outra ação (descreva)"}
MENU_TXT = "\n\n1. Perguntar à Frida o que ela quer pedir\n2. Ir ao balcão entregar as cabeças\n3. Subir ao quarto\n4. Outra ação (descreva)"
DEFER = "a mantícora se paga no Palácio, com as cabeças (simulação)"

PORTRAIT = (
    "Frida desce a escada da guilda dois degraus de cada vez, e o branco dos Quincy ainda parece emprestado nela. A túnica "
    "vai justa até o meio da coxa, e o cinto que ela fechou logo abaixo do peito puxa o pano para trás e o deixa esticado na "
    "frente, pesado, acompanhando cada degrau meio tempo atrasado. Tem uns vinte e seis anos e o corpo de quem carrega fardo "
    "na estrada, não de quem treina para se mostrar: ombros largos e braços secos, a cintura fina entre eles e o quadril "
    "firme. As duas facas curtas batem na coxa quando ela pula o último degrau e cai nas botas de couro cru, de cano alto por "
    "cima da calça branca de montaria. As orelhas de cão, castanhas como o cabelo cortado no queixo, levantam quando ela vê "
    "Dante, e a esquerda fica mais baixa, pelo talho antigo em V na ponta. Ela para a um passo dele, a pele morena-clara "
    "ainda vermelha do sol do pátio, e coça com o polegar as três sardas em fila debaixo do olho direito, como faz quando "
    "vai pedir alguma coisa.")

ELNA_PROSE = (
    "No balcão, quem recebe as cabeças hoje é uma elfa que Dante nunca viu ali, de cabelo cor de palha preso num nó baixo "
    "que deixa as orelhas longas de fora. Parece ter uns vinte e cinco anos, até levantar os olhos verde-escuros do livro "
    "de contas e medir as cinco cabeças sem pressa nenhuma, como quem já viu muitas. É alta e estreita, de ombros finos e "
    "pouca carne, e o colete de couro marrom sobre a camisa de linho cru, abotoado até o pescoço, cai reto, sem curva que o "
    "segure. Ela molha a pena, e a mão esquerda, que segura o livro aberto, tem o dedo mínimo torto de uma fratura mal "
    "colada. — Cinco — diz, e escreve.")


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


def play(inp, typ, *, pieces=(), show_lines=False, **fields):
    tid = new(inp, typ)
    if pieces:
        try:
            res = turns_mod.add_pieces(Campaign.open(PATH), list(pieces))
        except ValidationFailed as e:
            for x in e.report.errors:
                out(f"❌ turn add: [{x['code']}] {x['message'][:330]}")
            run("turn", "discard", PATH, tid)
            return None
        for e in res["pending"]:
            out(f"   ⏳ pendente: [{e['code']}] {e['message'][:200]}")
        if show_lines:
            out("   linha do turn add (quem entra ou muda de lugar):")
            for ln in res["npcs_entering"]:
                out("   " + ln)
    c = Campaign.open(PATH)
    t = c.load_copy(f"turns/{tid}.json")
    for k, v in fields.items():
        t[k] = (t.get(k) or []) + v if k in ("state_changes", "events") else v
    if not t.get("narrative"):
        t["narrative"] = inp
    if typ.startswith(("meta.", "combat.end")):
        t["menu"] = None
    elif "menu" not in fields:
        t["menu"] = MENU
    c.write_now(f"turns/{tid}.json", t)
    try:
        r = apply_turn(Campaign.open(PATH), tid)
        out(f"✅ {tid} ({typ}) aplicado; avisos: {sorted({w['code'] for w in r['warnings']})}")
        for w in r["warnings"]:
            if w["code"] in ("OUTFIT_MISSING", "APPARENT_AGE_MISSING"):
                out(f"   ⚠️ [{w['code']}] {w['message']}")
        return tid
    except ValidationFailed as e:
        for x in e.report.errors:
            out(f"❌ [{x['code']}] {x['message'][:330]}")
        run("turn", "discard", PATH, tid)
        return None


def ch(cid):
    return Campaign.open(PATH).character(cid)


# ── 0 ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────
out("## 0. O ninho fecha na cópia")
for rel in sorted((Campaign.open(PATH).root / "turns").glob("T*.json")):
    if json.loads(rel.read_text(encoding="utf-8")).get("status") == "proposed":
        run("turn", "discard", PATH, rel.stem)
        out(f"   {rel.stem} (proposto ao vivo) descartado na cópia")
play("o ninho acaba (simulação)", "combat.end", resolution="fim do ninho na cópia",
     state_changes=[{"by": "world", "op": "set", "file": ENC, "path": "active", "value": False}])

# ── 1 ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────
out("\n## 1. A volta à guilda: o local muda, todos saem na linha; a Frida entra com a ficha antiga")
out("   outfit da Frida antes: " + str(ch(FRIDA)["profile"].get("outfit")))
out("   appearance antes: " + ch(FRIDA)["profile"]["appearance"])
out("   build antes: " + ch(FRIDA)["profile"]["build"])
back = ["set scene.location loc_guilda_ars", f"set scene.present {PC},npc_gerard,npc_pernida,npc_rolf,{FRIDA}"]
play("Voltamos à guilda com as cabeças.", "explore.travel", pieces=back, show_lines=True, mentions=[PC, FRIDA],
     narrative="Os quatro sobem do labirinto com as cabeças em sacos e entram na guilda; Frida está na escada." + MENU_TXT,
     reward_deferred=DEFER)

# ── 2 ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────
out("\n## 2. A ficha da Frida cresce no turno em que ela aparece, e o retrato sai pela regra nova")
R = "ooc:recado nº 33 do Designer (leva 101)"
ops = [
    {"by": "gm", "op": "set", "file": F(FRIDA), "path": "profile.outfit", "reason": R,
     "value": "túnica branca dos Quincy, justa até o meio da coxa, com o cinto fechado logo abaixo do peito e as duas facas "
              "curtas nele; calça branca de montaria; botas de couro cru de cano alto"},
    {"by": "gm", "op": "set", "file": F(FRIDA), "path": "profile.marks", "reason": R,
     "value": ["talho antigo em V na ponta da orelha esquerda, que a faz cair mais que a direita",
               "três sardas escuras em fila sob o olho direito"]},
    {"by": "gm", "op": "set", "file": F(FRIDA), "path": "profile.build", "reason": R,
     "value": "1,72 m, forte de trabalho e não de academia: ombros largos, braços secos, pouca gordura; cintura fina entre os "
              "ombros e o quadril firme; o peito pesado estica o pano por cima do cinto e acompanha o passo meio tempo atrasado"},
    {"by": "gm", "op": "set", "file": F(FRIDA), "path": "profile.appearance", "reason": R,
     "value": "Mulher bestial adulta de orelhas de cão caídas, castanhas; cabelo castanho liso cortado na altura do queixo, "
              "solto; pele morena-clara curtida de sol; rosto largo nas maçãs, queixo curto, sobrancelhas grossas e retas, "
              "olhos castanhos, boca larga; mãos de dedos curtos e calejados no lugar do cabo"}]
play("Olho para ela enquanto ela desce.", "social.conversa", mentions=[PC, FRIDA], state_changes=ops,
     narrative=PORTRAIT + MENU_TXT)
prof = ch(FRIDA)["profile"]
out("   casaco no appearance ou no build: " + str("casaco" in prof["appearance"] + prof["build"]))
out("   'extremamente' na ficha: " + str("extremamente" in json.dumps(prof, ensure_ascii=False)))

# ── 3 ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────
out("\n## 3. Uma elfa nova de 120 anos que aparenta uns 25 nasce pelo create")
elna = copy.deepcopy(Campaign.open(PATH).character("npc_hilda"))
for k in ("guild", "faction_ids", "titles"):
    elna.pop(k, None)
elna.update(id=ELNA, location="loc_guilda_ars", conditions=[], injuries=[])
elna["profile"] = {
    "name": "Elna", "aliases": [], "race": "race_elfo", "sex": "f", "grammatical_gender": "f",
    "birth": {"year": 330, "season": "primavera", "day": 1}, "physically_adult": True, "origin": "native",
    "appearance": "Mulher elfa adulta de cabelo cor de palha preso num nó baixo, orelhas longas, olhos verde-escuros, rosto "
                  "estreito de queixo fino, pele clara sem marca de sol",
    "build": "alta e estreita, ombros finos, pouca carne e pouca curva; magra de quem não precisa de força",
    "marks": ["dedo mínimo da mão esquerda torto de uma fratura mal colada", "uma mecha mais escura na nuca, sempre presa"],
    "personality": "seca, contadora, sem pressa", "voice": "frases curtas, conta em voz alta", "background": "contadora da guilda",
    "wants": "", "wound": "", "topics": ["as contas da guilda", "o preço das cabeças de monstro"], "social_category": "profissional"}
out("   sem outfit:")
play("No balcão, uma elfa nova.", "creation.npc", pieces=[["op", "create", ELNA, json.dumps(elna, ensure_ascii=False)]],
     mentions=[PC, ELNA], narrative=ELNA_PROSE + MENU_TXT)
elna["profile"]["outfit"] = "colete de couro marrom abotoado até o pescoço sobre camisa de linho cru; saia escura até o tornozelo; sapatos baixos de couro"
out("   com outfit e sem apparent_age:")
play("No balcão, uma elfa nova.", "creation.npc", pieces=[["op", "create", ELNA, json.dumps(elna, ensure_ascii=False)]],
     mentions=[PC, ELNA], narrative=ELNA_PROSE + MENU_TXT)
play("OOC: a idade que o corpo da Elna mostra", "meta.config", resolution="apparent_age da Elna",
     state_changes=[{"by": "gm", "op": "set", "file": F(ELNA), "path": "profile.apparent_age", "value": 25, "reason": R}])
out("   a Elna entra na cena do balcão:")
play("Vou ao balcão entregar as cabeças.", "social.conversa", pieces=[f"set scene.present {PC},npc_gerard,npc_pernida,npc_rolf,{FRIDA},{ELNA}"],
     show_lines=True, mentions=[PC, ELNA], narrative="Dante põe os sacos no balcão, diante da elfa." + MENU_TXT)
out("   turn new seguinte, sem ninguém entrar nem o local mudar (sem 'veste:'):")
tid = new("Espero ela contar.", "social.conversa")
from engine import memory  # noqa: E402
lines = memory.npc_lines(Campaign.open(PATH))
out("   " + "\n   ".join(ln for ln in lines if "(npc_elna" in ln or "(npc_frida" in ln))
out("   'veste:' no turn new: " + str(any("veste:" in ln for ln in lines)))
run("turn", "discard", PATH, tid)

out("\n## O parágrafo da Frida, sozinho (para colar na IA de imagem)\n")
out(PORTRAIT)
out("\n## O parágrafo da Elna, sozinho\n")
out(ELNA_PROSE)
