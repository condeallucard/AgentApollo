"""Atribui cada turno aplicado ao Mestre que o aplicou e mede o 'bonzinho' com a mesma régua."""
import json, re, glob, os, subprocess, collections
R = r"C:/Users/Daniel/OneDrive/Documentos/MUSHOKU TENSEI RPG"
H = os.path.expanduser("~")
AP = re.compile(r"engine[\\\"', ]+apply[\\\"', ]+(\w+)[\\\"', ]+(T\d{6})")
who = {}  # (camp, turn) -> mestre; a última fonte que aplicou ganha só se ainda não tem dono

def scan(paths, name):
    for f in paths:
        try: txt = open(f, encoding="utf-8", errors="ignore").read()
        except Exception: continue
        for camp, t in AP.findall(txt.replace("\\\"", "\"")):
            who.setdefault((camp, t), name)

scan(glob.glob(H + "/.claude/projects/C--Users-Daniel-OneDrive-Documentos-MUSHOKU-TENSEI-RPG/*.jsonl"), "Claude (app)")
scan(glob.glob(H + "/.codex/sessions/**/*.jsonl", recursive=True), "Codex")
scan(glob.glob(H + "/.cursor/projects/c-Users-Daniel-OneDrive-Documentos-MUSHOKU-TENSEI-RPG/agent-transcripts/**/*.jsonl", recursive=True), "Grok (Cursor)")

def git(*a): return subprocess.run(["git", "-C", R, *a], capture_output=True, text=True, encoding="utf-8").stdout

# nuvem: turno criado num commit de autor Claude
for line in git("log", "--all", "--author=Claude", "--diff-filter=A", "--name-only", "--format=", "--", "campaigns/*/turns/*.json").split():
    m = re.match(r"campaigns/(\w+)/turns/(T\d{6})\.json", line)
    if m: who.setdefault((m.group(1), m.group(2)), "Claude (nuvem)")

def turns(camp, ref=None):
    if ref is None:
        for f in sorted(glob.glob(f"{R}/campaigns/{camp}/turns/T*.json")):
            yield json.load(open(f, encoding="utf-8"))
    else:
        for p in git("ls-tree", "-r", "--name-only", f"{ref}^{{commit}}", f"campaigns/{camp}/turns/").split():
            if p.endswith(".json"): yield json.loads(git("show", f"{ref}^{{commit}}:{p}"))

PUSH = re.compile(r"recus|nega|não aceita|não vai|exige|cobra|mente|esconde|trai|contra o|desconfia|ameaça|hesita|condiç|em troca|preço")
st = collections.defaultdict(collections.Counter)
src = [("dante_silbern", None), ("don_asura", None), ("klein_caelwyn", "arquivo/klein_caelwyn"), ("dante_silverhawk", "arquivo/mestre-grokbot")]
for camp, ref in src:
    for t in turns(camp, ref):
        if t.get("status") != "applied" or str(t.get("type", "")).startswith("meta"): continue
        m = "Grok (Bot)" if camp == "dante_silverhawk" else who.get((camp, t["turn"]), "?")
        s = st[m]; s["turnos"] += 1; s["camp:" + camp] += 1
        for d in t.get("npc_decisions") or []:
            s["npc"] += 1; s["npc_contra"] += bool(PUSH.search(json.dumps(d, ensure_ascii=False).lower()))
        for o in t.get("oracle") or []:
            a = str(o.get("answer")); s["orac"] += 1; s["orac_nao_mas"] += a.startswith("NÃO") or "mas" in a
        for r in t.get("rolls") or []:
            if r.get("degree"): s["teste"] += 1; s["teste_falha"] += r["degree"] in ("failure", "critical_failure", "auto_failure")
        for e in t.get("events") or []:
            s["eventos"] += 1
        s["fio_novo"] += sum(1 for c in t.get("state_changes") or [] if "thread" in json.dumps(c)[:200] and c.get("op") == "create")
        s["menu"] += 1 if t.get("menu") else 0
        s["kb_narr"] += len((t.get("narrative") or "").encode()) // 1024
pct = lambda a, b: f"{100*a//b}%" if b else "—"
print(f"{'Mestre':16} {'turnos':>6} {'NPC contra':>14} {'oráculo não/mas':>16} {'teste falha':>12} {'KB narr/turno':>13}  mesas")
for m, s in sorted(st.items(), key=lambda x: -x[1]["turnos"]):
    camps = ", ".join(f"{k[5:]} {v}" for k, v in s.items() if k.startswith("camp:"))
    print(f"{m:16} {s['turnos']:>6} {s['npc_contra']:>5}/{s['npc']:<4}{pct(s['npc_contra'], s['npc']):>5} "
          f"{s['orac_nao_mas']:>4}/{s['orac']:<4}{pct(s['orac_nao_mas'], s['orac']):>5}   "
          f"{s['teste_falha']:>3}/{s['teste']:<3}{pct(s['teste_falha'], s['teste']):>5} "
          f"{s['kb_narr']/max(1,s['turnos']):>10.1f}  {camps}")
