"""Acrescenta um turno ao transcript do piloto. Uso: python tr.py <n> <Tcopia> <narr> "<bastidores>" [placar]
O texto do jogador fica em narr/P<n>.txt; a narração em narr/<narr>.md."""
import re, sys
from pathlib import Path
SP = Path(__file__).resolve().parent
TR = Path(r"C:\Users\Daniel\OneDrive\Documentos\MUSHOKU TENSEI RPG\dev\playtest\rodada3\transcript.md")
n, tid, nar, bast = sys.argv[1:5]
player = (SP / "narr" / f"P{int(n):02d}.txt").read_text(encoding="utf-8").strip()
seen = (SP / "narr" / f"{nar}.md").read_text(encoding="utf-8").strip() if nar != "-" else "(sem narração: resposta OOC)"
quoted = "\n".join("> " + l if l else ">" for l in player.splitlines())
block = f"\n---\n\n## T{int(n):02d} · `{tid}`\n\n### Jogador\n\n{quoted}\n\n### Mestre → jogador\n\n{seen}\n\n*Bastidores: {bast}*\n"
t = TR.read_text(encoding="utf-8")
if len(sys.argv) > 5:
    t = re.sub(r"\*\*Placar:\*\*[^\n]*", "**Placar:** " + sys.argv[5], t, count=1)
TR.write_bytes((t.rstrip("\n") + "\n" + block).encode("utf-8"))
print("ok", len(block))
