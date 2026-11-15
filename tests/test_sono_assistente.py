"""TNS-20261113-05: o corpo dorme no Festival e o assistente trabalha (E35/E36). O dono não age nem vê (ASLEEP_ACTS); o
assistente, ficha à parte, age, analisa e grava o que fez; ao acordar o dono sabe pelo que o assistente conta."""

from __future__ import annotations

import json
import unittest

from support import PC, op

from test_dadiva_viva import GiftBase

PCF = f"entities/characters/{PC}.json"
SAGE = "npc_patrono"
PRED = {"id": "predador", "kind": "dom", "name": "Predador", "effect": "devora", "mechanics": {"steals_power": True, "awakens": True}}
SLEEP = {"id": "dormindo", "source": "festival:E"}


class SleepingBodyWorkingSageTest(GiftBase):
    def setUp(self) -> None:
        super().setUp()
        self.play(intent={"type": "meta.retcon"}, state_changes=[op("rules", "append", PCF, "abilities.traits", PRED, reason="retcon:teste")])
        self.play(state_changes=[op("rules", "append", PCF, "conditions", dict(SLEEP), reason="marco:maior:teste")])

    def knowledge(self, who):
        return json.loads((self.reopen().root / f"knowledge/{who}.json").read_text(encoding="utf-8")).get("items") or []

    def work(self, actors, witnesses=()):
        return dict(intent={"type": "social.patron"}, narrative="O corpo dorme; por dentro, a análise segue.",
                    npc_decisions=[{"npc": SAGE, "decision": "analisa o cristal no Estômago durante o sono", "uses_knowledge": []}],
                    events=[{"type": "world", "summary": "o assistente analisa o cristal com o dono dormindo", "actors": list(actors),
                             "witnesses": list(witnesses), "importance": 4}],
                    knowledge_changes=[{"holder": SAGE, "item": {"belief": "o cristal é isca de mana", "about": [PC], "source": "deduced"}}])

    def test_the_sage_works_while_the_body_sleeps(self):
        self.play(**self.work([SAGE]))
        beliefs = [i["belief"] for i in self.knowledge(SAGE)]
        self.assertIn("o cristal é isca de mana", beliefs)
        self.assertNotIn("o cristal é isca de mana", [i["belief"] for i in self.knowledge(PC)])

    def test_what_he_found_asleep_is_said_on_waking(self):
        """Leva 173 (DEV-20261114-02): o achado do sono esperava só o turno seguinte e sumia; agora espera a próxima fala."""
        self.play(**self.work([SAGE]))
        self.play(narrative="O corpo dorme.")
        self.play(intent={"type": "meta.retcon"}, state_changes=[op("rules", "remove", PCF, "conditions[id=dormindo]", reason="retcon:teste")])
        self.assert_refused("SAGE_SILENT", narrative="Ele se levanta.")
        self.play(narrative="Ele se levanta.\n\nInforme: o cristal é isca de mana.")

    def test_the_sleeper_does_not_act_or_see(self):
        self.assert_refused("ASLEEP_ACTS", **self.work([SAGE], witnesses=[PC]))
        self.assert_refused("ASLEEP_ACTS", **self.work([SAGE, PC]))

    def test_the_sage_changes_the_sheet_in_a_phase(self):
        self.play(**dict(self.work([SAGE]), state_changes=[op("rules", "merge", PCF, "abilities.traits[id=predador].mechanics",
                                                                {"steals_above": True, "lends_power": True}, reason="festival:E")]))
        pred = next(t for t in self.char()["abilities"]["traits"] if t["id"] == "predador")
        self.assertTrue(pred["mechanics"]["steals_above"])

    def test_the_voice_says_the_phase_of_the_sleeper(self):
        """Leva E LE-03 (don_asura T000140 na cópia): com a Voz, a fase do sono é dita por ela; o assistente em actors dava
        WORLD_VOICE_NONE e o portador em actors, ASLEEP_ACTS. world_voice.of diz de quem é o feito sem ele agir."""
        voice = {"id": "voz", "kind": "dom", "name": "Voz do Mundo", "effect": "anuncia", "mechanics": {"world_voice": True}}
        self.play(intent={"type": "meta.retcon"}, state_changes=[op("rules", "append", PCF, "abilities.traits", voice, reason="retcon:teste")])
        says = "Confirmado. Reconstrução do corpo iniciada."
        phase = self.work([SAGE])
        phase["narrative"] += f"\n\n{says}"
        phase["events"][0]["world_voice"] = {"says": says, "heard_by": [SAGE]}
        self.assert_refused("WORLD_VOICE_NONE", **phase)
        phase["events"][0]["world_voice"]["of"] = PC
        self.play(**phase)


AUTO = {"id": "automatico", "source": "automatico:dom", "goal": "proteger o corpo e terminar a análise"}


class AutoModeTest(SleepingBodyWorkingSageTest):
    """rules/combat.json#outside_powers.auto_mode (autor 14/11): no E35 o Raphael toma o corpo com o dono dormindo e usa os
    poderes dele; no E14 o dono passa o corpo ao Sábio. O corpo age (o portador em actors), a decisão é do assistente."""

    def take(self, cond=None):
        return dict(self.work([SAGE, PC]), state_changes=[op("rules", "append", PCF, "conditions", cond or dict(AUTO), reason="automatico:dom")])

    def test_the_assistant_moves_the_sleeping_body(self):
        self.play(**self.take())
        self.play(**self.work([SAGE, PC]))
        self.play(**dict(self.work([SAGE]), state_changes=[op("rules", "remove", PCF, "conditions[id=automatico]", reason="o dono retoma")]))
        self.assert_refused("ASLEEP_ACTS", **self.work([SAGE, PC]))

    def test_the_body_acts_but_the_sleeper_does_not_witness(self):
        """TNS-20261114-01 (sonda do Codex): no automático o corpo dormindo em actors virava 'witnessed' do dono, e em witnesses
        passava; a regra diz que ele sabe depois, pelo assistente."""
        self.play(**self.take())
        self.assertNotIn("o assistente analisa o cristal com o dono dormindo", [i["belief"] for i in self.knowledge(PC)])
        self.assert_refused("ASLEEP_ACTS", **dict(self.work([SAGE], witnesses=[PC])))

    def test_it_needs_the_gift_and_a_goal(self):
        self.assert_refused("AUTO_GOAL", **self.take({"id": "automatico", "source": "automatico:dom"}))
        self.assert_refused("AUTO_NO_TRAIT", **self.take(dict(AUTO, source="automatico:predador")))


if __name__ == "__main__":
    unittest.main()
