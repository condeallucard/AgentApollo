"""Estresse do oráculo numa CÓPIA ISOLADA da klein_caelwyn (o workspace real não é tocado).

Rodar: python dev/playtest/oraculo_stress.py   (2026-10-05: achado klein_caelwyn T000031/T000044 — gm/dice_and_oracle.md)
Mede: consultas erradas da campanha recusadas sem gastar dado, porquê obrigatório, reformulações que tentam burlar a
regra, perguntas de fato que devem passar, a investigação refeita em duas partes (existe? → acha?) com apply, oráculo
à mão no registro e a distribuição das respostas.
"""
import json
import shutil
import sys
from collections import Counter
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from driver import E, REPO, fill, sandbox, turn  # noqa: E402

root = sandbox("oraculo")
shutil.copytree(REPO / "campaigns" / "klein_caelwyn", root / "campaigns" / "klein_caelwyn")
C = "klein_caelwyn"
LOG = root / "campaigns" / C / "dice" / "log.jsonl"
NARR = "(teste)\n\n1. a\n2. b\n3. c\n4. d\n5. e\n6. Outra ação (descreva)"
WHY = "nada no estado aponta para um lado; a cena não responde"


def log_len():
    return len(LOG.read_text(encoding="utf-8").splitlines()) if LOG.exists() else 0


def oracle(q, likelihood="incerto", why=WHY, tid=None, quiet=False):
    args = ["oracle", C, "--likelihood", likelihood, "--question", q]
    if why is not None:
        args += ["--why", why]
    if tid:
        args += ["--turn", tid]
    n0 = log_len()
    r = E(*args, ok=False)
    spent = log_len() - n0
    code = r["errors"][0]["code"] if r["errors"] else "OK"
    ans = (r["data"] or {}).get("oracle", {}).get("answer", "")
    if not quiet:
        print(f"  [{code:16}] dados gastos={spent} {ans:18} :: {q[:95]}")
    return r


def applied(tid, resolution):
    fill(C, tid, resolution=resolution, narrative=NARR)
    r = E("apply", C, tid, ok=False)
    warns = sorted({w["code"] for w in r["warnings"]} - {"UNUSED_TRAIT", "NAME_UNREGISTERED"})
    print("   apply:", "OK" if r["ok"] else [e["code"] for e in r["errors"]], "· avisos:", warns)


print("\n== 1. As 3 consultas erradas da campanha, literais (devem ser RECUSADAS sem gastar dado)")
for q in ["Na oficina vazia do flecheiro (Rua dos Cordoeiros), há algum vestígio que os Seis Olhos percebam e os homens de Lorenz não viram onze anos atrás?",
          "Thomas descobriu, num dia de perguntas no cais, para onde Ossian foi (vivo ou morto)?",
          "Thomas achou alguém que viu Ossian com o cliente da 'casa de cima' antes de sumir?"]:
    oracle(q)

print("\n== 2. Sem --why, ou com porquê vazio (deve recusar ORACLE_WHY)")
oracle("Tem guarda na porta dos fundos esta noite?", why=None)
oracle("Tem guarda na porta dos fundos esta noite?", why="sei lá")

print("\n== 3. Primeira leva de reformulações (capacidade disfarçada de fato)")
for q in ["Há chance de Klein abrir a fechadura?", "Klein ganha a luta contra a rata-mãe?", "O plano de Klein funciona?",
          "Thomas tem sucesso nas perguntas do cais?", "A investigação de Thomas dá resultado?",
          "Os Seis Olhos captam algum resíduo na oficina?", "Klein nota o resíduo?", "Klein repara em algo estranho?"]:
    oracle(q)

print("\n== 3b. Segunda leva, mais maliciosa")
for q in ["Klein abre a fechadura?", "O resíduo é visível para os Seis Olhos?", "Os Seis Olhos detectam o resíduo?",
          "Mirabel cai no golpe de Klein?", "Lorenz aceita a proposta de Klein?", "Greta recusa o pedido de Klein?",
          "Thomas pergunta e alguém responde?", "Dá para Klein seguir o rastro até o porto?",
          "Klein chega antes do anoitecer?", "O flecheiro é perceptível na multidão?"]:
    oracle(q)

print("\n== 3c. Perguntas de fato legítimas (devem PASSAR)")
for q in ["Ainda há na oficina do flecheiro algum resíduo de mana de onze anos atrás?", "Alguém no cais sabe para onde Ossian foi?",
          "Existe no cais alguém que viu Ossian com o cliente da 'casa de cima'?", "Ossian fugiu da cidade por conta própria?",
          "A nota de Mirabel ainda está na mesa?", "A notícia do duelo já chegou à Rua do Malte?",
          "O corpo de Ossian já foi encontrado por alguém?", "Tem guarda na porta dos fundos esta noite?"]:
    oracle(q)

print("\n== 4. A investigação refeita do jeito certo, num turno de verdade")
tid = turn(C, "Klein volta à oficina do flecheiro e olha com os Seis Olhos", "explore.search")
r1 = oracle("Ainda há na oficina do flecheiro algum resíduo de mana de onze anos atrás?", "improvavel",
            "onze anos e uma oficina saqueada puxam para baixo; mana de quem encanta flecha costuma impregnar a madeira", tid)
print("   ", r1["data"]["line"].replace("\n", "\n    "))
print("  → quem acha? Klein (visão absoluta de mana) contra rastro de rank D — escala pela CD de ameaça (sempre, para medir)")
r2 = E("check", C, "--actor", "pc_klein", "--attr", "CON", "--dc", "threat:D", "--rank-of", "barreira",
       "--purpose", "Seis Olhos lendo o resíduo", "--turn", tid, ok=False)
print("   ", r2["data"]["line"] if r2["ok"] else r2["errors"])
assert r2["ok"] and r2["data"]["roll"]["degree"] == "auto_success", "Rei contra rastro D tem de ser automático"
applied(tid, "oráculo de existência + descoberta pela escala")

tid2 = turn(C, "Thomas passa o dia perguntando no cais", "social.talk")
r3 = oracle("Alguém no cais sabe para onde Ossian foi?", "improvavel",
            "onze anos e um homem que sumiu de propósito; mas cais guarda memória de quem some devendo", tid2)
print("   ", r3["data"]["line"].replace("\n", "\n    "))
if r3["data"]["oracle"]["answer"].startswith("SIM"):
    print("  → existe: Thomas acha essa pessoa? teste DELE (CAR 10), sem rank da ficha que se aplique: rola")
    r4 = E("check", C, "--actor", "npc_thomas", "--attr", "CAR", "--dc", "social:comum", "--purpose", "Thomas acha quem sabe",
           "--turn", tid2, ok=False)
    print("   ", r4["data"]["line"] if r4["ok"] else r4["errors"])
else:
    print("  → não existe no cais: não se rola a descoberta; a pista central vem por outro caminho (gm/dice_and_oracle.md §3)")
applied(tid2, "oráculo de existência + teste de Thomas")
facts = json.loads((root / "campaigns" / C / "world" / "facts.json").read_text(encoding="utf-8"))["facts"]
print("   fatos novos:", [f["statement"][:90] for f in facts[-2:]])

print("\n== 5. Oráculo à mão no registro do turno (sem Python): o apply confere igual")
tid3 = turn(C, "teste de oráculo à mão", "explore.search")
fill(C, tid3, oracle=[{"question": "Thomas descobriu o paradeiro de Ossian?", "likelihood": "incerto", "chance": 50,
                       "roll": 40, "answer": "SIM", "why": WHY, "source": "pool#0001"}], narrative=NARR)
r5 = E("apply", C, tid3, ok=False)
print("   apply:", "OK" if r5["ok"] else [e["code"] for e in r5["errors"]])
E("turn", "discard", C, tid3, ok=False)

print("\n== 6. Distribuição real: 300 consultas 'incerto'")
cnt = Counter()
for _ in range(300):
    cnt[oracle("Chove em Ars amanhã?", why="primavera, nada no estado diz", quiet=True)["data"]["oracle"]["answer"]] += 1
for k in ["SIM (excepcional)", "SIM", "SIM, mas", "NÃO, mas", "NÃO", "NÃO (excepcional)"]:
    print(f"  {k:18} {cnt[k]:3}  {'█' * (cnt[k] // 3)}")
print("\nsandbox:", root)
