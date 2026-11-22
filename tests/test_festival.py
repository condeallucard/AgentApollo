"""O Festival da Colheita, as almas e a Gula (plano Tensura §3 e §4; decisões do autor 2026-11-11). Regra do sistema, opt-in
da ficha (rules/combat.json#outside_powers.festival, souls e steals_power.steals_above/lends_power):

- a Iniciação só por uma porta (FESTIVAL_DOOR), o despertar depois dos dias (FESTIVAL_EARLY), tudo ou nada
  (FESTIVAL_INCOMPLETE), com o Presente pela árvore (FESTIVAL_GIFT_MISSING); no sono, nem as defesas valem;
- as almas só pelas mortes do turno (SOULS_UNSEEN);
- a Gula sem teto de rank, mas o vivo resiste (PREDATION_RESISTED); Receber e Fornecer só na árvore (LEND_OUTSIDE, LEND_UNKNOWN).
"""

from __future__ import annotations

import json
import unittest

from support import PC, SandboxCase, character, create, op

from engine import combat, grimoire
from engine.genealogy import GEN
from test_dadiva_viva import GiftBase

F = lambda cid: f"entities/characters/{cid}.json"  # noqa: E731
DAY = 1440
EVO = {"into": "Gula", "at": "festival", "mechanics": {"steals_above": True, "lends_power": True}}
PRED = {"id": "predador", "kind": "dom", "name": "Predador", "effect": "devora", "mechanics": {"steals_power": True, "awakens": True,
                                                                                         "evolves": EVO}}
SABIO = {"id": "sabio", "kind": "dom", "name": "Sábio", "effect": "analisa",
         "mechanics": {"learns_resistance": True}, "resisted": [{"type": "fogo", "stage": "resistencia", "turn": "T000001"}]}
SLEEP = {"id": "dormindo", "source": "festival:E"}
LORDE = {"id": "lorde", "kind": "supreme", "name": "Lorde Demônio Verdadeiro", "source": "festival:E",
         "effect": "forma de vida espiritual", "mechanics": {"revives_at_zero": True}}
DOM = {"id": "dom_do_alvo", "kind": "dom", "name": "Preto", "effect": "o poder dele", "narrative_only": True}
RUI = "npc_rui_f"
MARCO = "marco:maior:teste"


def deep(x):
    return json.loads(json.dumps(x))


class FestivalBase(SandboxCase):
    def setUp(self) -> None:
        super().setUp()
        self.play(intent={"type": "meta.retcon"}, state_changes=[
            op("rules", "append", F(PC), "abilities.traits", deep(PRED), reason="retcon:teste"),
            op("rules", "append", F(PC), "abilities.traits", deep(SABIO), reason="retcon:teste"),
            op("rules", "set", F(PC), "stats.souls", 0, reason="retcon:teste")])

    def initiate(self, **extra):
        self.play(state_changes=[op("rules", "append", F(PC), "conditions", dict(SLEEP), reason=MARCO)], **extra)

    VOZ = [{"type": "world", "summary": "A Voz do Mundo anuncia o despertar de Ana", "public_summary": "uma voz sem dono anuncia um Lorde",
            "actors": [PC], "witnesses": ["npc_bruno"], "importance": 9, "feat": True, "feat_rank": "S",
            "reward_of": "@0", "reward": {"category": "corpo", "rank": "S", "item": "lorde",
                                                  "uso_hoje": "acorda com a mana triplicada"}}]

    def awaken(self, *, gula=True, lorde=True, mana=True, anula=True, more=()):
        mx = self.char()["stats"]["mana"]["max"]
        ops = [op("rules", "remove", F(PC), "conditions[id=dormindo]", None, reason="festival:E")]
        if gula:
            ops += [op("rules", "merge", F(PC), "abilities.traits[id=predador].mechanics", {"steals_above": True, "lends_power": True},
                       reason="festival:E"),
                    op("rules", "set", F(PC), "abilities.traits[id=predador].name", "Gula", reason="festival:E")]
        if lorde:
            ops.append(op("rules", "append", F(PC), "abilities.traits", deep(LORDE), reason="festival:E"))
        if mana:
            ops.append(op("rules", "inc", F(PC), "stats.mana.max", 2 * mx, reason="trait:lorde"))
        if anula:
            ops.append(op("rules", "set", F(PC), "abilities.traits[id=sabio].resisted",
                          [{"type": "fogo", "stage": "anulacao", "turn": "T000001"}], reason="festival:E"))
        return ops + list(more)


class FestivalTest(FestivalBase):
    def test_initiation_needs_a_door(self):
        self.assert_refused("FESTIVAL_DOOR", state_changes=[op("rules", "append", F(PC), "conditions", dict(SLEEP))])
        self.initiate()
        sleep = next(x for x in self.char()["conditions"] if x["id"] == "dormindo")
        self.assertEqual(sleep["since_day"], self.load("world/clock.json")["absolute_day"])

    def test_souls_door_consumes_them(self):
        self.play(intent={"type": "meta.retcon"}, state_changes=[op("rules", "set", F(PC), "stats.souls", 10000, reason="retcon:teste")])
        enter = op("rules", "append", F(PC), "conditions", dict(SLEEP))
        self.assert_refused("FESTIVAL_DOOR", state_changes=[enter])  # tem, mas não consome
        self.play(state_changes=[enter, op("rules", "inc", F(PC), "stats.souls", -10000, reason="festival:E")])
        self.assertEqual(self.char()["stats"]["souls"], 0)

    def test_only_who_awakens(self):
        self.play(intent={"type": "meta.config"}, state_changes=[
            op("rules", "merge", F(PC), "abilities.traits[id=predador].mechanics", {"awakens": False})])
        self.assert_refused("FESTIVAL_DOOR", state_changes=[op("rules", "append", F(PC), "conditions", dict(SLEEP), reason=MARCO)])

    def test_awakening_after_the_days_and_whole(self):
        self.initiate()
        self.assert_refused("FESTIVAL_EARLY", events=self.VOZ, state_changes=self.awaken())
        self.assert_refused("FESTIVAL_INCOMPLETE", time={"advance_minutes": 3 * DAY}, state_changes=self.awaken())  # sem a Voz
        self.assert_refused("FESTIVAL_INCOMPLETE", time={"advance_minutes": 3 * DAY}, events=self.VOZ, state_changes=self.awaken(gula=False))
        self.assert_refused("FESTIVAL_INCOMPLETE", time={"advance_minutes": 3 * DAY}, events=self.VOZ, state_changes=self.awaken(anula=False))
        self.assert_refused("FESTIVAL_INCOMPLETE", time={"advance_minutes": 3 * DAY}, events=self.VOZ, state_changes=self.awaken(lorde=False, mana=False))
        mx = self.char()["stats"]["mana"]["max"]
        self.play(time={"advance_minutes": 3 * DAY}, events=self.VOZ, state_changes=self.awaken())
        ch = self.char()
        self.assertEqual(ch["stats"]["mana"]["max"], 3 * mx)
        self.assertNotIn("dormindo", [x["id"] for x in ch["conditions"]])

    def test_the_awakening_pays_one_stage(self):
        self.play(intent={"type": "meta.retcon"}, state_changes=[op("rules", "set", F(PC), "abilities.traits[id=sabio].stage", 1,
                                                                     reason="retcon:teste")])
        self.assert_refused("BLESSING_STAGE", state_changes=[op("rules", "set", F(PC), "abilities.traits[id=sabio].stage", 2)])
        self.initiate()
        self.play(time={"advance_minutes": 3 * DAY},
                  events=self.VOZ, state_changes=self.awaken(more=[op("rules", "set", F(PC), "abilities.traits[id=sabio].stage", 2, reason="festival:E")]))

    def test_the_gift_goes_down_the_tree(self):
        tree = {"head": PC, "named": [{"id": "npc_bruno", "name": "Rigur", "by": PC, "event": "E", "bond": "pleno"}],
                "groups": [{"id": "g_lobos", "leader": "npc_bruno", "count": 30, "kind": "lobos", "form": "lobo", "bond": "pleno", "event": "E"}]}
        nome = {"id": "nome", "kind": "dom", "name": "Rigur", "source": f"nome:{PC}", "effect": "o nome", "mechanics": {"FOR": 1}}
        self.play(intent={"type": "meta.retcon"}, state_changes=[create("world", GEN, tree),
                                                                 op("rules", "append", F("npc_bruno"), "abilities.traits", nome)])
        self.initiate()
        gift = op("rules", "append", F("npc_bruno"), "abilities.traits",
                  {"id": "presente", "kind": "major", "name": "Presente", "source": "presente:E", "effect": "o que ele quis", "narrative_only": True})
        form = op("world", "set", GEN, "groups[id=g_lobos].form", "lobo tempestade")
        later = {"time": {"advance_minutes": 3 * DAY}}
        self.assert_refused("FESTIVAL_GIFT_MISSING", **later, events=self.VOZ, state_changes=self.awaken(more=[form]))
        self.assert_refused("FESTIVAL_GIFT_MISSING", **later, events=self.VOZ, state_changes=self.awaken(more=[gift]))
        self.play(**later, events=self.VOZ, state_changes=self.awaken(more=[gift, form]))

    def test_asleep_no_defense_holds(self):
        fator = {"id": "fator", "kind": "supreme", "name": "Fator", "effect": "escamas", "mechanics": {"form": {"name": "dracônico", "ac": 6}}}
        rui = character(RUI, name="Rui", hp=60, attrs={"FOR": 18}, sword_rank="rei",
                        carried=[{"id": "item_espada_rui", "name": "espada", "qty": 1, "weight_kg": 1, "value_copper": 100, "weapon": "espada"}])
        self.play(intent={"type": "creation.npc"}, state_changes=[create("world", F(RUI), rui),
                                                                  op("rules", "append", F(PC), "abilities.traits", fator),
                                                                  op("rules", "append", F(PC), "conditions", {"id": "forma", "source": "forma:fator"})])
        enc = {"active": True, "round": 1, "order": [RUI, PC],
               "participants": [{"id": RUI, "side": "rival", "initiative": 10}, {"id": PC, "side": "grupo", "initiative": 5}]}
        self.play(intent={"type": "combat.start"}, state_changes=[create("world", "world/encounter.json", enc)])
        line = combat.run_attack(self.reopen(), RUI, PC, weapon="espada", rng=lambda s: min(s, 10))["line"]
        self.assertIn("dracônico, CA +6", line)
        self.initiate()
        line = combat.run_attack(self.reopen(), RUI, PC, weapon="espada", rng=lambda s: min(s, 10))["line"]
        self.assertNotIn("dracônico, CA +6", line)


class FestivalPhasesTest(FestivalBase):
    """Leva D (autor 13/11, E35/E36): as fases vêm em turnos do sono e o despertar confere contra o retrato da Iniciação;
    resistência por efeito; o fator de mana do perfil; a Voz diz cada mudança; a ressurreição é fase opcional."""

    def test_phases_in_the_sleep(self):
        mx = self.char()["stats"]["mana"]["max"]
        self.initiate()
        cond = next(x for x in self.char()["conditions"] if x["id"] == "dormindo")
        self.assertEqual(cond["before"]["mana_max"], mx)
        self.play(time={"advance_minutes": DAY}, state_changes=[  # a reconstrução e a aquisição, num dia do sono
            op("rules", "merge", F(PC), "abilities.traits[id=predador].mechanics", {"steals_above": True, "lends_power": True},
               reason="festival:E"),
            op("rules", "set", F(PC), "abilities.traits[id=predador].name", "Gula", reason="festival:E"),
            op("rules", "append", F(PC), "abilities.traits", deep(LORDE), reason="festival:E"),
            op("rules", "inc", F(PC), "stats.mana.max", 2 * mx, reason="trait:lorde")])
        self.play(time={"advance_minutes": 2 * DAY}, events=self.VOZ, state_changes=self.awaken(gula=False, lorde=False, mana=False))
        self.assertEqual(self.char()["stats"]["mana"]["max"], 3 * mx)

    def test_one_stage_per_festival(self):
        self.play(intent={"type": "meta.retcon"}, state_changes=[op("rules", "set", F(PC), "abilities.traits[id=sabio].stage", 1,
                                                                     reason="retcon:teste")])
        self.initiate()
        self.play(state_changes=[op("rules", "set", F(PC), "abilities.traits[id=sabio].stage", 2, reason="festival:E")])
        self.assert_refused("BLESSING_STAGE", state_changes=[op("rules", "set", F(PC), "abilities.traits[id=sabio].stage", 3,
                                                                reason="festival:E")])

    def test_resistance_by_effect(self):
        self.initiate()
        keep_new = op("rules", "set", F(PC), "abilities.traits[id=sabio].resisted",
                      [{"type": "fogo", "stage": "resistencia", "turn": "T000001"},
                       {"type": "corte", "stage": "resistencia", "turn": "T000003"}], reason="festival:E")
        self.play(time={"advance_minutes": 3 * DAY}, events=self.VOZ, state_changes=self.awaken(anula=False, more=[keep_new]))
        sabio = next(t for t in self.char()["abilities"]["traits"] if t["id"] == "sabio")
        self.assertEqual({x["type"]: x["stage"] for x in sabio["resisted"]}, {"fogo": "resistencia", "corte": "resistencia"})

    def test_resistance_without_a_hit_only_in_the_sleep(self):
        self.assert_refused("RESIST_UNSEEN", state_changes=[op("rules", "append", F(PC), "abilities.traits[id=sabio].resisted",
                                                               {"type": "corte", "stage": "resistencia", "turn": "T000002"},
                                                               reason="festival:E")])

    def test_mana_factor_of_the_profile(self):
        mx = self.char()["stats"]["mana"]["max"]
        self.initiate()
        dez = deep(LORDE)
        dez["mechanics"]["mana_factor"] = 10
        swap = lambda inc: [o for o in self.awaken(lorde=False, mana=False)] + [  # noqa: E731
            op("rules", "append", F(PC), "abilities.traits", dez, reason="festival:E"),
            op("rules", "inc", F(PC), "stats.mana.max", inc, reason="trait:lorde")]
        later = {"time": {"advance_minutes": 3 * DAY}, "events": self.VOZ}
        self.assert_refused("FESTIVAL_INCOMPLETE", **later, state_changes=swap(2 * mx))
        self.play(**later, state_changes=swap(9 * mx))
        self.assertEqual(self.char()["stats"]["mana"]["max"], 10 * mx)

    def test_the_world_voice_says_each_change(self):
        voz = {"id": "voz", "kind": "dom", "name": "Ouvido", "effect": "ouve a Voz", "mechanics": {"world_voice": True}}
        self.play(intent={"type": "meta.retcon"}, state_changes=[op("rules", "append", F(PC), "abilities.traits", voz, reason="retcon:teste")])
        self.initiate()
        says = "Confirmado. Gula adquirida. Lorde Demônio Verdadeiro adquirido."
        later = {"time": {"advance_minutes": 3 * DAY}}
        heard = lambda txt: [dict(self.VOZ[0], world_voice={"says": txt, "heard_by": [PC]})]  # noqa: E731
        self.assert_refused("FESTIVAL_INCOMPLETE", **later, events=self.VOZ, narrative=f"— {says}", state_changes=self.awaken())
        self.assert_refused("RESIST_UNSAID", **later, events=heard(says), narrative=f"— {says}", state_changes=self.awaken())
        full = says + " Anulação de Fogo adquirida."
        self.play(**later, events=heard(full), narrative=f"— {full}", state_changes=self.awaken())

    def test_the_voice_reaches_what_the_table_declares(self):
        """Achado don_asura T000285/T000287: o anúncio do começo do Festival saiu só no quarto e o engine aceitou; a TR0001
        manda o mundo inteiro, e o retcon precisou de 32 linhas know à mão. Com config.world_voice.reach, o Festival pede o
        alcance da mesa (WORLD_VOICE_REACH), e heard_by "mundo" dá o saber a todo vivo com ficha
        (rules/combat.json#outside_powers.world_voice.reach)."""
        voz = {"id": "voz", "kind": "dom", "name": "Ouvido", "effect": "ouve a Voz", "mechanics": {"world_voice": True}}
        self.play(intent={"type": "meta.retcon"}, state_changes=[op("rules", "append", F(PC), "abilities.traits", voz, reason="retcon:teste")])
        says = "Confirmado. O Festival da Colheita começou."
        ev = lambda heard: [{"type": "world", "summary": "A Voz anuncia o Festival", "actors": [PC], "location": "loc_vila",  # noqa: E731
                             "witnesses": [], "importance": 8, "world_voice": {"says": says, "heard_by": heard}}]
        enter = [op("rules", "append", F(PC), "conditions", dict(SLEEP), reason=MARCO)]
        self.play(intent={"type": "meta.config"}, config={"world_voice": {"reach": {"rotina": "portador", "festival": "mundo"}}})
        self.assert_refused("WORLD_VOICE_REACH", events=ev([PC]), narrative=f"— {says}", state_changes=enter)
        self.assert_refused("WORLD_VOICE_REACH", events=ev([PC, "local:loc_vila"]), narrative=f"— {says}", state_changes=enter)
        self.play(events=ev(["mundo"]), narrative=f"— {says}", state_changes=enter)
        self.assertIn(says, json.dumps(self.load("knowledge/npc_bruno.json"), ensure_ascii=False))

    def test_revive_only_the_kept_soul_and_paid(self):
        from engine import festival
        self.play(intent={"type": "creation.npc"}, state_changes=[create("world", F(RUI), character(RUI, name="Rui", sword_rank="santo"))])
        w = festival.soul_weight(self.reopen().universe, self.char(RUI))
        self.play(intent={"type": "meta.retcon"}, state_changes=[op("rules", "set", F(RUI), "status", "dead", reason="retcon:teste"),
                                                                 op("rules", "set", F(PC), "stats.souls", w, reason="retcon:teste")])
        self.initiate()
        back = op("rules", "set", F(RUI), "status", "alive", reason="ressurreicao:festival:E")
        pay = op("rules", "inc", F(PC), "stats.souls", -w, reason=f"ressurreicao:{RUI}")
        self.assert_refused("FESTIVAL_REVIVE", state_changes=[back, pay])  # a alma não foi guardada
        self.play(intent={"type": "meta.retcon"}, state_changes=[op("rules", "set", F(RUI), "soul_kept_by", PC, reason="retcon:teste")])
        self.assert_refused("FESTIVAL_REVIVE", state_changes=[back])
        self.play(state_changes=[back, pay])
        self.assertEqual(self.char(RUI)["status"], "alive")
        self.assertEqual(self.char()["stats"]["souls"], 0)


class FestivalEvolvesTest(FestivalBase):
    """TNS-04 (autor 14/11): o Festival cobra só a evolução que a ficha declara, e só com a peça que a obra pede; a que vai
    esperar o jogador sabe antes; a evolução at: peca vem no turno em que a peça chega (a Gula ao devorar a fome)."""
    RAFAEL = {"into": "Rafael", "at": "festival", "needs": "fundir_separar"}
    PECA = {"id": "degenerado", "kind": "dom", "name": "Degenerado", "effect": "funde e separa", "mechanics": {"piece": "fundir_separar"}}

    def declare(self, tid, ev):
        self.play(intent={"type": "meta.retcon"}, state_changes=[
            op("rules", "set", F(PC), f"abilities.traits[id={tid}].mechanics.evolves", ev, reason="retcon:teste")])

    def wake(self, more=()):
        return dict(time={"advance_minutes": 3 * DAY}, events=self.VOZ, state_changes=self.awaken(gula=False, more=list(more)))

    def test_undeclared_awakens_without_the_package(self):
        self.declare("predador", None)
        self.initiate()
        self.play(**self.wake())

    def test_the_evolution_without_its_piece_waits_and_the_player_knows(self):
        self.declare("predador", None)
        self.declare("sabio", self.RAFAEL)
        self.assert_refused("FESTIVAL_PIECE_MISSING", state_changes=[op("rules", "append", F(PC), "conditions", dict(SLEEP), reason=MARCO)])
        self.play(state_changes=[op("rules", "append", F(PC), "conditions", dict(SLEEP, waits=["Rafael (falta fundir_separar)"]),
                                    reason=MARCO)])
        self.play(**self.wake())
        self.assertEqual(next(t for t in self.char()["abilities"]["traits"] if t["id"] == "sabio")["name"], "Sábio")

    def test_with_the_piece_it_evolves(self):
        self.declare("predador", None)
        self.declare("sabio", self.RAFAEL)
        self.play(intent={"type": "meta.retcon"}, state_changes=[op("rules", "append", F(PC), "abilities.traits", deep(self.PECA),
                                                                     reason="retcon:teste")])
        self.initiate()
        self.assert_refused("FESTIVAL_INCOMPLETE", **self.wake())
        self.play(**self.wake(more=[op("rules", "set", F(PC), "abilities.traits[id=sabio].name", "Rafael", reason="festival:E"),
                                    op("rules", "remove", F(PC), "abilities.traits[id=degenerado]", None, reason="festival:E")]))

    def test_the_name_alone_is_not_the_evolution(self):
        """TNS-20261114-01 (sonda do Codex): o nome certo passava com o Degenerado e o limite de antes na ficha."""
        self.declare("predador", None)
        self.declare("sabio", dict(self.RAFAEL, stage=2, consumes=True, drops_limits=["pensamento_literal"]))
        self.play(intent={"type": "meta.retcon"}, state_changes=[
            op("rules", "append", F(PC), "abilities.traits", deep(self.PECA), reason="retcon:teste"),
            op("rules", "set", F(PC), "abilities.traits[id=sabio].mechanics.gift_limits", {"pensamento_literal": "no Rafael"},
               reason="retcon:teste")])
        self.initiate()
        name = op("rules", "set", F(PC), "abilities.traits[id=sabio].name", "Rafael", reason="festival:E")
        self.assert_refused("FESTIVAL_INCOMPLETE", **self.wake(more=[name]))
        self.play(**self.wake(more=[name, op("rules", "set", F(PC), "abilities.traits[id=sabio].stage", 2, reason="festival:E"),
                                    op("rules", "remove", F(PC), "abilities.traits[id=sabio].mechanics.gift_limits.pensamento_literal",
                                       None, reason="festival:E"),
                                    op("rules", "remove", F(PC), "abilities.traits[id=degenerado]", None, reason="festival:E")]))

    def test_gula_comes_with_the_piece(self):
        self.declare("predador", {"into": "Gula", "at": "peca", "needs": "fome", "mechanics": {"steals_above": True, "lends_power": True}})
        fome = {"id": "faminto", "kind": "dom", "name": "Faminto", "effect": "a fome", "mechanics": {"piece": "fome"}}
        add = op("rules", "append", F(PC), "abilities.traits", fome, reason="retcon:teste")
        self.assert_refused("EVOLVE_ON_PIECE", intent={"type": "meta.config"}, state_changes=[add])
        self.play(intent={"type": "meta.config"}, state_changes=[
            add, op("rules", "set", F(PC), "abilities.traits[id=predador].name", "Gula"),
            op("rules", "merge", F(PC), "abilities.traits[id=predador].mechanics", {"steals_above": True, "lends_power": True})])

    def test_evolves_has_a_shape(self):
        from engine.outside_powers import trait_issues
        bad, _ = trait_issues(self.reopen().universe, {"id": "x", "mechanics": {"evolves": {"into": "Y", "at": "Festival"}}})
        self.assertTrue(any(b.startswith("evolves") for b in bad))


class SoulsTest(FestivalBase):
    def setUp(self) -> None:
        super().setUp()
        self.play(intent={"type": "creation.npc"}, state_changes=[create("world", F(RUI), character(RUI, name="Rui", sword_rank="santo"))])

    def kill(self, souls, actors=(PC,)):
        return dict(state_changes=[op("rules", "set", F(RUI), "status", "dead"),
                                   op("rules", "inc", F(PC), "stats.souls", souls, reason="almas:E")],
                    events=[{"type": "combat", "summary": "Ana mata Rui", "actors": list(actors), "witnesses": [], "importance": 4}])

    def test_souls_only_from_the_dead_of_the_turn(self):
        self.assert_refused("SOULS_UNSEEN", state_changes=[op("rules", "inc", F(PC), "stats.souls", 5, reason="almas:E")])
        self.assert_refused("SOULS_UNSEEN", **self.kill(10001))  # santo, o 4º rank: 1 × 10⁴
        self.assert_refused("SOULS_UNSEEN", **self.kill(10000, actors=("npc_carla",)))
        self.play(**self.kill(10000))
        self.assertEqual(self.char()["stats"]["souls"], 10000)

    def test_mercy_piece_only_when_the_souls_close(self):
        """Autor 15/11: a impiedade (o Impiedoso do Rimuru em Falmuth) nasce só no turno em que as almas do portador chegam ao
        total do Festival, com ele em actors (combat.json#outside_powers.festival.souls_pieces)."""
        piece = op("rules", "append", F(PC), "abilities.traits", {"id": "impiedoso", "kind": "dom", "name": "Impiedoso",
                                                                   "effect": "mata quem pede pela vida", "mechanics": {"piece": "impiedade"}})
        self.assert_refused("PIECE_BEFORE_SOULS", state_changes=[piece])
        kill = self.kill(10000)
        self.play(**dict(kill, state_changes=kill["state_changes"] + [piece]))
        self.assertTrue(any(t["id"] == "impiedoso" for t in self.char()["abilities"]["traits"]))

    def test_monster_weighs_nothing(self):
        """DEV-20261115-05 (don_asura, o King Dragon): só gente pesa nas almas, como na obra (combat.json#outside_powers.souls)."""
        self.play(intent={"type": "meta.retcon"}, state_changes=[
            op("rules", "set", F(RUI), "monster", {"guild_rank": "D", "species": "creature_pax_coyote", "stats_reason": "teste"}, reason="retcon:teste")])
        self.assert_refused("SOULS_UNSEEN", **self.kill(1))


class GulaTest(SandboxCase):
    def setUp(self) -> None:
        super().setUp()
        gula = deep(PRED)
        gula["mechanics"].update(steals_above=True, lends_power=True)
        self.play(intent={"type": "creation.npc"}, state_changes=[
            op("rules", "append", F(PC), "abilities.traits", gula),
            create("world", F(RUI), character(RUI, name="Rui", hp=40, sword_rank="imperial", traits=[dict(DOM)]))])

    def devour(self, **extra):
        return dict(intent={"type": "combat.attack"}, state_changes=[
            op("rules", "remove", F(RUI), "abilities.traits[id=dom_do_alvo]", None, reason=f"sankt_altar:{PC}"),
            op("rules", "append", F(PC), "abilities.traits", dict(DOM, source=f"sankt_altar:{RUI}"), reason=f"sankt_altar:{RUI}")], **extra)

    def test_above_rank_but_only_the_fallen(self):
        self.assert_refused("PREDATION_RESISTED", **self.devour())
        self.play(intent={"type": "combat.attack"}, state_changes=[op("rules", "set", F(RUI), "stats.hp.current", 0)])
        self.play(**self.devour())  # imperial acima do PC sem rank: a Gula não tem teto
        self.assertIn("dom_do_alvo", [t["id"] for t in self.char()["abilities"]["traits"]])

    def test_consent_lets_it_devour(self):
        self.play(**self.devour(npc_decisions=[{"npc": RUI, "decision": "se entrega", "consent": True, "uses_knowledge": []}]))


    def test_lend_only_inside_the_tree(self):
        mine = {"id": "golpe", "kind": "dom", "name": "Golpe", "effect": "o golpe do PC", "narrative_only": True}
        self.play(intent={"type": "meta.config"}, state_changes=[op("rules", "append", F(PC), "abilities.traits", mine)])
        lend = op("rules", "append", F("npc_bruno"), "abilities.traits", dict(mine, source=f"fornece:{PC}"))
        self.assert_refused("LEND_OUTSIDE", state_changes=[lend])
        nome = {"id": "nome", "kind": "dom", "name": "Rigur", "source": f"nome:{PC}", "effect": "o nome", "mechanics": {"FOR": 1}}
        tree = {"head": PC, "named": [{"id": "npc_bruno", "name": "Rigur", "by": PC, "event": "E", "bond": "pleno"}], "groups": []}
        self.play(intent={"type": "meta.retcon"}, state_changes=[create("world", GEN, tree),
                                                                 op("rules", "append", F("npc_bruno"), "abilities.traits", nome)])
        self.assert_refused("LEND_UNKNOWN", state_changes=[op("rules", "append", F("npc_bruno"), "abilities.traits",
                                                              {**mine, "id": "outro", "source": f"fornece:{PC}"})])
        self.play(state_changes=[lend])
        self.play(state_changes=[op("rules", "remove", F("npc_bruno"), "abilities.traits[id=golpe]", None)])  # retoma quando quer


class DevourCueTest(GiftBase):
    def test_the_sage_asks_to_devour_only_the_fallen(self):
        self.play(intent={"type": "creation.npc"}, state_changes=[
            op("rules", "append", F(PC), "abilities.traits", deep(PRED)),
            create("world", F(RUI), character(RUI, name="Rui", hp=40)),
            op("rules", "append", F("npc_bruno"), "conditions", {"id": "dormindo", "source": "a noite"})])
        self.play(scene={"present": [PC, RUI, "npc_bruno"]}, knowledge_changes=[
            {"holder": "npc_patrono", "item": {"belief": "Rui, analisado", "about": [RUI], "source": "deduced"}}])
        self.assertNotIn("devoravel", [q["cue"] for q in grimoire.sage_cues(self.reopen(), None)])  # quem dorme não é presa
        self.play(intent={"type": "combat.attack"}, state_changes=[op("rules", "set", F(RUI), "stats.hp.current", 0)])
        self.assertIn({"cue": "devoravel", "who": [RUI]}, grimoire.sage_cues(self.reopen(), None))


class FestivalDoorLineTest(FestivalBase):
    """Achado don_asura T000263: o menu ofereceu caçar um Dragão Vermelho S como caminho do Festival. O portador vê a porta a
    cada turno e no recap: almas de gente ou marco maior/supremo; monstro pesa 0 (rules/combat.json#outside_powers.souls)."""

    def test_the_door_shows_until_the_festival(self):
        from engine import memory
        from engine.festival import door_line

        line = door_line(self.reopen().universe, self.char())
        self.assertIn("0/10000 almas", line)
        self.assertIn("monstro e fauna 0", line)
        self.assertIn("🌾 Festival", memory.recap_text(memory.recap(self.reopen())))
        self.initiate()
        self.assertIsNone(door_line(self.reopen().universe, self.char()))


if __name__ == "__main__":
    unittest.main()
