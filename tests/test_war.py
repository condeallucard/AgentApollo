"""Guerra de domínio em 3 camadas e campanha de atração populacional.

Regras: SM §30 (guerra de domínio: estratégica → tática com 1–2 batalhas em cena →
consequência com mapa, mortos e tratados; campanha de atração: rumor em dias-semanas,
primeiros migrantes em semanas, onda em meses, recrutar de aliado destrói o tratado,
reação geopolítica garantida), SM §34 (batalha em massa: INT dos comandantes, moral
2d6 + liderança, "guerra deixa fatura narrativa SEMPRE") e rules/domain.json#war,
#population_attraction. Achados da rodada 2 do Mundo Pleno (dev/achados_feitos.md): sem
estrutura, uma guerra contra potência inexistente, encerrada sem batalha nem mortos, e
2.500 → 20.000 habitantes num turno passavam calados.
"""

from __future__ import annotations

import unittest

from support import PC, SandboxCase, create, op

from engine import checks
from engine.apply import apply_turn
from engine.campaign import Campaign
from engine.world import attraction_reaction_due

DOM = "world/domains/dom_vale.json"
WAR = {"contra": "fac_guarda", "casus_belli": "a Guarda tomou o vau", "fase": "estrategica", "batalhas": []}
BATTLE = {"type": "combat", "summary": "Batalha do Vau", "actors": [PC, "npc_bruno"], "location": "loc_vila",
          "witnesses": ["npc_carla"], "importance": 8}


class WarTest(SandboxCase):
    def setUp(self) -> None:
        super().setUp()
        dom = {"id": "dom_vale", "nome": "Vale", "escala": "baronia", "populacao": 2500, "capital": "loc_vila", "tesouro_copper": 400000,
               "renda_estacao": 250000, "despesa_estacao": 100000, "prosperidade": "mediano"}
        self.play(intent={"type": "world.domain"}, state_changes=[create("rules", DOM, dom)])

    def rolled(self, kind: str, **kw) -> str:
        """Rola pelo engine num turno próprio e devolve o log_id (o dado nunca sai da imaginação)."""
        tid = self.propose()
        c = self.reopen()
        res = (checks.run_check(c, "npc_bruno", "INT", "15", turn=tid, purpose="estratégia") if kind == "check"
               else checks.run_roll(c, "2d6+2", purpose="moral", turn=tid))
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])
        return res["roll"]["log_id"]

    def test_three_layers_in_order(self):
        self.assert_refused("POLITICAL_DISCIPLINE", state_changes=[op("rules", "set", DOM, "guerras", {"war_x": dict(WAR, contra="fac_fantasma")})])
        self.play(state_changes=[op("rules", "set", DOM, "guerras", {"war_vau": WAR})])
        self.assert_refused("WAR_LAYERS", state_changes=[op("rules", "set", DOM, "guerras.war_vau.fase", "tatica")])
        rid = self.rolled("check")
        self.assert_refused("WAR_ROLL", state_changes=[op("rules", "set", DOM, "guerras.war_vau.fase", "tatica"),
                                                       op("rules", "set", DOM, "guerras.war_vau.estrategica", {"comandante": "npc_carla", "roll": rid})])
        self.play(state_changes=[op("rules", "set", DOM, "guerras.war_vau.fase", "tatica"),
                                 op("rules", "set", DOM, "guerras.war_vau.estrategica", {"comandante": "npc_bruno", "roll": rid})])
        self.assert_refused("WAR_LAYERS", state_changes=[op("rules", "set", DOM, "guerras.war_vau.fase", "consequencia")])
        self.assert_refused("WAR_ROLL", state_changes=[op("rules", "append", DOM, "guerras.war_vau.batalhas",
                                                          {"id": "bat_vau", "local": "loc_vila", "pc_presente": True, "moral_roll": rid})])
        mid = self.rolled("roll")
        self.play(events=[BATTLE], state_changes=[op("rules", "append", DOM, "guerras.war_vau.batalhas",
                                                     {"id": "bat_vau", "local": "loc_vila", "pc_presente": True, "moral_roll": mid, "resultado": "vitoria"}),
                                                  op("rules", "set", DOM, "guerras.war_vau.fase", "consequencia")])

        end = [op("rules", "set", DOM, "guerras.war_vau.fase", "encerrada")]
        self.assert_refused("WAR_CONSEQUENCE", state_changes=end + [op("rules", "set", DOM, "guerras.war_vau.consequencia", {"mapa": "o vau"})])
        self.assert_refused("WAR_CONSEQUENCE", state_changes=end + [op("rules", "set", DOM, "guerras.war_vau.consequencia",
                                                                       {"mortos_com_nome": ["npc_carla"], "tratado": "Paz do Vau"})])
        death = {"type": "death", "summary": "Carla cai no vau", "actors": ["npc_carla"], "location": "loc_vila", "witnesses": [PC], "importance": 7}
        self.play(events=[death], state_changes=end + [op("rules", "set", "entities/characters/npc_carla.json", "status", "dead"),
                                                       op("rules", "set", DOM, "guerras.war_vau.consequencia",
                                                          {"mortos_com_nome": ["npc_carla"], "tratado": "Paz do Vau"})])


class AttractionTest(SandboxCase):
    def setUp(self) -> None:
        super().setUp()
        dom = {"id": "dom_vale", "nome": "Vale", "escala": "baronia", "populacao": 2500, "capital": "loc_vila", "tesouro_copper": 400000,
               "renda_estacao": 250000, "despesa_estacao": 100000, "prosperidade": "mediano"}
        self.play(intent={"type": "world.domain"}, state_changes=[create("rules", DOM, dom)])

    def advance(self, days: int):
        self.play(intent={"type": "time.skip"}, time={"advance_minutes": days * 24 * 60})

    def test_people_do_not_appear_by_decree(self):
        self.assert_refused("POPULATION_JUMP", state_changes=[op("rules", "set", DOM, "populacao", 20000)])
        self.play(state_changes=[op("rules", "set", DOM, "populacao", 2540)])  # orgânico, abaixo de 2%
        self.play(state_changes=[op("rules", "set", DOM, "populacao", 4000, reason="conquista:loc_mata")])

    def test_attraction_takes_weeks_and_months(self):
        today = Campaign.open("teste").today()
        camp = {"alvo": "fac_guarda", "mensagem": "terra e pão a quem vier", "inicio_day": today}
        self.assert_refused("ATTRACTION_ALLY", state_changes=[op("rules", "set", DOM, "tratados", [{"com": "fac_guarda", "termos": "defesa", "obrigacoes": []}]),
                                                              op("rules", "set", DOM, "campanhas_atracao", {"atr_1": camp})])
        self.play(state_changes=[op("rules", "set", DOM, "campanhas_atracao", {"atr_1": camp})])
        self.assertTrue(attraction_reaction_due(self.reopen()))
        grow = [op("rules", "set", DOM, "populacao", 2600, reason="migracao:atr_1")]
        self.assert_refused("ATTRACTION_TOO_FAST", state_changes=grow)
        self.advance(20)
        self.play(state_changes=grow)
        wave = [op("rules", "set", DOM, "populacao", 3640, reason="migracao:atr_1")]
        self.assert_refused("ATTRACTION_TOO_FAST", state_changes=wave)
        self.advance(45)
        self.play(state_changes=wave)
        thread = {"id": "th_fronteira", "title": "A Guarda fecha a estrada", "nature": "politico", "status": "active", "hook": "barreira no vau",
                  "clock": {"segments": 4, "filled": 0, "cadence_days": 10, "next_tick_day": None}, "on_complete": "",
                  "related": ["dom_vale", "fac_guarda"]}
        self.play(intent={"type": "world.thread"}, state_changes=[op("world", "append", "threads.json", "threads", thread)])
        self.assertEqual(attraction_reaction_due(self.reopen()), [])


if __name__ == "__main__":
    unittest.main()
