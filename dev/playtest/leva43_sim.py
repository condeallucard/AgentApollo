"""Simulação jogada da leva 43 (achados do Grok Bot, dante_silverhawk T000200–T000202, e a pesquisa externa do Chief) em
CÓPIAS ISOLADAS (o workspace real não é tocado):

1. klein_caelwyn no T000226, copiada do disco vivo: o jogador escolhe a opção 5 (mandar dizer ao conde), o turn new traz o
   📇 de Ulrich, que está no palácio; o Dev é o GM pelos mesmos comandos do SESSÃO (turn new → turn add → apply). Antes, o
   retomar avisa que o cursor da mesa é mais velho que o último turno.
2. dante_silverhawk no T000200 (5be88d1): o retcon do T000201 refeito como o Grok o gravou; o AMEND_KNOWLEDGE aponta o
   K1539 da Greta e o K1214 do Hugo, que seguiram "frio".
3. dante_silverhawk no 85bac91 (T000204): o retcon do recado da leva 43 (retira K1539, K1214, K1227 e K1228; o saber certo
   do Hugo) passa e a campanha valida.

Rodar: python dev/playtest/leva43_sim.py   → transcript em dev/playtest/leva43/transcript.md
"""
from __future__ import annotations

import io
import json
import os
import shlex
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from driver import REPO, sandbox  # noqa: E402

OUT = REPO / "dev" / "playtest" / "leva43"
OUT.mkdir(exist_ok=True)
LOG: list[str] = []


def run(root: Path, *args: str) -> str:
    env = {**os.environ, "PYTHONIOENCODING": "utf-8", "RPG_ROOT": str(root)}
    r = subprocess.run([sys.executable, "-m", "engine", *args], cwd=root, capture_output=True, text=True, encoding="utf-8", env=env)
    return (r.stdout + r.stderr).strip()


def show(title: str, text: str) -> None:
    LOG.append(f"### {title}\n\n```\n{text}\n```\n")


def pick(out: str, *marks: str) -> str:
    keep, on = [], False
    for ln in out.splitlines():
        if ln.startswith(marks):
            on = True
        elif not ln.startswith(" "):
            on = False
        if on:
            keep.append(ln)
    return "\n".join(keep) or "(nenhum)"


def from_git(root: Path, rev: str, path: str) -> None:
    tar = subprocess.run(["git", "archive", rev, path], cwd=REPO, capture_output=True, check=True).stdout
    tarfile.open(fileobj=io.BytesIO(tar)).extractall(root)


def last_turn(camp: Path) -> str:
    return sorted(p.stem for p in (camp / "turns").glob("T*.json"))[-1]


def add(root: Path, cid: str, pieces: list[str]) -> str:
    f = root / "lote.txt"
    f.write_text("\n".join(pieces), encoding="utf-8")
    return run(root, "turn", "add", cid, f"@{f}")


# ================================================================ 1. klein: opção 5, com o conde fora da cena
K = "klein_caelwyn"
root = sandbox("leva43k")
shutil.copytree(REPO / "campaigns" / K, root / "campaigns" / K)
camp = root / "campaigns" / K
LOG.append("# Leva 43: simulação jogada\n\n## 1. klein_caelwyn no T000226 (cópia do disco vivo)\n")
show("retomar: o cursor da klein é de 22/10 e diz 'abrir a S0009'; a S0009 já tem quatro turnos", run(root, "retomar"))
scene = json.loads((camp / "scene.json").read_text(encoding="utf-8"))
LOG.append("Menu em aberto:\n\n" + "\n".join(f"{i}. {o}" for i, o in enumerate(scene["pending_menu"]["options"], 1))
           + "\n\n> O jogador escolhe **5**.\n")
out = run(root, "turn", "new", K, "--input", "5", "--type", "social.talk")
show("turn new: o 📇 traz o conde, que está no palácio (o 🫂 é de quem está no quarto; o 🏠, de quem está no solar)",
     pick(out, "🧭", "🫂", "🏠", "📇"))
header = next((ln.split(": ", 1)[1] for ln in out.splitlines() if ln.startswith("🧭")), "")
tid = last_turn(camp)
MENU = ["Sentar ao lado de Seraphine e estender o segundo doce: \"Você fez dois. Achei que um era seu.\"",
        "Comer de pé, depressa, e perguntar a Osric quanto o pajem leva até o palácio",
        "Perguntar baixo a Seraphine se o conde costuma mandar buscar alguém antes do sol",
        "Esperar o resto da casa descer e só então contar, leve, que o conde chamou",
        "Terminar o doce e sair pelos fundos rumo à porta norte antes do fim do desjejum"]
NARR = f"""{header}

O pajem ainda tinha orvalho no cabelo quando Klein sentou na beira da cama e esticou os braços até as costas estalarem.

— Diz ao conde que eu vou depois do desjejum — falou, e bocejou no meio da frase. — Com a família. Ele entende.

O menino abriu a boca, fechou, e olhou para Osric como quem pede socorro a um adulto de verdade. Osric não deu socorro nenhum: segurou a porta aberta e esperou. O pajem fez a reverência curta de quem tem cavalo amarrado lá embaixo e desceu a escada de dois em dois degraus, com o recado na boca e a cara de quem já sabe que o conde não vai gostar.

Klein tirou o guardanapo de linho de cima do prato. Pegou um doce de mel, olhou para o outro, pegou o outro também. A faixa preta ficou onde estava, sobre os olhos; para achar a escada ele não precisava dela, e o Infinito, ligado como sempre, deixou um palmo de nada entre o ombro dele e o batente quando passou.

No salão de baixo havia cheiro de pão quente e do sebo das velas da madrugada. Seraphine estava à mesa, de xale, com as duas mãos em volta de uma caneca. Ergueu os olhos para os dois doces na mão dele antes de erguê-los para o rosto.

Apeiron, em algum lugar atrás do pensamento dele, não disse nada. O silêncio tinha o peso de uma sobrancelha erguida.

""" + "\n".join(f"{i}. {o}" for i, o in enumerate(MENU, 1)) + "\n6. Outra ação (descreva)"
nf = root / "narr.md"
nf.write_text(NARR, encoding="utf-8")
pieces = [
    'event social "Klein manda o pajem dizer ao conde Ulrich que vai à porta norte depois do desjejum com a família, e desce à '
    'mesa" --actors pc_klein --witnesses npc_osric --location loc_solar_caelwyn --importance 3',
    'schedule +0 "O pajem chega ao Palácio de Prata com o recado do Guardião: ele vai à porta norte depois do desjejum" '
    '--at manhã --actors npc_ulrich --location loc_palacio_de_prata --importance 3',
    "set scene.present '[\"pc_klein\", \"npc_apeiron\", \"npc_osric\", \"npc_seraphine\"]'",
    'set scene.time_label "manhã do dia 18, salão do solar Caelwyn"',
    'set scene.situation "Desjejum no salão do solar Caelwyn; o pajem de Ulrich saiu a cavalo com o recado de que o Guardião vai '
    'à porta norte depois da mesa; Seraphine à mesa"',
    'set scene.last_image "Os dois doces de mel na mão de Klein e Seraphine olhando para eles antes do rosto dele"',
    "set time.advance_minutes 20",
    f"set narrative --from {nf.as_posix()}",
    "menu " + " ".join(shlex.quote(o) for o in MENU),
]
show("turn add (o lote do GM)", add(root, K, pieces))
show("apply", run(root, "apply", K, tid))
LOG.append("### A narração que o jogador lê\n\n" + NARR + "\n")
show("retomar depois do apply (o cursor segue velho até o /salvar regravá-lo)", pick(run(root, "retomar"), "- JOGO", "  ⚠️"))
run(root, "retomar", "--mode", "jogo", "--campaign", K, "--next", "Desjejum no salão, dia 18; servir o menu em aberto")
show("/salvar regrava o cursor: o aviso some", pick(run(root, "retomar"), "- JOGO", "  ⚠️"))

# ================================================================ 2. dante no T000200: o retcon do T000201 como o Grok gravou
D = "dante_silverhawk"
root = sandbox("leva43d")
from_git(root, "5be88d1", f"campaigns/{D}")
camp = root / "campaigns" / D
LOG.append("## 2. dante_silverhawk no T000200 (5be88d1): o retcon do T000201 refeito como o Grok o gravou\n")
grok = json.loads(subprocess.run(["git", "show", f"85bac91:campaigns/{D}/turns/T000201.json"], cwd=REPO, capture_output=True,
                                 check=True).stdout.decode("utf-8"))
run(root, "turn", "new", D, "--input", grok["player_input"] or "(retcon)", "--type", "meta.retcon")
tid = last_turn(camp)
af = root / "amend.json"
af.write_text(json.dumps(grok["event_amend"], ensure_ascii=False), encoding="utf-8")
out = add(root, D, [f"set event_amend --from {af.as_posix()}", f"set resolution {shlex.quote(grok.get('resolution') or 'errata')}",
                    "set menu null"])
show("turn add do retcon (só a errata do T000156 e do T000200, como no T000201)", pick(out, "⚠️", "AMEND", "❌", "✅", "📝"))
out = run(root, "apply", D, tid)
show("apply: o AMEND_KNOWLEDGE aponta os saberes que seguiram 'frio'", pick(out, "⚠️", "  - AMEND", "AMEND", "✅", "❌") if "AMEND_KNOWLEDGE" in out else out)

# ================================================================ 3. dante hoje: o retcon do recado
root = sandbox("leva43d2")
from_git(root, "85bac91", f"campaigns/{D}")
camp = root / "campaigns" / D
LOG.append("## 3. dante_silverhawk no T000204 (85bac91): o T000205 de novo, e o retcon do recado da leva 43\n")
said = ("Ouvir sem responder e perguntar o que mestre Ansgar quer com esse escrivão. Usar o CAR para fazê-lo contar por que "
        "Ansgar tem medo")
LOG.append(f"> O Daniel, no T000205: {said}\n")
run(root, "turn", "new", D, "--input", said, "--type", "social")
tid = last_turn(camp)
show("check do CAR 24 contra o criado sem ficha (antes: CHECK_UNASKED, sem 📐 nem ✨)",
     run(root, "check", D, "--actor", "pc_dante", "--skill", "persuasao", "--dc", "vs:comum", "--turn", tid,
         "--purpose", "fazer o criado contar por que Ansgar tem medo"))
show("o T000204 de novo: Percepção do CON 24 com CD 12 à mão (antes rolou 26)",
     run(root, "check", D, "--actor", "pc_dante", "--skill", "percepcao", "--dc", "12", "--turn", tid))
run(root, "turn", "discard", D, tid)
run(root, "turn", "new", D, "--input", "(retcon do recado da leva 43)", "--type", "meta.retcon")
tid = last_turn(camp)
why = {"K1539": ("npc_greta", "retcon:t227/t228 — o Rei pelo fio é astro, não frio (T000201)"),
       "K1214": ("npc_hugo", "retcon:t227/t228 e TR0005 — o Rei é astro, não frio, e o sangue liga só ao Rei (T000201, T000194)"),
       "K1227": ("pc_dante", "retcon:leva 40 — infância e maus-trato inventados; o certo é o K1229 (T000163)"),
       "K1228": ("npc_hugo", "retcon:leva 40 — infância e maus-trato inventados; o certo é o K1230 (T000163)")}
pieces = [f"set knowledge_changes {shlex.quote(json.dumps({'holder': h, 'retract': k, 'reason': r}, ensure_ascii=False))} --append"
          for k, (h, r) in why.items()]
pieces += ['know npc_hugo "Recebi o sangue do Rei: sinto o ar cheio de partículas que me respondem e sinto o Rei dentro de mim '
           'como um astro, uma estrela imensa e contida; a lealdade não se revoga; sou do Império da Luz" --about pc_dante '
           '--source witnessed --confidence high',
           'set resolution "Retira os saberes que seguiram o erro corrigido nos retcons T000163 e T000201"', "set menu null"]
show("turn add do retcon do recado", pick(add(root, D, pieces), "📝", "⚠️", "❌", "✅", "@k"))
show("apply", pick(run(root, "apply", D, tid), "✅", "❌", "⚠️", "  - "))
show("validate", pick(run(root, "validate", D), "✅", "❌"))
show("knows npc_hugo: o K1214 e o K1228 saíram", "\n".join(ln for ln in run(root, "knows", D, "npc_hugo").splitlines()
                                                        if any(k in ln for k in ("K1214", "K1228", "K1230", "astro"))) or "(nenhum)")

(OUT / "transcript.md").write_text("\n".join(LOG), encoding="utf-8")
print(f"transcript: {OUT / 'transcript.md'}")
