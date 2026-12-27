"""Infra dos testes: sandbox isolada e um mundo mínimo construído por turno.

Cada teste roda numa cópia temporária de ``universes/``, ``agents/`` e
``campaigns/_template`` apontada por ``RPG_ROOT``: o workspace real nunca é
tocado (lição L-18 do narutorpg). O mundo de teste é criado pelo MESMO
caminho do jogo — um turno ``creation.setup`` aplicado pelo engine —, uma vez
por processo; cada teste copia o mundo pronto e mexe só na própria cópia.
"""

from __future__ import annotations

import atexit
import copy
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parent.parent
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

from engine import turns as turns_mod  # noqa: E402
from engine.apply import ValidationFailed, apply_turn  # noqa: E402
from engine.campaign import Campaign  # noqa: E402
from engine.newcamp import new_campaign  # noqa: E402
from engine.universe import clear_cache, get_universe  # noqa: E402

CID = "teste"
PC = "pc_ana"
# a NPC do gosto do PC nasce com o corpo sob a roupa, com aréolas e mamilos (BODY_MISSING; recado nº 36)
BODY = "pele clara, seios médios de aréolas rosadas e mamilos curtos, ventre liso, pelos castanhos"
# e o peito pelas quatro perguntas, com o tamanho comparado (profile.chest; recado nº 38 B)
_LIFESPAN = {k: v.get("lifespan_years") for k, v in json.loads((REPO / "universes/mushoku_tensei/rules/races.json")
                                                             .read_text(encoding="utf-8"))["races"].items() if isinstance(v, dict)}
CHEST = {"shape": "redondos e altos (teste)", "size": "cada um com uns 14 cm de lado a lado (teste)",
         "areolae": "uns 4 cm, rosadas como a boca dela (teste)", "nipples": "curtos, rosados, sobem no frio (teste)"}
START_DAY = 162000  # K450 Primavera 1 (preset mundo_pleno_v7)
# pasta só dos sandboxes: no Windows, excluí-la do antivírus corta o exame de cada arquivo novo sem abrir o %TEMP% inteiro
SANDBOXES = Path(tempfile.gettempdir()) / "rpg-testes"
_GOLDEN: dict[bool, Path] = {}  # workspace pronto por processo, com e sem a campanha de teste
# universes/ e agents/ o teste só lê: hard link em vez de cópia (~200 -> ~80 ms por teste com o antivírus, 27/12); a
# campanha segue copiada, porque o engine escreve nela. O teste que escreve por cima de um link reprova no tearDown.
_READ_ONLY = ("universes", "agents")
_LINKED: dict[Path, dict[Path, tuple]] = {}


def _sig(f: Path) -> tuple | None:
    try:
        st = f.stat()
    except FileNotFoundError:
        return None
    return st.st_size, st.st_mtime_ns


def _unlinking(write):
    def wrapped(self: Path, *a, **kw):
        try:
            if self.stat().st_nlink > 1:
                self.unlink()
        except FileNotFoundError:
            pass
        return write(self, *a, **kw)
    return wrapped


def _link_or_copy(golden: Path, src: str, dst: str) -> None:
    if Path(src).relative_to(golden).parts[0] in _READ_ONLY:
        try:
            return os.link(src, dst)
        except OSError:  # outro volume ou sistema sem link: a cópia de sempre
            pass
    shutil.copy2(src, dst)


# ---------------------------------------------------------------- fichas
def character(cid: str, kind: str = "npc", *, name: str | None = None, race: str = "race_humano",
              birth: tuple[int, str, int] = (430, "primavera", 1), attrs: dict | None = None, hp: int = 10,
              mana: tuple[int, int] = (50, 50), location: str = "loc_vila", disciplines: dict | None = None,
              sword_rank: str | None = None, guild_rank: str | None = None, money: int | None = None,
              origin: str = "native", carried: list | None = None, traits: list | None = None,
              faction_ids: list | None = None, status: str = "alive", canon_ref: str | None = None,
              physically_adult: bool | None = None, body: str | None = None) -> dict:
    base = {"FOR": 10, "AGI": 10, "VIT": 10, "INT": 10, "CON": 10, "CAR": 10}
    base.update(attrs or {})
    # PV máximo = 10 + 2×mod(VIT) + 2×marcos físicos (SM §6): o PV pedido vira marcos registrados
    milestones = max(0, (hp - (10 + 2 * ((base["VIT"] - 10) // 2))) // 2)
    sheet = _character(cid, kind, name, race, birth, base, hp, mana, location, disciplines, sword_rank, guild_rank, money,
                       origin, carried, traits, faction_ids, status, canon_ref, physically_adult)
    sheet["stats"]["physical_milestones"] = milestones
    if race and _LIFESPAN.get(race, _LIFESPAN.get("race_humano")) != _LIFESPAN.get("race_humano"):
        sheet["profile"]["apparent_age"] = 25  # a raça que vive mais nasce com a aparente (APPARENT_AGE_MISSING; recado nº 39 A)
    if body:  # o corpo sob a roupa (rules/narration.json#portrait.slots.sob_a_roupa; recado nº 36) e o peito (nº 38 B)
        sheet["profile"]["body"] = body
        sheet["profile"]["chest"] = dict(CHEST)
    cats = json.loads((REPO / "universes/mushoku_tensei/rules/magic.json").read_text(encoding="utf-8"))["mana_categories"]
    fit = [k for k, v in cats.items() if isinstance(v, int) and v <= mana[1]] or ["pequena"]
    sheet["stats"]["mana"]["category"] = max(fit, key=lambda k: cats.get(k, 0))  # coerente com o máximo
    from engine.universe import get_universe
    from engine.validate import ac_derived
    sheet["stats"]["ac"] = ac_derived(get_universe("mushoku_tensei"), sheet)[0]  # a ficha nova do MT nasce na conta (leva 287)
    return sheet


def _character(cid, kind, name, race, birth, base, hp, mana, location, disciplines, sword_rank, guild_rank, money,
               origin, carried, traits, faction_ids, status, canon_ref, physically_adult) -> dict:
    return {
        "id": cid, "kind": kind, "canon_ref": canon_ref, "status": status,
        "profile": {"name": name or cid, "race": race, "sex": "f",
                    "birth": {"year": birth[0], "season": birth[1], "day": birth[2]},
                    "physically_adult": physically_adult, "origin": origin,
                    "appearance": f"aparência de {cid} (teste)", "personality": "", "voice": "", "background": "",
                    # 2 marcas que nenhuma família conta: as fichas de teste não enchem a mesa de uma família só
                    # (PORTRAIT_COMMON recusa a ficha nova de famílias acima de 1/4; recado nº 39 B1)
                    "marks": [f"detalhe próprio de {cid} (teste)", f"outro detalhe de {cid} (teste)"],
                    "outfit": f"roupa de {cid} (teste)",  # recado nº 33
                    "stance": {"nao_suporta": f"quem mente para {cid} (teste)"},  # recado nº 35
                    # o dado do temperamento e da guarda pede a linha e o qual (TEMPERAMENT_LINE; recado nº 38 D)
                    "guard_line": f"como {cid} convive com a guarda (teste)", "fetish": f"o fetiche de {cid} (teste)",
                    "desire_line": f"como o temperamento aparece em {cid} (teste)",
                    "earth_background": None, "wants": "", "wound": ""},
        "stats": {"attributes": base, "hp": {"current": hp, "max": hp},
                  "mana": {"current": mana[0], "max": mana[1], "category": "media"}, "ac": 10, "physical_milestones": 0},
        "abilities": {"disciplines": disciplines or {}, "silent_casting": [], "sword": {"school": None, "rank": sword_rank},
                      "touki": None, "techniques": [], "traits": traits or [], "languages": ["lingua_humana"]},
        "training": {}, "inventory": {"carried": carried or [], "equipped": {}},
        # money só no PC e em quem divide a bolsa com ele (economy.json#npc_money)
        **({"money": {"copper": 100 if money is None else money}} if kind == "pc" or money is not None else {}),
        "location": location, "conditions": [], "injuries": [], "titles": [],
        "guild": {"rank": guild_rank, "completed": {}, "consecutive": 0}, "faction_ids": faction_ids or [],
    }


# quem ataca com arma a carrega (rules/combat.json#weapon_carried)
ARMS = [{"id": "item_espada", "name": "Espada longa", "qty": 1, "weight_kg": 1.5, "value_copper": 800, "weapon": "espada"},
        {"id": "item_arco", "name": "Arco curto", "qty": 1, "weight_kg": 1.0, "value_copper": 300, "weapon": "arco"}]


def create(by: str, rel: str, value: dict) -> dict:
    return {"by": by, "op": "create", "file": rel, "value": value}


def power(pid, name, scale, capital, population, relation, agenda, face, next_day) -> dict:
    """Poder do mapa político com a ficha inteira (gm/governance.md): rosto, ferida e relógio na escala da camada."""
    return {"id": pid, "name": name, "scale": scale, "capital": capital, "population": population, "relation_to_pc": relation,
            "agenda": agenda, "face": face, "wound": "o que perdeu antes", "clock": {"name": agenda, "segments": 4, "filled": 0,
            "cadence_days": next_day - START_DAY, "next_tick_day": next_day, "on_complete": f"se ninguém impedir: {agenda}"}}


def setup_fields() -> dict:
    """Mundo mínimo: uma vila em Roa, o PC, três NPCs, uma facção, fios, quest, conhecimento."""
    today = START_DAY
    pc = character(PC, "pc", name="Ana", birth=(432, "primavera", 1), attrs={"INT": 14, "CON": 15, "CAR": 12, "FOR": 8},
                   hp=12, mana=(100, 100), disciplines={"agua": "intermediario"}, guild_rank="E", money=1000)
    bruno = character("npc_bruno", name="Bruno", attrs={"FOR": 14}, hp=14, guild_rank="D", disciplines={"fogo": "iniciante"})
    bruno["profile"]["build"] = "1,64 m, atarracado, braços grossos, barriga firme sob o colete de couro"
    carla =character("npc_carla", name="Carla", faction_ids=["fac_guarda"], sword_rank="intermediario", carried=[ARMS[0]])
    carla["profile"]["build"] = "1,80 m, alta e seca, ombros de quem carrega lança, quadris estreitos sob o gibão"  # BUILD_MISSING
    davi = character("npc_davi", name="Davi", location="loc_ars")
    ops = [
        create("world", "world/locations/loc_vila.json",
               {"id": "loc_vila", "name": "Vila de Teste", "kind": "vila", "parent": "loc_roa", "fauna_band": None,
                "description": "vila de teste junto a Roa"}),
        create("world", "world/locations/loc_mata.json",
               {"id": "loc_mata", "name": "Mata do Teste", "kind": "ermo", "parent": "loc_fittoa", "fauna_band": ["E", "C"],
                "description": "mata com faixa de fauna declarada"}),
        create("rules", f"entities/characters/{PC}.json", pc),
        create("rules", "entities/characters/npc_bruno.json", bruno),
        create("rules", "entities/characters/npc_carla.json", carla),
        create("rules", "entities/characters/npc_davi.json", davi),
        create("world", "entities/factions/fac_guarda.json",
               {"id": "fac_guarda", "canon_ref": None, "name": "Guarda da Vila", "kind": "milicia", "base": "loc_vila",
                "sovereignty": {"kind": "subordinada", "of": "loc_asura"},
                "agenda": "manter a estrada segura", "members": ["npc_carla"],
                "clocks": [{"id": "clk_patrulha", "name": "Patrulha da estrada", "segments": 4, "filled": 0,
                            "cadence_days": 5, "next_tick_day": today + 5, "on_complete": "A estrada fica segura"}]}),
        {"by": "world", "op": "set", "file": "world/political_map.json", "path": "powers", "value": [
            power("fac_guarda", "Guarda da Vila", "cidade", "loc_vila", 30, "neutral", "manter a estrada segura", "Carla", today + 30),
            power("pot_asura", "Reino de Asura", "reino", "loc_asura", None, "unaware", "a coroa para o príncipe mais velho",
                  "Darius", today + 60),
            power("pot_milis", "Igreja de Milis", "mundo", "loc_continente_milis", None, "unaware", "fechar o Cisma antes do Papa morrer",
                  "Harry", today + 90)]},
        {"by": "world", "op": "set", "file": "threads.json", "path": "threads", "value": [
            {"id": "th_lobos", "title": "Lobos na mata", "nature": "aventura", "status": "active", "hook": "uivos à noite",
             "clock": {"segments": 3, "filled": 0, "cadence_days": 3, "next_tick_day": today + 3}, "on_complete": "Os lobos atacam a vila",
             "related": []},
            {"id": "th_imposto", "title": "Imposto novo", "nature": "politico", "status": "active", "hook": "arautos na praça",
             "clock": {"segments": 6, "filled": 0, "cadence_days": 30, "next_tick_day": today + 30}, "on_complete": "", "related": []},
            {"id": "th_carla", "title": "Carla quer subir", "nature": "pessoal", "status": "active", "hook": "treina sozinha",
             "clock": {"segments": 4, "filled": 0, "cadence_days": None, "next_tick_day": None}, "on_complete": "", "related": []}]},
        {"by": "world", "op": "set", "file": "agent_state/world.json", "path": "scheduled", "value": [
            {"id": "SCH0001", "day": today + 2, "status": "pending", "description": "Feira na vila",
             "event": {"type": "world", "summary": "A feira mensal enche a praça da vila", "location": "loc_vila", "importance": 2}}]},
        create("world", "agent_state/npc_bruno.json",
               {"npc": "npc_bruno", "goals": [{"id": "G1", "text": "proteger a vila", "priority": 3, "status": "active"}],
                "plan": None, "intentions": [], "mood": "calmo", "next_initiative": {"day": today + 4},
                "last_decision": None, "reflections": []}),
        create("rules", "relationships/npc_bruno.json",
               {"from": "npc_bruno", "edges": [{"to": PC, "bond": 1, "attitude": "neutral", "romance": False, "wants": "",
                                                "wound": "", "last_scene": None, "history": []}]}),
        create("rules", f"relationships/{PC}.json",
               {"from": PC, "edges": [{"to": "npc_bruno", "bond": 1, "attitude": "neutral", "romance": False, "wants": "",
                                       "wound": "", "last_scene": None, "history": []}]}),
        create("rules", "quests/quest_ratos.json",
               {"id": "quest_ratos", "title": "Ratos no celeiro", "type": "guild", "rank": "E", "giver": "npc_bruno",
                "status": "open", "accepted_by": None, "objectives": [{"id": "o1", "text": "limpar o celeiro", "done": False}],
                "progress": {"segments": 2, "filled": 0}, "deadline_day": today + 6, "reward": {"copper": 4, "other": []},
                "on_fail": "o celeiro perde a safra", "on_ignore": "outro aventureiro aceita",
                "briefing": "ratos no celeiro de Bruno; prova: os rabos; 6 dias"}),
    ]
    knowledge = [
        {"holder": "npc_bruno", "item": {"belief": "O moleiro deve dinheiro ao agiota", "about": ["npc_bruno"], "source": "told",
                                         "via": "npc_carla", "confidence": "medium"}},
        {"holder": "_region_loc_roa", "item": {"belief": "A estrada de Ars anda perigosa", "about": [], "source": "rumor",
                                               "confidence": "medium"}},
        {"holder": "_faction_fac_guarda", "item": {"belief": "A patrulha passa pelo vau ao amanhecer", "about": ["fac_guarda"],
                                                   "source": "witnessed", "confidence": "high", "secret": True}},
        {"holder": "npc_davi", "item": {"belief": "O tesouro está enterrado sob o carvalho", "about": [], "source": "deduced",
                                        "confidence": "low", "secret": True}},
    ]
    return {
        "player_input": "sessão zero (teste)",
        "intent": {"type": "creation.setup", "actor": None, "targets": [], "summary": "mundo de teste"},
        "state_changes": ops,
        "knowledge_changes": knowledge,
        "events": [{"type": "creation", "summary": "Ana chega à vila de teste", "actors": [PC], "location": "loc_vila",
                    "witnesses": ["npc_bruno"], "importance": 2}],
        "scene": {"location": "loc_vila", "time_label": "manhã", "present": [PC, "npc_bruno", "npc_carla"],
                  "situation": "praça da vila", "last_image": "o poço da praça"},
        "menu": {"options": ["a", "b", "c", "d", "e"], "free": "6. Outra ação (descreva)"},
        "memory": {"episodic": "Ana chega à vila", "persistent": [
            {"kind": "goal", "text": "Ana quer o rank D", "importance": 5}], "resolve_persistent": [], "chronicle": None},
        "mentions": [PC, "npc_bruno", "npc_carla", "loc_vila"],
        "narrative": "A vila acorda. Bruno, uns 30 anos e 1,64 m, abre a forja; Carla, beirando os 40 e 1,80 m, vigia o poço.",  # recado nº 39 A
    }


# ---------------------------------------------------------------- sandbox
class SandboxCase(unittest.TestCase):
    """Cada teste ganha um workspace temporário (RPG_ROOT), cópia do mundo pronto, e por padrão a campanha de teste."""

    with_campaign = True
    copy_demo = False
    strict_rolls = False  # o fixture narra "Ação de teste." antes de rolar: só o teste do ROLLS_UNSHOWN liga a recusa
    review_wants = False  # os NPCs do fixture decidem sem --checked: só o teste do NPC_WANTS_UNCHECKED liga a recusa
    review_bonds = False  # o Bruno do fixture anda com a Ana sem revisão de vínculo: só o teste do BOND_STALE liga a recusa
    review_attitudes = False  # e sem revisão de atitude: só o teste do ATTITUDE_STALE liga a recusa (e a linha do turn new)
    review_intimate = False  # nem do íntimo: só o teste do INTIMATE_STALE liga a recusa (e a linha do turn new)
    # o dado do temperamento soma ops ao turn new e gasta o rng fixo dos testes: só os testes dele o ligam (recado nº 38 D)
    roll_temperament = False
    # os prazos da tabela (rumor, migração, estação) no realista; o preset é instantâneo: só os testes do ritmo o ligam
    world_pace = "realista"

    def setUp(self) -> None:
        SANDBOXES.mkdir(exist_ok=True)
        self._tmp = tempfile.mkdtemp(prefix="rpg-test-", dir=SANDBOXES)
        self.root = Path(self._tmp)
        self._old_root = os.environ.get("RPG_ROOT")
        patches = ([] if self.strict_rolls else [("engine.apply.unseen_rolls", [])]) + \
            ([] if self.review_wants else [("engine.apply_npc.wants_review", None), ("engine.memory.wants_review", None)]) + \
            ([] if self.review_bonds else [("engine.apply._check_bond_review", None)]) + \
            ([] if self.review_attitudes else [("engine.world.attitude_due", {})]) + \
            ([] if self.review_intimate else [("engine.world.intimate_due", {})]) + \
            ([] if self.roll_temperament else [("engine.turns.temperament_ops", None), ("engine.turns._temperament_new", None)])
        for target, value in patches:
            patcher = mock.patch(target, return_value=value)
            patcher.start()
            self.addCleanup(patcher.stop)
        for name in ("write_text", "write_bytes"):  # o teste que escreve num link ganha o próprio arquivo, sem tocar a base
            patcher = mock.patch.object(Path, name, _unlinking(getattr(Path, name)))
            patcher.start()
            self.addCleanup(patcher.stop)
        golden = self._golden()
        shutil.copytree(golden, self.root, dirs_exist_ok=True, copy_function=lambda a, b: _link_or_copy(golden, a, b))
        if self.copy_demo:
            shutil.copytree(REPO / "campaigns" / "demo_roa", self.root / "campaigns" / "demo_roa")
        os.environ["RPG_ROOT"] = str(self.root)
        clear_cache()
        if self.with_campaign:
            self.c = Campaign.open(CID)
            if self.world_pace != "realista":
                self.set_pace(self.world_pace)

    def set_pace(self, pace: str) -> None:
        """config.world_pace da campanha de teste (rules/calendar.json#world_pace)."""
        meta = self.reopen().load_copy("campaign.json")
        meta["config"]["world_pace"] = pace
        self.c.write_now("campaign.json", meta)
        self.reopen()

    def _golden(self) -> Path:
        """O workspace é montado UMA vez por processo e cada teste copia a pasta pronta: refazer cópia, campanha e turno
        de criação a cada teste era ~450 ms de 600 testes (81% da suíte no Windows, 2026-10-27). Isolamento igual."""
        if self.with_campaign not in _GOLDEN:
            root = Path(tempfile.mkdtemp(prefix="rpg-golden-", dir=SANDBOXES))
            atexit.register(shutil.rmtree, root, True)
            # source/ é matéria-prima do autor: o jogo nunca a carrega (AGENTS §10), e copiá-la era ~38% da cópia
            shutil.copytree(REPO / "universes", root / "universes", ignore=shutil.ignore_patterns("source"))
            shutil.copytree(REPO / "agents", root / "agents")
            (root / "campaigns").mkdir()
            shutil.copytree(REPO / "campaigns" / "_template", root / "campaigns" / "_template")
            if self.with_campaign:
                os.environ["RPG_ROOT"] = str(root)
                clear_cache()
                new_campaign(CID, pc=PC, title="Teste", pool_lines=50)
                c = Campaign.open(CID)
                meta = c.load_copy("campaign.json")
                meta["config"]["world_pace"] = "realista"
                meta["config"].pop("npc_sheet", None)  # a campanha de teste é da ficha velha; os testes da nova a ligam (P-11 leva C)
                c.write_now("campaign.json", meta)
                self.play(Campaign.open(CID), **setup_fields())
            _GOLDEN[self.with_campaign] = root
            _LINKED[root] = {f: _sig(f) for d in _READ_ONLY for f in (root / d).rglob("*") if f.is_file()}
        return _GOLDEN[self.with_campaign]

    def tearDown(self) -> None:
        if self._old_root is None:
            os.environ.pop("RPG_ROOT", None)
        else:
            os.environ["RPG_ROOT"] = self._old_root
        clear_cache()
        shutil.rmtree(self._tmp, ignore_errors=True)
        golden = _GOLDEN.get(self.with_campaign)
        if golden and (hit := [f for f, sig in _LINKED[golden].items() if _sig(f) != sig]):
            del _GOLDEN[self.with_campaign]  # o próximo teste remonta a base intacta
            raise AssertionError(f"o teste escreveu por cima de {hit[0].relative_to(golden)}, que é um link para a base de "
                                 f"todos: apague (unlink) antes de escrever (tests/support.py, _link_or_copy)")

    # ------------------------------------------------------------ turnos
    def reopen(self) -> Campaign:
        """Simula fechar e reabrir o jogo: instância nova, sem cache, lendo só o disco."""
        clear_cache()
        self.c = Campaign.open(CID)
        return self.c

    def propose(self, c: Campaign | None = None, **fields) -> str:
        c = c or self.c
        tid, _ = turns_mod.new_turn(c, fields.pop("player_input", "ação de teste"), "")
        rel = f"turns/{tid}.json"
        turn = c.load_copy(rel)
        intent = fields.pop("intent", None)
        turn["intent"] = {**turn["intent"], "type": "explore.search", "summary": "ação de teste", **(intent or {})}
        turn["resolution"] = "ação de teste"  # turno sem nada é TURN_EMPTY; o teste que o quer passa resolution=""
        if turn["player_input"] and not turn["intent"]["type"].startswith(("meta.", "creation.", "world.")):
            turn["narrative"] = "Ação de teste."  # turno de jogo sem narração é NARRATIVE_MISSING; o teste que o quer passa narrative=""
        for key, value in fields.items():
            turn[key] = copy.deepcopy(value)
        fame = json.dumps([o for o in turn.get("state_changes") or [] if o.get("file") == "world/fame.json"])
        if turn.get("narrative") == "Ação de teste." and "narrative" not in fields and fame != "[]":  # a fama pede a 📈 (FAME_LINE)
            regions = sorted(set(re.findall(r"loc_\w+", fame)))
            turn["narrative"] += "\n\n📈 " + " · ".join(str((c.location(r) or {}).get("name") or r) for r in regions)
        c.write_now(rel, turn)
        return tid

    def play(self, c: Campaign | None = None, **fields):
        c = c or self.c
        tid = self.propose(c, **fields)
        return apply_turn(c, tid)

    def assert_refused(self, code: str, c: Campaign | None = None, **fields) -> list[str]:
        """O turno é recusado com ``code`` e NADA muda em disco (tudo ou nada)."""
        c = c or self.c
        tid = self.propose(c, **fields)
        before = snapshot(c.root)
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(c, tid)
        codes = ctx.exception.report.codes()
        self.assertIn(code, codes, f"esperava {code}, veio {codes}: {ctx.exception.report.errors}")
        self.assertEqual(before, snapshot(c.root), "turno recusado alterou arquivos")
        self.assertEqual(c.staged_files(), [], "staging não foi descartado")
        turns_mod.discard_turn(c, tid)
        return codes

    # ------------------------------------------------------------ leitura
    def char(self, cid: str = PC) -> dict:
        return self.reopen().character(cid)

    def load(self, rel: str, default=None):
        return Campaign.open(CID).load(rel, default)

    @property
    def u(self):
        return get_universe("mushoku_tensei")


def snapshot(root: Path) -> dict[str, str]:
    from engine.apply import STANDING_CACHE

    out = {}
    for p in sorted(root.rglob("*")):
        if p.is_file() and p.name != STANDING_CACHE:  # o atalho do validate não é estado
            out[str(p.relative_to(root))] = hashlib.sha256(p.read_bytes()).hexdigest()
    return out


def op(by: str, kind: str, rel: str, path: str, value=None, **extra) -> dict:
    d = {"by": by, "op": kind, "file": rel, "path": path}
    if value is not None or kind in ("set",):
        d["value"] = value
    d.update(extra)
    return d
