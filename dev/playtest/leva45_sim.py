"""Simulação jogada da leva 45 (mestrar com motivo: patrono por gatilho, reação com estímulo, voz da ficha no 🫂) em
CÓPIAS ISOLADAS (o workspace real não é tocado):

1. Antes: os últimos turnos reais da klein_caelwyn (T000214–T000226), com o fecho de cada um e o PATRON_CLOSING.
2. Depois: a klein no T000226 (pajem no batente), o jogador escolhe a opção 1 (o doce e ir com o pajem). O GM joga o
   T000227 pela regra nova: o turn new mostra a voz de cada NPC e a régua 🌌 nova; o montador recusa o K errado e o
   🫂 de quem entra mostra a intenção gravada do Ulrich ("começando por Karl"), que a primeira versão contrariava.
3. Replay do PATRON_CLOSING nos últimos 60 turnos da klein e da dante (origin/mestre-grokbot).

Rodar: python dev/playtest/leva45_sim.py   → transcript em dev/playtest/leva45/transcript.md
"""
from __future__ import annotations

import io
import os
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from driver import REPO, sandbox  # noqa: E402

HERE = Path(__file__).resolve().parent / "leva45"
INPUT = 'Pegar um doce de mel do prato e ir com o pajem agora: "Vamos. Você come no caminho? Não? Então eu como os dois."'


def engine(root: Path, *args: str, stdin: str | None = None) -> str:
    out = subprocess.run([sys.executable, "-m", "engine", *args], cwd=root, input=stdin, capture_output=True, text=True,
                         encoding="utf-8", env={**os.environ, "RPG_ROOT": str(root), "PYTHONIOENCODING": "utf-8"})
    return (out.stdout + out.stderr).strip()


def closings(root: Path, cid: str, last: int) -> list[dict]:
    """Por turno auditado: o fecho (2 últimos parágrafos de prosa) e o PATRON_CLOSING, se houve."""
    code = ("import json,os,sys; from engine.campaign import Campaign; from engine.narration import audit, _prose;"
            f"c=Campaign.open('{cid}'); rep=audit(c, last={last}); out=[]\n"
            "for t in rep['turns']:\n"
            "    ch=[x for x in t['checks'] if x['code']=='PATRON_CLOSING']\n"
            "    out.append({'turn': t['turn'], 'closing': ch[0] if ch else None,"
            " 'tail': _prose(c.load('turns/'+t['turn']+'.json').get('narrative') or '')[-2:]})\n"
            "print(json.dumps(out, ensure_ascii=False))")
    out = subprocess.run([sys.executable, "-c", code], cwd=root, capture_output=True, text=True, encoding="utf-8",
                         env={**os.environ, "RPG_ROOT": str(root), "PYTHONIOENCODING": "utf-8"})
    import json
    return json.loads(out.stdout)


def main() -> None:
    md = ["# Leva 45: simulação jogada (mestrar com motivo)", ""]
    root = sandbox("leva45")
    shutil.rmtree(root / "universes/mushoku_tensei/source", ignore_errors=True)
    shutil.copytree(REPO / "campaigns/klein_caelwyn", root / "campaigns/klein_caelwyn")

    md += ["## 1. Antes: os últimos turnos reais da klein (o fecho de cada um)", ""]
    for t in closings(root, "klein_caelwyn", 13):
        if not t["tail"]:
            continue
        flag = "" if not t["closing"] else (" · ✅ patrono fecha (dentro do limite)" if t["closing"]["ok"] else " · ⚠️ PATRON_CLOSING")
        md += [f"**{t['turn']}**{flag}", "", *[f"> {p}" for p in t["tail"]], ""]

    md += ["## 2. Depois: o T000227 jogado pela regra nova", "", f"> O jogador (opção 1 do T000226): {INPUT}", "",
           "### turn new (o que o GM via antes de narrar)", "", "```"]
    shown, block = [], False
    for ln in engine(root, "turn", "new", "klein_caelwyn", "--input", INPUT).splitlines():
        block = ln.startswith(("🌌", "🫂")) or (block and ln.startswith("   "))  # a régua do patrono e o 🫂, sem o resto
        shown += [ln] if block else []
    md += shown + ["```", ""]
    pieces = (HERE / "T000227_pecas.txt").read_text(encoding="utf-8").replace("{DIR}", HERE.as_posix())
    second = (HERE / "T000227_pecas_2.txt").read_text(encoding="utf-8")  # quem entra decide no lote seguinte (NPC_ENTERING_UNREAD)
    md += ["### turn add, apply e auditoria", "", "```", engine(root, "turn", "add", "klein_caelwyn", stdin=pieces),
           engine(root, "turn", "add", "klein_caelwyn", stdin=second),
           engine(root, "apply", "klein_caelwyn", "T000227"), engine(root, "narration", "klein_caelwyn", "--turn", "T000227"),
           "```", "", "### A narração", "", (HERE / "T000227_narrativa.md").read_text(encoding="utf-8"), ""]

    dante = sandbox("leva45_dante")
    shutil.rmtree(dante / "universes/mushoku_tensei/source", ignore_errors=True)
    tar = subprocess.run(["git", "archive", "origin/mestre-grokbot", "campaigns/dante_silverhawk"], cwd=REPO, capture_output=True)
    tarfile.open(fileobj=io.BytesIO(tar.stdout)).extractall(dante, filter="data")
    md += ["## 3. Replay do PATRON_CLOSING (últimos 60 turnos auditados)", ""]
    for name, r, cid in (("klein (Claude)", root, "klein_caelwyn"), ("dante (Grok)", dante, "dante_silverhawk")):
        res = closings(r, cid, 60)
        closes = [t["turn"] for t in res if t["closing"]]
        warns = [t["turn"] for t in res if t["closing"] and not t["closing"]["ok"]]
        md.append(f"- {name}: o patrono fecha {len(closes)} turnos; aviso em {len(warns)} ({', '.join(warns[:8])}{'…' if len(warns) > 8 else ''})")
    md += ["", "## 4. O que a simulação pegou (na primeira versão do T000227, jogada à mão)", "",
           "- O montador recusou a lembrança errada do Osric (K1374 é do Ulrich; a dele é K1373) e o `perceived` em texto.",
           "- **Incoerência do GM:** a primeira versão fazia o Ulrich esconder qual guarda falou com o templário. O 🫂 de "
           "quem entra mostrou a intenção gravada dele, \"revistar a porta norte com o Guardião, começando por Karl\": "
           "refeito, ele aponta com a bengala, sem dizer o nome alto (a outra intenção: trocar a guarda em silêncio).",
           "- O terceiro guarda ganhou ficha (`npc_karl`) antes de ser descrito (persistir antes de narrar), e o laço do "
           "Ulrich com ele foi gravado (`NPC_TIE_UNRECORDED`).",
           "- Limite conhecido: a fala do patrono num parágrafo sem o nome dele não conta como fecho (T000221)."]
    (HERE / "transcript.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print(f"transcript: {HERE / 'transcript.md'}")


if __name__ == "__main__":
    main()
