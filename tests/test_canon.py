"""Cânone separado da campanha.

Regras: o cânone é somente leitura durante o jogo e todo registro cita
fonte e confiança (canon/README.md); conteúdo criado para o RPG não entra
no cânone (adaptation/); a campanha pode divergir do cânone sem tocá-lo
(docs/architecture.md §12).
"""

from __future__ import annotations

import json
import unittest

from support import PC, REPO, SandboxCase, character, create, op, snapshot

from engine import canon as canon_mod
from engine.universe import CONFIDENCE_LEVELS, clear_cache, get_universe


class CanonIntegrityTest(SandboxCase):
    with_campaign = False

    def test_canon_lints_clean(self):
        rep = canon_mod.lint(self.u)
        self.assertTrue(rep.ok, rep.errors[:5])

    def test_search_finds_the_id_before_the_get(self):
        """Sem busca, a sessão zero leu o índice inteiro para achar ids. `canon search`
        acha por palavra no id, no nome, nos apelidos e nos fatos, sem acento nem caixa (AGENTS §10: cite o registro)."""
        self.assertIn("MT-CAN-02", [h["id"] for h in canon_mod.search(self.u, "MATURACAO")])
        self.assertEqual(canon_mod.search(self.u, "seis faces")[0]["id"], "MT-CAN-01")  # no nome vem antes
        self.assertEqual(canon_mod.search(self.u, "xyzzy inexistente"), [])

    def test_every_entry_has_source_and_valid_confidence(self):
        for cid, rec in self.u.canon().items():
            conf = rec.get("confidence", rec["_defaults"].get("confidence"))
            self.assertIn(conf, CONFIDENCE_LEVELS[:-1], cid)  # nunca rpg_created
            self.assertTrue(rec.get("source"), cid)

    def test_committed_index_is_up_to_date(self):
        committed = json.loads((REPO / "universes/mushoku_tensei/canon/index.json").read_text(encoding="utf-8"))
        fresh = canon_mod.build_index(self.u)
        self.assertEqual(committed["entries"], fresh["entries"], "rode: python3 -m engine canon index")

    def test_project_content_is_canon_not_adaptation(self):
        """Deus Exterior e raças expandidas são do projeto (SM XI-3, XI-6), logo cânone."""
        for cid in ("cosm_deus_exterior", "race_goblin", "race_kijin", "race_daemon"):
            rec = self.u.canon_get(cid)
            self.assertIsNotNone(rec, cid)
            self.assertEqual(rec.get("confidence", rec["_defaults"]["confidence"]), "project", cid)
        self.assertFalse((self.u.root / "adaptation" / "rpg_content").exists())

    def test_lint_catches_broken_entries(self):
        path = self.u.canon_dir() / "characters" / "historicos.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data["entries"] += [
            {"id": "char_sem_fonte", "type": "character", "name": "X", "summary": "sem fonte"},
            {"id": "char_inventado", "type": "character", "name": "Y", "summary": "criado", "source": "mesa",
             "confidence": "rpg_created"},
            {"id": "char_orfao", "type": "character", "name": "Z", "summary": "pai inexistente", "source": "mesa",
             "parent": "loc_nao_existe"},
        ]
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        clear_cache()
        codes = canon_mod.lint(get_universe("mushoku_tensei")).codes()
        for code in ("CANON_SOURCE", "CANON_CREATED", "CANON_REF"):
            self.assertIn(code, codes)

    def test_obra_notes_state_the_project_version(self):
        notes = self.u.obra_notes()
        self.assertIn("obra_hitogami", notes)
        for nid, note in notes.items():
            self.assertTrue(note.get("project") and note.get("source"), nid)


class CampaignVsCanonTest(SandboxCase):
    def test_campaign_never_writes_into_the_canon(self):
        before = snapshot(self.root / "universes")
        self.play(state_changes=[op("rules", "inc", f"entities/characters/{PC}.json", "money.copper", -1)],
                  events=[{"type": "social", "summary": "Ana pergunta por Perugius", "actors": [PC], "location": "loc_vila",
                           "importance": 3}], mentions=["char_perugius"])
        from engine import turns as turns_mod

        turns_mod.advance_time(self.reopen(), 1440 * 40)
        self.assertEqual(before, snapshot(self.root / "universes"))

    def test_campaign_can_diverge_from_canon(self):
        """Um personagem canônico pode morrer NESTA campanha; o cânone continua dizendo o que diz."""
        canon_rec = json.dumps(self.u.canon_get("char_perugius"), sort_keys=True, ensure_ascii=False)
        npc = character("npc_perugius", name="Perugius Dola", canon_ref="char_perugius", location="loc_roa")
        self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_perugius.json", npc)])
        self.play(intent={"type": "combat.attack"}, state_changes=[
            op("rules", "set", "entities/characters/npc_perugius.json", "status", "dead")],
            events=[{"type": "death", "summary": "Perugius cai — a campanha diverge do cânone", "actors": ["npc_perugius"],
                     "location": "loc_roa", "importance": 9}])
        self.assertEqual(self.char("npc_perugius")["status"], "dead")
        clear_cache()
        self.assertEqual(canon_rec, json.dumps(get_universe("mushoku_tensei").canon_get("char_perugius"), sort_keys=True,
                                               ensure_ascii=False))

    def test_canon_ref_must_exist(self):
        npc = character("npc_falso", canon_ref="char_que_nao_existe")
        self.assert_refused("CANON_REF", intent={"type": "creation.npc"},
                            state_changes=[create("rules", "entities/characters/npc_falso.json", npc)])

    def test_campaign_records_its_preset_and_no_world_toggles(self):
        meta = self.reopen().meta
        self.assertEqual(meta["preset"], "mundo_pleno_v7")
        self.assertNotIn("active_divergences", meta)  # o mundo não tem diais (SM XI-1)

    def test_canonical_locations_are_usable_without_copying(self):
        c = self.reopen()
        self.assertEqual(c.location_chain("loc_vila")[:4], ["loc_vila", "loc_roa", "loc_fittoa", "loc_asura"])
        self.assertFalse(c.exists("world/locations/loc_roa.json"))



class OtherWorldReadTest(SandboxCase):
    """Demiurgus T-004: da mesa de um universo, o cânone de outro se lê (get, search), marcado como outro mundo, e
    nunca se escreve nem vira lei do anfitrião (a dante refez a pesquisa de Bleach à mão: gm/conferencia_bleach.md)."""

    def test_other_world_is_marked_and_read_only(self):
        from test_project import cli
        out = json.loads(cli("canon", "search", "Kakashi", "--universe", "naruto", "--campaign", "teste", "--json", root=self.root).stdout)
        self.assertTrue(out["data"]["hits"])
        self.assertEqual(out["data"]["other_world"]["host"], "mushoku_tensei")
        out = json.loads(cli("canon", "get", "char_hatake_kakashi", "--universe", "naruto", "--campaign", "teste", "--json",
                             root=self.root).stdout)
        self.assertEqual(out["data"]["other_world"]["universe"], "naruto")
        out = json.loads(cli("canon", "index", "--universe", "naruto", "--campaign", "teste", "--json", root=self.root).stdout)
        self.assertIn("CANON_OTHER_WORLD_READ_ONLY", [e["code"] for e in out["errors"]])
        out = json.loads(cli("canon", "get", "char_perugius", "--campaign", "teste", "--json", root=self.root).stdout)
        self.assertNotIn("other_world", out["data"])  # o próprio mundo, sem marca

if __name__ == "__main__":
    unittest.main()
