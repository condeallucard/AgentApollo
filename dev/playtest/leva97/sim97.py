import sys, json, io, contextlib, os
sys.path.insert(0, os.environ["RPG_ROOT"])
from engine import cli
from engine.campaign import Campaign
from engine.apply import apply_turn, ValidationFailed

PATH = sys.argv[1]
def new(inp, typ="social.conversa"):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        cli.main(["turn", "new", PATH, "--input", inp, "--type", typ, "--json"])
    d = json.loads(buf.getvalue())["data"]
    return d
def apply(tid, **fields):
    c = Campaign.open(PATH)
    rel = f"turns/{tid}.json"
    t = c.load_copy(rel); t.update(fields)
    (c.root / rel).write_text(json.dumps(t, ensure_ascii=False, indent=2), encoding="utf-8")
    c = Campaign.open(PATH)
    try:
        r = apply_turn(c, tid)
        print(f"✅ {tid} aplicado; avisos: {[w['code'] for w in (getattr(r, 'warnings', None) or r.__dict__.get('warnings') or [])]}")
        return True
    except ValidationFailed as e:
        for x in e.report.errors: print(f"❌ [{x['code']}] {x['message'][:400]}")
        return False

if __name__ == "__main__":
    step = sys.argv[2]
    MENU = {"options": ["Descer ao vale e contar as wyverns", "Mandar Gerard pelo flanco", "Esperar o arauto da Coroa"], "free": "4. Outra ação (descreva)"}
    NARR = "Dante olha a encosta do vale.\n\n1. Descer ao vale e contar as wyverns\n2. Mandar Gerard pelo flanco\n3. Esperar o arauto da Coroa\n4. Outra ação (descreva)"
    if step == "plain":
        d = new("Olho o vale antes de descer.", "explore.observar")
        print("turn new:\n" + "\n".join(l for l in d.get("text", "").splitlines() if l.startswith(("🎁", "📢"))) if d.get("text") else json.dumps({k: d.get(k) for k in ("rewards_due", "fame_due")}, ensure_ascii=False)[:1200])
        apply(d["turn"], narrative=NARR, menu=MENU)
    if step == "ooc":
        d = new("OOC: leva 97 — conta da fama casa × rei e rumores sem nome", "meta.ooc")
        apply(d["turn"], player_input="", rumors=[
            {"rumor": "R0006", "as": "Quincy"}, {"rumor": "R0008", "as": "Quincy"},
            {"rumor": "R0005", "fame_settled": "pago em names.Quincy no T000158, antes da divisão entre a casa e o rei (leva 97)"}],
            resolution="migração da leva 97: R0006 e R0008 falam da casa (os Quincy); R0005 já pagou no Quincy")
    if step == "defer":
        d = new("Olho o vale antes de descer.", "explore.observar")
        apply(d["turn"], narrative=NARR, menu=MENU, reward_deferred="a mantícora se paga no Palácio: a Coroa tem o que dar, e o vale está em guerra hoje")
    if step == "text":
        cli.main(["turn", "new", PATH, "--input", "Desço.", "--type", "explore.observar"])
    if step == "klein_ooc":
        d = new("OOC: leva 97 — rumores do Wyn sem nome", "meta.ooc")
        apply(d["turn"], player_input="", rumors=[{"rumor": "R0014", "as": "Wyn"}, {"rumor": "R0015", "as": "Wyn"}],
              resolution="migração da leva 97: R0014 e R0015 falam do Wyn")
