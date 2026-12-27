"""O traço único por famílias (recado nº 38 do Designer, Parte C; decisões do autor de 2026-11-08):
rules/narration.json#portrait.trait_families (a sugestão sai da contagem da mesa, nunca de exemplo literal). O temperamento e
a guarda pelo dado (Parte D) saíram na leva 355, com a cadeia velha."""

from __future__ import annotations

import json
import unittest

from engine import turns as turns_mod
from engine.apply import ValidationFailed, apply_turn
from support import SandboxCase, character, create


class TraitFamiliesTest(SandboxCase):
    def refusal(self, **fields) -> str:
        tid = self.propose(**fields)
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(self.reopen(), tid)
        turns_mod.discard_turn(self.reopen(), tid)
        return " ".join(e["message"] for e in ctx.exception.report.errors if e["code"] == "PORTRAIT_MARKS")

    def test_marks_refusal_suggests_the_least_used_families_without_a_literal_example(self):
        """A Hilda tem as duas marcas do exemplo da recusa quase palavra por palavra («sardas miúdas no dorso do nariz», «pinta
        junto ao canto esquerdo da boca»): a recusa agora mostra as 2 famílias menos usadas na mesa, com a pergunta de cada."""
        npc = character("npc_gerda", name="Gerda")
        npc["profile"].pop("marks")
        msg = self.refusal(intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_gerda.json", npc)])
        self.assertIn("menos usadas na mesa", msg)
        self.assertNotIn("sardas miúdas", msg)
        self.assertNotIn("pinta junto", msg)

    def test_two_marks_of_the_same_family_are_refused_and_smooth_skin_passes(self):
        """De famílias diferentes, nenhuma obrigatória: o calo e a queimadura são da mesma (a Grete da dante); a voz e o gesto,
        sem marca na pele, valem."""
        same = character("npc_gerda", name="Gerda")
        same["profile"]["marks"] = ["um calo grosso na base do polegar", "uma queimadura pequena no dorso da mão"]
        msg = self.refusal(intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_gerda.json", same)])
        self.assertIn("marca da vida", msg)
        smooth = character("npc_gerda", name="Gerda")
        smooth["profile"]["marks"] = ["a voz rouca de quem grita preço na feira", "morde o lábio quando faz conta"]
        self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_gerda.json", smooth)])

    def test_the_image_that_dominates_the_table_gets_a_warning(self):
        """Variar, não proibir (C6): na dante, cicatriz em 10 de 19 fichas e sarda em 6. A imagem em mais de 1/4 das fichas com
        marcas avisa na ficha nova; a marca de família pouco usada cala o aviso de família."""
        c = self.reopen()
        for i in range(9):
            sheet = character(f"npc_cic{i}", name=f"Cic{i}")
            sheet["profile"]["marks"] = [f"uma cicatriz fina no braço {i}", f"a voz grave {i}"]
            c.write_now(f"entities/characters/npc_cic{i}.json", sheet)
        scar = character("npc_gerda", name="Gerda")
        scar["profile"]["marks"] = ["uma cicatriz fina e branca de 2 cm no queixo", "um anel de latão no polegar"]
        warns = self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_gerda.json", scar)])["warnings"]
        common = [w["message"] for w in warns if w["code"] == "PORTRAIT_COMMON"]
        self.assertTrue(any("«cicatriz» já está em" in m for m in common), common)
        self.assertTrue(all("menos usadas" not in m or "varie" in m for m in common))
        rare = character("npc_hedda", name="Hedda")
        rare["profile"]["marks"] = ["cheira a fumaça de cedro", "veste sempre o avental do avesso"]
        warns = self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_hedda.json", rare)])["warnings"]
        self.assertEqual([w for w in warns if w["code"] == "PORTRAIT_COMMON"], [])


if __name__ == "__main__":
    unittest.main()
