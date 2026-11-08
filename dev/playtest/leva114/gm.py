"""Sandbox da leva 114 (recado nº 35): roda o engine de antes ou de depois numa cópia de mesa e anota o transcript.

    python3 dev/playtest/leva114/gm.py <antes|depois> <cópia> <transcript.md> -- <args do engine>   ("@" = a cópia)
    python3 dev/playtest/leva114/gm.py <antes|depois> <cópia> <transcript.md> add <lote.json>
        o lote é uma lista de pedaços (cada um, lista de argumentos); {"narrative": "..."} vira set narrative --from
    python3 dev/playtest/leva114/gm.py nota <transcript.md> "<texto>"

O engine de antes é o do commit 689c46eb (git archive, em LEVA114_ANTES); o de depois, este worktree. Nunca a mesa ao vivo.
"""

import json
import os
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve()
ENGINES = {"depois": HERE.parents[3], "antes": Path(os.environ.get("LEVA114_ANTES", ""))}


def run(label: str, copy: str, out: str, args: list[str], shown: str | None = None) -> int:
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    env.pop("RPG_ROOT", None)
    res = subprocess.run([sys.executable, "-m", "engine", *args], cwd=ENGINES[label], env=env, capture_output=True,
                         text=True, encoding="utf-8")
    text = (res.stdout + res.stderr).strip()
    with open(out, "a", encoding="utf-8") as fh:
        fh.write(f"\n```text\n$ engine {shown or ' '.join(a if a != copy else '<c>' for a in args)}\n{text}\n```\n")
    print(text)
    return res.returncode


def main() -> None:
    if sys.argv[1] == "nota":
        with open(sys.argv[2], "a", encoding="utf-8") as fh:
            fh.write(f"\n{sys.argv[3]}\n")
        return
    label, copy, out = sys.argv[1:4]
    if sys.argv[4] == "add":
        lines, seen = [], []
        for piece in json.loads(Path(sys.argv[5]).read_text(encoding="utf-8")):
            if isinstance(piece, dict):
                fd, path = tempfile.mkstemp(suffix=".txt")
                os.write(fd, piece["narrative"].encode("utf-8"))
                os.close(fd)
                seen.append("set narrative <<narração\n" + piece["narrative"] + "\nnarração")
                piece = ["set", "narrative", "--from", path]
            else:
                seen.append(shlex.join(piece))
            lines.append(shlex.join(piece))
        fd, path = tempfile.mkstemp(suffix=".txt")
        os.write(fd, "\n".join(lines).encode("utf-8"))
        os.close(fd)
        shown = "turn add <c> <<lote\n" + "\n".join(seen) + "\nlote"
        sys.exit(run(label, copy, out, ["turn", "add", copy, f"@{path}"], shown))
    args = [copy if a == "@" else a for a in sys.argv[sys.argv.index("--") + 1:]]
    sys.exit(run(label, copy, out, args))


if __name__ == "__main__":
    main()
