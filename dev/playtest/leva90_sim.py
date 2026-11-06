"""Simulação jogada da leva 90 (recado nº 24 do Designer: só o grupo tem saldo, economy.json#npc_money) numa CÓPIA da
dante_silbern tirada do estado vivo do checkout principal (só leitura; o workspace real não é tocado):

M. A migração: um turno meta tira money de quem está fora da bolsa; ficam Gerard, Pernida, Rolf e Frida.
A. O Dante paga a hora da Vera (comércio pelo preço): o crédito nela é recusado (NPC_NO_PURSE); só o lado do PC.
B. O Dante dá 500 à Marta (presente de 300 ou mais): a decisão dela vai ao agent_state.
C. O grupo compra a casa: sai do saldo dos cinco.

Rodar: python dev/playtest/leva90_sim.py   → transcript em dev/playtest/leva90/transcript.md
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

HERE = Path(__file__).resolve().parent / "leva90"
CID = "dante_silbern"
LIVE = Path(subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], cwd=Path(__file__).resolve().parent,
                           capture_output=True, text=True).stdout.strip()).parent
PURSE = {"npc_gerard", "npc_pernida", "npc_rolf", "npc_frida"}
MIGRA = "migração: só o grupo tem saldo (economy.json#npc_money; recado nº 24, autor 2026-11-06)"

RA = """Vera fecha a porta do quarto com o quadril e estende a mão, a palma para cima, sem cerimônia. Dante deixa cair nela uma moeda de prata.

— A hora começa agora — diz ela, e a moeda some na faixa do vestido.

1. Puxá-la para perto
2. Perguntar como vão as coisas na casa
3. Pedir vinho antes
4. Sentar na beira da cama e só conversar
5. Perguntar pela Mara
6. Outra ação (descreva)"""
RB = """Marta olha a bolsa de couro na mesa da cozinha e não a toca. Conta as moedas com os olhos, duas vezes.

— Isso é o telhado da oficina do meu filho — diz, devagar. — E o resto fica guardado. Para quando ele precisar.

Ela empurra a bolsa para o canto da mesa, longe da janela, e só então olha para Dante.

1. Dizer que é para ela, não para o filho
2. Aceitar o chá que ela oferece
3. Perguntar pelo filho
4. Despedir-se e voltar à guilda
5. Oferecer ajuda com o telhado
6. Outra ação (descreva)"""
RC = """Gerard põe a parte dele na mesa do escrivão, contada em pilhas de dez. Pernida faz o mesmo, sem contar. Rolf e Frida juntam as deles num lenço só.

O escrivão soma, confere com o que Dante pôs, e empurra o papel do lado deles.

— A casa da rua do Poço é de vocês. A chave fica com quem assinar primeiro.

1. Assinar primeiro
2. Deixar Gerard assinar
3. Ir ver a casa agora
4. Perguntar ao escrivão sobre os vizinhos
5. Pagar uma rodada para comemorar
6. Outra ação (descreva)"""


def engine(root: Path, *args: str, stdin: str | None = None) -> str:
    out = subprocess.run([sys.executable, "-m", "engine", *args], cwd=root, input=stdin, capture_output=True, text=True,
                         encoding="utf-8", env={**os.environ, "RPG_ROOT": str(root), "PYTHONIOENCODING": "utf-8"})
    return (out.stdout + out.stderr).strip()


def money(root: Path) -> dict:
    out = {}
    for p in sorted((root / "campaigns" / CID / "entities/characters").glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        out[d["id"]] = (d.get("money") or {}).get("copper") if "money" in d else "—"
    return out


def main() -> None:
    root = sandbox("leva90")
    shutil.rmtree(root / "universes/mushoku_tensei/source", ignore_errors=True)
    shutil.copytree(LIVE / "campaigns" / CID, root / "campaigns" / CID)
    for name, text in (("ra.txt", RA), ("rb.txt", RB), ("rc.txt", RC)):
        (root / name).write_text(text, encoding="utf-8")
    log = ["# Leva 90: só o grupo tem saldo (simulação numa cópia da dante_silbern)", ""]

    def run(title: str, *args: str, stdin: str | None = None) -> str:
        out = engine(root, *args, stdin=stdin)
        log.extend([f"## {title}", "", "```", f"$ engine {' '.join(args)}", *([stdin.strip(), "---"] if stdin else []), out, "```", ""])
        HERE.mkdir(exist_ok=True)
        (HERE / "transcript.md").write_text("\n".join(log), encoding="utf-8")
        return out

    def new(text: str, kind: str) -> str:
        return json.loads(engine(root, "turn", "new", CID, "--input", text, "--type", kind, "--json"))["data"]["turn"]

    before = money(root)
    out_npcs = [k for k, v in before.items() if k.startswith("npc_") and k not in PURSE and v != "—"]
    log += ["Saldos antes:", "", "```", json.dumps(before, ensure_ascii=False, indent=1), "```", ""]
    tm = new("OOC: migração do recado nº 24 (só o grupo tem saldo)", "meta.migracao")
    run(f"M1. Turno meta: tirar money de {len(out_npcs)} NPCs fora da bolsa", "turn", "add", CID, stdin="".join(
        f"op remove {n} money --reason '{MIGRA}' --by rules\n" for n in out_npcs)
        + f"set intent.summary 'Migração: só o grupo tem saldo; ficam {', '.join(sorted(PURSE))}'\n")
    run("M2. apply", "apply", CID, tm)

    ta = new("Pagar a hora da Vera", "social.intimacy")
    run("A1. O GM credita a Vera por hábito: recusado na hora", "turn", "add", CID, stdin=(
        "op inc pc_dante money.copper -100 --reason 'pagamento: npc_vera_casa, a hora (prices.json hora_casa_de_prazer)' --by rules\n"
        "op inc npc_vera_casa money.copper 100 --reason 'a hora paga por Dante' --by rules\n"))
    run("A2. Só o lado do PC, com a reason que diz a quem foi", "turn", "add", CID, stdin=(
        "op inc pc_dante money.copper -100 --reason 'pagamento: npc_vera_casa, a hora (prices.json hora_casa_de_prazer)' --by rules\n"
        "set intent.summary 'Dante paga a hora da Vera'\nset time.advance_minutes 5\nset narrative --from ra.txt\n"
        "menu 'Puxá-la para perto' 'Perguntar como vão as coisas na casa' 'Pedir vinho antes' "
        "'Sentar na beira da cama e só conversar' 'Perguntar pela Mara'\n"))
    run("A3. apply", "apply", CID, ta)

    tb = new("Dar 500 cobres à Marta", "social.talk")
    run("B1. O presente: a Marta na cena e o lado do PC", "turn", "add", CID, stdin=(
        "op inc pc_dante money.copper -500 --reason 'presente: npc_marta, 500 cobres (economy.json#npc_money.gift)' --by rules\n"
        "set scene.present " + ",".join(json.loads((root / f"campaigns/{CID}/scene.json").read_text(encoding="utf-8")).get("present", [])
                                        + ["npc_marta"]) + "\n"))
    run("B1b. A decisão da Marta, conferida com o que ela quer, vai ao agent_state", "turn", "add", CID, stdin=(
        "npc npc_marta 'Usa parte para o telhado da oficina do filho e guarda o resto para quando ele precisar' --motive G1 --checked "
        "--keeps 'o filho vem antes dela'\n"
        "op append agent_state/npc_marta intentions 'Pagar o conserto do telhado da oficina do filho com o presente de Dante; guardar o resto' "
        "--reason 'presente de Dante (economy.json#npc_money.gift)' --by npc:npc_marta\n"
        "event social 'Dante dá 500 cobres a Marta; ela separa o telhado da oficina do filho e guarda o resto' --importance 3 "
        "--actors pc_dante,npc_marta\n"
        "set intent.summary 'Dante dá 500 cobres a Marta'\nset time.advance_minutes 10\nset narrative --from rb.txt\n"
        "menu 'Dizer que é para ela, não para o filho' 'Aceitar o chá que ela oferece' 'Perguntar pelo filho' "
        "'Despedir-se e voltar à guilda' 'Oferecer ajuda com o telhado'\n"))
    run("B2. apply", "apply", CID, tb)

    tc = new("Comprar a casa da rua do Poço com o grupo", "economy.purchase")
    share = {"pc_dante": 40000, "npc_gerard": 10000, "npc_pernida": 10000, "npc_rolf": 10000, "npc_frida": 10000}
    run("C1. A casa (casa_urbana_simples, 40 ouros = 80.000 c): cada um paga a sua parte", "turn", "add", CID, stdin="".join(
        f"op inc {k} money.copper -{v} --reason 'casa do grupo: a parte de {k} (economy.json#acquisitions_gold.casa_urbana_simples)' --by rules\n"
        for k, v in share.items())
        + "event trade 'O grupo compra a casa da rua do Poço; Dante paga metade, os quatro o resto' --importance 5 "
          "--actors pc_dante,npc_gerard,npc_pernida,npc_rolf,npc_frida\n"
          "set intent.summary 'O grupo compra a casa da rua do Poço'\nset time.advance_minutes 30\nset narrative --from rc.txt\n"
          "menu 'Assinar primeiro' 'Deixar Gerard assinar' 'Ir ver a casa agora' 'Perguntar ao escrivão sobre os vizinhos' "
          "'Pagar uma rodada para comemorar'\n")
    run("C2. apply", "apply", CID, tc)
    run("V. validate depois", "validate", CID)
    after = money(root)
    log += ["Saldos que mudaram (antes, depois):", "", "```", json.dumps({k: [before[k], after[k]] for k in after if before[k] != after[k]},
                                                                          ensure_ascii=False, indent=1), "```", ""]
    HERE.mkdir(exist_ok=True)
    (HERE / "transcript.md").write_text("\n".join(log), encoding="utf-8")
    print("\n".join(log))


if __name__ == "__main__":
    main()
