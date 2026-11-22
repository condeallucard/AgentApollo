"""Patrono que é Dádiva Suprema (rules/origins.json#patron.gift; achado don_asura T000014–T000016) e os três achados da leva."""

from __future__ import annotations

import json
import unittest

from support import PC, SandboxCase, character, create, op

from engine import memory, rules as R, world

PCF = "entities/characters/pc_ana.json" if PC == "pc_ana" else f"entities/characters/{PC}.json"
PATRON = {"id": "npc_patrono", "name": "P", "domain": "d", "personality": "p", "why_this_soul": "w",
          "presence": "presente", "counterpart": "graca_livre", "intervention": "i",
          "gift": "dom", "refusal_words": ["Negativo"]}
BG = {"previous_life": "x", "profile": "generalista", "domains": ["tudo"]}
TRAIT = {"id": "dom", "kind": "supreme", "name": "Dom Vivo", "effect": "analisa tudo",
         "mechanics": {"gift_limits": {"pensamento": "não lê pensamento literal"}}}


class GiftBase(SandboxCase):
    def setUp(self) -> None:
        super().setUp()
        self.play(intent={"type": "creation.patron"},
                  config={"origin": "reincarnated_with_patron", "background": BG, "patron": PATRON, "supreme_gifts": ["dom"]},
                  state_changes=[create("gm", "entities/characters/npc_patrono.json", character("npc_patrono", location="loc_mundo_seis_faces")),
                                 op("rules", "set", PCF, "profile.origin", "reincarnated"),
                                 op("rules", "append", PCF, "abilities.traits", TRAIT)],
                  knowledge_changes=[{"holder": "npc_patrono", "item": {"belief": "Bruno e Carla, já analisados",  # fora do 🧠
                                                                        "about": ["npc_bruno", "npc_carla"], "source": "deduced"}}])

    def said(self, refused=None, narrative="— Negativo. Isso não."):
        d = {"npc": "npc_patrono", "decision": "nega", "uses_knowledge": []}
        return dict(intent={"type": "social.patron"}, narrative=narrative,
                    npc_decisions=[dict(d, refused=refused) if refused else d])


class GiftTest(GiftBase):
    def test_the_card_shows_powers_and_limits(self):
        c = self.reopen()
        card = R.gift_ruler(c.universe, c.meta["config"]["patron"], c.character(PC))
        self.assertIn("analisa tudo", card)
        self.assertIn("não lê pensamento literal", card)
        self.assertIn("sem dado", card)

    def test_refusal_without_basis_is_refused(self):
        self.assert_refused("PATRON_GIFT_REFUSAL", **self.said())

    def test_refusal_with_unknown_limit_is_refused(self):
        self.assert_refused("PATRON_GIFT_REFUSAL", **self.said([{"basis": "limite:inventado", "what": "x"}]))

    def test_refusal_on_written_limit_passes(self):
        self.play(**self.said([{"basis": "limite:pensamento", "what": "ler o pensamento"}]))

    def test_factual_no_passes(self):
        self.play(**self.said([{"basis": "resposta", "what": "ela não está na sala"}]))

    def test_joke_no_passes(self):
        """E36 03:54, 04:22, 18:46: o Raphael nega três vezes que fala mais fluente («é impressão sua»): a negativa é piada
        dele, não recusa da dádiva (rules/origins.json#patron.gift.refused, basis brincadeira; achado don_asura T000292)."""
        self.play(**self.said([{"basis": "brincadeira", "what": "nega que fala mais que antes"}]))

    def test_it_knows_what_the_pc_knows(self):
        self.play(intent={"type": "social.talk"}, knowledge_changes=[{"holder": PC, "item": {"belief": "Bruno é o irmão", "about": [PC], "source": "deduced"}}])
        c = self.reopen()
        kid = json.loads((c.root / f"knowledge/{PC}.json").read_text(encoding="utf-8"))["items"][-1]["id"]
        self.play(intent={"type": "social.patron"}, npc_decisions=[{"npc": "npc_patrono", "decision": "reconhece", "uses_knowledge": [kid]}])

    def test_what_it_learns_enters_ready(self):
        power = {"name": "Magia Mental", "discipline": "heranca", "stage": "total", "effect": "e", "anchor": "dom"}
        self.play(intent={"type": "social.patron"}, state_changes=[op("rules", "set", PCF, "abilities.heritage", [power])])
        self.assertEqual(self.reopen().character(PC)["abilities"]["heritage"][-1]["stage"], "total")

    def test_gift_must_be_a_supreme_gift_of_the_pc(self):
        self.assert_refused("PATRON_GIFT", intent={"type": "meta.config"}, config={"patron": dict(PATRON, gift="outro")})


class SageVoiceTest(GiftBase):
    """A dádiva viva fala de dentro e sem pedido (origins.json#patron.gift.voice; decisão do autor 2026-11-11, don_asura
    T000006–T000040: corpo em cena pela régua do 'presente' e 1 fala em 18 turnos)."""

    def meet(self):
        self.play(intent={"type": "creation.npc"}, scene={"present": [PC, "npc_bruno", "npc_carla", "npc_dora"]},  # mana média: fora do comum
                  state_changes=[create("gm", "entities/characters/npc_dora.json", character("npc_dora", name="Dora", mana=(80, 80)))])

    def test_no_body_and_no_closing_rule(self):
        c = self.reopen()
        self.assertIsNone(R.patron_ruler(c.universe, c.meta["config"]["patron"]))
        self.assertIn("Rótulos:", R.gift_ruler(c.universe, c.meta["config"]["patron"], c.character(PC)))

    def test_closing_rule_is_not_his(self):
        from engine import narration

        tids = [self.play(narrative="O pátio esfria.\n\nP: Informe: nada novo.")["turn"] for _ in range(3)]
        codes = {ch["code"] for ch in narration.audit(self.reopen(), tids[-1:])["turns"][0]["checks"]}
        self.assertNotIn("PATRON_CLOSING", codes)

    def test_new_person_without_his_voice_is_refused(self):
        self.meet()
        self.assert_refused("SAGE_SILENT", narrative="Dora entra na sala.")

    def test_quiet_with_reason_passes_and_cue_stays(self):
        self.meet()
        self.play(narrative="Dora entra na sala.", sage_quiet="o Don pediu silêncio")
        self.assert_refused("SAGE_SILENT", narrative="Dora senta.")

    def test_analysis_is_said_once(self):
        self.meet()
        self.play(narrative="Dora entra.\n\nAnálise concluída: mana baixa, calma, sem intenção hostil.")
        self.assertEqual(self.reopen().load("agent_state/npc_patrono.json")["sage_told"]["novo"], ["npc_dora"])
        self.play(narrative="Dora senta.")

    def test_intimate_scene_he_is_quiet(self):
        from engine.apply_narrative import _sage_voice
        from engine.errors import Report

        rep, c = Report(), self.reopen()
        _sage_voice(c, {"intent": {"type": "social.talk"}, "sage_cues": [{"cue": "novo", "who": ["npc_dora"]}],
                        "narrative": "Dora o beija.", "content_flags": ["sexual"]}, rep)
        self.assertEqual(rep.errors, [])
        _sage_voice(c, {"intent": {"type": "social.talk"}, "sage_cues": [{"cue": "novo", "who": ["npc_dora"]}],
                        "narrative": "Dora o beija.", "content_flags": ["romance"]}, rep)
        self.assertEqual([e["code"] for e in rep.errors], ["SAGE_SILENT"])

    def test_acting_follows_the_stage(self):
        """TNS-20261113-13: o mesmo caso com o Sábio e com o Raphael sai com atuação diferente, pelo name do traço; o dom sem
        estágio no cartão não ganha o de outro."""
        from engine.grimoire import sage_line

        cues = [{"cue": "novo", "who": ["npc_dora"]}]
        self.assertNotIn("🎭", sage_line(self.reopen(), cues))
        lines = {}
        for name, stage in (("Grande Sábio", "Grande Sábio"), ("Raphael, o Senhor da Sabedoria", "Raphael")):
            self.play(intent={"type": "meta.config"}, state_changes=[op("rules", "set", PCF, "abilities.traits", [dict(TRAIT, name=name)])])
            lines[stage] = sage_line(self.reopen(), cues).split("\n")[-1]
            self.assertIn(f"🎭 Atuação de {name} (estágio {stage};", lines[stage])
        self.assertNotEqual(lines["Grande Sábio"].split(";", 1)[1], lines["Raphael"].split(";", 1)[1])
        self.assertIn("antes não dava", lines["Raphael"])
        self.play(intent={"type": "meta.config"}, state_changes=[op("rules", "set", PCF, "abilities.traits", [dict(TRAIT, name="Ciel", aliases=["Manas"])])])
        self.assertIn("estágio Manas; LN 15", line := sage_line(self.reopen(), cues))
        self.assertIn("Existência Paralela", line)

    def test_talking_to_it_is_thought_when_others_are_near(self):
        """Leva 162 (o autor): sozinho, o Rimuru chamava o Sábio em voz alta; com gente perto, fala por dentro para ninguém
        perceber. O vocativo ao Sábio não obriga travessão (PC_SPEECH_INDIRECT) e a fala aberta a ele diante de outros recusa."""
        ask = "Dom Vivo, ela mente?"
        aloud = "— Dom Vivo, ela mente?\n\n🧠 Resposta: não."
        self.play(player_input=ask, narrative=aloud, scene={"present": [PC]})
        self.meet()
        self.assert_refused("SAGE_ALOUD", player_input=ask, narrative=aloud + " Análise concluída: Dora calma.")
        self.play(player_input=ask, narrative="*Dom Vivo, ela mente?*\n\n🧠 Resposta: não. Análise concluída: Dora calma.")
        self.play(player_input="Digo em voz alta: Dom Vivo, ela mente?", narrative=aloud)
        # o nome da ficha dela em vocativo antes obrigava o travessão (PC_SPEECH_INDIRECT): o Don falava alto diante do Erik
        self.play(player_input="patrono, ela mente?", narrative="*Ela mente?*\n\n🧠 Resposta: não.")

    def test_no_angle_quotes_in_prose(self):
        self.assert_refused("ANGLE_QUOTES", narrative="Ela sorri. «Bom dia.»")
        self.play(narrative="Ela sorri.\n\n— Bom dia.\n\n🔮 Oráculo «chove?» → SIM")

    def test_damage_is_a_cue(self):
        self.play(state_changes=[op("rules", "inc", PCF, "stats.hp.current", -1)], narrative="O golpe passa.")
        self.assert_refused("SAGE_SILENT", narrative="Ele se levanta.")
        self.play(narrative="Ele se levanta.\n\nInforme: corte raso, sem veneno.")

    def test_what_he_found_in_the_owner_is_a_cue(self):
        """Leva 171 (don_asura T000132): o Sábio achou o Veldora no Estômago, e nada no turn new o fazia contar ao Don."""
        self.play(knowledge_changes=[{"holder": "npc_patrono", "item": {"belief": "um dragão dorme selado dentro de Ana",
                                                                        "about": [PC], "source": "deduced"}}])
        self.assert_refused("SAGE_SILENT", narrative="Ele se levanta.")
        self.play(narrative="Ele se levanta.\n\nInforme: um dragão dorme selado dentro de você.")
        self.play(narrative="Ele desce a escada.")

    def test_what_he_found_waits_for_his_next_word(self):
        """DEV-20261114-02 (don_asura T000132→T000137): o achado do Veldora, com os turnos do Dev no meio, sumia do 🧠."""
        self.play(knowledge_changes=[{"holder": "npc_patrono", "item": {"belief": "um dragão dorme selado dentro de Ana",
                                                                        "about": [PC], "source": "deduced"}}])
        self.play(intent={"type": "meta.config"}, narrative="Decisão da mesa.")
        self.assert_refused("SAGE_SILENT", narrative="Ele se levanta.")

    def test_he_speaks_of_the_world_not_the_sheet(self):
        """don_asura T000015–T000017: «não está ancorada», «não é esse marco» (SAGE_META)."""
        basis = [{"basis": "limite:pensamento", "what": "a evolução"}]
        self.assert_refused("SAGE_META", **self.said(basis, "— Negativo. Ela não está ancorada."))
        self.play(**self.said(basis, "— Negativo. Energia insuficiente para a evolução."))

    def test_menu_does_not_ask_what_he_does_alone(self):
        """don_asura T000011–T000016: «Pedir ao Sábio que cruze as vozes» (SAGE_MENU); perguntar o resto vale, e o PC que
        lê o que ele abriu não é pedido (T000017)."""
        self.play(intent={"type": "creation.npc"}, state_changes=[
            op("gm", "set", PCF, "abilities.traits[id=dom].aliases", ["Sábio"])])  # na don_asura o apelido só está no traço
        self.assert_refused("SAGE_MENU", menu={"options": ["Pedir ao Sábio que cruze as vozes com a fofoca.", "Sair.", "Ficar."]})
        self.assert_refused("SAGE_MENU", menu={"options": ["— Sábio, lê a voz jovem.", "Sair.", "Ficar."]})
        self.play(menu={"options": ["Perguntar ao Sábio como abrir o selo.", "Ler as casas no que o Sábio abriu.", "Sair."]})


class GiftIsNotAPatronTest(GiftBase):
    """Leva A (achado don_asura de 13/11, pesquisa do Codex): a dádiva viva é poder do PC, fora das réguas de patrono."""

    def test_routine_is_not_a_blessing(self):
        """T000086/T000097: decorar listas e guardar uma conversa viraram «bênção pequena»."""
        ev = {"type": "social", "summary": "P decora a lista", "actors": ["npc_patrono", PC], "location": "loc_vila",
              "importance": 3, "blessing": {"size": "pequena", "what": "memória"}}
        self.assert_refused("GIFT_BLESSING", events=[ev])
        self.play(events=[{k: v for k, v in ev.items() if k != "blessing"}])

    def test_no_presence_dial_nor_blessing_count(self):
        from engine.validate import validate_campaign

        self.c.write_now("agent_state/npc_patrono.json", {"npc": "npc_patrono"})  # na mesa ele tem (don_asura)
        for _ in range(12):  # limiar do 'presente': 8 (origins.json#patron.silence_warning_turns)
            self.play(mentions=["npc_patrono"], narrative="P: Informe: nada novo.")
        codes = [w["code"] for w in validate_campaign(self.reopen()).warnings]
        self.assertNotIn("PATRON_STINGY", codes)
        self.assertNotIn("PATRON_SILENT", codes)

    def test_it_takes_no_offstage_initiative(self):
        c = self.reopen()
        st = c.load("agent_state/npc_patrono.json", {}) or {"npc": "npc_patrono"}
        c.write_now("agent_state/npc_patrono.json", {**st, "npc": "npc_patrono", "next_initiative": {"day": c.today()}})
        self.assertNotIn("npc_patrono", [n for n, _ in world.initiative_due(self.reopen(), self.c.today() + 5, 0)])


class SageAnalysisTest(SageVoiceTest):
    """Leva B: o que a análise faz (percebe o agora, reproduz o objeto, entrega a pista) e onde ele não está (na cena)."""

    def test_he_has_no_place_in_the_scene(self):
        """T000051–T000100: «o hexágono perto do ombro esquerdo» em 29 turnos (SAGE_BODY); o hexágono que fala pode."""
        self.assert_refused("SAGE_BODY", narrative="Perto do ombro esquerdo dele, o hexágono azul-pálido gira devagar.")
        self.play(narrative="Dora põe a mão no ombro dele.\n\nO hexágono se abre por dentro: Informe: ela está cansada.")

    def test_analysis_does_not_read_the_future(self):
        """T000097/T000098: «Ele não mente em nada do que vai dizer» (SAGE_FUTURE)."""
        self.assert_refused("SAGE_FUTURE", narrative="Análise concluída: calmo. Ele não mente em nada do que vai dizer.")
        self.play(narrative="Análise concluída: calmo. Pelo pulso, deve seguir assim.")  # sem «sem mentira» de rotina (SAGE_NO_LIE)

    def test_new_object_is_analysed(self):
        """O E4 do anime: a espada analisada e reproduzida; o objeto novo com o PC é cue."""
        def take(item_id):
            self.play(state_changes=[op("rules", "append", PCF, "inventory.carried", {"id": item_id, "name": "Espada anã"})],
                      narrative="Ele pega a espada.")

        take("item_espada")
        self.assert_refused("SAGE_SILENT", narrative="Ele guarda a espada.")
        take("item_espada_2")  # o cue vem do turno anterior: o recusado não conta
        self.play(narrative="Análise concluída: aço com prata; dá para reproduzir com o ferro da forja.")
        self.assertEqual(self.reopen().load("agent_state/npc_patrono.json")["sage_told"]["objeto"], ["item_espada_2"])

    def test_clue_his_analysis_covers_is_said(self):
        """T000029: a análise da carcaça entregou o Sopro e não o cristal-isca que o quadro já previa (R1)."""
        data = self.c.load("threads.json", {"threads": []})
        data["threads"].append({"id": "thread_poco", "title": "O poço", "nature": "aventura", "status": "active", "hook": "h",
                                "related": [], "mystery": {"question": "q", "truth": {"statement": "s", "source": "D000001"},
                                "revelations": [{"id": "R1", "text": "raiz-de-lobo", "paths": ["P analisa a água", "boticário", "horta"]},
                                                {"id": "R2", "text": "dívida", "paths": ["agiota", "taverna", "cartas"]}]}})
        self.c.write_now("threads.json", data)
        self.assert_refused("SAGE_SILENT", narrative="Ele olha o balde.")
        self.assert_refused("SAGE_CLUE_UNFOUND", narrative="Análise concluída: raiz-de-lobo na água.")  # leva 170: no quadro
        self.play(narrative="Análise concluída: raiz-de-lobo na água.", state_changes=[
            op("gm", "set", "threads.json", "threads[id=thread_poco].mystery.revelations[id=R1].found", "T000099")])
        self.assertEqual(self.reopen().load("agent_state/npc_patrono.json")["sage_told"]["pista"], ["thread_poco:R1"])


class SageStageTest(GiftBase):
    """Leva 170 (auditoria da don_asura T000106–T000129): o 🎭 só saía com gatilho (1 turno em 20), e sem ele o Mestre falava
    pelo Sábio em parágrafo, com «senhor» e com o Don surpreendido na própria porta."""

    def setUp(self) -> None:
        super().setUp()
        self.stage(name="Grande Sábio", aliases=["Sábio"])

    def stage(self, **trait):
        self.play(intent={"type": "meta.config"}, state_changes=[op("rules", "set", PCF, "abilities.traits", [dict(TRAIT, **trait)])])

    def warns(self, narrative, **fields):
        return [w["code"] for w in self.play(narrative=narrative, **fields)["warnings"]]

    def test_the_stage_speech_goes_every_turn(self):
        c = self.reopen()
        card = R.gift_ruler(c.universe, c.meta["config"]["patron"], c.character(PC))
        self.assertIn("Fala (Grande Sábio): rótulo e conclusão", card)
        self.assertIn("Tratamento: nenhum", card)
        self.stage(name="Grande Sábio", mechanics={"evolves": {"into": "Raphael, o Senhor da Sabedoria", "at": "festival", "near": True}})
        c = self.reopen()
        self.assertIn("aos poucos", R.gift_ruler(c.universe, c.meta["config"]["patron"], c.character(PC)))

    def test_long_speech_and_early_address_warn(self):
        long = ("🧠 Informe: há uma omissão, não uma mentira. A cadeira à direita também o põe onde o rei o vê e onde a corte "
                "o vê ao lado da Coroa. Intenção imediata: prender o herdeiro ao trono em público, antes que a casa o pinte de monstro.")
        self.assertIn("SAGE_LONG", self.warns("O rei fala.\n\n" + long))
        self.assertNotIn("SAGE_LONG", self.warns("🧠 Confirmado. Ela acredita no que diz, agora."))
        sir = "🧠 Informe: medo, quando ela fala da tia. Não é do senhor."
        self.assertIn("SAGE_ADDRESS", self.warns(sir))
        # título de terceiro citado não é tratamento ao dono (don_asura T000231, DON-20261118-04)
        for other in ("🧠 Análise concluída: três linhas, todas por ordem de Sua Alteza a Consorte.",
                      "🧠 Informe: o mestre Dorn sobe amanhã."):
            self.assertNotIn("SAGE_ADDRESS", self.warns(other), other)
        self.stage(name="Grande Sábio", mechanics={"evolves": {"into": "Raphael", "at": "festival", "near": True}})
        self.assertNotIn("SAGE_ADDRESS", self.warns(sir))  # perto da evolução, o tratamento entra aos poucos

    def test_the_evolution_carries_the_name(self):
        """Achado don_asura T000286–T000292: o Grande Sábio virou Raphael no traço, e a ficha dele, o config.patron e o recap
        ficaram com o Grande Sábio. O config segue o traço sozinho; a ficha com o nome de outro estágio recusa
        (PATRON_NAME_STALE), e o nome próprio da mesa, sem estágio, passa."""
        npc = "entities/characters/npc_patrono.json"
        self.play(intent={"type": "meta.config"}, config={"patron": {"name": "Grande Sábio"}},
                  state_changes=[op("rules", "set", npc, "profile.name", "Grande Sábio")])
        rename = op("rules", "set", PCF, "abilities.traits[id=dom].name", "Raphael, o Senhor da Sabedoria", reason="festival:E")
        self.assert_refused("PATRON_NAME_STALE", intent={"type": "meta.config"}, state_changes=[rename])
        self.play(intent={"type": "meta.config"}, state_changes=[rename, op("rules", "set", npc, "profile.name", "Raphael")])
        self.assertEqual(self.reopen().meta["config"]["patron"]["name"], "Raphael")

    def test_manas_comes_when_the_owner_names_it(self):
        """LN 15, cap. 2: o Rimuru nomeia o Raphael e nasce o Manas Ciel. O Festival da don_asura deixou evolves null e o Manas
        sumiu do cartão (autor, 21/11). at: nome: o cartão mostra a espera, e a evolução vem só no turno do nome (EVOLVE_ON_NAME)."""
        self.stage(name="Raphael, o Senhor da Sabedoria", mechanics={"gift_limits": {"criar": "criar do nada: no Manas"},
                                                                     "evolves": {"into": "Manas", "at": "nome", "stage": 3, "drops_limits": ["criar"]}})
        c = self.reopen()
        self.assertIn("evolui em Manas (quando o dono lhe der um nome)", R.gift_ruler(c.universe, c.meta["config"]["patron"], c.character(PC)))
        t = "abilities.traits[id=dom]"
        name = op("rules", "set", PCF, f"{t}.name", "Ciel", reason=f"nome:{PC}")
        rest = [op("rules", "set", PCF, f"{t}.aliases", ["Manas", "Raphael"], reason="evolucao:nome"),
                op("rules", "set", PCF, f"{t}.stage", 3, reason="evolucao:nome"),
                op("rules", "set", PCF, f"{t}.mechanics", {}, reason="evolucao:nome")]
        self.assert_refused("EVOLVE_ON_NAME", intent={"type": "meta.config"}, state_changes=[name])
        self.assert_refused("EVOLVE_ON_NAME", intent={"type": "meta.config"},
                            state_changes=[op("rules", "set", PCF, f"{t}.name", "Ciel")] + rest)
        self.play(intent={"type": "meta.config"}, state_changes=[name] + rest)
        dom = next(x for x in self.reopen().character(PC)["abilities"]["traits"] if x["id"] == "dom")
        self.assertEqual((dom["name"], dom["stage"]), ("Ciel", 3))

    def test_the_pc_is_not_surprised_at_his_door(self):
        who = self.reopen().character(PC)["profile"]["name"].split(" ")[0]
        self.assertIn("SAGE_SURPRISE", self.warns(f"No quarto, o fogo está baixo. O {who} não ouve a porta."))
        self.assertNotIn("SAGE_SURPRISE", self.warns("A Clara não ouve a porta abrir."))

    def test_menu_with_him_reading_is_what_he_does_alone(self):
        self.assert_refused("SAGE_MENU", menu={"options": [
            "Perguntar à Vivienne, com o Sábio lendo cada batida do coração dela, de que lado ela está.", "Sair.", "Ficar."]})

    def test_his_name_alone_is_not_his_speech(self):
        """Codex na revisão da leva 170: «O Grande Sábio permanece calado.» passava no SAGE_SILENT e marcava o gatilho."""
        self.play(intent={"type": "creation.npc"}, scene={"present": [PC, "npc_dora"]},
                  state_changes=[create("gm", "entities/characters/npc_dora.json", character("npc_dora", name="Dora", mana=(80, 80))),
                                 op("gm", "set", "entities/characters/npc_patrono.json", "profile.name", "Grande Sábio")])
        self.assert_refused("SAGE_SILENT", narrative="Dora entra. O Grande Sábio permanece calado.")
        self.play(narrative="Dora entra.\n\n🧠 Análise concluída: mana baixa, calma.")

    def test_big_appointment_today_asks_for_a_suggestion(self):
        """T000121: o conselho do rei no dia seguinte e o menu oferecendo «pedir ao Grande Sábio um plano»."""
        c = self.reopen()
        ws = c.load("agent_state/world.json", {}) or {}
        ev = {"type": "world", "location": "loc_vila", "actors": [PC], "importance": 6}
        ws["scheduled"] = [*(ws.get("scheduled") or []),
                           {"id": "SCH0901", "day": c.today(), "description": "Conselho do rei", "status": "pending", "event": ev, "agenda": True},
                           {"id": "SCH0902", "day": c.today(), "description": "Chá", "status": "pending", "event": dict(ev, importance=3), "agenda": True}]
        c.write_now("agent_state/world.json", ws)
        self.assert_refused("SAGE_SILENT", narrative="Ele se veste.")
        self.play(narrative="Ele se veste.\n\n🧠 Sugestão: sentar calado e deixar o rei abrir.")
        self.assertEqual(self.reopen().load("agent_state/npc_patrono.json")["sage_told"]["agenda"], ["SCH0901"])
        self.play(narrative="Ele desce a escada.")


class WorldVoiceTest(GiftBase):
    """Leva C (decisão do autor de 13/11): o assistente trabalha, a Voz do Mundo anuncia quando ele termina, e ele explica.
    Canal próprio, só com o poder que a traz (rules/combat.json#outside_powers.world_voice)."""

    POWER = {"name": "Magia Mental", "discipline": "heranca", "stage": "total", "effect": "e", "anchor": "dom"}

    def voice(self, says="Confirmado. Magia Mental adquirida.", heard=(PC,)):
        return {"type": "social", "summary": "Ana adquire Magia Mental", "actors": [PC], "location": "loc_vila",
                "importance": 4, "world_voice": {"says": says, "heard_by": list(heard)}}

    def bring_the_voice(self):
        self.play(intent={"type": "creation.npc"},
                  state_changes=[op("gm", "set", PCF, "abilities.traits[id=dom].mechanics.world_voice", True)])

    def learn(self, **fields):
        return dict(intent={"type": "social.patron"}, state_changes=[op("rules", "set", PCF, "abilities.heritage", [self.POWER])],
                    **fields)

    def test_the_power_is_in_the_vocabulary(self):
        """don_asura T000103: a ficha com world_voice avisava TRAIT_INCOMPLETE."""
        from engine.validate import validate_campaign

        self.bring_the_voice()
        self.assertNotIn("world_voice", " ".join(w["message"] for w in validate_campaign(self.reopen()).warnings
                                                 if w["code"] == "TRAIT_INCOMPLETE"))

    def test_no_voice_without_the_power(self):
        """gm/canon_and_sources.md: nunca Voz do Mundo de outro cenário (SM §39 erro 20)."""
        self.assert_refused("WORLD_VOICE_NONE", events=[self.voice()], narrative="Confirmado. Magia Mental adquirida.")
        self.play(**self.learn(narrative="Informe: Magia Mental adquirida."))  # sem a Voz, o assistente anuncia

    def test_what_he_learns_the_voice_announces(self):
        self.bring_the_voice()
        self.assert_refused("WORLD_VOICE_MISSING", **self.learn(narrative="Informe: Magia Mental adquirida."))
        self.assert_refused("WORLD_VOICE_UNSAID", **self.learn(events=[self.voice()], narrative="Ele aprende."))
        self.play(**self.learn(events=[self.voice()], narrative="Confirmado. Magia Mental adquirida.\n\n"
                                                                "Informe: agora dá para falar mente a mente com quem ele vê."))
        beliefs = [k["belief"] for k in self.reopen().load(f"knowledge/{PC}.json")["items"]]
        self.assertIn("A Voz do Mundo anunciou: «Confirmado. Magia Mental adquirida.»", beliefs)

    def test_the_voice_is_not_the_gift_and_a_growth_is_announced(self):
        """TNS-20261114-01 (sondas do Codex): o anúncio numa linha 🧠 passava como fala do assistente, e o limite que cai sem nome
        novo não pedia anúncio."""
        self.bring_the_voice()
        self.assert_refused("WORLD_VOICE_AS_GIFT", **self.learn(events=[self.voice()], narrative="🧠 Confirmado. Magia Mental adquirida."))
        self.assert_refused("WORLD_VOICE_AS_GIFT", **self.learn(events=[self.voice()], narrative="Dom Vivo: Confirmado. Magia Mental adquirida."))
        grow = [op("rules", "remove", PCF, "abilities.traits[id=dom].mechanics.gift_limits.pensamento", None, reason="marco:maior:x")]
        self.assert_refused("WORLD_VOICE_MISSING", intent={"type": "social.patron"}, state_changes=grow, narrative="Ele lê.")
        says = "Confirmado. Dom Vivo lê o pensamento."
        self.play(intent={"type": "social.patron"}, state_changes=grow, narrative=f"{says}\n\n🧠 Informe: agora palavra por palavra.",
                  events=[dict(self.voice(says), summary="Ana: o Dom Vivo lê o pensamento")])

    def test_who_hears_learns_the_announcement_only(self):
        self.bring_the_voice()
        self.play(**self.learn(events=[self.voice(heard=(PC, "npc_bruno"))],
                               narrative="Confirmado. Magia Mental adquirida."))
        c = self.reopen()
        bruno = [k["belief"] for k in c.load("knowledge/npc_bruno.json")["items"]]
        self.assertIn("A Voz do Mundo anunciou: «Confirmado. Magia Mental adquirida.»", bruno)
        carla = [k["belief"] for k in (c.load("knowledge/npc_carla.json", {}) or {}).get("items") or []]
        self.assertFalse([b for b in carla if "Voz do Mundo" in b])


class NoGiftTest(SandboxCase):
    def test_without_gift_nothing_changes(self):
        c = self.reopen()
        self.assertIsNone(R.gift_ruler(c.universe, None, c.character(PC)))


class FindingsTest(SandboxCase):
    def test_session_zero_does_not_weigh(self):
        meta = json.loads((self.c.root / "campaign.json").read_text(encoding="utf-8"))
        meta["config"].update(checkpoint_turns=0, checkpoint_kb=1)
        (self.c.root / "campaign.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
        self.play(intent={"type": "creation.world"}, player_input="", resolution="x" * 3000)
        self.play(intent={"type": "meta.retcon"}, player_input="", resolution="x" * 3000)
        self.assertIsNone(memory.checkpoint_line(self.reopen()))

    def test_voice_adjective_is_not_a_tie(self):
        gus = character("npc_gus", name="Gus")
        gus["profile"]["voice"] = "Clara e cortante"
        self.play(intent={"type": "creation.npc"}, state_changes=[
            create("gm", "entities/characters/npc_clara.json", character("npc_clara", name="Clara")),
            create("gm", "entities/characters/npc_gus.json", gus)])
        self.assertNotIn("npc_clara", world.unrecorded_ties(self.reopen(), "npc_gus"))

    def test_alias_ties_whole_not_by_its_words(self):
        """NPC_TIE_UNRECORDED (don_asura T000151): o apelido casa inteiro. «o Bispo de Ars» fazia todo «Ars» citar o bispo, e
        «o criado do Gustav» dava ao criado a palavra Gustav (dois donos: ninguém mais citava o Gustav)."""
        bispo, kurt, gus = (character(i, name=n) for i, n in (("npc_bispo", "Anselm"), ("npc_kurt", "Kurt"), ("npc_gus", "Gustav")))
        bispo["profile"]["aliases"] = ["o Bispo de Ars"]
        kurt["profile"]["aliases"] = ["o criado do Gustav"]
        kurt["profile"]["background"] = "Voltou a Ars e serve o Gustav"
        self.play(intent={"type": "creation.npc"}, state_changes=[
            create("gm", f"entities/characters/{x['id']}.json", x) for x in (bispo, kurt, gus)])
        ties = world.unrecorded_ties(self.reopen(), "npc_kurt")
        self.assertNotIn("npc_bispo", ties)
        self.assertIn("npc_gus", ties)
        kurt["profile"]["background"] = "Teme o Bispo de Ars"
        self.play(state_changes=[op("gm", "set", "entities/characters/npc_kurt.json", "profile.background", kurt["profile"]["background"])])
        self.assertIn("npc_bispo", world.unrecorded_ties(self.reopen(), "npc_kurt"))

    def test_moving_without_situation_does_not_keep_the_old_place(self):
        self.play(scene={"location": "loc_mundo_seis_faces", "situation": "o banho de mármore"})
        self.play(narrative="O corredor está frio.", scene={"location": "loc_outro"},
                  state_changes=[create("gm", "world/locations/loc_outro.json", {"id": "loc_outro", "name": "Outro"})])
        self.assertNotIn("banho", self.reopen().load("scene.json")["situation"])


class GiftIsNotACompanionTest(GiftBase):
    """Leva E LE-04 (autor 14/11): a dádiva está em toda cena e é habilidade; o BOND_STALE a cada 4 cenas era rito de pessoa.
    Fica fora da revisão do vínculo; o Bruno, na mesma cena, continua revisto."""

    review_bonds = True

    def test_the_gift_skips_the_bond_review(self):
        self.play(intent={"type": "meta.retcon"}, state_changes=[create("rules", "relationships/npc_patrono.json", {
            "from": "npc_patrono", "edges": [{"to": PC, "bond": 4, "attitude": "devoted", "romance": False, "wants": "",
                                              "wound": "", "last_scene": None, "history": []}]})])
        least = int(self.u.rules("social")["bond_review"]["scenes"])
        for loc in ("loc_mata", "loc_fittoa", "loc_roa", "loc_ars", "loc_vila")[:least]:
            self.play(scene={"location": loc, "present": [PC, "npc_patrono"]})
        self.play(scene={"location": "loc_mata", "present": [PC, "npc_patrono"]})
        self.play(intent={"type": "meta.retcon"}, state_changes=[op("rules", "set", "relationships/npc_bruno.json", f"edges[to={PC}].history", [])])
        for loc in ("loc_fittoa", "loc_roa", "loc_ars", "loc_vila")[:least]:
            self.play(scene={"location": loc, "present": [PC, "npc_patrono", "npc_bruno"]})
        self.assertGreaterEqual(world.bond_scenes(self.reopen())["npc_patrono"]["scenes"], least)  # a dádiva passou do limiar
        codes = self.assert_refused("BOND_STALE", scene={"location": "loc_vila", "present": [PC, "npc_patrono", "npc_bruno"]})
        self.assertIn("BOND_STALE", codes)


class GiftSuggestionIsNotAnOrderTest(GiftBase):
    """Leva E LE-06 (don_asura T000148 na cópia): «peço a Rafael que indique uma posição e uma forma» virou cúpula e cast antes
    da escolha. Sugestão pedida, sem ordem de executar, para na escolha: feitiço do PC no turno recusa (GIFT_SUGGESTION_RUN)."""

    def codes(self, said, casts):
        from engine import turns as turns_mod
        from engine.apply import ValidationFailed, apply_turn

        tid = self.propose(player_input=said, casts=casts)
        try:
            apply_turn(self.c, tid)
            return []
        except ValidationFailed as exc:
            turns_mod.discard_turn(self.c, tid)
            return exc.report.codes()

    def test_the_proposal_stops_at_the_choice(self):
        cast = [{"caster": PC, "cost": 0}]
        ask = "Quero testar uma barreira. Peço ao Sábio que indique uma posição e uma forma de conter o efeito"
        self.assertIn("GIFT_SUGGESTION_RUN", self.codes(ask, cast))
        self.assertNotIn("GIFT_SUGGESTION_RUN", self.codes(ask, []))  # a proposta, sem o cast, é o turno certo
        self.assertNotIn("GIFT_SUGGESTION_RUN", self.codes(ask + " e já lanço a que ele sugerir", cast))
        self.assertNotIn("GIFT_SUGGESTION_RUN", self.codes("Ergo a barreira em cúpula", cast))

    def test_the_asked_suggestion_is_hers(self):
        """Leva 170 (Codex): T000108 perguntou ao Sábio qual magia fazer e o Mestre escolheu o Wind Whisper sem ela propor."""
        self.play(intent={"type": "creation.npc"}, state_changes=[op("gm", "set", PCF, "abilities.traits[id=dom].aliases", ["Sábio"])])
        ask = "Don vai fazer uma magia, silenciosa, perguntando pro Sábio qual fazer para ouvir o rei."
        self.assert_refused("GIFT_SUGGESTION_MISSING", player_input=ask, narrative="*Wind Whisper.* O fio de vento sai.")
        self.play(player_input=ask, narrative="🧠 Sugestão: um fio de vento até a ala da rainha.\n\n*Wind Whisper.*")


class SageCanonTest(GiftBase):
    """Leva 189: os ganchos do Grande Sábio pelas transcrições do anime (origins.json#patron.gift.voice.cues_source)."""

    def enter(self, cid: str, mana: int) -> None:
        """Entra em cena como na mesa: com evento, e o apply grava o que o Sábio testemunhou (don_asura: 0 ganchos em 27 NPCs)."""
        self.play(intent={"type": "social.talk"}, scene={"present": [PC, "npc_patrono", cid]},  # como na don_asura: ele testemunha
                  state_changes=[create("gm", f"entities/characters/{cid}.json", character(cid, name=cid[4:].title(), mana=(mana, mana)))],
                  events=[{"type": "social", "summary": f"{cid} entra no pátio", "actors": [cid], "witnesses": [PC, "npc_patrono"], "location": "loc_vila", "importance": 2}],
                  narrative="Alguém entra no pátio.")

    def test_new_person_with_strong_mana_is_a_cue_even_after_the_witness_write(self):
        self.enter("npc_greta", 80)
        self.assert_refused("SAGE_SILENT", narrative="Greta para na porta.")
        self.play(narrative="Greta para na porta.\n\n🧠 Informe: mana média, calma.")

    def test_common_mana_does_not_ask_for_analysis(self):
        self.enter("npc_hans", 30)
        self.play(narrative="Hans para na porta.")

    def test_the_owner_examining_speaks_through_him(self):
        """don_asura T000226–T000227: o Don leu os livros de carga pelo INT dele, sem o Sábio."""
        from engine import checks

        def examined(narrative: str, skill: str = "investigacao", actor: str = PC):
            tid = self.propose(narrative=narrative)
            checks.run_check(self.reopen(), actor, None, "mundo:C", skill=skill, turn=tid)
            return tid

        from engine.apply import apply_turn
        from engine.apply import ValidationFailed

        tid = examined("Ele vira as folhas do livro.")
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(self.reopen(), tid)
        self.assertIn("SAGE_ANALYSIS", str(ctx.exception))
        c = self.reopen()
        t = c.load_copy(f"turns/{tid}.json")
        c.write_now(f"turns/{tid}.json", dict(t, narrative="Ele vira as folhas.\n\n🧠 Análise concluída: falta uma cabeça na volta."))
        apply_turn(self.reopen(), tid)
        forced = examined("Ele força a porta.", skill="atletismo")  # força não é exame
        apply_turn(self.reopen(), forced)
        from engine.grimoire import analysis_due, analysis_note
        self.assertTrue(analysis_due(self.reopen(), {"oracle": [{"thread": "thread_x", "log_id": "D1"}]}))
        self.assertIn("SAGE_ANALYSIS", analysis_note(self.reopen(), PC, "percepcao", None))
        self.assertIsNone(analysis_note(self.reopen(), "npc_bruno", "percepcao", None))

    def test_mana_change_of_someone_in_scene_is_a_cue(self):
        self.play(scene={"present": [PC, "npc_bruno"]},
                  state_changes=[op("rules", "set", "entities/characters/npc_bruno.json", "abilities.disciplines.fogo", "avancado")])
        self.assert_refused("SAGE_SILENT", narrative="Bruno respira fundo.")
        self.play(narrative="Bruno respira fundo.\n\n🧠 Informe: a mana dele subiu.")
        self.play(narrative="Bruno anda.")

    def test_hidden_fear_is_said_once(self):
        c = self.reopen()
        c.write_now("agent_state/npc_bruno.json", {"npc": "npc_bruno", "stance_vs_pc": {"line": "teme", "text": "o fogo", "turn": "T000001"}})
        self.play(scene={"present": [PC, "npc_bruno"]}, narrative="Bruno chega.", sage_quiet="teste da entrada")
        self.assert_refused("SAGE_SILENT", narrative="Bruno sorri.")
        self.play(narrative="Bruno sorri.\n\n🧠 Informe: medo forte por trás do sorriso.")
        self.play(narrative="Bruno senta.")

    def test_no_lie_only_when_asked(self):
        self.assert_refused("SAGE_NO_LIE", narrative="Bruno fala.\n\n🧠 Informe: sem mentira, batimento firme.")
        self.play(player_input="*Ele mente?*", narrative="Bruno fala.\n\n🧠 Resposta: sem mentira.")
        self.play(narrative="Bruno fala.\n\n🧠 Confirmado: mentira. A voz afinou na palavra esposa.")


if __name__ == "__main__":
    unittest.main()
