"""Recado nº 32 do Designer (decisões do autor de 2026-11-07): o Grimório da Alma pelo catálogo (SM XI-4), a regeneração e as
cópias da Pernida, o limite só do Auswählen e o Sankt Altar que rouba o poder. A regra é do sistema (rules/origins.json#grimoire;
rules/combat.json#outside_powers.clones_on_cut e #steals_power); Ana, Rolf e a Pernida de teste são só o exemplo.
"""

from __future__ import annotations

import unittest

from support import PC, SandboxCase, character, create, op

from engine import turns as turns_mod
from engine.apply import apply_turn

ROLF, PER, SELADOR, RUI = "npc_rolf_t", "npc_pernida_t", "npc_selador", "npc_rui_t"
F = lambda cid: f"entities/characters/{cid}.json"  # noqa: E731
ENC = "world/encounter.json"
GRIMORIO = {"id": "grimorio_da_alma", "kind": "major", "name": "Grimório da Alma", "effect": "memoriza o que vê",
            "mechanics": {"memorize_on_sight": True, "memorize_unseen": True, "understood_control_immune": True}}
ROUBO = {"name": "Roubo de Ritmo", "art": "espada", "rank": "avancado", "from": ROLF}
PROGRESSO = {"id": "o_progresso", "kind": "dom", "name": "O Progresso", "passive": True, "effect": "regenera e se copia",
             "mechanics": {"revives_at_zero": True, "clones_on_cut": True, "adapts_to_sources": True,
                           "limits": [{"id": "auswahlen", "kills": True, "only": PC, "means": "o Auswählen do Rei"}]}}
ALTAR = {"id": "altar_teste", "kind": "dom", "name": "Sankt Altar", "effect": "toma o poder do alvo", "mechanics": {"steals_power": True}}
DOM = {"id": "dom_do_alvo", "kind": "dom", "name": "Preto", "effect": "o nome e o poder", "narrative_only": True}


def seen(actor, witness=PC):
    return {"type": "combat", "summary": f"{actor} usa a técnica diante de {witness}", "actors": [actor], "witnesses": [witness],
            "location": "loc_vila", "importance": 4}


class GrimoireTest(SandboxCase):
    def setUp(self) -> None:
        super().setUp()
        rolf = character(ROLF, name="Rolf", hp=60, attrs={"FOR": 16}, sword_rank="avancado")
        rolf["abilities"]["sword"]["school"] = "deus_norte"
        rolf["abilities"]["techniques"] = [{"name": "Roubo de Ritmo", "source": "marco:teste"}]
        per = character(PER, name="Pernida", hp=300, mana=(1500, 1500), attrs={"CON": 30}, disciplines={"terra": "rei"},
                        traits=[dict(PROGRESSO)])
        self.play(intent={"type": "creation.npc"}, state_changes=[
            create("world", F(ROLF), rolf), create("world", F(PER), per),
            create("world", F(SELADOR), character(SELADOR, name="Selador", disciplines={"barreira": "intermediario"})),
            create("world", F(RUI), character(RUI, name="Rui", sword_rank="imperial", traits=[dict(DOM)])),
            op("rules", "set", F(PC), "training", {"espada": {"clock": {"progress": 0, "marcos": 1, "pendentes": 1}}})])

    def give(self, trait):
        self.play(intent={"type": "meta.config"}, state_changes=[op("rules", "append", F(PC), "abilities.traits", trait)]
                  + ([op("rules", "set", F(PC), "abilities.grimoire", [])] if trait["id"] == "grimorio_da_alma" else []))

    # ── memorizar ────────────────────────────────────────────────────────────────
    def test_grimoire_needs_the_trait_and_the_event_seen(self):
        entry = dict(ROUBO, event="@0")
        self.assert_refused("GRIMOIRE_NO_TRAIT", intent={"type": "social.treino"}, events=[seen(ROLF)],
                            state_changes=[op("gm", "set", F(PC), "abilities.grimoire", [entry])])
        self.give(dict(GRIMORIO))
        self.assert_refused("GRIMOIRE_UNSEEN", intent={"type": "social.treino"}, events=[seen(ROLF, witness=RUI)],
                            state_changes=[op("gm", "append", F(PC), "abilities.grimoire", entry)])
        res = self.play(intent={"type": "social.treino"}, events=[seen(ROLF)],
                        state_changes=[op("gm", "append", F(PC), "abilities.grimoire", entry)])
        got = self.char()["abilities"]["grimoire"][0]
        self.assertTrue(got["event"].startswith("E"), got)  # o @0 vira o E… do ledger
        self.assertNotIn("GRIMOIRE", " ".join(w["code"] for w in res["warnings"]))

    # ── aprender ─────────────────────────────────────────────────────────────────
    def test_learning_needs_the_entry_and_spends_a_training_milestone(self):
        self.give(dict(GRIMORIO))
        tech = {"name": "Roubo de Ritmo", "source": "grimorio:Roubo de Ritmo"}
        self.assert_refused("GRIMOIRE_UNKNOWN", intent={"type": "social.treino"}, state_changes=[
            op("gm", "append", F(PC), "abilities.techniques", tech),
            op("rules", "set", F(PC), "training.espada.clock.pendentes", 0)])
        self.play(intent={"type": "social.treino"}, events=[seen(ROLF)],
                  state_changes=[op("gm", "append", F(PC), "abilities.grimoire", dict(ROUBO, event="@0"))])
        self.assert_refused("TRAINING_CLOCK", intent={"type": "social.treino"}, state_changes=[
            op("gm", "append", F(PC), "abilities.techniques", tech)])  # o marco pendente tem de baixar
        self.play(intent={"type": "social.treino"}, state_changes=[
            op("gm", "append", F(PC), "abilities.techniques", tech),
            op("rules", "set", F(PC), "training.espada.clock.pendentes", 0)])
        self.assertIn("Roubo de Ritmo", [t["name"] for t in self.char()["abilities"]["techniques"]])

    # ── controle entendido ───────────────────────────────────────────────────────
    def test_understood_control_no_longer_takes(self):
        self.give(dict(GRIMORIO))
        selo = {"id": "controlado", "source": "Selo de Teste", "by": SELADOR}
        self.play(intent={"type": "combat.attack"}, events=[seen(SELADOR)], state_changes=[  # a primeira pega
            op("rules", "append", F(PC), "conditions", selo, reason="tecnica:Selo de Teste"),
            op("gm", "append", F(PC), "abilities.grimoire", {"name": "Selo de Teste", "art": "barreira", "rank": "intermediario",
                                                             "from": SELADOR, "event": "@0", "control": True})])
        self.play(intent={"type": "combat.attack"}, state_changes=[op("rules", "remove", F(PC), "conditions[id=controlado]", None,
                                                                      reason="tecnica:Selo de Teste")])
        self.assert_refused("GRIMOIRE_CONTROL_IMMUNE", intent={"type": "combat.attack"}, state_changes=[
            op("rules", "append", F(PC), "conditions", selo, reason="tecnica:Selo de Teste")])

    # ── a Pernida ────────────────────────────────────────────────────────────────
    def test_pernida_revives_at_zero_and_only_the_auswahlen_kills(self):
        self.assert_refused("MIRACLE_REVIVES", intent={"type": "combat.attack"},
                            state_changes=[op("rules", "inc", F(PER), "stats.hp.current", -300, reason="dano narrado")])
        self.assert_refused("LIMIT_ONLY", intent={"type": "combat.attack"},
                            state_changes=[op("rules", "set", F(PER), "status", "dead", reason=f"limite:{RUI}:o_progresso:auswahlen")])
        self.play(intent={"type": "combat.attack"},
                  state_changes=[op("rules", "set", F(PER), "status", "dead", reason=f"limite:{PC}:o_progresso:auswahlen")])

    def test_the_cut_finger_becomes_a_copy_for_the_fight(self):
        self.assert_refused_piece("CLONE_OUTSIDE", f"clone {PER} dedo")  # fora da luta a parte só volta
        self.play(intent={"type": "combat.start"}, state_changes=[create("world", ENC, {
            "active": True, "round": 1, "order": [PER, RUI],
            "participants": [{"id": PER, "side": "quincy", "initiative": 15, "engaged": [], "far": []},
                             {"id": RUI, "side": "rival", "initiative": 10, "engaged": [], "far": []}]})])
        tid = self.propose(intent={"type": "combat.attack"})
        turns_mod.add_pieces(self.reopen(), [f"clone {PER} dedo"])
        apply_turn(self.reopen(), tid)
        copy_ = self.char(f"{PER}_copia1")
        self.assertEqual(copy_["clone_of"], PER)
        self.assertEqual(copy_["stats"]["hp"]["current"], copy_["stats"]["hp"]["max"])
        self.assertIn(f"{PER}_copia1", [p["id"] for p in self.load(ENC)["participants"]])
        self.assert_refused("CLONE_DISSOLVED", intent={"type": "combat.end"},
                            state_changes=[op("world", "set", ENC, "active", False)])  # à mão, sem desfazer
        tid = self.propose(intent={"type": "combat.end"})
        turns_mod.add_pieces(self.reopen(), [f"op set {ENC} active false --by world"])
        apply_turn(self.reopen(), tid)
        self.assertEqual(self.char(f"{PER}_copia1")["status"], "dissolved")
        self.assertNotIn(f"{PER}_copia1", self.load("scene.json").get("present") or [])

    def test_a_copy_is_the_bearers_sheet(self):
        self.play(intent={"type": "combat.start"}, state_changes=[create("world", ENC, {"active": True, "round": 1, "order": [PER],
                                                                                       "participants": [{"id": PER, "side": "q"}]})])
        fake = character(f"{PER}_copia1", name="cópia", hp=999)
        fake["clone_of"] = PER
        self.assert_refused("CLONE_SHEET", intent={"type": "combat.attack"},
                            state_changes=[dict(create("world", F(f"{PER}_copia1"), fake), reason="corte:dedo")])

    def assert_refused_piece(self, code, line):
        tid = self.propose(intent={"type": "combat.attack"})
        with self.assertRaises(Exception) as err:
            turns_mod.add_pieces(self.reopen(), [line])
        self.assertIn(code, str(getattr(err.exception, "code", "")) + str(err.exception))
        turns_mod.discard_turn(self.reopen(), tid)

    # ── o Sankt Altar ────────────────────────────────────────────────────────────
    def test_the_altar_takes_the_power_up_to_its_rank_and_both_sheets_change(self):
        self.play(intent={"type": "meta.retcon"}, state_changes=[op("rules", "set", F(PC), "abilities.disciplines", {"barreira": "imperial"},
                                                                     reason="retcon:rank do teste")])
        self.give(dict(ALTAR))
        took = op("rules", "remove", F(RUI), "abilities.traits[id=dom_do_alvo]", None, reason=f"sankt_altar:{PC}")
        gave = op("rules", "append", F(PC), "abilities.traits", dict(DOM, source=f"sankt_altar:{RUI}"), reason=f"sankt_altar:{RUI}")
        self.assert_refused("STEAL_HALF", intent={"type": "combat.attack"}, state_changes=[took])
        self.play(intent={"type": "combat.attack"}, state_changes=[took, gave])
        self.assertNotIn("dom_do_alvo", [t["id"] for t in self.char(RUI)["abilities"]["traits"]])
        self.assertIn("dom_do_alvo", [t["id"] for t in self.char()["abilities"]["traits"]])

    def test_the_altar_does_not_take_above_its_rank(self):
        self.play(intent={"type": "meta.retcon"}, state_changes=[op("rules", "set", F(PC), "abilities.disciplines", {"barreira": "avancado"},
                                                                     reason="retcon:rank do teste")])
        self.give(dict(ALTAR))
        self.assert_refused("STEAL_ABOVE", intent={"type": "combat.attack"}, state_changes=[
            op("rules", "remove", F(RUI), "abilities.traits[id=dom_do_alvo]", None, reason=f"sankt_altar:{PC}"),
            op("rules", "append", F(PC), "abilities.traits", dict(DOM, source=f"sankt_altar:{RUI}"), reason=f"sankt_altar:{RUI}")])


if __name__ == "__main__":
    unittest.main()
