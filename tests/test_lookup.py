"""O caminho do GM até a regra e até o estado.

Auditoria: 14 de 17 casos de "a regra existia" eram de caminho; o GM leu regra por `python3 -c json.load` 156 vezes e
o código-fonte do engine 88 vezes em 186 turnos; 4 de 619 ponteiros estavam quebrados (3 em mensagens do engine, 1 no
DNA de uma mesa que nenhum teste lia). Cada checagem tem o caso que reprova e o que passa.
"""

from __future__ import annotations

import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from support import REPO, SandboxCase
from test_project import cli

from engine import lookup


def gm_scope() -> list[Path]:
    """O que o GM lê ou recebe: as regras (docs e JSON), as mensagens do engine, o formato do estado e o guia do jogador.
    O lookup.py fica de fora: os exemplos da gramática do ponteiro são ponteiros de mentira."""
    return [REPO / "AGENTS.md", *REPO.glob("gm/*.md"), *REPO.glob("agents/*.md"), *REPO.glob(".agents/skills/*/SKILL.md"),
            *REPO.glob("universes/*/policies/*.md"), *REPO.glob("universes/*/rules/*.json"),
            *[p for p in REPO.glob("engine/*.py") if p.name != "lookup.py"], REPO / "engine/README.md",
            REPO / "docs/state_format.md", REPO / "docs/player_guide.md"]


class PointerTest(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.dict(os.environ, {"RPG_ROOT": str(REPO)})
        patcher.start()
        self.addCleanup(patcher.stop)

    def broken(self, text: str) -> list:
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "doc.md"
            p.write_text(text, encoding="utf-8")
            return lookup.broken_pointers(p)

    def test_every_pointer_the_gm_reads_resolves(self):
        """`rules/origins.json#patron.visibility` (a chave é `patron.dials.visibility`) estava em 3 mensagens do engine."""
        bad = {p.relative_to(REPO).as_posix(): b for p in gm_scope() if (b := lookup.broken_pointers(p))}
        self.assertEqual(bad, {})

    def test_broken_pointer_is_caught(self):
        bad = self.broken("Ver `gm/oracle.md` §99, `rules/origins.json#patron.visibility` e `gm/estilo_mesa.md`.\n"
                          "Menu (`gm/narration_review.md` §8).")
        self.assertEqual([b[2] for b in bad], ["seção §99 não existe", "chave #patron.visibility não existe",
                                               "arquivo não existe", "seção §8 não existe"], bad)

    def test_good_pointer_passes(self):
        self.assertEqual(self.broken(
            "`gm/oracle.md` §4 · `origins.json#patron.dials.visibility` · `policies/narration.md` §6 · "
            "`policies/npc_conduct.md`, \"Marca, não bordão\" · `engine/apply.py#apply_turn` · `gm/patron.md`\n"
            "fonte de fora: `dm/TEMPO.md` 49-1 e `88334ff:dev/plano.md` §4 · prosa: SKILL.md"), [])

    def test_index_points_only_at_real_rules(self):
        """O índice de situações só aponta; ponteiro dele que apodrece reprova como qualquer outro."""
        entries = lookup.index_entries("mushoku_tensei")
        self.assertGreaterEqual(len(entries), 30)
        self.assertTrue(all(e.get("when") and e.get("see") for e in entries))

    def test_form_and_conduct_questions_find_their_rule(self):
        """Recado nº 6 do Designer: o índice só tinha regra e engine, e cabeçalho, tempo verbal, nomes ou sessão zero caíam
        em nada ou na magia (0 de 8). A pergunta de forma e de condução acha o ponteiro dela."""
        for words, want in (("cabeçalho do turno", "policies/narration.md §6"), ("tempo verbal", "policies/narration.md §1"),
                            ("fala do PC", "policies/narration.md §6"), ("nome de NPC novo", "policies/narration.md §5"),
                            ("conhecer alguém", "policies/narration.md §5"),
                            ("sessão zero", ".agents/skills/rpg-start-campaign/SKILL.md"),
                            ("limite do modelo", "AGENTS.md §13"), ("nêmesis", "policies/gm_conduct.md §3")):
            top = lookup.search(words, "mushoku_tensei")["index"]
            self.assertIn(want, top[0]["see"] if top else [], words)

    def test_sheet_that_summarized_the_work_finds_the_canon_rule(self):
        """Recado nº 8 do Designer: o Mestre achou na obra o que a ficha do Gerard tinha perdido e não sabia se podia
        completar (origins.json#existing_character_paths.canon_in_sheet)."""
        for words in ("completar a ficha pelo cânone", "ficha que resumiu o poder da obra"):
            top = lookup.search(words, "mushoku_tensei")["index"]
            self.assertIn("rules/origins.json#existing_character_paths.canon_in_sheet", top[0]["see"] if top else [], words)


class RulesCommandTest(unittest.TestCase):
    def rules(self, *args):
        out = cli("rules", *args, "--json", root=REPO)
        return json.loads(out.stdout)

    def test_block_by_pointer(self):
        """156 `python3 -c json.load` à mão: o bloco sai pelo ponteiro, curto ou inteiro."""
        data = self.rules("checks#forms.social_vs_sheet")["data"]
        self.assertTrue(data["pointer"].endswith("rules/checks.json#forms.social_vs_sheet"))
        self.assertIn("Enganação contra a Intuição", data["block"])
        self.assertTrue(self.rules("origins.json#heritage.anchor")["data"]["pointer"].endswith("#origins.heritage.anchor"))
        env = self.rules("checks#nao_existe")
        self.assertFalse(env["ok"])
        self.assertEqual(env["errors"][0]["code"], "RULE_NOT_FOUND")

    def test_section_by_pointer(self):
        data = self.rules("policies/narration.md", "§6")["data"]
        self.assertTrue(data["pointer"].endswith("policies/narration.md §6"))

    def test_doc_section_comes_whole(self):
        """Achado leva 52: o §3 de policies/gm_conduct.md (≈4,6 KB) saía cortado em 4000 caracteres, sem aviso, e o GM
        lia a regra pela metade. Seção de doc sai inteira; o limite é só do bloco JSON (que diz quanto falta)."""
        _, text = lookup.show("policies/narration.md §6", "mushoku_tensei", limit=50)
        body = lookup.md_at((REPO / "universes/mushoku_tensei/policies/narration.md").read_text(encoding="utf-8"), "6")["body"]
        self.assertGreater(len(body), 50)
        self.assertTrue(text.endswith(body), text[-80:])

    def test_code_says_where_it_is_explained(self):
        """88 leituras do código-fonte em jogo, 30 logo depois de uma recusa: o código diz o doc que o explica."""
        data = self.rules("ORACLE_HAS_FACTS")["data"]
        self.assertTrue(data["explained_at"][0]["pointer"].startswith("gm/oracle.md"))
        self.assertEqual(self.rules("CODIGO_QUE_NAO_EXISTE")["data"]["explained_at"], [])

    def test_subject_finds_the_rule_without_a_route(self):
        """A regra existia só no JSON, sem rota de nenhum arquivo de entrada."""
        for words, want in (("NPC engana o PC", "rules/checks.json#forms.social_vs_sheet"),
                            ("poder herdado de outra obra", "rules/origins.json#origins.heritage.anchor"),
                            ("duelo entre figurantes sem ficha", "rules/checks.json#contests.extras")):
            data = self.rules(*words.split())["data"]
            self.assertIn(want, data["index"][0]["see"], words)
        self.assertEqual(self.rules("zzzz", "wwww")["data"]["index"], [])
        self.assertGreaterEqual(len(self.rules()["data"]["index"]), 30)  # sem assunto: o índice inteiro

    def test_adult_tone_is_found(self):
        """Recado nº 13 do Designer: `engine rules "tom adulto"` devolvia os passos de criação, e a linha do índice apontava o
        §1 do content.md (limites), não o §2 (o registro)."""
        for words in ("tom adulto", "bordel", "escravidão"):  # em "escravidão", a lei de posse vem antes, com razão
            self.assertIn("policies/content.md §2", [p for s in self.rules(*words.split())["data"]["index"] for p in s["see"]], words)


class RefusalPointsToTheRuleTest(SandboxCase):
    with_campaign = False
    copy_demo = True

    def test_refusal_carries_the_doc_that_explains_it(self):
        """26 de 34 códigos de recusa do SESSÃO já eram explicados num doc que a mensagem não dizia."""
        out = cli("check", "demo_roa", "--actor", "npc_hanna", "--skill", "persuasao", "--domain", "nobreza",
                  "--dc", "vs:comum", root=self.root)
        self.assertIn("[ANTECEDENT_DOMAIN]", out.stderr)
        self.assertIn("📚 gm/dice.md", out.stderr)

    def test_no_pointer_when_the_message_already_has_one_or_no_doc_exists(self):
        out = cli("check", "demo_roa", "--actor", "pc_rudi", "--skill", "persuasao", "--dc", "15", root=self.root)
        self.assertIn("[DC_WRONG_FORM]", out.stderr)  # a mensagem já diz rules/checks.json#forms
        self.assertNotIn("📚", out.stderr)
        out = cli("canon", "get", "nao_existe", root=self.root)
        self.assertIn("[CANON_NOT_FOUND]", out.stderr)
        self.assertNotIn("📚", out.stderr)


class FindTest(SandboxCase):
    with_campaign = False
    copy_demo = True

    def test_name_resolves_to_id_and_state(self):
        """320 `grep` por palavra contra 49 por id, e 265 releituras de turns/: o estado pelo nome, nunca a narração."""
        data = json.loads(cli("find", "demo_roa", "Gorm", "--json", root=self.root).stdout)["data"]
        self.assertIn("npc_gorm", data["ids"])
        self.assertEqual([f["id"] for f in data["facts"]], ["F0001"])
        self.assertIn("K0005", [k["id"] for k in data["knows"]["npc_gorm"]])

    def test_unknown_term_finds_nothing(self):
        data = json.loads(cli("find", "demo_roa", "zzzz", "--json", root=self.root).stdout)["data"]
        self.assertEqual((data["ids"], data["events"], data["facts"], data["knows"], data["memory"]), ({}, [], [], {}, []))


class TablePointerTest(SandboxCase):
    with_campaign = False
    copy_demo = True

    def warnings(self) -> list:
        out = json.loads(cli("validate", "demo_roa", "--json", root=self.root).stdout)
        return [w for w in out["warnings"] if w["code"] == "POINTER_BROKEN"]

    def test_broken_pointer_in_the_table_dna_warns(self):
        """Um DNA de mesa apontava `gm/narration_review.md` §8, que não existe; nenhum teste lia arquivo de mesa."""
        self.assertEqual(self.warnings(), [])
        dna = self.root / "campaigns/demo_roa/memory/narration_dna.md"
        dna.write_text(dna.read_text(encoding="utf-8") + "\n- Menu sai do estado (`gm/narration_review.md` §8).\n"
                       "- Rolagem no ponto (`policies/narration.md` §6).\n", encoding="utf-8")
        bad = self.warnings()
        self.assertEqual(len(bad), 1, bad)
        self.assertIn("gm/narration_review.md §8", bad[0]["message"])
        self.assertTrue(bad[0]["where"].startswith("memory/narration_dna.md:"))

    def test_broken_pointer_in_a_gm_subfolder_warns(self):
        """Recado nº 29: o caderno da dante em gm/research/ apontava a chave que a leva 93 apagou, e o validate só lia gm/*.md."""
        notes = self.root / "campaigns/demo_roa/gm/research"
        notes.mkdir(parents=True, exist_ok=True)
        (notes / "cura.md").write_text("# Cura\n\nSeguir `universes/mushoku_tensei/rules/combat.json#round_narration.soundtrack`.\n",
                                       encoding="utf-8")
        bad = self.warnings()
        self.assertEqual(len(bad), 1, bad)
        self.assertEqual(bad[0]["where"], "gm/research/cura.md:3")

    def test_table_material_is_pointed_when_the_subject_comes_up(self):
        """Achado dante_silbern T000110: o Mestre inventou a Schrift O e misturou virar Quincy com ganhar Letra; a
        pesquisa com capítulo existia, e o material de gm/ foi aberto 3 vezes em 31 sessões (o caderno o listava).
        O gm/index.json da mesa (a forma do rules/index.json) faz o turn new apontar o material na hora."""
        camp = self.root / "campaigns/demo_roa"
        (camp / "gm").mkdir(exist_ok=True)
        (camp / "gm/pesquisa_moinho.md").write_text("# Moinho\n\n## 1. O moleiro, com fonte\n\nTexto.\n", encoding="utf-8")
        (camp / "gm/index.json").write_text(json.dumps({"situations": [
            {"when": "moleiro, celeiro, moinho velho, matilha", "see": ["gm/pesquisa_moinho.md §1"],
             "note": "o §1 tem a fonte"}]}), encoding="utf-8")
        out = cli("turn", "new", "demo_roa", "--input", "Perguntar a Hanna sobre o moleiro e o celeiro", root=self.root).stdout
        self.assertIn("📎", out)
        self.assertIn("campaigns/demo_roa/gm/pesquisa_moinho.md §1", out)
        self.assertIn("o §1 tem a fonte", out)
        from engine.campaign import Campaign

        with mock.patch.dict(os.environ, {"RPG_ROOT": str(self.root)}):
            c = Campaign.open("demo_roa")
            self.assertEqual(lookup.table_hits(c, "Olho a praça e peço uma cerveja."), [])  # uma palavra solta não basta
            self.assertEqual(lookup.table_hits(c, "Vou ao moinho."), [])
            self.assertEqual(len(lookup.table_hits(c, "O moleiro guardava algo no celeiro?")), 1)
        self.assertEqual(self.warnings(), [])
        (camp / "gm/index.json").write_text(json.dumps({"situations": [
            {"when": "moleiro celeiro", "see": ["gm/pesquisa_moinho.md §9"]}]}), encoding="utf-8")
        bad = self.warnings()
        self.assertEqual([b["where"].split(":")[0] for b in bad], ["gm/index.json"], bad)


if __name__ == "__main__":
    unittest.main()
