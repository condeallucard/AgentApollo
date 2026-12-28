"""Fidelidade ao mundo do autor (universes/mushoku_tensei/source/).

Hierarquia: projeto (os arquivos MUSHOKU_TENSEI_*) > obra original (só soma)
> outros RPGs/sistema. Estes testes protegem os pontos onde a obra ou a wiki
já contaminaram o projeto uma vez (88334ff:dev/fidelidade_fonte.md) e as estruturas
do Sistema Mestre que viraram estado e checagem no engine.
"""

from __future__ import annotations

import json
import re
import unittest

from support import PC, REPO, SandboxCase, character, create, op

from engine import canon as canon_mod
from engine import magic, memory
from engine import turns as turns_mod
from engine import turns
from engine.apply import ValidationFailed, apply_turn
from engine.errors import EngineError
from engine.universe import clear_cache, get_universe
from engine.validate import validate_campaign

U = REPO / "universes" / "mushoku_tensei"
SM_SEATS = ["Deus Técnica", "Deus Dragão", "Deus Luta", "Deus Morte", "Deus Espada", "Deus Norte", "posição histórica variável"]
PCF = f"entities/characters/{PC}.json"


def text_of(path):
    return path.read_text(encoding="utf-8")


HAS_SOURCE = (U / "source").is_dir()


class SourceAuthorityTest(unittest.TestCase):
    """O que a obra/wiki já contaminou uma vez não pode voltar."""

    @unittest.skipUnless(HAS_SOURCE, "source/ já retirado (docs/source_coverage.md)")
    def test_source_files_are_the_six_originals(self):
        names = sorted(p.name for p in (U / "source").glob("*.md"))
        self.assertEqual(len(names), 6)
        self.assertTrue(all(n.startswith("MUSHOKU_TENSEI_") for n in names))

    def test_seven_powers_follow_sm_section_4(self):
        if HAS_SOURCE:
            sm = text_of(U / "source" / "MUSHOKU_TENSEI_SISTEMA_MESTRE_v7.md")
            block = sm[sm.index("AS SETE GRANDES POTÊNCIAS"):sm.index("Os três últimos são TÍTULOS VIVOS")]
            for i, post in enumerate(SM_SEATS[:6], 1):
                self.assertRegex(block, rf"{i}\.\s+{post}")
        u = get_universe("mushoku_tensei")
        seats = u.canon_get("org_sete_potencias")["seats"]
        self.assertEqual([s["post"] for s in seats], SM_SEATS)
        self.assertEqual([s["post"] for s in u.rules("social")["seven_powers"]["seats"]], SM_SEATS)
        table = json.loads(text_of(U / "adaptation" / "table_choices.json"))["seats"]
        self.assertEqual([s["post"] for s in table if s.get("seat")], SM_SEATS)
        holders = {s["holder"]: s["seat"] for s in seats}
        for cid, seat in holders.items():
            self.assertEqual(u.canon_get(cid).get("seat"), seat, cid)

    def test_dragon_god_has_no_name_and_no_mission(self):
        rec = get_universe("mushoku_tensei").canon_get("char_deus_dragao")
        self.assertEqual(rec["name"], "O Deus Dragão")
        self.assertIn("sem nome pré-definido", rec["summary"].lower())
        self.assertIn("sem missão", rec["summary"].lower())

    def test_no_hitogami_and_no_obra_names_anywhere_the_agent_reads(self):
        banned = re.compile(r"(?<![_\w])(hitogami|orsted|rudeus|roxy|sylphiette)\b", re.IGNORECASE)
        roots = [U / "canon", U / "rules", U / "policies", U / "templates", REPO / "gm", REPO / "agents", REPO / ".agents"]
        for root in roots:
            for path in root.rglob("*"):
                if path.is_file() and path.suffix in (".json", ".md"):
                    for line in text_of(path).splitlines():
                        negation = re.search(r"(?i)sem hitogami|não existe|removid|nunca existiu|obra_original|blocked_patterns", line)
                        if banned.search(line) and not negation:
                            self.fail(f"{path.relative_to(REPO)}: {line.strip()[:120]}")
        self.assertIsNone(get_universe("mushoku_tensei").canon_get("char_hitogami"))

    def test_every_canon_record_has_layer_and_source(self):
        u = get_universe("mushoku_tensei")
        for cid, rec in u.canon().items():
            layer = rec.get("confidence", rec["_defaults"].get("confidence"))
            self.assertIn(layer, ("project", "obra", "rpg_interpretation"), cid)
            self.assertTrue(rec.get("source"), cid)
            for f in rec.get("facts", []) or []:
                self.assertIn(f.get("confidence", layer), ("project", "obra", "rpg_interpretation"), cid)

    def test_author_decisions_are_world_facts_not_toggles(self):
        u = get_universe("mushoku_tensei")
        preset = u.preset("mundo_pleno_v7")
        self.assertNotIn("active_divergences", preset)
        for cid in ("cosm_deus_exterior", "race_goblin", "race_hobgoblin", "race_ogro", "race_kijin", "race_daemon", "race_meio_daemon"):
            self.assertEqual(u.canon_get(cid).get("confidence", "project"), "project", cid)
        self.assertIn("Fittoa está DE PÉ", u.canon_get("loc_fittoa")["summary"])


class LayerLintTest(SandboxCase):
    with_campaign = False

    def lint_with(self, entry):
        path = self.root / "universes/mushoku_tensei/canon/characters/historicos.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        data["entries"].append(entry)
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        clear_cache()
        return canon_mod.lint(get_universe("mushoku_tensei")).codes()

    def test_obra_fact_contradicting_the_project_is_refused(self):
        codes = self.lint_with({"id": "char_teste", "type": "character", "name": "Teste", "summary": "x", "source": "SM §4",
                                "facts": [{"claim": "O Deus Dragão se chama Orsted", "source": "FW-7P", "confidence": "obra"}]})
        self.assertIn("CANON_CONTRADICTS_PROJECT", codes)

    def test_obra_that_only_adds_is_accepted(self):
        codes = self.lint_with({"id": "char_teste", "type": "character", "name": "Teste", "summary": "x", "source": "SM §4",
                                "facts": [{"claim": "Detalhe que o projeto não cobre", "source": "OBRA (wiki)", "confidence": "obra"}]})
        self.assertEqual(codes, [])

    def test_source_must_match_the_layer(self):
        codes = self.lint_with({"id": "char_teste", "type": "character", "name": "Teste", "summary": "x", "source": "FW-7P"})
        self.assertIn("CANON_SOURCE", codes)  # camada project (padrão) citando a wiki
        codes = self.lint_with({"id": "char_teste2", "type": "character", "name": "Teste", "summary": "x", "source": "SM §4",
                                "facts": [{"claim": "c", "source": "SM §2", "confidence": "obra"}]})
        self.assertIn("CANON_SOURCE", codes)  # camada obra citando o projeto


class EconomyAnchorsTest(SandboxCase):
    def test_sm_24_anchors(self):
        econ = self.u.rules("economy")
        self.assertEqual(econ["coins"]["ouro_asura"]["copper"], 2000)
        self.assertEqual(econ["coins"]["prata"]["copper"], 100)
        self.assertEqual(econ["quest_rewards"]["D"], [10, 50])
        self.assertEqual(econ["quest_rewards"]["E"], [1, 5])
        self.assertEqual(econ["items"]["espada_boa"]["range"], [500, 2000])

    def test_quest_reward_must_fit_the_rank(self):
        self.assert_refused("QUEST_REWARD", state_changes=[op("rules", "set", "quests/quest_ratos.json", "reward.copper", 3000)])
        self.play(state_changes=[op("rules", "set", "quests/quest_ratos.json", "reward.copper", 3000),
                                 op("rules", "set", "quests/quest_ratos.json", "reward_reason", "contrato especial do burgomestre")])

    def test_reclassified_reward_can_be_pending_until_the_quest_closes(self):
        """Achado klein_caelwyn T000056: a quest reclassificada (guild.json#reclassification) era recusada pela faixa
        nova antes de o valor ser negociado em cena. 'reward.pending: true' = a acertar; fechar a quest exige o valor."""
        Q = "quests/quest_ratos.json"
        self.assert_refused("QUEST_REWARD", state_changes=[op("rules", "set", Q, "rank", "C", reason="guilda:npc_bruno; ninho C")])
        self.play(state_changes=[op("rules", "set", Q, "rank", "C", reason="guilda:npc_bruno; ninho C"),
                                 op("rules", "set", Q, "reward.pending", True)])
        self.assert_refused("QUEST_REWARD_PENDING", state_changes=[op("rules", "set", Q, "status", "completed")])
        self.assert_refused("QUEST_REWARD", state_changes=[op("rules", "set", Q, "reward.pending", False)])  # 4 cobres ≠ C
        self.play(state_changes=[op("rules", "set", Q, "reward.copper", 300), op("rules", "set", Q, "reward.pending", False),
                                 op("rules", "set", Q, "status", "completed")])

    def test_guild_quest_is_born_with_its_briefing(self):
        """Recado nº 9 (dante_silbern T000031–T000035): o pedido A saiu em 7 oráculos e 4 turnos, um campo por vez, e a quest
        só foi gravada na aceitação. O papel nasce inteiro (guild.json#quest_card): quest de guilda nova sem briefing é
        recusada; a quest antiga sem briefing segue mudando (test_quest_reward_must_fit_the_rank)."""
        q = {"id": "quest_aranha", "title": "Aranha do labirinto", "type": "guild", "rank": "E", "giver": "npc_bruno",
             "status": "open", "accepted_by": None, "objectives": [{"id": "o1", "text": "abater a aranha", "done": False}],
             "reward": {"copper": 4, "other": []}}
        self.assert_refused("QUEST_NO_BRIEFING", state_changes=[create("rules", "quests/quest_aranha.json", q)])
        self.assert_refused("QUEST_NO_BRIEFING", state_changes=[create("rules", "quests/quest_aranha.json", dict(q, briefing=" "))])
        self.play(state_changes=[create("rules", "quests/quest_aranha.json",
                                        dict(q, briefing="aranha no labirinto oeste; prova: presas e placa bucal; sem prazo"))])

    def test_quest_closed_without_roll_needs_the_art_two_ranks_above(self):
        """Achado klein_caelwyn T000143: "quests C contra um PC Santo, 2+ ranks acima, sem dado"; mas C é Avançado
        (ranks.json#scale_resolution.guild_rank_to_rank), 1 rank abaixo de Santo: pede check com vantagem. Quest concluída
        sem dado do PC só é automática pela arte 2+ ranks acima, gravada em resolved_by, ou sem resistência real."""
        def close(qid, **extra):
            q = {"id": qid, "title": "Ratos no paiol", "type": "guild", "rank": "E", "giver": "npc_bruno", "status": "completed",
                 "accepted_by": PC, "objectives": [{"id": "o1", "text": "limpar o paiol", "done": True}],
                 "progress": {"segments": 1, "filled": 1}, "deadline_day": None, "reward": {"copper": 4, "other": []},
                 "on_fail": "x", "on_ignore": "x", "briefing": "ratos no paiol do moleiro; prova: rabos", **extra}
            res = self.play(state_changes=[create("rules", f"quests/{qid}.json", q)])
            return [w["message"] for w in res["warnings"] if w["code"] == "QUEST_SCALE"]

        self.assertEqual(len(close("quest_a")), 1)  # E = iniciante; água intermediário fica +1
        self.assertIn("agua intermediario fica +1", close("quest_b", resolved_by="agua")[0])
        self.assertEqual(close("quest_c", resolved_by="sem_resistencia"), [])
        self.play(state_changes=[op("rules", "set", f"entities/characters/{PC}.json", "abilities.disciplines.agua", "avancado",
                                    reason="teste")])
        self.assertEqual(close("quest_d", resolved_by="agua"), [])
        self.assertEqual(close("quest_e"), [])  # toda arte da ficha fica 2+ acima: a escala dispensa o nome

    def test_quest_decided_by_dice_in_other_turns_or_by_allies(self):
        """A quest do bosque foi decidida pelos dados do PC no T000092 e no
        T000093, e o fecho foi de aliados com os dados deles; o QUEST_SCALE só olhava o turno que fecha, e o GM gravou
        "sem_resistencia", que não descreve o caso. 'dado:T…' confere os turnos; 'aliados' confere quem rolou ao fechar."""
        from engine import checks

        def close(qid, roller=None, **extra):
            q = {"id": qid, "title": "Ratos no paiol", "type": "guild", "rank": "E", "giver": "npc_bruno", "status": "completed",
                 "accepted_by": PC, "objectives": [{"id": "o1", "text": "limpar o paiol", "done": True}],
                 "progress": {"segments": 1, "filled": 1}, "deadline_day": None, "reward": {"copper": 4, "other": []},
                 "on_fail": "x", "on_ignore": "x", "briefing": "ratos no paiol do moleiro; prova: rabos", **extra}
            tid = self.propose(state_changes=[create("rules", f"quests/{qid}.json", q)])
            if roller:
                checks.run_check(self.c, roller, None, "mundo:E", skill="atletismo", turn=tid, rng=lambda sides: 10)
            return [w["code"] for w in apply_turn(self.c, tid)["warnings"] if w["code"] == "QUEST_SCALE"]

        tid = self.propose()
        checks.run_check(self.c, PC, None, "mundo:E", skill="atletismo", turn=tid, rng=lambda sides: 10)
        apply_turn(self.c, tid)
        self.assertEqual(close("quest_a", resolved_by=f"dado:{tid}"), [])
        self.assertEqual(close("quest_b", resolved_by="dado:T999999"), ["QUEST_SCALE"])
        self.assertEqual(close("quest_c", roller="npc_bruno", resolved_by="aliados"), [])
        self.assertEqual(close("quest_d", resolved_by="aliados"), ["QUEST_SCALE"])  # ninguém rolou ao fechar

        # Achado dante_silbern T000044: a aranha caiu pelos dados de Gerard e Pernida (T000040–T000042), do party da quest;
        # 'dado:T…' só aceitava o PC, e o GM não pode atribuir o golpe ao PC nem rerrolar no balcão.
        tid = self.propose()
        checks.run_check(self.c, "npc_bruno", None, "mundo:E", skill="atletismo", turn=tid, rng=lambda sides: 10)
        apply_turn(self.c, tid)
        self.assertEqual(close("quest_e", resolved_by=f"dado:{tid}", party=[PC, "npc_bruno"]), [])
        self.assertEqual(close("quest_f", resolved_by=f"dado:{tid}"), ["QUEST_SCALE"])  # quem rolou não é do grupo

    def test_long_escort_pays_daily_times_days(self):
        # economy.json#escort: 12 dias de escolta C pagam até 100 × 12, não só os 500 da faixa
        def escort(days):
            return [op("rules", "set", "quests/quest_ratos.json", "rank", "C"),
                    op("rules", "set", "quests/quest_ratos.json", "escort_days", days),
                    op("rules", "set", "quests/quest_ratos.json", "reward.copper", 1200)]
        self.assert_refused("QUEST_REWARD", state_changes=escort(2))
        self.play(state_changes=escort(12))

    def test_hired_by_name_pays_the_fame_with_cap_and_floor(self):
        """Achado dante_silbern T000116: "paga pela fama" sem número, e qualquer reward_reason liberava o preço do contrato
        pelo nome. Decisão do autor (2026-11-05, com o Designer): prêmio pelo renome na região do contratante (0/25/50/100/
        200%), piso no meio da faixa com renome 20+, reputação abaixo de 50 sem prêmio nem piso, a diária também; abaixo do
        piso só quando o PC pede. Ratos C (100–500), contratante na vila, Ana com renome 60 ali: 300–1000."""
        Q = "quests/quest_ratos.json"

        def fame(renome, rep):
            self.reopen().write_now("world/fame.json", {"regions": {"loc_vila": {"renome": renome, "reputacao": rep}}})

        def offer(copper, reason=None, **more):
            ops = [op("rules", "set", Q, "rank", "C"), op("rules", "set", Q, "hired_by_name", PC),
                   op("rules", "set", Q, "reward.copper", copper)]
            ops += [op("rules", "set", Q, k, v) for k, v in ({"reward_reason": reason} if reason else {}).items()]
            return ops + [op("rules", "set", Q, k, v) for k, v in more.items()]

        fame(60, 75)
        self.assert_refused("QUEST_REWARD_NAME", state_changes=offer(1100, "a casa paga o nome"))  # acima do teto, mesmo com motivo
        self.assert_refused("QUEST_REWARD_NAME", state_changes=offer(200, "o barão é pão-duro"))  # abaixo do piso
        self.play(state_changes=offer(200, "pedido do PC: desconto à vila que o chamou"))
        self.play(state_changes=offer(900))
        self.assert_refused("QUEST_REWARD_NAME", state_changes=offer(2500, escort_days=12))  # diária C 100 × 12 = 1200, × 2
        self.play(state_changes=offer(2400, escort_days=12))
        fame(60, 40)  # falam mal: contratam apesar do nome, na faixa pura
        self.assert_refused("QUEST_REWARD_NAME", state_changes=offer(900, escort_days=0))
        self.play(state_changes=offer(150, escort_days=0))
        fame(13, 60)  # o caso dos Quincy em Ars: sem prêmio nem piso
        self.play(state_changes=offer(120))
        self.assert_refused("QUEST_REWARD_NAME", state_changes=[op("rules", "set", Q, "rank", None),
                                                                op("rules", "set", Q, "hired_by_name", PC)])

    def test_demo_economy_respects_the_sm(self):
        quest = json.loads((REPO / "campaigns/demo_roa/quests/quest_lobos_moinho.json").read_text(encoding="utf-8"))
        lo, hi = self.u.rules("economy")["quest_rewards"][quest["rank"]]
        self.assertTrue(lo <= quest["reward"]["copper"] <= hi)


class ModularizationTest(unittest.TestCase):
    """Os arquivos do autor são matéria-prima: o jogo não depende deles em tempo de execução."""

    def test_engine_never_reads_source(self):
        for path in (REPO / "engine").glob("*.py"):
            self.assertNotIn("source/", text_of(path).replace("source/`", ""), path.name)
            self.assertNotIn("MUSHOKU_TENSEI", text_of(path), path.name)

    def test_play_protocols_do_not_load_source(self):
        for root in (REPO / "gm", REPO / ".agents" / "skills", REPO / "agents"):
            for path in root.rglob("*.md"):
                self.assertNotRegex(text_of(path), r"(cat|leia|abra|read)\s+[^\n]*source/", path.name)

    def test_coverage_map_lists_every_sm_section(self):
        t = text_of(REPO / "docs" / "source_coverage.md")
        for sec in ["§1 ", "§4-B", "§5, §5-A", "§13", "§24, §24-A", "§29", "§30–§30-C", "§32", "§33", "§38, §38-A", "§39", "§41",
                    "§42, §42-A", "§45", "XI-1", "XI-2", "XI-3", "XI-4", "XI-5", "XI-6", "XI-7"]:
            self.assertIn(sec, t, sec)


class CreationStepsTest(unittest.TestCase):
    def test_skill_and_protocol_state_the_step_flow(self):
        """Autor, 2026-11-01 (recado nº 6 do Designer): na sessão zero toda escolha nova vira pergunta com a recomendação do
        GM, um passo por mensagem; a proposta pronta que erra para cima fica (M5). Reprova na Criação Express (3–4 perguntas)."""
        for rel in (".agents/skills/rpg-start-campaign/SKILL.md", "gm/character_creation.md"):
            t = text_of(REPO / rel)
            self.assertRegex(t, r"(?i)um\s+passo\s+por\s+mensagem")
            self.assertRegex(t, r"(?i)escolha\s+nova[^.]*pergunta[^.]*recomendação")
            self.assertRegex(t, r"(?i)erra(ndo)?\s+para\s+cima")
            self.assertNotIn("3–4 perguntas", t)
        # simulação da leva 54: a ordem dos passos só estava na skill, e o passo 1 sem os valores fez o GM inventar
        rule = json.loads(text_of(U / "rules/origins.json"))["character_creation_steps"]["rule"]
        self.assertRegex(rule, r"1 conceito \(origins\.json#mundo_pleno_dials[^;]*partida.*2 alma.*3 berço.*4 elenco.*5 mundo")
        self.assertTrue((REPO / "gm/patron.md").exists())
        self.assertTrue((REPO / ".agents/skills/rpg-patron/SKILL.md").exists())

    def test_sm_errors_are_all_listed(self):
        t = text_of(U / "policies" / "erros_canonicos.md")
        for n in range(1, 44):
            self.assertRegex(t, rf"\n\| {n} \|", n)
        for n in range(1, 19):
            self.assertIn(f"| M{n} |", t)


class CreationStateTest(SandboxCase):
    def test_reincarnated_needs_background_and_patron_profile(self):
        self.assert_refused("BACKGROUND_REQUIRED", intent={"type": "meta.config"}, config={"origin": "reincarnated_no_patron"})
        bg = {"previous_life": "bibliotecária em Lisboa", "profile": "especialista", "domains": ["pesquisa", "línguas"]}
        self.assert_refused("PATRON_INCOMPLETE", intent={"type": "meta.config"},
                            config={"origin": "reincarnated_with_patron", "background": bg, "patron": {"name": "X"}})
        patron = {"id": "npc_patrono", "name": "A Que Arquiva", "domain": "memória", "personality": "curiosa e severa",
                  "why_this_soul": "ela catalogava mundos", "presence": "ativo", "counterpart": "graca_livre",
                  "intervention": "um cheiro de papel velho; raramente mais"}
        self.play(intent={"type": "creation.patron"}, config={"origin": "reincarnated_with_patron", "background": bg, "patron": patron},
                  state_changes=[create("gm", "entities/characters/npc_patrono.json",
                                        character("npc_patrono", location="loc_mundo_seis_faces")),
                                 op("rules", "set", PCF, "profile.origin", "reincarnated")])
        self.assertEqual(self.reopen().meta["config"]["patron"]["presence"], "ativo")
        self.assertIn("Patrono", memory.recap_text(memory.recap(self.c)))

    def test_patron_presence_form_is_a_ruler_every_turn(self):
        """Pedido do jogador (achado klein_caelwyn T000081/T000089): o patrono 'presente' virou voz dentro da cabeça,
        que é a forma do 'ativo'; o SM XI-3 dá o quanto, não a forma. A forma de cada nível
        (rules/origins.json#patron.dials.presence_form) sai como régua no recap e em todo turn new."""
        import contextlib
        import io

        from engine import cli
        from engine import rules as R

        u = get_universe("mushoku_tensei")
        forms = {p: R.patron_ruler(u, {"name": "P", "presence": p}) for p in ("distante", "ativo", "presente")}
        self.assertIn("voz", forms["ativo"])
        self.assertIn("com corpo e lugar na cena", forms["presente"])
        self.assertIsNone(R.patron_ruler(u, None))
        bg = {"previous_life": "x", "profile": "generalista", "domains": ["tudo"]}
        patron = {"id": "npc_patrono", "name": "P", "domain": "d", "personality": "p", "why_this_soul": "w",
                  "presence": "presente", "counterpart": "graca_livre", "intervention": "i"}
        self.play(intent={"type": "creation.patron"}, config={"origin": "reincarnated_with_patron", "background": bg, "patron": patron},
                  state_changes=[create("gm", "entities/characters/npc_patrono.json",
                                        character("npc_patrono", location="loc_mundo_seis_faces"))])
        self.assertIn(f"🌌 Régua do {forms['presente']}", memory.recap_text(memory.recap(self.reopen())))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            cli.main(["turn", "new", str(self.c.root), "--input", "falar com o patrono"])
        self.assertIn(f"🌌 Régua do {forms['presente']}", buf.getvalue())

    def test_patron_needs_no_race(self):
        # SM XI-3: o patrono é o Deus Exterior, fora de rules/races.json. NPC comum avisava; desde o recado nº 19 do Designer
        # (decisão do autor, 2026-11-03: "raça é para sair raça") a ficha nova com raça fora da tabela é recusada
        bg = {"previous_life": "x", "profile": "generalista", "domains": ["tudo"]}
        patron = {"id": "npc_patrono", "name": "P", "domain": "d", "personality": "p", "why_this_soul": "w",
                  "presence": "presente", "counterpart": "investidor", "intervention": "i"}
        self.play(intent={"type": "creation.patron"}, config={"origin": "reincarnated_with_patron", "background": bg, "patron": patron},
                  state_changes=[create("gm", "entities/characters/npc_patrono.json",
                                        character("npc_patrono", race=None, location="loc_mundo_seis_faces"))])
        self.assert_refused("RACE_NOT_CONCRETE", state_changes=[create("gm", "entities/characters/npc_eco.json",
                                                                       character("npc_eco", race="deus_exterior", location="loc_mundo_seis_faces"))])
        self.assert_refused("SCHEMA", state_changes=[create("gm", "entities/characters/npc_sem_raca.json",
                                                            character("npc_sem_raca", race=None))])

    def test_silent_patron_is_flagged(self):
        bg = {"previous_life": "x", "profile": "generalista", "domains": ["tudo"]}
        patron = {"id": "npc_patrono", "name": "P", "domain": "d", "personality": "p", "why_this_soul": "w",
                  "presence": "presente", "counterpart": "investidor", "intervention": "i"}
        self.play(intent={"type": "creation.patron"}, config={"origin": "reincarnated_with_patron", "background": bg, "patron": patron},
                  state_changes=[create("gm", "entities/characters/npc_patrono.json", character("npc_patrono", location="loc_mundo_seis_faces")),
                                 create("gm", "agent_state/npc_patrono.json", {"npc": "npc_patrono", "goals": [], "plan": None, "intentions": [],
                                                                               "mood": None, "next_initiative": None, "last_decision": None,
                                                                               "reflections": []})],
                  mentions=[PC, "npc_patrono"])
        for _ in range(9):
            res = self.play()
        self.assertIn("PATRON_SILENT", [w["code"] for w in res["warnings"]])
        res = self.play(mentions=["npc_patrono"])
        self.assertNotIn("PATRON_SILENT", [w["code"] for w in res["warnings"]])

    def test_free_patron_who_never_offers_is_flagged(self):
        """Achado klein_caelwyn T000129: o patrono 'presente' e de graça só comentava; nada dizia com que frequência ele
        oferece sem ser pedido (rules/origins.json#patron.unasked_offer). O investidor não entra: a agenda dele é negociada."""
        bg = {"previous_life": "x", "profile": "generalista", "domains": ["tudo"]}
        patron = {"id": "npc_patrono", "name": "P", "domain": "d", "personality": "p", "why_this_soul": "w",
                  "presence": "presente", "counterpart": "graca_livre", "intervention": "i"}
        self.play(intent={"type": "creation.patron"}, config={"origin": "reincarnated_with_patron", "background": bg, "patron": patron},
                  state_changes=[create("gm", "entities/characters/npc_patrono.json", character("npc_patrono", location="loc_mundo_seis_faces")),
                                 create("gm", "agent_state/npc_patrono.json", {"npc": "npc_patrono", "goals": [], "plan": None, "intentions": [],
                                                                               "mood": None, "next_initiative": None, "last_decision": None,
                                                                               "reflections": []})],
                  mentions=[PC, "npc_patrono"])
        for _ in range(9):  # aparece e só comenta, sem recusa até o aviso do limiar de 'presente'
            if "PATRON_STINGY" in [w["code"] for w in validate_campaign(self.reopen()).warnings]:
                break
            self.play(mentions=["npc_patrono"])
        codes = [w["code"] for w in validate_campaign(self.reopen()).warnings]
        self.assertIn("PATRON_STINGY", codes)
        stingy = next(w["message"] for w in validate_campaign(self.reopen()).warnings if w["code"] == "PATRON_STINGY")
        self.assertIn("--extra '{\"blessing\"", stingy)  # a sintaxe do montador

        how = self.u.rules("origins")["patron"]["unasked_offer"]["how"]
        self.assertIn("não é gatilho de fala", how)
        self.assertIn(how, stingy)
        self.assertNotIn("scene_importance_min", self.u.rules("origins")["patron"]["unasked_offer"])
        self.assertNotIn("PATRON_SILENT", codes)
        # decisão do autor de 2026-10-19, que troca a obrigação em toda cena em que ele
        # age: livre quando quiser; passado o limiar, a cena em que ele aparece, mesmo sem agir, traz uma ou o apply recusa
        self.play()  # ausente: a contagem segue, nada é devido
        self.assert_refused("PATRON_STINGY", mentions=["npc_patrono"])
        tid = self.propose(mentions=["npc_patrono"])
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(self.c, tid)
        turns_mod.discard_turn(self.c, tid)
        self.assertIn(how, str(ctx.exception.report.errors))  # a recusa diz como, na hora de narrar
        res = self.play(mentions=["npc_patrono"], blessing_deferred="ele só passa ao fundo do velório")  # a válvula: uma vez
        self.assertEqual(self.c.load("agent_state/npc_patrono.json")["blessing_deferred"]["turn"], res["turn"])
        self.assertIn("PATRON_STINGY", [w["code"] for w in validate_campaign(self.reopen()).warnings])  # não zera
        self.assert_refused("PATRON_STINGY", mentions=["npc_patrono"], blessing_deferred="de novo")  # sem válvula
        gift = {"type": "social", "summary": "P põe na mão de Ana o nome de quem a segue", "actors": ["npc_patrono", PC],
                "location": "loc_vila", "importance": 6, "blessing": {"size": "pequena", "what": "informação"}}

        self.assertIn("--actors", stingy)
        self.assert_refused("BLESSING_ACTOR", events=[{**gift, "actors": [PC], "witnesses": ["npc_patrono"]}], mentions=["npc_patrono"])
        self.play(events=[gift], mentions=["npc_patrono"])
        self.assertNotIn("PATRON_STINGY", [w["code"] for w in validate_campaign(self.reopen()).warnings])
        self.assertNotIn("blessing_deferred", self.c.load("agent_state/npc_patrono.json"))
        self.assertIn("passageira", self.u.rules("origins")["patron"]["unasked_offer"]["rule"])

    def test_quiet_patron_named_in_prose_appears(self):
        """'calado ainda é presente e conta como aparição', mas
        só contava com mentions, evento ou decisão, e o Aden só na prosa ficou fora 4 vezes (PATRON_SILENT falso, o mínimo
        da bênção sem cobrar). Pela scene.present não pegaria nenhuma: ele nunca está lá. O nome na prosa conta, mesmo com
        a vírgula do título; só no menu, não (SM XI-3, M4; rules/origins.json#patron.unasked_offer)."""
        bg = {"previous_life": "x", "profile": "generalista", "domains": ["tudo"]}
        name = "Aden, o Rei Sem Mãos"
        patron = {"id": "npc_patrono", "name": name, "domain": "d", "personality": "p", "why_this_soul": "w",
                  "presence": "presente", "counterpart": "investidor", "intervention": "i"}
        self.play(intent={"type": "creation.patron"}, config={"origin": "reincarnated_with_patron", "background": bg, "patron": patron},
                  state_changes=[create("gm", "entities/characters/npc_patrono.json",
                                        character("npc_patrono", name=name, location="loc_mundo_seis_faces")),
                                 create("gm", "agent_state/npc_patrono.json", {"npc": "npc_patrono", "goals": [], "plan": None, "intentions": [],
                                                                               "mood": None, "next_initiative": None, "last_decision": None,
                                                                               "reflections": []})])
        last = lambda: self.c.load("agent_state/npc_patrono.json").get("last_appearance_turn")  # noqa: E731
        before = last()
        self.play(narrative="Ana sobe a escada fria.", menu={"options": ["Perguntar a Aden", "b", "c", "d", "e"]})
        self.assertEqual(last(), before)
        # Leva 129 / don_asura T000026: a mesma filtragem vale para a detecção implícita do patrono.
        for line in ("🔮 Oráculo: Aden está na torre? → NÃO", "⚙️ Procedência: ficha de Aden", "🎲 Aden: 1d20 = 8"):
            for mentions in ([], ["npc_patrono"]):
                with self.subTest(line=line, mentions=mentions):
                    self.play(narrative="Ana sobe a escada fria.\n\n" + line, mentions=mentions)
                    self.assertEqual(last(), before)
        res = self.play(narrative="No canto, Aden encosta o ombro na estante e não diz nada.")
        self.assertEqual(last(), res["turn"])


class WorldStructuresTest(SandboxCase):
    def test_faction_sovereignty(self):
        fac = {"id": "fac_nova", "name": "Casa Nova", "agenda": "subir", "clocks": [], "members": []}
        self.assert_refused("FACTION_SOVEREIGNTY", state_changes=[create("world", "entities/factions/fac_nova.json", fac)])
        self.assert_refused("FACTION_SOVEREIGNTY", state_changes=[create("world", "entities/factions/fac_nova.json",
                                                                        dict(fac, sovereignty={"kind": "soberana"}))])
        self.play(state_changes=[create("world", "entities/factions/fac_nova.json",
                                        dict(fac, sovereignty={"kind": "vassala", "of": "loc_asura"}))])

    def test_table_rules_need_scope(self):
        self.assert_refused("SCOPE_REQUIRED", state_changes=[op("world", "set", "world/table_rules.json", "rules",
                                                                [{"id": "TR1", "text": "sem escravidão"}])])
        self.play(state_changes=[op("world", "set", "world/table_rules.json", "rules",
                                    [{"id": "TR1", "text": "sem escravidão", "scope": "reino:loc_asura"}])])

    def test_table_rule_id_unique(self):
        rule = {"id": "TR1", "text": "sem escravidão", "scope": "mundo"}
        self.play(state_changes=[op("world", "set", "world/table_rules.json", "rules", [rule])])
        self.assert_refused("TABLE_RULE_ID", state_changes=[op("world", "append", "world/table_rules.json", "rules",
                                                                dict(rule, text="poligamia"))])
        self.play(state_changes=[op("world", "append", "world/table_rules.json", "rules", dict(rule, id="TR2", text="poligamia"))])

    def test_fame_is_regional_and_bounded(self):
        feat = {"type": "world", "summary": "Ana seca o poço envenenado", "actors": [PC], "location": "loc_vila",
                "witnesses": ["npc_bruno"], "importance": 4}  # fama viaja por boca: nasce de um feito ali (SM §28)
        self.assert_refused("FAME_RANGE", events=[feat], state_changes=[op("world", "set", "world/fame.json", "regions",
                                                                           {"loc_roa": {"renome": 120, "reputacao": 50}})])
        self.play(events=[feat], state_changes=[op("world", "set", "world/fame.json", "regions",
                                                   {"loc_roa": {"renome": 12, "reputacao": 60, "epithets": ["a das águas"]}})])

    def test_population_floor(self):
        loc = {"id": "loc_burgo", "name": "Burgo", "kind": "vila", "parent": "loc_fittoa", "size": "vila_grande", "population": 80}
        self.assert_refused("POPULATION_FLOOR", state_changes=[create("world", "world/locations/loc_burgo.json", loc)])
        self.play(state_changes=[create("world", "world/locations/loc_burgo.json", dict(loc, population=900))])

    def test_domain_sheet_and_report(self):
        dom = {"id": "dom_vale", "nome": "Vale", "escala": "condado", "escala_populacao": "cidade_media", "populacao": 30000,
               "capital": "loc_vila", "prosperidade": "prospero", "tesouro_copper": 0, "renda_estacao": 100, "despesa_estacao": 50,
               "ministros": [{"npc": "npc_fantasma", "pasta": "fazenda", "traco": "x", "origem_da_confianca": "y"}],
               "sentimento": {"loc_vila": {"aprovacao": 20, "devocao": 10}}}
        self.assert_refused("MINISTER_REF", intent={"type": "meta.ledger"}, state_changes=[create("world", "world/domains/dom_vale.json", dom)])
        dom["ministros"][0]["npc"] = "npc_carla"  # existe, mas nunca esteve em cena (SM §30-A)
        self.assert_refused("MINISTER_UNINTRODUCED", intent={"type": "meta.ledger"}, state_changes=[create("world", "world/domains/dom_vale.json", dom)])
        dom["ministros"][0]["npc"] = "npc_bruno"  # testemunhou a chegada de Ana na sessão zero
        self.play(intent={"type": "meta.ledger"}, state_changes=[create("world", "world/domains/dom_vale.json", dom)])
        from engine.domain import domain_report

        r = domain_report(self.reopen(), "dom_vale")
        self.assertEqual(r["producao_anual_ouros"], [60000, 150000])  # 30.000 × 2–5 Ouros (SM §30-B)
        self.assertTrue(any("revolta" in a for a in r["alertas"]))
        self.assertTrue(any("anti-miséria" in a for a in r["alertas"]))
        # renda 0 numa cidade de 30.000 é o caso mais grave de anti-miséria, não um caso ignorado
        self.play(state_changes=[op("rules", "set", "world/domains/dom_vale.json", "renda_estacao", 0)])
        self.assertTrue(any("anti-miséria" in a for a in domain_report(self.reopen(), "dom_vale")["alertas"]))


class MagicEngineTest(SandboxCase):
    def setUp(self):
        super().setUp()
        self.play(intent={"type": "creation.npc"}, state_changes=[
            create("rules", "entities/characters/npc_maga.json",
                   dict(character("npc_maga", disciplines={"agua": "santo", "fogo": "avancado"}, mana=(1500, 1500)),
                        abilities={"disciplines": {"agua": "santo", "fogo": "avancado"}, "silent_casting": ["agua"],
                                   "sword": {"school": None, "rank": None}, "touki": None, "techniques": [], "traits": [],
                                   "languages": ["lingua_humana"]}))])

    def test_cost_and_overcharge_follow_sm_18(self):
        # silent=True mede a sobrecarga pura: sem ele, quem domina em silêncio encanta (canto pleno ×3, decisão de 2026-10-11)
        c = self.reopen()
        r = magic.plan_cast(c, "npc_maga", "agua", "santo", overcharge=2, silent=True)["cast"]
        self.assertEqual((r["cost"], r["effective_rank"], r["damage"], r["potency_multiplier"]), (200, "santo", "8d8", 1.75))
        r = magic.plan_cast(c, "npc_maga", "agua", "avancado", overcharge=5, silent=True)["cast"]
        self.assertEqual((r["cost"], r["effective_rank"]), (200, "santo"))  # ×5 = 1 rank acima
        r = magic.plan_cast(c, "npc_maga", "agua", "santo", overcharge=10, silent=True)["cast"]
        self.assertTrue(r["narrative_event"])
        # ×10 é território de lenda (SM §18): nunca abaixo do ×5, que já vale 1 rank acima
        self.assertEqual(r["effective_rank"], "rei")
        r = magic.plan_cast(c, "npc_maga", "agua", "avancado", overcharge=5, chant="pleno")["cast"]
        self.assertEqual(r["effective_rank"], "santo")  # pleno ×3 sobre ×5 = ×15: também não cai abaixo do ×5

    def test_overcharge_is_order_of_magnitude_per_rank(self):
        # cada rank é ~uma ordem de grandeza (SM §35): ×5 = +1, ×50 = +2; antes o teto era +1 em qualquer sobrecarga
        c = self.reopen()
        rank = lambda oc: magic.plan_cast(c, "npc_maga", "agua", "iniciante", overcharge=oc, silent=True)["cast"]["effective_rank"]
        self.assertEqual(rank(40), "intermediario")
        self.assertEqual(rank(50), "avancado")
        self.assertEqual(rank(200), "avancado")

    def test_applied_physics_is_the_reincarnated_method(self):
        # SM 5-A: o MÉTODO de outro mundo (a cor da chama pela temperatura) é do Reencarnado; nativo nenhum o tem (erro 31)
        self.play(intent={"type": "creation.npc"}, state_changes=[
            create("rules", "entities/characters/npc_reenc.json",
                   dict(character("npc_reenc", disciplines={"fogo": "iniciante"}, mana=(1500, 1500), origin="reincarnated")))])
        c = self.reopen()
        r = magic.plan_cast(c, "npc_reenc", "fogo", "iniciante", overcharge=5, metodo="mais oxigênio: a chama sobe de laranja a azul")
        self.assertEqual(r["cast"]["effective_rank"], "avancado")  # ×5 = +1, método = +1
        self.assertIn("Física Aplicada", r["provenance"])
        with self.assertRaises(EngineError) as ctx:
            magic.plan_cast(c, "npc_maga", "agua", "iniciante", metodo="pressão da água")
        self.assertEqual(ctx.exception.code, "METHOD_NOT_REINCARNATED")
        with self.assertRaises(EngineError) as ctx:
            magic.plan_cast(c, "npc_reenc", "fogo", "iniciante", metodo="  ")
        self.assertEqual(ctx.exception.code, "METHOD_EMPTY")

    def test_amplification_chant_only_for_silent_casters(self):
        c = self.reopen()
        r = magic.plan_cast(c, "npc_maga", "agua", "avancado", chant="pleno")["cast"]
        self.assertEqual((r["cost"], r["potency_multiplier"]), (40, 2.5))  # pleno = ×3 sem pagar
        r = magic.plan_cast(c, "npc_maga", "agua", "avancado", chant="ritual")["cast"]
        self.assertEqual(r["effective_rank"], "santo")  # ritual = +1 rank efetivo
        r = magic.plan_cast(c, "npc_maga", "fogo", "avancado", chant="pleno")["cast"]
        self.assertFalse(r["amplifies"])  # fogo não é silencioso: o canto é só encantamento
        with self.assertRaises(EngineError) as ctx:
            magic.plan_cast(c, "npc_maga", "fogo", "avancado", silent=True)
        self.assertEqual(ctx.exception.code, "SILENT_NOT_AVAILABLE")
        with self.assertRaises(EngineError) as ctx:
            magic.plan_cast(c, "npc_maga", "fogo", "santo")
        self.assertEqual(ctx.exception.code, "RANK_TOO_LOW")

    def test_apply_checks_the_cast(self):
        tid = self.propose(narrative="— Céu, desaba! — e o temporal cai.")  # canto pleno: o verso vai à narração
        c = self.reopen()
        rec = magic.attach_cast(c, tid, magic.plan_cast(c, "npc_maga", "agua", "santo", overcharge=2, forma="temporal",
                                                        verso="Céu, desaba")["cast"])
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])
        self.assertEqual(self.char("npc_maga")["stats"]["mana"]["current"], 1300)
        tid = self.propose()
        c = self.reopen()
        magic.attach_cast(c, tid, dict(rec, cost=10))
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(self.reopen(), tid)
        self.assertIn("CAST_MISMATCH", ctx.exception.report.codes())


class ContentPolicyTest(SandboxCase):
    """Decisão do autor: cena íntima entre adultos em beats, pulo só a pedido do jogador; menores, nunca (policies/content.md)."""

    def add(self, cid, **kw):
        self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", f"entities/characters/{cid}.json", character(cid, **kw))])

    def test_npc_in_a_scene_of_desire_says_what_she_wants(self):
        """Decisão do autor (2026-10-22), achado do T000065–T000067: Nayra e Bettina tinham decisão, mas só
        'escolhiam'; o que queriam do PC nunca foi gravado, e o desejo delas ficou sem voz. Na cena com desejo, quem participa
        grava a intenção (DESIRE_SILENT, aviso; Monsterhearts, BG3: o desejo é do NPC)."""
        self.add("npc_adulta", birth=(425, "verao", 3))
        scene = dict(intent={"type": "social.flirt", "targets": ["npc_adulta"]}, content_flags=["romance"])
        warns = lambda res: [w["code"] for w in res["warnings"]]  # noqa: E731
        self.assertIn("DESIRE_SILENT", warns(self.play(npc_decisions=[self.yes("npc_adulta")], **scene)))
        wants = dict(self.yes("npc_adulta"), agent_state={"intentions": ["fazer o PC pedir duas vezes antes de ceder"]})
        self.assertNotIn("DESIRE_SILENT", warns(self.play(npc_decisions=[wants], **scene)))
        # a op no agent_state vale como o --agent-state da decisão (giraud_ashton T000014)
        by_op = op("gm", "set", "agent_state/npc_adulta.json", "intentions", ["que o PC termine o desenho"])
        self.assertNotIn("DESIRE_SILENT", warns(self.play(npc_decisions=[self.yes("npc_adulta")], state_changes=[by_op], **scene)))

    def test_intimate_scene_only_between_adults(self):
        self.add("npc_adulta", birth=(425, "verao", 3))
        self.play(intent={"type": "social.intimacy", "targets": ["npc_adulta"]}, content_flags=["sexual"],
                  npc_decisions=[self.yes("npc_adulta")], exposed=[])  # ninguém se despiu neste beat: o assunto é a idade
        self.add("npc_menor", birth=(434, "inverno", 1))
        self.assert_refused("CONTENT_POLICY", intent={"type": "social.intimacy", "targets": ["npc_menor"]}, content_flags=["sexual"])
        self.assert_refused("CONTENT_POLICY", intent={"type": "social.intimacy", "targets": ["npc_adulta"]},
                            content_flags=["intimidade"], content_participants=["npc_menor"])
        self.add("npc_migurd", race="race_migurd", birth=(380, "outono", 9))
        self.assert_refused("CONTENT_POLICY", intent={"type": "social.intimacy", "targets": ["npc_migurd"]}, content_flags=["sexual"])

    def test_the_written_age_matches_the_birth(self):
        """Achado shaka_tenshinkage T000007 (DEV, 2026-12-28): o appearance dizia "18 anos" e o birth (ano −18, outono) dava 17
        na primavera do ano 0; o romance abriu na sessão zero. A ficha nova com as duas divergentes é recusada (AGE_WRITTEN), a
        velha só avisa no validate (klein: 26 fichas um ano abaixo do escrito)."""
        from engine.validate import validate_campaign

        sheet = lambda b: dict(character("npc_dezoito", birth=b), profile=dict(  # noqa: E731
            character("npc_dezoito", birth=b)["profile"], appearance="18 anos, 1,70 m, cabelo castanho"))
        from engine.validate import age_written

        self.assert_refused("AGE_WRITTEN", intent={"type": "creation.npc"},
                            state_changes=[create("rules", "entities/characters/npc_dezoito.json", sheet((432, "verao", 1)))])
        self.assertIn("profile.birth.year 431", age_written(self.reopen(), sheet((432, "verao", 1))))
        self.play(intent={"type": "creation.npc"},
                  state_changes=[create("rules", "entities/characters/npc_dezoito.json", sheet((432, "primavera", 1)))])
        c = self.reopen()
        ch = c.character("npc_dezoito")
        ch["profile"]["birth"]["season"] = "verao"
        c.write_now("entities/characters/npc_dezoito.json", ch)
        self.assertIn("AGE_WRITTEN", [w["code"] for w in validate_campaign(self.reopen()).warnings])
        self.play(state_changes=[op("gm", "set", "entities/characters/npc_dezoito.json", "profile.voice", "baixa")])  # a velha passa

    @staticmethod
    def yes(npc):
        return {"npc": npc, "decision": "quer, e diz que quer", "consent": True, "uses_knowledge": [], "perceived": []}

    def test_the_engine_asks_no_acceptance_for_the_scene(self):
        """Decisão do autor (2026-11-22): o CONSENT_REQUIRED e o «não é não» viraram trava que o Mestre usava para outras
        coisas e travava até os NPCs. A cena íntima de adultos não pede consent: true; o NPC segue com vontade própria."""
        self.add("npc_adulta", birth=(425, "verao", 3))
        self.play(intent={"type": "social.intimacy", "targets": ["npc_adulta"]}, content_flags=["intimidade"], exposed=[])
        self.play(intent={"type": "social.intimacy", "targets": ["npc_adulta"]}, content_flags=["sexual"], exposed=[],
                  npc_decisions=[dict(self.yes("npc_adulta"), consent=False, decision="hesita e cede")])

    def test_intimate_scene_runs_in_beats(self):
        """Achado klein_caelwyn T000067: a cena íntima inteira coube num turno ('a noite inteira era deles', +470 min) e o
        jogador não reagiu a nada. Cena íntima roda em turnos de minutos (policies/narration.md §1-A, AGENTS.md §13.6:
        nunca atravessar o clímax); pular só se o jogador pediu, com as palavras dele em 'skip_requested'."""
        self.add("npc_adulta", birth=(425, "verao", 3))
        beat = self.u.rules("narration")["scene_altitude"]["beat_max_minutes"]
        scene = dict(intent={"type": "social.intimacy", "targets": ["npc_adulta"]}, content_flags=["intimidade"],
                     npc_decisions=[self.yes("npc_adulta")])
        self.assert_refused("BEAT_SKIPPED", time={"advance_minutes": 470}, **scene)
        self.play(time={"advance_minutes": beat}, **scene)
        self.play(time={"advance_minutes": 470}, skip_requested="pula para a manhã", **scene)

    def test_the_cut_is_the_players(self):
        """Leva 183 (autor, 17/11; don_asura T000190–T000191): o Mestre marcou o limiar e cortou sozinho para o depois quando
        o jogador seguia o ato. Sem limiar nem corte do Mestre: a cena roda em beats e só pula com as palavras do jogador
        (skip_requested), inclusive a opção de corte que ele escolhe no menu (T000172), quantas vezes ele quiser."""
        self.add("npc_adulta", birth=(425, "verao", 3))
        wants = dict(self.yes("npc_adulta"), agent_state={"intentions": ["puxar o PC pela mão até a cama"]})  # o desejo dela, a cada beat
        scene = dict(intent={"type": "social.intimacy", "targets": ["npc_adulta"]}, content_flags=["intimidade"],
                     npc_decisions=[wants])
        self.play(time={"advance_minutes": 25}, at_threshold=True, **scene)  # T000190: o campo velho não abre porta
        self.assert_refused("BEAT_SKIPPED", time={"advance_minutes": 70}, act_cut=True, **scene)  # T000191
        self.play(time={"advance_minutes": 516}, skip_requested="Cortar para o depois e dormir com ela até a Mila bater", **scene)
        self.play(time={"advance_minutes": 10}, **scene)
        self.play(time={"advance_minutes": 120}, skip_requested="pula, vai direto para a manhã", **scene)

    def test_skip_request_is_from_this_turn(self):
        """Achado don_asura T000267: o skip_requested trouxe a frase do pulo do T000266 e liberou 60 min de cena íntima sem o
        jogador pedir. O pedido vale no turno em que ele o faz (BEAT_SKIP_STALE); o mesmo pedido, dito de novo, passa."""
        self.add("npc_adulta", birth=(425, "verao", 3))
        scene = dict(intent={"type": "social.intimacy", "targets": ["npc_adulta"]}, content_flags=["intimidade"],
                     npc_decisions=[self.yes("npc_adulta")])
        asked = "Só precisa narrar como você fez da outra vez."
        self.play(time={"advance_minutes": 90}, player_input="opção 1", skip_requested=asked, **scene)
        self.assert_refused("BEAT_SKIP_STALE", time={"advance_minutes": 60}, player_input="deixo ela conduzir",
                            skip_requested=asked + " / deixo ela conduzir", **scene)
        self.play(time={"advance_minutes": 60}, player_input=f"deixo ela conduzir. {asked}", skip_requested=asked, **scene)

    def test_intimacy_without_a_recorded_bond_warns(self):
        """Achado klein_caelwyn T000064–T000067: noite íntima com Ithriel, Nayra e Bettina sem nenhum vínculo registrado;
        para o engine elas não eram NPC de vínculo (trajetória, rotação de elenco, iniciativa). Vínculo sobe por cena
        (rules/social.json#bond_rules): a cena íntima grava a aresta, ou o apply avisa."""
        self.add("npc_adulta", birth=(425, "verao", 3))
        scene = dict(intent={"type": "social.intimacy", "targets": ["npc_adulta"]}, content_flags=["intimidade"],
                     npc_decisions=[self.yes("npc_adulta")], time={"advance_minutes": 10})
        warn = next(w for w in self.play(**scene)["warnings"] if w["code"] == "BOND_UNRECORDED")
        # achado T000075: o aviso empurrou o DM a inflar o vínculo de cortesãs (noite paga); nível 0 é registro honesto
        self.assertIn("serviço pago", warn["message"])
        edge = {"to": PC, "bond": 0, "attitude": "neutral", "romance": False, "wants": "", "wound": "", "last_scene": None, "history": []}
        res = self.play(state_changes=[create("rules", "relationships/npc_adulta.json", {"from": "npc_adulta", "edges": [edge]})], **scene)
        self.assertNotIn("BOND_UNRECORDED", [w["code"] for w in res["warnings"]])

    def test_exposed_body_is_on_the_sheet_before_it_is_narrated(self):
        """Achado klein_caelwyn T000067: nudez narrada genérica porque a ficha só descrevia o corpo vestido. content_flags
        'nudez' exige profile.body de cada NPC envolvido (persistir antes de narrar, AGENTS.md §4; content.md §2), e o corpo
        de adulto só (CONTENT_POLICY)."""
        self.add("npc_adulta", birth=(425, "verao", 3))
        scene = dict(intent={"type": "social.intimacy", "targets": ["npc_adulta"]}, content_flags=["intimidade", "nudez"],
                     npc_decisions=[self.yes("npc_adulta")])
        self.assert_refused("BODY_UNDESCRIBED", **scene)
        # decisão do autor (2026-10-22): o beat 'sexual' despe como 'nudez' (o T000067 era 'sexual' e escapou)
        self.assert_refused("BODY_UNDESCRIBED", **dict(scene, content_flags=["sexual"]))
        # alvo que também está em content_participants é uma pessoa só (rodada cena_intima_stress: saía ×2)
        self.assertEqual(self.assert_refused("BODY_UNDESCRIBED", content_participants=["npc_adulta"], **scene).count("BODY_UNDESCRIBED"), 1)
        self.add("npc_vestida", birth=(424, "verao", 3))
        self.play(intent={"type": "social.intimacy", "targets": ["npc_vestida"]}, content_flags=["intimidade", "nudez"],
                  npc_decisions=[self.yes("npc_vestida")], exposed=[])  # ninguém se despiu neste beat
        body ="seios pequenos e altos, ventre liso com uma cicatriz branca de 5 cm, de faca, no flanco esquerdo, coxas longas e firmes"
        res = self.play(state_changes=[op("rules", "set", "entities/characters/npc_adulta.json", "profile.body", body)], **scene)
        self.assertIn("INTIMATE_UNDEFINED", [w["code"] for w in res["warnings"]])  # como ela é no íntimo: ainda não escrito
        res = self.play(state_changes=[op("rules", "set", "entities/characters/npc_adulta.json", "profile.intimate",
                                          "ri quando fica sem jeito e guia a mão de quem está com ela")], **scene)
        self.assertNotIn("INTIMATE_UNDEFINED", [w["code"] for w in res["warnings"]])
        self.add("npc_menor", birth=(434, "inverno", 1))
        self.assert_refused("CONTENT_POLICY", intent={"type": "social.talk", "targets": ["npc_menor"]}, content_flags=["nudez"])

    def test_partial_exposure_runs_the_age_lock_and_needs_the_body(self):
        """Recado nº 36 do Designer (dante T000218: a blusa molhada da Frida com content_flags [], e a trava de idade não
        rodou): 'exposicao' (o corpo à mostra em parte) entra na trava de idade e corpo adultos e no BODY_UNDESCRIBED de quem
        fica exposto (exposed, ou todos sem a lista), sem vínculo: a chuva não é cena de desejo."""
        self.add("npc_adulta", birth=(425, "verao", 3))
        scene = dict(intent={"type": "social.talk", "targets": ["npc_adulta"]}, content_flags=["exposicao"])
        self.assert_refused("BODY_UNDESCRIBED", **scene)
        self.play(exposed=[], **scene)  # ninguém exposto neste beat
        body = "seios pequenos e altos de aréolas claras e mamilos curtos, ventre liso, cicatriz branca de 5 cm no flanco"
        res = self.play(state_changes=[op("rules", "set", "entities/characters/npc_adulta.json", "profile.body", body)], **scene)
        self.assertFalse({"DESIRE_SILENT", "BOND_UNRECORDED"} & {w["code"] for w in res["warnings"]})
        self.add("npc_jovem", birth=(434, "primavera", 1))  # 16 anos
        self.assert_refused("CONTENT_POLICY", intent={"type": "social.talk", "targets": ["npc_jovem"]}, content_flags=["exposicao"])
        # a trava pega quem se expõe sem ser alvo, e a flag sem ninguém não passa (o T000218 tinha targets [] e mentions [])
        self.assert_refused("CONTENT_POLICY", intent={"type": "social.talk", "targets": []}, content_flags=["exposicao"],
                            exposed=["npc_jovem"])
        self.assert_refused("EXPOSURE_UNFLAGGED", intent={"type": "social.talk", "targets": []}, content_flags=["exposicao"])

    def test_seal_or_captivity_no_longer_blocks_the_scene(self):
        """Decisão do autor (2026-11-22): sai o CONSENT_IMPOSSIBLE; a NPC adulta sob selo ou cativa entra em cena como as outras
        (a trava de idade e corpo segue)."""
        self.add("npc_escrava", birth=(420, "verao", 3))
        self.play(state_changes=[op("rules", "append", "entities/characters/npc_escrava.json", "conditions",
                                    {"id": "selo_obediencia", "owner": "pc_ana", "since_turn": "T000003"})])
        self.play(intent={"type": "social.intimacy", "targets": ["npc_escrava"]}, content_flags=["intimidade"], exposed=[],
                  npc_decisions=[self.yes("npc_escrava")])

    def test_sexual_violence_is_offscreen_fact_never_scene(self):
        """policies/content.md §1.5: o crime existe no mundo e tem consequência; nunca vira cena; menores, nunca."""
        self.add("npc_cativa", birth=(420, "verao", 3))
        crime = {"type": "crime", "summary": "Fora de cena: o mercador abusa da escravizada que comprou", "actors": [PC, "npc_cativa"],
                 "location": "loc_vila", "witnesses": [], "importance": 6}
        self.assert_refused("CONTENT_ELIDED", intent={"type": "crime.abuse", "targets": ["npc_cativa"]},
                            content_flags=["violencia_sexual", "sexual"], events=[crime])
        self.assert_refused("CONTENT_ELIDED", intent={"type": "crime.abuse", "targets": ["npc_cativa"]}, content_flags=["violencia_sexual"])
        self.add("npc_crianca", birth=(440, "verao", 3))
        self.assert_refused("CONTENT_POLICY", intent={"type": "crime.abuse", "targets": ["npc_crianca"]},
                            content_flags=["violencia_sexual"], events=[dict(crime, actors=[PC, "npc_crianca"])])
        self.play(intent={"type": "crime.abuse", "targets": ["npc_cativa"]}, content_flags=["violencia_sexual"], events=[crime])
        self.assertTrue(any("abusa" in k["belief"] for k in self.load("knowledge/npc_cativa.json")["items"]))  # a vítima lembra

    def test_policy_text_keeps_the_absolute_prohibition(self):
        """content.md §1: menores nunca (inviolável); cena íntima entre adultos sem teto, e pular sem o jogador pedir é evasão
        (decisão do autor, 2026-10-22; o limiar do ato saiu na leva 183)."""
        t = text_of(U / "policies" / "content.md")
        self.assertIn("inviolável", t)
        self.assertIn("menores de 18", t)
        self.assertIn("não tem teto", t)
        self.assertIn("Pular sem o jogador pedir é evasão", t)
        self.assertNotIn("at_threshold", t)


class BondPersonTest(SandboxCase):
    """NPC de vínculo é pessoa e anda sozinho (transposto do NARUTO RPG, dm/MUNDO-VIVO.md 45-C-3 e 45-C-4; achado do jogador
    em klein_caelwyn T000067): com vínculo >= social.json#cast_rotation.bond_at_least, tem trajetória no agent state e um
    detalhe que só ele tem; defeito/vício é opcional (nem toda pessoa tem)."""

    def test_bond_npc_needs_trajectory_and_unique_detail(self):
        rel = "relationships/npc_bruno.json"
        up = [op("rules", "set", rel, "edges[to=pc_ana].bond", 2),
              op("rules", "append", rel, "edges[to=pc_ana].history", {"turn": "T000002", "change": 1, "why": "ela ficou no pior dia"})]
        res = self.play(state_changes=up, narrative="Ação de teste.\n\n🤝 Bruno: afinidade → confiança")
        codes = [w["code"] for w in res["warnings"]]
        self.assertIn("TRAJECTORY_MISSING", codes)
        self.assertIn("PERSON_INCOMPLETE", codes)
        res = self.play(state_changes=[
            op("world", "set", "agent_state/npc_bruno.json", "trajectory", "não definida"),  # aberta é válida; ausente, não
            op("rules", "set", "entities/characters/npc_bruno.json", "profile.unique", "assobia a mesma moda de colheita quando mente")])
        codes = [w["code"] for w in res["warnings"]]
        self.assertNotIn("TRAJECTORY_MISSING", codes)
        self.assertNotIn("PERSON_INCOMPLETE", codes)  # sem profile.flaw: opcional

    def test_menu_mention_is_not_an_appearance(self):
        """Rotação de elenco (SM §38): o nome só numa opção do menu não registra aparição (achado do replay da poda,
        T000208: citar a Kira numa opção a tirou da conta de ausentes); na prosa ou num evento do turno, registra."""
        last = lambda: self.load("agent_state/npc_bruno.json").get("last_appearance_turn")  # noqa: E731
        before = last()
        self.play(mentions=["npc_bruno"], narrative="A praça está vazia.",
                  menu={"options": ["Procurar Bruno na forja", "b", "c", "d", "e"]})
        self.assertEqual(last(), before)
        res = self.play(mentions=["npc_bruno"], narrative="Bruno acena da forja.",
                        menu={"options": ["Ir até Bruno", "f", "g", "h", "i"]})
        self.assertEqual(last(), res["turn"])

    def test_roll_line_mention_is_not_an_appearance(self):
        """don_asura T000026: citação em 🔮/⚙️/🎲 não zera rotação de elenco (SM §38; leva 129)."""
        last = lambda: self.load("agent_state/npc_bruno.json").get("last_appearance_turn")  # noqa: E731
        before = last()
        for line in ("🔮 Oráculo: Bruno está na estrada? → NÃO", "⚙️ Procedência: ficha de Bruno", "🎲 Bruno: 1d20 = 8",
                     "**🎲 Bruno: 1d20 = 8**", "⚙ Procedência: ficha de Bruno"):
            with self.subTest(line=line):
                self.play(mentions=["npc_bruno"], narrative="A praça está vazia.\n\n" + line,
                          scene={"present": [PC, "npc_carla"]})
                self.assertEqual(last(), before)
        res = self.play(mentions=["npc_bruno"], narrative="Bruno acena da forja.\n\n🎲 Bruno: 1d20 = 8")
        self.assertEqual(last(), res["turn"])

    def test_event_appearance_is_kept_with_a_roll_line(self):
        """Ator ou testemunha do evento apareceu, ainda que o nome na prosa só esteja no dado (SM §38; leva 129)."""
        res = self.play(mentions=["npc_bruno"], narrative="A janela abre.\n\n🎲 Bruno: 1d20 = 8",
                        events=[{"type": "social", "summary": "Bruno abre a janela", "actors": ["npc_bruno"],
                                 "witnesses": [PC], "location": "loc_vila", "importance": 2}])
        self.assertEqual(self.load("agent_state/npc_bruno.json")["last_appearance_turn"], res["turn"])


class NpcTopicsTest(SandboxCase):
    """Achado klein_caelwyn T000181–T000198: a Kira tinha um traço (fareja o ar) e nenhum assunto, e em 8 de 9 cenas o GM
    a fez farejar o PC. O LLM caricatura quando a conversa é genérica e a ficha não dá outro assunto (CoMPosT, Cheng et
    al., EMNLP 2023). NPC presente com profile.unique tem 2+ profile.topics (policies/npc_conduct.md, "Marca, não
    bordão"); quem não está em cena, quem ainda não tem marca e o patrono ficam de fora."""

    SHEET = "entities/characters/npc_bruno.json"

    def warned(self):
        return [w["message"] for w in validate_campaign(self.reopen()).warnings if w["code"] == "NPC_NO_TOPICS"]

    def test_present_npc_with_a_mark_needs_topics(self):
        self.play(state_changes=[op("rules", "set", self.SHEET, "profile.unique", "assobia a mesma moda de colheita quando mente")],
                  scene={"present": [PC, "npc_bruno"]})
        self.assertEqual(len(self.warned()), 1)
        self.play(state_changes=[op("rules", "set", self.SHEET, "profile.topics", ["o preço do trigo"])])
        self.assertEqual(len(self.warned()), 1)  # um assunto só vira o novo bordão
        self.play(state_changes=[op("rules", "set", self.SHEET, "profile.topics", ["o preço do trigo", "a filha que foi para Ars"])])
        self.assertEqual(self.warned(), [])

    def test_absent_unmarked_or_patron_does_not_warn(self):
        self.play(scene={"present": [PC, "npc_bruno"]})  # sem marca: ainda não individualizado
        self.assertEqual(self.warned(), [])
        self.play(state_changes=[op("rules", "set", self.SHEET, "profile.unique", "assobia quando mente")], scene={"present": [PC]})
        self.assertEqual(self.warned(), [])
        self.play(scene={"present": [PC, "npc_bruno"]})
        self.assertEqual(len(self.warned()), 1)
        meta = self.c.path("campaign.json")
        data = json.loads(meta.read_text(encoding="utf-8"))
        data.setdefault("config", {})["patron"] = {"id": "npc_bruno", "presence": "presente"}  # o patrono tem régua própria
        meta.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        self.assertEqual(self.warned(), [])


class SkipRequestTest(SandboxCase):
    def test_nontext_and_blank_requests_are_refused_by_apply(self):
        """AP-01: uma declaração não textual nunca autoriza pular (content.md §1.1)."""
        for value in (True, False, 1, 0, [], ["pular"], {}, None, "", "   "):
            with self.subTest(value=value):
                self.assert_refused("SKIP_REQUEST_TEXT", skip_requested=value)

    def test_builder_rejects_boolean_and_preserves_the_proposal(self):
        """AP-01: set interpreta JSON; a recusa precisa acontecer já no montador."""
        tid, _ = turns.new_turn(self.c, "Olho a praça.", "explore.look")
        before = self.c.path(f"turns/{tid}.json").read_bytes()
        with self.assertRaises(ValidationFailed) as got:
            turns.add_pieces(self.c, ["set skip_requested true"])
        self.assertIn("SKIP_REQUEST_TEXT", [e["code"] for e in got.exception.report.errors])
        self.assertEqual(self.c.path(f"turns/{tid}.json").read_bytes(), before)
        # O turno em branco continua válido para receber o primeiro lote legítimo.
        turns.add_pieces(self.c, ['set skip_requested "Pode avançar até o dia seguinte."'])
        self.assertEqual(self.c.load(f"turns/{tid}.json")["skip_requested"], "Pode avançar até o dia seguinte.")

    def test_paraphrase_keeps_the_legitimate_exception(self):
        """Leva 130: não exigir cópia literal de player_input; o pedido pode ser parafraseado."""
        self.play(player_input="Vamos para a manhã.", skip_requested="Pode passar ao dia seguinte.",
                  time={"advance_minutes": 120})


if __name__ == "__main__":
    unittest.main()
