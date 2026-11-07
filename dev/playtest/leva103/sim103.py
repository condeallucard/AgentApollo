"""Leva 103 (recado nº 34): simulação numa cópia da dante. Uso: RPG_ROOT=<worktree> python3 -X utf8 sim103.py <cópia>.

0. O gesto dos 6 poderes da pesquisa dos clipes vai à assinatura do Dante (o item 3 do OOC);
1. o T000189 de novo, com o mesmo player_input: o cast sem --power recusa; com --power "Sankt Bogen" a 🎨 traz o gesto;
   a prosa sem o grito (o nome só no 💧 e no menu) recusa POWER_NAME_UNSAID; com "— Sankt Bogen!" passa, e o coro e as
   badaladas saem como som do efeito, com quem está na área como testemunha;
2. uma Cura com o Kirchenlied: Extra Healing: o coro continua só do Dante, sem recusa;
3. o Schatten com o verso de sempre: sem recusa (sem gesto que diga o nome);
4. o Qual Kreis em canto nome: sem o nome na boca recusa; com "— Qual Kreis." passa.
"""
import contextlib
import copy
import io
import json
import os
import sys

sys.path.insert(0, os.environ["RPG_ROOT"])
from engine import cli  # noqa: E402
from engine.apply import ValidationFailed, apply_turn  # noqa: E402
from engine.campaign import Campaign  # noqa: E402

PATH = sys.argv[1]
PC = "pc_dante"
F = f"entities/characters/{PC}.json"
WIT = ["npc_gerard", "npc_pernida", "npc_rolf", "npc_aden", "npc_albrecht_guilda", "npc_helga_guilda"]
MENU = {"options": ["Descer ao ninho e contar as cabeças", "Falar com Gerard sobre o som", "Subir ao quarto"],
        "free": "4. Outra ação (descreva)"}
MENU_TXT = "\n\n1. Descer ao ninho e contar as cabeças\n2. Falar com Gerard sobre o som\n3. Subir ao quarto\n4. Outra ação (descreva)"
GESTO = {"Sankt Bogen": "grita o nome; cai calmo ao lado da flecha",
         "Kirchenlied: Sankt Zwinger": "diz 'Kirchenlied…' e o nome; braços abertos",
         "Sankt Altar": "uma mão só; fecha os dedos como quem agarra",
         "Heilig Pfeil": "um dedo aponta; sem arco",
         "Auswählen": "diz só o nome",
         "Blut Vene Anhaben": "não recua; defende e agarra na mesma batida"}
BOW_INPUT = ("PECADORES! Que eu mesmo de minha voz a minha Luz! (Daqui tem Badalada e coral) SANKT BOGEN - 10 Flechas 2 em "
             "cada em nível Imperial, mas pode ser Divino em outra ocasião.")
BOW_VERSE = "Pecadores! Que eu mesmo dê, de minha voz, a minha Luz!"
BOW_FORM = "um arco de luz do tamanho de uma cidade acima das nuvens; dez flechas de cristal serrilhado descem (simulação)"
BOW_BASE = (
    "Dante sai para o pátio da guilda e ergue a mão aberta para o céu. — Pecadores! Que eu mesmo dê, de minha voz, a minha "
    "Luz! —\n\n{shout}Acima das nuvens, um arco de luz do tamanho da cidade se abre, e o zumbido agudo desce sobre Ars inteira. "
    "Um coro sem cantores cresce no ar, vozes altas e graves, e três badaladas caem espaçadas sobre os telhados. Gerard "
    "levanta a cabeça; Pernida para no meio do passo; Rolf leva a mão à espada; Albrecht e Helga saem à porta da guilda. "
    "Dez flechas descem como um rugido de queda, e depois o corte mudo, e um sino só.\n\n"
    "💧 Sankt Bogen (Herança, rank imperial; canto curto): 300 de mana")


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


def finish(tid, narrative, *, events=(), state_changes=(), menu=True, keep=False, menu_obj=None):
    """Grava narração, eventos e menu e aplica; recusado, mostra os códigos e descarta (ou guarda, keep=True)."""
    c = Campaign.open(PATH)
    t = c.load_copy(f"turns/{tid}.json")
    t["narrative"] = narrative + (MENU_TXT if menu and menu_obj is None else "")
    t["events"] = list(events)
    t["state_changes"] = (t.get("state_changes") or []) + list(state_changes)
    t["menu"] = menu_obj or (MENU if menu else None)
    t["resolution"] = t.get("resolution") or "simulação da leva 103"
    c.write_now(f"turns/{tid}.json", t)
    try:
        r = apply_turn(Campaign.open(PATH), tid)
        out(f"✅ {tid} aplicado; avisos: {sorted({w['code'] for w in r['warnings']})}")
        return True
    except ValidationFailed as e:
        for x in e.report.errors:
            out(f"❌ [{x['code']}] {x['message'][:400]}")
        if not keep:
            run("turn", "discard", PATH, tid)
        return False


def cast(tid, *args):
    res = run("cast", PATH, "--caster", PC, *args, "--turn", tid)
    for ln in res.splitlines():
        out("   " + ln[:400])


# ── 0 ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────
out("## 0. O gesto vai à assinatura (o item 3 do OOC, num turno meta)")
for rel in sorted((Campaign.open(PATH).root / "turns").glob("T*.json")):
    if json.loads(rel.read_text(encoding="utf-8")).get("status") == "proposed":
        run("turn", "discard", PATH, rel.stem)
        out(f"   {rel.stem} (proposto ao vivo) descartado na cópia")
powers = copy.deepcopy(Campaign.open(PATH).character(PC)["abilities"]["heritage"])
for p in powers:
    if p.get("name") in GESTO:
        p["assinatura"]["gesto"] = GESTO[p["name"]]
tid = new("OOC: o gesto dos poderes (recado nº 34)", "meta.config")
finish(tid, "", menu=False, state_changes=[{"by": "gm", "op": "set", "file": F, "path": "abilities.heritage", "value": powers,
                                            "reason": "ooc:recado nº 34 do Designer (leva 103): o gesto da pesquisa dos clipes"}])

# ── 1 ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────
out("\n## 1. O T000189 de novo, com o mesmo player_input")
tid = new(BOW_INPUT, "magic.cast")
out("   cast sem --power:")
cast(tid, "--discipline", "heranca", "--forma", BOW_FORM, "--rank", "imperial", "--chant", "curto", "--verso", BOW_VERSE)
out("   cast com --power \"Sankt Bogen\":")
cast(tid, "--discipline", "heranca", "--forma", BOW_FORM, "--rank", "imperial", "--chant", "curto", "--verso", BOW_VERSE,
     "--power", "Sankt Bogen")
event = {"type": "combat", "summary": "Dante solta o Sankt Bogen sobre Ars (simulação)", "actors": [PC], "location": "loc_guilda_ars",
         "witnesses": WIT, "importance": 6,
         "public_summary": "Um arco de luz do tamanho da cidade apareceu acima das nuvens, com coro, badaladas e um sino."}
out("   a prosa sem o grito (o nome só no 💧 e no menu \"1. Sankt Bogen de novo\" não conta):")
bad_menu = MENU_TXT.replace("Descer ao ninho e contar as cabeças", "Sankt Bogen de novo")
finish(tid, BOW_BASE.format(shout="") + bad_menu, events=[event], keep=True,
       menu_obj=dict(MENU, options=["Sankt Bogen de novo"] + MENU["options"][1:]))
out("   com \"— Sankt Bogen!\" depois do verso:")
if finish(tid, BOW_BASE.format(shout="— Sankt Bogen!\n\n"), events=[event]):
    ev = [e for e in json.loads((Campaign.open(PATH).root / "events" / "S0004.json").read_text(encoding="utf-8"))["events"]
          if e.get("summary") == event["summary"]][-1]
    out(f"   evento {ev['id']}: testemunhas {ev['witnesses']}")
    rec = Campaign.open(PATH).load(f"turns/{tid}.json")["casts"][-1]
    out(f"   registro do cast: heritage_power={rec.get('heritage_power')!r}, canto {rec['chant']}")

# ── 2 ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────
out("\n## 2. A Cura com o Kirchenlied: Extra Healing (magia comum): o coro continua só do Dante")
HEAL = "Que os amados companheiros do céu cantem em prol de nossa alegria. Que a Alma Rei Azul sempre seja eterna. Kirchenlied: Extra Healing."
tid = new("Curar com o Kirchenlied o arranhão da própria mão.", "magic.cast")
cast(tid, "--discipline", "cura", "--forma", "luz azul-branca na própria palma, o arranhão fecha", "--rank", "iniciante",
     "--chant", "pleno", "--verso", HEAL)
finish(tid, f"Dante olha a palma arranhada. — {HEAL} — Só ele ouve o coro, vozes altas e graves, e as três badaladas; "
            "no pátio, o que se ouve é o tilintar fino da luz fechando a pele.")

# ── 3 ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────
out("\n## 3. O Schatten com o verso de sempre: sem recusa")
SH = "À sombra que me acompanha, uno a sombra que me espera. Abre o caminho."
tid = new("Usar o Schatten até a sombra da escada da guilda.", "magic.cast")
cast(tid, "--discipline", "heranca", "--forma", "Schatten: da sombra do pátio à sombra da escada", "--rank", "santo",
     "--chant", "pleno", "--verso", SH, "--power", "Schatten")
finish(tid, f"Dante pisa na própria sombra. — {SH} — e some, para sair da sombra da escada um instante depois.")

# ── 4 ─────────────────────────────────────────────────────────────────────────────────────────────────────────────────
out("\n## 4. O Qual Kreis em canto nome (o T000186): sem o nome na boca recusa; com ele passa")
QK = "pilares de mana pura estalam como relâmpago em círculo em volta do alvo de treino (simulação)"
tid = new("Qual Kreis de novo, no alvo de treino.", "magic.cast")
cast(tid, "--discipline", "heranca", "--forma", QK, "--rank", "rei", "--chant", "nome", "--power", "Qual Kreis")
base = "Os pilares nascem em círculo em volta do alvo e estalam como relâmpago.\n\n💧 Qual Kreis (Herança, efeito rei; o nome como canto)"
finish(tid, base, keep=True)
finish(tid, "— Qual Kreis.\n\n" + base)
