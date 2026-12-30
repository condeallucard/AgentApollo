"""Acesso ao módulo de universo: manifesto, regras (JSON) e cânone.

O engine não tem cópia própria de nenhuma tabela: tudo vem de
``universes/<id>/rules/*.json``. As chaves lidas estão listadas em
``engine/README.md``.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Any

from .errors import EngineError
from .jsonio import load_json
from .paths import universes_dir

# Camadas de autoridade (a de cima sempre vence):
#   project            — o mundo e o RPG do autor (transpostos para canon/ e rules/)
#   obra               — a obra original: só SOMA onde o projeto não fala, nunca contradiz
#   rpg_interpretation — lacuna preenchida pelo sistema / outros RPGs, adaptada ao mundo
#   rpg_created        — criação nova do sistema: NÃO pertence ao cânone
CONFIDENCE_LEVELS = ("project", "obra", "rpg_interpretation", "rpg_created")

# Camada base (Demiurgus T-017): regra do engine sem mundo, que todo universo herda. Não é universo (sem
# universe.json): universes/_base/rules/<nome>.json. Ordem da fusão: base → pai (manifesto ``extends``) → universo.
BASE_ID = "_base"


def merge_rules(low: Any, high: Any) -> Any:
    """Fusão por chave: dicionário funde fundo; qualquer outro valor de ``high`` substitui o de ``low``."""
    if not (isinstance(low, dict) and isinstance(high, dict)):
        return high
    out = dict(low)
    for k, v in high.items():
        out[k] = merge_rules(low[k], v) if k in low else v
    return out


def worlds_line(root: Path | None = None) -> str:
    """Os mundos jogáveis (pasta com universe.json e ponto de entrada), com o nome e os presets: a sessão zero os oferece."""
    out = []
    for m in sorted((root or universes_dir()).glob("*/universe.json")):
        data = load_json(m)
        if data.get("presets"):
            out.append(f"{m.parent.name} ({data.get('name') or m.parent.name}; pontos de entrada: {', '.join(data['presets'])})")
    return "; ".join(out) or "nenhum"


class Universe:
    def __init__(self, uid: str, root: Path | None = None):
        self.id = uid
        self.root = (root or universes_dir()) / uid
        manifest = self.root / "universe.json"
        if not manifest.exists():
            raise EngineError("UNIVERSE_NOT_FOUND", f"universo não encontrado: {uid}; os mundos: {worlds_line(root)}")
        self.manifest = load_json(manifest)
        self._rules: dict[str, Any] = {}
        self._canon: dict[str, dict] | None = None

    # ---------------------------------------------------------------- rules
    def rule_dirs(self) -> list[Path]:
        """As pastas de regra na ordem da fusão (a última vence): a base, os pais do ``extends`` e o próprio universo."""
        chain, seen, u = [], {self.id}, self
        while u.manifest.get("extends"):
            parent = u.manifest["extends"]
            if parent in seen:
                raise EngineError("UNIVERSE_CYCLE", f"extends em ciclo: {' → '.join([*seen, parent])}")
            seen.add(parent)
            u = Universe(parent, self.root.parent)
            chain.append(u)
        dirs = [self.root.parent / BASE_ID / "rules"]
        dirs += [p.root / p.manifest.get("rules_dir", "rules") for p in reversed(chain)]
        return dirs + [self.root / self.manifest.get("rules_dir", "rules")]

    def rules(self, name: str) -> dict:
        if name not in self._rules:
            paths = [d / f"{name}.json" for d in self.rule_dirs() if (d / f"{name}.json").exists()]
            if not paths:  # a mensagem de sempre, com o caminho do próprio universo
                load_json(self.root / self.manifest.get("rules_dir", "rules") / f"{name}.json")
            data = load_json(paths[0])
            for p in paths[1:]:
                nxt = load_json(p)
                if name == "index":  # 📇: as situações somam (o universo primeiro), as outras chaves fundem
                    sit = [*nxt.get("situations", []), *(s for s in data.get("situations", [])
                                                         if s.get("when") not in {x.get("when") for x in nxt.get("situations", [])})]
                    data = {**merge_rules(data, nxt), "situations": sit}
                else:
                    data = merge_rules(data, nxt)
            self._rules[name] = data
        return self._rules[name]

    def optional_rules(self, name: str) -> dict:
        """A regra que só um universo traz (Demiurgus, Solo Leveling): sem o arquivo em nenhuma camada, {} e nada liga."""
        if not any((d / f"{name}.json").exists() for d in self.rule_dirs()):
            return {}
        return self.rules(name)

    @property
    def ranks(self) -> list[str]:
        return list(self.rules("ranks")["order"])

    def rank_index(self, rank: str | None) -> int:
        """1..7 para ranks válidos; 0 para ausente."""
        if rank is None:
            return 0
        order = self.ranks
        if rank not in order:
            raise EngineError("BAD_RANK", f"rank desconhecido: {rank}")
        return order.index(rank) + 1

    @property
    def money_label(self) -> str:
        """O nome do dinheiro do estado nas mensagens (rules/economy.json#unit_label; sem ele, cobres, o do MT)."""
        return self.rules("economy").get("unit_label") or "cobres"

    @property
    def guild_ranks(self) -> list[str]:
        return list(self.rules("guild")["ranks"])

    @property
    def work_ranks(self) -> list[str]:
        """Os ranks da instituição de trabalho do universo (Demiurgus T-034): o nome neutro para o código novo."""
        return self.guild_ranks

    @property
    def attributes(self) -> list[str]:
        return list(self.manifest["attributes"])

    def role(self, name: str) -> str | None:
        """O atributo do universo que cumpre o papel do engine (FOR, AGI, VIT, INT, SAB, CAR; CON é o da conjuração), ou None
        se ele não tem esse papel (Demiurgus T-034: o manifesto mapeia o papel em ``attribute_aliases``; a tabela que o
        Mestre lê é ``rules/attributes.json#roles``, P-14)."""
        name = self.manifest.get("attribute_aliases", {}).get(name.upper(), name.upper())
        return name if name in self.attributes else None

    @property
    def resource(self) -> dict:
        """O recurso de energia (Demiurgus T-034): ``universe.json#resource``; o campo de estado é ``stats.mana`` em todo
        universo (compatível com o save); o que muda é o nome que o Mestre lê."""
        return {"label": "mana", **(self.manifest.get("resource") or {})}

    def attribute(self, name: str) -> str:
        aliases = self.manifest.get("attribute_aliases", {})
        name = aliases.get(name.upper(), name.upper())
        if name not in self.attributes:
            raise EngineError("BAD_ATTRIBUTE", f"atributo desconhecido: {name}")
        return name

    def attr_migration(self, attrs: dict, stats: dict | None = None) -> dict | None:
        """A ficha com os atributos de antes da troca (rules/attributes.json#migration: novo ← from, take max ou o primeiro):
        {"old": [chaves velhas], "new": {novo: valor}, "feats": {novo: imagens}, "bands": {novo: faixa}}; None quando a
        ficha já tem os do universo (P-14). Os feitos casuais da chave velha vão junto (stats.casual_feats e
        casual_feats_band): o que juntou dois atributos fica com as imagens do que deu o valor e ao menos uma de cada outro,
        até o máximo de imagens (rules/attributes.json#casual_feats.images)."""
        mig = {k: v for k, v in (self.rules("attributes").get("migration") or {}).items() if isinstance(v, dict)}
        old = sorted({f for m in mig.values() for f in m.get("from", []) if f in attrs and f not in self.attributes})
        if not old:
            return None
        stats = stats or {}
        feats_in, bands_in = stats.get("casual_feats") or {}, stats.get("casual_feats_band") or {}
        cap = int(((self.rules("attributes").get("casual_feats") or {}).get("images") or [2, 3])[-1])
        new, feats, bands = {}, {}, {}
        for k, m in mig.items():
            src = [f for f in m.get("from", []) if isinstance(attrs.get(f), int)]
            if k not in attrs and src:
                win = max(src, key=lambda f: attrs[f]) if m.get("take") == "max" else src[0]
                new[k] = attrs[win]
            else:
                win = None
            moving = [f for f in m.get("from", []) if f in old and isinstance(feats_in.get(f), list) and feats_in[f]]
            if k in (stats.get("casual_feats") or {}) or not moving:
                continue
            first = win if win in moving else moving[0]
            others = [f for f in moving if f != first]
            imgs = list(feats_in[first][:max(1, cap - len(others))])
            for f in others:
                imgs += [x for x in feats_in[f] if x not in imgs][:1]
            feats[k] = imgs[:cap]
            if bands_in.get(first):
                bands[k] = bands_in[first]
        return {"old": old, "new": new, "feats": feats, "bands": bands}

    def attr_migration_message(self, cid: str, moved: dict) -> str:
        feats = [f"stats.casual_feats.{k} ({len(v)} imagens das chaves velhas)" for k, v in moved.get("feats", {}).items()]
        return (f"{cid}: ficha com os atributos de antes ({', '.join(moved['old'])}); o universo tem {', '.join(self.attributes)} "
                f"(rules/attributes.json#migration). Num turno meta.retcon, com a mesa parada: "
                + "; ".join(f"op set {cid} stats.attributes.{k} {v}" for k, v in moved["new"].items()) + "; "
                + "; ".join(f"op remove {cid} stats.attributes.{k}" for k in moved["old"])
                + (f"; os feitos casuais vão junto: {', '.join(feats)}, a faixa em casual_feats_band, e saem as chaves velhas de "
                   f"casual_feats e casual_feats_band (engine.universe.Universe.attr_migration diz as imagens)" if feats else ""))

    def sheet_attribute(self, ch: dict, attr: str) -> int:
        """O atributo cru da ficha; a ficha velha (sem o atributo, com os de antes da troca) recusa com ATTR_RENAMED e as ops,
        nunca KeyError (pedido do autor de 2026-12-30: 'faça recusar a ficha velha')."""
        attrs = (ch.get("stats") or {}).get("attributes") or {}
        if attr not in attrs:
            moved = self.attr_migration(attrs, ch.get("stats"))
            if moved:
                raise EngineError("ATTR_RENAMED", self.attr_migration_message(str(ch.get("id") or "?"), moved))
            raise EngineError("SCHEMA", f"{ch.get('id') or '?'}: a ficha não tem o atributo {attr}")
        return int(attrs[attr])

    def calendar(self) -> dict:
        return self.rules("calendar")

    def maturation_age(self) -> int | None:
        """A idade em que o tanque trava (MT-CAN-02); None no universo em que a reserva cresce a vida toda (o Naruto)."""
        age = self.rules("magic").get("maturation_age")
        return None if age is None else int(age)

    def content_adult_age(self) -> int:
        return int(self.rules("races")["content_adult_age"])

    def race(self, race_id: str) -> dict | None:
        return self.rules("races")["races"].get(race_id)

    # ---------------------------------------------------------------- canon
    def canon_dir(self) -> Path:
        return self.root / self.manifest.get("canon_dir", "canon")

    def canon_files(self) -> list[Path]:
        return sorted(p for p in self.canon_dir().rglob("*.json") if p.name != "index.json")

    def canon(self) -> dict[str, dict]:
        """id -> registro (com '_file' e '_defaults'). Construído na hora."""
        if self._canon is None:
            index: dict[str, dict] = {}
            for path in self.canon_files():
                data = load_json(path)
                defaults = data.get("defaults", {})
                for entry in data.get("entries", []):
                    rec = dict(entry)
                    rec["_file"] = path.relative_to(self.root).as_posix()
                    rec["_defaults"] = defaults
                    index.setdefault(entry["id"], rec)
            self._canon = index
        return self._canon

    def canon_get(self, cid: str) -> dict | None:
        return self.canon().get(cid)

    def obra_notes(self) -> dict[str, dict]:
        """Notas 'obra original ≠ este mundo' (adaptation/obra_original.json): o que NÃO importar."""
        path = self.root / self.manifest.get("adaptation_dir", "adaptation") / "obra_original.json"
        if not path.exists():
            return {}
        return {d["id"]: d for d in load_json(path).get("entries", [])}

    def source_siglas(self) -> dict[str, list[str]]:
        """Siglas de fonte aceitas por camada (manifesto ``source_siglas``)."""
        return {k: list(v) for k, v in self.manifest.get("source_siglas", {}).items()}

    def preset(self, name: str) -> dict:
        rel = self.manifest.get("presets", {}).get(name)
        if not rel:
            raise EngineError("PRESET_NOT_FOUND", f"preset não encontrado em {self.id}: {name} (os do universo: "
                                                  f"{', '.join(self.manifest.get('presets') or {}) or 'nenhum: engine new sem --preset'})")
        return load_json(self.root / rel)


@lru_cache(maxsize=8)
def _cached(uid: str, root: str) -> Universe:
    return Universe(uid, Path(root))


def get_universe(uid: str) -> Universe:
    return _cached(uid, str(universes_dir()))


def clear_cache() -> None:
    _cached.cache_clear()
