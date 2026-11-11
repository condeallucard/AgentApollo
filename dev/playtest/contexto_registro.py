"""Estima os bytes que cada chamada de um registro do Cursor pôs no contexto do Mestre (leva 132).

    python3 dev/playtest/contexto_registro.py <registro.jsonl> <cópia com RPG_ROOT>

O registro do Cursor guarda o comando e os argumentos, não a saída: cada Read e Grep é repetido sobre os arquivos de
hoje e só os comandos de leitura do engine são rodados de novo, na cópia. As fases (retomada, T14...) são do registro
da leva 132: troque os índices em `ph` para outro registro."""
import json, os, re, subprocess, sys, fnmatch
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
COPY = Path(sys.argv[2])
rows = [json.loads(l) for l in open(sys.argv[1], encoding="utf-8") if l.strip()]


def rel(p):
    p = p.replace("/", "\\")
    i = p.lower().find("tensei rpg")
    return p[i + 11:].lstrip("\\") if i >= 0 else None


def read(inp):
    r = rel(inp["path"])
    f = REPO / r if r else Path(inp["path"])
    if not f.is_file():
        return 0, "ausente"
    lines = f.read_text(encoding="utf-8", errors="replace").splitlines(True)
    off = max(int(inp.get("offset", 1)) - 1, 0)
    lim = inp.get("limit")
    part = lines[off: off + lim] if lim else lines
    return sum(len(x.encode("utf-8")) + 8 for x in part), r  # +8: número da linha


def grep(inp):
    r = rel(inp.get("path", "")) if inp.get("path") else ""
    base = REPO / r if r is not None else Path(inp["path"])
    try:
        pat = re.compile(inp["pattern"], re.I if inp.get("-i") else 0)
    except re.error:
        return 0, "regex"
    files = [base] if base.is_file() else [p for p in base.rglob("*") if p.is_file() and ".git" not in p.parts
                                            and "worktrees" not in p.parts and "__pycache__" not in p.parts]
    g = inp.get("glob")
    if g:
        globs = [g]
        m = re.match(r"(.*)\{(.*)\}(.*)", g)
        if m:
            globs = [m.group(1) + x + m.group(3) for x in m.group(2).split(",")]
        files = [p for p in files if any(fnmatch.fnmatch(p.name, x) for x in globs)]
    A = int(inp.get("-A", 0))
    out = []
    for f in files:
        try:
            lines = f.read_text(encoding="utf-8").splitlines()
        except (UnicodeDecodeError, OSError):
            continue
        for i, line in enumerate(lines):
            if pat.search(line):
                out += [f"{f}:{j + 1}:{lines[j]}" for j in range(i, min(i + 1 + A, len(lines)))]
    hl = inp.get("head_limit")
    if hl:
        out = out[:hl]
    return sum(len(x.encode("utf-8")) + 1 for x in out), f"{len(out)} linhas"


SAFE = re.compile(r"^python -m engine (recap|status|validate|find|knows|retomar|turn new --help|turn add --help)\b")


def shell(inp):
    cmd = inp["command"]
    if not SAFE.match(cmd):
        return None, "não repetido"
    env = {**os.environ, "RPG_ROOT": str(COPY), "PYTHONIOENCODING": "utf-8"}
    args = cmd.split()[1:]
    out = subprocess.run([sys.executable, *args], cwd=REPO, env=env, capture_output=True, text=True, encoding="utf-8")
    return len((out.stdout + out.stderr).encode("utf-8")), "repetido"


tot = {}
phase = {}
report = []
for i, r in enumerate(rows):
    for c in r.get("message", {}).get("content", []):
        if c["type"] == "text":
            k = "texto do jogador" if r["role"] == "user" else "texto do Mestre"
            tot[k] = tot.get(k, 0) + len(c["text"].encode("utf-8"))
            continue
        if c["type"] != "tool_use":
            continue
        n, inp = c["name"], c["input"]
        if n == "Read":
            b, why = read(inp)
            r_ = rel(inp["path"]) or ""
            cat = ("Read engine/" if r_.startswith("engine") else "Read skill" if "skills" in r_ else
                   "Read regra/política/gm" if re.match(r"(universes|gm|agents|policies|docs|dev)", r_) else
                   "Read campanha" if "campaigns" in r_ else "Read outro")
        elif n == "Grep":
            b, why = grep(inp)
            r_ = rel(inp.get("path", "")) or ""
            cat = ("Grep engine/tests" if re.match(r"(engine|tests)", r_) or r_ == "" else
                   "Grep campanha" if "campaigns" in r_ else "Grep regra/gm" if r_ else "Grep fora do projeto")
        elif n == "Shell":
            b, why = shell(inp)
            cat = "Shell repetido" if b is not None else "Shell não repetido"
            b = b or 0
        else:
            b, why, cat = len(json.dumps(inp, ensure_ascii=False).encode("utf-8")), "input", f"{n} (input)"
        ph = "0 retomada" if i < 15 else "1 T14" if i < 75 else "2 T15" if i < 119 else "3 OOC" if i < 123 else "4 exportar"
        tot[cat] = tot.get(cat, 0) + b
        phase.setdefault(ph, {}).setdefault(cat, 0); phase[ph][cat] += b
        report.append((i, n, b, why, json.dumps(inp, ensure_ascii=False)[:110]))

for x in sorted(report, key=lambda x: -x[2])[:30]:
    print(f"{x[0]:4d} {x[1]:10s} {x[2]:7d} {x[3]:14s} {x[4]}")
print()
for k, v in sorted(tot.items(), key=lambda x: -x[1]):
    print(f"{k:24s} {v / 1024:7.1f} KB")
print(f"{'TOTAL estimado':24s} {sum(tot.values()) / 1024:7.1f} KB")

print()
for ph in sorted(phase):
    d = phase[ph]
    print(ph, f"{sum(d.values())/1024:.0f} KB:", ", ".join(f"{k} {v/1024:.0f}" for k, v in sorted(d.items(), key=lambda x: -x[1]) if v > 1024))
