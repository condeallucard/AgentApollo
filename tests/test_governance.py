"""Governo de território: ficha de domínio, ministérios, delegação e o ciclo da estação.

Regras: SM §29 (vassalagem, tributo), §30 (ficha, ciclo da estação: renda − despesa,
≥ 1 evento de domínio, projetos avançam, verba aprovada executa sozinha com relatório;
delegação em circuito fechado com gatilhos; regente para governar à distância), §30-A
(ministro é NPC apresentado em cena antes, uma pessoa por pasta), §30-A-2 (dívida pública
registrada, juros), §30-B (imposto 10–25 %, proporcionalidade militar, PIB) e §30-C
(sentimento). Números em rules/domain.json; contas em engine/domain.py.
"""

from __future__ import annotations

import copy
import unittest

from support import PC, START_DAY, SandboxCase, create, op

from engine import domain as dom_mod
from engine import turns as turns_mod
from engine.apply import ValidationFailed, apply_turn
from engine.errors import EngineError

DOM = "world/domains/dom_vale.json"
DAY = 1440


def sheet(**over):
    d = {"id": "dom_vale", "nome": "Vale", "escala": "baronia", "escala_populacao": "vila_grande", "populacao": 2500,
         "capital": "loc_vila", "prosperidade": "mediano", "tesouro_copper": 100000, "renda_estacao": 250000,
         "despesa_estacao": 180000, "imposto": 0.15,
         "projetos": [{"id": "prj_muro", "nome": "Muro", "custo_estacao_copper": 40000, "estacoes_restantes": 2, "status": "andamento"}],
         "ministros": [{"npc": "npc_bruno", "pasta": "inteligencia", "traco": "calado", "origem_da_confianca": "viu Ana chegar",
                        "verba_estacao_copper": 30000, "delegacao": "verba"}],
         "militar": {"guarda": 40, "leva": 200},
         "sentimento": {"loc_vila": {"aprovacao": 55, "devocao": 40}}}
    d.update(over)
    return d


EVENT = {"type": "domain", "summary": "Colheita boa no vale", "actors": [PC], "location": "loc_vila", "importance": 4, "domain": "dom_vale"}
REPORT = {"domain": "dom_vale", "pasta": "inteligencia", "ministro": "npc_bruno", "relatorio": "Dois informantes na estrada."}


class GovernanceCase(SandboxCase):
    def found(self, **over):
        return self.play(intent={"type": "world.domain"}, state_changes=[create("rules", DOM, sheet(**over))])

    def season_turn(self, events=(EVENT,), reports=(REPORT,), tamper=None):
        tid = self.propose(intent={"type": "world.domain"})
        c = self.reopen()
        dom_mod.attach_season(c, tid, dom_mod.season_plan(c, "dom_vale"))
        c = self.reopen()
        turn = c.load_copy(f"turns/{tid}.json")
        turn["events"] = [dict(e) for e in events]
        turn["domain_reports"] = [dict(r) for r in reports]
        if tamper:
            tamper(turn)
        c.write_now(f"turns/{tid}.json", turn)
        return tid

    def refused(self, tid):
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(self.reopen(), tid)
        turns_mod.discard_turn(self.reopen(), tid)
        return ctx.exception.report.codes()


class SeasonCloseTest(GovernanceCase):
    def test_season_math_and_projects(self):
        """SM §30: renda − (despesa + tributo + projetos) = saldo; projeto avança uma estação."""
        self.found(tributo=0.1)
        tid = self.season_turn()
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])
        d = self.load(DOM)
        self.assertEqual(d["tesouro_copper"], 100000 + 250000 - (180000 + 25000 + 40000))
        self.assertEqual(d["projetos"][0]["estacoes_restantes"], 1)
        self.assertEqual(d["historico"][0]["saldo"], 5000)

    def test_close_requires_event_and_reports(self):
        self.found()
        self.assertIn("DOMAIN_EVENT_REQUIRED", self.refused(self.season_turn(events=())))
        self.assertIn("DELEGATION_REPORT", self.refused(self.season_turn(reports=())))

    def test_hand_edited_treasury_is_refused(self):
        def inflate(turn):
            for o in turn["state_changes"]:
                if o["path"] == "tesouro_copper":
                    o["value"] += 999999
        self.found()
        self.assertIn("DOMAIN_SEASON_MISMATCH", self.refused(self.season_turn(tamper=inflate)))

    def test_one_close_per_season_and_skips_catch_up(self):
        """Skip não apaga estação: fecha a mais antiga em aberto, uma por vez (SM §30)."""
        self.found()
        tid = self.season_turn()
        apply_turn(self.reopen(), tid)
        with self.assertRaises(EngineError) as ctx:
            dom_mod.season_plan(self.reopen(), "dom_vale")
        self.assertEqual(ctx.exception.code, "DOMAIN_SEASON_TWICE")
        res = turns_mod.advance_time(self.reopen(), 180 * DAY)
        self.assertIn("DOMAIN_SEASON_OPEN", [w["code"] for w in res["warnings"]])
        self.assertTrue(any("Período novo em dom_vale" in p for p in res["world_tick"]["pending"]))
        first = dom_mod.season_plan(self.reopen(), "dom_vale")
        self.assertEqual(first["record"]["label"], "Verão de 450")
        self.assertTrue(first["pending"][0].startswith("atraso"))
        tid = self.season_turn()
        apply_turn(self.reopen(), tid)
        self.assertEqual(dom_mod.season_plan(self.reopen(), "dom_vale")["record"]["label"], "Outono de 450")

    def test_household_allowance_is_paid_by_the_season(self):
        """rules/domain.json#household (decisão do autor, 2026-10-27): a mesada que o chefe
        decidiu fica na ficha do domínio, o fechamento a paga a quem é da casa e a conta como despesa; mal formada é recusada."""
        self.assert_refused("SCHEMA", intent={"type": "world.domain"},
                            state_changes=[create("rules", DOM, sheet(mesadas=[{"para": PC, "copper": 400}]))])
        before = self.char()["money"]["copper"]
        self.found(mesadas=[{"para": PC, "copper": 400, "decidido": "T0 pelo chefe: o herdeiro vive na corte"}])
        tid = self.season_turn()
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])
        self.assertEqual(self.char()["money"]["copper"], before + 400)
        self.assertEqual(self.load(DOM)["tesouro_copper"], 100000 + 250000 - (180000 + 40000 + 400))

    def test_allowance_outside_the_purse_is_expense_only(self):
        """economy.json#npc_money.household (recado nº 24, 2026-11-06): a mesada a quem está fora da bolsa do PC sai do tesouro
        e não credita saldo; de 300 ou mais, o fechamento lembra que o que ele faz com ela é decisão dele."""
        self.found(mesadas=[{"para": "npc_bruno", "copper": 400, "decidido": "T0 pela Ana: o ministro mora no castelo"}])
        plan = dom_mod.season_plan(self.reopen(), "dom_vale")
        self.assertFalse(any(o.get("file", "").endswith("npc_bruno.json") for o in plan["ops"]))
        self.assertTrue(any("mesada de npc_bruno" in p and "agent_state" in p for p in plan["pending"]), plan["pending"])
        tid = self.season_turn()
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])
        self.assertNotIn("money", self.char("npc_bruno"))
        self.assertEqual(self.load(DOM)["tesouro_copper"], 100000 + 250000 - (180000 + 40000 + 400))

    def test_debt_interest_enters_the_season(self):
        """SM §30-A-2: tesouro negativo só com dívida registrada; juros por estação são despesa."""
        self.assert_refused("DEBT_UNREGISTERED", intent={"type": "world.domain"}, state_changes=[create("rules", DOM, sheet(tesouro_copper=-50000))])
        self.found(tesouro_copper=-50000, divida=[{"id": "d1", "credor": "Banco do Vale", "principal_copper": 100000, "juros_estacao": 0.05}])
        plan = dom_mod.season_plan(self.reopen(), "dom_vale")
        self.assertEqual(plan["record"]["juros"], 5000)
        # piloto j3, T000011: o relatório dava a sobra sem os juros (149 Ouros) e o fechamento cobraria 89
        report = dom_mod.domain_report(self.reopen(), "dom_vale")["estacao"]
        self.assertEqual(report["saldo_copper"], plan["record"]["saldo"])
        self.assertEqual(report["juros_copper"], 5000)


class WorldPaceTest(GovernanceCase):
    """Ritmo do mundo (rules/calendar.json#world_pace; decisão do autor, 2026-11-13: a dante nunca fechou uma estação em
    267 turnos): no instantâneo o domínio fecha toda semana, com o fluxo na fração do período e o projeto inteiro por fechamento."""
    world_pace = "instantaneo"

    def test_instant_close_is_weekly_with_the_fraction(self):
        self.found(tributo=0.1)
        plan = dom_mod.season_plan(self.reopen(), "dom_vale")
        r = plan["record"]
        self.assertTrue(r["label"].startswith("semana de "), r["label"])
        self.assertEqual(r["renda"], round(250000 * 7 / 90))
        self.assertEqual(r["despesa"], round(180000 * 7 / 90) + round(25000 * 7 / 90) + 40000)  # o projeto cobra a parcela inteira
        tid = self.season_turn()
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])
        self.assertEqual(self.load(DOM)["projetos"][0]["estacoes_restantes"], 1)
        with self.assertRaises(EngineError):
            dom_mod.season_plan(self.reopen(), "dom_vale")
        res = turns_mod.advance_time(self.reopen(), 7 * DAY)
        self.assertTrue(any("Período novo em dom_vale (semana)" in p for p in res["world_tick"]["pending"]))
        self.assertTrue(dom_mod.season_plan(self.reopen(), "dom_vale")["record"]["label"].startswith("semana de "))

    def test_rumor_and_migration_follow_the_pace(self):
        from engine.world import rumor_reach

        c = self.reopen()
        fast = {x["to"]: x["day"] for x in rumor_reach(c, "loc_vila", START_DAY)}
        self.set_pace("realista")
        slow = {x["to"]: x["day"] for x in rumor_reach(self.reopen(), "loc_vila", START_DAY)}
        far = max(slow, key=slow.get)
        self.assertLess(fast[far] - START_DAY, slow[far] - START_DAY)
        self.assertEqual(fast[far] - START_DAY, max(1, -(-(slow[far] - START_DAY) // 12)))

    def test_bad_pace_is_refused(self):
        self.set_pace("relampago")
        from engine.validate import validate_campaign

        self.assertIn("WORLD_PACE", validate_campaign(self.reopen()).codes())


INV_BANK = {"id": "inv_banco", "nome": "Banco do Vale", "tipo": "inovacao", "natureza": "credito", "capital_copper": 4000000,
            "margem": 0.2, "pracas": ["loc_vila"]}


class InvestmentTest(GovernanceCase):
    """rules/domain.json#investment (decisão do autor, 2026-11-13): investir é uma linha; a melhoria comum rende o retorno do
    mundo; a inovação do reencarnado rende pela praça, sem faixa."""

    def setUp(self) -> None:
        super().setUp()
        c = self.reopen()
        loc = c.load_copy("world/locations/loc_vila.json")
        loc.update(population=2500, size="vila_grande")
        c.write_now("world/locations/loc_vila.json", loc)
        self.origin("reincarnated")
        self.found(investimentos=[], tesouro_copper=10**7)

    def origin(self, origin):
        c = self.reopen()
        pc = c.load_copy(f"entities/characters/{PC}.json")
        pc["profile"]["origin"] = origin
        c.write_now(f"entities/characters/{PC}.json", pc)
        meta = c.load_copy("campaign.json")
        meta["config"]["background"] = {"previous_life": "contador", "profile": "especialista", "domains": ["finanças"]}
        c.write_now("campaign.json", meta)
        self.reopen()

    def invest(self, inv, paid=True):
        ops = [op("rules", "append", DOM, "investimentos", inv)]
        if paid:
            ops.append(op("rules", "inc", DOM, "tesouro_copper", -inv["capital_copper"], reason=f"investimento:{inv['id']}"))
        return ops

    def test_capital_must_be_paid(self):
        ops = self.invest(dict(INV_BANK), paid=False)
        self.assert_refused("INVESTMENT_UNPAID", intent={"type": "world.domain"}, state_changes=ops)
        self.assertTrue(self.play(intent={"type": "world.domain"}, state_changes=self.invest(dict(INV_BANK)))["ok"])

    def test_innovation_income_is_the_market_not_a_band(self):
        """O banco empresta até 25% do PIB da praça e cobra o juro do jogador: 2500 × 1,4 Ouro × 25% = 875 Ouros/ano."""
        self.play(intent={"type": "world.domain"}, state_changes=self.invest(dict(INV_BANK)))
        x = dom_mod.investment_income(self.reopen(), self.load(DOM), 360)[0]
        self.assertEqual(x["procura_ano"], round(2500 * 1.4 * 2000 * 0.25))
        self.assertEqual(x["copper"], round(x["procura_ano"] * 0.2))  # o capital passa da procura: o teto é a praça
        rich = dict(INV_BANK, margem=0.9)  # juro alto não tem teto de regra
        self.assertEqual(dom_mod.investment_income(self.reopen(), {**self.load(DOM), "investimentos": [rich]}, 360)[0]["copper"],
                         round(x["procura_ano"] * 0.9))
        plan = dom_mod.season_plan(self.reopen(), "dom_vale")
        self.assertEqual(plan["record"]["investimentos"][0]["copper"], round(x["procura_ano"] * 0.2 * 90 / 360))
        self.assertEqual(plan["record"]["renda"], 250000 + plan["record"]["investimentos"][0]["copper"])

    def test_common_improvement_pays_the_world_return_under_the_ceiling(self):
        mill = {"id": "inv_moinho", "nome": "Moinho", "tipo": "comum", "capital_copper": 400000}
        self.play(intent={"type": "world.domain"}, state_changes=self.invest(mill))
        self.assertEqual(dom_mod.investment_income(self.reopen(), self.load(DOM), 360)[0]["copper"], 40000)
        huge = dict(mill, capital_copper=10**9)
        got = dom_mod.investment_income(self.reopen(), {**self.load(DOM), "investimentos": [huge]}, 90)[0]["copper"]
        self.assertLess(got, 10**8 // 4)  # a concorrência segura a melhoria comum no teto anti-inflação

    def test_innovation_is_never_copied(self):
        """domain.json#investment.inovacao.copy (decisão do autor, 2026-11-13): quem viu, roubou ou trabalhou com o
        reencarnado imita pior, sem dividir a procura; o Mestre não abre concorrência para o que ele trouxe."""
        self.play(intent={"type": "world.domain"}, state_changes=self.invest(dict(INV_BANK)))
        self.assert_refused("INNOVATION_COPIED", intent={"type": "world.domain"},
                            state_changes=[op("rules", "set", DOM, "investimentos[id=inv_banco].concorrentes", 1,
                                              reason="o cozinheiro do PC abriu a dele")])

    def test_copy_of_the_reincarnated_work_warns_in_thread_and_menu(self):
        """Achado giraud_ashton T000003/T000018: a sessão zero pôs «cópias piratas» do livro do PC num fio e o menu ofereceu
        caçar o pirata. Com PC reencarnado, a cópia que vende em fio, rumor, evento ou menu avisa (COPY_THREAT); o reason
        que cita a regra não conta."""
        warns = lambda res: [w["code"] for w in res["warnings"]]  # noqa: E731
        menu = {"options": ["Farejar quem vende as cópias piratas do livro", "Voltar", "Dormir"], "free": "4. Outra ação (descreva)"}
        self.assertIn("COPY_THREAT", warns(self.play(menu=menu)))
        fixed = op("rules", "set", DOM, "tesouro_copper", 10**7, reason="sem cópia pirata")
        self.assertNotIn("COPY_THREAT", warns(self.play(intent={"type": "world.domain"}, state_changes=[fixed])))
        self.origin("native")
        self.assertNotIn("COPY_THREAT", warns(self.play(menu=menu)))  # nativo: a cópia é do mundo

    def test_innovation_is_the_reincarnated_and_sells_where_it_reaches(self):
        self.origin("native")
        self.assert_refused("INNOVATION_NATIVE", intent={"type": "world.domain"}, state_changes=self.invest(dict(INV_BANK)))
        self.origin("reincarnated")
        far = dict(INV_BANK, pracas=["loc_ars"])
        c = self.reopen()
        ars = {**c.location("loc_ars"), "population": 200000, "size": "cidade_grande"}
        c.write_now("world/locations/loc_ars.json", ars)
        self.assert_refused("INVESTMENT_REACH", intent={"type": "world.domain"}, state_changes=self.invest(far))


INST = {"id": "inst_arquivo", "nome": "Arquivo da Inteligência", "tipo": "arquivo", "dono": "npc_bruno",
        "custo_estacao_copper": 10000, "ganha": [], "perde": ["npc_bruno"], "eixos": ["legitimidade"]}


class InstitutionTest(GovernanceCase):
    """Motor de instituição (plano do Dev, opção A, decisão do autor 2026-11-02; achado 1 do j3: a regra de mesa era texto e
    nada a lia depois): rules/domain.json#institutions."""

    def report(self, resultado):
        return [REPORT, {"domain": "dom_vale", "instituicao": "inst_arquivo", "dono": "npc_bruno", "resultado": resultado,
                         "relatorio": "Três cartas cifradas no arquivo."}]

    def close(self, resultado):
        tid = self.season_turn(reports=self.report(resultado))
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])
        turns_mod.advance_time(self.reopen(), 90 * DAY)
        return self.load(DOM)["instituicoes"][0]

    def test_institution_costs_matures_and_answers_each_season(self):
        self.found(instituicoes=[INST])
        self.assertIn("INSTITUTION_REPORT", self.refused(self.season_turn()))  # sem "produziu, falhou ou nada?"
        self.assertIn("INSTITUTION_REPORT", self.refused(self.season_turn(reports=self.report("talvez"))))
        inst = self.close("nada")
        self.assertEqual((inst["maturacao"], inst["estado"]), (1, "nova"))  # arquivo: 2 estações para valer
        self.assertEqual(self.load(DOM)["tesouro_copper"], 100000 + 250000 - (180000 + 40000 + 10000))
        self.assertEqual((self.close("produziu")["estado"]), "funcionando")
        self.assertEqual((self.close("falhou")["estado"]), "falhando")
        self.assertEqual((self.close("produziu")["estado"]), "funcionando")

    def test_fund_gap_is_paid_by_the_guarantor(self):
        """j3, Caixa da Guarda: a viúva recebe antes de qualquer despesa; o rombo do fundo sai do tesouro."""
        fundo = {"saldo_copper": 1000, "entrada_estacao_copper": 500, "saidas": [{"para": "viúvas", "copper_estacao": 3000}],
                 "garantidor": "tesouro"}
        self.found(instituicoes=[dict(INST, tipo="oficio", custo_estacao_copper=0, fundo=fundo)])
        plan = dom_mod.season_plan(self.reopen(), "dom_vale")
        self.assertEqual(plan["record"]["garantia"], 1500)
        self.assertEqual(dom_mod.domain_report(self.reopen(), "dom_vale")["estacao"]["saldo_copper"], plan["record"]["saldo"])
        self.close("nada")
        d = self.load(DOM)
        self.assertEqual(d["instituicoes"][0]["fundo"]["saldo_copper"], 0)
        self.assertEqual(d["tesouro_copper"], 100000 + 250000 - (180000 + 40000 + 1500))

    def test_owner_and_loser_need_a_face(self):
        """Adendo do laudo do Designer: o "quem perde" aponta para alguém com ficha, ou ninguém cobra (D4)."""
        for bad in (dict(INST, perde=["pot_asura"]), dict(INST, dono="npc_carla"), dict(INST, tipo="taverna")):
            self.assert_refused("INSTITUTION_FACELESS" if bad["tipo"] != "taverna" else "SCHEMA", intent={"type": "world.domain"},
                                state_changes=[create("rules", DOM, sheet(instituicoes=[bad]))])
        mp = "world/political_map.json"
        self.play(intent={"type": "world.domain"}, state_changes=[op("world", "set", mp, "powers[id=pot_asura].face", "npc_bruno")])
        self.found(instituicoes=[dict(INST, perde=["pot_asura"])])

    def test_institution_moves_its_region_and_its_source(self):
        """Leva B do plano (decisão do autor, 2026-11-02; j3 T03, T10): a lei que produziu dá o passo de região onde opera e
        +5% da fonte que ela toca; a que falhou os tira. O pedágio do j3 saiu de cabeça (300/400/200), e o +2/+2 também."""
        fontes = [{"nome": "trigo", "renda_estacao_copper": 150000, "regiao": "loc_vila"}, {"nome": "pedágio", "renda_estacao_copper": 100000}]
        self.found(fontes=fontes, instituicoes=[dict(INST, tipo="lei", regioes=["loc_vila"], fonte="pedágio")])
        self.close("produziu")
        d = self.load(DOM)
        self.assertEqual((d["sentimento"]["loc_vila"]["aprovacao"], d["fontes"][1]["renda_estacao_copper"], d["renda_estacao"]),
                         (60, 105000, 255000))
        self.close("falhou")
        d = self.load(DOM)
        self.assertEqual((d["sentimento"]["loc_vila"]["aprovacao"], d["fontes"][1]["renda_estacao_copper"], d["renda_estacao"]),
                         (55, 99750, 249750))


class ThroneTest(GovernanceCase):
    """Leva B do plano do motor de instituição (decisão do autor, 2026-11-02; achado 3 do j3): legitimidade medida dos insumos
    do SM §30, o passo da aprovação por alcance, as fontes com número (rules/domain.json#legitimacy, #popular_sentiment, #sources)."""

    def test_legitimacy_is_measured_from_the_inputs(self):
        self.refuse_sheet("SCHEMA", trono={"desde_ano": 449, "direito": "usurpacao", "milis": "neutra"})
        self.found(trono={"desde_ano": 449, "direito": "conquista", "milis": "neutra"}, tratados=[{"com": "pot_asura", "obrigacoes": []}])
        self.assertEqual(dom_mod.domain_report(self.reopen(), "dom_vale")["legitimidade"]["pontos"], 2)  # Thalmark: o parvenu
        self.play(intent={"type": "world.domain"}, state_changes=[op("rules", "set", DOM, "trono.milis", "uncao")])
        self.assertEqual(dom_mod.domain_report(self.reopen(), "dom_vale")["legitimidade"]["pontos"], 4)  # o peso da unção

    def test_approval_moves_by_the_reach_of_the_decision(self):
        self.found()
        path = "sentimento.loc_vila.aprovacao"
        self.assert_refused("APPROVAL_STEP", intent={"type": "world.domain"}, state_changes=[op("rules", "set", DOM, path, 57)])
        self.assert_refused("APPROVAL_STEP", intent={"type": "world.domain"},
                            state_changes=[op("rules", "set", DOM, path, 60, reason="alcance:local")])
        self.play(intent={"type": "world.domain"}, state_changes=[op("rules", "set", DOM, path, 60, reason="alcance:regiao")])

    def test_sources_add_up_to_the_income(self):
        self.refuse_sheet("DOMAIN_SOURCES", fontes=[{"nome": "trigo", "renda_estacao_copper": 100000}])
        self.found(fontes=[{"nome": "trigo", "renda_estacao_copper": 250000}])
        soldo = self.u.rules("economy")["soldo"]["copper_per_month"]
        self.assertEqual((soldo["leva"], soldo["guarda"], soldo["cavaleiro"]), (300, 600, 2400))  # j3: 64.800 = 1/50 de 1.800 guardas

    def refuse_sheet(self, code, **over):
        self.assert_refused(code, intent={"type": "world.domain"}, state_changes=[create("rules", DOM, sheet(**over))])


class DomainSheetTest(GovernanceCase):
    def refuse(self, code, **over):
        self.assert_refused(code, intent={"type": "world.domain"}, state_changes=[create("rules", DOM, sheet(**over))])

    def test_budget_delegation_and_ministries(self):
        base = sheet()["ministros"][0]
        self.refuse("DOMAIN_BUDGET", ministros=[dict(base, verba_estacao_copper=900000)])
        self.refuse("SCHEMA", ministros=[dict(base, delegacao="circuito_fechado")])  # sem gatilhos
        self.refuse("SCHEMA", ministros=[base, dict(base, traco="outro")])  # pasta com dois titulares
        self.refuse("MINISTER_REF", ministros=[dict(base, npc=PC)])  # o governante não é ministro
        self.found(ministros=[dict(base, delegacao="circuito_fechado", gatilhos=["a cada 100 depositantes, rever reservas"])])

    def test_military_is_proportional(self):
        self.refuse("MILITARY_PROPORTION", militar={"guarda": 1000})
        self.refuse("MILITARY_PROPORTION", militar={"leva": 2000})
        self.found(militar={"guarda": 1000, "reason": "mercenários pagos pelo Banco do Vale"})

    def test_treaty_regent_and_suzerain_exist(self):
        self.refuse("POLITICAL_DISCIPLINE", tratados=[{"com": "fac_fantasma", "tipo": "comercio", "obrigacoes": []}])
        self.refuse("REF", regente="npc_inexistente")
        self.refuse("REF", suserano="fac_fantasma")
        self.found(tratados=[{"com": "fac_guarda", "tipo": "defesa", "obrigacoes": []}], regente="npc_bruno")

    def test_treaty_obligation_with_a_deadline_is_on_the_calendar(self):
        """Achado dante_silbern T000231–T000234: o tratado com a Coroa prometeu o conserto da ponte e 40 guardas, e só o arauto
        e a saída dos guardas foram agendados. Escolha do autor (2026-11-08, pop-up): tratado novo diz as obrigações, cada uma
        com o agendamento (schedule) ou sem_prazo com o porquê (rules/domain.json#treaty_obligations); o antigo só avisa."""
        ponte = {"quem": "fac_guarda", "o_que": "conserta a ponte"}
        self.refuse("TREATY_OBLIGATIONS", tratados=[{"com": "fac_guarda", "termos": "defesa e ponte"}])
        self.refuse("SCHEMA", tratados=[{"com": "fac_guarda", "obrigacoes": [ponte]}])  # nem data nem porquê
        self.refuse("REF", tratados=[{"com": "fac_guarda", "obrigacoes": [dict(ponte, schedule="SCH9999")]}])
        sch = {"id": "SCH0099", "day": START_DAY + 30, "description": "A guarda conserta a ponte", "status": "pending",
               "event": {"type": "world", "summary": "A ponte é consertada", "location": "loc_vila", "importance": 3}}
        self.play(intent={"type": "world.domain"}, state_changes=[op("world", "append", "agent_state/world.json", "scheduled", sch)])
        self.found(tratados=[{"com": "fac_guarda", "obrigacoes": [dict(ponte, schedule="SCH0099"),
                                                                  {"quem": PC, "o_que": "neutralidade", "sem_prazo": "enquanto o rei viver"}]}])

    def test_tax_outside_band_warns(self):
        res = self.found(imposto=0.4)
        self.assertIn("TAX_OUT_OF_BAND", [w["code"] for w in res["warnings"]])

    def test_dead_minister_leaves_the_post_empty(self):
        self.found()
        self.assert_refused("MINISTER_REF", state_changes=[op("rules", "set", "entities/characters/npc_bruno.json", "status", "dead")])

    def test_report_alerts(self):
        self.found(renda_estacao=5_000_000, capital="loc_ars")
        alerts = dom_mod.domain_report(self.reopen(), "dom_vale")["alertas"]
        self.assertTrue(any("anti-inflação" in a for a in alerts))
        self.assertTrue(any("regente" in a for a in alerts))  # Ana está na vila, a capital é Ars

    def test_faceless_opposition_is_named(self):
        """Achado D4 do Designer, j3 T07–T12: as casas antigas, Markien e Valdren não reagiram a 6 atos públicos que as
        atingiam, porque ninguém delas tinha ficha. Potência hostil, rival ou fria precisa de um rosto que o mundo vivo
        alcance (decisão do autor, 2026-11-02: lembrete no turn new)."""
        mp = "world/political_map.json"
        self.play(intent={"type": "world.domain"}, state_changes=[op("world", "set", mp, "powers[id=pot_asura].relation_to_pc", "hostile")])
        self.assertEqual(dom_mod.faceless_opposition(self.reopen()), ["Reino de Asura (hostile)"])  # "Darius" é só nome
        self.play(intent={"type": "world.domain"}, state_changes=[op("world", "set", mp, "powers[id=pot_asura].face", "npc_bruno")])
        self.assertEqual(dom_mod.faceless_opposition(self.reopen()), [])


if __name__ == "__main__":
    unittest.main()
