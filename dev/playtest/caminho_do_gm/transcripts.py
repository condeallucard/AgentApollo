"""Caminho do GM por mensagem do jogador nos transcripts SESSÃO (dedup por tool_use_id).

Uso: python3 transcripts.py ~/.claude/projects/<projeto> <saida play.json>  (depois alvos.py, saltos.py e estado.py <play.json>)
"""
import json, re, sys, collections
from pathlib import Path

D, OUT = Path(sys.argv[1]), Path(sys.argv[2])

def title(p):
    t = None
    for line in p.open(encoding="utf-8", errors="replace"):
        if '"customTitle"' in line:
            try:
                t = json.loads(line).get("customTitle") or t
            except Exception:
                pass
    return t

def text_of(c):
    if isinstance(c, str):
        return c
    if isinstance(c, list):
        return "\n".join(x.get("text", "") for x in c if isinstance(x, dict))
    return ""

RULE = re.compile(r"(universes/[^ \"']*/(rules|policies|canon|adaptation)\b|\bgm/[a-z_]+\.md|\bagents/|\.agents/skills|\.claude/skills|AGENTS\.md|docs/|engine/)")
CAMP = re.compile(r"campaigns/")
CODE = re.compile(r"\b([A-Z][A-Z0-9]+(?:_[A-Z0-9]+)+)\b")

def classify(name, inp):
    if name == "Read":
        fp = (inp.get("file_path") or "").replace("\\", "/")
        if CAMP.search(fp) and "/gm/" not in fp.split("campaigns/")[-1]:
            return "estado_leitura", fp
        if RULE.search(fp) or fp.endswith(".md"):
            return "regra_leitura", fp
        return "outro", fp
    if name in ("Grep", "Glob"):
        path = (inp.get("path") or "").replace("\\", "/")
        if CAMP.search(path):
            return "estado_busca", f"{inp.get('pattern')} @ {path}"
        return "regra_busca", f"{inp.get('pattern')} @ {path}"
    if name in ("Bash", "PowerShell"):
        cmd = inp.get("command", "").replace("\\", "/")
        kinds = []
        if "--help" in cmd or " -h " in cmd:
            kinds.append("help")
        if re.search(r"\b(grep|rg|Select-String)\b", cmd):
            tgt = cmd.split("grep", 1)[-1] if "grep" in cmd else cmd
            kinds.append("regra_busca" if RULE.search(tgt) and not CAMP.search(tgt) else "estado_busca")
        if re.search(r"\b(cat|sed -n|head|Get-Content|json\.load\(open)\b", cmd) and RULE.search(cmd) and not "-m engine" in cmd:
            kinds.append("regra_leitura")
        if "-m engine" in cmd:
            kinds.append("engine")
        return ",".join(kinds) or "shell", cmd
    return name, ""

seen = set()
turns = []  # cada mensagem do jogador
files = sorted((p for p in D.glob("*.jsonl") if (title(p) or "").startswith("SESS")), key=lambda p: p.stat().st_mtime)
for p in files:
    uses = {}
    cur = None
    for line in p.open(encoding="utf-8", errors="replace"):
        try:
            o = json.loads(line)
        except Exception:
            continue
        m = o.get("message") or {}
        cont = m.get("content")
        if o.get("type") == "user" and (isinstance(cont, str) or (isinstance(cont, list) and any(isinstance(x, dict) and x.get("type") == "text" for x in cont))):
            txt = cont if isinstance(cont, str) else " ".join(x.get("text", "") for x in cont if isinstance(x, dict) and x.get("type") == "text")
            if txt.startswith("<") and ("system-reminder" in txt[:40] or "command-" in txt[:30] or "local-command" in txt[:40]):
                continue
            uid = o.get("uuid")
            if uid in seen:
                cur = None
                continue
            seen.add(uid)
            cur = {"file": p.stem[:8], "ts": o.get("timestamp"), "msg": txt[:160], "calls": [], "applied": [], "refused": []}
            turns.append(cur)
            continue
        if not isinstance(cont, list) or cur is None:
            continue
        for it in cont:
            if not isinstance(it, dict):
                continue
            if it.get("type") == "tool_use":
                if it["id"] in seen:
                    continue
                seen.add(it["id"])
                uses[it["id"]] = (it.get("name"), it.get("input") or {})
            elif it.get("type") == "tool_result":
                u = uses.pop(it.get("tool_use_id"), None)
                if not u:
                    continue
                name, inp = u
                kind, what = classify(name, inp)
                out = text_of(it.get("content"))
                err = bool(it.get("is_error")) or "Exit code" in out[:40]
                rec = {"kind": kind, "what": what[:400], "err": err}
                if "engine" in kind:
                    rec["verb"] = re.findall(r"-m engine\s+(\w[\w-]*)", what)
                    codes = sorted(set(CODE.findall(out)))
                    rec["codes"] = codes
                    if re.search(r"-m engine\s+apply", what):
                        if re.search(r"(✅|aplicado|applied)", out) and not err:
                            cur["applied"].append(what)
                        else:
                            cur["refused"].append(codes)
                    rec["out"] = out[:600]
                    if re.search(r"(usage:|invalid choice|unrecognized arguments|error: argument|are required)", out) and "--help" not in what:
                        rec["usage_error"] = out[out.find("usage:"):][:240] if "usage:" in out else out[:240]
                cur["calls"].append(rec)

agg = collections.Counter()
per_kind_files = collections.Counter()
help_verbs = collections.Counter()
usage_err = []
refused_codes = collections.Counter()
play = [t for t in turns if t["calls"]]
for t in play:
    for c in t["calls"]:
        for k in c["kind"].split(","):
            agg[k] += 1
        if "regra_leitura" in c["kind"] or "regra_busca" in c["kind"]:
            per_kind_files[c["what"][:120]] += 1
        if "help" in c["kind"]:
            v = re.search(r"-m engine\s+(\w[\w-]*(?:\s+(?:new|add|search|get))?)", c["what"])
            help_verbs[v.group(1) if v else c["what"][:60]] += 1
        if c.get("usage_error"):
            usage_err.append((t["file"], t["ts"], c["what"][:200], c["usage_error"][:200]))
    for codes in t["refused"]:
        for cd in codes:
            refused_codes[cd] += 1
    agg["applied"] += len(t["applied"])
    agg["refused_apply"] += len(t["refused"])

game = [t for t in play if t["applied"]]
def s(t, k):
    return sum(1 for c in t["calls"] if k in c["kind"])
print("mensagens do jogador com ferramenta:", len(play), "| com apply aplicado:", len(game))
print("totais:", dict(agg))
for k in ("regra_leitura", "regra_busca", "help", "estado_busca", "estado_leitura", "engine"):
    vals = sorted(s(t, k) for t in game)
    if vals:
        print(f"  {k:15s} por turno jogado: média {sum(vals)/len(vals):.2f}  mediana {vals[len(vals)//2]}  máx {vals[-1]}  turnos com ≥1: {sum(1 for v in vals if v)}")
print("\n--help por verbo:")
for v, n in help_verbs.most_common(30):
    print(f"  {n:3d} {v}")
print("\nerros de uso (sem --help):", len(usage_err))
for r in usage_err[:30]:
    print("  ", r)
print("\ncódigos nos apply recusados:")
for c, n in refused_codes.most_common(40):
    print(f"  {n:3d} {c}")
print("\nregra lida/buscada (top 60):")
for w, n in per_kind_files.most_common(60):
    print(f"  {n:3d} {w}")
OUT.write_text(json.dumps(play, ensure_ascii=False, indent=0), encoding="utf-8")
