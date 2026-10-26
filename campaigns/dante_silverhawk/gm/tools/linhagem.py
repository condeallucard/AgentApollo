"""Ajudante local da Linhagem Quincy — só a campanha dante_silverhawk (regra de mesa TR0001).

Pedido do Grok Bot aprovado pelo Daniel (gm/research/auswahlen_linhagem_quincy.md §0 rodadas 1–5 e §4). Nunca grava estado:
lista, rascunha o lote do `engine turn add` e confere. O turno continua passando pelo engine e pelas conferências de sempre.
O engine não importa nem chama este arquivo.

    python3 campaigns/dante_silverhawk/gm/tools/linhagem.py registro
    python3 campaigns/dante_silverhawk/gm/tools/linhagem.py auswahlen --alvos primarios|todos|id,id [--receptores id,id] [--reviver id,id]
                                                                      [--velhos id,id] [--nao-velhos id,id]
    python3 campaigns/dante_silverhawk/gm/tools/linhagem.py fragmento <npc> --porque "<a linha do vínculo>" [--quando "na manhã do dia 25…"]
    python3 campaigns/dante_silverhawk/gm/tools/linhagem.py check
    python3 campaigns/dante_silverhawk/gm/tools/linhagem.py selftest

Convenções da ficha (o que este ajudante lê):
- traço `linhagem_quincy`: a linhagem. `source: "dom:pc_dante"` = fragmento dado pelo sangue (reserva 5, Echt);
  `source: "linhagem:pc_dante"` = nascido dela (sem reserva). Campo `sangue: "Echt" | "Gemischt"`.
- traço `letra_<x>` com `source: "dom:pc_dante"` = a Letra (Schrift); `stage` contida | inicial | total (Avançado, Santo,
  Rei: reserva pela tabela ranks.json#mana_cost). A subida da redistribuição grava `stage_base` (o estágio de antes): não
  reserva mana nova (§3.6 B) e volta a ele quando o Dante redistribui de novo (rodada 5, Q11).
- Schutzstaffel = título com esse nome na ficha (`titles`).
- Velho: idade (pelo `profile.birth`) a partir de 2/3 da vida da raça (`races.json#races.*.lifespan_years`). É régua deste
  ajudante, não do cânone: `--velhos` e `--nao-velhos` corrigem caso a caso.
"""

from __future__ import annotations

import argparse
import json
import shlex
import sys
from pathlib import Path

HERE = Path(__file__).resolve()
sys.path.insert(0, str(HERE.parents[4]))  # a raiz do repositório, para ler com o engine

from engine.campaign import Campaign  # noqa: E402
from engine.turns import next_turn_id  # noqa: E402

LINE = "linhagem_quincy"
STAGES = ["contida", "inicial", "total"]
STAGE_RANK = {"contida": "avancado", "inicial": "santo", "total": "rei"}  # ficha do Dante, T1
OLD_AT = 2 / 3


def outcome(rank_i: int, velho: bool, avancado_i: int, santo_i: int) -> str:
    """Régua aprovada (rodada 2): velho morre sempre (cap. 604); abaixo de Avançado morre; Santo+ (não velho) fica com parte
    (perde a Letra, mantém a linhagem; KO #689); Avançado sobrevive esgotado e sem a linhagem."""
    if velho or rank_i < avancado_i:
        return "morre"
    if rank_i >= santo_i:
        return "parte"
    return "esgotado"


def gain(rank: str | None) -> str | None:
    """Ganho do Dante por tomado (rodada 2): Avançado = marco menor, Santo = médio, Rei+ = maior."""
    return {"avancado": "menor", "santo": "medio", "rei": "maior", "imperial": "maior", "deus": "maior"}.get(rank or "")


class Mesa:
    def __init__(self) -> None:
        self.c = Campaign(HERE.parents[2])
        self.u = self.c.universe
        self.pc = self.c.meta.get("player_character")
        self.chars = self.c.characters()
        self.cost = self.u.rules("ranks")["mana_cost"]

    def traits(self, cid: str) -> list[dict]:
        return [t for t in ((self.chars[cid].get("abilities") or {}).get("traits") or []) if isinstance(t, dict)]

    def mine(self, t: dict) -> bool:
        return t.get("source") in (f"dom:{self.pc}", f"linhagem:{self.pc}")

    def carriers(self) -> list[str]:
        return sorted(cid for cid in self.chars if cid != self.pc and any(self.mine(t) for t in self.traits(cid)))

    def line(self, cid: str) -> dict | None:
        return next((t for t in self.traits(cid) if t.get("id") == LINE and self.mine(t)), None)

    def letras(self, cid: str) -> list[dict]:
        return [t for t in self.traits(cid) if str(t.get("id", "")).startswith("letra_") and t.get("source") == f"dom:{self.pc}"]

    def top_rank(self, cid: str) -> str | None:
        ab = self.chars[cid].get("abilities") or {}
        ranks = [r for r in [*(ab.get("disciplines") or {}).values(), (ab.get("sword") or {}).get("rank")] if r in self.u.ranks]
        return max(ranks, key=self.u.rank_index, default=None)

    def old(self, cid: str, force: dict[str, bool]) -> bool | None:
        if cid in force:
            return force[cid]
        ch = self.chars[cid]
        race = (self.u.rules("races").get("races") or {}).get((ch.get("profile") or {}).get("race") or "") or {}
        age = self.c.age_of(ch)
        if age is None or not race.get("lifespan_years"):
            return None
        return age >= OLD_AT * race["lifespan_years"]

    def blood(self, cid: str) -> str | None:
        """Echt: sangue direto do Dante, ou pai e mãe Quincy; Gemischt: um só (rodada 1; o Dante conta como Quincy)."""
        t = self.line(cid)
        if t and t.get("source") == f"dom:{self.pc}":
            return "Echt"
        parents = (self.chars[cid].get("profile") or {}).get("parents") or []
        quincy = [p for p in parents if p == self.pc or (p in self.chars and self.line(p))]
        return None if not parents else "Echt" if len(quincy) >= 2 else "Gemischt" if quincy else None

    def schutz(self, cid: str) -> bool:
        return any("schutzstaffel" in str(t.get("name") if isinstance(t, dict) else t).lower() for t in self.chars[cid].get("titles") or [])

    def reserved(self) -> list[dict]:
        return [r for r in (((self.chars[self.pc].get("stats") or {}).get("mana") or {}).get("reserved") or []) if isinstance(r, dict)]

    def due_reserve(self, t: dict) -> int | None:
        if t.get("source") != f"dom:{self.pc}":
            return None
        if t.get("id") == LINE:
            return int(self.cost["iniciante"])  # 5 por fragmento (rodada 5, Q2)
        return int(self.cost[STAGE_RANK.get(t.get("stage_base") or t.get("stage") or "contida", "avancado")])

    def name(self, cid: str) -> str:
        return (self.chars[cid].get("profile") or {}).get("name") or cid


def _ids(text: str | None) -> list[str]:
    return [x.strip() for x in (text or "").split(",") if x.strip()]


def registro(m: Mesa) -> int:
    rows = m.carriers()
    if not rows:
        print("Ninguém carrega fragmento, Letra ou linhagem do Dante ainda.")
        return 0
    held = {(r.get("to"), r.get("trait")): r.get("amount") for r in m.reserved()}
    for cid in rows:
        ch = m.chars[cid]
        line = m.line(cid)
        kind = ("fragmento" if line and line.get("source") == f"dom:{m.pc}" else "linhagem herdada" if line else "sem linhagem")
        letras = [f"{t.get('name') or t['id']} ({t.get('stage') or 'contida'})" for t in m.letras(cid)]
        age = m.c.age_of(ch)
        old = m.old(cid, {})
        res = sum(int(held.get((cid, t.get("id"))) or 0) for t in m.traits(cid))
        print(f"- {m.name(cid)} ({cid}) · {kind} · {m.blood(cid) or (line or {}).get('sangue') or 'sangue ?'} · maior rank "
              f"{m.top_rank(cid) or '—'} · idade {age if age is not None else '?'}{' (velho)' if old else ''} · reserva {res}"
              + (f" · Letra: {', '.join(letras)}" if letras else "") + (" · Schutzstaffel" if m.schutz(cid) else "")
              + (" · morto" if ch.get("status") == "dead" else ""))
    return 0


def auswahlen(m: Mesa, a) -> int:
    tid = next_turn_id(m.c)
    alive = [cid for cid in m.carriers() if m.chars[cid].get("status") != "dead"]
    if a.alvos in ("primarios", "todos"):
        targets = [cid for cid in alive if not m.schutz(cid)
                   and (a.alvos == "todos" or m.blood(cid) == "Gemischt" or (m.line(cid) or {}).get("source") == f"linhagem:{m.pc}")]
    else:
        targets = _ids(a.alvos)
    receptors, revive = _ids(a.receptores), _ids(a.reviver)
    force = {**{x: True for x in _ids(a.velhos)}, **{x: False for x in _ids(a.nao_velhos)}}
    bad = [x for x in targets + receptors if x not in alive] + [x for x in revive if x not in m.carriers() or m.chars[x].get("status") != "dead"]
    bad += [x for x in receptors if x in targets]
    if bad:
        print(f"❌ fora do registro (alvo e receptor vivos e portadores; reviver só portador morto; receptor não é alvo): {', '.join(bad)}")
        return 1
    av, sa = m.u.rank_index("avancado"), m.u.rank_index("santo")
    keep = {(r.get("to"), r.get("trait")): r for r in m.reserved()}
    lines, notes, gains = [f"# Auswählen — rascunho para `engine turn add` no {tid} (TR0001; nada foi gravado)"], [], {}
    for cid in targets:
        rank, old = m.top_rank(cid), m.old(cid, force)
        if old is None:
            notes.append(f"{m.name(cid)}: sem idade ou raça para saber se é velho; contei como não velho (--velhos corrige)")
        fate = outcome(m.u.rank_index(rank), bool(old), av, sa)
        if m.schutz(cid):
            notes.append(f"{m.name(cid)} é Schutzstaffel: fora dos alvos por padrão; está aqui porque o Dante decidiu tomar dele")
        tier = gain(rank)
        if tier:
            gains[tier] = gains.get(tier, 0) + 1
        why = f"Auswählen (TR0001): {m.name(cid)}, {rank or 'sem rank'}{', velho' if old else ''} → {fate}"
        if fate == "morre":
            lines += [f"op set {cid} status dead --reason {shlex.quote(why)}",
                      f"event death {shlex.quote(f'{m.name(cid)} cai na luz do Auswählen')} --actors {m.pc},{cid}"]
            for t in m.traits(cid):
                keep.pop((cid, t.get("id")), None)  # o fragmento volta com o que ele aprendeu (cap. 565)
            continue
        gone = m.letras(cid) + ([m.line(cid)] if fate == "esgotado" and m.line(cid) else [])
        for t in gone:
            lines.append(f"op remove {cid} abilities.traits --match {shlex.quote(json.dumps({'id': t['id']}))} --reason {shlex.quote(why)}")
            keep.pop((cid, t.get("id")), None)
        if fate == "esgotado":
            lines += [f"op set {cid} stats.mana.current 0 --reason {shlex.quote(why)}",
                      f"op append {cid} conditions {shlex.quote(json.dumps({'id': 'esgotamento_severo', 'since_turn': tid, 'until': 'horas'}))}"]
    for cid in revive:  # corpo ou restos na área, sem prazo; o fragmento e a reserva voltam (rodada 4)
        hp = (m.chars[cid].get("stats") or {}).get("hp") or {}
        mana = (m.chars[cid].get("stats") or {}).get("mana") or {}
        lines += [f"op set {cid} status alive --reason {shlex.quote('ressurreicao:Auswählen (TR0001; corpo na área)')}",
                  f"op set {cid} stats.hp.current {hp.get('max')}", f"op set {cid} stats.mana.current {mana.get('max')}"]
        for t in m.traits(cid):
            if m.due_reserve(t):
                keep[(cid, t["id"])] = {"to": cid, "trait": t["id"], "amount": m.due_reserve(t)}
    lost = [x for x in targets if x not in revive]
    if len(receptors) > len(lost):
        notes.append(f"{len(receptors)} receptores para {len(lost)} tomados: a §3.6 B propõe um por tomado, o Schutzstaffel primeiro")
    for cid in [x for x in alive if x not in targets]:  # a subida da redistribuição anterior acaba agora (rodada 5, Q11)
        for t in m.letras(cid):
            if t.get("stage_base") and cid not in receptors:
                lines += [f"op merge {cid} abilities.traits[id={t['id']}] {shlex.quote(json.dumps({'stage': t['stage_base']}))} "
                          f"--reason {shlex.quote('Auswählen: a subida da redistribuição anterior acaba')}",
                          f"op remove {cid} abilities.traits[id={t['id']}].stage_base"]
    for cid in sorted(receptors, key=lambda x: not m.schutz(x)):
        for t in m.letras(cid):
            base = t.get("stage_base") or t.get("stage") or "contida"
            if base == "total":
                notes.append(f"{m.name(cid)}: Letra {t['id']} já está em total")
                continue
            up = {"stage": STAGES[STAGES.index(base) + 1], "stage_base": base}  # sem reserva nova: a mana é a do tomado (§3.6 B)
            lines.append(f"op merge {cid} abilities.traits[id={t['id']}] {shlex.quote(json.dumps(up))} --reason "
                         f"{shlex.quote('Auswählen: redistribuição, dura até a próxima (rodada 5, Q11)')}")
        if not m.letras(cid):
            notes.append(f"{m.name(cid)} não tem Letra: a redistribuição sobe o estágio da Letra (§3.6 B)")
    if set(keep) != {(r.get("to"), r.get("trait")) for r in m.reserved()}:
        lines.append(f"op set {m.pc} stats.mana.reserved {shlex.quote(json.dumps(list(keep.values()), ensure_ascii=False))} "
                     f"--reason {shlex.quote('Auswählen: reservas que voltam ou saem (lent_power)')}")
    mana = (m.chars[m.pc].get("stats") or {}).get("mana") or {}
    ceiling = int(mana.get("max") or 0) - sum(int(r.get("amount") or 0) for r in keep.values())
    lines.append(f"# §3.6 C (restaurar): a mana do Dante pode ir até {ceiling} (máximo − reservas que ficam); "
                 f"op set {m.pc} stats.mana.current {ceiling} se o GM aplicar")
    if gains:
        order = ("menor", "medio", "maior")
        lines.append("# ganho do Dante (rodada 2; progression.json#milestones): "
                     + ", ".join(f"{gains[k]} marco(s) {k}" for k in order if k in gains) + " — o gasto vai com reason marco:<nível>:<feito>")
    print("\n".join(lines))
    for n in notes:
        print(f"⚠️ {n}", file=sys.stderr)
    return 0


def fragment_lines(pc: str, npc: str, model: dict, edge: int | None, tid: str, quando: str, porque: str) -> list[str]:
    """As três linhas do dom do Fragmento (TR0001), copiadas do T000156/T000186 (achado do Grok Bot T000186; decisão do Daniel,
    2026-10-25: no ajudante, não no engine): o traço do último portador como modelo, a reserva 5 no Dante, a linha do vínculo."""
    trait = {k: v for k, v in model.items() if k not in ("stage", "stage_base")}
    trait.update(id=LINE, source=f"dom:{pc}", sangue="Echt", granted_turn=tid)
    head, sep, tail = str(model.get("effect") or "").partition(": Quincy Echt (TR0001).")
    trait["effect"] = f"Fragmento da alma de Dante recebido pelo sangue{(' ' + quando) if quando else ''}: Quincy Echt (TR0001).{tail}" if sep \
        else str(model.get("effect") or "")
    why = "dom emprestado: Fragmento a " + npc + " (TR0001, reserva 5)"
    lines = [f"op append {npc} abilities.traits {shlex.quote(json.dumps(trait, ensure_ascii=False))} --reason {shlex.quote(why)}",
             f"op append {pc} stats.mana.reserved {shlex.quote(json.dumps({'to': npc, 'trait': LINE, 'amount': 5}))} --reason {shlex.quote(why)}"]
    if edge is not None:
        hist = {"turn": tid, "change": 0, "why": porque}
        lines.append(f"op append relationships/{npc} edges[{edge}].history {shlex.quote(json.dumps(hist, ensure_ascii=False))} --reason registro")
    return lines


def fragmento(m: Mesa, a) -> int:
    tid = next_turn_id(m.c)
    npc = a.npc
    if npc not in m.chars or npc == m.pc or m.chars[npc].get("status") == "dead":
        print(f"❌ {npc}: NPC vivo com ficha")
        return 1
    if m.line(npc):
        print(f"❌ {m.name(npc)} já tem {LINE} ({m.line(npc).get('source')})")
        return 1
    models = [m.line(cid) for cid in m.carriers() if (m.line(cid) or {}).get("source") == f"dom:{m.pc}"]
    if not models:
        print("❌ nenhum portador de fragmento para servir de modelo do traço")
        return 1
    rel = m.c.load(f"relationships/{npc}.json", {}) or {}
    edge = next((i for i, e in enumerate(rel.get("edges") or []) if e.get("to") == m.pc), None)
    lines = [f"# Fragmento a {m.name(npc)} — rascunho para `engine turn add` no {tid} (TR0001; nada foi gravado)",
             *fragment_lines(m.pc, npc, models[-1], edge, tid, a.quando or "", a.porque),
             f"# falta a decisão dela/dele: npc {npc} \"…\" --consent (TR0001: adulto que consente; a escolha é do NPC)"]
    print("\n".join(lines))
    if edge is None:
        print(f"⚠️ {m.name(npc)} sem aresta para {m.pc} em relationships/: a linha do vínculo ficou de fora", file=sys.stderr)
    return 0


def check(m: Mesa) -> int:
    """Conferência local: avisa, nunca bloqueia (§4 item 3)."""
    warns = []
    held = {(r.get("to"), r.get("trait")): r.get("amount") for r in m.reserved()}
    for cid in sorted(m.chars):
        if cid == m.pc:
            continue
        line = m.line(cid)
        parents = (m.chars[cid].get("profile") or {}).get("parents") or []
        if not line and any(p == m.pc or (p in m.chars and m.line(p)) for p in parents):
            warns.append(f"{cid}: filho de portador sem {LINE} (source linhagem:{m.pc})")
        if line and line.get("sangue") and m.blood(cid) and line["sangue"] != m.blood(cid):
            warns.append(f"{cid}: sangue {line['sangue']}, mas pelos pais/origem é {m.blood(cid)}")
        if line and line.get("source") == f"linhagem:{m.pc}" and (cid, LINE) in held:
            warns.append(f"{cid}: linhagem herdada com reserva no Dante (herdada não reserva)")
        if m.letras(cid) and not line:
            warns.append(f"{cid}: Letra sem a linhagem por baixo (a taça dá as duas: rodada 4, pergunta 5)")
        for t in m.traits(cid):
            want, got = m.due_reserve(t), held.get((cid, t.get("id")))
            if want and got is not None and got != want and m.chars[cid].get("status") != "dead":
                warns.append(f"{cid}: reserva de {t['id']} = {got}, a régua dá {want}")
    print("\n".join(f"⚠️ {w}" for w in warns) or "✅ linhagem coerente")
    return 0


def selftest() -> int:
    av, sa = 3, 4  # índices de ranks.json#order
    assert outcome(2, False, av, sa) == "morre"      # Intermediário
    assert outcome(3, False, av, sa) == "esgotado"   # Avançado
    assert outcome(4, False, av, sa) == "parte"      # Santo jovem
    assert outcome(5, True, av, sa) == "morre"       # Rei velho
    assert [gain(r) for r in ("intermediario", "avancado", "santo", "rei", "deus")] == [None, "menor", "medio", "maior", "maior"]
    model = {"id": LINE, "kind": "dom", "source": "dom:pc_d", "effect": "Fragmento… da mãe: Quincy Echt (TR0001). Coleta de reishi.",
             "mechanics": {"mana_absorb": True}}
    out = fragment_lines("pc_d", "npc_x", model, 0, "T000009", "no dia 3", "aceitou o sangue")
    assert [shlex.split(x)[:4] for x in out] == [["op", "append", "npc_x", "abilities.traits"], ["op", "append", "pc_d", "stats.mana.reserved"],
                                                 ["op", "append", "relationships/npc_x", "edges[0].history"]]
    trait = json.loads(shlex.split(out[0])[4])
    assert trait["effect"] == "Fragmento da alma de Dante recebido pelo sangue no dia 3: Quincy Echt (TR0001). Coleta de reishi."
    assert trait["mechanics"] == {"mana_absorb": True} and trait["granted_turn"] == "T000009" and json.loads(shlex.split(out[1])[4])["amount"] == 5
    assert len(fragment_lines("pc_d", "npc_x", model, None, "T000009", "", "x")) == 2  # sem aresta, sem a linha do vínculo
    print("✅ selftest")
    return 0


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):  # o console do Windows não é UTF-8 (como engine/cli.py)
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    p = argparse.ArgumentParser(prog="linhagem.py", description="Linhagem Quincy (só dante_silverhawk, TR0001)")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("registro")
    sub.add_parser("check")
    sub.add_parser("selftest")
    f = sub.add_parser("fragmento")
    f.add_argument("npc")
    f.add_argument("--porque", required=True, help="a linha do histórico do vínculo (por que importa para ele/ela)")
    f.add_argument("--quando", help="quando e onde, para o effect do traço")
    a = sub.add_parser("auswahlen")
    a.add_argument("--alvos", required=True, help="primarios (Gemischt e herdados) | todos | id,id")
    for flag in ("--receptores", "--reviver", "--velhos", "--nao-velhos"):
        a.add_argument(flag)
    args = p.parse_args(argv)
    if args.cmd == "selftest":
        return selftest()
    m = Mesa()
    if args.cmd in ("auswahlen", "fragmento"):
        return {"auswahlen": auswahlen, "fragmento": fragmento}[args.cmd](m, args)
    return {"registro": registro, "check": check}[args.cmd](m)


if __name__ == "__main__":
    sys.exit(main())
