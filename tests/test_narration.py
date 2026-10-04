"""Auditoria da narração (engine narration): o que a máquina mede na `narrative`.

Regras: policies/narration.md — menu 5 + 1 (SM §38), rolagens visíveis com procedência,
nada de ids/arquivos/ferramentas na prosa, nunca sentir ou decidir pelo PC (SM §38-A),
tamanho pelo registro sem teto rígido, sem recapitular o jogador, nativo sem conceito da
Terra (SM §5-A), consequência mecânica visível, descrição física na primeira aparição
(SM §6). A auditoria não bloqueia o jogo: mede.
"""

from __future__ import annotations

import unittest

from support import PC, SandboxCase, character, create

from engine import narration

MENU = {"options": ["Seguir o rastro", "Voltar à vila", "Falar com Bruno", "Montar guarda", "Dormir"], "free": "6. Outra ação (descreva)"}
MENU_TXT = "1. Seguir o rastro\n2. Voltar à vila\n3. Falar com Bruno\n4. Montar guarda\n5. Dormir\n6. Outra ação (descreva)"
GOOD = ("O vento traz cheiro de chuva e de fumaça de lenha.\n\n"
        "Bruno aponta o rastro com o queixo. — Três homens, um mancando. Foram pro vau.\n\n"
        "A trilha some na lama perto da cerca velha.\n\n" + MENU_TXT)
BAD = ("Você pega a picada e sente medo, porque você sabe que o vau é perigoso.\n"
       "— Isso aqui é mais rápido que um carro — diz Bruno, apontando npc_davi no mapa.")  # um parágrafo só: ralo


class NarrationAuditTest(SandboxCase):
    def audit(self, **fields):
        res = self.play(menu=MENU, **fields)
        return {ch["code"]: ch["ok"] for ch in narration.audit(self.reopen(), [res["turn"]])["turns"][0]["checks"]}

    def test_good_narration_passes(self):
        checks = self.audit(narrative=GOOD, player_input="sigo o rastro até a cerca", mentions=[PC, "npc_bruno"])
        self.assertTrue(all(checks.values()), checks)

    def test_bad_narration_is_caught(self):
        checks = self.audit(narrative=BAD, player_input="pego a picada", mentions=[PC, "npc_bruno", "npc_davi"])
        for code in ("MENU", "AGENCY", "NO_IDS", "NO_EARTH", "REGISTER"):
            self.assertFalse(checks[code], code)

    def test_rolls_and_consequence_must_show(self):
        from engine import checks as ck

        tid = self.propose(menu=MENU, narrative=GOOD, state_changes=[
            {"by": "rules", "op": "inc", "file": f"entities/characters/{PC}.json", "path": "stats.hp.current", "value": -2}])
        ck.run_check(self.reopen(), PC, "INT", "threat:D", turn=tid)
        from engine.apply import apply_turn

        apply_turn(self.reopen(), tid)
        res = {ch["code"]: ch["ok"] for ch in narration.audit(self.reopen(), [tid])["turns"][0]["checks"]}
        self.assertFalse(res["ROLLS"])
        self.assertFalse(res["CONSEQUENCE"])

    def test_first_appearance_needs_a_body(self):
        npc = character("npc_elsa", name="Elsa", location="loc_vila")
        npc["profile"]["appearance"] = "ruiva sardenta de tranças longas, avental de ferreira"
        checks = self.audit(intent={"type": "creation.npc"}, narrative=GOOD, state_changes=[create("rules", "entities/characters/npc_elsa.json", npc)],
                            mentions=[PC, "npc_bruno", "npc_elsa"])
        self.assertFalse(checks["FIRST_LOOK"])


if __name__ == "__main__":
    unittest.main()
