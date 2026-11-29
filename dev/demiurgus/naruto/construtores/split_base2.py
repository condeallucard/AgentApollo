"""Leva C (complemento do T-016): sobe à base mais chaves de topo inteiras do MT, texto intocado, somando ao arquivo
da base que já existe. Uso: python split_base2.py <worktree> <arquivo>:<chave> ..."""
import json
import re
import sys
from pathlib import Path

dec = json.JSONDecoder()
WS = re.compile(r"\s*")
SRC = ("rpg_adaptation, Demiurgus T-017 (2026-11-28): regra do engine sem mundo, subida das regras do MT; todo universo "
       "herda e o universo só troca números e nomes")


def members(s):
    i = WS.match(s, 1).end()
    out = []
    while s[i] != "}":
        key, j = dec.raw_decode(s, i)
        j = WS.match(s, j).end()
        assert s[j] == ":"
        j = WS.match(s, j + 1).end()
        _, j = dec.raw_decode(s, j)
        k = WS.match(s, j).end()
        if s[k] == ",":
            k += 1
        start = s.rfind("\n", 0, i) + 1
        end = s.find("\n", k - 1) + 1 if s[k - 1] == "," else j
        out.append((key, start, end))
        i = WS.match(s, k).end()
    return out


def assemble(chunks):
    body = "".join(chunks).rstrip()
    body = body[:-1] if body.endswith(",") else body
    return "{\n" + body + "\n}\n"


root = Path(sys.argv[1])
want = {}
for arg in sys.argv[2:]:
    f, k = arg.split(":")
    want.setdefault(f, []).append(k)
for name, keys in want.items():
    mt_path = root / "universes/mushoku_tensei/rules" / f"{name}.json"
    base_path = root / "universes/_base/rules" / f"{name}.json"
    s = mt_path.read_text(encoding="utf-8")
    orig = json.loads(s)
    ms = members(s)
    assert all(k in [m[0] for m in ms] for k in keys), (name, keys)
    keep = [s[a:b] for key, a, b in ms if key not in keys]
    moved = [s[a:b] for key, a, b in ms if key in keys]
    if base_path.exists():
        bs = base_path.read_text(encoding="utf-8")
        old = [bs[a:b] for _k, a, b in members(bs)]
    else:
        old = [f'  "source": {json.dumps(SRC, ensure_ascii=False)},\n']
    old = [c if c.rstrip().endswith(",") else c.rstrip() + ",\n" for c in old]
    new_mt, new_base = assemble(keep), assemble(old + moved)
    d_mt, d_base = json.loads(new_mt), json.loads(new_base)
    assert {k: v for k, v in orig.items() if k not in keys} == d_mt
    assert all(d_base[k] == orig[k] for k in keys)
    mt_path.write_text(new_mt, encoding="utf-8", newline="\n")
    base_path.write_text(new_base, encoding="utf-8", newline="\n")
    print(name, "subiram", keys)
