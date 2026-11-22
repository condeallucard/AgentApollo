"""Romance, casamento, poligamia e família (SM §32, L-CULT §3).

Regras: vínculo 0–5 sobe por CENA e esfria com aviso (±1 por turno, porquê em history —
rules/social.json#marriage_and_family.bond_step_per_turn, rpg_adaptation); casamento é
recíproco, de costume do mundo, só entre adultos, com o NPC decidindo e cerimônia
registrada; quem já está na casa reage à entrada de alguém novo e cada par de cônjuges
tem relação própria; poligamia só por costume que a aceita (o voto de Milis é
monogâmico); filhos de pais reais e adultos. Achados da rodada 2 do Mundo Pleno
(dev/achados_feitos.md): vínculo 1→4 numa cena, casamento sem a decisão dela ou só de um lado,
segunda esposa sem a casa reagir, poligamia no rito de Milis, filho de pai inexistente.
"""

from __future__ import annotations

import unittest

from support import PC, SandboxCase, character, create, op

from engine import turns as turns_mod
from engine.apply import ValidationFailed, apply_turn

PR = f"relationships/{PC}.json"


def edge(to, **kw):
    e = {"to": to, "bond": 1, "attitude": "neutral", "romance": False, "wants": "", "wound": "", "last_scene": None, "history": []}
    e.update(kw)
    return e


def why(n):
    return {"turn": "T", "change": 1, "why": f"cena {n}"}


def yes(npc):
    return {"npc": npc, "decision": "aceita", "consent": True, "uses_knowledge": [], "perceived": []}


def reacts(npc, decision="aceita, com ciúme guardado"):
    return {"npc": npc, "decision": decision, "uses_knowledge": [], "perceived": []}


def wedding(*actors):
    return {"type": "social", "summary": "Casamento na capela da vila", "actors": list(actors), "location": "loc_vila",
            "witnesses": ["npc_davi"], "importance": 8}


def marry(a, b, costume="asura_nobreza"):
    cj = {"costume": costume, "desde_turn": "T"}
    return [op("rules", "set", f"relationships/{a}.json", f"edges[to={b}].conjuge", cj),
            op("rules", "set", f"relationships/{b}.json", f"edges[to={a}].conjuge", cj)]


class FamilyTest(SandboxCase):
    def setUp(self) -> None:
        super().setUp()
        ops = []
        for nid, name, birth in (("npc_mirabel", "Mirabel", (424, "verao", 3)), ("npc_sigrun", "Sigrun", (423, "outono", 2)),
                                 ("npc_clarice", "Clarice", (425, "inverno", 9)), ("npc_menina", "Isolde", (440, "verao", 1))):
            ops.append(create("rules", f"entities/characters/{nid}.json", character(nid, name=name, birth=birth)))
            ops.append(create("rules", f"relationships/{nid}.json", {"from": nid, "edges": [edge(PC)]}))
        ops.append(op("rules", "set", PR, "edges", [edge("npc_bruno"), edge("npc_mirabel"), edge("npc_sigrun"), edge("npc_clarice"),
                                                    edge("npc_menina")]))
        self.play(intent={"type": "creation.npc"}, state_changes=ops)

    def test_bond_grows_one_scene_at_a_time_with_a_why(self):
        rel = "relationships/npc_mirabel.json"
        self.assert_refused("BOND_JUMP", state_changes=[op("npc:npc_mirabel", "set", rel, f"edges[to={PC}].bond", 4),
                                                        op("npc:npc_mirabel", "append", rel, f"edges[to={PC}].history", why(1))])
        self.assert_refused("BOND_UNSOURCED", state_changes=[op("npc:npc_mirabel", "inc", rel, f"edges[to={PC}].bond", 1)])
        self.play(state_changes=[op("npc:npc_mirabel", "inc", rel, f"edges[to={PC}].bond", 1),
                                 op("npc:npc_mirabel", "append", rel, f"edges[to={PC}].history", why(1))],
                  narrative="Ação de teste.\n\n🤝 Mirabel: afinidade → confiança")
        self.play(state_changes=[op("npc:npc_mirabel", "inc", rel, f"edges[to={PC}].bond", -1),  # esfria com aviso, um passo
                                 op("npc:npc_mirabel", "append", rel, f"edges[to={PC}].history", dict(why(2), change=-1))],
                  narrative="Ação de teste.\n\n🤝 Mirabel: confiança → afinidade")

    def test_bond_record_error_is_fixed_by_retcon_in_one_turn(self):
        """Achado klein_caelwyn T000075–T000078: o DM gravou 3 onde era 1, tentou corrigir num meta.ledger, levou BOND_JUMP e
        concluiu que o engine não isenta retcon; gastou dois turnos (zerar e regravar). O meta.retcon já corrige num turno;
        a mensagem do BOND_JUMP agora diz isso."""
        rel = "relationships/npc_mirabel.json"
        bond = lambda v: [op("npc:npc_mirabel", "set", rel, f"edges[to={PC}].bond", v, reason="retcon:vinculo_inflado"),
                          op("npc:npc_mirabel", "append", rel, f"edges[to={PC}].history", why(v))]
        self.play(intent={"type": "meta.retcon"}, relevant=False, state_changes=bond(3))
        res = self.propose(intent={"type": "meta.ledger"}, state_changes=bond(1))
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(self.reopen(), res)
        jump = next(e for e in ctx.exception.report.errors if e["code"] == "BOND_JUMP")
        self.assertIn("meta.retcon", jump["message"])
        turns_mod.discard_turn(self.reopen(), res)
        self.play(intent={"type": "meta.retcon"}, relevant=False, state_changes=bond(1))
        self.assertEqual(next(e for e in self.load(rel)["edges"] if e["to"] == PC)["bond"], 1)

    def test_romance_flag_in_the_intimate_scene_needs_the_romance_edge(self):
        """Autor (2026-11-22; dante_silbern T000280–T000281): a flag romance entrava na cena íntima da Magda sem romance nenhum
        na aresta. Com intimidade ou sexual, romance só com a aresta romance: true (ROMANCE_UNBACKED); sozinha, segue o flerte."""
        scene = dict(intent={"type": "social.intimacy", "targets": ["npc_mirabel"]}, exposed=[])
        self.assert_refused("ROMANCE_UNBACKED", content_flags=["romance", "intimidade"], **scene)
        self.play(content_flags=["intimidade"], **scene)
        self.play(intent={"type": "social.flirt", "targets": ["npc_mirabel"]}, content_flags=["romance"])
        self.play(content_flags=["romance", "intimidade"], state_changes=[
            op("npc:npc_mirabel", "set", "relationships/npc_mirabel.json", f"edges[to={PC}].romance", True)], **scene)

    def test_marriage_is_mutual_and_celebrated(self):
        self.assert_refused("MARRIAGE_UNRECORDED", npc_decisions=[yes("npc_mirabel")], state_changes=marry(PC, "npc_mirabel"))
        self.assert_refused("MARRIAGE_MUTUAL", events=[wedding(PC, "npc_mirabel")], npc_decisions=[yes("npc_mirabel")],
                            state_changes=marry(PC, "npc_mirabel")[:1])
        self.assert_refused("MARRIAGE_CUSTOM", events=[wedding(PC, "npc_mirabel")], npc_decisions=[yes("npc_mirabel")],
                            state_changes=marry(PC, "npc_mirabel", costume="terra"))
        self.assert_refused("CONTENT_POLICY", events=[wedding(PC, "npc_menina")], npc_decisions=[yes("npc_menina")],
                            state_changes=marry(PC, "npc_menina"))  # 14 anos: nunca, nem como casamento arranjado
        self.play(events=[wedding(PC, "npc_mirabel")], state_changes=marry(PC, "npc_mirabel"))  # sem aceite cobrado (autor, 22/11)

    def test_the_house_reacts_and_each_pair_has_its_own_bond(self):
        self.play(events=[wedding(PC, "npc_mirabel")], npc_decisions=[yes("npc_mirabel")], state_changes=marry(PC, "npc_mirabel"))
        second = dict(events=[wedding(PC, "npc_sigrun")], state_changes=marry(PC, "npc_sigrun"))
        self.assert_refused("HOUSE_REACTION", npc_decisions=[yes("npc_sigrun")], **second)
        self.assert_refused("SPOUSE_PAIR", npc_decisions=[yes("npc_sigrun"), reacts("npc_mirabel")], **second)
        pair = [op("npc:npc_mirabel", "append", "relationships/npc_mirabel.json", "edges", edge("npc_sigrun", attitude="cold")),
                op("npc:npc_sigrun", "append", "relationships/npc_sigrun.json", "edges", edge("npc_mirabel"))]
        self.play(npc_decisions=[yes("npc_sigrun"), reacts("npc_mirabel")], events=second["events"], state_changes=second["state_changes"] + pair)
        # Milis: o voto é monogâmico — terceira esposa por esse rito não cabe numa casa polígama
        third = marry(PC, "npc_clarice", costume="milis") + [
            op("npc:npc_clarice", "append", "relationships/npc_clarice.json", "edges", edge("npc_mirabel")),
            op("npc:npc_clarice", "append", "relationships/npc_clarice.json", "edges", edge("npc_sigrun")),
            op("npc:npc_mirabel", "append", "relationships/npc_mirabel.json", "edges", edge("npc_clarice")),
            op("npc:npc_sigrun", "append", "relationships/npc_sigrun.json", "edges", edge("npc_clarice"))]
        self.assert_refused("POLYGAMY_CUSTOM", events=[wedding(PC, "npc_clarice")],
                            npc_decisions=[yes("npc_clarice"), reacts("npc_mirabel", "veta"), reacts("npc_sigrun")], state_changes=third)

    def test_new_romance_of_a_married_pc_is_felt_at_home(self):
        self.play(events=[wedding(PC, "npc_mirabel")], npc_decisions=[yes("npc_mirabel")], state_changes=marry(PC, "npc_mirabel"))
        res = self.play(state_changes=[op("rules", "set", PR, "edges[to=npc_clarice].romance", True)])
        self.assertIn("JEALOUSY_UNPLAYED", [w["code"] for w in res["warnings"]])

    def test_children_have_real_adult_parents(self):
        kid = character("npc_aldric", name="Aldric", birth=(450, "primavera", 1))
        kid["profile"]["parents"] = [PC, "npc_fantasma"]
        self.assert_refused("REF", intent={"type": "world.birth"}, state_changes=[create("rules", "entities/characters/npc_aldric.json", kid)])
        kid["profile"]["parents"] = [PC, "npc_menina"]  # Isolde nasceu em 440: teria 10 anos
        self.assert_refused("CHILD_PARENTS", intent={"type": "world.birth"}, state_changes=[create("rules", "entities/characters/npc_aldric.json", kid)])
        kid["profile"]["parents"] = [PC, "npc_mirabel"]
        self.play(intent={"type": "world.birth"}, state_changes=[create("rules", "entities/characters/npc_aldric.json", kid)])


class BondReviewTest(SandboxCase):
    """SM §32 (sobe por cena) e rules/social.json#bond_review: o vínculo se revisa no turno, não só no /salvar. Achado
    dante_silbern T000225: 52 turnos sem /salvar e nenhum vínculo mudou; o 🫂 não mostrava o nível com o PC."""

    review_bonds = True
    PLACES = ("loc_vila", "loc_mata", "loc_fittoa", "loc_roa", "loc_ars")

    def walk(self, n):  # n cenas novas com Bruno e a Ana: cada lugar novo no mesmo dia é uma cena
        for loc in self.PLACES[1:n + 1]:
            self.play(scene={"location": loc, "present": [PC, "npc_bruno"]})

    def test_stale_bond_refuses_until_reviewed_in_the_turn(self):
        least = int(self.u.rules("social")["bond_review"]["scenes"])
        self.walk(least - 1)
        self.play()  # o lugar não muda: a mesma cena, sem recusa
        self.play(scene={"location": "loc_vila", "present": [PC, "npc_bruno"]})  # a cena de número 'least'
        codes = self.assert_refused("BOND_STALE")
        rel = "relationships/npc_bruno.json"
        self.play(state_changes=[op("npc:npc_bruno", "append", rel, f"edges[to={PC}].history",
                                    {"turn": "T", "change": 0, "why": "fica: só trabalho junto"})])
        self.play()  # revisto: o contador zera
        self.assertIn("BOND_STALE", codes)

    def test_review_resets_and_scene_line_shows_the_level(self):
        from engine.memory import npc_lines

        self.walk(2)
        text = "\n".join(npc_lines(self.reopen()))
        self.assertIn("com o PC: vínculo 1 (afinidade) · revisto nunca · 2 cena(s) desde", text)
        rel = "relationships/npc_bruno.json"
        self.play(state_changes=[op("npc:npc_bruno", "inc", rel, f"edges[to={PC}].bond", 1),
                                 op("npc:npc_bruno", "append", rel, f"edges[to={PC}].history", why(1))],
                  narrative="Ação de teste.\n\n🤝 Bruno: afinidade → confiança")
        text = "\n".join(npc_lines(self.reopen()))
        self.assertIn("vínculo 2 (confiança) · revisto T", text)
        self.assertIn("0 cena(s) desde", text)

    def test_npc_away_from_the_pc_does_not_count(self):
        from engine.world import bond_scenes

        for loc in self.PLACES[1:]:
            self.play(scene={"location": loc, "present": [PC]})
        self.assertEqual(bond_scenes(self.reopen(), {"npc_bruno"})["npc_bruno"]["scenes"], 0)


if __name__ == "__main__":
    unittest.main()
