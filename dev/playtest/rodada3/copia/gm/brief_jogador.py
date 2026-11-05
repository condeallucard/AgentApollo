"""Monta o que o jogador cego novo vê: só o que o jogador viu e disse (sem bastidores), como na retomada de 2026-11-02."""
import re
from pathlib import Path
REPO = Path(r"C:\Users\Daniel\OneDrive\Documentos\MUSHOKU TENSEI RPG\dev\playtest\rodada3")
GM = Path(__file__).resolve().parent
lines = (REPO / "transcript.md").read_text(encoding="utf-8").splitlines()


def section(start: str, stop_prefixes=("### ", "## ", "*Bastidores")) -> str:
    i = next(n for n, l in enumerate(lines) if l.startswith(start)) + 1
    out = []
    for l in lines[i:]:
        if l.startswith(stop_prefixes):
            break
        out.append(l)
    return "\n".join(out).strip()


def unquote(t: str) -> str:
    return "\n".join(re.sub(r"^> ?", "", l) for l in t.splitlines()).strip()


ret = (GM / "retomada.md").read_text(encoding="utf-8")
before = unquote("\n".join(l for l in ret.splitlines() if l.startswith(">")))
before = re.sub(r"^\*\*Anteriormente \(resumo do GM[^)]*\):\*\* ", "", before)
t07_lines = lines[next(n for n, l in enumerate(lines) if l.startswith("## T07")):]
t07 = "\n".join(t07_lines)
t07_gm = t07.split("### Mestre → jogador", 1)[1].split("*Bastidores", 1)[0].strip()

parts = ["[MESTRE · sessão zero, proposta]\n" + section("### Mestre → jogador · proposta"),
         "[VOCÊ · sessão zero]\n" + unquote(section("### Jogador")),
         "[MESTRE · anteriormente, T01–T06]\n" + before,
         "[MESTRE · T07]\n" + t07_gm]
for n, narr in zip(range(8, 13), ("T011", "T012", "T013", "T014", "T015")):
    parts.append(f"[VOCÊ · resposta ao T{n - 1:02d}]\n" + (GM / "narr" / f"P{n:02d}.txt").read_text(encoding="utf-8").strip())
    parts.append(f"[MESTRE · T{n:02d}]\n" + (GM / "narr" / f"{narr}.md").read_text(encoding="utf-8").strip())
parts.append("[VOCÊ · resposta ao T12]\n" + (GM / "narr" / "P13.txt").read_text(encoding="utf-8").strip())
parts.append("[MESTRE · T13]\n" + (GM / "narr" / "T017.md").read_text(encoding="utf-8").strip())
text = "\n\n---\n\n".join(parts)
(GM / "brief_jogador.txt").write_bytes(text.encode("utf-8"))
print(len(text), "chars")
