"""Simulação jogada da leva 92 (recado nº 27 do Designer: poder de outra obra com número) numa CÓPIA da dante_silbern
tirada do estado vivo do checkout principal (só leitura; o workspace real não é tocado). A luta aberta do T000161 segue.

M. O OOC: os números no Milagre, em Hoffnung e no Progresso; narrative_only nos traços que não têm número. Sem retcon do
   T000161: o dano daquela rodada fica, e os 75 que Gerard levou já contam no encontro (1 degrau).
R2. A rodada 2: o golem golpeia Gerard, que apara (Hoffnung: o golem leva ⌈1,5 × o próprio golpe⌉); Gerard golpeia o golem
    com o degrau (+1 acerto, +3d8); Pernida entra no corpo a corpo.
R3. O golem golpeia Pernida: a fonte fica gravada (O Progresso). R4: o mesmo golpe fere à metade.
L.  Rolf tenta conter Gerard sem saber o limite: LIMIT_UNKNOWN. O fato dito por Gerard (told) libera.
Z.  Gerard a 20 PV leva o golpe: o PV volta ao máximo e os degraus ficam.

Rodar: python dev/playtest/leva92_sim.py   → transcript em dev/playtest/leva92/transcript.md
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from driver import sandbox  # noqa: E402

HERE = Path(__file__).resolve().parent / "leva92"
CID = "dante_silbern"
LIVE = Path(subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=Path(__file__).resolve().parent,
                           capture_output=True, text=True).stdout.strip()).parent
WHY = "recado nº 27 do Designer (autor 2026-11-06): poder de outra obra com número"
ORDER = ["npc_golem_labirinto", "npc_pernida", "npc_rolf", "npc_frida", "npc_gerard"]
MENU = "menu 'Seguir pelo Elo' 'Ir pela sombra' 'Mandar Gerard recuar' 'Mandar Pernida prender' 'Voltar à panela'\n"

MILAGRE = {"grows_when_hurt": True, "revives_at_zero": True, "limits": [
    {"id": "congelar", "condition": "contido", "means": "congelado por inteiro (Hitsugaya, cap. 671)"},
    {"id": "prender", "condition": "contido", "means": "preso por algo que ele não rompe"},
    {"id": "auswahlen", "kills": True, "only": "pc_dante", "means": "o Auswählen do Rei (cap. 680)"}]}
HOFFNUNG = {"wounds_on_touch": "item_espada_gerard", "limits": [
    {"id": "parar_sem_ferir", "touch": True, "means": "parar a lâmina sem feri-la"},
    {"id": "congelar_lamina", "condition": "contido", "means": "a lâmina congelada por inteiro (cap. 671)"}]}
PROGRESSO = {"adapts_to_sources": True, "copies_on_touch": True, "limits": [
    {"id": "corte_em_camadas", "condition": "contido", "means": "os nervos cortados em camadas cortam o controle (Mayuri)"}]}
NARRATIVE_ONLY = {"npc_gerard": ["luz_quincy", "a_sombra_do_rei"], "npc_pernida": ["os_nervos", "luz_quincy", "a_sombra_do_rei"],
                  "pc_dante": ["mestre_de_todas_as_artes", "avaliacao", "crescimento_acelerado", "grimorio_da_alma",
                               "protecao_do_patrono", "auge_eterno", "linguas_desatadas"]}


def engine(root: Path, *args: str, stdin: str | None = None) -> str:
    out = subprocess.run([sys.executable, "-m", "engine", *args], cwd=root, input=stdin, capture_output=True, text=True,
                         encoding="utf-8", env={**os.environ, "RPG_ROOT": str(root), "PYTHONIOENCODING": "utf-8"})
    return (out.stdout + out.stderr).strip()


def ooc_pieces() -> str:
    """O OOC da dante, peça por peça (o mesmo texto vai ao autor no fechamento)."""
    put = lambda who, tid, mech: (f"op set {who} abilities.traits[id={tid}].mechanics '"  # noqa: E731
                                  + json.dumps(mech, ensure_ascii=False) + f"' --reason '{WHY}' --by rules\n")
    out = put("npc_gerard", "o_milagre", MILAGRE) + put("npc_gerard", "hoffnung", HOFFNUNG) + put("npc_pernida", "o_progresso", PROGRESSO)
    for who, ids in NARRATIVE_ONLY.items():
        out += "".join(f"op set {who} abilities.traits[id={t}].narrative_only true --reason '{WHY}' --by rules\n" for t in ids)
    return out


def main() -> None:
    root = sandbox("leva92")
    shutil.rmtree(root / "universes/mushoku_tensei/source", ignore_errors=True)
    shutil.copytree(LIVE / "campaigns" / CID, root / "campaigns" / CID)
    log = ["# Leva 92: poder de outra obra com número (simulação numa cópia da dante_silbern)", ""]

    shown: dict[str, list[str]] = {}

    def run(title: str, *args: str, stdin: str | None = None) -> str:
        out = engine(root, *args, stdin=stdin)
        if args[0] == "attack":  # o que o attack imprime vai na narração (as linhas 🎲 e ⚙️ que o jogador vê)
            shown.setdefault(args[args.index("--turn") + 1], []).append(out)
        log.extend([f"## {title}", "", "```", f"$ engine {' '.join(args)}", *([stdin.strip(), "---"] if stdin else []), out, "```", ""])
        HERE.mkdir(exist_ok=True)
        (HERE / "transcript.md").write_text("\n".join(log), encoding="utf-8")
        return out

    def new(text: str, kind: str) -> str:
        return json.loads(engine(root, "turn", "new", CID, "--input", text, "--type", kind, "--json"))["data"]["turn"]

    def close(tid: str, n: int, did: dict, text: str, extra: str = "") -> str:
        rnd = {"n": n, "turns": [{"actor": a, "did": did.get(a, "segura a posição")} for a in ORDER]}
        lines = "\n\n".join(shown.get(tid, []))  # o GM mostra o acerto e a apara com o 🎲, como no T000161
        lines = "\n".join(("🎲 " + x) if x.startswith(("🗡️", "🛡️")) and "=" in x else x for x in lines.splitlines())
        (root / "n.txt").write_text(text + "\n\n" + lines, encoding="utf-8")
        run(f"{tid}: o fecho da rodada", "turn", "add", CID, stdin=(
            extra + f"set round '{json.dumps(rnd, ensure_ascii=False)}'\nset intent.summary 'Rodada {n} contra o golem'\n"
            "set narrative --from n.txt\n" + MENU))
        return run(f"{tid}: apply", "apply", CID, tid)

    # ---------------------------------------------------------------- M. o OOC
    tm = new("OOC: números no Milagre, em Hoffnung e no Progresso (recado nº 27)", "meta.migracao")
    run("M1. O OOC: os números e o narrative_only", "turn", "add", CID,
        stdin=ooc_pieces() + "set intent.summary 'Migração do recado nº 27: poder de outra obra com número'\n")
    run("M2. apply", "apply", CID, tm)
    run("M3. validate: os TRAIT_INCOMPLETE da dante somem", "validate", CID)

    # ---------------------------------------------------------------- R2
    t2 = new("Dante segue pelo Elo; a rodada 2 contra o golem", "combat.round")
    run("R2a. O golem golpeia Gerard, que apara com Hoffnung", "attack", CID, "--attacker", "npc_golem_labirinto",
        "--target", "npc_gerard", "--apara", "--turn", t2)
    run("R2b. Gerard golpeia o golem: os 75 do T000161 contam (1 degrau) e o que levou agora soma", "attack", CID,
        "--attacker", "npc_gerard", "--target", "npc_golem_labirinto", "--weapon", "espada", "--turn", t2)
    eng = ("op set world/encounter.json participants[id=npc_pernida].engaged '[\"npc_golem_labirinto\"]' --reason 'Pernida avança' --by world\n"
           "op set world/encounter.json participants[id=npc_golem_labirinto].engaged '[\"npc_gerard\", \"npc_pernida\"]' "
           "--reason 'Pernida avança' --by world\n")
    close(t2, 2, {"npc_golem_labirinto": "golpeia Gerard; Hoffnung devolve o golpe", "npc_pernida": "avança até o corpo a corpo",
                  "npc_gerard": "golpeia o golem com o Milagre"}, "O ferro canta contra a lâmina, e o golem recua com o próprio braço rachado.", eng)

    # ---------------------------------------------------------------- R3 e R4
    for n in (3, 4):
        tn = new(f"Dante segue pelo Elo; a rodada {n}", "combat.round")
        run(f"R{n}. O golem golpeia Pernida" + (": a fonte já gravada fere à metade" if n == 4 else ": a fonte fica gravada"),
            "attack", CID, "--attacker", "npc_golem_labirinto", "--target", "npc_pernida", "--turn", tn)
        close(tn, n, {"npc_golem_labirinto": "golpeia Pernida"}, "O punho de ferro desce sobre a pessoa magra de luvas.")

    # ---------------------------------------------------------------- L. o limite
    tl = new("Rolf tenta prender Gerard", "combat.round")
    run("L1. Rolf conteria Gerard sem saber o limite", "turn", "add", CID, stdin=(
        "op append npc_gerard conditions '{\"id\": \"contido\", \"limit\": \"npc_gerard:o_milagre:prender\"}' "
        "--reason 'limite:npc_rolf:o_milagre:prender' --by rules\n"))
    engine(root, "turn", "discard", CID, tl)
    tk = new("Gerard conta a Rolf como se prende o Milagre", "combat.round")
    run("L2. Gerard conta (told, via o portador): o fato do limite entra", "turn", "add", CID, stdin=(
        "know npc_rolf 'Preso por algo que ele não rompe, o Milagre para' --source told --via npc_gerard --about npc_gerard "
        "--limit npc_gerard:o_milagre:prender\n"))
    close(tk, 5, {"npc_gerard": "ri e conta a Rolf o que o prende"}, "— Só prende quem não se rompe — ri Gerard.")
    tl = new("Rolf prende Gerard sabendo o limite (só na cópia)", "combat.round")
    run("L3. Com o fato, o limite passa", "turn", "add", CID, stdin=(
        "op append npc_gerard conditions '{\"id\": \"contido\", \"limit\": \"npc_gerard:o_milagre:prender\"}' "
        "--reason 'limite:npc_rolf:o_milagre:prender' --by rules\n"))
    engine(root, "turn", "discard", CID, tl)

    # ---------------------------------------------------------------- Z. o 0 PV
    t0 = new("OOC da cópia: Gerard a 20 PV", "meta.config")
    run("Z0. (só na cópia) Gerard a 20 PV", "turn", "add", CID, stdin=(
        "op set npc_gerard stats.hp.current 20 --reason 'teste da cópia' --by rules\nset intent.summary 'teste da cópia'\n"))
    run("Z0. apply", "apply", CID, t0)
    tz = new("O golem golpeia Gerard ferido", "combat.round")
    run("Z1. O golem golpeia Gerard: o PV volta ao máximo", "attack", CID, "--attacker", "npc_golem_labirinto", "--target", "npc_gerard",
        "--turn", tz)
    close(tz, 6, {"npc_golem_labirinto": "golpeia Gerard"}, "O golpe parte o gigante, e a luz o refaz maior.")
    t7 = new("Gerard golpeia de novo", "combat.round")
    run("Z2. Gerard golpeia: os degraus ficaram", "attack", CID, "--attacker", "npc_gerard", "--target", "npc_golem_labirinto",
        "--weapon", "espada", "--turn", t7)
    engine(root, "turn", "discard", CID, t7)
    print((HERE / "transcript.md").resolve())


if __name__ == "__main__":
    main()
