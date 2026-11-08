"""Leva 113 (medida, nada ligado): o `oracle` pegaria, antes de rolar, a pergunta que o estado ou a regra já respondia?

Detector candidato, rodado sobre cada chamada de oráculo gravada nas duas mesas, com o estado de ANTES do turno (fatos e
eventos pelo `assigned` dos turnos anteriores):
  (a) fato/evento anterior com N+ palavras de conteúdo em comum com a pergunta ("o estado já diz");
  (b) o 📇 do `rules/index.json` para a pergunta (lookup.search), como o `engine rules <frase>`.
Gabarito: os 4 erros de oráculo da leva 112. Ruído: em quantas das outras chamadas ele acende.

    python3 dev/playtest/leva113/medir_oraculo.py [N]
"""
import glob
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from engine.lookup import search  # noqa: E402

# turno · o que respondia (None = nada no estado nem na regra: pescaria)
# conferido nos arquivos: nenhuma regra diz o horário da guilda (guild.json) nem se há taverna-bordel numa rua (o
# adult_venue de races.json é marca de local); o 📇 de T000009 aponta guild.json inteiro, sem a resposta.
GOLD = {("klein_caelwyn", "T000116"): ("fato", "F0062"),
        ("klein_caelwyn", "T000223"): (None, None),
        ("dante_silbern", "T000009"): (None, None),
        ("klein_caelwyn", "T000143"): (None, None)}
STOP = set("""para pela pelo pelos pelas com sem que quem qual quais como onde quando está estão esta este esse essa isso
aquele aquela uma umas uns dos das nos nas num numa mais menos muito pouco também ainda já hoje dele dela deles delas seu
sua seus suas foi era são ser sido tem têm havia houve outro outra outros outras algum alguma alguém nenhum nada todo toda
todos todas cada desde até sobre entre depois antes então porque mesmo mesma lhe eles elas isso aqui lá""".split())


def fold(s: str) -> str:
    return "".join(ch for ch in unicodedata.normalize("NFD", (s or "").lower()) if unicodedata.category(ch) != "Mn")


def words(s: str) -> set[str]:
    return {w for w in re.findall(r"[a-z]+", fold(s)) if len(w) >= 4 and w not in STOP}


def records(c: str):
    """id → (texto, turno em que nasceu), fatos e eventos."""
    born = {}
    for f in sorted(glob.glob(str(ROOT / f"campaigns/{c}/turns/T*.json"))):
        t = json.load(open(f, encoding="utf-8"))
        for kind in ("facts", "events"):
            for i in (t.get("assigned") or {}).get(kind, []):
                born.setdefault(i, t["turn"])
    out = {f["id"]: (f.get("statement") or "", born.get(f["id"], "T000000"))
           for f in json.load(open(ROOT / f"campaigns/{c}/world/facts.json", encoding="utf-8"))["facts"]}
    for p in glob.glob(str(ROOT / f"campaigns/{c}/events/*.json")):
        for e in json.load(open(p, encoding="utf-8")).get("events", []):
            out[e["id"]] = (e.get("summary") or "", born.get(e["id"], e.get("turn") or "T000000"))
    return out


def run(n: int):
    calls, fired_state, fired_rule, gold_got = 0, [], 0, {}
    for c in ("dante_silbern", "klein_caelwyn"):
        rec = records(c)
        for f in sorted(glob.glob(str(ROOT / f"campaigns/{c}/turns/T*.json"))):
            t = json.load(open(f, encoding="utf-8"))
            asked = [o.get("question") or "" for o in t.get("oracle") or []]
            # oráculo rolado à parte e gravado só como fato "pergunta? → SIM" (klein T000116, F0071)
            asked += [rec[i][0].split(" → ")[0] for i in (t.get("assigned") or {}).get("facts", [])
                      if " → " in rec.get(i, ("", ""))[0] and not any(fold(rec[i][0]).startswith(fold(a)[:40]) for a in asked)]
            for q in asked:
                calls += 1
                qw = words(q)
                prior = [(len(qw & words(txt)), rid, txt) for rid, (txt, b) in rec.items() if b < t["turn"]]
                best = sorted((x for x in prior if x[0] >= n), reverse=True)[:2]
                rule = [p for e in search(q)["index"] for p in e.get("see", [])]
                if best:
                    fired_state.append((c, t["turn"], q, best))
                fired_rule += bool(rule)
                g = GOLD.get((c, t["turn"]))
                if g:
                    ok = (g[0] == "fato" and any(rid == g[1] for _, rid, _ in best)) or \
                         (g[0] == "regra" and any(g[1] in p for p in rule))
                    gold_got[(c, t["turn"])] = gold_got.get((c, t["turn"])) or ok
    return calls, fired_state, fired_rule, gold_got


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    for n in ([int(sys.argv[1])] if sys.argv[1:] else (5, 6, 7, 8, 9)):
        calls, fs, fr, gg = run(n)
        print(f"== N={n}: {calls} chamadas de oráculo · 'o estado já diz' acende em {len(fs)} · 📇 da regra em {fr}")
        for k, v in sorted(GOLD.items()):
            print(f"   {k[0][:5]} {k[1]} ({v[0] or 'nada no estado nem na regra'}): {'pego' if gg.get(k) else 'não pego'}")
    if sys.argv[1:]:
        for c, tid, q, best in fs:
            print(f"\n{c[:5]} {tid} · {q[:150]}")
            for k, rid, txt in best:
                print(f"   {k} {rid} · {txt[:150]}")
