"""Roda a suíte em paralelo, um processo por arquivo de teste (só biblioteca padrão).

    python3 tests/paralelo.py              # a suíte inteira, um processo por núcleo
    python3 tests/paralelo.py test_combat.py -j 4

Cada teste já tem o próprio sandbox e o próprio RPG_ROOT (``support.py``), então os arquivos não se enxergam.
Mesmo veredito de ``python3 -m unittest discover -s tests``: sai com 1 se algum arquivo falhar e mostra a saída dele.
"""

from __future__ import annotations

import argparse
import os
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(path: Path) -> tuple[str, int, str, float]:
    t = time.perf_counter()
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    out = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", str(HERE), "-p", path.name],
                         cwd=HERE.parent, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return path.name, out.returncode, out.stderr, time.perf_counter() - t


def main() -> int:
    ap = argparse.ArgumentParser(description="suíte em paralelo, um processo por arquivo")
    ap.add_argument("pattern", nargs="?", default="test_*.py")
    ap.add_argument("-j", type=int, default=os.cpu_count() or 4, help="processos ao mesmo tempo (padrão: núcleos)")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # como o engine/cli.py: o console do Windows não é UTF-8
    # o maior primeiro: o último a terminar não é o mais lento
    files = sorted(HERE.glob(a.pattern), key=lambda p: p.stat().st_size, reverse=True)
    if not files:
        print(f"nenhum arquivo em tests/ casa com {a.pattern}")
        return 1
    t0, ran, failed = time.perf_counter(), 0, []
    with ThreadPoolExecutor(a.j) as pool:
        for fut in as_completed([pool.submit(run, p) for p in files]):
            name, code, err, secs = fut.result()
            n = int(m.group(1)) if (m := re.search(r"Ran (\d+) tests?", err)) else 0
            ran += n
            print(f"{'ok ' if code == 0 else 'FALHOU'} {name:28s} {n:4d} testes {secs:6.1f}s", flush=True)
            if code:
                failed.append((name, err))
    for name, err in failed:
        print(f"\n===== {name}\n{err}")
    print(f"\n{ran} testes em {len(files)} arquivos, {time.perf_counter() - t0:.1f}s: "
          f"{'OK' if not failed else 'FALHOU em ' + ', '.join(n for n, _ in failed)}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
