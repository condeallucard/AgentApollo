"""A NPC que quer o PC e a que não o suporta (recado nº 35 do Designer, decisões do autor de 2026-11-08):
rules/social.json#npc_interest (desde a leva 355, o degrau da ficha nova: o dado velho pelo Carisma saiu), #npc_stance, a
trajetória com forma e o topics no uso (policies/npc_conduct.md). Medido: 0 NPCs frias ou hostis nas duas mesas e o lance
dramatica nunca com o PC."""

from __future__ import annotations

import json
import unittest

from engine import dice as dice_mod
from engine import turns as turns_mod
from engine.apply import apply_turn
from engine.turns import next_turn_id
from support import BODY, PC, SandboxCase, character, create, op

PC_FILE = f"entities/characters/{PC}.json"


class StanceTest(SandboxCase):
    def test_new_sheet_needs_a_stance(self):
        sheet = character("npc_sem")
        del sheet["profile"]["stance"]
        self.assert_refused("STANCE_MISSING", intent={"type": "creation.npc"},
                            state_changes=[create("rules", "entities/characters/npc_sem.json", sheet)])

    def test_fear_of_the_pc_is_recorded_and_makes_the_drama_with_him_drawable(self):
        """Sem aresta hostile, o lance dramatica com o PC não existia (linked_npcs exclui o PC)."""
        from engine.world import initiative_move, initiative_moves

        self.play(state_changes=[op("gm", "set", "entities/characters/npc_bruno.json", "profile.stance",
                                    {"teme": "magia que ele não entende"})])
        kinds = lambda: [m for m, _ in initiative_moves(self.reopen(), "npc_bruno")]  # noqa: E731
        self.assertNotIn("dramatica", kinds())
        decide = {"npc": "npc_bruno", "decision": "recua do fogo dela", "uses_knowledge": [], "perceived": [], "stance": "teme"}
        self.assert_refused("STANCE_NO_REACTION", npc_decisions=[decide])
        self.assert_refused("STANCE_UNKNOWN", npc_decisions=[dict(decide, stance="admira", agent_state={"mood": "x"})])
        self.play(npc_decisions=[dict(decide, agent_state={"mood": "com medo, de longe"})])
        st = self.load("agent_state/npc_bruno.json")
        self.assertEqual(st["stance_vs_pc"]["line"], "teme")
        self.assertIn("dramatica", kinds())
        picks = set()
        for day in range(1, 60):  # o sorteio é pelo md5 do dia da iniciativa: o lance com o PC sai em algum
            self.play(state_changes=[op("gm", "set", "agent_state/npc_bruno.json", "next_initiative", {"day": day})])
            move, line = initiative_move(self.reopen(), "npc_bruno")
            if move == "dramatica" and PC in line:
                picks.add(day)
                break
        self.assertTrue(picks, "o lance dramatica com o PC nunca foi sorteado")

    def test_the_reaction_ends(self):
        """A reação não tem fim, e o medo de uma tarde vira nêmesis sem causa: expira em npc_initiative.discovery_days sem
        reação nova, cai se a linha sai da ficha ou se ela decide depois por admira com o PC."""
        from engine.world import initiative_moves

        kinds = lambda: [m for m, _ in initiative_moves(self.reopen(), "npc_bruno")]  # noqa: E731
        stance = {"teme": "magia que ele não entende", "admira": "coragem"}
        decide = {"npc": "npc_bruno", "decision": "recua", "uses_knowledge": [], "perceived": [], "stance": "teme",
                  "agent_state": {"mood": "com medo"}}
        self.play(state_changes=[op("gm", "set", "entities/characters/npc_bruno.json", "profile.stance", stance)], npc_decisions=[decide])
        self.assertIn("dramatica", kinds())
        self.play(time={"advance_minutes": 31 * 24 * 60})
        self.assertNotIn("dramatica", kinds())  # passou o prazo
        self.play(npc_decisions=[decide])
        self.assertIn("dramatica", kinds())
        self.play(npc_decisions=[dict(decide, stance="admira", agent_state={"mood": "grato"})])
        self.assertNotIn("dramatica", kinds())  # a admiração depois encerra
        self.play(npc_decisions=[decide])
        self.play(state_changes=[op("gm", "set", "entities/characters/npc_bruno.json", "profile.stance", {"admira": "coragem"})])
        self.assertNotIn("dramatica", kinds())  # a linha saiu da ficha

    def test_cold_edge_also_opens_the_drama(self):
        from engine.world import initiative_moves

        self.play(state_changes=[create("npc:npc_davi", "relationships/npc_davi.json", {"from": "npc_davi", "edges": [
            {"to": PC, "bond": 0, "attitude": "cold", "history": []}]})])
        self.assertIn(PC, dict(initiative_moves(self.reopen(), "npc_davi")).get("dramatica", ""))


class TrajectoryAndTopicsTest(SandboxCase):
    def test_bond_npc_decision_writes_the_trajectory(self):
        """O NPC de vínculo (cast_rotation.bond_at_least) decide com trajetória {procura, evita, oferece} ou 'não definida':
        o TRAJECTORY_MISSING do validate dizia "na próxima decisão dele" e nada cobrava (achado dante T000225)."""
        rel = "relationships/npc_bruno.json"
        self.play(state_changes=[op("rules", "set", rel, "edges[to=pc_ana].bond", 2),
                                 op("rules", "append", rel, "edges[to=pc_ana].history", {"turn": "T", "change": 1, "why": "o pior dia"}),
                                 op("gm", "set", "entities/characters/npc_bruno.json", "profile.topics", ["o moinho", "a colheita"])],
                  narrative="Ação de teste.\n\n🤝 Bruno: afinidade → confiança")
        decide = {"npc": "npc_bruno", "decision": "ajuda no celeiro", "uses_knowledge": [], "perceived": []}
        self.assert_refused("TRAJECTORY_DUE", npc_decisions=[decide])
        st = self.c.load_copy("agent_state/npc_bruno.json")
        self.c.write_now("agent_state/npc_bruno.json", dict(st, trajectory="quer ver a vila crescer"))  # o texto solto de antes
        self.assert_refused("TRAJECTORY_DUE", npc_decisions=[decide])
        self.play(npc_decisions=[dict(decide, agent_state={"trajectory": {"procura": "a vila crescer", "evita": "o agiota",
                                                                          "oferece": "o celeiro"}})])
        self.play(npc_decisions=[decide])

    def test_new_trajectory_has_shape(self):
        decide = {"npc": "npc_bruno", "decision": "pensa nela", "uses_knowledge": [], "perceived": []}
        self.assert_refused("TRAJECTORY_SHAPE", npc_decisions=[dict(decide, agent_state={"trajectory": "entrou num labirinto"})])
        self.play(npc_decisions=[dict(decide, agent_state={"trajectory": "não definida"})])
        self.play(npc_decisions=[dict(decide, agent_state={"trajectory": {"procura": "a companhia dela", "evita": "o pai"}})])
        self.assert_refused("SCHEMA", npc_decisions=[dict(decide, agent_state={"trajectory": {"quer": "x"}})])

    def test_topics_refuse_only_who_weighs_with_the_pc(self):
        decide = {"npc": "npc_carla", "decision": "conversa", "uses_knowledge": [], "perceived": []}
        self.play(state_changes=[op("gm", "set", "entities/characters/npc_carla.json", "profile.unique", "ri de lado")],
                  npc_decisions=[decide])  # vínculo 0: só o aviso
        self.play(state_changes=[create("npc:npc_carla", "relationships/npc_carla.json", {"from": "npc_carla", "edges": [
            {"to": PC, "bond": 2, "attitude": "friendly", "history": []}]})])
        decide = dict(decide, agent_state={"trajectory": "não definida"})  # vínculo 2 decide com trajetória (TRAJECTORY_DUE)
        self.assert_refused("NPC_NO_TOPICS", npc_decisions=[decide])
        self.play(state_changes=[op("gm", "set", "entities/characters/npc_carla.json", "profile.topics", ["a ronda", "o irmão"])],
                  npc_decisions=[decide])


class DesireShownTest(SandboxCase):
    """Leva 133, decisão do autor de 2026-11-11 ('o desejo realmente não aparece, está muito comportado'): na dante, 5 das
    46 decisões das NPCs com temperamento traziam o desejo. rules/social.json#npc_interest.desire_unshown_after (aviso),
    a linha 💗 do 🫂 e #npc_initiative.moves_if_wants_pc (a procura). Leva 355: tudo pelo degrau (with_pc.degrau quer ou
    quer_muito), no lugar do pc_interest e da guarda do dado velho."""

    def setUp(self) -> None:
        super().setUp()
        c = self.reopen()
        pc = c.character(PC)
        pc["profile"]["desire"] = {"attracted_to": ["m", "f"], "taste": "ruivas"}
        c.write_now(PC_FILE, pc)
        b = c.character("npc_bruno")
        b["profile"].update(with_pc={"degrau": "quer", "bate": [], "pensa": "o PC no celeiro"}, topics=["o moinho", "a colheita"])
        b["profile"].pop("desire_line", None)
        c.write_now("entities/characters/npc_bruno.json", b)
        c.write_now("agent_state/npc_bruno.json", dict(c.load("agent_state/npc_bruno.json", {"npc": "npc_bruno"}),
                                                       trajectory={"procura": "o PC no celeiro", "evita": "a mãe", "oferece": "o feno"}))
        c.write_now("scene.json", dict(c.load("scene.json"), present=[PC, "npc_bruno"]))

    def warns(self, motive=None) -> list[str]:
        d = {"npc": "npc_bruno", "decision": "conversa", "uses_knowledge": [], "perceived": [], **({"motive": motive} if motive else {})}
        return [w["code"] for w in self.play(npc_decisions=[d])["warnings"]]

    def step(self, degrau, **more):
        c = self.reopen()
        b = c.character("npc_bruno")
        b["profile"]["with_pc"].update(degrau=degrau, **more)
        c.write_now("entities/characters/npc_bruno.json", b)

    def test_the_third_decision_without_desire_warns_and_the_desire_motive_resets(self):
        self.assertNotIn("DESIRE_UNSHOWN", self.warns())
        self.assertNotIn("DESIRE_UNSHOWN", self.warns())
        self.assertIn("DESIRE_UNSHOWN", self.warns())
        self.assertNotIn("DESIRE_UNSHOWN", self.warns(["desejo"]))
        self.assertNotIn("DESIRE_UNSHOWN", self.warns())
        self.step("nota")  # quem só nota o PC não é cobrado
        self.assertEqual([self.warns().count("DESIRE_UNSHOWN") for _ in range(3)], [0, 0, 0])

    def test_the_obsessed_warns_at_the_first_decision_and_always_seeks(self):
        """Leva 136 (a Mila da don_asura, 10 de 11 decisões de reação); desde a 355, a obcecada é o quer_muito."""
        from engine.world import initiative_move

        self.step("quer_muito")
        self.assertEqual([self.warns().count("DESIRE_UNSHOWN") for _ in range(2)], [1, 1])
        self.assertNotIn("DESIRE_UNSHOWN", self.warns(["desejo"]))
        self.assertEqual(initiative_move(self.reopen(), "npc_bruno")[0], "procura_pc")

    def test_the_card_shows_the_step_and_what_the_desire_does(self):
        from engine.memory import npc_lines

        block = "\n".join(npc_lines(self.reopen(), [PC, "npc_bruno"]))
        self.assertIn("quer o PC; pensa: o PC no celeiro", block)
        self.assertIn("💗 o desejo", block)
        self.assertIn("--motive desejo", block)
        self.assertIn("no jeito dela, com o passo do degrau", block)
        self.assertIn("o pretexto e o medo saem do que existe", block)  # achado DON-20261117-02: nada de porta que não tranca
        self.step("quer_muito", por_degrau={"quer": "deixa pão na porta do PC", "quer_muito": "chama o PC para o celeiro e diz por quê"})
        first = "\n".join(npc_lines(self.reopen(), [PC, "npc_bruno"]))  # shaka T000006: a 1ª cena de jogo é a do gesto do quer
        self.assertIn("é a primeira cena de jogo com ele: o gesto do degrau quer", first)
        self.assertIn("espera cena construída (tempo junto, um gatilho): deixa pão na porta do PC", first)
        self.assertNotIn("age primeiro", first)
        self.warns()  # uma cena de jogo com o PC: o ato do degrau vale da próxima em diante
        block = "\n".join(npc_lines(self.reopen(), [PC, "npc_bruno"]))
        self.assertIn("quer muito o PC, obcecada", block)
        self.assertIn("age primeiro, sem esperar o PC", block)
        self.assertIn("chama o PC para o celeiro", block)
        c = self.reopen()  # o ritmo é o da ficha: o que a governa e o que teme (shaka T000006: a Hinata tímida)
        b = c.character("npc_bruno")
        b["profile"]["person"] = dict(b["profile"].get("person") or {}, governa="o medo de não ser suficiente", teme="ser um peso")
        c.write_now("entities/characters/npc_bruno.json", b)
        self.assertIn("no ritmo da ficha (o que a governa: o medo de não ser suficiente; o que teme: ser um peso)",
                      "\n".join(npc_lines(self.reopen(), [PC, "npc_bruno"])))
        self.step("curiosa")
        self.assertNotIn("💗 o desejo", "\n".join(npc_lines(self.reopen(), [PC, "npc_bruno"])))

    def test_a_pc_under_age_has_no_desire_from_anyone(self):
        """Achado shaka_tenshinkage T000006–07 (DEV, 2026-12-28): o PC de 17 anos teve a Hinata em quer_muito, o 💗 mandando-a
        agir e a decisão em --motive desejo. Com o PC fora do romance (policies/content.md), o 💗 vira a linha ⛔, o
        --motive desejo é recusado, o DESIRE_UNSHOWN cala e o desejo do PC (a escada do gosto) não existe."""
        from engine.memory import npc_lines
        from engine.oracle import pc_desire

        c = self.reopen()
        pc = c.character(PC)
        pc["profile"]["birth"] = {"year": 432, "season": "verao", "day": 1}  # 17 na primavera de 450
        c.write_now(PC_FILE, pc)
        c = self.reopen()
        block = "\n".join(npc_lines(c, [PC, "npc_bruno"]))
        self.assertNotIn("💗", block)
        self.assertIn("⛔ o PC está fora do romance (idade 17 < 18)", block)
        self.assertIsNone(pc_desire(c))
        self.assertEqual([self.warns().count("DESIRE_UNSHOWN") for _ in range(3)], [0, 0, 0])
        self.assert_refused("CONTENT_POLICY", npc_decisions=[{"npc": "npc_bruno", "decision": "conversa", "uses_knowledge": [],
                                                              "perceived": [], "motive": ["desejo"]}])

    def test_the_old_sheet_text_reaches_the_card_without_dice(self):
        from engine.memory import npc_lines

        c = self.reopen()
        b = c.character("npc_bruno")
        b["profile"].update(migrated_from={"interesse_velho": "quer"}, temperament=["fetiche"], fetish="o cheiro do feno nele")
        c.write_now("entities/characters/npc_bruno.json", b)
        self.assertIn("da ficha velha: fetiche; o cheiro do feno nele", "\n".join(npc_lines(self.reopen(), [PC, "npc_bruno"])))

    def test_reaching_quer_asks_for_the_trajectory(self):
        c = self.reopen()
        c.write_now("agent_state/npc_bruno.json", dict(c.load("agent_state/npc_bruno.json"), trajectory="não definida"))
        self.step("curiosa")
        self.assert_refused("INTEREST_NO_TRAJECTORY", state_changes=[
            op("gm", "set", "entities/characters/npc_bruno.json", "profile.with_pc.degrau", "quer")])

    def test_the_players_terms_lower_the_desire_line(self):
        """Leva 269 (DEV-20261202-SL-28, autor 02/12): o pc_terms do laço é o limite que o jogador disse. Casual: o 💗 segue
        sem 'age primeiro' e sem o DESIRE_UNSHOWN; nao: o 💗 cala. O romance:false não muda nada (a don segue igual)."""
        from engine.memory import npc_lines

        self.step("quer_muito")
        self.warns()  # já viveram uma cena de jogo (shaka T000006)

        def terms(value):
            c = self.reopen()
            edge = {"to": PC, "bond": 2, "attitude": "friendly", "romance": False, "history": []}
            c.write_now("relationships/npc_bruno.json", {"from": "npc_bruno", "edges": [dict(edge, pc_terms=value) if value else edge]})
            return "\n".join(npc_lines(self.reopen(), [PC, "npc_bruno"]))

        self.assertIn("age primeiro", terms(None))
        casual = terms("casual")
        self.assertIn("💗", casual)
        self.assertNotIn("age primeiro", casual)
        self.assertIn("sem namoro, ciúme nem cobrança", casual)
        self.assertEqual([self.warns().count("DESIRE_UNSHOWN") for _ in range(2)], [0, 0])
        self.assertNotIn("💗 o desejo", terms("nao"))

    def test_desire_is_a_motive_and_weights_the_seek(self):
        from engine.world import initiative_due, initiative_moves, motive_refs, move_weights

        c = self.reopen()
        self.assertIn("desejo", motive_refs(c, "npc_bruno"))
        self.assertEqual(move_weights(c, "npc_bruno")["procura_pc"], 3)
        self.assertIn("procura_pc", [m for m, _ in initiative_moves(c, "npc_bruno")])  # quem quer o PC o procura sem vínculo
        self.assertIn("npc_bruno", [n for n, _ in initiative_due(c, c.today() + 5, 0)])
        self.step("nem_nota")
        c = self.reopen()
        self.assertNotIn("desejo", motive_refs(c, "npc_bruno"))
        self.assertEqual(move_weights(c, "npc_bruno")["procura_pc"], 1)


if __name__ == "__main__":
    unittest.main()
