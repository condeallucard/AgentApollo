"""Reconta o registro arquivado sem executar engine, dados ou comandos do episódio.

Python padrão, qualquer host: python recalcular.py
Os três ramos condicionais não executados são uma revisão humana registrada
em medidas.json; o script não tenta interpretar PowerShell ou executar seu texto.
"""
import gzip
import json
import re
from pathlib import Path

p = Path(__file__).resolve().parent
m = json.loads((p / "medidas.json").read_text(encoding="utf-8"))
phase_by_call = {
    c["call_id"]: s["phase"]
    for s in m["master_segments"] for c in s["calls"]
}
totals = {k: {"declared": 0, "returned_text_bytes": 0} for k in
          ("sessao_zero", "jogo", "operacional")}
with gzip.open(p / "evidencias_cli.jsonl.gz", "rt", encoding="utf-8") as f:
    for line in f:
        r = json.loads(line)["payload"]
        phase = phase_by_call[r["call_id"]]
        if r["type"] in ("custom_tool_call", "function_call"):
            src = r.get("input", r.get("arguments", ""))
            totals[phase]["declared"] += len(re.findall(r"-m\s+engine\b", src))
        else:
            out = r.get("output", "")
            totals[phase]["returned_text_bytes"] += (
                len(out.encode("utf-8")) if isinstance(out, str) else
                sum(len(b.get("text", "").encode("utf-8")) for b in out)
            )
for t in totals.values():
    t["executed"] = t["declared"]
for skipped in m["conditional_execution_review"]["skipped"]:
    totals[phase_by_call[skipped["call_id"]]]["executed"] -= 1
names = {"sessao_zero": "session_zero", "jogo": "game", "operacional": "operational"}
for k, t in totals.items():
    expected = m["cost_summary"][names[k]]
    assert t["executed"] == expected["engine_commands"], (k, t, expected)
    assert t["returned_text_bytes"] == expected["returned_text_bytes"], (k, t, expected)
    t["KiB"] = t["returned_text_bytes"] / 1024
print(json.dumps(totals, ensure_ascii=False, indent=2))
print("Conferido: contagens e bytes coincidem com medidas.json; nenhum comando foi executado.")
