"""Conhecimento individual: cada personagem sabe só o que viu, ouviu ou já sabia.

Regras: conhecimento efetivo = próprio ∪ região (cadeia de locais) ∪
facções (engine/knowledge.py); NPC decide só com o que sabe e reage só ao
que percebeu (agents/npc.md); testemunhas aprendem automaticamente;
conhecimento da Terra só no reencarnado (SM §5-A); máximo de 1 reencarnado
(SM §5).
"""

from __future__ import annotations

import unittest

from support import PC, SandboxCase, character, create, op

from engine import turns as turns_mod
from engine.apply import ValidationFailed, apply_turn
from engine.errors import EngineError
from engine.knowledge import knowledge_ids, knowledge_of, who_knows


class KnowledgeTest(SandboxCase):
    def kid(self, holder: str, text: str) -> str:
        items = self.reopen().load(f"knowledge/{holder}.json")["items"]
        return next(i["id"] for i in items if text in i["belief"])

    def beliefs(self, who: str) -> list[str]:
        return [i["belief"] for i in knowledge_of(self.reopen(), who)]

    def test_effective_knowledge_composition(self):
        bruno = self.beliefs("npc_bruno")
        carla = self.beliefs("npc_carla")
        davi = self.beliefs("npc_davi")
        rumor, secret = "A estrada de Ars anda perigosa", "A patrulha passa pelo vau ao amanhecer"
        self.assertIn("O moleiro deve dinheiro ao agiota", bruno)  # próprio
        self.assertIn(rumor, bruno)  # região: a vila fica em Roa
        self.assertNotIn(secret, bruno)  # não é da guarda
        self.assertIn(secret, carla)  # membro da facção
        self.assertNotIn(rumor, davi)  # Davi está em Ars, fora da cadeia de Roa
        self.assertNotIn("O tesouro está enterrado sob o carvalho", bruno)  # segredo de outro

    def test_knowledge_follows_location(self):
        rumor = "A estrada de Ars anda perigosa"
        self.assertNotIn(rumor, self.beliefs("npc_davi"))
        self.play(intent={"type": "explore.travel", "actor": "npc_davi"},
                  state_changes=[op("world", "set", "entities/characters/npc_davi.json", "location", "loc_vila")])
        self.assertIn(rumor, self.beliefs("npc_davi"))

    def test_witnesses_learn_and_absent_do_not(self):
        res = self.play(events=[{"type": "discovery", "summary": "Ana encontra um mapa no poço", "actors": [PC],
                                 "location": "loc_vila", "witnesses": ["npc_carla"], "importance": 4}])
        ev = res["assigned"]["events"][0]
        holders = {h["holder"] for h in who_knows(self.reopen(), ev)}
        self.assertEqual(holders, {PC, "npc_carla"})
        self.assertNotIn("Ana encontra um mapa no poço", self.beliefs("npc_bruno"))
        self.assertNotIn("Ana encontra um mapa no poço", self.beliefs("npc_davi"))
        item = next(i for i in knowledge_of(self.c, "npc_carla") if i.get("event") == ev)
        self.assertEqual(item["source"], "witnessed")
        # a saída do apply diz de quem é cada K (achado do replay da poda T000206: o DM pôs na NPC um K do PC)
        from engine.cli import knowledge_by_holder

        line = knowledge_by_holder(self.reopen(), res["assigned"]["knowledge"])
        self.assertRegex(line, rf"{PC} K\d+")
        self.assertRegex(line, r"npc_carla K\d+")

    def test_private_deduction_does_not_ride_the_event_summary(self):
        """Achado klein_caelwyn T000065: o summary 'Cordélia, Nayra e Bettina o ligam ao herdeiro' virou 'witnessed' de
        todos, inclusive de Ithriel, que falhou na dedução. Dedução/segredo de só parte dos presentes no mesmo turno →
        aviso; 'public_summary' (o visível) é o que as testemunhas aprendem (conhecimento só do que se adquiriu)."""
        seen = "Ana tira os óculos no poço"
        ev = {"type": "social", "summary": seen + "; Carla a liga à herdeira", "actors": [PC, "npc_carla"],
              "location": "loc_vila", "witnesses": ["npc_bruno"], "importance": 3}
        ded = [{"holder": "npc_carla", "item": {"belief": "Ana é a herdeira", "about": [PC], "source": "deduced", "secret": True}}]
        res = self.play(events=[ev], knowledge_changes=ded)
        self.assertIn("SUMMARY_MAY_LEAK", [w["code"] for w in res["warnings"]])

        self.assertIn('event … --public "', next(w["message"] for w in res["warnings"] if w["code"] == "SUMMARY_MAY_LEAK"))
        res = self.play(events=[dict(ev, public_summary=seen)], knowledge_changes=ded)
        self.assertNotIn("SUMMARY_MAY_LEAK", [w["code"] for w in res["warnings"]])
        mine = [i["belief"] for i in knowledge_of(self.reopen(), "npc_bruno") if i.get("event") == res["assigned"]["events"][0]]
        self.assertEqual(mine, [seen])
        res = self.play(events=[ev], knowledge_changes=[dict(d, holder=h) for d in ded for h in ("npc_carla", "npc_bruno", PC)])
        self.assertNotIn("SUMMARY_MAY_LEAK", [w["code"] for w in res["warnings"]])  # todos deduziram: nada vaza

    def test_names_alone_do_not_make_a_leak(self):
        """A dedução de Greta e o summary do desjejum só dividiam o nome
        e 'tarde', no limiar. Nome de personagem diz quem, não o que se deduziu, e sai da conta (no histórico: dante 7 → 3
        avisos; klein 7 → 7, um falso a menos e um vazamento real a mais, T000023)."""
        ev = {"type": "social", "summary": "Bruno chama Carla para a tarde; Carla olha para Bruno", "location": "loc_vila",
              "actors": ["npc_bruno", "npc_carla"], "witnesses": [PC], "importance": 3}
        ded = [{"holder": "npc_carla", "item": {"belief": "Bruno sabe de alguma coisa sobre a conversa da tarde",
                                                "about": ["npc_bruno"], "source": "deduced"}}]
        res = self.play(events=[ev], knowledge_changes=ded)
        self.assertNotIn("SUMMARY_MAY_LEAK", [w["code"] for w in res["warnings"]])

    def test_what_was_said_aloud_is_not_a_leak(self):
        """A dedução de Edric repetia o que Ivo disse diante da mesa,
        e o aviso disparou. Vaza quem narra o pensamento (rules/narration.json#summary_mind_verbs); no histórico das duas
        campanhas, 13 avisos viram 6 e os 5 vazamentos reais ficam."""
        said = "Bruno diz diante da mesa que o castelão vai querer ver a herdeira com os próprios olhos"
        ev = {"type": "social", "summary": said, "location": "loc_vila", "actors": ["npc_bruno"],
              "witnesses": [PC, "npc_carla"], "importance": 3}
        ded = [{"holder": "npc_carla", "item": {"belief": "O castelão vai querer ver a herdeira com os próprios olhos",
                                                "about": [PC], "source": "deduced"}}]
        res = self.play(events=[ev], knowledge_changes=ded)
        self.assertNotIn("SUMMARY_MAY_LEAK", [w["code"] for w in res["warnings"]])
        res = self.play(events=[dict(ev, summary=said + "; Carla deduz que o castelão vai querer ver a herdeira")],
                        knowledge_changes=ded)
        msg = next(w["message"] for w in res["warnings"] if w["code"] == "SUMMARY_MAY_LEAK")
        self.assertIn("('deduz')", msg)

    def test_invalid_source_and_confidence_list_the_valid_values(self):
        """'--source read' e '--confidence 0.8' eram recusados sem
        dizer o que vale (engine/knowledge.py SOURCES, CONFIDENCE)."""
        for item, valid in (({"source": "read"}, "witnessed, told, rumor"), ({"source": "told", "via": "npc_bruno",
                                                                             "confidence": "0.8"}, "high, medium, low")):
            tid = self.propose(knowledge_changes=[{"holder": "npc_carla", "item": dict(item, belief="a ponte caiu")}])
            with self.assertRaises(ValidationFailed) as ctx:
                apply_turn(self.reopen(), tid)
            self.assertIn(valid, " ".join(e["message"] for e in ctx.exception.report.errors))
            turns_mod.discard_turn(self.reopen(), tid)

    def test_npc_cannot_use_unknown_knowledge(self):
        secret = self.kid("_faction_fac_guarda", "patrulha")
        self.assert_refused("NPC_UNKNOWN_KNOWLEDGE", npc_decisions=[
            {"npc": "npc_bruno", "decision": "avisa os bandidos da patrulha", "uses_knowledge": [secret], "perceived": []}])
        # Carla é da guarda: pode usar
        self.play(npc_decisions=[{"npc": "npc_carla", "decision": "muda o horário da patrulha", "uses_knowledge": [secret],
                                  "perceived": []}])
        state = self.load("agent_state/npc_carla.json")
        self.assertEqual(state["last_decision"]["uses_knowledge"], [secret])

    def test_turn_new_shows_what_npcs_in_scene_want_and_remember(self):
        """Pedido do autor (2026-10-21, a profundidade das mesas): o turn new dava o PC e nada dos NPCs; com as mesmas
        regras, a dante citava K em 100% das decisões e a klein em 8%. Cada NPC da cena sai com humor, o que quer e as
        lembranças mais recentes sobre quem está ali (rules/social.json#npc_in_scene; agents/npc.md)."""
        from engine.memory import npc_lines

        self.play(knowledge_changes=[
            {"holder": "npc_bruno", "item": {"belief": "Carla treina sozinha antes do sol", "about": ["npc_carla"], "source": "witnessed"}},
            {"holder": "npc_bruno", "item": {"belief": "Davi esconde um mapa", "about": ["npc_davi"], "source": "deduced"}}])
        self.play(time={"advance_minutes": 1440})  # o conhecimento leva o dia do fim do turno
        self.play(knowledge_changes=[
            {"holder": "npc_bruno", "item": {"belief": "Carla sorri na praça", "about": ["npc_carla"], "source": "witnessed"}}])
        lines = "\n".join(npc_lines(self.reopen()))
        kid = self.kid("npc_bruno", "Carla treina")
        self.assertIn("Bruno (npc_bruno, 20 anos, 1,64 m) · calmo · quer: proteger a vila", lines)  # sem intenção, o objetivo ativo
        self.assertIn(f"{kid} Carla treina sozinha", lines)
        self.assertNotIn("Carla sorri", lines)  # o de hoje o GM já tem na cena; o bloco traz o de antes
        self.assertNotIn("Davi esconde", lines)  # Davi não está na cena
        self.assertNotIn("moleiro", lines)  # lembrança só dele mesmo não é sobre quem está ali
        self.assertIn("Carla (npc_carla, 20 anos, 1,80 m) · humor não gravado · quer: nada gravado", lines)
        self.assertNotIn(PC + ")", lines)  # o PC tem a régua dele

    def test_secret_reaches_only_who_holds_it(self):
        """Leva 111 (revisão de outro agente): o NPC age como se soubesse o que só o GM sabe? A decisão é texto livre, e a
        sobreposição de palavras com o segredo alheio deu 80 avisos em 1.151 decisões das duas mesas, quase todos do
        próprio NPC que viveu o fato: não serve de aviso. A garantia fica na entrada do papel NPC: o 🫂 e o knows."""
        from engine.memory import npc_lines

        self.play(facts=[{"statement": "o castelão esconde o ouro no poço velho", "about": ["npc_bruno"], "secret": True}],
                  knowledge_changes=[{"holder": "npc_carla", "item": {"belief": "Bruno é filho bastardo do castelão",
                                                                       "about": ["npc_bruno"], "source": "deduced", "secret": True}}])
        self.play(time={"advance_minutes": 1440})  # o bloco traz o de antes de hoje
        c = self.reopen()
        bruno = [i["belief"] for i in knowledge_of(c, "npc_bruno")]
        self.assertFalse([b for b in bruno if "bastardo" in b or "poço velho" in b], bruno)
        lines = npc_lines(c)
        carla = next(l for l in lines if "(npc_carla" in l)
        self.assertIn("filho bastardo", carla)  # quem deduziu lembra
        self.assertFalse([l for l in lines if "(npc_carla" not in l and ("bastardo" in l or "poço velho" in l)], lines)

    def test_npc_in_scene_shows_the_voice_of_the_sheet(self):
        """Leva 45 (2026-10-27): a fala saía na voz do narrador, todos por aforismo; a voz do Ulrich na ficha ('bate a
        bengala no chão para fechar uma frase') nunca apareceu. O 🫂 traz profile.voice com o humor; ficha sem voz, nada."""
        from engine.memory import npc_lines

        self.play(state_changes=[op("rules", "set", "entities/characters/npc_bruno.json", "profile.voice",
                                    "fala devagar e conta nos dedos")])
        lines = npc_lines(self.reopen())
        self.assertIn("\n      voz: fala devagar e conta nos dedos", next(ln for ln in lines if "(npc_bruno" in ln))
        self.assertNotIn("voz:", next(ln for ln in lines if "(npc_carla" in ln))

    def test_npc_in_scene_neither_m_nor_f_shows_how_to_treat(self):
        """Achado dante_silbern T000138/T000146: Pernida (sex 'andrógino') saiu no feminino; o 🫂 não dizia o sexo, e o GM
        chutou. Sexo fora de m/f sai no 🫂 com o gênero gramatical gravado, ou o pedido de gravá-lo (e o aviso do validate)."""
        from engine.memory import npc_lines
        from engine.validate import validate_campaign

        self.play(state_changes=[op("rules", "set", "entities/characters/npc_bruno.json", "profile.sex", "andrógino")])
        line = next(ln for ln in npc_lines(self.reopen()) if "(npc_bruno" in ln)
        self.assertIn("andrógino, sem gênero gramatical gravado", line)
        self.assertIn("SEX_TREATMENT_UNSET", {w["code"] for w in validate_campaign(self.reopen()).warnings})
        self.play(state_changes=[op("rules", "set", "entities/characters/npc_bruno.json", "profile.grammatical_gender", "m")])
        lines = npc_lines(self.reopen())
        self.assertIn("(npc_bruno, 20 anos, 1,64 m) · andrógino, tratar no masculino gramatical · calmo", next(ln for ln in lines if "(npc_bruno" in ln))
        self.assertNotIn("gramatical", next(ln for ln in lines if "(npc_carla" in ln))  # m e f: nada
        self.assertNotIn("SEX_TREATMENT_UNSET", {w["code"] for w in validate_campaign(self.reopen()).warnings})

    def test_npc_in_scene_deciding_without_what_he_remembers_is_warned(self):
        """Recomendação 4 da pesquisa, decisões do autor (2026-10-22): o NPC
        em cena que decide sem citar a lembrança que o bloco 🫂 mostrou dele sobre quem está ali ganha aviso com os K
        (klein 60 de 67 nos últimos 40 turnos, dante 0 de 76); o bloco marca '⏳ sem prazo' no NPC que quer algo e não tem
        agendado (só no bloco: a dante também não agenda)."""
        from engine.memory import npc_lines

        self.play(time={"advance_minutes": 1440})  # a chegada de Ana (sessão zero) vira lembrança de antes de hoje
        arrival = self.kid("npc_bruno", "Ana chega")
        dec = {"npc": "npc_bruno", "decision": "acena para Ana", "uses_knowledge": [], "perceived": []}
        warn = lambda res: [w["message"] for w in res["warnings"] if w["code"] == "NPC_MEMORY_IGNORED"]  # noqa: E731
        self.assertIn(arrival, warn(self.play(npc_decisions=[dec]))[0])
        self.assertFalse(warn(self.play(npc_decisions=[dict(dec, uses_knowledge=[arrival])])))
        self.assertIn("Bruno (npc_bruno, 20 anos, 1,64 m) · calmo · quer: proteger a vila · ⏳ sem prazo", "\n".join(npc_lines(self.reopen())))
        due = {"id": "SCH0099", "day": self.reopen().today() + 3, "status": "pending", "description": "Bruno cobra o moleiro",
               "event": {"type": "social", "summary": "Bruno cobra o moleiro", "actors": ["npc_bruno"], "location": "loc_vila",
                         "importance": 3}}
        self.play(state_changes=[op("world", "append", "agent_state/world.json", "scheduled", due)])
        self.assertNotIn("⏳", "\n".join(npc_lines(self.reopen())).split("Bruno (npc_bruno, 20 anos, 1,64 m)")[1].split("\n")[0])

    def test_npc_entering_the_scene_is_shown_by_turn_add_and_not_charged(self):
        """Achado da simulação jogada (2026-10-22, arquivo/playtest:dev/playtest/relacoes_sim.py): quem entra na cena no próprio turno não
        estava no 🫂 do turn new, e o apply cobrava a lembrança dele (NPC_MEMORY_IGNORED) com K que o GM nunca viu. Agora o
        turn add mostra o 🫂 de quem entra, e o aviso vale só para quem o turn new mostrou (o Bruno, no teste acima)."""
        self.play(events=[{"type": "social", "summary": "Ana tira do rio o irmão de Davi", "actors": [PC], "witnesses": ["npc_bruno"],
                           "location": "loc_vila", "importance": 3}],
                  knowledge_changes=[{"holder": "npc_davi", "item": {"belief": "Ana salvou o irmão de Davi no rio", "about": [PC],
                                                                     "source": "told", "via": "fora:o barqueiro", "event": "@0", "link": "npc_bruno"}}])
        self.play(time={"advance_minutes": 1440})
        tid, _ = turns_mod.new_turn(self.reopen(), "chamo o Davi", "social.talk")
        res = turns_mod.add_pieces(self.reopen(), [f"set scene.present {PC},npc_bruno,npc_carla,npc_davi",
                                                   "npc npc_davi 'acena para Ana'", "set narrative 'Davi chega, uns 40 anos e 1,75 m.'"])
        self.assertTrue(any("Ana salvou o irmão de Davi" in ln for ln in res["npcs_entering"]), res["npcs_entering"])
        self.assertFalse(any("(npc_bruno" in ln for ln in res["npcs_entering"]))  # o Bruno o turn new já mostrou
        warned = [w for w in apply_turn(self.reopen(), tid)["warnings"] if w["code"] == "NPC_MEMORY_IGNORED"]
        self.assertFalse(warned, warned)

    def test_told_about_the_pc_by_someone_without_a_sheet_needs_its_source(self):
        """Achado DEV-20261203-SL-39 (klein T000136): o Baek soube pelo 'fora:' da gestão que o lance anônimo era do Klein,
        coisa que só o Klein e o app viram. O 'told' sobre o PC por quem não tem ficha aponta a origem no estado: o evento
        com alguém além do PC, ou um fato que não é segredo; o que o PC viveu sozinho ninguém conta."""
        told = lambda **kw: {"holder": "npc_davi", "item": {"belief": "Ana deu lance no lote do moinho", "about": [PC],  # noqa: E731
                                                              "source": "told", "via": "fora:o leiloeiro", **kw}}
        alone = {"type": "trade", "summary": "Ana dá lance no lote do moinho pelo papel do leiloeiro", "actors": [PC],
                 "location": "loc_vila", "importance": 2}
        self.assert_refused("KNOWLEDGE_NO_SOURCE", knowledge_changes=[told()])
        self.assert_refused("KNOWLEDGE_NO_SOURCE", events=[alone], knowledge_changes=[told(event="@0")])
        self.assert_refused("KNOWLEDGE_NO_SOURCE", facts=[{"statement": "Ana deu lance no moinho", "about": [PC], "secret": True}],
                            knowledge_changes=[told(fact="@f0")])
        seen = dict(alone, witnesses=["npc_bruno"])  # shaka T000091: testemunha além do PC não basta, pede o elo ou o público
        self.assert_refused("KNOWLEDGE_NO_SOURCE", events=[seen], knowledge_changes=[told(event="@0")])
        self.assert_refused("KNOWLEDGE_NO_SOURCE", events=[seen], knowledge_changes=[told(event="@0", link=PC)])
        self.play(events=[seen], knowledge_changes=[told(event="@0", link="npc_bruno")])
        self.play(events=[dict(alone, public_summary="alguém deu lance no moinho")], knowledge_changes=[told(event="@0")])
        self.play(facts=[{"statement": "Ana deu lance no moinho", "about": [PC]}], knowledge_changes=[told(fact="@f0")])
        fid = self.load("world/facts.json")["facts"][-1]["id"]
        self.play(knowledge_changes=[told(fact=fid), {"holder": "npc_davi", "item": {  # sem o PC no about: sem cobrança
            "belief": "O moinho vai a leilão", "source": "told", "via": "fora:o leiloeiro"}}])
        self.assertEqual(sum("lance no lote" in k["belief"] for k in self.load("knowledge/npc_davi.json")["items"]), 4)

    def test_npc_with_a_plan_entering_and_deciding_in_the_same_batch_is_refused(self):
        """Leva 45 (decisão do autor, 2026-10-27): na simulação, o GM fez o Ulrich esconder o guarda que o plano gravado
        dele mandava apontar; o 🫂 de quem entra só saía depois da decisão escrita. Quem entra na cena com plano gravado
        não decide no lote que o põe nela: a recusa traz o 🫂 dele, e o lote seguinte decide já lido. Sem plano, passa."""
        self.play(state_changes=[create("world", "agent_state/npc_davi.json",
                                        {"npc": "npc_davi", "goals": [], "plan": None, "intentions": ["vender o mapa ao Bruno"],
                                         "mood": "ansioso", "next_initiative": None, "last_decision": None, "reflections": []})])
        tid, _ = turns_mod.new_turn(self.reopen(), "chamo o Davi", "social.talk")
        enter = f"set scene.present {PC},npc_bruno,npc_carla,npc_davi"
        with self.assertRaises(EngineError) as ctx:
            turns_mod.add_pieces(self.reopen(), [enter, "npc npc_davi 'esconde o mapa de Ana'"])
        self.assertEqual(ctx.exception.code, "NPC_ENTERING_UNREAD")
        self.assertIn("quer: vender o mapa ao Bruno", ctx.exception.message)  # o 🫂 dele vem na recusa
        self.assertEqual(self.reopen().load(f"turns/{tid}.json")["npc_decisions"], [])  # nada gravado
        turns_mod.add_pieces(self.reopen(), [enter])
        res = turns_mod.add_pieces(self.reopen(), ["npc npc_davi 'oferece o mapa a Bruno na frente de Ana'"])
        self.assertEqual(res["added"], 1)

    def test_tie_cited_without_relationship_is_warned_and_shown_between_them(self):
        """Decisões do autor (2026-10-22): o laço que a ficha ou o que o NPC quer cita sem relação gravada ganha aviso
        NPC_TIE_UNRECORDED, de quem decide no turno ou nasce nele (klein 18 laços citados e 0 gravados, dante 7 e 1: o laço
        só no texto não chega ao contato nem à situação dramática da iniciativa); o laço gravado entre quem está na cena sai
        no bloco 🫂 numa linha 'entre eles'."""
        from engine.memory import npc_lines

        warn = lambda res: [w["message"] for w in res["warnings"] if w["code"] == "NPC_TIE_UNRECORDED"]  # noqa: E731
        dec = {"npc": "npc_bruno", "decision": "chama a guarda", "uses_knowledge": [], "perceived": [],
               "agent_state": {"intentions": ["convencer Carla a vigiar o moinho"]}}
        msg = warn(self.play(npc_decisions=[dec]))
        self.assertIn("npc_bruno cita npc_carla", msg[0])
        self.assertIn("op append relationships/npc_bruno edges", msg[0])
        self.assertIn("não grave laço falso", msg[0])  # achado dante_silbern T000089: o curtidor Otto sem ficha casava com npc_otto
        edge = {"to": "npc_carla", "bond": 3, "attitude": "friendly", "romance": False, "wants": "que ela vigie o moinho"}
        self.assertFalse(warn(self.play(npc_decisions=[dec], state_changes=[
            op("rules", "append", "relationships/npc_bruno.json", "edges", edge)])))
        self.assertIn("entre eles: Bruno → Carla (friendly, 3): quer que ela vigie o moinho", "\n".join(npc_lines(self.reopen())))
        rosa = character("npc_rosa", name="Rosa", location="loc_vila")
        rosa["profile"]["background"] = "Irmã mais nova de Bruno, criada no moinho"
        msg = warn(self.play(intent={"type": "creation.npc"},
                             state_changes=[create("rules", "entities/characters/npc_rosa.json", rosa)]))
        self.assertIn("npc_rosa cita npc_bruno", msg[0])
        self.assertIn("op create relationships/npc_rosa", msg[0])

    def test_hostile_offstage_citing_pc_private_life_without_cause_is_warned(self):
        """Autor, 2026-12-31 (shaka T000041, o Danzō com o relatório da visita da Hinata): a vida íntima do PC não vira
        informação, alavanca nem gancho do NPC hostil sem causa de antes do turno; o aviso PC_PRIVATE_LIFE_UNCAUSED troca o
        NPC_TIE_UNRECORDED desse par (que mandava gravar o laço de alavanca). Laço, facção, fio ou evento anterior é causa."""
        codes = lambda res: [w["code"] for w in res["warnings"]]  # noqa: E731
        msgs = lambda res, k: [w["message"] for w in res["warnings"] if w["code"] == k]  # noqa: E731
        self.play(state_changes=[
            create("rules", "entities/characters/npc_vilao.json", character("npc_vilao", name="Vorn", location="loc_vila")),
            create("rules", "entities/characters/npc_lia.json", character("npc_lia", name="Lia", location="loc_vila")),
            create("rules", "relationships/npc_vilao.json", {"from": "npc_vilao", "edges": [
                {"to": PC, "bond": 0, "attitude": "hostile", "romance": False, "wants": "o selo do PC"}]}),
            op("rules", "append", f"relationships/{PC}.json", "edges",
               {"to": "npc_lia", "bond": 3, "attitude": "friendly", "romance": True, "wants": ""})])
        dec = {"npc": "npc_vilao", "decision": "recebe do espião que Lia dormiu na casa do PC", "uses_knowledge": [],
               "perceived": [], "agent_state": {"intentions": ["saber o que Lia é para o PC"]}}
        res = self.play(npc_decisions=[dec])
        self.assertIn("npc_vilao é hostil ao PC e, fora de cena, cita npc_lia", msgs(res, "PC_PRIVATE_LIFE_UNCAUSED")[0])
        self.assertFalse([m for m in msgs(res, "NPC_TIE_UNRECORDED") if "npc_lia" in m])  # não manda gravar a alavanca
        dec2 = dict(dec, decision="manda reforçar a guarda do portão", agent_state={"intentions": ["pegar o selo"]})
        self.assertNotIn("PC_PRIVATE_LIFE_UNCAUSED", codes(self.play(npc_decisions=[dec2])))  # pelo que ele quer do PC
        self.play(state_changes=[op("rules", "append", "relationships/npc_vilao.json", "edges",
                                    {"to": "npc_lia", "bond": 2, "attitude": "cold", "romance": False, "wants": "a dívida da família"})])
        self.assertNotIn("PC_PRIVATE_LIFE_UNCAUSED", codes(self.play(npc_decisions=[dec])))  # o laço de antes é causa

    def test_turn_new_shows_who_lives_at_the_place(self):
        """Direção (d) da pesquisa, decisão do autor (2026-10-22): o turn new mostra quem vive ou trabalha no lugar da cena e
        não está nela, com o que quer; sem vontade gravada, 'sem vida própria'. O Jardim Âmbar tinha 7 fichas e 2 com vontade
        própria, e a casa saía como fila de cortesãs (o 'forçado' do T000176)."""
        from engine.memory import place_lines

        rosa = character("npc_rosa", name="Rosa", location="loc_vila")
        self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_rosa.json", rosa)])
        lines = "\n".join(place_lines(self.reopen()))
        self.assertIn("Rosa (npc_rosa) · sem vida própria", lines)
        self.assertNotIn("(npc_bruno)", lines)  # está na cena: vai no bloco 🫂
        self.assertNotIn("(npc_davi)", lines)  # mora em Ars
        self.play(state_changes=[create("world", "agent_state/npc_rosa.json", {
            "npc": "npc_rosa", "goals": [], "plan": None, "intentions": ["juntar a passagem para Milis"], "mood": None,
            "next_initiative": None, "last_decision": None, "reflections": []})])
        self.assertIn("Rosa (npc_rosa) · quer: juntar a passagem para Milis", "\n".join(place_lines(self.reopen())))

    def test_npc_block_weighs_memories_and_merges_the_same_fact(self):
        """Recomendação 2 da pesquisa, decisão do autor (2026-10-21): das
        lembranças de cada NPC, uma pela importância do evento de origem e o resto pela recência (o salvamento não perde
        para o pão comprado depois); o mesmo evento visto por 2+ NPCs da cena sai numa linha só, com o K de cada um (na
        dante, 4 testemunhas repetiam "Volta de noite ao solar")."""
        from engine.memory import npc_lines

        ev = lambda s, imp, w: {"type": "social", "summary": s, "actors": [PC], "location": "loc_vila",  # noqa: E731
                                "witnesses": w, "importance": imp}
        self.play(events=[ev("Ana tira o filho de Bruno do poço", 8, ["npc_bruno", "npc_carla"])])
        self.play(events=[ev("Ana compra pão na barraca de Bruno", 2, ["npc_bruno"])])
        self.play(events=[ev("Ana cumprimenta Bruno na praça", 2, ["npc_bruno"])])
        self.play(time={"advance_minutes": 1440})
        lines = "\n".join(npc_lines(self.reopen()))
        saved = {who: self.kid(who, "filho de Bruno") for who in ("npc_bruno", "npc_carla")}
        self.assertIn(f"lembram juntos: Ana tira o filho de Bruno do poço — npc_bruno {saved['npc_bruno']} · "
                      f"npc_carla {saved['npc_carla']}", lines)
        self.assertEqual(lines.count("filho de Bruno"), 1)
        self.assertIn("Ana cumprimenta Bruno", lines)  # a mais recente
        self.assertNotIn("compra pão", lines)  # pela recência pura, ela e o cumprimento tirariam o salvamento

    def test_npc_static_warns_until_mood_intention_or_plan_moves(self):
        """Pedido do autor (2026-10-21): NPC que decide 3 vezes sem mudar humor, intenção nem plano ganha aviso
        NPC_STATIC (rules/social.json#npc_in_scene.static_after). Medido nos últimos 60 turnos: 0 na dante, 49 na klein."""
        dec = {"npc": "npc_bruno", "decision": "acena para Ana", "uses_knowledge": [], "perceived": []}
        warned = [("NPC_STATIC" in [w["code"] for w in self.play(npc_decisions=[dec])["warnings"]]) for _ in range(3)]
        self.assertEqual(warned, [False, False, True])
        # decisão do autor (2026-10-23): depois do aviso, a parada sem motivo avisa de novo, sem recusar;
        # ficar parado é decisão do NPC
        self.assertIn("NPC_STATIC_UNEXPLAINED", [w["code"] for w in self.play(npc_decisions=[dec])["warnings"]])
        self.play(npc_decisions=[dict(dec, keeps="Bruno não confia em forasteiro desde o incêndio do moinho")])
        self.assertEqual(self.load("agent_state/npc_bruno.json")["static_decisions"], 0)
        self.assertIn("--agent-state", next(w["message"] for w in self.play(npc_decisions=[dec, dec, dec])["warnings"]
                                            if w["code"] == "NPC_STATIC"))
        moved = dict(dec, agent_state={"mood": "desconfiado"})
        self.assertNotIn("NPC_STATIC", [w["code"] for w in self.play(npc_decisions=[moved, dec, dec])["warnings"]])
        res = self.play(npc_decisions=[dec], state_changes=[
            op("world", "set", "agent_state/npc_bruno.json", "intentions", ["vigiar o poço"])])
        self.assertNotIn("NPC_STATIC", [w["code"] for w in res["warnings"]])  # a intenção mudou por op também conta
        self.assertEqual(self.load("agent_state/npc_bruno.json")["static_decisions"], 0)

    def test_repeated_mood_stays_static_but_changes_ops_and_keeps_reset(self):
        """AM-20261111-03: repetir valor não move o NPC; mudança exata, op e keeps preservam seus efeitos."""
        rel = "agent_state/npc_bruno.json"
        dec = {"npc": "npc_bruno", "decision": "acena para Ana", "uses_knowledge": [], "perceived": []}
        self.play(intent={"type": "meta.config"}, state_changes=[
            op("world", "set", rel, "mood", "atento"), op("world", "set", rel, "static_decisions", 2)])
        res = self.play(npc_decisions=[dict(dec, agent_state={"mood": "atento"})])
        self.assertEqual(self.load(rel)["static_decisions"], 3)
        self.assertIn("NPC_STATIC", [w["code"] for w in res["warnings"]])
        self.play(npc_decisions=[dict(dec, agent_state={"mood": "desconfiado"})])
        self.assertEqual(self.load(rel)["static_decisions"], 0)
        self.play(npc_decisions=[dict(dec, agent_state={"mood": "calmo"}), dict(dec, agent_state={"mood": "calmo"})])
        self.assertEqual(self.load(rel)["static_decisions"], 1)  # a segunda vê o estado já atualizado pela primeira
        self.play(npc_decisions=[dict(dec, agent_state={"mood": "calmo"})],
                  state_changes=[op("world", "set", rel, "mood", "calmo")])
        self.assertEqual(self.load(rel)["static_decisions"], 0)  # op continua contando mesmo com valor igual
        self.play(npc_decisions=[dec, dict(dec, keeps="continua calmo porque não viu ameaça")])
        self.assertEqual(self.load(rel)["static_decisions"], 0)

    def test_depth_counts_repeated_mood_once_within_the_window(self):
        """AM-20261111-03: depth compara os valores vistos por NPC, só dentro da janela pedida."""
        from engine.narration import depth

        dec = {"npc": "npc_bruno", "decision": "acena para Ana", "uses_knowledge": [], "perceived": [],
               "agent_state": {"mood": "atento"}}
        self.play(npc_decisions=[dec])
        self.play(npc_decisions=[dec])
        report = depth(self.reopen())
        self.assertEqual((report["decisions"], report["moved"]), (2, 1))
        self.assertIn(("npc_bruno", 1), report["static_streaks"])
        self.assertEqual(depth(self.reopen(), last=1)["moved"], 1)  # sem estado anterior na janela: comportamento legado

    def test_npc_reacts_only_to_what_it_perceived(self):
        event = {"type": "social", "summary": "Ana xinga o prefeito em voz baixa", "actors": [PC], "location": "loc_vila",
                 "witnesses": ["npc_bruno"], "importance": 2}
        self.assert_refused("NPC_DID_NOT_PERCEIVE", events=[event], npc_decisions=[
            {"npc": "npc_davi", "decision": "denuncia Ana", "uses_knowledge": [], "perceived": ["@0"]}])
        self.play(events=[event], npc_decisions=[
            {"npc": "npc_bruno", "decision": "finge não ouvir", "uses_knowledge": [], "perceived": ["@0"]}])

    def test_retract_only_in_retcon(self):
        # AGENTS.md §4 e §13 item 7: conhecimento aplicado só some por /retcon aprovado; fica no arquivo, sai do knows
        kid = self.kid("npc_bruno", "moleiro")
        retract = [{"holder": "npc_bruno", "retract": kid, "reason": "retcon:inventado_na_criacao"}]
        self.assert_refused("RETRACT_RETCON_ONLY", knowledge_changes=retract)
        self.play(intent={"type": "meta.retcon"}, relevant=False, knowledge_changes=retract)
        self.assertNotIn("O moleiro deve dinheiro ao agiota", self.beliefs("npc_bruno"))
        self.assertNotIn(kid, knowledge_ids(self.reopen(), "npc_bruno"))
        item = next(i for i in self.load("knowledge/npc_bruno.json")["items"] if i["id"] == kid)
        self.assertEqual(item["retracted"]["reason"], "retcon:inventado_na_criacao")
        self.assert_refused("NPC_UNKNOWN_KNOWLEDGE", npc_decisions=[
            {"npc": "npc_bruno", "decision": "cobra o moleiro", "uses_knowledge": [kid], "perceived": []}])

    def test_retcon_event_gives_only_the_world_line_to_who_is_not_rewritten(self):
        """O K de testemunha do evento retcon duplicava o fato que o
        lote regravou (K0928 e K0948); na klein, o T000224 deu ao PC "Retcon do T000223: …" como coisa vista (15 K vivos
        com "Retcon do…"/"Correção do…"). O summary do retcon é da mesa (AGENTS.md §5): vira saber só a linha do mundo
        (public_summary), e só de quem o lote não regrava; sem ela, ninguém, com aviso para o saber não sumir calado."""
        ev = {"type": "retcon", "summary": "Retcon do T000002: o moleiro não deve nada", "actors": [PC], "location": "loc_vila",
              "witnesses": ["npc_bruno"], "importance": 1}
        res = self.play(intent={"type": "meta.retcon"}, relevant=False, events=[ev])
        self.assertIn("RETCON_KNOWLEDGE", [w["code"] for w in res["warnings"]])
        self.assertNotIn("Retcon do T000002", " ".join(self.beliefs(PC) + self.beliefs("npc_bruno")))
        know = [{"holder": "npc_bruno", "item": {"belief": "O moleiro está quite com o agiota", "about": [], "source": "told",
                                                 "via": "npc_carla", "confidence": "high"}}]
        self.play(intent={"type": "meta.retcon"}, relevant=False, knowledge_changes=know,
                  events=[dict(ev, public_summary="O moleiro pagou o agiota na feira")])
        self.assertIn("O moleiro pagou o agiota na feira", self.beliefs(PC))
        self.assertNotIn("O moleiro pagou o agiota na feira", self.beliefs("npc_bruno"))  # o lote já regravou o dele

    def test_retracted_rumor_stops_spreading_and_takes_what_it_spread(self):
        """Achado klein_caelwyn T000094: o retcon do T000093 precisava tirar o rumor 'Calamidade' e não havia como; o
        tick o entregaria. Rumor também se retira só em /retcon: fica no arquivo, para de se espalhar, e o que ele já
        espalhou nas regiões (conhecimento 'via' ele) sai junto."""
        rid = self.play(rumors=[{"statement": "Ana é uma calamidade", "origin": "loc_vila", "about": [PC]}])["assigned"]["rumors"][0]

        def rumor():
            return next(r for r in self.load("world/rumors.json")["rumors"] if r["id"] == rid)

        def spread():
            return [i for p in (self.c.root / "knowledge").glob("*.json")
                    for i in self.load(f"knowledge/{p.name}").get("items", []) if i.get("via") == rid]

        self.play(intent={"type": "time.skip"}, time={"advance_minutes": 3 * 24 * 60})
        reached = list(rumor()["delivered"])
        self.assertTrue(reached and spread())
        retract = [{"retract": rid, "reason": "retcon:rumor_de_cena_refeita"}]
        self.assert_refused("RETRACT_RETCON_ONLY", rumors=retract)
        self.play(intent={"type": "meta.retcon"}, relevant=False, rumors=retract)
        self.assertEqual(rumor()["retracted"]["reason"], "retcon:rumor_de_cena_refeita")
        self.assertTrue(all(i.get("retracted") for i in spread()))
        self.play(intent={"type": "time.skip"}, time={"advance_minutes": 400 * 24 * 60})
        self.assertEqual(rumor()["delivered"], reached)  # não se espalha mais
        self.assert_refused("REF", intent={"type": "meta.retcon"}, relevant=False, rumors=retract)

    def test_wrong_fact_is_retracted_only_in_retcon(self):
        """Achado klein_caelwyn T000115: o F0062 gravou 'um homem de fora da Casa Caelwyn', e o retcon aprovado ('era o
        valete') não tinha como tirá-lo; a correção entrou como fato novo e o errado ficou de pé. Fato também se retira
        só em /retcon, como conhecimento e rumor: fica no arquivo, marcado."""
        fid = self.play(facts=[{"statement": "Um estranho de fora da vila perguntou pelo moleiro"}])["assigned"]["facts"][0]
        retract = [{"retract": fid, "reason": "retcon:era_o_valete"}]
        self.assert_refused("RETRACT_RETCON_ONLY", facts=retract)
        self.play(intent={"type": "meta.retcon"}, relevant=False, facts=retract)
        fact = next(f for f in self.load("world/facts.json")["facts"] if f["id"] == fid)
        self.assertEqual(fact["retracted"]["reason"], "retcon:era_o_valete")
        self.assert_refused("REF", intent={"type": "meta.retcon"}, relevant=False, facts=retract)

    def test_learning_by_being_told(self):
        self.play(intent={"type": "social.talk", "targets": ["npc_bruno"]}, knowledge_changes=[
            {"holder": PC, "item": {"belief": "O moleiro deve dinheiro ao agiota", "source": "told", "via": "npc_bruno",
                                    "about": ["npc_bruno"], "confidence": "medium"}}])
        self.assertIn("O moleiro deve dinheiro ao agiota", self.beliefs(PC))
        self.assert_refused("REF", knowledge_changes=[
            {"holder": PC, "item": {"belief": "fofoca sem fonte", "source": "told"}}])

    def test_witnesses_without_sheet_know_as_a_group(self):
        """Os cinco da carroça viram o fogo e o saber ficou num fato do mundo,
        porque o portador pedia ficha, região ou facção. Decisão do autor (2026-10-20): portador de grupo `_group_<nome>`,
        sem ficha; o primeiro saber do grupo diz quem são, quantos e onde (grupo sem isso não existe)."""
        seen = {"belief": "Um rapaz ergueu fogo azul na estrada", "source": "witnessed", "about": [PC], "secret": True}
        self.assert_refused("REF", knowledge_changes=[{"holder": "_group_carroca", "item": seen}])
        group = {"who": "os cinco da carroça de sal", "size": 5, "where": "loc_vila"}
        self.play(knowledge_changes=[{"holder": "_group_carroca", "group": group, "item": seen}])
        self.play(knowledge_changes=[{"holder": "_group_carroca", "item": {"belief": "O rapaz é filho do castelão",
                                                                          "source": "deduced", "confidence": "low"}}])
        data = self.reopen().load("knowledge/_group_carroca.json")
        self.assertEqual((data["kind"], data["group"]["size"], len(data["items"])), ("group", 5, 2))
        self.assert_refused("REF", knowledge_changes=[{"holder": "_group_x", "group": {"who": "gente", "size": 0}, "item": seen}])
        piece = turns_mod.piece_parser().parse_args(["know", "_group_y", "viu", "--source", "witnessed", "--group", "dois guardas",
                                                     "--size", "2", "--where", "loc_vila"])
        self.assertEqual(piece.group, "dois guardas")

    def test_false_beliefs_are_kept_as_beliefs(self):
        self.play(knowledge_changes=[{"holder": "npc_bruno", "item": {"belief": "Ana é espiã dos Boreas", "source": "deduced",
                                                                        "accurate": False, "confidence": "low"}}])
        item = next(i for i in knowledge_of(self.reopen(), "npc_bruno") if i["belief"] == "Ana é espiã dos Boreas")
        self.assertFalse(item["accurate"])

    def test_witnessed_knowledge_requires_presence(self):
        res = self.play(events=[{"type": "combat", "summary": "Ana derruba um ladrão", "actors": [PC], "location": "loc_vila",
                                 "witnesses": [], "importance": 3}])
        ev = res["assigned"]["events"][0]
        self.assert_refused("NPC_DID_NOT_PERCEIVE", knowledge_changes=[
            {"holder": "npc_davi", "item": {"belief": "vi Ana derrubar um ladrão", "source": "witnessed", "event": ev}}])

    def test_knowledge_writes_go_through_the_dedicated_field(self):
        self.assert_refused("PERMISSION", state_changes=[
            op("gm", "append", "knowledge/npc_bruno.json", "items", {"id": "K9999", "belief": "atalho", "source": "told"})])

    def test_secret_survives_restart(self):
        davi_secret = self.kid("npc_davi", "tesouro")
        c = self.reopen()
        self.assertIn(davi_secret, knowledge_ids(c, "npc_davi"))
        for other in (PC, "npc_bruno", "npc_carla"):
            self.assertNotIn(davi_secret, knowledge_ids(c, other))


class EarthKnowledgeTest(SandboxCase):
    def test_earth_knowledge_only_for_the_reincarnated(self):
        earth = {"belief": "Pólvora é carvão, enxofre e salitre", "source": "canon", "domain": "earth"}
        self.assert_refused("EARTH_KNOWLEDGE", knowledge_changes=[{"holder": PC, "item": earth}])
        self.play(intent={"type": "creation.npc"}, state_changes=[
            create("rules", "entities/characters/npc_eva.json", character("npc_eva", origin="reincarnated"))])
        self.play(knowledge_changes=[{"holder": "npc_eva", "item": earth}])

    def test_at_most_one_reincarnated_per_campaign(self):
        self.play(intent={"type": "creation.npc"}, state_changes=[
            create("rules", "entities/characters/npc_eva.json", character("npc_eva", origin="reincarnated"))])
        self.assert_refused("TOO_MANY_REINCARNATED", intent={"type": "creation.npc"}, state_changes=[
            create("rules", "entities/characters/npc_ivo.json", character("npc_ivo", origin="reincarnated"))])


class NpcDecisionStateTest(SandboxCase):
    def test_decision_updates_agent_state_and_world_counter(self):
        self.play(npc_decisions=[{"npc": "npc_bruno", "decision": "vai ao moinho", "uses_knowledge": [], "perceived": [],
                                  "initiative": True, "agent_state": {"mood": "decidido", "next_initiative": {"day": 162010}}}])
        state = self.load("agent_state/npc_bruno.json")
        self.assertEqual(state["mood"], "decidido")
        self.assertEqual(state["last_decision"]["decision"], "vai ao moinho")
        self.assertEqual(self.load("agent_state/world.json")["turns_since_npc_initiative"], 0)
        self.play()
        self.assertEqual(self.load("agent_state/world.json")["turns_since_npc_initiative"], 1)

    def test_reflections_are_appended_not_replaced(self):
        """A reflexão nova pelo agent_state da decisão apagava a antiga (o merge
        trocava a lista). Reflexão é histórico (gm/memory.md): acrescenta, e a que já está não se repete."""
        old, new = {"day": 162000, "text": "a filha guarda segredo"}, {"day": 162001, "text": "a filha é leal"}
        for refl in ([old], [new], [old, new]):
            self.play(npc_decisions=[{"npc": "npc_bruno", "decision": "pensa na filha", "uses_knowledge": [], "perceived": [],
                                      "agent_state": {"reflections": refl, "mood": "quieto"}}])
        self.assertEqual(self.load("agent_state/npc_bruno.json")["reflections"], [old, new])

    def test_decision_by_unknown_or_player_character_is_refused(self):
        tid = self.propose(npc_decisions=[{"npc": PC, "decision": "o jogador decide pelo PC, não o GM"}])
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(self.c, tid)
        self.assertIn("REF", ctx.exception.report.codes())


class WantsReviewTest(SandboxCase):
    review_wants = True

    def test_npc_decides_only_after_checking_what_it_wants_against_the_story(self):
        """Decisão do autor (2026-10-28, pop-up: 'garantir que o GM confere a história antes de usar').
        O que o NPC quer sem conferência há
        rules/social.json#npc_in_scene.review_days dias, ou nunca, recusa a decisão até o --checked; o 🫂 marca quem precisa,
        com cada objetivo e há quanto tempo ele moveu uma decisão."""
        from engine.memory import npc_lines

        wed = {"type": "social", "summary": "Bruno casa a filha com o moleiro", "actors": ["npc_bruno"], "location": "loc_vila",
               "witnesses": [], "importance": 6}
        self.play(events=[wed], state_changes=[op("world", "append", "agent_state/npc_bruno.json", "goals",
                                                  {"id": "G2", "text": "Casar a filha", "priority": 4, "status": "active"})])
        lines = "\n".join(npc_lines(self.reopen()))
        for part in ("🔎", "conferido nunca", "G2 Casar a filha (moveu decisão: nunca)"):
            self.assertIn(part, lines)
        dec = {"npc": "npc_bruno", "decision": "cobra o dote do moleiro", "uses_knowledge": [], "perceived": []}
        self.assert_refused("NPC_WANTS_UNCHECKED", npc_decisions=[dec])
        self.play(npc_decisions=[{"npc": "npc_carla", "decision": "varre a praça", "uses_knowledge": [], "perceived": []}])
        self.play(npc_decisions=[dict(dec, checked=True)],  # o casamento cumpriu o G2: fecha no turno da conferência
                  state_changes=[op("world", "set", "agent_state/npc_bruno.json", "goals[id=G2].status", "done")])
        self.assertEqual(self.load("agent_state/npc_bruno.json")["wants_checked"], self.reopen().today())
        self.assertNotIn("🔎", "\n".join(npc_lines(self.reopen())))
        self.play(npc_decisions=[dec])  # conferido hoje: decide sem marcar de novo
        self.play(time={"advance_minutes": 3 * 1440})
        self.assert_refused("NPC_WANTS_UNCHECKED", npc_decisions=[dec])  # G1 ainda ativo, 3 dias depois


if __name__ == "__main__":
    unittest.main()
