"""Contrato do workspace: qualquer agente compatível descobre e joga.

Regras: AGENTS.md é o contrato agnóstico e CLAUDE.md só o importa;
skills no padrão aberto (.agents/skills, .claude/skills é link); o engine
usa só a biblioteca padrão; a CLI fala JSON; a campanha de exemplo é
válida; o engine não depende de Mushoku Tensei (outro universo funciona).
"""

from __future__ import annotations

import ast
import json
import os
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

from support import REPO, SandboxCase

from engine import memory
from engine.campaign import Campaign
from engine.newcamp import new_campaign
from engine.validate import validate_campaign


def cli(*args, root=None):
    env = dict(os.environ)
    if root:
        env["RPG_ROOT"] = str(root)
    out = subprocess.run([sys.executable, "-m", "engine", *args], cwd=REPO, env=env, capture_output=True, text=True, encoding="utf-8", timeout=60)
    return out


# Orçamento das regras que o DM lê, em bytes UTF-8: o tamanho depois da poda de 2026-10-16 + ~5%
# (git show 1f9db2e:dev/plano_poda.md). Mais instrução, menos cumprimento (IFScale).
RULE_BUDGET = {
    "AGENTS.md": 13300, "gm/canon_and_sources.md": 3000, "gm/character_creation.md": 8700, "gm/checklist.md": 2700,
    "gm/combat.md": 8800, "gm/dice.md": 7300, "gm/oracle.md": 7700, "gm/governance.md": 3900, "gm/domain.md": 6500,
    "gm/knowledge.md": 2400, "gm/memory.md": 2700, "gm/narration_review.md": 4300, "gm/patron.md": 5400, "gm/README.md": 1650,
    "gm/save_and_resume.md": 5200, "gm/state_changes.md": 4900, "gm/time_and_world.md": 5500, "gm/turn.md": 2000,
    "agents/_template.md": 500, "agents/gm_orchestrator.md": 2100, "agents/narrator.md": 2400, "agents/npc.md": 2800,
    "agents/README.md": 1600, "agents/rules.md": 3300, "agents/world.md": 2300,
    ".agents/skills/fechar/SKILL.md": 1300, ".agents/skills/retomar/SKILL.md": 1100,
    ".agents/skills/rpg-combat/SKILL.md": 3200, ".agents/skills/rpg-domain/SKILL.md": 1900,
    ".agents/skills/rpg-end-session/SKILL.md": 2300, ".agents/skills/rpg-npc-act/SKILL.md": 2400,
    ".agents/skills/rpg-patron/SKILL.md": 2000, ".agents/skills/rpg-resume/SKILL.md": 1600,
    ".agents/skills/rpg-start-campaign/SKILL.md": 2800, ".agents/skills/rpg-turn/SKILL.md": 6900,
    ".agents/skills/rpg-world-tick/SKILL.md": 2300, "universes/mushoku_tensei/policies/content.md": 8400,
    "universes/mushoku_tensei/policies/erros_canonicos.md": 8700,
    "universes/mushoku_tensei/policies/gm_conduct.md": 9260,
    "universes/mushoku_tensei/policies/npc_conduct.md": 3900,
    "universes/mushoku_tensei/policies/narration.md": 15140, "engine/README.md": 30200,
}
# leva 45 (2026-10-27): reação com estímulo, patrono por gatilho e ponytail fora do jogo; o autor aceita subir o teto
# quando cortar arrisca perder regra viva (narration.md já estava a 86 bytes do dele). Leva 53 (2026-11-01): a quebra de
# governance.md (+ domain.md) e gm_conduct.md (+ npc_conduct.md) sobe o que os títulos e ponteiros pedem (+310, OK do autor)
# 2026-11-10 (don_asura T000008–T000009): o autor pede a regra inteira, sem enxugar («não precisa enxugar se for resolver
# de vez»): content.md 8400 (o mamilo de verdade) e narration.md 15100 (o PC que conversa)
RULE_TOTAL = 209_550  # 2026-11-23: o bloco do autor saiu do AGENTS.md para agents/author_profile.json; leva 130: +2 KB para gm/limite_do_modelo.md (saiu na leva 183: a folga fica para regra nova); leva 132: +50 para "nem lê engine/" (AGENTS §2, autor)
# Caminho quente: o que entra em toda conversa de jogo (AGENTS.md §3, skill rpg-turn). Leva 73: 43,3 -> 38,1 KB com o
# protocolo do turno numa versão só (era AGENTS §6 + rpg-turn + gm/turn.md); sobe só com o OK do autor.
HOT_PATH = ("AGENTS.md", ".agents/skills/rpg-turn/SKILL.md", "gm/turn.md",
            "universes/mushoku_tensei/policies/narration.md", "agents/narrator.md")
HOT_TOTAL = 39_200  # 2026-11-23: o perfil do autor vence a DNA, citado no AGENTS.md e no passo de narrar (OK do autor)


def rule_sizes():
    files = [REPO / "AGENTS.md", *REPO.glob("gm/*.md"), *REPO.glob("agents/*.md"), *REPO.glob(".agents/skills/*/SKILL.md"),
             *REPO.glob("universes/*/policies/*.md"), REPO / "engine" / "README.md"]
    return {p.relative_to(REPO).as_posix(): len(p.read_text(encoding="utf-8").encode("utf-8")) for p in files}


def repeated_sentences(texts: dict, min_words: int = 12) -> dict:
    """Frase de regra (12+ palavras, sem acento, caixa nem marcação) que aparece em mais de um arquivo. Comando do
    engine citado é ponteiro, não regra."""
    from engine.rules import fold

    seen: dict = {}
    for name, text in texts.items():
        for s in re.split(r"(?<=[.;:!?])\s+|\s-\s", re.sub(r"\s+", " ", re.sub(r"[`*_>#|]", " ", fold(text)))):
            words = s.split()
            if len(words) >= min_words and not s.startswith("python3 -m engine"):
                seen.setdefault(" ".join(words), set()).add(name)
    return {s: sorted(f) for s, f in seen.items() if len(f) > 1}


def over_budget(sizes):
    bad = [f"{p}: {n} > {RULE_BUDGET.get(p, 0)} bytes" for p, n in sorted(sizes.items()) if n > RULE_BUDGET.get(p, 0)]
    if sum(sizes.values()) > RULE_TOTAL:
        bad.append(f"total: {sum(sizes.values())} > {RULE_TOTAL} bytes")
    hot = sum(sizes.get(p, 0) for p in HOT_PATH)
    if hot > HOT_TOTAL:
        bad.append(f"caminho quente: {hot} > {HOT_TOTAL} bytes")
    return bad


class ContractFilesTest(unittest.TestCase):
    def test_rule_files_stay_within_budget(self):
        self.assertEqual(over_budget(rule_sizes()), [], "regra nova substitui ou muda de lugar; arquivo novo de regra "
                                                         "entra em RULE_BUDGET com o OK do autor")

    def test_budget_flags_growth_and_unbudgeted_files(self):
        self.assertEqual(over_budget({"AGENTS.md": 100, "gm/turn.md": 100}), [])
        bad = over_budget({"AGENTS.md": RULE_BUDGET["AGENTS.md"] + 1, "gm/novo.md": 10})
        self.assertEqual(len(bad), 2, bad)
        at_ceiling = over_budget({p: n for p, n in RULE_BUDGET.items()})  # todo arquivo no teto estoura os dois totais
        self.assertEqual([b.split(":")[0] for b in at_ceiling], ["total", "caminho quente"], at_ceiling)
        hot = {p: RULE_BUDGET[p] for p in HOT_PATH}  # cada arquivo no teto dele, a soma acima do caminho quente
        self.assertEqual(over_budget(hot), [f"caminho quente: {sum(hot.values())} > {HOT_TOTAL} bytes"])


    def test_each_rule_has_one_source(self):
        """Crítica (e) da revisão de 2026-10-17: a mesma regra escrita em vários arquivos diverge com o tempo. Cada frase de
        regra vive num arquivo; os outros apontam para ele (a poda de 1f9db2e tirou o grosso)."""
        files = rule_sizes()
        self.assertEqual(repeated_sentences({p: (REPO / p).read_text(encoding="utf-8") for p in files}), {})
        rule = "Ao afirmar algo do mundo, cite o registro ou o invariante do cânone com o id dele, sempre."
        self.assertEqual(len(repeated_sentences({"a.md": rule, "b.md": f"Intro. **{rule}**"})), 1)
        self.assertEqual(repeated_sentences({"a.md": rule, "b.md": "python3 -m engine train <c> --actor x " * 3}), {})

    def test_campaign_commit_survives_the_per_table_cursor(self):
        """Cursor por mesa: depois que o engine tira o RETOMAR.md da raiz,
        `git add campaigns/<c> RETOMAR.md` falha (pathspec sem arquivo). Nenhuma regra ensina essa forma."""
        docs = [REPO / "AGENTS.md", *REPO.glob("gm/*.md"), *REPO.glob(".agents/skills/*/SKILL.md")]
        bad = [p.relative_to(REPO).as_posix() for p in docs if "git add campaigns/<c> RETOMAR.md" in p.read_text(encoding="utf-8")]
        self.assertEqual(bad, [])

    def test_agents_md_is_the_lean_contract(self):
        text = (REPO / "AGENTS.md").read_text(encoding="utf-8")
        self.assertLessEqual(len(text.splitlines()), 320, "AGENTS.md deve continuar enxuto (detalhe vai para gm/ e docs/)")
        for must in ("python3 -m engine", "RETOMAR.md", "narrativa não é a fonte da verdade"):
            self.assertIn(must.lower(), text.lower(), must)

    def test_cited_engine_codes_exist(self):
        """Regra que promete uma trava do engine cita um código que ele emite. O tutor virou bônus em 6be0e48
        (TUTOR_REQUIRED → PROMOTION_FEAT) e o erros_canonicos.md seguiu garantindo a trava velha (revisão 2026-10-16)."""
        engine_src = "".join(p.read_text(encoding="utf-8") for p in (REPO / "engine").glob("*.py"))
        sources = " ".join(p.name for p in REPO.glob("universes/*/source/*"))  # MUSHOKU_TENSEI_LORE_* é nome de arquivo
        docs = [REPO / "AGENTS.md", *REPO.glob("gm/*.md"), *REPO.glob("agents/*.md"), *REPO.glob(".agents/skills/*/SKILL.md"),
                *REPO.glob("docs/*.md"), REPO / "engine" / "README.md", *REPO.glob("universes/*/policies/*.md"),
                *REPO.glob("universes/*/rules/*.json")]
        ghosts = {}
        for doc in docs:
            for code in set(re.findall(r"`([A-Z][A-Z0-9]+(?:_[A-Z0-9]+)+)`", doc.read_text(encoding="utf-8"))):
                if f'"{code}"' not in engine_src and code not in sources:
                    ghosts.setdefault(code, []).append(doc.relative_to(REPO).as_posix())
        self.assertEqual(ghosts, {})

    def test_explicit_play_request_beats_dev_cursor(self):
        """AGENTS §2: /novo e /continuar <id> são MODO JOGO mesmo com RETOMAR.md em DESENVOLVIMENTO."""
        text = (REPO / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("é **MODO JOGO** mesmo contra o cursor", text)
        self.assertIn("`/novo`", text)

    def test_claude_md_redirects_to_agents_md(self):
        first = (REPO / "CLAUDE.md").read_text(encoding="utf-8").splitlines()[0].strip()
        self.assertEqual(first, "@AGENTS.md")

    def test_skills_follow_the_open_standard(self):
        skills_dir = REPO / ".agents" / "skills"
        link = REPO / ".claude" / "skills"
        # no Windows sem privilégio de symlink, a junção de diretório é o link equivalente
        is_link = link.is_symlink() or (hasattr(link, "is_junction") and link.is_junction())
        if is_link or link.exists():  # o link é local (fora do git): clone sem o Claude Code não o tem
            self.assertTrue(is_link, ".claude/skills deve ser link (ou junção, no Windows) para .agents/skills")
            self.assertEqual(link.resolve(), skills_dir.resolve())
        names = sorted(p.name for p in skills_dir.iterdir() if p.is_dir())
        self.assertGreaterEqual(len(names), 5)
        for name in names:
            text = (skills_dir / name / "SKILL.md").read_text(encoding="utf-8")
            m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
            self.assertIsNotNone(m, f"{name}: sem frontmatter")
            front = dict(line.split(":", 1) for line in m.group(1).splitlines() if ":" in line)
            self.assertEqual(front.get("name", "").strip(), name)
            self.assertGreater(len(front.get("description", "").strip()), 30, name)

    def test_every_skill_named_in_agents_md_exists(self):
        text = (REPO / "AGENTS.md").read_text(encoding="utf-8")
        for name in set(re.findall(r"\brpg-[a-z-]+[a-z]\b", text)):
            self.assertTrue((REPO / ".agents" / "skills" / name / "SKILL.md").exists(), name)

    def test_every_test_file_is_in_the_readme(self):
        """tests/README.md diz o que cada arquivo protege; sem esta checagem a tabela cobria 14 de 31 (2026-10-27)."""
        def missing(readme: str, files) -> list[str]:
            return [p.name for p in files if f"`{p.name}`" not in readme]
        files = sorted((REPO / "tests").glob("test_*.py"))
        self.assertEqual(missing("| Combate | `test_combat.py` | … |", [Path("test_combat.py"), Path("test_war.py")]),
                         ["test_war.py"])
        self.assertEqual(missing((REPO / "tests" / "README.md").read_text(encoding="utf-8"), files), [])

    def test_documents_referenced_by_the_goal_exist(self):
        for rel in ("docs/system_audit.md", "docs/architecture.md",
                    "docs/state_format.md", "docs/player_guide.md", "gm/turn.md", "gm/state_changes.md",
                    "agents/narrator.md", "agents/npc.md", "agents/world.md", "agents/rules.md", "agents/gm_orchestrator.md"):
            self.assertTrue((REPO / rel).is_file(), rel)

    def test_all_json_parses(self):
        for base in ("universes", "agents", "campaigns", "templates"):
            for path in (REPO / base).rglob("*.json") if (REPO / base).exists() else []:
                with self.subTest(path=str(path.relative_to(REPO))):
                    json.loads(path.read_text(encoding="utf-8"))

    def test_permissions_contract(self):
        perms = json.loads((REPO / "agents" / "permissions.json").read_text(encoding="utf-8"))
        self.assertEqual(perms["roles"]["narrator"]["write"], [])
        for managed in ("campaign.json", "knowledge/*", "events/*", "turns/*", "memory/*", "dice/*"):
            self.assertIn(managed, perms["engine_managed"])

    def test_engine_uses_only_the_standard_library(self):
        stdlib = set(sys.stdlib_module_names)
        for path in (REPO / "engine").glob("*.py"):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    mods = [a.name.split(".")[0] for a in node.names]
                elif isinstance(node, ast.ImportFrom) and node.level == 0:
                    mods = [(node.module or "").split(".")[0]]
                else:
                    continue
                for mod in mods:
                    self.assertIn(mod, stdlib | {"__future__"}, f"{path.name}: import {mod} fora da biblioteca padrão")

    def test_rules_stay_campaign_agnostic(self):
        for path in (REPO / "universes" / "mushoku_tensei" / "rules").glob("*.json"):
            self.assertNotIn("demo_roa", path.read_text(encoding="utf-8"), path.name)


class DemoCampaignTest(SandboxCase):
    with_campaign = False
    copy_demo = True

    def test_demo_is_valid_and_resumable(self):
        c = Campaign.open("demo_roa")
        rep = validate_campaign(c)
        self.assertTrue(rep.ok, rep.errors)
        data = memory.recap(c)
        self.assertEqual(len(data["scene"]["pending_menu"]["options"]), 5)
        self.assertEqual(data["pending_turns"], [])
        for rel in c.listdir("turns"):
            turn = c.load(rel)
            self.assertEqual(turn["status"], "applied", rel)
            self.assertNotIn("(narrativa gerada", turn["narrative"], f"{rel}: narrativa de placeholder")

    def test_demo_rolls_are_verifiable(self):
        from engine import dice as dice_mod

        c = Campaign.open("demo_roa")
        log = dice_mod.read_log(c.root)
        for rel in c.listdir("turns"):
            for roll in c.load(rel).get("rolls", []):
                if roll.get("source") == "engine":
                    self.assertEqual(log[roll["log_id"]]["dice"], roll["dice"], rel)


class CliTest(SandboxCase):
    with_campaign = False

    def test_cli_end_to_end_with_json_envelope(self):
        out = cli("new", "via_cli", "--pc", "pc_zed", "--json", root=self.root)
        self.assertEqual(out.returncode, 0, out.stderr)
        self.assertTrue(json.loads(out.stdout)["ok"])
        out = cli("validate", "via_cli", "--json", root=self.root)
        env = json.loads(out.stdout)
        self.assertTrue(env["ok"])
        self.assertIn("NO_PC_YET", [w["code"] for w in env["warnings"]])
        out = cli("turn", "new", "via_cli", "--input", "olho em volta", "--type", "explore.search", "--json", root=self.root)
        self.assertEqual(json.loads(out.stdout)["data"]["turn"], "T000001")
        out = cli("apply", "via_cli", "T000001", "--json", root=self.root)
        env = json.loads(out.stdout)
        self.assertFalse(env["ok"])  # ator pc_zed ainda não existe: recusado, nada gravado
        self.assertEqual(out.returncode, 1)
        self.assertIn("REF", [e["code"] for e in env["errors"]])
        self.assertEqual(Campaign.open("via_cli").meta["revision"], 0)
        out = cli("turn", "discard", "via_cli", "T000001", root=self.root)
        self.assertEqual(out.returncode, 0, out.stderr)

    def test_cli_errors_are_envelopes_not_tracebacks(self):
        out = cli("status", "nao_existe", "--json", root=self.root)
        env = json.loads(out.stdout)
        self.assertEqual((env["ok"], env["errors"][0]["code"]), (False, "CAMPAIGN_NOT_FOUND"))
        self.assertNotIn("Traceback", out.stderr)

    def test_cli_broken_turn_json_is_reported(self):
        new_campaign("quebrada", pc="pc_q")
        cli("turn", "new", "quebrada", root=self.root)
        (self.root / "campaigns/quebrada/turns/T000001.json").write_text("{ isto não é json", encoding="utf-8")
        out = cli("apply", "quebrada", "T000001", "--json", root=self.root)
        self.assertEqual(json.loads(out.stdout)["errors"][0]["code"], "BAD_JSON")

    def test_cli_rules_queries(self):
        out = cli("price", "espada_boa", "--region-kind", "continente_demonio", "--json", root=self.root)
        self.assertEqual(json.loads(out.stdout)["data"]["price_copper"], 1560)
        out = cli("canon", "get", "char_perugius", "--json", root=self.root)
        self.assertEqual(json.loads(out.stdout)["data"]["id"], "char_perugius")
        out = cli("roll", "3d6", "--json", root=self.root)
        self.assertTrue(3 <= json.loads(out.stdout)["data"]["roll"]["total"] <= 18)

    def test_time_advance_needs_a_created_pc(self):
        new_campaign("tempo", pc="pc_t")
        out = cli("time", "advance", "tempo", "--days", "3", "--json", root=self.root)
        self.assertIn("POST_STATE_INVALID", [e["code"] for e in json.loads(out.stdout)["errors"]])
        self.assertFalse((self.root / "campaigns/tempo/turns/T000001.json").exists())  # tick recusado não deixa turno


class CliOnLiveCampaignTest(SandboxCase):
    def test_time_advance_and_recap(self):
        out = cli("time", "advance", "teste", "--days", "3", "--note", "viagem curta", "--kind", "time.travel", "--json",
                  root=self.root)
        env = json.loads(out.stdout)
        self.assertTrue(env["ok"], env)
        self.assertEqual(Campaign.open("teste").today(), 162003)
        out = cli("recap", "teste", root=self.root)
        self.assertIn("K450 Primavera 4", out.stdout)
        out = cli("knows", "teste", "npc_carla", "--json", root=self.root)
        beliefs = [i["belief"] for i in json.loads(out.stdout)["data"]["items"]]
        self.assertIn("A patrulha passa pelo vau ao amanhecer", beliefs)
        self.assertEqual(out.stdout.strip().count("\n"), 0)  # leva 132: sem indentação, ~27% menos no contexto do Mestre

    def test_turn_add_help_shows_the_file_route(self):
        """Leva 132: o Grok (PowerShell, sem heredoc) leu o turns.py atrás de como passar as peças; o @arquivo só
        aparecia no `turn --help`."""
        out = cli("turn", "add", "--help", root=self.root)
        self.assertIn("@campaigns/<c>/gm/.tmp-", out.stdout)


class OtherUniverseTest(SandboxCase):
    """O engine é genérico: um universo novo com as mesmas peças funciona sem mudar código."""

    with_campaign = False

    def test_engine_runs_a_universe_without_mushoku_canon(self):
        src = self.root / "universes" / "mushoku_tensei"
        dst = self.root / "universes" / "fantasia_generica"
        shutil.copytree(src / "rules", dst / "rules")
        (dst / "canon").mkdir()
        manifest = json.loads((src / "universe.json").read_text(encoding="utf-8"))
        manifest.update({"id": "fantasia_generica", "name": "Fantasia genérica (teste)", "presets": {}, "source_documents": []})
        (dst / "universe.json").write_text(json.dumps(manifest), encoding="utf-8")
        new_campaign("outro_mundo", universe="fantasia_generica", preset=None, pc="pc_o")
        c = Campaign.open("outro_mundo")
        self.assertEqual(c.universe.id, "fantasia_generica")
        self.assertEqual(c.universe.canon(), {})
        rep = validate_campaign(c)
        self.assertTrue(rep.ok, rep.errors)


class SixRolesTest(unittest.TestCase):
    """P-14 (autor, 2026-12-30: 'geralmente são 6 atributos ... A gente só muda o nome por causa da temática'): todo
    universo tem os seis atributos base, cada papel com um atributo próprio, e a tabela que o Mestre lê
    (rules/attributes.json#roles) bate com o que o engine resolve (universe.json#attribute_aliases)."""

    SIX = ("FOR", "AGI", "VIT", "INT", "SAB", "CAR")

    def test_every_universe_names_the_six_roles_and_the_engine_agrees(self):
        from engine.universe import get_universe
        for manifest in sorted((REPO / "universes").glob("*/universe.json")):
            u = get_universe(manifest.parent.name)
            with self.subTest(universe=u.id):
                roles = u.rules("attributes").get("roles") or {}
                mapped = [(roles.get(r) or {}).get("attribute") for r in self.SIX]
                self.assertEqual(len(set(mapped)), 6, f"{u.id}: os seis papéis com seis atributos próprios ({mapped})")
                for r, a in zip(self.SIX, mapped):
                    self.assertEqual(u.role(r), a, f"{u.id}: o papel {r} da tabela é {a}, o engine resolve {u.role(r)}")
                self.assertEqual(u.attribute("CON"), (roles.get("casting") or {}).get("attribute"),
                                 f"{u.id}: o atributo da conjuração (o --attr CON) da tabela e do engine")
                extra = {e["attribute"] for e in roles.get("extra") or []}
                self.assertEqual(set(u.attributes), set(mapped) | extra, f"{u.id}: atributo da ficha fora dos papéis")
                self.assertIn("rules/attributes.json#roles", json.dumps(u.rules("index")), f"{u.id}: o Mestre acha a tabela")


class EngineWorldWordsTest(unittest.TestCase):
    """Demiurgus T-034: o engine roda dois mundos; o nome de mundo (o recurso, a instituição, gente e lugar do MT) vem do
    universo (universe.json#resource, rules/…), nunca do código. A lista guarda o que já estava (compatibilidade): ela só
    desce. O vocabulário do estado (stats.mana, mana_cost, MANA_*, o monster.guild_rank) é do engine e fica de fora."""

    WORDS = (r"\bmana\b|\bguild|\bguilda|\btouki|mushoku|\basura\b|\bmilis|\branoa|\brudeus|\broxy\b|\beris\b|sylphie|orsted|"
             r"laplace|hitogami|greyrat|raphael|veldora|tensura|bleach|quincy|migurd|superd|deus exterior")
    VOCAB = (r"stats\.mana|\.get\(\"mana\"\)|\[\"mana\"\]|\"mana\":|mana_cost|mana_categories|MANA_|mana_pressure|"
             r"\bmana\.(current|max|control|stock|category)|\bguild_rank\w*")
    COMPAT = {"apply.py": 9, "apply_domain.py": 7, "apply_memory.py": 8, "apply_narrative.py": 3, "apply_npc.py": 1,
              "apply_sheet.py": 18, "checks.py": 7, "cli.py": 18, "combat.py": 26, "domain.py": 5, "festival.py": 4,
              "genealogy.py": 9, "grimoire.py": 7, "magic.py": 23, "memory.py": 3, "narration.py": 3, "newcamp.py": 1,
              "outside_powers.py": 2, "rules.py": 17, "sm_rules.py": 14, "universe.py": 2, "validate.py": 38, "world.py": 6}

    @classmethod
    def count(cls, text: str) -> int:
        return len(re.findall(cls.WORDS, re.sub(cls.VOCAB, "", text), re.I))

    def test_no_new_world_word_in_the_engine(self):
        got = {p.name: n for p in sorted((REPO / "engine").glob("*.py")) if (n := self.count(p.read_text(encoding="utf-8")))}
        self.assertEqual(got, self.COMPAT, "palavra de mundo nova no engine: o nome vem do universo (universe.json#resource, "
                                           "rules/…); se a contagem caiu, baixe a lista")

    def test_the_count_catches_a_new_word(self):
        self.assertEqual(self.count('raise EngineError("X", f"custo {cost} mana")'), 1)  # o caso que reprova
        self.assertEqual(self.count('p = stats.mana.current; MANA_INSUFFICIENT'), 0)


class BaseLayerTest(SandboxCase):
    """Demiurgus T-017: universes/_base/rules é a regra do engine sem mundo; todo universo herda e só troca números e
    nomes (fusão por chave em Universe.rules, o universo vence; o pai do ``extends`` entre os dois)."""

    with_campaign = False

    def _universe(self, uid: str, rules: dict, **manifest) -> None:
        d = self.root / "universes" / uid
        (d / "rules").mkdir(parents=True)
        (d / "canon").mkdir()
        for name, body in rules.items():
            (d / "rules" / f"{name}.json").write_text(json.dumps(body), encoding="utf-8")
        (d / "universe.json").write_text(json.dumps({"id": uid, "name": uid, "attributes": ["FOR"], **manifest}), encoding="utf-8")

    def test_every_attribute_mapping_cites_its_source(self):
        """DEV-20261201-SL-14: a Vontade do SL lia INT sob uma fonte da tabela inteira, sem decisão do autor. Cada perícia e
        cada disputa que escolhe atributo cita a própria fonte (cânone, decisão do autor ou o RPG de onde veio) ou se marca
        provisional, com a pendência na triagem do Demiurgus."""
        from engine.universe import Universe
        for d in sorted((REPO / "universes").iterdir()):
            if d.name.startswith("_") or not (d / "universe.json").exists():
                continue
            checks = Universe(d.name, REPO / "universes").rules("checks")
            for block in ("skills", "contests"):
                for key, e in (checks.get(block) or {}).items():
                    if isinstance(e, dict) and ("attribute" in e or "attributes" in e):
                        self.assertTrue(e.get("source") or e.get("provisional"), f"{d.name} checks.json#{block}.{key}")

    def test_mt_reads_the_base_block(self):
        from engine.universe import Universe
        u = Universe("mushoku_tensei", self.root / "universes")
        self.assertIn("escort", u.rules("economy"))  # subiu para _base/rules/economy.json; o MT lê fundido
        self.assertIn("coins", u.rules("economy"))  # o que é do MT continua no MT

    def test_each_block_lives_in_one_layer(self):
        """Cada regra vive num arquivo só: a mesma folha na base e no MT seria cópia que diverge. O bloco pode morar nas
        duas camadas por subchave (decisão do autor de 2026-11-29, P-05/P-06: a base tem as limpas, o MT as dele)."""
        def overlap(a: dict, b: dict, at: str = "") -> set:
            return {x for k in set(a) & set(b) for x in (overlap(a[k], b[k], f"{at}{k}.")
                    if isinstance(a[k], dict) and isinstance(b[k], dict) else {at + k})}

        base = REPO / "universes" / "_base" / "rules"
        for p in base.glob("*.json"):
            mt = REPO / "universes" / "mushoku_tensei" / "rules" / p.name
            both = overlap(json.loads(p.read_text(encoding="utf-8")), json.loads(mt.read_text(encoding="utf-8"))) - {"source"}
            self.assertEqual(both, set(), p.name)

    def test_clean_fame_and_patron_keys_live_in_the_base(self):
        """P-05/P-06 (2026-11-29): a fama e as 8 chaves limpas do patrono sobem à base; o Naruto as lê e não lê o que é do MT
        (a Dádiva, o saber pela mana, o Deus Dragão, o lugar do patrono)."""
        from engine.universe import Universe
        base = json.loads((REPO / "universes" / "_base" / "rules" / "origins.json").read_text(encoding="utf-8"))
        self.assertIn("closing", base["patron"])
        naruto, mt = (Universe(u).rules("origins")["patron"] for u in ("naruto", "mushoku_tensei"))
        self.assertTrue({"design", "dials", "asked_blessings", "closing"} <= set(naruto))
        self.assertFalse({"gift", "knows", "knows_dragon_god", "state"} & set(naruto))
        self.assertTrue({"gift", "knows", "closing"} <= set(mt))
        self.assertIn("metrics", json.loads((REPO / "universes" / "_base" / "rules" / "social.json").read_text(encoding="utf-8"))["fame"])
        self.assertEqual(Universe("naruto").rules("social")["fame"]["anomaly_reaction"]["renome_threshold"], 60)

    def test_universe_wins_by_key_and_extends_sits_between(self):
        from engine.universe import Universe
        base = self.root / "universes" / "_base" / "rules" / "economy.json"
        data = json.loads(base.read_text(encoding="utf-8"))
        data["escort"] = {"a": 1, "b": {"c": 2, "d": 3}}
        base.write_text(json.dumps(data), encoding="utf-8")
        self._universe("pai", {"economy": {"escort": {"b": {"c": 20}}, "so_pai": 1}})
        self._universe("filho", {"economy": {"escort": {"b": {"d": 30}}}}, extends="pai")
        got = Universe("filho", self.root / "universes").rules("economy")
        self.assertEqual(got["escort"], {"a": 1, "b": {"c": 20, "d": 30}})
        self.assertEqual(got["so_pai"], 1)
        self.assertIn("npc_money", got)  # a base inteira chega ao neto

    def test_index_situations_add_up(self):
        from engine.universe import Universe
        (self.root / "universes" / "_base" / "rules" / "index.json").write_text(json.dumps(
            {"situations": [{"when": "base só", "see": []}, {"when": "os dois", "see": ["base"]}]}), encoding="utf-8")
        self._universe("um", {"index": {"situations": [{"when": "os dois", "see": ["um"]}, {"when": "um só", "see": []}]}})
        whens = [s["when"] for s in Universe("um", self.root / "universes").rules("index")["situations"]]
        self.assertEqual(whens, ["os dois", "um só", "base só"])

    def test_rules_pointer_finds_the_base_block(self):
        out = cli("rules", "economy.json#escort", "--json", root=self.root)
        self.assertTrue(json.loads(out.stdout)["data"]["pointer"].startswith("universes/_base/rules/economy.json"))


if __name__ == "__main__":
    unittest.main()


class EverySkillRunsTest(SandboxCase):
    """Leva 378 (achado do DEV shaka_tenshinkage T000054: a Enganação do Naruto tinha "listener": true e o check quebrava com
    AttributeError desde a P-11): toda perícia de todo universo roda no check com uma ficha neutra. Recusa do engine (EngineError)
    é resposta; erro de Python reprova. O listener é a tabela contexto → efeito, nunca bool."""

    with_campaign = False
    EFFECTS = {"advantage", "normal", "disadvantage", "falls"}

    def test_every_skill_of_every_universe_runs_the_check(self):
        from engine import checks
        from engine.errors import EngineError
        from engine.universe import get_universe
        broken, ran = [], {}
        for root in sorted(p for p in (REPO / "universes").iterdir() if (p / "universe.json").exists()):
            uid = root.name
            u = get_universe(uid)
            new_campaign(f"pericias_{uid}", universe=uid, preset=None, pc="pc_teste")
            c = Campaign.open(f"pericias_{uid}")
            sheet = {"id": "pc_teste", "kind": "pc", "status": "alive",
                     "profile": {"name": "Teste", "race": next(iter(u.rules("races").get("races") or {"race_humano": 0})), "sex": "m",
                                 "birth": {"year": -20, "season": "primavera", "day": 1}, "physically_adult": True, "origin": "native",
                                 "appearance": "x", "personality": "", "voice": "", "background": ""},
                     "stats": {"attributes": {a: 10 for a in u.attributes}, "hp": {"current": 50, "max": 50},
                               "mana": {"current": 50, "max": 50, "category": "media", "control": "bom"}, "ac": 20},
                     "abilities": {"disciplines": {}, "sword": {"school": None, "rank": None}, "techniques": [], "traits": []},
                     "inventory": {"carried": [], "equipped": {}}, "money": {"copper": 0}, "location": None, "conditions": []}
            (c.root / "entities" / "characters").mkdir(parents=True, exist_ok=True)
            (c.root / "entities" / "characters" / "pc_teste.json").write_text(json.dumps(sheet, ensure_ascii=False), encoding="utf-8")
            for sid, entry in u.rules("checks")["skills"].items():
                if not isinstance(entry, dict) or "attribute" not in entry:
                    continue
                table = entry.get("listener")
                if "listener" in entry and not (isinstance(table, dict) and table and set(table.values()) <= self.EFFECTS):
                    broken.append(f"{uid}.{sid}: listener {table!r} não é a tabela contexto → efeito ({sorted(self.EFFECTS)})")
                    continue
                dc = "vs:comum" if entry.get("against") == "pessoa" else "mundo:C"
                for heard in [None, *(table or {})]:
                    try:
                        checks.run_check(Campaign.open(f"pericias_{uid}"), "pc_teste", None, dc, skill=sid, listener=heard,
                                         rng=lambda s: 10)
                        ran[uid] = ran.get(uid, 0) + 1
                    except EngineError:
                        pass
                    except Exception as exc:  # o defeito do engine, que a mesa não tem como contornar
                        broken.append(f"{uid}.{sid} (ouvinte {heard}): {type(exc).__name__}: {exc}")
        self.assertEqual(broken, [])
        self.assertEqual(sorted(ran), sorted(p.name for p in (REPO / "universes").iterdir() if (p / "universe.json").exists()))


    def test_the_engine_defect_gives_the_verifiable_roll(self):
        """O check que quebra diz que é defeito do engine e dá o engine roll --turn (o T000054 foi ao tools/roll)."""
        import contextlib
        import io
        from unittest import mock
        from engine import cli
        new_campaign("defeito", universe="naruto", preset=None, pc="pc_teste")
        out = io.StringIO()
        with mock.patch.object(cli.checks, "run_check", side_effect=AttributeError("'bool' object has no attribute 'items'")), \
                contextlib.redirect_stdout(out):
            code = cli.main(["check", "defeito", "--actor", "pc_teste", "--skill", "enganacao", "--dc", "vs:comum", "--turn", "T000003",
                             "--json"])
        err = json.loads(out.getvalue())["errors"][0]
        self.assertEqual((code, err["code"]), (1, "BAD_INPUT"))
        self.assertIn("python3 -m engine roll <expressão> --campaign defeito --turn T000003", err["message"])
        self.assertIn("dev/achados.md", err["message"])

class RuleGateTest(unittest.TestCase):
    """A trava das regras (pedido do autor de 2026-12-30, dev/trava_regras.json): regra ou conta da resolução não muda
    sem o levantamento dos perfis medidos e o OK do autor escritos no diff. O caso que trouxe o achado não basta."""

    GATE = REPO / "dev" / "trava_regras.json"

    def covered(self) -> list[str]:
        gate = json.loads(self.GATE.read_text(encoding="utf-8"))
        return sorted({str(p.relative_to(REPO)).replace(os.sep, "/") for pat in gate["cobertos"] for p in REPO.glob(pat)})

    @staticmethod
    def sha(rel: str) -> str:
        import hashlib
        return hashlib.sha256((REPO / rel).read_bytes()).hexdigest()

    def levantamento_ok(self, ref) -> bool:
        if isinstance(ref, list):  # um '<commit>:<caminho>' por repositório: AgentApollo e AgentApollo-Dev são iguais, os commits não
            return bool(ref) and any(self.levantamento_ok(r) for r in ref)
        if ":" in ref:  # '<commit>:<caminho>' (dev/fluxo-da-leva.md §11: o relatório sai da árvore e fica no git)
            out = subprocess.run(["git", "-C", str(REPO), "show", ref], capture_output=True, text=True)
            text = out.stdout if out.returncode == 0 else ""
        else:
            path = REPO / ref
            text = path.read_text(encoding="utf-8") if path.is_file() and ref.startswith("dev/") else ""
        return any(line.lstrip().startswith("|") for line in text.splitlines())  # a tabela dos perfis medidos

    def test_no_rule_changes_without_survey_and_author_ok(self):
        gate = json.loads(self.GATE.read_text(encoding="utf-8"))
        base = gate["linha_de_base"]["sha256"]
        ok = {}
        for a in gate["aprovados"]:
            words, day = (a.get("ok_do_autor") or {}).get("palavras", ""), (a.get("ok_do_autor") or {}).get("data", "")
            self.assertTrue(words.strip() and re.fullmatch(r"\d{4}-\d{2}-\d{2}", day),
                            f"aprovado de {a.get('arquivo')}: ok_do_autor pede data AAAA-MM-DD e as palavras do autor")
            self.assertTrue(self.levantamento_ok(a.get("levantamento") or ""),
                            f"aprovado de {a.get('arquivo')}: o levantamento '{a.get('levantamento')}' não existe em dev/ "
                            f"(nem como <commit>:<caminho>) ou não tem a tabela dos perfis medidos")
            ok.setdefault(a["arquivo"], set()).add(a["sha256"])
        loose = []
        for rel in self.covered():
            h = self.sha(rel)
            if base.get(rel) != h and h not in ok.get(rel, set()):
                loose.append(f"{rel} (sha256 {h})")
        self.assertFalse(loose, "regra mudada sem levantamento nem OK do autor (dev/trava_regras.json): " + "; ".join(loose) +
                         ". Antes de mudar: levante com os perfis canônicos de cada degrau (não com a ficha da mesa), mostre "
                         "ao autor e espere o OK; depois, um item em 'aprovados': {arquivo, sha256, levantamento, "
                         "ok_do_autor: {data, palavras}}")

    def test_the_gate_covers_every_universe_and_the_resolution_math(self):
        covered = self.covered()
        for u in ("naruto", "mushoku_tensei", "solo_leveling"):
            self.assertIn(f"universes/{u}/rules/checks.json", covered)
        for f in ("rules.py", "checks.py", "combat.py"):
            self.assertIn(f"engine/{f}", covered)
