"""A NPC que quer o PC e a que não o suporta (recado nº 35 do Designer, decisões do autor de 2026-11-08):
rules/social.json#npc_interest (o dado pelo Carisma, leitura 2), #npc_stance, a trajetória com forma e o topics no uso
(policies/npc_conduct.md). Medido: 0 NPCs frias ou hostis nas duas mesas e o lance dramatica nunca com o PC."""

from __future__ import annotations

import json
import unittest

from engine import dice as dice_mod
from engine import turns as turns_mod
from engine.apply import apply_turn
from engine.turns import next_turn_id
from support import BODY, PC, SandboxCase, character, create, op

PC_FILE = f"entities/characters/{PC}.json"


class InterestTest(SandboxCase):
    def want(self, car=12, alone=True):
        self.play(intent={"type": "meta.config"}, resolution="mesa", **({"scene": {"present": [PC]}} if alone else {}), state_changes=[
            op("gm", "set", PC_FILE, "profile.desire", {"attracted_to": ["f"], "taste": "ruivas"}),
            op("gm", "set", PC_FILE, "stats.attributes.CAR", car)])

    def born(self, cid, value, **pieces):
        """A NPC nova pelo turn add, com o d100 fixo; devolve o 💞 do lote."""
        old = dice_mod.default_rng
        try:
            dice_mod.default_rng = lambda sides: value
            turns_mod.new_turn(self.reopen(), "", "")
            res = turns_mod.add_pieces(self.reopen(), [["op", "create", cid, json.dumps(character(cid, body=BODY))],
                                                       ["set", "intent.type", "creation.npc"], *pieces.get("more", [])])
        finally:
            dice_mod.default_rng = old
        return "\n".join(res["interest"])

    def apply_pending(self):
        c = self.reopen()
        return apply_turn(c, next_turn_id(c))

    def test_the_band_of_the_charisma_sets_the_chance_and_the_reading(self):
        """CAR 26: provável com fração 3 (age até 23); CAR 10: improvável (age até 6); CAR 5, sem faixa: quase impossível."""
        cases = [(26, 23, "quer"), (26, 24, "nota"), (26, 68, "segura"), (26, 95, "nem_nota"), (10, 6, "quer"), (10, 7, "nota"),
                 (30, 35, "quer"), (30, 36, "nota"),  # a faixa 30, fração 2 (decisão do autor, 2026-11-11)
                 (5, 2, "quer"), (5, 3, "nota")]
        for n, (car, value, reading) in enumerate(cases):
            self.want(car)
            line = self.born(f"npc_x{n}", value)
            self.assertIn(f"→ {reading}", line, (car, value, line))
            if reading in ("quer", "segura"):  # o dado que pede a trajetória não recusa o lote: fica pendente para o apply
                with self.assertRaises(Exception) as ctx:
                    self.apply_pending()
                self.assertIn("INTEREST_NO_TRAJECTORY", ctx.exception.report.codes())
                key = "procura" if reading == "quer" else "evita"
                turns_mod.add_pieces(self.reopen(), [["op", "create", f"agent_state/npc_x{n}", json.dumps(
                    {"npc": f"npc_x{n}", "trajectory": {key: "vem até ela pelo trabalho", "oferece": "a mesa do canto"}})]])
            self.apply_pending()
            self.assertEqual(self.char(f"npc_x{n}")["profile"]["pc_interest"], reading)
        log = [r for r in dice_mod.read_log(self.c.root).values() if r.get("kind") == "interest"]
        self.assertEqual([(r["likelihood"], r.get("exceptional_fraction")) for r in log][:2], [("provavel", 3)] * 2)
        self.assertEqual(log[-1]["likelihood"], "quase_impossivel")

    def test_the_master_never_writes_the_interest(self):
        self.want()
        bad = character("npc_e")
        bad["profile"]["pc_interest"] = "quer"
        self.assert_refused("INTEREST_ROLL_OVERRIDE", intent={"type": "creation.npc"},
                            state_changes=[create("rules", "entities/characters/npc_e.json", bad)])
        self.assert_refused("INTEREST_ROLL_OVERRIDE", intent={"type": "meta.ledger"},
                            state_changes=[op("gm", "set", "entities/characters/npc_bruno.json", "profile.pc_interest", "quer")])
        # a troca do autor no meta.retcon (achado dante T000255; rules/social.json#pc_desire.author_override)
        self.play(intent={"type": "meta.retcon"}, state_changes=[op("gm", "set", "entities/characters/npc_bruno.json", "profile.pc_interest",
                                                                    "nem_nota", reason="retcon:autor:como a mesa mostrou")])
        self.assertEqual(self.reopen().character("npc_bruno")["profile"]["pc_interest"], "nem_nota")

    def test_old_sheet_rolls_once_in_scene_with_the_pc_unless_something_is_recorded(self):
        """Bruno e Carla estão na cena com o PC: rolam no turn new, uma vez; a de romance com o PC não rola."""
        self.play(state_changes=[create("npc:npc_carla", "relationships/npc_carla.json", {"from": "npc_carla", "edges": [
            {"to": PC, "bond": 1, "attitude": "friendly", "romance": True, "history": []}]})])
        self.want(alone=False)
        old = dice_mod.default_rng
        try:
            dice_mod.default_rng = lambda sides: 40  # CAR 12: improvável 30, o 40 é NÃO → nem nota
            tid, _ = turns_mod.new_turn(self.reopen(), "olho a praça", "")
        finally:
            dice_mod.default_rng = old
        turn = self.reopen().load(f"turns/{tid}.json")
        got = {o["file"]: o["value"] for o in turn["state_changes"] if o.get("path") == "profile.pc_interest"}
        self.assertEqual(got, {"entities/characters/npc_bruno.json": "nem_nota"})
        self.assertIn("sem retcon", "\n".join(turns_mod.interest_lines(self.c, turn)))
        turns_mod.add_pieces(self.reopen(), [["set", "narrative", "Ação de teste.\n\n💞 Bruno: d100 40 → nem nota"],  # recado nº 39 I
                                             ["set", "intent.type", "explore.search"]])
        self.apply_pending()
        self.assertEqual(self.char("npc_bruno")["profile"]["pc_interest"], "nem_nota")
        tid, _ = turns_mod.new_turn(self.reopen(), "de novo", "")  # rolou: não rola de novo
        self.assertFalse([o for o in self.reopen().load(f"turns/{tid}.json")["state_changes"] if o.get("path") == "profile.pc_interest"])
        log = [r for r in dice_mod.read_log(self.c.root).values() if r.get("kind") == "interest"]
        self.assertEqual([r["npc"] for r in log], ["npc_bruno"])
        turns_mod.discard_turn(self.reopen(), tid)  # a troca do autor fica na cena seguinte (achado dante_silbern T000262)
        self.play(intent={"type": "meta.retcon"}, state_changes=[op("gm", "set", "entities/characters/npc_bruno.json", "profile.pc_interest",
                                                                    "nota", reason="retcon:autor:como a mesa mostrou")])
        tid, _ = turns_mod.new_turn(self.reopen(), "de novo", "")
        self.assertFalse([o for o in self.reopen().load(f"turns/{tid}.json")["state_changes"] if o.get("path") == "profile.pc_interest"])

    def test_the_bond_that_rises_rolls_again_and_the_reading_never_drops(self):
        """Decisões do autor (2026-11-11): a ficha antiga de vínculo 2 rola (na dante, 11 adultas nunca rolavam); o vínculo que
        passa do último dado rola de novo até o quer; o dado menor deixa a leitura de antes («não descer sem motivo»)."""
        self.play(state_changes=[create("npc:npc_carla", "relationships/npc_carla.json", {"from": "npc_carla", "edges": [
            {"to": PC, "bond": 1, "attitude": "friendly", "romance": True, "history": []}]})])
        self.want(alone=False)

        def bond(n):  # o vínculo que as cenas construíram (preparação: o turno de vínculo tem os testes dele)
            c = self.reopen()
            rel = c.load_copy("relationships/npc_bruno.json")
            next(e for e in rel["edges"] if e["to"] == PC)["bond"] = n
            c.write_now("relationships/npc_bruno.json", rel)

        bond(2)

        def scene(value):  # CAR 12: improvável 30; 20 é SIM → nota, 40 e 90 são NÃO → nem nota
            old = dice_mod.default_rng
            try:
                dice_mod.default_rng = lambda sides: value
                tid, _ = turns_mod.new_turn(self.reopen(), "olho a praça", "")
            finally:
                dice_mod.default_rng = old
            turn = self.reopen().load(f"turns/{tid}.json")
            lines = turns_mod.interest_lines(self.reopen(), turn)
            turns_mod.add_pieces(self.reopen(), [["set", "narrative", "\n".join(["Ação de teste.", *lines])],
                                                 ["set", "intent.type", "explore.search"]])
            self.apply_pending()
            return [o["value"] for o in turn["state_changes"] if o.get("path") == "profile.pc_interest"], "\n".join(lines)

        self.assertEqual(scene(40)[0], ["nem_nota"])  # vínculo 2 já rola
        self.assertEqual(scene(20)[0], [])  # o vínculo não subiu: não rola de novo
        bond(3)
        got, line = scene(20)
        self.assertEqual(got, ["nota"])
        self.assertIn("o vínculo subiu a 3, rola de novo (era nem_nota)", line)
        bond(4)
        got, line = scene(90)
        self.assertEqual(got, ["nota"])  # o dado deu nem nota: a leitura fica, e o 💞 mostra o dado
        self.assertIn("(o dado deu nem_nota; o interesse não desce)", line)
        self.assertEqual(self.char("npc_bruno")["profile"]["pc_interest"], "nota")

    def test_the_attitude_that_rises_rolls_again_even_off_scene(self):
        """rules/social.json#attitude_review (leva 149): a atitude que sobe numa revisão rola o interesse de novo, também da que
        está fora da cena (a Cassandra da don_asura, pelo recado), e a leitura nunca desce."""
        self.play(state_changes=[create("npc:npc_carla", "relationships/npc_carla.json", {"from": "npc_carla", "edges": [
            {"to": PC, "bond": 1, "attitude": "friendly", "romance": True, "history": []}]})])
        self.want(alone=False)
        c = self.reopen()
        rel = c.load_copy("relationships/npc_bruno.json")
        next(e for e in rel["edges"] if e["to"] == PC)["bond"] = 2  # preparação: a ficha antiga que já rola
        c.write_now("relationships/npc_bruno.json", rel)

        def scene(value, present=None):
            old = dice_mod.default_rng
            try:
                dice_mod.default_rng = lambda sides: value
                if present is not None:
                    c = self.reopen()
                    sc = c.load_copy("scene.json")
                    sc["present"] = present
                    c.write_now("scene.json", sc)
                tid, _ = turns_mod.new_turn(self.reopen(), "olho a praça", "")
            finally:
                dice_mod.default_rng = old
            turn = self.reopen().load(f"turns/{tid}.json")
            lines = turns_mod.interest_lines(self.reopen(), turn)
            turns_mod.add_pieces(self.reopen(), [["set", "narrative", "\n".join(["Ação de teste.", *lines])],
                                                 ["set", "intent.type", "explore.search"]])
            self.apply_pending()
            return [o["value"] for o in turn["state_changes"] if o.get("path") == "profile.pc_interest"], "\n".join(lines)

        self.assertEqual(scene(40)[0], ["nem_nota"])
        self.assertEqual(scene(20, present=[PC])[0], [])  # fora da cena e sem subir: não rola
        c = self.reopen()
        rel = c.load_copy("relationships/npc_bruno.json")
        edge = next(e for e in rel["edges"] if e["to"] == PC)
        edge["attitude"] = "friendly"  # preparação: a revisão que subiu (o turno dela tem os testes dele)
        edge["history"].append({"turn": next_turn_id(c), "change": 0, "from": "neutral", "attitude": "friendly", "why": "x"})
        c.write_now("relationships/npc_bruno.json", rel)
        got, line = scene(20, present=[PC])
        self.assertEqual(got, ["nota"])
        self.assertIn("a atitude subiu, rola de novo (era nem_nota)", line)
        self.assertEqual(scene(20, present=[PC])[0], [])  # o dado novo já viu a subida

    def test_who_wants_the_pc_may_seek_him_without_a_bond(self):
        from engine.world import initiative_due, initiative_moves

        self.want(26)
        self.born("npc_lia", 5, more=[["op", "create", "agent_state/npc_lia", json.dumps(
            {"npc": "npc_lia", "trajectory": {"procura": "cruzar com ele na fonte", "evita": "dizer", "oferece": "pão quente"}})]])
        self.apply_pending()
        c = self.reopen()
        self.assertIn("procura_pc", [m for m, _ in initiative_moves(c, "npc_lia")])
        self.assertIn("npc_lia", [n for n, _ in initiative_due(c, c.today() + 5, 0)])

    def test_the_exceptional_of_the_common_oracle_is_obsession(self):
        """Decisão do autor (2026-11-12, pop-up, leva 148): obcecada é o 'quer' na fatia do excepcional comum do oráculo
        (d100 ≤ chance/checks.json#oracle.exceptional_fraction); a fatia a mais do CAR alto fica 'quer'. A obcecada procura
        o PC em toda iniciativa. Medido: CAR 30+ dá 35% de 'quer' (10 de 24 nas mesas); na fatia comum, 7 de 10."""
        from engine.oracle import obsessed
        from engine.world import initiative_move

        self.want(26)  # provável 70%, fração 3: 'quer' até 23; o excepcional comum, até 14
        for cid, value in (("npc_lia", 14), ("npc_ana", 15)):
            line = self.born(cid, value, more=[["op", "create", f"agent_state/{cid}", json.dumps(
                {"npc": cid, "trajectory": {"procura": "cruzar com ele na fonte", "evita": "dizer", "oferece": "pão quente"}})]])
            self.assertIn("→ quer", line)
            self.assertEqual("obcecada" in line, cid == "npc_lia", line)
            self.apply_pending()
        c = self.reopen()
        self.assertEqual((obsessed(c, "npc_lia"), obsessed(c, "npc_ana")), (True, False))
        picks = {npc: set() for npc in ("npc_lia", "npc_ana")}
        for day in range(1, 30):  # o sorteio é pelo md5 do dia: a obcecada não sorteia
            for npc in picks:
                self.play(state_changes=[op("gm", "set", f"agent_state/{npc}.json", "next_initiative", {"day": day})])
                picks[npc].add(initiative_move(self.reopen(), npc)[0])
        self.assertEqual(picks["npc_lia"], {"procura_pc"})
        self.assertGreater(len(picks["npc_ana"]), 1)
        self.play(intent={"type": "meta.retcon"}, state_changes=[op("gm", "set", "entities/characters/npc_lia.json", "profile.pc_interest",
                                                                    "nota", reason="retcon:autor:como a mesa mostrou")])
        self.assertFalse(obsessed(self.reopen(), "npc_lia"))  # a troca do autor vence o dado


    def test_the_draw_says_which_trait_of_the_pc_she_wants(self):
        """DEV-20261130-SL-03 (decisão do autor, 2026-11-30, leva 246): o porquê sai de profile.desire.draws pelo dado no quer e
        no segura (1dN no dice/log, no 💞 e no 🫂); a obcecada fica nele inteiro; o nota não sorteia; o traço fica no dado seguinte."""
        self.want(26)  # provável 70%, fração 3: obsessão até 14, quer até 23, segura no 68 (SIM, mas)
        self.play(intent={"type": "meta.config"}, state_changes=[
            op("gm", "set", PC_FILE, "profile.desire.draws", ["estrangeiro", "mais novo", "a pele"])])
        traj = lambda cid: ["op", "create", f"agent_state/{cid}", json.dumps(
            {"npc": cid, "trajectory": {"procura": "o sotaque dele", "evita": "o pai", "oferece": "chá"}})]
        lines = {}
        for cid, value in (("npc_qa", 20), ("npc_ob", 14), ("npc_no", 30), ("npc_se", 68)):
            lines[cid] = self.born(cid, value, more=[traj(cid)])
            self.apply_pending()
        log = {r["npc"]: r for r in dice_mod.read_log(self.reopen().root).values() if r.get("kind") == "interest"}
        self.assertEqual(log["npc_qa"]["draw"], ["estrangeiro", "mais novo", "a pele"][(20 - 1) % 3])
        self.assertIn(f"o porquê: {log['npc_qa']['draw']} (1d3 → 2)", lines["npc_qa"])
        self.assertIn("o porquê: ", lines["npc_se"])
        self.assertNotIn("draw", log["npc_ob"])  # a obcecada: nele inteiro, entrega maior
        self.assertIn("nele inteiro", lines["npc_ob"])
        self.assertNotIn("draw", log["npc_no"])
        self.assertNotIn("o porquê", lines["npc_no"])
        from engine.memory import npc_lines
        hug = "\n".join(npc_lines(self.reopen(), ["npc_qa", "npc_ob", PC]))
        self.assertIn(f"quer o PC, pelo traço: {log['npc_qa']['draw']}", hug)
        self.assertNotIn("obcecada, pelo traço", hug)
        self.assert_refused("SCHEMA", intent={"type": "meta.config"},
                            state_changes=[op("gm", "set", PC_FILE, "profile.desire.draws", "estrangeiro")])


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
    #npc_temperament.shows (o 🫂) e #npc_initiative.moves_if_wants_pc (a procura)."""

    def setUp(self) -> None:
        super().setUp()
        c = self.reopen()
        pc = c.character(PC)
        pc["profile"]["desire"] = {"attracted_to": ["m", "f"], "taste": "ruivas"}
        c.write_now(PC_FILE, pc)
        b = c.character("npc_bruno")
        b["profile"].update(pc_interest="quer", temperament="libido_alta", guard="nenhuma", topics=["o moinho", "a colheita"])
        b["profile"].pop("desire_line", None)
        c.write_now("entities/characters/npc_bruno.json", b)
        c.write_now("agent_state/npc_bruno.json", dict(c.load("agent_state/npc_bruno.json", {"npc": "npc_bruno"}),
                                                       trajectory={"procura": "o PC no celeiro", "evita": "a mãe", "oferece": "o feno"}))
        c.write_now("scene.json", dict(c.load("scene.json"), present=[PC, "npc_bruno"]))

    def warns(self, motive=None) -> list[str]:
        d = {"npc": "npc_bruno", "decision": "conversa", "uses_knowledge": [], "perceived": [], **({"motive": motive} if motive else {})}
        return [w["code"] for w in self.play(npc_decisions=[d])["warnings"]]

    def guard(self, g):
        c = self.reopen()
        b = c.character("npc_bruno")
        b["profile"]["guard"] = g
        c.write_now("entities/characters/npc_bruno.json", b)

    def test_the_third_decision_without_desire_warns_and_the_desire_motive_resets(self):
        self.guard("timida")  # a guarda que segura: a 3ª decisão (desire_unshown_after)
        self.assertNotIn("DESIRE_UNSHOWN", self.warns())
        self.assertNotIn("DESIRE_UNSHOWN", self.warns())
        self.assertIn("DESIRE_UNSHOWN", self.warns())
        self.assertNotIn("DESIRE_UNSHOWN", self.warns(["desejo"]))
        self.assertNotIn("DESIRE_UNSHOWN", self.warns())
        c = self.reopen()  # quem só nota o PC não é cobrado
        b = c.character("npc_bruno")
        b["profile"]["pc_interest"] = "nota"
        c.write_now("entities/characters/npc_bruno.json", b)
        self.assertEqual([self.warns().count("DESIRE_UNSHOWN") for _ in range(3)], [0, 0, 0])

    def test_without_guard_the_first_decision_without_desire_warns(self):
        """Leva 136 (decisão do autor, 2026-11-11): a Mila da don_asura, guarda nenhuma, 10 de 11 decisões de reação."""
        self.assertEqual([self.warns().count("DESIRE_UNSHOWN") for _ in range(2)], [1, 1])
        self.assertNotIn("DESIRE_UNSHOWN", self.warns(["desejo"]))

    def test_only_with_the_pc_and_two_fetish_kinds_from_the_author(self):
        """Leva 136: «como a ficha coloca que isso é só com o PC?» (profile.desire_only_pc) e o tipo do autor em lista."""
        from engine.memory import npc_lines

        rel = "entities/characters/npc_bruno.json"
        self.play(intent={"type": "meta.retcon"}, state_changes=[
            op("gm", "set", rel, "profile.temperament", "fetiche", reason="retcon:autor:como a mesa mostrou"),
            op("gm", "set", rel, "profile.fetish_kind", ["cheiro", "obediencia"], reason="retcon:autor:pela ficha"),
            op("gm", "set", rel, "profile.desire_only_pc", True)])
        self.assert_refused("AUTHOR_OVERRIDE_VALUE", intent={"type": "meta.retcon"}, state_changes=[
            op("gm", "set", rel, "profile.fetish_kind", ["cheiro", "nó do avental"], reason="retcon:autor:x")])
        self.assert_refused("SCHEMA", intent={"type": "meta.ledger"}, state_changes=[op("gm", "set", rel, "profile.desire_only_pc", "sim")])
        block = "\n".join(npc_lines(self.reopen(), [PC, "npc_bruno"]))
        fetishes = self.u.rules("social")["npc_temperament"]["fetishes"]
        for part in (fetishes["cheiro"], fetishes["obediencia"], "só com ela, o PC: com os outros, a postura de sempre"):  # a Ana: o PC no gênero da ficha
            self.assertIn(part, block)

    def test_the_card_says_what_the_desire_does_not_only_the_label(self):
        from engine.memory import npc_lines

        c = self.reopen()
        block = "\n".join(npc_lines(c, [PC, "npc_bruno"]))
        self.assertIn("💗 o desejo", block)
        self.assertIn("--motive desejo", block)
        self.assertIn("age primeiro, sem esperar o PC", block)  # sem guarda: direção, em linha própria (leva 136)
        self.assertIn("o pretexto e o medo saem do que existe", block)  # achado DON-20261117-02: nada de porta que não tranca
        shows = c.universe.rules("social")["npc_temperament"]["shows"]["libido_alta"]
        self.assertIn(shows, block)  # sem a linha dela, o que o temperamento faz e o pedido de gravá-la
        self.assertIn("grave profile.desire_line", block)
        b = c.character("npc_bruno")
        b["profile"]["desire_line"] = "chama o PC para o celeiro e diz por quê"
        c.write_now("entities/characters/npc_bruno.json", b)
        block = "\n".join(npc_lines(self.reopen(), [PC, "npc_bruno"]))
        self.assertIn("chama o PC para o celeiro", block)
        self.assertNotIn(shows, block)

    def test_the_players_terms_lower_the_desire_line(self):
        """Leva 269 (DEV-20261202-SL-28, autor 02/12): o pc_terms do laço é o limite que o jogador disse. Casual: o 💗 segue
        sem 'age primeiro' e sem o DESIRE_UNSHOWN; nao: o 💗 cala. O romance:false não muda nada (a don segue igual)."""
        from engine.memory import npc_lines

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
        self.assertNotIn("💗", terms("nao"))

    def test_desire_is_a_motive_and_weights_the_seek(self):
        from engine.world import motive_refs, move_weights

        c = self.reopen()
        self.assertIn("desejo", motive_refs(c, "npc_bruno"))
        self.assertEqual(move_weights(c, "npc_bruno")["procura_pc"], 3)
        b = c.character("npc_bruno")
        b["profile"]["pc_interest"] = "nem_nota"
        c.write_now("entities/characters/npc_bruno.json", b)
        c = self.reopen()
        self.assertNotIn("desejo", motive_refs(c, "npc_bruno"))
        self.assertEqual(move_weights(c, "npc_bruno")["procura_pc"], 1)


if __name__ == "__main__":
    unittest.main()
