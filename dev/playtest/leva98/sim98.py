"""Leva 98 (recado nº 31): simulação numa cópia da dante. Uso: RPG_ROOT=<worktree> python3 sim98.py <cópia da campanha>.

1. OOC da leva 97 (as contas da fama) e o adiamento da mantícora, para o turno de cena passar;
2. o retcon que marca o E000357 (o tratado do Vale) com arc_milestone "fundacao": a linha nova da crônica;
3. a Frida aparece na prosa com a ficha antiga: PORTRAIT_MARKS;
4. a ficha dela cresce (marcas, pele, rosto, o build em forma) e o retrato sai pela regra nova;
5. turnos de cena até o 🎁 do E000357 aparecer no recap, com a via do patrono.
"""
import contextlib
import io
import json
import os
import sys

sys.path.insert(0, os.environ["RPG_ROOT"])
from engine import cli, memory  # noqa: E402
from engine.apply import ValidationFailed, apply_turn  # noqa: E402
from engine.campaign import Campaign  # noqa: E402

PATH = sys.argv[1]
MENU = {"options": ["Ir com Frida ver os povoados do Vale", "Perguntar a ela das facas novas", "Voltar ao Palácio"],
        "free": "4. Outra ação (descreva)"}
FRIDA = "entities/characters/npc_frida.json"
PORTRAIT = (
    "Frida chega pela borda do pátio com o casaco de couro aberto, porque fechado ele não fecha mais: o peito pesado empurra "
    "a camisa de linho para a frente e repuxa o tecido entre os botões, e a cada passo largo o volume acompanha meio tempo "
    "atrasado, firme contra o pano. O cinto das duas facas aperta a cintura estreita logo abaixo, e é ali que se vê o tamanho "
    "do resto. Tem 1,72 m de ombros de quem carrega fardo e coxas de estrada, que esticam a calça quando ela para de pernas "
    "abertas, peso nos calcanhares. A pele é morena-clara, curtida de sol nos antebraços, com o pó do caminho na dobra do "
    "pulso. O rosto é largo nas maçãs, o queixo curto, as sobrancelhas grossas e retas sobre olhos castanhos, a boca larga "
    "que não sorri à toa. As orelhas de cão caem castanhas sobre o cabelo cortado na altura do queixo, e a esquerda cai mais, "
    "pelo talho antigo em V na ponta. Debaixo do olho direito, três sardas escuras em fila. Ela coça a sarda do meio com o "
    "polegar, como faz quando vai pedir alguma coisa.")


def out(*a):
    print(*a, flush=True)


def new(inp, typ):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        cli.main(["turn", "new", PATH, "--input", inp, "--type", typ, "--json"])
    return json.loads(buf.getvalue())["data"]["turn"]


def apply(tid, **fields):
    c = Campaign.open(PATH)
    rel = f"turns/{tid}.json"
    t = c.load_copy(rel)
    t.update(fields)
    (c.root / rel).write_text(json.dumps(t, ensure_ascii=False, indent=2), encoding="utf-8")
    try:
        r = apply_turn(Campaign.open(PATH), tid)
        out(f"✅ {tid} aplicado; avisos: {sorted({w["code"] for w in r["warnings"]})}")
        for w in r["warnings"]:
            if w["code"] == "PORTRAIT_MARKS":
                out(f"   ⚠️ [PORTRAIT_MARKS] {w['message']}")
        return True
    except ValidationFailed as e:
        for x in e.report.errors:
            out(f"❌ [{x['code']}] {x['message'][:300]}")
        cli.main(["turn", "discard", PATH, tid])
        return False


def recap_lines(prefix):
    for line in memory.recap_text(memory.recap(Campaign.open(PATH))).splitlines():
        if line.startswith(prefix):
            out("   " + line[:420])


out("## 1. OOC da leva 97 (turno meta)")
apply(new("OOC: leva 97 — as contas da fama", "meta.ooc"), player_input="", resolution="migração da leva 97", rumors=[
    {"rumor": "R0006", "as": "Quincy"}, {"rumor": "R0008", "as": "Quincy"},
    {"rumor": "R0005", "fame_settled": "pago em names.Quincy no T000158, antes da divisão entre a casa e o rei (leva 97)"}])

out("\n## 2. O retcon que marca o tratado do Vale (E000357) como marco de arco")
apply(new("OOC: leva 98 — o tratado do Vale é marco de arco", "meta.retcon"), player_input="", resolution="errata do recado nº 31",
      event_amend=[{"event": "E000357", "field": "arc_milestone", "value": "fundacao",
                    "reason": "o Vale do Freixo cedido em soberania é o primeiro chão do Lichtreich (recado nº 31)"}])
chron = (Campaign.open(PATH).root / "memory" / "chronicle.md").read_text(encoding="utf-8").splitlines()
out("   crônica, linha nova: " + next(line for line in reversed(chron) if "Marco de arco" in line)[:300])

out("\n## 3. A Frida na prosa, com a ficha antiga (e a mantícora adiada)")
apply(new("Chamo a Frida.", "social.conversa"), mentions=["pc_dante", "npc_frida"], menu=MENU,
      narrative="Frida vem pelo pátio.\n\n1. Ir com Frida ver os povoados do Vale\n2. Perguntar a ela das facas novas\n"
                "3. Voltar ao Palácio\n4. Outra ação (descreva)",
      reward_deferred="a mantícora se paga no Palácio: a Coroa tem o que dar, e o vale está em guerra hoje")

out("\n## 4. A ficha da Frida cresce e o retrato sai pela regra nova")
c = Campaign.open(PATH)
prof = c.load(FRIDA)["profile"]
out("   build antes: " + prof["build"])
ops = [{"by": "gm", "op": "set", "file": FRIDA, "path": "profile.marks",
        "value": ["talho antigo em V na ponta da orelha esquerda, que a faz cair mais que a direita",
                  "três sardas escuras em fila sob o olho direito"]},
       {"by": "gm", "op": "set", "file": FRIDA, "path": "profile.build",
        "value": "Adulta de 1,72 m, ombros e braços firmes de quem carrega fardo, coxas de estrada; o peito pesado repuxa a camisa "
                 "de linho entre os botões e não deixa o casaco de couro fechar, e acompanha o passo largo meio tempo atrasado; "
                 "o cinto das duas facas aperta uma cintura estreita para tanto peso em cima."},
       {"by": "gm", "op": "set", "file": FRIDA, "path": "profile.appearance",
        "value": "Mulher bestial adulta de orelhas de cão caídas, castanhas; cabelo castanho liso cortado na altura do queixo, "
                 "solto; pele morena-clara curtida de sol nos antebraços; rosto largo nas maçãs, queixo curto, sobrancelhas "
                 "grossas e retas, olhos castanhos, boca larga; mãos de dedos curtos e calejados no lugar do cabo; casaco de "
                 "couro curtido pela chuva e duas facas curtas no cinto."}]
apply(new("Olho para ela enquanto ela chega.", "social.conversa"), mentions=["pc_dante", "npc_frida"], menu=MENU,
      state_changes=ops, narrative=PORTRAIT + "\n\n1. Ir com Frida ver os povoados do Vale\n2. Perguntar a ela das facas novas\n"
                                             "3. Voltar ao Palácio\n4. Outra ação (descreva)")
out("   retrato narrado:\n\n> " + PORTRAIT + "\n")
out("   'extremamente' na ficha nova: " + str("extremamente" in json.dumps(Campaign.open(PATH).load(FRIDA)["profile"], ensure_ascii=False)))

out("\n## 5. Turnos de cena até o 🎁 do tratado aparecer")
for i in range(12):
    if any("E000357" in d["event"] for d in memory.recap(Campaign.open(PATH)).get("rewards_due") or []):
        break
    apply(new("Sigo.", "explore.observar"), menu=MENU,
          narrative="Dante segue.\n\n1. Ir com Frida ver os povoados do Vale\n2. Perguntar a ela das facas novas\n3. Voltar ao Palácio\n"
                    "4. Outra ação (descreva)")
recap_lines("🎁")
