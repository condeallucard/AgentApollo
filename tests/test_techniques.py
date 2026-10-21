"""Técnicas com mecânica que o engine lê (rules/swordsmanship.json#technique_mechanics).

Vocabulário fechado: advantage {when, counter} (Estilo: vantagem quando a condição vale, com o contra-jogo escrito,
declarada com --tecnica no check e no attack; SM §20 já fala 'ataque com vantagem'), initiative n, speed_band n e
deltas de atributo. Técnica nova sem mecânica ou sem origem (tutor:<id> | marco:<feito> | treino:<arte> |
recompensa:R#### | criada:<projeto>) é recusada; a do catálogo do SM §20 traz a mecânica pelo nome.
"""

from __future__ import annotations

import itertools
import unittest

from support import ARMS, PC, SandboxCase, character, create, op

from engine import checks
from engine import rules as R
from engine.errors import EngineError
from engine.validate import validate_campaign

PCF = f"entities/characters/{PC}.json"
STYLE = {"name": "Leitura da Corrente", "rank": "intermediario", "effect": "lê o fluxo de mana do outro antes do feitiço",
         "mechanics": {"advantage": {"when": "o alvo conjura à vista", "counter": "conjurar silencioso ou fora da linha de visão"}},
         "source": "tutor:npc_bruno"}


def scripted(*values):
    it = itertools.cycle(values)
    return lambda sides: next(it)


class TechniqueTest(SandboxCase):
    def learn(self, tech):
        return self.play(state_changes=[op("rules", "append", PCF, "abilities.techniques", tech)])

    def test_style_gives_advantage_when_declared(self):
        self.learn(STYLE)
        res = checks.run_check(self.reopen(), PC, "INT", "15", tecnica="leitura da corrente", rng=scripted(4, 15))
        self.assertEqual((res["roll"]["mode"], res["roll"]["kept"]), ("adv", 15))
        self.assertIn("contra-jogo: conjurar silencioso", res["provenance"])
        self.assertEqual(checks.run_check(self.reopen(), PC, "INT", "15", tecnica="Leitura da Corrente", mode="dis",
                                          rng=scripted(4, 15))["roll"]["mode"], "normal")  # vantagem e desvantagem se anulam
        with self.assertRaises(EngineError) as ctx:
            checks.run_check(self.reopen(), PC, "INT", "15", tecnica="Golpe da Luz")  # não está na ficha
        self.assertEqual(ctx.exception.code, "TECHNIQUE")

    def test_sm_catalog_technique_brings_its_mechanics_to_the_attack(self):
        lilia = character("npc_lilia", attrs={"FOR": 15}, sword_rank="avancado", carried=ARMS)
        lilia["abilities"]["techniques"] = [{"name": "Golpe da Luz", "rank": "avancado", "source": "tutor:npc_bruno"}]
        lobo = character("npc_lobo_x", hp=30, mana=(0, 0))
        self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_lilia.json", lilia),
                                                                 create("rules", "entities/characters/npc_lobo_x.json", lobo)])
        self.assertIn("advantage", R.technique_mechanics(self.u, lilia["abilities"]["techniques"][0]))  # SM §20 pelo nome
        res = checks.run_attack(self.reopen(), "npc_lilia", "npc_lobo_x", weapon="espada", tecnica="Golpe da Luz", rng=scripted(3, 12))
        self.assertEqual(res["rolls"][0]["mode"], "adv")
        self.assertIn("Golpe da Luz", res["line"])

    def test_attribute_and_initiative_deltas_are_read(self):
        self.learn({"name": "Passo do Vento", "rank": "intermediario", "effect": "corpo leve",
                    "mechanics": {"AGI": 2, "initiative": 1}, "source": "marco:fuga de Roa"})
        self.assertEqual(R.effective_attribute(self.u, self.char(), "AGI")[0], 12)
        tid = self.propose(intent={"type": "combat.start"})
        res = checks.run_initiative(self.reopen(), [PC], turn=tid, rng=scripted(10))
        self.assertEqual(res["rolls"][0]["total"], 10 + 1 + 1)  # AGI 12 → +1; técnica +1

    def test_new_technique_needs_mechanics_and_origin(self):
        bare = {"name": "Golpe Secreto", "rank": "intermediario", "effect": "um golpe bonito"}
        self.assert_refused("TECHNIQUE_INCOMPLETE", state_changes=[op("rules", "append", PCF, "abilities.techniques", dict(bare, source="marco:x"))])
        self.assert_refused("TECHNIQUE_INCOMPLETE", state_changes=[op("rules", "append", PCF, "abilities.techniques", dict(STYLE, source=None))])
        self.assert_refused("TECHNIQUE_INCOMPLETE", state_changes=[op("rules", "append", PCF, "abilities.techniques",
                                                                      dict(STYLE, source="tutor:npc_fantasma"))])
        self.learn(STYLE)

    def test_mechanics_vocabulary_is_closed(self):
        self.assert_refused("TECHNIQUE_MECHANICS", state_changes=[op("rules", "append", PCF, "abilities.techniques",
                                                                     dict(STYLE, mechanics={"dano_extra": 10}))])
        self.assert_refused("TECHNIQUE_MECHANICS", state_changes=[op("rules", "append", PCF, "abilities.techniques",
                                                                     dict(STYLE, mechanics={"advantage": {"when": "sempre"}}))])
        # técnica de obra sem contra-jogo grava que a obra não dá um, e a recusa ensina como (decisão do autor, 2026-10-21;
        # achado do Grok Bot, dante T000099–T000101: o GM inventou travas no Corte do Adeus que o cânone não tem)
        from engine.validate import technique_issues

        bad, _ = technique_issues(self.c, dict(STYLE, mechanics={"advantage": {"when": "sempre"}}))
        self.assertIn("nenhum na obra", " ".join(bad))
        self.learn(dict(STYLE, name="Corte do Adeus", source="marco:o duelo do bosque",
                        mechanics={"advantage": {"when": "corte que desce sobre a guarda", "counter": "nenhum na obra (Bleach, cap. 510)"}}))

    def test_old_technique_without_origin_is_flagged(self):
        """A Corte Celeste do Klein (T000109) entrou com 'taught_by', fora do formato: aviso até a ficha ganhar a origem."""
        vet = character("npc_veterano", sword_rank="santo")
        vet["abilities"]["techniques"] = [{"name": "Corte Celeste", "rank": "santo", "taught_by": "npc_bruno"}]
        self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_veterano.json", vet)])
        warned = [w for w in validate_campaign(self.reopen()).warnings if w["code"] == "TECHNIQUE_INCOMPLETE"]
        self.assertEqual([w["where"].split("/")[-1] for w in warned], ["npc_veterano.json"])
        self.assertIn("source", warned[0]["message"])


if __name__ == "__main__":
    unittest.main()
