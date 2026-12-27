"""O caminho do GM até a regra e até o estado.

Auditoria: 14 de 17 casos de "a regra existia" eram de caminho; o GM leu regra por `python3 -c json.load` 156 vezes e
o código-fonte do engine 88 vezes em 186 turnos; 4 de 619 ponteiros estavam quebrados (3 em mensagens do engine, 1 no
DNA de uma mesa que nenhum teste lia). Cada checagem tem o caso que reprova e o que passa.
"""

from __future__ import annotations

import json
import os
import re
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

    # Chaves de topo de rules/*.json sem situação no índice, e por quê (leva 111). ENGINE: o engine as lê por variável
    # (medido rastreando Universe.rules na suíte inteira); DATA: metadado ou formato, nenhuma cena pede. Chave nova que o
    # GM aplica ganha uma linha no rules/index.json; chave que o engine lê ou cita na recusa já tem caminho sozinha.
    ENGINE = {"attributes": "everyday_impact", "calendar": "id seasons season_labels days_per_season days_per_year minutes_per_day",
              "domain": "throne_axes delegation military_proportionality", "guild": "accept_above", "economy": "acquisitions_gold business",
              "magic": "trace", "narration": "registers earth_terms agency_patterns", "progression": "life_phases",
              "rewards": "feat_rank days turns defer_max_days"}
    DATA = {"attributes": "generation", "calendar": "name year_zero day_periods_source absolute_day_formula suggested_campaign_start",
            "checks": "check", "combat": "scale_resolution", "domain": "domain_sheet_fields", "economy": "unit unit_note",
            "magic": "maturation_source", "progression": "xp", "races": "bonus_note", "ranks": "labels", "rewards": "days_source"}

    @staticmethod
    def undiscovered(rules: dict, index: list, engine_src: str, known: dict) -> list:
        """As chaves de topo que o GM não acha: sem ponteiro do índice (nela, acima ou abaixo dela), sem o engine citá-la
        (`<arq>.json#<chave>`) nem lê-la (`rules("<arq>")` com a chave literal), e fora da lista `known`."""
        ptrs = {(m[1], m[2]) for e in index for p in e.get("see", []) if (m := re.match(r"rules/(\w+)\.json#([\w.]+)", p))}
        cited = set(re.findall(r"(\w+)\.json#(\w+)", engine_src))
        read = {(m[1], re.findall(r"\"(\w+)\"", m[2])[0]) for m in
                re.finditer(r"rules\(\"(\w+)\"\)((?:\s*(?:\.get\(|\[)\"\w+\")+)", engine_src)}
        return [f"{f}.{k}" for f, data in rules.items() for k in data if k not in ("source", "note")
                and not any(pf == f and (pk == k or pk.startswith(k + ".")) for pf, pk in ptrs)
                and (f, k) not in cited and (f, k) not in read and k not in known.get(f, "").split()]

    def test_every_rule_the_gm_applies_has_a_way_in(self):
        """Leva 111 (recado do DEV DO MESTRE): 98 de 260 chaves de topo não tinham situação no índice nem leitura do engine;
        `engine rules` com "voar em combate", "batalha de exércitos", "contrafeitiço" e "ameaça legítima ao PC do topo"
        não as achava (arquivo/playtest:dev/playtest/leva111/replay.py: 21 de 50 antes, 50 depois; o controle B, 8 → 17 de 20)."""
        from engine.universe import Universe  # as regras fundidas (base → MT): o que o Mestre aplica (Demiurgus T-017)
        u = Universe("mushoku_tensei", REPO / "universes")
        names = {f.stem for d in u.rule_dirs() for f in d.glob("*.json") if f.name != "index.json"}
        rules = {n: u.rules(n) for n in sorted(names)}
        src = "\n".join(p.read_text(encoding="utf-8") for p in (REPO / "engine").glob("*.py"))
        known = {f: f"{self.ENGINE.get(f, '')} {self.DATA.get(f, '')}" for f in rules}
        self.assertEqual(self.undiscovered(rules, lookup.index_entries("mushoku_tensei"), src, known), [])
        stale = [f"{f}.{k}" for f, ks in known.items() for k in ks.split() if k not in rules[f]]
        self.assertEqual(stale, [], "a lista cita chave que não existe mais")
        fresh = {**rules, "combat": {**rules["combat"], "voo_rasante": {"rule": "x"}}}  # o caso que reprova
        self.assertEqual(self.undiscovered(fresh, lookup.index_entries("mushoku_tensei"), src, known), ["combat.voo_rasante"])

    def test_form_and_conduct_questions_find_their_rule(self):
        """Recado nº 6 do Designer: o índice só tinha regra e engine, e cabeçalho, tempo verbal, nomes ou sessão zero caíam
        em nada ou na magia (0 de 8). A pergunta de forma e de condução acha o ponteiro dela."""
        for words, want in (("cabeçalho do turno", "policies/narration.md §6"), ("tempo verbal", "policies/narration.md §1"),
                            ("fala do PC", "policies/narration.md §6"), ("nome de NPC novo", "policies/narration.md §5"),
                            ("conhecer alguém", "policies/narration.md §5"),
                            ("sessão zero", ".agents/skills/rpg-start-campaign/SKILL.md"),
                            ("nêmesis", "policies/gm_conduct.md §3")):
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
        """Leva 111: o --json da seção levava só o ponteiro e o título; o corpo ia só na saída humana."""
        data = self.rules("policies/narration.md", "§6")["data"]
        self.assertTrue(data["pointer"].endswith("policies/narration.md §6"))
        _, text = lookup.show("policies/narration.md §6", "mushoku_tensei")
        self.assertTrue(data["body"] and text.endswith(data["body"]))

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

    def test_refusal_with_a_rule_pointer_carries_the_rule(self):
        """Leva 109: a mensagem já dizia rules/checks.json#forms e parava ali; o Mestre abriu JSON de regra à mão 544 vezes
        em 46 sessões de jogo (o `engine rules` 48). A recusa traz o como do bloco; sem doc nem bloco, nada."""
        out = cli("check", "demo_roa", "--actor", "pc_rudi", "--skill", "persuasao", "--dc", "15", root=self.root)
        self.assertIn("[DC_WRONG_FORM]", out.stderr)
        self.assertIn("📚 rules/checks.json#forms: antes do dado, quem resiste?", out.stderr)
        self.assertIn("(inteiro: engine rules rules/checks.json#forms)", out.stderr)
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
        self.assertEqual((data["sheets"], data["table_rules"], data["gm"], data["dna"]), ([], [], [], []))

    def test_find_reaches_everything_the_table_holds(self):
        """Achado do autor, leva 109: o `find` dizia "nada" de Vollständig e Ransōtengai, que estavam na ficha do PC, na
        regra de mesa e na pesquisa de gm/; o Mestre tomava o "nada" por inexistente e inventava. O find lê a ficha, a
        regra de mesa, as seções e os JSON de gm/ (sem rascunho de turno) e o DNA."""
        camp = self.root / "campaigns/demo_roa"
        (camp / "gm/research").mkdir(parents=True, exist_ok=True)
        (camp / "gm/research/obra.md").write_text("# Obra\n\n## 1. Poderes\n\n### 1.6 Base\n- **Ransōtengai:** fios movem o corpo.\n",
                                                 encoding="utf-8")
        (camp / "gm/assinaturas.json").write_text(json.dumps({"Ransōtengai Maior": {"som": "estalo de fio"}}), encoding="utf-8")
        (camp / "gm/T000099_pieces.txt").write_text("Ransōtengai rascunho", encoding="utf-8")
        (camp / "gm/T000099_narrative.md").write_text("Ransōtengai no rascunho", encoding="utf-8")
        (camp / "gm/_t26_narr.md").write_text("Ransōtengai no rascunho do Grok", encoding="utf-8")  # leva 132, don_asura
        (camp / "gm/.tmp-pieces.md").write_text("Ransōtengai no rascunho com o nome certo", encoding="utf-8")
        (camp / "world/table_rules.json").write_text(json.dumps({"rules": [{"id": "TR0001", "text": "Ransotengai só por treino."}]}),
                                                     encoding="utf-8")
        pc = camp / "entities/characters/pc_rudi.json"
        sheet = json.loads(pc.read_text(encoding="utf-8"))
        sheet["profile"]["notes"] = "Aprende o Ransōtengai com a avó."
        pc.write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
        dna = camp / "memory/narration_dna.md"
        dna.write_text(dna.read_text(encoding="utf-8") + "\n- T9: o Ransōtengai range como corda.\n", encoding="utf-8")
        out = cli("find", "demo_roa", "Ransōtengai", "--json", root=self.root)
        data = json.loads(out.stdout)["data"]
        self.assertEqual([(s["id"], s["key"]) for s in data["sheets"]], [("pc_rudi", "profile.notes")])
        self.assertEqual([r["id"] for r in data["table_rules"]], ["TR0001"])  # sem acento casa com acento
        self.assertEqual(sorted(g["see"] for g in data["gm"]), ["gm/assinaturas.json#Ransōtengai Maior.som", "gm/research/obra.md §1.6"])
        self.assertEqual(len(data["dna"]), 1)
        text = cli("find", "demo_roa", "Ransōtengai", root=self.root).stdout
        self.assertIn("gm/research/obra.md §1.6 · Ransōtengai:** fios movem o corpo.", text)  # a seção e o trecho certos
        self.assertNotIn("nada no ledger", text)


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


    def test_the_cast_turn_lists_what_an_adult_npc_is_born_with(self):
        """Piloto cego 2 (PC2-20261112-03): o 1º lote do elenco caía inteiro em PORTRAIT_MARKS, OUTFIT_MISSING e NPC_NO_PURSE."""
        other = cli("turn", "new", "demo_roa", "--input", "olhar o mercado", "--type", "social.talk", root=self.root).stdout
        self.assertIn("📝", other)
        self.assertNotIn("👥", other)
        cli("turn", "discard", "demo_roa", re.search(r"📝 (T\d+)", other).group(1), root=self.root)
        out = cli("turn", "new", "demo_roa", "--type", "creation.npc", root=self.root).stdout
        self.assertIn("👥 NPC adulto nasce com profile.marks", out)
        self.assertIn("rules/economy.json#npc_money", out)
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

    def test_proper_name_and_glued_phrase_reach_the_table_card(self):
        """Leva 109, medido na dante: "Qual Kreis" (o "qual" é palavra comum) e "Qualkreis" nunca acendiam o 📎, nem um nome
        sozinho ("Pernida, traga o núcleo"); por palavra solta, o radical comum ("rei", "alma") acendia o Auswählen em 21 de
        173 falas. Frase inteira, nome próprio basta; o cartão vem na saída e, repetido do turno anterior, só o ponteiro."""
        from engine.campaign import Campaign

        camp = self.root / "campaigns/demo_roa"
        (camp / "gm").mkdir(exist_ok=True)
        (camp / "gm/obra.md").write_text("# Obra\n\n## 1. Poderes\n\nTexto.\n", encoding="utf-8")
        (camp / "gm/index.json").write_text(json.dumps({"situations": [
            {"when": "Qual Kreis, Sankt Bogen", "see": ["gm/obra.md §1"], "card": "Qual Kreis: pilares em círculo."},
            {"when": "Pernida, nervos", "see": ["gm/obra.md §1"], "card": "Pernida fala curto."},
            {"when": "Auswählen, distribuição da alma, Rei Quincy, cura", "see": ["gm/obra.md §1"]}]}), encoding="utf-8")
        with mock.patch.dict(os.environ, {"RPG_ROOT": str(self.root)}):
            c = Campaign.open("demo_roa")
            hit = lambda t: [e["when"].split(",")[0] for e in lookup.table_hits(c, t)]  # noqa: E731
            self.assertEqual(hit("Qualkreis! Nas cinco."), ["Qual Kreis"])
            self.assertEqual(hit("Qual Kreis de novo"), ["Qual Kreis"])
            self.assertEqual(hit("Pernida, traga o núcleo."), ["Pernida"])
            self.assertEqual(hit("Pedir ao pai, Rei das Almas, um momento; tomar o poder da conversa."), [])
            self.assertEqual(hit("Uso a cura nele."), [])  # palavra comum sozinha não basta
            self.assertEqual(hit("Nada de Auswählen hoje."), ["Auswählen"])
        out = cli("turn", "new", "demo_roa", "--input", "Qualkreis nas cinco!", root=self.root).stdout
        self.assertIn("📎 Da mesa (vence a obra; campaigns/<c>/gm/index.json): Qual Kreis: pilares em círculo.", out)
        self.assertIn("fonte, para o detalhe: campaigns/demo_roa/gm/obra.md §1", out)
        tid = re.search(r"📝 (T\d+)", out).group(1)
        cli("turn", "add", "demo_roa", "set", "intent.type", "meta.config", root=self.root)
        cli("turn", "add", "demo_roa", "set", "narrative", "OOC: nota.", root=self.root)
        res = cli("apply", "demo_roa", tid, root=self.root)
        self.assertIn("aplicado", res.stdout, res.stderr)
        out = cli("turn", "new", "demo_roa", "--input", "Qual Kreis de novo", root=self.root).stdout
        self.assertIn(f"📎 O mesmo material do {tid}", out)
        self.assertNotIn("pilares em círculo", out)
        self.assertEqual(self.card_warnings(), [])
        (camp / "gm/index.json").write_text(json.dumps({"situations": [{"when": "Pernida", "card": "x" * 701}]}), encoding="utf-8")
        self.assertEqual(len(self.card_warnings()), 1)

    def test_table_turn_new_is_lean(self):
        """Leva 110, medido na dante e na klein: um turn new --type meta.config imprimia ~7 KB de cena (régua, patrono,
        alma, fixos, 🫂, 🏠, dívidas) para um ajuste de mesa. No meta só fica o 📎, que o ajuste pode tocar."""
        camp = self.root / "campaigns/demo_roa"
        (camp / "gm").mkdir(exist_ok=True)
        (camp / "gm/obra.md").write_text("# Obra\n\n## 1. Poderes\n\nTexto.\n", encoding="utf-8")
        (camp / "gm/index.json").write_text(json.dumps({"situations": [
            {"when": "Qual Kreis", "see": ["gm/obra.md §1"], "card": "Qual Kreis: pilares em círculo."}]}), encoding="utf-8")
        play = cli("turn", "new", "demo_roa", "--input", "Qual Kreis", root=self.root).stdout
        self.assertIn("📏", play)
        cli("turn", "discard", "demo_roa", re.search(r"📝 (T\d+)", play).group(1), root=self.root)
        meta = cli("turn", "new", "demo_roa", "--input", "OOC: o Qual Kreis da mesa", "--type", "meta.config", root=self.root).stdout
        self.assertIn("📎", meta)
        self.assertIn("🗂️ Turno de mesa", meta)
        for mark in ("📏", "🫂", "🏠", "📌", "🎁"):
            self.assertNotIn(mark, meta)
        self.assertLess(len(meta), len(play) / 2)
        ooc = cli("turn", "add", "demo_roa", "set", "narrative", "OOC: nota.", root=self.root)
        self.assertNotIn("NARRATION", ooc.stdout + ooc.stderr)  # o OOC de uma linha não é narração de cena

    def test_activity_seeds(self):
        """Leva E (SIM-20261113-01): as doze sementes de atividade (rules/seeds.json) chegam no turn new quando a fala do jogador
        está no assunto, uma por turno, só com os meios do PC, e não se repetem no turno seguinte."""
        from engine.campaign import Campaign

        c = Campaign(self.root / "campaigns/demo_roa")
        seeds = c.universe.rules("seeds")["seeds"]
        self.assertEqual([e["id"] for e in seeds], [f"C{i:02d}" for i in range(1, 13)])
        for e in seeds:
            for k in ("title", "when", "situacao", "escolhas", "entrega", "persistir", "abre"):
                self.assertTrue(str(e.get(k) or "").strip(), (e["id"], k))
            self.assertLessEqual(len(lookup.seed_card(e)), lookup.CARD_MAX, e["id"])
        pc = c.character(c.meta["player_character"])
        hit = lambda t: (lookup.seed_hit(c, t, pc) or {}).get("id")  # noqa: E731
        self.assertEqual(hit("Analiso o material do lote: a composição parece diferente"), "C01")
        self.assertEqual(hit("Vou ensinar o aprendiz, mostrar como se faz"), "C07")
        self.assertEqual(hit("A ponte caiu! Salvar a carga e a menina ao mesmo tempo"), "C12")
        self.assertIsNone(hit("Peço uma cerveja e olho a praça"))
        self.assertIsNone(hit("O Festival da Colheita começa: o despertar"))  # C10 só com mechanics.awakens
        data = json.loads(cli("turn", "new", "demo_roa", "--input", "Analiso o material do lote: a composição parece diferente",
                              "--json", root=self.root).stdout)["data"]  # o driver --json não o via (leva E LE-02)
        self.assertIn("🌱 Semente C01", data["briefing"])
        cli("turn", "discard", "demo_roa", data["turn"], root=self.root)
        first = cli("turn", "new", "demo_roa", "--input", "Vou ensinar o aprendiz, mostrar como se faz", root=self.root).stdout
        self.assertIn("🌱 Semente C07", first)
        tid = re.search(r"📝 (T\d+)", first).group(1)
        cli("turn", "add", "demo_roa", "set", "intent.type", "meta.config", root=self.root)
        cli("turn", "add", "demo_roa", "set", "narrative", "OOC: nota.", root=self.root)
        self.assertIn("aplicado", cli("apply", "demo_roa", tid, root=self.root).stdout)
        again = cli("turn", "new", "demo_roa", "--input", "Sigo a ensinar o aprendiz, mostrar como se faz", root=self.root).stdout
        self.assertNotIn("🌱", again)

    def card_warnings(self) -> list:
        out = json.loads(cli("validate", "demo_roa", "--json", root=self.root).stdout)
        return [w for w in out["warnings"] if w["code"] == "TABLE_CARD"]


class TableDueTest(SandboxCase):
    """don_asura T000108 (TNS-20261114-01): a análise da carcaça concluiu por iniciativa do Sábio, sem estar na fala do jogador,
    e o Fator Dragão que o cartão manda dar no mesmo turno não entrou."""

    def setUp(self):
        super().setUp()
        (self.c.root / "gm").mkdir(exist_ok=True)
        (self.c.root / "gm/index.json").write_text(json.dumps({"situations": [
            {"when": "carcaça do lobo, analisar a carcaça, Estômago", "see": ["gm/x.md"], "card": "dar a pelagem",
             "delivers": [{"target": "pc_ana", "path": "abilities.traits", "id": "pelagem"}]}]}), encoding="utf-8")

    def due(self, **fields):
        return [w for w in self.play(**fields)["warnings"] if w["code"] == "TABLE_DUE"]

    def test_the_turn_that_touches_the_subject_checks_the_delivery(self):
        self.assertEqual(self.due(resolution="Ana conversa na praça."), [])
        hit = self.due(resolution="Ana conversa; o Sábio conclui por conta própria: analisar a carcaça do lobo no Estômago.")
        self.assertEqual(len(hit), 1)
        self.assertIn("dar a pelagem", hit[0]["message"])
        given = {"by": "gm", "op": "append", "file": "entities/characters/pc_ana.json", "path": "abilities.traits",
                 "value": {"id": "pelagem", "name": "Pelagem", "kind": "minor", "effect": "pelo de lobo", "narrative_only": True}}
        self.assertEqual(self.due(resolution="analisar a carcaça do lobo no Estômago", state_changes=[given]), [])


if __name__ == "__main__":
    unittest.main()
