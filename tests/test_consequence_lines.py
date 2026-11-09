"""Recado nº 37 do Designer, Partes A e D (leva 119, 2026-11-08): a linha 🤝 do vínculo que muda e a 💧 do feitiço do PC
conferidas no apply (CONSEQUENCE_LINE), e o rótulo do gosto do PC fora da ficha de outro e da prosa (TASTE_WORD)."""

from __future__ import annotations

import unittest

from support import PC, SandboxCase, character, create, op

from engine import magic
from engine.apply import apply_turn
from engine.memory import recap
from engine.validate import validate_campaign

CARLA = "relationships/npc_carla.json"


class ConsequenceLineTest(SandboxCase):
    def _bond(self, bond: int) -> None:
        self.play(state_changes=[create("rules", CARLA, {"from": "npc_carla", "edges": [
            {"to": PC, "bond": bond, "attitude": "friendly", "romance": False, "wants": "", "wound": "", "last_scene": None,
             "history": []}]})])

    def _rise(self, **fields) -> dict:
        return dict(state_changes=[op("rules", "inc", CARLA, "edges[to=pc_ana].bond", 1),
                                   op("rules", "append", CARLA, "edges[to=pc_ana].history", {"turn": "T", "change": 1, "why": "teste"})],
                    **fields)

    def test_bond_change_needs_the_line_with_the_level_names(self):
        """Klein: 6 subidas de vínculo em turno de jogo e 0 linhas. A recusa traz a linha pronta; a descida também pede."""
        self._bond(1)
        codes = self.assert_refused("CONSEQUENCE_LINE", **self._rise(narrative="Carla sorri."))
        self.assertEqual(codes.count("CONSEQUENCE_LINE"), 1)
        tid = self.propose(**self._rise(narrative="Carla sorri."))
        with self.assertRaises(Exception) as ctx:
            apply_turn(self.reopen(), tid)
        self.assertIn("🤝 Carla: afinidade → confiança", str(ctx.exception))
        self.play(**self._rise(narrative="Carla sorri.\n\n🤝 Carla: afinidade → confiança"))
        self.assert_refused("CONSEQUENCE_LINE", narrative="Carla vira a cara.",
                            state_changes=[op("rules", "inc", CARLA, "edges[to=pc_ana].bond", -1),
                                           op("rules", "append", CARLA, "edges[to=pc_ana].history", {"turn": "T", "change": -1, "why": "x"})])

    def test_review_that_keeps_the_bond_needs_no_line_and_meta_turn_warns(self):
        """O 'fica' (change 0) não pede linha; a revisão do /salvar (meta.session, sem prosa) não recusa: avisa com o 🤝 para o
        fechamento mostrar (rpg-end-session, passo 6)."""
        self._bond(1)
        self.play(narrative="Carla segue igual.", state_changes=[
            op("rules", "append", CARLA, "edges[to=pc_ana].history", {"turn": "T", "change": 0, "why": "nada mudou"})])
        res = self.play(intent={"type": "meta.session"}, resolution="revisão", state_changes=[
            op("rules", "inc", CARLA, "edges[to=pc_ana].bond", 1),
            op("rules", "append", CARLA, "edges[to=pc_ana].history", {"turn": "T", "change": 1, "why": "a revisão"})])
        self.assertIn("🤝 Carla: afinidade → confiança", " ".join(w["message"] for w in res["warnings"] if w["code"] == "BOND_CHANGED"))

    def test_pc_cast_with_cost_needs_the_mana_line(self):
        """Casts do PC sem o 💧: dante 7 de 18 turnos, klein 3 de 11. A recusa traz a linha do primeiro antes ao último depois."""
        tid = self.propose(narrative="A água sobe da mão de Ana.")
        magic.cast_on_turn(self.reopen(), tid, PC, "agua", "iniciante", forma="um jato fino")
        rec = self.reopen().load(f"turns/{tid}.json")["casts"][0]
        with self.assertRaises(Exception) as ctx:
            apply_turn(self.reopen(), tid)
        self.assertIn("CONSEQUENCE_LINE", str(ctx.exception))
        self.assertIn(f"💧 mana {rec['mana_before']} → {rec['mana_after']}", str(ctx.exception))
        c = self.reopen()
        t = c.load_copy(f"turns/{tid}.json")
        c.write_now(f"turns/{tid}.json", dict(t, narrative=f"A água sobe da mão de Ana.\n\n💧 mana {rec['mana_before']} → {rec['mana_after']}"))
        apply_turn(self.reopen(), tid)


class TasteWordTest(SandboxCase):
    TASTE = {"attracted_to": ["f"], "taste": "mulheres adultas com seios extremamente grandes",
             "taste_words": ["extremamente grande"]}

    def _taste(self, desire: dict) -> None:
        self.play(intent={"type": "meta.config"}, resolution="mesa", state_changes=[
            op("gm", "set", f"entities/characters/{PC}.json", "profile.desire", desire)])

    def test_taste_word_is_refused_on_another_sheet_and_in_the_prose(self):
        """Dante: 13 de 18 frases de grau com parte do corpo usam «extremamente grande», a palavra do gosto; o recap copiava
        o gosto, o Mestre copiava para a ficha e a prosa copiava a ficha."""
        self._taste(self.TASTE)
        build = "Larga de ombros, seios extremamente grandes que o gibão mal segura"
        self.assert_refused("TASTE_WORD", state_changes=[op("rules", "set", "entities/characters/npc_carla.json", "profile.build", build)])
        self.play(state_changes=[op("rules", "set", "entities/characters/npc_carla.json", "profile.build",
                                    "Larga de ombros, seios pesados que repuxam os laços do gibão a cada passo")])
        self.assert_refused("TASTE_WORD", narrative="Carla passa, os seios extremamente grandes balançando.")
        self.assertIn("nunca a palavra: «extremamente grande»", recap(self.reopen())["content_tone"]["desire"])
        c = self.reopen()  # a ficha velha com o rótulo: o validate avisa até o OOC limpar
        carla = c.load_copy("entities/characters/npc_carla.json")
        carla["profile"]["body"] = build
        c.write_now("entities/characters/npc_carla.json", carla)
        self.assertIn("TASTE_WORD", [w["code"] for w in validate_campaign(self.reopen()).warnings])

    def test_pc_without_taste_words_changes_nothing_and_validate_asks_for_them(self):
        """A klein não tem profile.desire: nada muda. Com taste e sem taste_words, o validate pede o campo."""
        self.play(narrative="Carla passa, os seios extremamente grandes balançando.")
        self._taste({"attracted_to": ["f"], "taste": "seios extremamente grandes"})
        self.assertIn("TASTE_WORDS_MISSING", [w["code"] for w in validate_campaign(self.reopen()).warnings])


if __name__ == "__main__":
    unittest.main()
