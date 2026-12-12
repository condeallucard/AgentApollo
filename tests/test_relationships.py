"""Relações entre personagens.

Regras: vínculo 0–5 (SM §32); vínculo não sobe em time skip (SM §32);
um NPC só altera as próprias relações (agents/permissions.json); romance só
entre adultos de corpo adulto e raça sem aparência infantil
(policies/content.md).
"""

from __future__ import annotations

import unittest

from support import BODY, PC, SandboxCase, character, create, op
from engine import turns as turns_mod

BRUNO_REL = "relationships/npc_bruno.json"


def bond_of(case, src="npc_bruno", to=PC):
    data = case.load(f"relationships/{src}.json")
    return next(e for e in data["edges"] if e["to"] == to)


class RelationshipTest(SandboxCase):
    def test_free_attitude_is_refused_with_the_accepted_values(self):
        """Achado dante_silbern T000083/84: o attitude livre era recusado por SCHEMA sem dizer os valores aceitos."""
        from engine.apply import ValidationFailed, apply_turn

        edge = {"to": "npc_carla", "bond": 0, "attitude": "curiosa", "romance": False, "wants": "", "wound": "", "last_scene": None,
                "history": []}
        tid = self.propose(state_changes=[op("rules", "append", BRUNO_REL, "edges", edge)])
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(self.c, tid)
        said = " ".join(e["message"] for e in ctx.exception.report.errors if e["code"] == "SCHEMA")
        self.assertIn("hostile, cold, neutral, friendly, devoted", said)

    def test_bond_grows_in_scene_with_history(self):
        self.play(intent={"type": "social.talk", "targets": ["npc_bruno"]}, state_changes=[
            op("npc:npc_bruno", "inc", BRUNO_REL, f"edges[to={PC}].bond", 1),
            op("npc:npc_bruno", "set", BRUNO_REL, f"edges[to={PC}].attitude", "friendly"),
            op("npc:npc_bruno", "append", BRUNO_REL, f"edges[to={PC}].history", {"turn": "T000002", "change": 1, "from": "neutral", "attitude": "friendly",
                                                                                 "why": "ela ajudou"})],
                  narrative="Ação de teste.\n\n🤝 Bruno: afinidade → confiança")
        self.reopen()
        edge = bond_of(self)
        self.assertEqual((edge["bond"], edge["attitude"]), (2, "friendly"))
        self.assertEqual(edge["history"][-1]["why"], "ela ajudou")

    def test_bond_stays_within_zero_to_five(self):
        codes = self.assert_refused("POST_STATE_INVALID", state_changes=[
            op("npc:npc_bruno", "set", BRUNO_REL, f"edges[to={PC}].bond", 6)])
        self.assertIn("BAD_BOND", codes)
        self.assert_refused("BAD_BOND", state_changes=[op("npc:npc_bruno", "inc", BRUNO_REL, f"edges[to={PC}].bond", -2)])
        self.assertEqual(bond_of(self)["bond"], 1)

    def test_bond_does_not_grow_during_time_skip(self):
        self.assert_refused("BOND_IN_SKIP", intent={"type": "time.skip"}, time={"advance_minutes": 1440 * 30},
                            state_changes=[op("npc:npc_bruno", "inc", BRUNO_REL, f"edges[to={PC}].bond", 1)])
        # cair durante o skip pode (distância esfria), subir não
        self.play(intent={"type": "time.skip"}, time={"advance_minutes": 1440 * 30},
                  state_changes=[op("npc:npc_bruno", "inc", BRUNO_REL, f"edges[to={PC}].bond", -1)],
                  narrative="Ação de teste.\n\n🤝 Bruno: afinidade → conhecido")
        self.assertEqual(bond_of(self)["bond"], 0)

    def test_npc_writes_only_its_own_relationships(self):
        self.assert_refused("PERMISSION", state_changes=[
            op("npc:npc_bruno", "inc", f"relationships/{PC}.json", "edges[to=npc_bruno].bond", 1)])
        self.assert_refused("PERMISSION", state_changes=[
            op("npc:npc_carla", "inc", BRUNO_REL, f"edges[to={PC}].bond", 1)])

    def test_edge_to_unknown_character_is_refused(self):
        codes = self.assert_refused("REF", state_changes=[
            op("npc:npc_bruno", "append", BRUNO_REL, "edges",
               {"to": "npc_fantasma", "bond": 0, "attitude": "neutral", "romance": False, "history": []})])
        self.assertIn("POST_STATE_INVALID", codes)

    def test_second_edge_to_the_same_person_is_refused(self):
        """Uma aresta por par: a segunda para o mesmo 'to' dava duas atitudes no 🫂 (achado 2026-10-22, relacoes_sim T000230)."""
        codes = self.assert_refused("EDGE_DUPLICATE", state_changes=[
            op("npc:npc_bruno", "append", BRUNO_REL, "edges",
               {"to": PC, "bond": 1, "attitude": "hostile", "romance": False, "history": []})])
        self.assertIn("POST_STATE_INVALID", codes)
        self.play(state_changes=[op("npc:npc_bruno", "append", BRUNO_REL, "edges",  # outra pessoa, mesma ficha: passa
                                    {"to": "npc_carla", "bond": 1, "attitude": "neutral", "romance": False, "history": []})])
        self.assertEqual(bond_of(self, to="npc_carla")["bond"], 1)


class AttitudeReviewTest(SandboxCase):
    """rules/social.json#attitude_review (decisão do autor, 2026-11-12; achado don_asura T000068): o que a NPC acha do PC é
    revisto quando a cena do contato fecha, pela conduta dele ou pelo check social vencido. A Vivienne admitiu a espionagem e a
    Cassandra recebeu as perguntas do herdeiro, e as duas arestas ficaram onde estavam (4 cenas de dia e lugar nunca chegavam)."""

    review_attitudes = True
    REACT = {"npc": "npc_bruno", "decision": "ouve o recado do PC e responde amanhã", "uses_knowledge": []}

    def contact(self):  # o recado: Bruno fora da cena reage ao que o PC fez, sem ser por iniciativa
        self.play(intent={"type": "social.talk"}, scene={"location": "loc_vila", "present": [PC]}, npc_decisions=[self.REACT])

    def line(self, was, now, change=0):
        return op("npc:npc_bruno", "append", BRUNO_REL, f"edges[to={PC}].history",
                  {"turn": "T", "change": change, "from": was, "attitude": now, "why": "o recado foi franco"})

    def test_closed_contact_refuses_until_reviewed(self):
        self.contact()
        self.play()  # a mesma cena: o contato segue aberto
        self.play(scene={"location": "loc_mata", "present": [PC]})  # o PC sai: a cena fecha neste turno
        from engine.world import attitude_due

        self.assertEqual(sorted(attitude_due(self.reopen())), ["npc_bruno"])
        codes = self.assert_refused("ATTITUDE_STALE")
        self.play(state_changes=[self.line("neutral", "neutral")])  # fica, com o porquê: vale também como revisão do vínculo
        self.play()
        self.assertIn("ATTITUDE_STALE", codes)
        self.assertEqual(bond_of(self)["history"][-1]["attitude"], "neutral")

    def test_pending_stale_does_not_hide_the_batch_state(self):
        """O ATTITUDE_STALE pendente no turno parava o dry run antes do validate: o lote com agendado de tipo inválido
        entrava no turn add e o SCHEMA só caía no apply (achado don_asura T000120, AGENTS.md §7: o turn add valida)."""
        from engine import turns
        from engine.apply import ValidationFailed

        self.contact()
        self.play()
        self.play(scene={"location": "loc_mata", "present": [PC]})  # o PC sai: a cena fecha
        self.propose()  # o turno seguinte nasce com o STALE pendente
        self.assertEqual(turns.add_pieces(self.reopen(), ['schedule +1 "o édito" --type social'])["pending"][0]["code"], "ATTITUDE_STALE")
        with self.assertRaises(ValidationFailed) as ctx:
            turns.add_pieces(self.reopen(), ['schedule +1 "o conselho" --type politico'])
        self.assertIn("politico", " ".join(e["message"] for e in ctx.exception.report.errors if e["code"] == "SCHEMA"))

    def test_presence_alone_is_not_contact(self):
        from engine.world import attitude_due

        self.play(intent={"type": "social.talk"}, scene={"location": "loc_vila", "present": [PC, "npc_bruno"]},
                  npc_decisions=[dict(self.REACT, decision="serve a mesa", initiative=True)])
        self.play(scene={"location": "loc_mata", "present": [PC]})
        self.assertEqual(attitude_due(self.reopen()), {})

    def test_the_line_matches_the_edge_and_moves_one_step(self):
        self.contact()
        self.play(scene={"location": "loc_mata", "present": [PC]})
        self.assert_refused("ATTITUDE_MISMATCH", state_changes=[self.line("neutral", "friendly")])  # sem o set
        self.assert_refused("ATTITUDE_MISMATCH", state_changes=[  # o set sem a linha com from e attitude
            op("npc:npc_bruno", "set", BRUNO_REL, f"edges[to={PC}].attitude", "friendly"),
            op("npc:npc_bruno", "append", BRUNO_REL, f"edges[to={PC}].history", {"turn": "T", "change": 0, "why": "x"})])
        self.assert_refused("ATTITUDE_JUMP", state_changes=[
            op("npc:npc_bruno", "set", BRUNO_REL, f"edges[to={PC}].attitude", "devoted"), self.line("neutral", "devoted")])
        self.play(state_changes=[op("npc:npc_bruno", "set", BRUNO_REL, f"edges[to={PC}].attitude", "friendly"),
                                 self.line("neutral", "friendly")])
        self.assertEqual(bond_of(self)["attitude"], "friendly")
        self.play(state_changes=[op("npc:npc_bruno", "set", BRUNO_REL, f"edges[to={PC}].attitude", "hostile"),  # a traição: cai de uma vez
                                 self.line("friendly", "hostile")])
        self.assertEqual(bond_of(self)["attitude"], "hostile")

    def test_a_won_persuasion_moves_one_step_up(self):
        from engine.errors import Report
        from engine.apply_sheet import _check_attitude_steps

        before = self.load(BRUNO_REL)
        won = {"actor": PC, "vs": "npc_bruno", "skill": "persuasao", "degree": "success"}
        turn = {"turn": "T999999", "rolls": [won]}

        def codes(now, roll=won):
            after = __import__("copy").deepcopy(before)
            edge = next(e for e in after["edges"] if e["to"] == PC)
            edge["attitude"] = now
            edge["history"].append({"turn": "T999999", "change": 0, "from": "neutral", "attitude": now, "why": "x"})
            rep = Report()
            _check_attitude_steps(self.reopen(), rep, BRUNO_REL, before, after, dict(turn, rolls=[roll]))
            return [e["code"] for e in rep.errors]

        self.assertEqual(codes("neutral"), ["ATTITUDE_CHECK"])  # venceu e ficou: recusa
        self.assertEqual(codes("cold"), ["ATTITUDE_CHECK"])
        self.assertEqual(codes("friendly"), [])
        self.assertEqual(codes("neutral", dict(won, degree="failure")), [])  # perdeu: a conduta decide
        self.assertEqual(codes("neutral", dict(won, skill="enganacao")), [])  # a mentira acreditada não é opinião
        self.assertEqual(codes("neutral", dict(won, skill="intimidacao")), ["ATTITUDE_CHECK"])  # move, para onde a ficha disser
        self.assertEqual(codes("cold", dict(won, skill="intimidacao")), [])


class IntimateReviewTest(SandboxCase):
    """rules/social.json#intimate_review (decisão do autor, 2026-11-12, leva 150; don_asura T000075–T000077): a Beatriz
    descobriu com o Don um jeito de que gostou, e só o K0421 guardou; o profile.intimate ficou o de antes e o 🫂 não o
    mostrava. A cena íntima com o PC que fecha pede a linha na aresta dela, e o 🫂 a traz na próxima cena."""

    review_intimate = True
    INTIMATE = dict(intent={"type": "social.intimacy", "targets": ["npc_bruno"]}, content_flags=["intimidade"], exposed=[],
                    content_participants=["npc_bruno"],
                    npc_decisions=[{"npc": "npc_bruno", "decision": "quer, e diz que quer", "consent": True, "uses_knowledge": [],
                                    "perceived": []}])

    def entry(self, how="set", **value):
        value = {"turn": "T", **value}
        return op("npc:npc_bruno", how, BRUNO_REL, f"edges[to={PC}].intimate", [value] if how == "set" else value)

    @staticmethod
    def bond():
        return op("npc:npc_bruno", "append", BRUNO_REL, f"edges[to={PC}].history", {"turn": "T", "change": 0, "why": "fica: já confiava"})

    @staticmethod
    def sheet(text="gosta de ser olhado no rosto"):  # o mesmo fato na ficha (social.json#intimate_review.sheet_fields; T-024)
        return op("rules", "set", "entities/characters/npc_bruno.json", "profile.intimate", text)

    LEAVE = dict(scene={"location": "loc_mata", "present": [PC]})

    def test_closed_intimate_scene_refuses_until_reviewed(self):
        """Achado don_asura T000093 (2026-11-13): o turno que tirou o Don do quarto da Ingrid passou sem a revisão, que só
        valia no seguinte, e o vínculo dela ficou em 1. O turno que sai da cena já a revê, com a linha e o vínculo."""
        from engine.world import intimate_due

        self.play(**self.INTIMATE)
        self.play()  # a mesma cena: o depois ainda é dela
        self.assertEqual(intimate_due(self.reopen()), {})
        self.assert_refused("INTIMATE_STALE", **self.LEAVE)  # o PC sai: a cena fecha neste turno
        self.assert_refused("INTIMATE_LINE", state_changes=[self.entry(), self.bond()], **self.LEAVE)  # sem linha nem fica
        self.assert_refused("INTIMATE_STALE", state_changes=[self.entry(line="pede de novo")], **self.LEAVE)  # sem o vínculo
        self.assert_refused("INTIMATE_STALE", state_changes=[self.bond()], **self.LEAVE)  # sem a linha
        self.assert_refused("INTIMATE_NOT_ON_SHEET", state_changes=[self.entry(line="gostou de ser olhado no rosto o tempo todo, e pede de novo"),
                                                                  self.bond()], **self.LEAVE)  # só na aresta: Demiurgus T-024
        self.play(state_changes=[self.entry(line="gostou de ser olhado no rosto o tempo todo, e pede de novo"), self.bond(), self.sheet()],
                  **self.LEAVE)
        self.play()
        self.assertEqual(bond_of(self)["intimate"][-1]["line"], "gostou de ser olhado no rosto o tempo todo, e pede de novo")

    def test_review_in_the_same_scene_and_fica(self):
        from engine.world import intimate_due

        self.play(**self.INTIMATE)
        self.play(state_changes=[self.entry(fica=True), self.bond()])  # o depois da mesma cena: nada mudou, e vale
        self.play(**self.LEAVE)
        self.assertEqual(intimate_due(self.reopen()), {})

    def test_turn_new_warns_while_the_scene_is_open(self):
        """O 🫂 do turn new avisa, com a cena íntima aberta, que o turno que sai dela traz a revisão (don T000093)."""
        import contextlib
        import io

        from engine import cli

        self.play(**self.INTIMATE)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            cli.main(["turn", "new", str(self.c.root), "--input", "me visto e saio"])
        self.assertIn("A cena íntima com o PC está aberta", buf.getvalue())
        self.assertIn(f"edges[to={PC}].history", buf.getvalue())  # o vínculo junto

    def test_the_line_is_kept_and_only_new_beats_are_asked(self):
        """Pedido do autor (2026-11-12): o Dev gravou as linhas da don no T000079; o Mestre da mesa não pode escrevê-las por
        cima, e a cena que segue íntima depois da revisão pede só os beats novos."""
        from engine.world import intimate_due

        self.play(**self.INTIMATE)
        self.play(state_changes=[self.entry(line="pede a boca dele"), self.bond(), self.sheet("pede a boca")])
        self.play(**self.INTIMATE)  # mais um beat depois da revisão
        due = intimate_due(self.reopen(), now=("?", None))["npc_bruno"]  # a cena aberta, se fechasse agora
        self.assertEqual(due, {"turns": [due["turns"][-1]], "intimate": True, "bond": True})  # só o beat novo
        self.assert_refused("INTIMATE_REWRITE", state_changes=[self.entry(line="outra coisa"), self.bond()], **self.LEAVE)  # set por cima
        self.play(state_changes=[self.entry("append", line="quer de novo, mais devagar"), self.bond(), self.sheet("pede a boca, devagar")],
                  narrative="Ação de teste.\n\n🌱 Bruno · no íntimo: agora pede devagar", **self.LEAVE)
        self.assertEqual([e["line"] for e in bond_of(self)["intimate"]], ["pede a boca dele", "quer de novo, mais devagar"])
        self.play(intent={"type": "meta.config"}, player_input="",  # a correção do autor pelo fix passa
                  state_changes=[self.entry(line="pede a boca dele, devagar")])
        self.assertEqual([e["line"] for e in bond_of(self)["intimate"]], ["pede a boca dele, devagar"])

    def test_the_scene_shows_what_they_already_have(self):
        from engine.memory import intimate_bit

        prof = {"intimate": "ri quando fica sem jeito"}
        self.assertIsNone(intimate_bit(self.reopen(), "npc_bruno", prof))  # sem cena íntima com o PC, nada
        self.play(**self.INTIMATE)
        self.assertEqual(intimate_bit(self.reopen(), "npc_bruno", prof), "ri quando fica sem jeito")
        self.play(state_changes=[self.entry(line="pede a boca dele"), self.entry("append", fica=True), self.sheet("pede a boca")])
        self.assertIn("com o PC (T", intimate_bit(self.reopen(), "npc_bruno", prof))
        self.assertNotIn("True", intimate_bit(self.reopen(), "npc_bruno", prof))  # o fica não aparece


class SheetGrowsTest(SandboxCase):
    """Demiurgus T-024 (decisões do autor, 2026-11-27): a NPC muda na ficha e o jogador acompanha. O campo que já tinha
    valor e muda pede a linha 🌱 na prosa (rules/social.json#sheet_change_line); o campo vazio que se preenche é retrato,
    sem linha; no skip, quem tem vínculo 2+ ou cena íntima com o PC é lembrado no SKIP_FLOWS."""

    def change(self, field, text, narrative="Ação de teste."):
        return dict(state_changes=[op("rules", "set", "entities/characters/npc_bruno.json", f"profile.{field}", text)],
                    narrative=narrative)

    def test_a_changed_field_shows_in_the_narration(self):
        self.play(**self.change("wants", "um lugar na guarda"))  # vazio → escrito: retrato
        self.assert_refused("CONSEQUENCE_LINE", **self.change("wants", "ficar perto da Ana"))
        self.play(**self.change("wants", "ficar perto da Ana", "Ação de teste.\n\n🌱 Bruno · o que quer: ficar perto da Ana"))

    def test_skip_reminds_the_sheet_of_who_is_close(self):
        bond = op("npc:npc_bruno", "set", BRUNO_REL, f"edges[to={PC}].bond", 2)
        tid = turns_mod.next_turn_id(self.reopen())
        self.play(state_changes=[bond, op("npc:npc_bruno", "append", BRUNO_REL, f"edges[to={PC}].history",
                                          {"turn": tid, "change": 1, "why": "ela o ajudou"})],
                  narrative="Ação de teste.\n\n🤝 Bruno: afinidade → confiança")
        res = turns_mod.advance_time(self.reopen(), 2 * 1440, kind="world.tick", note="dois dias passam")
        flows = [w["message"] for w in res.get("warnings") or [] if w["code"] == "SKIP_FLOWS"]
        self.assertTrue(flows and "ficha de npc_bruno" in flows[0], flows)


class RomancePolicyTest(SandboxCase):
    def add(self, cid, **kw):
        self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", f"entities/characters/{cid}.json", character(cid, **kw))])

    def romance_edge(self, src, to):
        return {"by": f"npc:{src}", "op": "create", "file": f"relationships/{src}.json",
                "value": {"from": src, "edges": [{"to": to, "bond": 2, "attitude": "friendly", "romance": True, "history": []}]}}

    def test_romance_between_adults_is_allowed(self):
        self.add("npc_elena", birth=(425, "verao", 3))  # 24 anos
        self.play(intent={"type": "social.flirt", "targets": [PC]}, content_flags=["romance"],
                  state_changes=[self.romance_edge("npc_elena", PC)])
        self.assertTrue(bond_of(self, "npc_elena")["romance"])

    def test_romance_with_minor_is_refused(self):
        self.add("npc_jovem", birth=(434, "inverno", 1))  # 15 anos
        self.assert_refused("CONTENT_POLICY", state_changes=[self.romance_edge("npc_jovem", PC)])
        self.assert_refused("CONTENT_POLICY", intent={"type": "social.flirt", "targets": ["npc_jovem"]}, content_flags=["romance"])

    def test_romance_with_childlike_race_is_refused_regardless_of_age(self):
        self.add("npc_roxa", race="race_migurd", birth=(380, "outono", 9))  # 70 anos, aparência infantil
        self.assert_refused("CONTENT_POLICY", state_changes=[self.romance_edge("npc_roxa", PC)])


class DesireTest(SandboxCase):
    """Recado nº 18 do Designer, decisão do autor (2026-11-02): o desejo do PC tem campo e fica vivo
    (rules/social.json#pc_desire). Na dante, a preferência estava gravada e nada a lia, e a orientação não existia."""

    def want(self):
        self.play(intent={"type": "meta.config"}, resolution="mesa", state_changes=[op(
            "gm", "set", f"entities/characters/{PC}.json", "profile.desire", {"attracted_to": ["f"], "taste": "seios grandes"})],
                  scene={"present": [PC]})  # sem as da praça: o dado do interesse delas é do test_npc_interest

    def add(self, cid, sex="f", **kw):
        sheet = character(cid, body=BODY, **kw)
        sheet["profile"]["sex"] = sex
        self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", f"entities/characters/{cid}.json", sheet)])

    def flirt(self, who):
        return dict(intent={"type": "social.flirt", "targets": [who]}, content_flags=["romance"])

    def test_orientation_is_refused_at_the_point_of_use(self):
        self.add("npc_hugo", sex="m", birth=(425, "verao", 3))
        self.add("npc_elena", birth=(425, "verao", 3))
        self.play(**self.flirt("npc_hugo"))  # sem profile.desire, nada muda
        self.want()
        self.assert_refused("DESIRE_ORIENTATION", **self.flirt("npc_hugo"))
        self.play(**self.flirt("npc_elena"))

    def test_body_follows_the_roll_and_the_line_reaches_the_player(self):
        """Achado dante T000249, T000252: Greta com NÃO (excepcional) e o corpo «extremamente grandes» (DESIRE_BODY_MISMATCH),
        e 17 de 23 NPCs com o dado nunca mostraram o 💗 ao jogador (DESIRE_LINE_UNSHOWN, uma vez por NPC)."""
        import json

        from engine import dice as dice_mod
        from engine import turns as turns_mod
        from engine.apply import ValidationFailed, apply_turn

        self.play(intent={"type": "meta.config"}, resolution="mesa", scene={"present": [PC]}, state_changes=[op(
            "gm", "set", f"entities/characters/{PC}.json", "profile.desire",
            {"attracted_to": ["f"], "taste": "seios extremamente grandes", "taste_words": ["extremamente grande"]})])
        label = "seios extremamente grandes, cada um com uns 26 cm de lado a lado, que o avental mal segura"

        def born(cid: str, value: int, body: str):
            old = dice_mod.default_rng
            dice_mod.default_rng = lambda sides, it=iter([value]): next(it, 99)
            tid, _ = turns_mod.new_turn(self.reopen(), "", "")
            try:
                sheet = character(cid, name=cid[4:].title(), birth=(425, "verao", 3), body=body)
                turns_mod.add_pieces(self.reopen(), [["op", "create", cid, json.dumps(sheet)], ["set", "intent.type", "creation.npc"]])
                apply_turn(self.reopen(), tid)
            except ValidationFailed as exc:  # o turn add já recusa no lote (ponto de uso)
                turns_mod.discard_turn(self.reopen(), tid)
                return exc.report.codes()
            finally:
                dice_mod.default_rng = old
            return []

        self.assertIn("DESIRE_BODY_MISMATCH", born("npc_greta", 60, label))  # 60 contra 30%: NÃO
        self.assertEqual(born("npc_greta", 60, BODY), [])
        self.assertIn("DESIRE_BODY_MISMATCH", born("npc_frida", 6, BODY))  # o SIM sem a palavra (recado nº 39 I)
        self.assertNotIn("DESIRE_BODY_MISMATCH", born("npc_anke", 6, label))  # o SIM leva o rótulo
        vera = character("npc_vera", name="Vera", birth=(425, "verao", 3))  # a ficha antiga SIM sem a palavra (dante: Irma, Tália, Vera)
        vera["profile"].update(desire_match="SIM", build="alta e cheia")
        self.reopen().write_now("entities/characters/npc_vera.json", vera)
        res = self.play(intent={"type": "meta.retcon"}, state_changes=[op("gm", "set", "entities/characters/npc_vera.json", "profile.build",
                                                                           "1,80 m, alta e cheia", reason="retcon:autor:a altura")])
        self.assertIn("DESIRE_BODY_MISMATCH", [w["code"] for w in res["warnings"]])  # só a altura: aviso (recado nº 39 G4)
        self.assert_refused("DESIRE_BODY_MISMATCH", intent={"type": "meta.retcon"}, state_changes=[
            op("gm", "set", "entities/characters/npc_vera.json", "profile.build", "1,80 m, magra", reason="retcon:autor:outro corpo")])
        scene = {"present": [PC, "npc_greta"]}
        self.assert_refused("DESIRE_LINE_UNSHOWN", scene=scene, narrative="Greta serve o pão.")
        self.play(scene=scene, narrative="Greta serve o pão.\n\n💗 Greta: d100 60 contra 30% → NÃO")
        self.play(scene=scene, narrative="Greta ri.")  # uma vez por NPC
        self.play(intent={"type": "meta.config"}, resolution="mesa", scene={"present": [PC, "npc_anke"]})  # turno meta não cobra
        self.assert_refused("DESIRE_LINE_UNSHOWN", scene={"present": [PC, "npc_anke"]}, narrative="Anke passa.")

    def test_the_exceptional_band_needs_the_word_of_its_grade(self):
        """DEV-20261205-SL-49 (klein T000158): a Han Yeri, SIM (excepcional), saiu com 17 cm e a Nam Bora, SIM, com 18: «grandes»
        cabe em «extremamente grandes» e nada pedia o grau. Com taste_words_by_band, o excepcional sem a palavra dele é recusado."""
        import json

        from engine import dice as dice_mod
        from engine import turns as turns_mod
        from engine.apply import ValidationFailed, apply_turn

        self.play(intent={"type": "meta.config"}, resolution="mesa", scene={"present": [PC]}, state_changes=[op(
            "gm", "set", f"entities/characters/{PC}.json", "profile.desire",
            {"attracted_to": ["f"], "taste": "seios grandes; no excepcional, extremamente grandes", "taste_words": ["grandes"],
             "taste_words_by_band": {"SIM (excepcional)": ["extremamente grand", "enorme", "imens", "descomuna"]}})])

        def born(cid: str, value: int, body: str):
            old = dice_mod.default_rng
            dice_mod.default_rng = lambda sides, it=iter([value]): next(it, 99)
            tid, _ = turns_mod.new_turn(self.reopen(), "", "")
            try:
                sheet = character(cid, name=cid[4:].title(), birth=(425, "verao", 3), body=body)
                turns_mod.add_pieces(self.reopen(), [["op", "create", cid, json.dumps(sheet)], ["set", "intent.type", "creation.npc"]])
                apply_turn(self.reopen(), tid)
            except ValidationFailed as exc:
                turns_mod.discard_turn(self.reopen(), tid)
                return exc.report.codes()
            finally:
                dice_mod.default_rng = old
            return []

        big = "seios grandes, uns 18 cm de base cada, redondos e altos"
        self.assertIn("DESIRE_BODY_MISMATCH", born("npc_yeri", 3, big))  # excepcional com o corpo do SIM
        self.assertEqual(born("npc_yeri", 3, "seios extremamente grandes, uns 23 cm de base cada, que passam do tronco"), [])
        self.assertEqual(born("npc_suji", 3, "seios imensos e pesados, uns 24 cm de base, que esticam qualquer blusa"), [])  # não é literal
        self.assertEqual(born("npc_bora", 20, big), [])  # o SIM segue só com a palavra do gosto

    def test_the_line_shows_the_sheet_after_the_author_change(self):
        """Achado don_asura T000056: a Dora, NÃO no dado e SIM pela troca do autor (meta.retcon), entrava em cena e a recusa
        pedia ao Mestre o «NÃO» velho do log; ele passava a narrar contra a ficha."""
        from engine import dice as dice_mod
        from engine.apply import ValidationFailed, apply_turn

        c = self.reopen()
        vera = character("npc_vera", name="Vera", birth=(425, "verao", 3), body=BODY)
        vera["profile"]["desire_match"] = "SIM"
        c.write_now("entities/characters/npc_vera.json", vera)
        dice_mod.append_log(c.root, {"kind": "desire", "npc": "npc_vera", "expr": "1d100", "likelihood": "improvavel", "chance": 30,
                                     "total": 60, "answer": "NÃO"})
        tid = self.propose(scene={"present": [PC, "npc_vera"]}, narrative="Vera serve o pão.")
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(self.reopen(), tid)
        msg = " ".join(e["message"] for e in ctx.exception.report.errors if e["code"] == "DESIRE_LINE_UNSHOWN")
        self.assertIn("💗 npc_vera: SIM (da ficha; o dado", msg)
        self.assertNotIn("→ NÃO»", msg)

    def test_new_woman_gets_the_body_roll_from_the_engine(self):
        """A chance é da raça (humana 30%, as outras 50%); a resposta inteira do oráculo vai para a ficha e o log."""
        import json

        from engine import dice as dice_mod
        from engine import turns as turns_mod

        self.want()
        cases = [("npc_a", "race_humano", 6, "SIM (excepcional)"), ("npc_b", "race_humano", 33, "NÃO, mas"),
                 ("npc_c", "race_elfo", 45, "SIM"), ("npc_d", "race_elfo", 46, "SIM, mas"), ("npc_f", "race_humano", 60, "NÃO")]
        old, lines = dice_mod.default_rng, {}
        try:
            for cid, race, value, answer in cases:
                dice_mod.default_rng = lambda sides, it=iter([value]): next(it, 99)  # o 2º d100 é o do interesse
                turns_mod.new_turn(self.c, "", "")
                sheet = character(cid, race=race, birth=(425, "verao", 3), body=BODY)
                res = turns_mod.add_pieces(self.reopen(), [["op", "create", cid, json.dumps(sheet)], ["set", "intent.type", "creation.npc"]])
                lines[cid] = "\n".join(res["desire"])
                self.assertIn(answer, lines[cid])
                self.assertTrue(self.apply_pending())
                self.assertEqual(self.char(cid)["profile"]["desire_match"], answer)
        finally:
            dice_mod.default_rng = old
        # recado nº 21 do Designer: na dante, 3 de 5 NÃO saíram com o contrário do gosto; o NÃO só tira o grau do gosto
        self.assertIn("não é o contrário do gosto", lines["npc_f"])
        log = [r for r in dice_mod.read_log(self.c.root).values() if r.get("kind") == "desire"]
        self.assertEqual([r["npc"] for r in log], ["npc_a", "npc_b", "npc_c", "npc_d", "npc_f"])
        # o Mestre não troca o dado, e quem não rola não ganha o campo
        bad = character("npc_e", birth=(425, "verao", 3))
        bad["profile"]["desire_match"] = "SIM (excepcional)"
        self.assert_refused("DESIRE_ROLL_OVERRIDE", intent={"type": "creation.npc"},
                            state_changes=[create("rules", "entities/characters/npc_e.json", bad)])
        self.assert_refused("DESIRE_ROLL_OVERRIDE", intent={"type": "meta.ledger"},
                            state_changes=[op("gm", "set", "entities/characters/npc_b.json", "profile.desire_match", "SIM")])
        # a troca do autor (achado dante T000255): só no meta.retcon, com retcon:autor:<motivo> e valor da tabela
        swap = op("gm", "set", "entities/characters/npc_b.json", "profile.desire_match", "SIM", reason="retcon:autor:narrada com o gosto")
        self.assert_refused("DESIRE_ROLL_OVERRIDE", intent={"type": "meta.retcon"}, state_changes=[dict(swap, reason="retcon:mesa")])
        # DEV-20261212-SL-75 (klein T000214): a recusa diz o caminho da troca a pedido, para o Mestre não negar o /retcon
        from engine.apply import ValidationFailed, apply_turn
        tid = self.propose(intent={"type": "meta.retcon"}, state_changes=[dict(swap, reason="retcon:pedido do jogador")])
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(self.reopen(), tid)
        self.assertIn("op set profile.desire_match <valor da tabela> --reason 'retcon:autor:", str(ctx.exception))
        turns_mod.discard_turn(self.reopen(), tid)
        self.assert_refused("DESIRE_ROLL_OVERRIDE", intent={"type": "meta.ledger"}, state_changes=[swap])
        self.assert_refused("AUTHOR_OVERRIDE_VALUE", intent={"type": "meta.retcon"}, state_changes=[dict(swap, value="talvez")])
        self.play(intent={"type": "meta.retcon"}, state_changes=[swap])
        self.assertEqual(self.char("npc_b")["profile"]["desire_match"], "SIM")
        self.assertEqual(next(r for r in dice_mod.read_log(self.c.root).values() if r.get("npc") == "npc_b" and r.get("kind") == "desire")
                         ["answer"], "NÃO, mas")  # o dado fica no log
        for cid, kw in (("npc_hal", {"race": "race_halfling", "birth": (400, "verao", 3)}), ("npc_mig", {"race": "race_migurd", "birth": (380, "verao", 3)}),
                        ("npc_men", {"birth": (440, "verao", 3)}), ("npc_ivo", {"birth": (425, "verao", 3)})):
            self.add(cid, sex="m" if cid == "npc_ivo" else "f", **kw)  # Halfling, Migurd, menor, homem: sem dado
            self.assertNotIn("desire_match", self.char(cid)["profile"])

    def apply_pending(self):
        from engine.apply import apply_turn
        from engine.turns import next_turn_id

        c = self.reopen()
        return apply_turn(c, next_turn_id(c))["ok"]


if __name__ == "__main__":
    unittest.main()
