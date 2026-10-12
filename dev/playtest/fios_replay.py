"""Réplica do aviso de pescaria (88334ff:dev/plano_fios_longos.md §5) nas perguntas reais da klein_caelwyn.

Monta, à mão, o quadro que o GM teria escrito ao abrir os dois fios (flecha no T123, disco no T071) e conta
quantas perguntas de oráculo sem amarra o aviso pegaria: as do fio (deve pegar) e as de fora (ruído).
Uso: PYTHONIOENCODING=utf-8 python3 dev/playtest/fios_replay.py [min_shared ...]
"""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CAMP = Path(os.environ.get("TURNS_DIR") or ROOT / "campaigns" / "klein_caelwyn" / "turns")  # o jogo vivo grava no main
RULE = json.loads((ROOT / "universes/mushoku_tensei/rules/checks.json").read_text(encoding="utf-8"))["oracle"]["recorded_facts"]
COMMON = set(RULE["common_words"])

# O quadro que o GM teria escrito com o que o estado sabia na abertura (sem a solução que veio depois).
FLECHA = {
    "question": "Quem pagou a flecha do jardim que quase matou o herdeiro no outono de K439, e por quê?",
    "open": ["De que casa de cima veio o ouro que pagou o flecheiro Ossian?",
             "Quem levou a encomenda ao flecheiro Ossian?"],
    "revelations": [
        {"text": "O ouro que pagou Ossian saiu do tesouro de uma casa da cidade alta",
         "paths": ["livro-caixa da casa", "colegas de Ossian na guilda", "cambista que trocou o ouro"]},
        {"text": "A encomenda chegou a Ossian por um criado de confiança, e não por alguém da família",
         "paths": ["vizinhos da Rua dos Cordoeiros", "vigia de Lorenz", "registro de saídas do solar"]},
        {"text": "O mandante queria o herdeiro morto antes de o nome Caelwyn passar a ele",
         "paths": ["conselho da casa", "cartas guardadas", "quem ganha com a morte do herdeiro"]},
    ],
}
DISCO = {
    "question": "O que é o disco entalhado da câmara do veio, e o que é o que dorme e não é nosso?",
    "open": ["Quem fez o disco e a câmara do veio?", "O que o anel com raízes do disco prende?"],
    "revelations": [
        {"text": "A escrita do disco é do Continente Demônio, de antes da fundação de Asura",
         "paths": ["Ithriel lê a escrita", "biblioteca da academia", "escriba demônio da cidade baixa"]},
        {"text": "O anel com raízes é o desenho de uma ancoragem que prende algo sob a câmara do veio",
         "paths": ["paredes da câmara", "Seis Olhos na câmara", "livros de Ithriel"]},
        {"text": "O que dorme sob o veio ainda tem mana e reage ao herdeiro Caelwyn",
         "paths": ["Seis Olhos no veio", "trama do palácio", "Apeiron"]},
    ],
}
# Rótulo à mão: a pergunta é do fio (deve pegar) ou de fora (ruído).
FIOS = {"flecha": (FLECHA, range(123, 166)), "disco": (DISCO, range(64, 146))}
DO_FIO = {
    "flecha": {("T000123", 0), ("T000125", 0), ("T000130", 0), ("T000134", 0), ("T000139", 0), ("T000143", 2),
               ("T000143", 3), ("T000143", 4), ("T000160", 0), ("T000160", 1), ("T000160", 2), ("T000161", 0),
               ("T000163", 0), ("T000164", 0), ("T000164", 1), ("T000164", 2)},
    "disco": {("T000071", 0), ("T000071", 1), ("T000071", 2), ("T000081", 0), ("T000081", 1), ("T000083", 0),
              ("T000083", 1), ("T000123", 1), ("T000143", 0), ("T000143", 1)},
}


def words(s: str) -> set[str]:
    return {w for w in re.findall(r"[a-zà-ÿ]{%d,}" % int(RULE["min_word_len"]), s.lower()) if w not in COMMON}


def pool(m: dict) -> set[str]:
    texts = [m["question"], *m["open"]] + [r["text"] for r in m["revelations"]] + [p for r in m["revelations"] for p in r["paths"]]
    return set().union(*(words(t) for t in texts))


def main(thresholds: list[int]) -> None:
    for name, (m, span) in FIOS.items():
        p = pool(m)
        rows = []
        for f in sorted(CAMP.glob("T*.json")):
            n = int(f.stem[1:])
            if n not in span:
                continue
            t = json.loads(f.read_text(encoding="utf-8"))
            for i, o in enumerate(t.get("oracle") or []):
                q = o.get("question") or ""
                rows.append(((t["turn"], i) in DO_FIO[name], len(words(q) & p), t["turn"], q))
        mine = [r for r in rows if r[0]]
        other = [r for r in rows if not r[0]]
        print(f"\n## fio {name}: {len(mine)} perguntas do fio, {len(other)} de fora")
        for k in thresholds:
            hit = sum(1 for r in mine if r[1] >= k)
            noise = sum(1 for r in other if r[1] >= k)
            print(f"   min_shared {k}: pega {hit}/{len(mine)} do fio · ruído {noise}/{len(other)}")
        k = thresholds[0]
        for r in rows:
            if r[0] != (r[1] >= k):
                print(f"   {'perde' if r[0] else 'ruído'} ({r[1]}) {r[2]}: {r[3][:110]}")


if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]] or [2, 3, 4])
