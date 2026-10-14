"""Fazenda do Reencarnado: banco central, papel-moeda, monopólio e corrida bancária.

Regras: SM §30-A-2 (banco central, crédito, papel-moeda com lastro e dívida pública são
monopólio do PC reencarnado num mundo pré-científico; vizinhos só veem o resultado e
reagem por inveja, aliança e espionagem; colapso de confiança só com causa real), SM §24
(anti-inflação: ouro não nasce de decreto) e rules/domain.json#fazenda. Achados da
rodada 2 do Mundo Pleno (dev/achados_feitos.md): tesouro +10 milhões sem causa, notas emitidas
sem reserva, banco com confiança 150, casa nativa copiando o banco central, corrida
bancária sem causa e o mundo calado diante do monopólio.
"""

from __future__ import annotations

import unittest

from support import PC, SandboxCase, create, op

from engine.campaign import Campaign
from engine.world import monopoly_reaction_due

PCF = f"entities/characters/{PC}.json"
DOM = "world/domains/dom_vale.json"
BANK = {"nome": "Banco do Vale", "moeda": {"nome": "Nota do Vale", "emitido_copper": 0, "lastro": "ouro_asura"},
        "reservas_copper": 0, "reserva_minima": 0.3, "depositos_copper": 0, "emprestimos_copper": 0, "juros_estacao": 0.02, "confianca": 70}
BACKGROUND = {"previous_life": "contadora em Coimbra", "profile": "especialista", "domains": ["finanças"]}
RUMOR = {"type": "world", "summary": "Boato na feira: o ouro do banco sumiu", "actors": ["npc_davi"], "location": "loc_vila",
         "witnesses": ["npc_bruno"], "importance": 5}


class BankTest(SandboxCase):
    def setUp(self) -> None:
        super().setUp()
        dom = {"id": "dom_vale", "nome": "Vale", "escala": "baronia", "populacao": 2500, "capital": "loc_vila", "tesouro_copper": 400000,
               "renda_estacao": 250000, "despesa_estacao": 100000, "prosperidade": "mediano"}
        self.play(intent={"type": "world.domain"}, state_changes=[create("rules", DOM, dom)])

    def reincarnate(self):
        self.play(intent={"type": "meta.config"}, config={"origin": "reincarnated_no_patron", "background": BACKGROUND},
                  state_changes=[op("rules", "set", PCF, "profile.origin", "reincarnated")])

    def test_only_the_reincarnated_founds_a_bank(self):
        self.assert_refused("MONOPOLY_REPLICATED", state_changes=[op("rules", "set", DOM, "banco", BANK)])  # Ana é nativa
        self.reincarnate()
        self.assert_refused("BANK_SCHEMA", state_changes=[op("rules", "set", DOM, "banco", dict(BANK, confianca=150))])
        self.play(state_changes=[op("rules", "set", DOM, "banco", BANK)])
        fac = {"id": "fac_corvo", "canon_ref": None, "name": "Casa Blackcrow", "kind": "casa", "base": "loc_vila",
               "sovereignty": {"kind": "vassala", "of": "loc_asura"}, "agenda": "copiar Ana", "members": [], "clocks": []}
        self.assert_refused("MONOPOLY_REPLICATED", state_changes=[create("world", "entities/factions/fac_corvo.json", dict(fac, banco=BANK))])
        self.play(state_changes=[create("world", "entities/factions/fac_corvo.json", fac)])

    def test_gold_is_never_born_of_decree(self):
        self.assert_refused("TREASURY_UNSOURCED", state_changes=[op("rules", "set", DOM, "tesouro_copper", 10_400_000)])
        self.play(state_changes=[op("rules", "set", DOM, "tesouro_copper", 300_000, reason="obra:ponte do vau")])
        res = self.play(state_changes=[op("rules", "set", PCF, "money.copper", 1_000_000)])
        self.assertIn("MONEY_UNSOURCED", [w["code"] for w in res["warnings"]])  # 'set' não escapa da conta (SM §24)

    def test_notes_need_reserves(self):
        self.reincarnate()
        self.play(state_changes=[op("rules", "set", DOM, "banco", BANK)])
        self.assert_refused("BANK_RESERVE", state_changes=[op("rules", "set", DOM, "banco.moeda.emitido_copper", 1_000_000)])
        self.play(state_changes=[op("rules", "set", DOM, "banco.moeda.emitido_copper", 300_000),
                                 op("rules", "set", DOM, "banco.reservas_copper", 100_000, reason="banco:lastro das notas"),
                                 op("rules", "set", DOM, "tesouro_copper", 300_000, reason="banco:lastro das notas")])

    def test_bank_run_needs_a_real_cause(self):
        self.reincarnate()
        self.play(state_changes=[op("rules", "set", DOM, "banco", dict(BANK, reservas_copper=100_000, reserva_minima=0.2,
                                                                       moeda=dict(BANK["moeda"], emitido_copper=300_000)),
                                    reason="banco:fundação com lastro")])
        self.assert_refused("BANK_RUN_UNCAUSED", state_changes=[op("rules", "set", DOM, "banco.confianca", 20)])
        self.assert_refused("BANK_RUN_UNCAUSED", state_changes=[op("rules", "set", DOM, "banco.confianca", 20, reason="causa:nenhuma")])
        self.play(events=[RUMOR], state_changes=[op("rules", "set", DOM, "banco.confianca", 20, reason="causa:boato na feira")])

    def test_neighbors_notice_the_monopoly(self):
        self.reincarnate()
        self.play(state_changes=[op("rules", "set", DOM, "banco", BANK)])
        self.assertTrue(monopoly_reaction_due(Campaign.open("teste")))
        thread = {"id": "th_espioes", "title": "A Guarda quer o segredo das notas", "nature": "politico", "status": "active",
                  "hook": "um escriba novo pede emprego", "clock": {"segments": 4, "filled": 0, "cadence_days": 10, "next_tick_day": None},
                  "on_complete": "", "related": ["dom_vale", "fac_guarda"]}
        self.play(intent={"type": "world.thread"}, state_changes=[op("world", "append", "threads.json", "threads", thread)])
        self.assertEqual(monopoly_reaction_due(self.reopen()), [])


if __name__ == "__main__":
    unittest.main()
