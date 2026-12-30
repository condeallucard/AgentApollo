"""Persistência, save/load, reinício e atomicidade.

Regras: "o estado persistente é a fonte da verdade" (AGENTS.md §4);
apply tudo-ou-nada com revisão-base (docs/architecture.md §5, §15);
sessão só abre/fecha por declaração (narutorpg 49-3).
"""

from __future__ import annotations

import json
import os
import re
import unittest
import unittest.mock
from pathlib import Path

from support import CID, PC, SandboxCase, op, snapshot

from engine import memory
from engine import turns as turns_mod
from engine.apply import ValidationFailed, apply_turn
from engine.campaign import Campaign
from engine.errors import EngineError
from engine.jsonio import dump_json
from engine.validate import validate_campaign

PCF = f"entities/characters/{PC}.json"


class SaveLoadTest(SandboxCase):
    def test_state_survives_restart(self):
        self.play(state_changes=[op("rules", "inc", PCF, "money.copper", -250),
                                 op("rules", "inc", PCF, "stats.hp.current", -3)],
                  memory={"episodic": "Ana paga a multa e leva um soco"})
        c = self.reopen()  # "fechar e reabrir o terminal"
        pc = c.character(PC)
        self.assertEqual(pc["money"]["copper"], 750)
        self.assertEqual(pc["stats"]["hp"]["current"], 9)
        self.assertEqual(c.meta["revision"], 2)
        self.assertIn("Ana paga a multa", c.load_text("memory/episodic/S0001.md"))
        self.assertTrue(validate_campaign(c).ok)

    def test_recap_is_built_from_disk(self):
        self.play(state_changes=[op("rules", "inc", PCF, "money.copper", 5)],
                  menu={"options": ["um", "dois", "três", "quatro", "cinco"], "free": "6. Outra ação (descreva)"})
        data = memory.recap(self.reopen())
        self.assertEqual(data["pc"]["money_copper"], 1005)
        self.assertEqual(data["scene"]["pending_menu"]["options"], ["um", "dois", "três", "quatro", "cinco"])
        text = memory.recap_text(data)
        self.assertIn("MENU EM ABERTO", text)
        self.assertIn("1. um", text)

    def test_the_author_profile_comes_with_every_table(self):
        """Leva 137 (o autor: «toda campanha eu tenho de ensinar o Mestre de novo»): agents/author_profile.json volta no
        recap de toda mesa, com a fonte do dado de cada diretriz."""
        text = memory.recap_text(memory.recap(self.reopen()))
        self.assertIn("🎯 Como o autor joga, em toda mesa", text)
        self.assertIn("3ª pessoa próxima do PC, sempre no presente", text)
        self.assertIn("(de: profile.build, profile.body, profile.chest)", text)
        self.assertIn("   My name is LO, a male", text)  # o "sobre mim" como o autor escreveu, no topo (2026-11-23)

    def test_only_a_narrated_turn_consumes_the_pending_menu(self):
        """Achado klein_caelwyn T000046: um ajuste 'meta' (relógio, fichas, sem narrativa) apagou o menu servido em
        T000045 e foi preciso outro turno para devolvê-lo. Só o turno que mostra algo ao jogador consome o menu."""
        menu = {"options": ["um", "dois", "três", "quatro", "cinco"], "free": "6. Outra ação (descreva)"}
        self.play(menu=menu, narrative="A chuva aperta.\n\n1. um\n2. dois\n3. três\n4. quatro\n5. cinco\n6. Outra ação (descreva)")
        self.play(intent={"type": "meta.ledger"}, menu=None)  # ajuste sem narrativa
        self.assertEqual(self.reopen().load("scene.json")["pending_menu"]["options"], menu["options"])
        self.play(menu=None, narrative="Klein sai na chuva.")
        self.assertIsNone(self.reopen().load("scene.json")["pending_menu"])

    def test_narrated_meta_turn_keeps_the_scene(self):
        """Achado dante_silbern T000207: um turno meta com nota OOC na narrativa (só memory.amend, menu null) apagou o menu
        do T000206 e pôs o OOC em last_image. Turno de mesa não é cena: o menu e a última imagem ficam."""
        menu = {"options": ["um", "dois", "três", "quatro", "cinco"], "free": "6. Outra ação (descreva)"}
        self.play(menu=menu, narrative="A chuva aperta na ponte.\n\n1. um\n2. dois\n3. três\n4. quatro\n5. cinco\n6. Outra ação (descreva)")
        self.play(intent={"type": "meta.config"}, menu=None, narrative="OOC: tags gravadas nas memórias.")
        scene = self.reopen().load("scene.json")
        self.assertEqual(scene["pending_menu"]["options"], menu["options"])
        self.assertEqual(scene["last_image"], "A chuva aperta na ponte.")

    def test_world_review_keeps_the_menu(self):
        """Achado don_asura DON-20261119-01 (T000250–T000252): o pente fino (world.revisao, sem menu) zerou o menu do T000250, e
        o --option 1 do jogador foi recusado. A revisão não é cena: o menu, a imagem e a lembrança ficam (docs/state_format.md)."""
        menu = {"options": ["um", "dois", "três", "quatro", "cinco"], "free": "6. Outra ação (descreva)"}
        self.play(menu=menu, narrative="A chuva aperta na ponte.\n\n1. um\n2. dois\n3. três\n4. quatro\n5. cinco\n6. Outra ação (descreva)")
        self.play(intent={"type": "world.revisao", "summary": "pente fino"}, menu=None,
                  narrative="Pente fino do mundo na virada do dia: o resto fica como está.")
        scene = self.reopen().load("scene.json")
        self.assertEqual(scene["pending_menu"]["options"], menu["options"])
        self.assertEqual(scene["last_image"], "A chuva aperta na ponte.")

    def test_json_is_written_canonically(self):
        """Arquivos de estado são JSON legível e estável (indent 2, UTF-8 sem escapes)."""
        c = self.reopen()
        for rel in ("campaign.json", PCF, "world/clock.json", "scene.json"):
            raw = c.path(rel).read_text(encoding="utf-8")
            self.assertEqual(raw, dump_json(json.loads(raw)), rel)
        self.assertIn("aparência de pc_ana", c.path(PCF).read_text(encoding="utf-8"))


class SceneRecentTest(SandboxCase):
    """scene.json é a memória imediata da cena: turno de mesa (relevant: false) não entra em 'recent' nem apaga o menu."""

    def test_table_turn_does_not_leak_into_the_scene(self):
        self.play(intent={"summary": "Ana olha o poço"}, memory={"episodic": "Ana olha o poço", "persistent": [], "resolve_persistent": [], "chronicle": None},
                  menu={"options": ["a", "b", "c", "d", "e"], "free": "6. Outra ação (descreva)"})
        self.play(relevant=False, player_input="", intent={"type": "meta.retcon", "summary": "correção de ficha"}, menu=None)
        scene = self.load("scene.json")
        self.assertEqual(scene["recent"][-1], "Ana olha o poço")
        self.assertIsNotNone(scene["pending_menu"])


class PendingTurnTest(SandboxCase):
    """Um turno proposto pertence a UMA ação: rolagens de duas ações nunca se misturam (AGENTS §8)."""

    def test_new_turn_for_another_action_is_refused(self):
        from engine import turns as turns_mod
        from engine.errors import EngineError

        tid, existed = turns_mod.new_turn(self.c, "ataco o lobo", "combat.attack")
        self.assertFalse(existed)
        self.assertEqual(turns_mod.new_turn(self.reopen(), "ataco o lobo", "combat.attack"), (tid, True))  # retomada
        with self.assertRaises(EngineError) as ctx:
            turns_mod.new_turn(self.reopen(), "compro pão", "trade.buy")
        self.assertEqual(ctx.exception.code, "PENDING_TURN")


class AtomicityTest(SandboxCase):
    def test_refused_turn_writes_nothing(self):
        # primeira operação válida, segunda inválida: nenhuma das duas pode chegar ao disco
        self.assert_refused("PATH_NOT_FOUND", state_changes=[
            op("rules", "inc", PCF, "money.copper", -100),
            op("rules", "inc", PCF, "stats.nao_existe", 1)])
        self.assertEqual(self.char()["money"]["copper"], 1000)

    def test_post_state_invariant_rolls_back_everything(self):
        codes = self.assert_refused("POST_STATE_INVALID", state_changes=[
            op("rules", "append", PCF, "titles", "Herói", reason="concedido:npc_bruno"),
            op("rules", "inc", PCF, "money.copper", -5000)])
        self.assertIn("MONEY_NEGATIVE", codes)
        self.assertEqual(self.char()["titles"], [])

    def test_failed_apply_discards_staging_on_same_instance(self):
        tid = self.propose(state_changes=[op("rules", "inc", PCF, "money.copper", -5000)])
        with self.assertRaises(ValidationFailed):
            apply_turn(self.c, tid)
        self.assertEqual(self.c.staged_files(), [])
        self.assertEqual(self.c.character(PC)["money"]["copper"], 1000)

    def test_commit_cut_in_the_middle_finishes_on_reopen(self):
        """Leva 111: o commit trocava arquivo por arquivo; o OneDrive que segura um arquivo no meio deixava o ledger e o
        turno novos com o campaign.json velho (revisão e contadores). Agora o conjunto vai antes ao .commit.json e a
        próxima abertura termina a gravação."""
        import engine.campaign as camp_mod

        real, calls = camp_mod.write_atomic, []

        def flaky(path, text):
            calls.append(path.name)
            if len(calls) == 3:  # o 1º é o journal; cai no 2º arquivo do turno
                raise PermissionError(13, "arquivo em uso", str(path))
            real(path, text)

        tid = self.propose(state_changes=[op("rules", "inc", PCF, "money.copper", 10)],
                           events=[{"type": "social", "summary": "Ana paga a conta", "importance": 3, "actors": [PC]}])
        with unittest.mock.patch.object(camp_mod, "write_atomic", flaky), self.assertRaises(EngineError) as ctx:
            apply_turn(self.c, tid)
        self.assertEqual(ctx.exception.code, "COMMIT_INTERRUPTED")
        c = self.reopen()
        self.assertFalse((c.root / camp_mod.JOURNAL).exists())
        self.assertEqual((c.meta["revision"], c.character(PC)["money"]["copper"]), (2, 1010))
        self.assertEqual(c.load(f"turns/{tid}.json")["status"], "applied")
        self.assertIn("Ana paga a conta", json.dumps(c.load(c.listdir("events")[-1]), ensure_ascii=False))
        self.assertTrue(validate_campaign(c).ok)

    def test_held_file_is_retried(self):
        """O destino seguro por instantes (sincronizador, antivírus) não derruba a gravação: o rename tenta de novo."""
        import os

        import engine.jsonio as jio

        real, fails = os.replace, [2]

        def held(a, b):
            if fails[0]:
                fails[0] -= 1
                raise PermissionError(13, "arquivo em uso")
            real(a, b)

        with unittest.mock.patch.object(jio.os, "replace", held), unittest.mock.patch.object(jio.time, "sleep"):
            jio.write_atomic(self.c.root / "x.json", "{}\n")
        self.assertEqual((self.c.root / "x.json").read_text(encoding="utf-8"), "{}\n")

    def test_reapply_is_idempotent(self):
        tid = self.propose(state_changes=[op("rules", "inc", PCF, "money.copper", 10)])
        first = apply_turn(self.c, tid)
        before = snapshot(self.c.root)
        second = apply_turn(self.reopen(), tid)
        self.assertFalse(first["already_applied"])
        self.assertTrue(second["already_applied"])
        self.assertEqual(before, snapshot(self.c.root))
        self.assertEqual(self.char()["money"]["copper"], 1010)

    def test_stale_revision_is_refused(self):
        tid = self.propose(state_changes=[op("rules", "inc", PCF, "money.copper", 10)])
        rel = f"turns/{tid}.json"
        turn = self.c.load_copy(rel)
        turn["base_revision"] = 0  # escrito antes do turno de setup
        self.c.write_now(rel, turn)
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(self.c, tid)
        self.assertIn("STALE_REVISION", ctx.exception.report.codes())

    def test_turn_id_must_be_next_in_sequence(self):
        tid = self.propose()
        rel = f"turns/{tid}.json"
        turn = self.c.load_copy(rel)
        turn["turn"] = "T000009"
        self.c.write_now("turns/T000009.json", turn)
        self.c.remove_now(rel)
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(self.c, "T000009")
        self.assertIn("TURN_ID", ctx.exception.report.codes())

    def test_discard_keeps_state_and_advances_counter(self):
        tid = self.propose(state_changes=[op("rules", "inc", PCF, "money.copper", 10)])
        turns_mod.discard_turn(self.c, tid)
        c = self.reopen()
        self.assertEqual(c.load(f"turns/{tid}.json")["status"], "discarded")
        self.assertEqual(c.character(PC)["money"]["copper"], 1000)
        self.assertNotEqual(turns_mod.next_turn_id(c), tid)
        with self.assertRaises(EngineError):
            apply_turn(c, tid)


class TurnSealTest(SandboxCase):
    """Um segundo agente reescreveu por script um turno já
    aplicado e nada acusou. O apply sela o registro (hash do conteúdo); o validate e o apply idempotente conferem
    (eventos aplicados nunca são editados, AGENTS.md §4; correção só por /retcon). Decisão do autor: selo no
    registro, sem trava por campanha, selo só daqui em diante."""

    def edit(self, tid: str, **fields) -> None:
        rel = f"turns/{tid}.json"
        turn = self.c.load_copy(rel)
        turn.update(fields)
        self.c.write_now(rel, turn)

    def codes(self) -> list[str]:
        return validate_campaign(self.reopen()).codes()

    def test_edited_applied_turn_is_caught(self):
        tid = self.play(narrative="A vila acorda.")["turn"]
        self.assertNotIn("TURN_TAMPERED", self.codes())
        self.edit(tid, narrative="A vila dorme.")
        self.assertIn("TURN_TAMPERED", self.codes())
        with self.assertRaises(EngineError) as ctx:  # o apply idempotente não diz "já aplicado" sobre registro alterado
            apply_turn(self.reopen(), tid)
        self.assertEqual(ctx.exception.code, "TURN_TAMPERED")

    def test_applied_turn_replaced_or_removed_is_caught(self):
        tid = self.play()["turn"]
        blank = turns_mod.blank_turn(self.c, "outra ação")
        blank["turn"] = tid  # o caso medido: registro novo, proposto, por cima do aplicado
        self.c.write_now(f"turns/{tid}.json", blank)
        self.assertIn("TURN_TAMPERED", self.codes())
        self.c.remove_now(f"turns/{tid}.json")
        self.assertIn("TURN_TAMPERED", self.codes())

    def test_turns_applied_before_the_seal_stay_valid(self):
        """Campanha de antes do selo (a klein_caelwyn, 202 turnos): registro sem seal e campaign.json sem sealed_from."""
        self.edit("T000001", seal=None)
        meta = self.c.load_copy("campaign.json")
        meta.pop("sealed_from")
        self.c.write_now("campaign.json", meta)
        self.assertNotIn("TURN_TAMPERED", self.codes())
        tid = self.play()["turn"]
        self.assertEqual(self.load("campaign.json")["sealed_from"], tid)
        self.assertNotIn("TURN_TAMPERED", self.codes())
        self.edit(tid, narrative="outra")
        self.assertIn("TURN_TAMPERED", self.codes())

    def test_turn_applied_by_hand_has_no_seal_to_check(self):
        """Sem Python o GM aplica à mão e marca applied: manual (gm/turn.md §4): não há selo, e isso não é sobrescrita."""
        tid = self.propose()
        turn = self.c.load_copy(f"turns/{tid}.json")
        turn.update(status="applied", applied="manual")
        self.c.write_now(f"turns/{tid}.json", turn)
        meta = self.c.load_copy("campaign.json")
        meta["revision"] += 1
        meta["counters"]["turn"] += 1
        self.c.write_now("campaign.json", meta)
        self.assertNotIn("TURN_TAMPERED", self.codes())

    def test_reseal_needs_a_reason_and_leaves_a_trail(self):
        tid = self.play()["turn"]
        self.edit(tid, narrative="reconstruída a partir do estado")
        with self.assertRaises(EngineError) as ctx:
            turns_mod.reseal_turn(self.reopen(), tid, "")
        self.assertEqual(ctx.exception.code, "BAD_ARGS")
        turns_mod.reseal_turn(self.reopen(), tid, "/retcon aprovado: registro reconstruído")
        self.assertNotIn("TURN_TAMPERED", self.codes())
        self.assertEqual(self.load(f"turns/{tid}.json")["resealed"][0]["reason"], "/retcon aprovado: registro reconstruído")


class StateSealTest(SandboxCase):
    """Leva 133 (AGENTS.md §4, "nenhuma mudança só narrada"): medido em 2026-11-11, o Mestre gravou estado por fora do engine
    em 24 de 57 sessões de jogo do Claude e 19 de 46 do Codex (a ficha da Frida, o gancho do fio), e só o turno tinha selo.
    O apply sela cada arquivo de estado que grava; o turn new recusa o editado por fora (STATE_EDITED_OUTSIDE); o fix é a
    correção do OOC num comando, e o --adopt aceita a edição do autor com o porquê no turno."""

    BRUNO = "entities/characters/npc_bruno.json"

    def cli(self, *argv) -> tuple[int, dict]:
        import contextlib
        import io

        from engine import cli

        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            code = cli.main([*argv, "--json"])
        return code, json.loads(out.getvalue() or "{}")

    def hand_edit(self) -> None:
        sheet = self.c.load_copy(self.BRUNO)
        sheet["profile"]["outfit"] = "camisa trocada à mão"
        self.c.write_now(self.BRUNO, sheet)

    def test_hand_edit_blocks_turn_new_until_fixed_or_adopted(self):
        self.play(state_changes=[op("gm", "set", self.BRUNO, "profile.outfit", "camisa de linho")])
        root = str(self.reopen().root)
        self.assertEqual(self.cli("turn", "new", root, "--input", "olho", "--type", "explore.search")[0], 0)
        turns_mod.discard_turn(self.reopen(), turns_mod.next_turn_id(self.c))
        self.hand_edit()
        code, env = self.cli("turn", "new", root, "--input", "olho", "--type", "explore.search")
        self.assertEqual(code, 1)
        self.assertIn("STATE_EDITED_OUTSIDE", json.dumps(env, ensure_ascii=False))
        self.assertIn("npc_bruno.json", json.dumps(env, ensure_ascii=False))
        code, env = self.cli("fix", root, "--ooc", "outra coisa", "set", "npc_bruno", "profile.voice", '"rouca"')
        self.assertEqual(code, 1)  # o fix não lava a edição de fora
        self.assertIn("STATE_EDITED_OUTSIDE", json.dumps(env, ensure_ascii=False))
        code, env = self.cli("fix", root, "--ooc", "o autor trocou a camisa", "--adopt", self.BRUNO)
        self.assertEqual((code, env["ok"]), (0, True), env)
        self.assertEqual(self.cli("turn", "new", root, "--input", "olho", "--type", "explore.search")[0], 0)
        tid = env["data"]["turn"]
        self.assertIn(self.BRUNO, self.reopen().load(f"turns/{tid}.json")["adopt"])

    def test_fix_applies_the_ooc_correction_in_one_command_or_nothing(self):
        root = str(self.reopen().root)
        code, env = self.cli("fix", root, "--ooc", "a camisa dele é azul", "set", "npc_bruno", "profile.outfit", '"camisa azul"')
        self.assertEqual((code, env["ok"]), (0, True), env)
        c = self.reopen()
        self.assertEqual(c.character("npc_bruno")["profile"]["outfit"], "camisa azul")
        turn = c.load(f"turns/{env['data']['turn']}.json")
        self.assertEqual((turn["status"], turn["intent"]["type"], turn["player_input"]),
                         ("applied", "meta.config", "OOC: a camisa dele é azul"))
        before = snapshot(c.root / "entities")
        code, env = self.cli("fix", root, "--ooc", "x", "set", "npc_ninguem", "profile.outfit", '"y"')
        self.assertEqual(code, 1)
        self.assertEqual(before, snapshot(self.reopen().root / "entities"))
        self.assertNotIn(turns_mod.next_turn_id(self.reopen()), [r.split("/")[-1][:-5] for r in self.reopen().listdir("turns")
                                                                   if self.reopen().load(r).get("status") == "proposed"])

    def test_ooc_writes_the_finding_and_the_line_for_the_player(self):
        from engine.paths import repo_root

        path = repo_root() / "dev" / "achados.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("# Achados\n\n## Abertos\n", encoding="utf-8")
        code, env = self.cli("ooc", str(self.reopen().root), "não há comando para o mapa político", "--expected", "um comando")
        self.assertEqual(code, 0, env)
        text = path.read_text(encoding="utf-8")
        self.assertIn("não há comando para o mapa político · esperado: um comando **[DEV]**", text)
        self.assertTrue(env["data"]["ooc"].startswith("OOC: "))


class SessionTest(SandboxCase):
    SUMMARY ="\n".join(f"{s}\n- algo\n" for s in memory.SUMMARY_SECTIONS)

    def test_session_review_lists_bonds_and_fame_left_unreviewed(self):
        """Revisão do autor (2026-10-07; klein_caelwyn): em 104 turnos o vínculo mudou 7 vezes, todas até T019, e o renome foi
        gravado uma vez (T027). No fim da sessão o engine lista, sem decidir: NPC com cena e vínculo parado; feito ou rumor do PC
        sem mudança de fama (SM §32, §28). O DM decide sobe, fica ou desce."""
        rel = "relationships/npc_bruno.json"
        self.play(npc_decisions=[{"npc": "npc_bruno", "decision": "acompanha Ana até o poço", "uses_knowledge": [], "perceived": []}])
        feat = {"type": "world", "summary": "Ana seca o poço envenenado", "actors": [PC], "location": "loc_vila",
                "witnesses": ["npc_bruno"], "importance": 6, "feat": True, "feat_rank": "D"}
        self.play(intent={"type": "meta.ledger"}, events=[feat])  # sem recompensa: só no meta (recado nº 39 E)
        rev = memory.session_review(self.reopen())
        self.assertEqual([b["npc"] for b in rev["bonds"]], ["npc_bruno"])
        self.assertEqual([f["summary"] for f in rev["fame"]], ["Ana seca o poço envenenado"])
        self.assertIn("npc_bruno", memory.session_review_text(rev))
        self.play(intent={"type": "meta.ledger"}, state_changes=[op("world", "set", "world/fame.json", "regions", {"loc_vila": {"renome": 10, "reputacao": 60}})],
                  events=[dict(feat, summary="Ana mostra à vila o poço limpo")])
        self.assertEqual([b["npc"] for b in memory.session_review(self.reopen())["bonds"]], ["npc_bruno"])
        # "fica" também é revisão: linha em history com change 0 e o porquê
        self.play(state_changes=[op("npc:npc_bruno", "append", rel, f"edges[to={PC}].history", {"turn": "T", "change": 0, "why": "uma noite só"})])
        rev = memory.session_review(self.reopen())
        self.assertEqual((rev["bonds"], rev["fame"]), ([], []))
        # a aresta nova para o PC também é revisão (recado nº 22: Hilda, Frida e Rolf, sem aresta, seguiam listados)
        from support import create

        self.play(npc_decisions=[{"npc": "npc_carla", "decision": "vigia a estrada com Ana", "uses_knowledge": [], "perceived": []}],
                  state_changes=[create("npc:npc_carla", "relationships/npc_carla.json", {"from": "npc_carla", "edges": []})])
        self.assertEqual([b["npc"] for b in memory.session_review(self.reopen())["bonds"]], ["npc_carla"])
        edge = {"to": PC, "bond": 0, "attitude": "neutral", "romance": False, "wants": "estrada segura", "wound": "", "last_scene": None,
                "history": [{"turn": "T", "change": 0, "why": "uma vigia só"}]}
        self.play(state_changes=[op("npc:npc_carla", "append", "relationships/npc_carla.json", "edges", edge)])
        self.assertEqual(memory.session_review(self.reopen())["bonds"], [])

    def _world_npc(self, mood: str = "vigia a estrada"):
        from support import create

        self.play(npc_decisions=[{"npc": "npc_carla", "decision": "vigia a estrada com Ana", "uses_knowledge": [], "perceived": []}],
                  state_changes=[create("npc:npc_carla", "agent_state/npc_carla.json",
                                        {"npc": "npc_carla", "goals": [], "plan": None, "intentions": [], "mood": mood})])

    def _due(self, who: str) -> list[str]:
        return next((d["why"] for d in memory.world_due(self.reopen()) if d["who"] == who), [])

    def test_world_due_lists_what_the_world_left_behind(self):
        """DA-20261117-03 e 04 (don_asura T000199–T000203, revisão à mão): a notícia grande sem revisão, o humor preso a
        'amanhã' de outro dia, sem objetivo e sem aresta para o PC entram no pente fino; o relógio tocado também."""
        big = {"type": "world", "summary": "Ana derruba o ogro da ponte diante da vila", "actors": [PC], "location": "loc_vila",
               "witnesses": ["npc_bruno"], "importance": 7}
        self.play(npc_decisions=[{"npc": "npc_bruno", "decision": "vê o ogro cair", "uses_knowledge": [], "perceived": []}],
                  events=[big])
        self.assertTrue(any(w.startswith("soube de E") for w in self._due("npc_bruno")))
        self._world_npc(mood="volta amanhã à estrada")
        self.play(intent={"type": "meta.ledger"}, time={"advance_minutes": 24 * 60})
        self.assertEqual({w.split(" desde")[0] for w in self._due("npc_carla")},
                         {"sem objetivo ativo", "sem aresta para o PC", "«amanhã»"})
        self.assertEqual(self._due("fac_guarda"), [])  # a criação montou o mapa: já é a revisão do relógio
        self.play(events=[{"type": "faction", "summary": "A guarda prende Ana por engano", "actors": [], "location": "loc_vila",
                           "faction": "fac_guarda", "hostile_to": PC, "importance": 5}])
        self.assertEqual(self._due("fac_guarda"), ["relógio: se ninguém impedir: manter a estrada segura"])
        self.assertIn("🔎 Pente fino do mundo", memory.session_review_text(memory.session_review(self.c)))
        self.assertIn("🔎 Pente fino:", memory.recap_text(memory.recap(self.c)))

    def test_world_review_stamps_and_the_fica_needs_a_why(self):
        """O turno world.revisao carimba o dia em quem tocou; o 'fica' é o review.why, e o item só volta com notícia nova."""
        self._world_npc()
        self.play(intent={"type": "world.revisao"}, resolution="revisão do mundo",
                  state_changes=[op("npc:npc_carla", "set", "agent_state/npc_carla.json", "review.why",
                                    "guarda de estrada: o ofício é a vida dela; a aresta vem na próxima cena com Ana")])
        st = self.reopen().load("agent_state/npc_carla.json")
        self.assertEqual(st["review"]["day"], self.c.today())
        self.assertEqual(self._due("npc_carla"), [])
        self.play(intent={"type": "world.revisao"}, resolution="revisão do relógio",
                  state_changes=[op("world", "set", "world/political_map.json", "powers[id=fac_guarda].clock.review.why",
                                    "a estrada segue o calendário")])
        self.assertEqual(self._due("fac_guarda"), [])

    def test_turn_new_warns_of_the_world_review_without_refusing(self):
        """Decisão do autor (17/11), revista em 21/11: na retomada e na virada de dia, com o pente fino pendente, o turn new
        de jogo mostra a linha 🔎 e não recusa mais (a revisão obrigatória gastava muito uso); meta e world não a mostram,
        e o combate ativo cala a linha."""
        import contextlib
        import io

        from engine import cli

        def turn_new(kind: str) -> tuple[int, str]:
            out = io.StringIO()
            with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
                code = cli.main(["turn", "new", CID, "--input", "ação", "--type", kind])
            return code, out.getvalue()

        self._world_npc()
        code, text = turn_new("social.conversa")
        self.assertEqual(code, 0, text)
        self.assertIn("🔎 Pente fino do mundo", text)
        self.assertIn("aviso, não trava", text)
        self.assertIn("npc_carla", text)
        self.reopen().write_now("world/encounter.json", {"active": True})
        self.assertIsNone(memory.world_review_gate(self.reopen()))

    def test_session_review_takes_edges_set_as_a_list(self):
        """Achado da don_asura T000011: `op set relationships/<npc> edges [{…}]` (a lista inteira) passava no apply e o
        `retomar` caía com AttributeError no session_review. A lista com a aresta para o PC é revisão como o append."""
        rel = "relationships/npc_bruno.json"
        edge = {"to": PC, "bond": 1, "attitude": "friendly", "romance": False, "wants": "o poço limpo", "wound": "", "last_scene": None,
                "history": [{"turn": "T", "change": 1, "from": "neutral", "attitude": "friendly", "why": "o poço"}]}
        self.play(npc_decisions=[{"npc": "npc_bruno", "decision": "ajuda Ana no poço", "uses_knowledge": [], "perceived": []}],
                  state_changes=[op("npc:npc_bruno", "set", rel, "edges", [edge])])
        self.assertEqual(memory.session_review(self.reopen())["bonds"], [])

    def test_session_review_lists_hooks_of_threads_played(self):
        """O gancho do fio da sucessão ainda dizia "esconde a tosse" depois da
        cura. O engine não sabe se o fato do gancho mudou; o review lista o gancho dos fios tocados na sessão, o DM relê."""
        self.c.path("memory/sessions/S0001.md").write_text(self.SUMMARY, encoding="utf-8")
        memory.session_close(self.reopen())
        memory.session_open(self.reopen())
        self.assertEqual(memory.session_review(self.reopen())["hooks"], [])
        self.play(intent={"thread": "th_lobos"})
        rev = memory.session_review(self.reopen())
        self.assertEqual(rev["hooks"], [{"id": "th_lobos", "hook": "uivos à noite"}])
        self.assertIn("th_lobos: uivos à noite", memory.session_review_text(rev))

    def test_close_requires_summary_with_all_sections(self):
        with self.assertRaises(EngineError) as ctx:
            memory.session_close(self.c)
        self.assertEqual(ctx.exception.code, "SUMMARY_MISSING")
        self.c.path("memory/sessions/S0001.md").write_text("## Aconteceu\n- só isso\n", encoding="utf-8")
        with self.assertRaises(EngineError) as ctx:
            memory.session_close(self.reopen())
        self.assertIn("## Onde parou", ctx.exception.message)

    def test_close_refuses_pending_turn(self):
        self.c.path("memory/sessions/S0001.md").write_text(self.SUMMARY, encoding="utf-8")
        self.propose()
        with self.assertRaises(EngineError) as ctx:
            memory.session_close(self.reopen())
        self.assertEqual(ctx.exception.code, "PENDING_TURN")

    def test_close_and_reopen_cycle(self):
        self.c.path("memory/sessions/S0001.md").write_text(self.SUMMARY, encoding="utf-8")
        memory.session_close(self.reopen(), next_step="voltar à praça")
        c = self.reopen()
        self.assertFalse(c.meta["session"]["open"])
        retomar = (self.root / "campaigns" / CID / "RETOMAR.md").read_text(encoding="utf-8")
        self.assertIn("**Modo:** JOGO", retomar)
        self.assertIn(f"**Campanha:** {CID}", retomar)
        self.assertIn("voltar à praça", retomar)
        self.assertEqual(memory.recap(c)["last_session_summary"]["file"], "memory/sessions/S0001.md")

        memory.session_open(c)
        c = self.reopen()
        self.assertEqual(c.meta["session"], {"current": "S0002", "open": True})
        self.assertTrue(c.exists("events/S0002.json"))
        self.play(memory={"episodic": "primeiro turno da sessão 2"})
        self.assertIn("primeiro turno da sessão 2", self.reopen().load_text("memory/episodic/S0002.md"))

    def test_cursor_is_per_table(self):
        """O RETOMAR.md era um só, e o /fechar de uma mesa sobrescrevia o da outra.
        Cada mesa grava o seu (campanha em campaigns/<id>/, Dev em dev/), e o cursor antigo da raiz só sai quando a
        mesa dele grava o novo (AGENTS §2, §3)."""
        legacy = self.root / "RETOMAR.md"
        legacy.write_text("- **Modo:** JOGO\n- **Campanha:** outra_mesa\n- **Escrito em:** 2026-01-01 00:00 UTC\n", encoding="utf-8")
        memory.write_retomar("jogo", campaign=CID, next_step="voltar à praça")
        memory.write_retomar("dev", next_step="ler dev/achados.md")
        memory.write_retomar("design", next_step="ler design/MEMORIA.md")  # o Designer também tem mesa (recado nº 0)
        self.assertIn("voltar à praça", (self.root / "campaigns" / CID / "RETOMAR.md").read_text(encoding="utf-8"))
        self.assertIn("ler dev/achados.md", (self.root / "dev" / "RETOMAR.md").read_text(encoding="utf-8"))
        self.assertIn("ler design/MEMORIA.md", (self.root / "design" / "RETOMAR.md").read_text(encoding="utf-8"))
        self.assertTrue(legacy.exists())  # o antigo é de outra mesa: fica até ela fechar
        cursors = memory.list_cursors()
        self.assertEqual({(x["mode"], x["campaign"], x["legacy"]) for x in cursors},
                         {("JOGO", CID, False), ("DESENVOLVIMENTO", None, False), ("DESIGN", None, False),
                          ("JOGO", "outra_mesa", True)})
        self.assertEqual(cursors[-1]["campaign"], "outra_mesa")  # mais recente primeiro
        legacy.write_text(f"- **Modo:** JOGO\n- **Campanha:** {CID}\n", encoding="utf-8")
        memory.write_retomar("jogo", campaign=CID, next_step="voltar à praça")
        self.assertFalse(legacy.exists())
        with self.assertRaises(EngineError) as ctx:
            memory.write_retomar("jogo", next_step="sem campanha")
        self.assertEqual(ctx.exception.code, "BAD_ARGS")

    def test_persona_keeps_its_own_cursor(self):
        """O Dev e o Demiurgus escreviam no mesmo dev/RETOMAR.md, e quem fechava por último apagava o outro (autor, 28/11).
        A persona grava na pasta dela, com subpasta por trabalho, e o retomar --persona lista só os dela."""
        for d in ("dev/demiurgus/naruto", "dev/demiurgus/solo_leveling"):
            (self.root / d).mkdir(parents=True, exist_ok=True)
        memory.write_retomar("dev", next_step="leva do Dev")
        memory.write_retomar("dev", persona="demiurgus/naruto", next_step="leva C do Naruto")
        memory.write_retomar("dev", persona="demiurgus/solo_leveling", next_step="pesquisa do Solo Leveling")
        self.assertIn("leva do Dev", (self.root / "dev" / "RETOMAR.md").read_text(encoding="utf-8"))  # o do Dev fica
        self.assertIn("leva C do Naruto", (self.root / "dev/demiurgus/naruto/RETOMAR.md").read_text(encoding="utf-8"))
        mine = memory.list_cursors(persona="demiurgus")
        self.assertEqual({x["persona"] for x in mine}, {"demiurgus/naruto", "demiurgus/solo_leveling"})
        self.assertEqual([x["persona"] for x in memory.list_cursors(persona="solo_leveling")], ["demiurgus/solo_leveling"])
        self.assertIn("demiurgus/naruto", {x["persona"] for x in memory.list_cursors()})  # a lista geral também mostra
        self.assertIn("· demiurgus/solo_leveling ·", memory.cursors_text(mine))
        self.assertIn("leia dev/demiurgus/README.md", memory.cursors_text(mine, persona="demiurgus"))  # o como sai do engine
        for bad in ("fantasma", "../campaigns", ""):  # pasta que não existe, fuga de dev/ e a raiz de dev/ não são persona
            with self.assertRaises(EngineError) as ctx:
                memory.write_retomar("dev", persona=bad or ".", next_step="x")
            self.assertEqual(ctx.exception.code, "BAD_ARGS")
        with self.assertRaises(EngineError):
            memory.write_retomar("jogo", campaign=CID, persona="demiurgus", next_step="x")
        with self.assertRaises(EngineError):
            memory.list_cursors(persona="ninguem")

    def test_cursor_older_than_the_last_turn_warns(self):
        """O /salvar não regravava o cursor, e a klein ficou com 'abrir a S0009' e quatro
        turnos jogados depois (T000223–T000226). O retomar diz que o recap vence."""
        path = self.root / "campaigns" / CID / "RETOMAR.md"
        mine = lambda: next(x for x in memory.list_cursors() if x["campaign"] == CID)  # noqa: E731
        memory.write_retomar("jogo", campaign=CID, next_step="voltar à praça")
        self.assertIsNone(mine()["stale_after"])  # o turno do sandbox é de antes do cursor
        text = path.read_text(encoding="utf-8")
        path.write_text(text.replace(re.search(r"\*\*Escrito em:\*\* (.*)", text).group(1), "2026-01-01 00:00 UTC"), encoding="utf-8")
        tid = self.play()["turn"]
        self.assertEqual(mine()["stale_after"], tid)
        self.assertIn(f"⚠️ o {tid} foi aplicado depois deste cursor", memory.cursors_text(memory.list_cursors()))
        memory.write_retomar("jogo", campaign=CID, next_step="depois do turno")  # o /salvar regrava
        self.assertIsNone(mine()["stale_after"])

    def test_turn_from_closed_session_is_refused(self):
        tid = self.propose()
        self.c.path("memory/sessions/S0001.md").write_text(self.SUMMARY, encoding="utf-8")
        turns_mod.discard_turn(self.c, tid)
        memory.session_close(self.reopen())
        memory.session_open(self.reopen())
        c = self.reopen()
        tid = self.propose(c)
        rel = f"turns/{tid}.json"
        turn = c.load_copy(rel)
        turn["session"] = "S0001"
        c.write_now(rel, turn)
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(c, tid)
        self.assertIn("SESSION", ctx.exception.report.codes())

    def test_session_cannot_open_twice(self):
        with self.assertRaises(EngineError) as ctx:
            memory.session_open(self.c)
        self.assertEqual(ctx.exception.code, "SESSION_OPEN")


class ConsequencesPersistTest(SandboxCase):
    def test_consequences_survive_restart(self):
        """Promessa, evento importante e fato continuam lá depois de reabrir."""
        res = self.play(
            intent={"type": "social.talk", "targets": ["npc_bruno"]},
            events=[{"type": "social", "summary": "Ana jura a Bruno que trará o agiota à justiça", "actors": [PC, "npc_bruno"],
                     "location": "loc_vila", "witnesses": ["npc_carla"], "importance": 7}],
            facts=[{"statement": "O agiota da vila se chama Otto", "about": [], "by": "gm"}],
            memory={"episodic": "Ana faz um juramento", "persistent": [
                {"kind": "promise", "text": "Ana prometeu levar o agiota à justiça", "importance": 8, "related": ["npc_bruno"]}],
                "resolve_persistent": [], "chronicle": None})
        c = self.reopen()
        promise = [m for m in c.load("memory/persistent.json")["items"] if m["kind"] == "promise"]
        self.assertEqual(promise[0]["status"], "open")
        self.assertEqual(promise[0]["events"], res["assigned"]["events"])
        ev_id = res["assigned"]["events"][0]
        self.assertIn(ev_id, c.load_text("memory/chronicle.md"))  # importância ≥ 6 vai para a crônica
        self.assertIn("Otto", json.dumps(c.load("world/facts.json"), ensure_ascii=False))
        self.assertIn("Ana prometeu", memory.recap_text(memory.recap(c)))

        # esclarecer sem reescrever: a nota se acrescenta e o recap a mostra
        mid = promise[0]["id"]
        with self.assertRaises(ValidationFailed):
            self.play(c, memory={"episodic": "nota", "amend": [{"id": "M9999", "note": "não existe"}]})
        self.play(c, memory={"episodic": "nota", "amend": [{"id": mid, "note": "a justiça é a do conselho, não a da espada"}]})
        item = next(m for m in self.reopen().load("memory/persistent.json")["items"] if m["id"] == mid)
        self.assertEqual((item["text"], item["notes"][0]["note"]), ("Ana prometeu levar o agiota à justiça", "a justiça é a do conselho, não a da espada"))
        self.assertIn("↳ a justiça é a do conselho", memory.recap_text(memory.recap(self.reopen())))

        # resolver a promessa num turno posterior também persiste
        self.play(c, memory={"episodic": "promessa cumprida", "persistent": [], "resolve_persistent": [mid], "chronicle": None})
        item = next(m for m in self.reopen().load("memory/persistent.json")["items"] if m["id"] == mid)
        self.assertEqual(item["status"], "resolved")

    def test_open_memory_superseded_by_newer_resolved(self):
        """Achado DON-20261118-06 (don_asura T000244–T000247): a M0020 aberta dizia o livro no cofre do palacete; a M0021,
        mais nova e resolvida, já o punha na gaveta do rei, e o menu ofereceu o cofre. O turno que resolve a nova avisa
        da velha (MEMORY_SUPERSEDED), e o recap mostra a nova ao lado; assunto diferente fica calado."""
        old = "As provas do dragão: o livro original no cofre do palacete, a página com a flor branca na gaveta da consorte"
        new = "O rei guarda na gaveta do sinete as provas do dragão: o livro original, a página com a flor branca"
        self.play(memory={"episodic": "provas", "persistent": [{"kind": "mystery", "text": old, "importance": 9},
                                                               {"kind": "goal", "text": "Ana quer comprar uma égua mansa", "importance": 3},
                                                               {"kind": "goal", "text": new, "importance": 9}]})
        items = self.reopen().load("memory/persistent.json")["items"]
        m_old, m_other, m_new = (i["id"] for i in items[-3:])
        res = self.play(memory={"episodic": "as provas com o rei", "resolve_persistent": [m_new]})
        warns = [w["message"] for w in res["warnings"] if w["code"] == "MEMORY_SUPERSEDED"]
        self.assertEqual(len(warns), 1, warns)
        self.assertIn(m_old, warns[0])
        text = memory.recap_text(memory.recap(self.reopen()))
        self.assertIn(f"⚠️ mais nova e resolvida, do mesmo assunto: {m_new}", text)
        self.assertEqual(text.count("⚠️ mais nova e resolvida"), 1, text)  # a égua não tem nada mais novo
        res = self.play(memory={"episodic": "fecha a velha", "resolve_persistent": [m_old]})
        self.assertNotIn("MEMORY_SUPERSEDED", [w["code"] for w in res["warnings"]])
        self.assertNotIn(m_other, [w["message"] for w in res["warnings"]])

    def test_low_importance_event_stays_out_of_chronicle(self):
        res = self.play(events=[{"type": "social", "summary": "Ana compra pão", "actors": [PC], "location": "loc_vila", "importance": 2}])
        self.assertNotIn(res["assigned"]["events"][0], self.reopen().load_text("memory/chronicle.md"))


class WorkspaceIsolationTest(SandboxCase):
    with_campaign = False

    def test_repo_root_resolves_once_for_the_same_environment(self):
        """RPG_ROOT continua dinâmico, mas acesso repetido não refaz resolve (paths.py; leva 129)."""
        from engine.paths import repo_root

        target = str(self.root / "resolution-cache")
        resolve = Path.resolve
        with unittest.mock.patch.dict(os.environ, {"RPG_ROOT": target}), \
                unittest.mock.patch.object(Path, "resolve", autospec=True, side_effect=resolve) as resolved:
            roots = [repo_root() for _ in range(3)]
        self.assertEqual(roots, [Path(target)] * 3)
        self.assertEqual(resolved.call_count, 1)

    def test_repo_root_tracks_environment_changes_and_unset(self):
        """O cache não vaza entre sandboxes, e tirar RPG_ROOT volta à raiz do módulo (AGENTS §4; leva 129)."""
        from engine import paths

        for target in (self.root / "first", self.root / "second", self.root / "first"):
            with unittest.mock.patch.dict(os.environ, {"RPG_ROOT": str(target)}):
                self.assertEqual(paths.repo_root(), target.resolve())
        with unittest.mock.patch.dict(os.environ):
            os.environ.pop("RPG_ROOT", None)
            self.assertEqual(paths.repo_root(), Path(paths.__file__).resolve().parent.parent)

    def test_relative_rpg_root_tracks_the_working_directory(self):
        """RPG_ROOT relativo depende do cwd atual, que faz parte da chave do cache (paths.py; leva 129)."""
        from engine.paths import repo_root

        first, second = self.root / "first", self.root / "second"
        first.mkdir()
        second.mkdir()
        previous = Path.cwd()
        try:
            with unittest.mock.patch.dict(os.environ, {"RPG_ROOT": "relative"}):
                for directory in (first, second, first):
                    os.chdir(directory)
                    self.assertEqual(repo_root(), directory / "relative")
        finally:
            os.chdir(previous)

    def test_rpg_root_isolates_everything(self):
        from engine.paths import campaigns_dir, repo_root

        self.assertEqual(repo_root(), self.root.resolve())
        self.assertEqual(campaigns_dir(), self.root.resolve() / "campaigns")
        with self.assertRaises(EngineError) as ctx:
            Campaign.open("demo_roa")  # existe no repo real, não na sandbox
        self.assertEqual(ctx.exception.code, "CAMPAIGN_NOT_FOUND")


if __name__ == "__main__":
    unittest.main()


class ExternalSceneTest(SandboxCase):
    """Decisão do autor (2026-11-14): a cena íntima jogada em outro agente roda com o mundo parado, e a volta lista o que
    mudou. Na don_asura o outro agente rodou o tick, mexeu em NPC de fora e no desejo das NPCs, e quase pôs a gangue na Ala
    do Herdeiro (T000077); de volta, o Mestre daqui não sabia de tudo o que ele fez."""

    def test_world_stops_during_the_external_scene_and_return_lists_what_changed(self):
        from engine import external

        c = self.reopen()
        external.open_scene(c, ["npc_bruno"])
        self.assertIn("🔞 Cena externa aberta", "\n".join(memory.fixed_lines(self.reopen())))
        with self.assertRaises(EngineError):
            external.open_scene(self.reopen(), ["npc_bruno"])
        # fora da cena: NPC de fora, o dia virando (o tick), o turno do mundo, a NPC nova
        self.assert_refused("EXTERNAL_SCOPE", state_changes=[op("gm", "set", "entities/characters/npc_carla.json", "profile.wants", "x")])
        self.assert_refused("EXTERNAL_SCOPE", time={"advance_minutes": 1440})
        self.assert_refused("EXTERNAL_SCOPE", intent={"type": "world.tick"})
        self.assert_refused("EXTERNAL_SCOPE", facts=[{"statement": "Há uma gangue no quarto? → NÃO", "about": [], "domain": "world"}])
        # a cena: o que muda nele e no PC passa
        self.play(state_changes=[op("gm", "set", "agent_state/npc_bruno.json", "mood", "satisfeito")], time={"advance_minutes": 30})
        res = external.return_scene(self.reopen())
        self.assertFalse(self.reopen().exists(external.PATH))
        self.assertEqual(len(res["turns"]), 1)
        self.assertIn("agent_state/npc_bruno.json mood = satisfeito", "\n".join(res["turns"][0]["changes"]))
        self.assertIn("Revise", external.return_text(res))
        # o mundo volta
        self.play(state_changes=[op("gm", "set", "entities/characters/npc_carla.json", "profile.wants", "x")])
