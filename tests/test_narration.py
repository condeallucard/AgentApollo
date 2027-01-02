"""Auditoria da narração (engine narration): o que a máquina mede na `narrative`.

Regras: policies/narration.md — menu 5 + 1 (SM §38), rolagens visíveis com procedência,
nada de ids/arquivos/ferramentas na prosa, nunca sentir ou decidir pelo PC (SM §38-A),
tamanho pelo registro sem teto rígido, sem recapitular o jogador, nativo sem conceito da
Terra (SM §5-A), consequência mecânica visível, descrição física na primeira aparição
(SM §6), e persistir antes de narrar (AGENTS.md §4): nem pessoa descrita nem epíteto
dito antes de existir no estado. A auditoria não bloqueia o jogo: mede.
"""

from __future__ import annotations

import contextlib
import io
import json
import unittest

from support import CHEST, PC, SandboxCase, character, create, op

from engine import checks, cli, memory, narration, oracle, turns
from engine.apply import ValidationFailed, apply_turn
from engine.validate import validate_campaign

MENU = {"options": ["Seguir o rastro", "Voltar à vila", "Falar com Bruno", "Montar guarda", "Dormir"], "free": "6. Outra ação (descreva)",
        "keep": [1, 2, 3, 4, 5]}  # o mesmo menu em todo turno é cenário de teste (menu_repeat)
MENU_TXT = "1. Seguir o rastro\n2. Voltar à vila\n3. Falar com Bruno\n4. Montar guarda\n5. Dormir\n6. Outra ação (descreva)"
GOOD = ("O vento traz cheiro de chuva e de fumaça de lenha.\n\n"
        "Bruno aponta o rastro com o queixo. — Três homens, um mancando. Foram pro vau.\n\n"
        "A trilha some na lama perto da cerca velha.\n\n" + MENU_TXT)
HANS_GOOD = "Hans, uns 50 anos e 1,85 m, encosta na porta.\n\n" + GOOD  # a primeira aparição com o PC (recado nº 39 A)
BAD = ("Você pega a picada e sente medo, porque você sabe que o vau é perigoso.\n"
       "— Isso aqui é mais rápido que um carro — diz Bruno, apontando npc_davi no mapa.")  # um parágrafo só: ralo


class NarrationAuditTest(SandboxCase):
    def audit(self, **fields):
        res = self.play(menu=MENU, **fields)
        return {ch["code"]: ch["ok"] for ch in narration.audit(self.reopen(), [res["turn"]])["turns"][0]["checks"]}

    def test_good_narration_passes(self):
        checks = self.audit(narrative=GOOD, player_input="sigo o rastro até a cerca", mentions=[PC, "npc_bruno"])
        self.assertTrue(all(checks.values()), checks)

    def test_patron_closing_every_scene_is_flagged(self):
        """Leva 45 (2026-10-27, decisão do autor): o patrono 'presente' fechava a cena com tirada em 25 de 28 turnos da
        klein (dante, 7 de 29): presença virou fala por turno. Corpo sim, fala por gatilho; o fecho é do mundo ou do PC.
        Aviso quando ele está nos últimos parágrafos em 3 dos 5 turnos de jogo (rules/origins.json#patron.closing)."""
        meta = self.c.path("campaign.json")
        data = json.loads(meta.read_text(encoding="utf-8"))
        data.setdefault("config", {})["patron"] = {"id": "npc_davi", "name": "Davi, o Vazio", "presence": "presente"}
        meta.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        prose = GOOD.split("\n\n" + MENU_TXT)[0]
        closing = prose + "\n\nNo alto da cerca, Davi ri baixo. — Rastro de bêbado.\n\n" + MENU_TXT
        mute = "Davi, sentado na cerca, balança um pé.\n\n" + GOOD  # presente no meio da cena, sem fechar
        seen = [self.audit(narrative=n, player_input="sigo o rastro", mentions=[PC, "npc_bruno", "npc_davi"]).get("PATRON_CLOSING")
                for n in (closing, closing, mute, closing, closing)]
        self.assertEqual(seen, [True, True, None, False, False])  # 3 de 5 fecha; a cena com ele mudo não conta nem avisa

    def test_patron_in_the_penultimate_paragraph_does_not_close_when_the_world_does(self):
        """Achado dante_silbern T000138–T000139: Aden calado no penúltimo parágrafo e a rua no último; o PATRON_CLOSING
        acusava "Aden fecha a cena". O fecho é o último parágrafo de prosa; o anterior só conta quando o último é a fala
        dele (o "No arco, Apeiron se debruça." + "— Olha só." da klein, leva 45). Medido: 10 falsos na klein e 10 na
        dante, todos com o patrono calado antes de uma linha do mundo ou do tempo."""
        meta = self.c.path("campaign.json")
        data = json.loads(meta.read_text(encoding="utf-8"))
        data.setdefault("config", {})["patron"] = {"id": "npc_davi", "name": "Davi, o Vazio", "presence": "presente"}
        meta.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        prose = GOOD.split("\n\n" + MENU_TXT)[0]
        world = prose + "\n\nNa cerca, Davi está de olhos fechados.\n\nA rua segue até a guilda, e as lanternas se acendem.\n\n" + MENU_TXT
        quip = prose + "\n\nNo alto da cerca, Davi se debruça.\n\n— Rastro de bêbado.\n\n" + MENU_TXT
        seen = [self.audit(narrative=n, player_input="sigo o rastro", mentions=[PC, "npc_bruno", "npc_davi"]).get("PATRON_CLOSING")
                for n in (world, world, world, quip, quip, quip)]
        self.assertEqual(seen, [None, None, None, True, True, False])  # a rua fecha; a fala dele depois do gesto é dele

    def test_earth_is_the_planet_not_the_discipline_nor_the_soil(self):
        """Achado klein_caelwyn T000055: NO_EARTH acusou 'Terra' na linha ⚙️ ('rank terra=santo', com travessão).
        Linha de mecânica (começa com símbolo) e opção de menu não são fala; 'terra' minúscula é chão; 'Terra' como
        disciplina ou na Terra Sagrada é do mundo. Só o planeta de origem conta (SM §5-A)."""
        native = (GOOD + "\n\n— Segure a abóbada com Terra, de Santo. Pisa na terra batida, que a Terra Sagrada é longe.\n"
                  "⚙️ CON +6 · rank terra=santo — CD 15\n✨ Terra, Santo, silenciosa")
        checks = self.audit(narrative=native, player_input="seguro a abóbada", mentions=[PC, "npc_bruno"])
        self.assertTrue(checks["NO_EARTH"])
        for slip in ("— Lá na Terra a gente tinha outra coisa.", "— Isso aqui é mais rápido que um Carro."):
            checks = self.audit(narrative=GOOD + "\n\n" + slip, player_input="seguro a abóbada", mentions=[PC, "npc_bruno"])
            self.assertFalse(checks["NO_EARTH"], slip)

    def test_mechanics_line_in_a_code_span_is_not_prose(self):
        """A mesa pôs 🎲/⚙️ entre crases e o NO_IDS acusou a procedência
        do engine (ficha, .json), que a linha mostra de propósito (policies/narration.md §6 item 2)."""
        mech = GOOD + "\n\n`🎲 d20 14 + 3 = 17`\n`⚙️ CD 15 = passiva de quem resiste: npc_bruno (rules/checks.json#forms)`"
        self.assertTrue(self.audit(narrative=mech, player_input="sigo o rastro até a cerca", mentions=[PC, "npc_bruno"])["NO_IDS"])
        self.assertFalse(self.audit(narrative=GOOD + "\n\nBruno mostra `npc_bruno` no mapa.", player_input="sigo o rastro",
                                    mentions=[PC, "npc_bruno"])["NO_IDS"])
        # a linha ⚖️ do engine scale também é procedência
        scale = GOOD + "\n\n⚖️ escala: npc_bruno (espada avancado, rank da ficha) vs oponente (iniciante) → narrativo (rules/ranks.json)"
        self.assertTrue(self.audit(narrative=scale, player_input="sigo o rastro até a cerca", mentions=[PC, "npc_bruno"])["NO_IDS"])

    def test_link_in_the_narration_is_caught(self):
        """dante T000126 (mangahelpers na prosa) e T000128 (🎵 com link do YouTube): livro não tem link (o autor). Medido: 2 em 373
        turnos aplicados, os dois esses."""
        self.assertNotIn("NO_LINKS", self.audit(narrative=GOOD, player_input="sigo o rastro"))
        for link in ("🎵 cordas graves (https://www.youtube.com/watch?v=x)", "Fonte: www.mangahelpers.com/t/1"):
            self.assertFalse(self.audit(narrative=GOOD + "\n\n" + link, player_input="sigo o rastro")["NO_LINKS"], link)

    def test_soundtrack_line_warns_without_blocking_the_turn(self):
        """Recado nº 28: a margem avisa antes do selo e no apply; o som do golpe e a badalada na prosa passam."""
        for line, expected in [
            ("  🎵 Cordas graves e percussão: o ferro acorda.", 1),
            ("O ferro acorda 🎵 cordas graves.", 1),
            ("O ferro estala sob a lâmina. A primeira badalada acompanha o talho que se fecha.", 0),
        ]:
            with self.subTest(line=line):
                tid = self.propose(menu=MENU)
                draft = turns.add_pieces(self.c, [f"set narrative '{line}'"])
                self.assertEqual(sum("NO_SOUNDTRACK_LINE" in w["message"] for w in draft["warnings"]), expected)
                applied = apply_turn(self.c, tid)
                self.assertEqual(sum(w["code"] == "NO_SOUNDTRACK_LINE" for w in applied["warnings"]), expected)
                turn = self.reopen().load(f"turns/{tid}.json")
                self.assertEqual(turn["status"], "applied")
                self.assertIn(line.strip(), turn["narrative"])
                failed = {ch["code"] for ch in narration.audit_turn(self.c, turn)["checks"] if not ch["ok"]}
                self.assertEqual("NO_SOUNDTRACK_LINE" in failed, bool(expected))

    def test_bad_narration_is_caught(self):
        checks = self.audit(narrative=BAD, player_input="pego a picada", mentions=[PC, "npc_bruno", "npc_davi"])
        for code in ("AGENCY", "NO_IDS", "NO_EARTH", "REGISTER"):
            self.assertFalse(checks[code], code)
        # sem nenhuma linha numerada o apply põe o menu no fim (decisão do autor, 2026-10-24); menu diferente segue reprovado
        self.assertTrue(checks["MENU"])
        wrong = self.audit(narrative=BAD + "\n\n1. Seguir outro rastro", player_input="pego a picada", mentions=[PC, "npc_bruno"])
        self.assertFalse(wrong["MENU"])

    def test_agency_reads_only_the_narrator(self):
        """«— Você pensa como um senhor» é o NPC falando, e a opção
        do menu com a fala do PC («— O que você acha…») é escolha do jogador; sentir ou decidir pelo PC (SM §38-A) é a
        prosa do narrador, também no trecho entre falas da mesma linha."""
        said = {"player_input": "sigo o rastro até a cerca", "mentions": [PC, "npc_bruno"]}
        for line in ("— Você pensa como um senhor, meu terceiro — diz Bruno.", "— Fica.\n— Você sabe que não, menina.",
                     "Bruno ri. “Você acha que eu não vi?”"):
            self.assertTrue(self.audit(narrative=line + "\n\n" + GOOD, **said)["AGENCY"], line)
        menu = GOOD.replace("3. Falar com Bruno", "3. — O que você acha que eu segurei?")
        self.assertTrue(self.audit(narrative=menu, **said)["AGENCY"])
        for line in ("Você pensa no irmão e volta.", "Bruno ri. — Não. — E você sente o frio subir pela nuca."):
            self.assertFalse(self.audit(narrative=line + "\n\n" + GOOD, **said)["AGENCY"], line)

    def test_declared_speech_is_not_recap_and_dialogue_has_no_ceiling(self):
        # policies/narration.md §1 (fala declarada em discurso direto) × §2 (não recapitular; sem teto rígido)
        said = "Pode cortar o dinheiro, tio. Eu me viro sozinho."
        talk = "\n\n".join(f"— Fala {i} de Bruno, curta e seca." for i in range(12))
        speech = f"— {said} — Ana cruza os braços.\n\n{talk}\n\n" + GOOD
        checks = self.audit(narrative=speech, player_input=f'"{said}"', mentions=[PC, "npc_bruno"])
        self.assertTrue(checks["NO_RECAP"] and checks["REGISTER"], checks)
        recap = f"Ana diz ao tio que ele pode cortar o dinheiro, que ela se vira sozinho.\n\n" + GOOD
        self.assert_refused("PC_SPEECH_INDIRECT", narrative=recap, menu=MENU, player_input=f'"{said}"', mentions=[PC, "npc_bruno"])

    def test_pc_speech_after_another_beat_names_the_speaker(self):
        """A fala longa do PC em batidas (policies/narration.md §1)
        voltava logo depois do gesto de outro, sem marca, e o leitor a dava ao NPC ("Ivo inclina a cabeça." / "— Tem
        pessoas…"). A parte que volta leva quem fala. Turno sem fala do PC não ganha a checagem."""
        said = "Primeiro, o rastro ainda está fresco na lama. Segundo, quero saber quem mancava ontem na feira."
        beat = ("Ana olha a lama.\n\n— Primeiro, o rastro ainda está fresco na lama.\n\nBruno coça a barba, sem pressa.\n\n"
                "— Segundo, quero saber quem mancava ontem na feira.{tag}\n\n" + GOOD)
        checks = self.audit(narrative=beat.format(tag=""), player_input=f'"{said}"', mentions=[PC, "npc_bruno"])
        self.assertFalse(checks["SPEAKER"])
        checks = self.audit(narrative=beat.format(tag=" — continua Ana."), player_input=f'"{said}"', mentions=[PC, "npc_bruno"])
        self.assertTrue(checks["SPEAKER"])
        self.assertNotIn("SPEAKER", self.audit(narrative=GOOD, player_input="sigo o rastro até a cerca", mentions=[PC, "npc_bruno"]))

    def test_rolls_and_consequence_must_show(self):
        from engine import checks as ck

        tid = self.propose(menu=MENU, narrative=GOOD, state_changes=[
            {"by": "rules", "op": "inc", "file": f"entities/characters/{PC}.json", "path": "stats.hp.current", "value": -2}])
        ck.run_check(self.reopen(), PC, "INT", "threat:D", turn=tid)
        from engine.apply import apply_turn

        apply_turn(self.reopen(), tid)
        res = {ch["code"]: ch["ok"] for ch in narration.audit(self.reopen(), [tid])["turns"][0]["checks"]}
        self.assertFalse(res["ROLLS"])
        self.assertFalse(res["CONSEQUENCE"])

    def test_consequence_line_speaks_the_universe(self):
        """Achado shaka T000018: o turn add pediu «💧 chakra 14000 → 13997» e o apply seguia sem a ver (a lista era a do MT)."""
        from engine.universe import get_universe

        seen = lambda u, text: bool(narration.consequence_words(get_universe(u)).search(text))  # noqa: E731
        self.assertTrue(seen("naruto", "💧 chakra 14000 → 13997"))
        self.assertTrue(seen("naruto", "Pagou 300 ryō ao Teuchi."))
        self.assertTrue(seen("mushoku_tensei", "Três pratas e dois cobres."))
        self.assertTrue(seen("solo_leveling", "Saldo: ₩2.779.103.000"))
        self.assertFalse(seen("naruto", "Ele sorri e segue."))

    def test_simulated_rounds_show_their_rolls(self):
        """DEV-20261201-SL-22 (klein T000068: 11 rodadas, 89 rolagens, 18 linhas 🎲): na luta simulada a pedido, o dado que está
        em rounds[].turns[].rolls já conta como mostrado; a prosa traz só o decisivo. Sem o pedido, cada um pede a linha."""
        turn = {"rolls": [{"id": "r1", "total": 17}, {"id": "r2", "total": 9}], "narrative": "🎲 o golpe que fere Ana: 9",
                "rounds": [{"n": 1, "turns": [{"actor": PC, "did": "golpeia", "rolls": ["r1"]}]}]}
        self.assertEqual(narration.unseen_rolls(turn), ["r1"])
        self.assertEqual(narration.unseen_rolls({**turn, "skip_requested": "simula a luta"}), [])
        self.assertEqual(narration.unseen_rolls({**turn, "skip_requested": "simula", "narrative": ""}), ["r2"])  # fora das rodadas

    def test_menu_is_plain_lines_not_a_code_block(self):
        """O menu saiu num bloco de código (o exemplo do
        policies/narration.md §6 estava em bloco); menu é linha numerada simples."""
        self.assertTrue(self.audit(narrative=GOOD)["MENU"])
        fenced = GOOD.replace(MENU_TXT, "```\n" + MENU_TXT + "\n```")
        self.assertFalse(self.audit(narrative=fenced)["MENU"])

    def test_oracle_roll_must_show(self):
        """Oráculo anexado, narração sem a linha 🔮, e a auditoria deu 100 %:
        ela só olhava `rolls`. O d100 é rolagem visível como as outras (policies/narration.md §6 item 2; no klein, 86 de 89
        oráculos aparecem)."""
        def rolls_ok(text: str, question: str) -> bool:
            tid = self.propose(menu=MENU, narrative=text)
            oracle.run_oracle(self.reopen(), "provavel", question, why="a vila vive do rio e a cena não diz", turn=tid,
                              rng=lambda sides: 39)
            apply_turn(self.reopen(), tid)
            return {ch["code"]: ch["ok"] for ch in narration.audit(self.reopen(), [tid])["turns"][0]["checks"]}["ROLLS"]

        self.assertFalse(rolls_ok(GOOD, "Chove na vila?"))
        self.assertTrue(rolls_ok("🔮 Oráculo (provavel, 70%): Venta na vila? → d100 = 39 → SIM\n\n" + GOOD, "Venta na vila?"))

    def test_dice_lines_in_a_block_after_the_prose_are_flagged(self):
        """O 🎲 da persuasão e o do treino saíram juntos depois do último
        parágrafo (policies/narration.md §6 itens 2–3: no ponto da história). Medido: 3 em 80 turnos com dado, todos assim."""
        def at_end_ok(text):
            tid = self.propose(menu=MENU, narrative=text)
            apply_turn(self.reopen(), tid)
            res = {ch["code"]: ch["ok"] for ch in narration.audit(self.reopen(), [tid])["turns"][0]["checks"]}
            return res.get("ROLLS_AT_END")

        roll1, roll2 = "🎲 Persuasão: 8 + 11 = 19 contra CD 16, SUCESSO", "🎲 Treino de espada: 2d20 = 19"
        paras = GOOD.split("\n\n")
        self.assertFalse(at_end_ok("\n\n".join(paras[:3] + [roll1, roll2] + paras[3:])))
        self.assertTrue(at_end_ok("\n\n".join([paras[0], roll1, paras[1], roll2] + paras[2:])))
        self.assertIsNone(at_end_ok("\n\n".join(paras[:3] + [roll1] + paras[3:])))  # um dado só no fim (iniciativa, oráculo do menu) passa

    def test_first_appearance_needs_a_body(self):
        npc = character("npc_elsa", name="Elsa", location="loc_vila")
        npc["profile"]["appearance"] = "ruiva sardenta de tranças longas, avental de ferreira"
        checks = self.audit(intent={"type": "creation.npc"}, narrative="Elsa, uns 30 anos e 1,70 m, espera.\n\n" + GOOD,
                            state_changes=[create("rules", "entities/characters/npc_elsa.json", npc)],
                            mentions=[PC, "npc_bruno", "npc_elsa"])
        self.assertFalse(checks["FIRST_LOOK"])

    def test_first_appearance_brings_the_dressed_body(self):
        """Recado nº 13 do Designer (2026-11-02): na dante, 3 de 6 NPCs adultos chegaram sem compleição; o content.md §2 pede o
        físico completo na primeira aparição. profile.build é o corpo vestido (o profile.body é o nu): o NPC adulto criado em cena
        sem ele gera BUILD_MISSING, e a auditoria confere que a prosa usa o que a ficha diz. Esboço, criança e criatura ficam fora."""
        def first(cid, build=None, text=GOOD, **sheet):
            npc = character(cid, name="Elsa", location="loc_vila", **sheet)
            npc["profile"]["appearance"] = "ruiva sardenta de tranças longas, avental de ferreira"
            if build:
                npc["profile"]["build"] = build
            res = self.play(intent={"type": "creation.npc"}, narrative=text, menu=MENU, mentions=[PC, "npc_bruno", cid],
                            state_changes=[create("rules", f"entities/characters/{cid}.json", npc)])
            look = {ch["code"]: ch["ok"] for ch in narration.audit(self.reopen(), [res["turn"]])["turns"][0]["checks"]}["FIRST_LOOK"]
            return "BUILD_MISSING" in [w["code"] for w in res["warnings"]], look

        seen = GOOD.replace("A trilha", "Elsa, ruiva sardenta de tranças, uns 30 anos e 1,70 m, enxuga as mãos no avental. A trilha")
        build = "1,70 m, forte, ombros largos, cintura marcada sob o avental de couro"
        self.assertEqual(first("npc_elsa", text=seen), (True, True))
        self.assertEqual(first("npc_elsa2", build, text=seen), (False, False))  # a ficha tem o corpo e a prosa não o usa
        body = seen.replace("enxuga", "ombros largos e cintura marcada, enxuga")
        self.assertEqual(first("npc_elsa3", build, text=body), (False, True))
        self.assertFalse(first("npc_menina", text=seen, birth=(445, "primavera", 1))[0])  # criança não é cobrada
        # o esboço é cobrado no turno que tira o 'stub' (a primeira aparição dele)
        stub = character("npc_otto", name="Otto", location="loc_vila")
        stub["stub"] = True
        self.play(intent={"type": "meta.ledger"}, state_changes=[create("rules", "entities/characters/npc_otto.json", stub)])
        res = self.play(narrative=GOOD, menu=MENU, mentions=[PC, "npc_bruno", "npc_otto"],
                        state_changes=[op("rules", "set", "entities/characters/npc_otto.json", "stub", False)])
        self.assertIn("BUILD_MISSING", [w["code"] for w in res["warnings"]])
        # quem está em scene.present o validate cobra (no apply que o põe em cena, depois só no início e no fim da sessão), e
        # isso pega o NPC criado fora de cena que aparece depois (o carregador de um tema gravado num turno meta)
        hans = character("npc_hans", name="Hans", location="loc_vila")
        self.play(intent={"type": "meta.ledger"}, state_changes=[create("rules", "entities/characters/npc_hans.json", hans)])
        enters = self.play(narrative=HANS_GOOD, menu=MENU, mentions=[PC, "npc_hans"], scene={"present": [PC, "npc_bruno", "npc_hans"]})
        self.assertIn("BUILD_MISSING", [w["code"] for w in enters["warnings"]])
        again = self.play(narrative=GOOD, menu=MENU, mentions=[PC, "npc_hans"])
        self.assertNotIn("BUILD_MISSING", [w["code"] for w in again["warnings"]])  # aviso de pé não se repete a cada turno


    def test_adult_npc_is_born_drawable_with_two_marks(self):
        """Recado nº 31 do Designer (dante: 'extremamente grande(s)' 9 vezes em 7 turnos; de 15 fichas de mulher adulta, só a
        Hilda com pele, rosto e duas marcas): o NPC adulto nasce com profile.marks (2+); a ficha antiga em cena ou na prosa
        sem elas ganha aviso (rules/narration.json#portrait). Esboço, monstro e criança ficam fora, como no BUILD_MISSING."""
        def sheet(cid, marks, **kw):
            npc = character(cid, name="Elsa", location="loc_vila", **kw)
            npc["profile"]["build"] = "1,70 m, forte, ombros largos, cintura marcada sob o avental de couro"
            if marks is None:
                npc["profile"].pop("marks", None)
            else:
                npc["profile"]["marks"] = marks
            return [create("rules", f"entities/characters/{cid}.json", npc)]

        seen = GOOD.replace("A trilha", "Elsa, ruiva sardenta de tranças, uns 30 anos e 1,70 m, enxuga as mãos no avental. A trilha")
        new = dict(intent={"type": "creation.npc"}, narrative=seen, menu=MENU)
        self.assert_refused("PORTRAIT_MARKS", mentions=[PC, "npc_elsa"], state_changes=sheet("npc_elsa", None), **new)
        self.assert_refused("PORTRAIT_MARKS", mentions=[PC, "npc_elsa"], state_changes=sheet("npc_elsa", ["pinta castanha de 3 mm na nuca"]), **new)
        self.play(mentions=[PC, "npc_elsa"], state_changes=sheet("npc_elsa", ["pinta castanha de 3 mm na nuca", "dente da frente lascado"]), **new)
        self.play(intent={"type": "meta.ledger"}, state_changes=sheet("npc_menina", None, birth=(445, "primavera", 1)))  # criança fora
        stub = sheet("npc_otto", None)
        stub[0]["value"]["stub"] = True
        self.play(intent={"type": "meta.ledger"}, state_changes=stub)  # esboço fora
        # a ficha antiga (gravada antes da regra) avisa quando entra em cena, uma vez, e na prosa
        old = character("npc_hans", name="Hans", location="loc_vila")
        old["profile"].pop("marks")
        old["profile"]["build"] = "1,85 m, magro, alto"
        c = self.reopen()
        c.write_now("entities/characters/npc_hans.json", old)
        prose = self.play(narrative=GOOD, menu=MENU, mentions=[PC, "npc_hans"])
        self.assertIn("PORTRAIT_MARKS", [w["code"] for w in prose["warnings"]])
        enters = self.play(narrative=HANS_GOOD, menu=MENU, mentions=[PC, "npc_hans"], scene={"present": [PC, "npc_bruno", "npc_hans"]})
        self.assertIn("PORTRAIT_MARKS", [w["code"] for w in validate_campaign(self.reopen()).warnings])
        self.assertIn("PORTRAIT_MARKS", [w["code"] for w in enters["warnings"]])
        fixed = self.play(narrative=GOOD, menu=MENU, mentions=[PC, "npc_hans"],
                          state_changes=[op("rules", "set", "entities/characters/npc_hans.json", "profile.marks",
                                            ["orelha esquerda rasgada", "anel de cobre no polegar"])])
        self.assertNotIn("PORTRAIT_MARKS", [w["code"] for w in validate_campaign(self.reopen()).warnings])
        self.assertNotIn("PORTRAIT_MARKS", [w["code"] for w in fixed["warnings"]])

    def test_adult_npc_is_born_dressed_and_the_old_sheet_is_dressed_when_it_appears(self):
        """Recado nº 33 do Designer (o teste da IA de imagem com a Frida da leva 98 errou a idade, o tipo de corpo e a roupa;
        na dante, 0 de 25 fichas com a roupa à parte e 16 com ela misturada no appearance/build; a Frida de branco desde o
        T000176 com a ficha de casaco de couro): o NPC adulto nasce com profile.outfit, na mesma recusa das marcas; a ficha
        antiga avisa quando aparece. Esboço, monstro e criança ficam fora, como no PORTRAIT_MARKS."""
        def sheet(cid, outfit, marks=True, **kw):
            npc = character(cid, name="Elsa", location="loc_vila", **kw)
            npc["profile"]["build"] = "1,70 m, forte de trabalho, ombros largos, cintura marcada sob o cinto"
            npc["profile"].pop("outfit", None)
            if outfit:
                npc["profile"]["outfit"] = outfit
            if not marks:
                npc["profile"].pop("marks", None)
            return [create("rules", f"entities/characters/{cid}.json", npc)]

        seen = GOOD.replace("A trilha", "Elsa, ruiva sardenta de tranças, uns 30 anos e 1,70 m, enxuga as mãos no avental. A trilha")
        new = dict(intent={"type": "creation.npc"}, narrative=seen, menu=MENU)
        self.assert_refused("OUTFIT_MISSING", mentions=[PC, "npc_elsa"], state_changes=sheet("npc_elsa", None), **new)
        both = self.assert_refused("OUTFIT_MISSING", mentions=[PC, "npc_elsa"], state_changes=sheet("npc_elsa", None, marks=False), **new)
        self.assertIn("PORTRAIT_MARKS", both)  # a mesma volta corrige as duas
        self.play(mentions=[PC, "npc_elsa"], state_changes=sheet("npc_elsa", "avental de couro sobre vestido de lã parda até a "
                                                                             "canela, mangas arregaçadas; tamancos de madeira"), **new)
        self.play(intent={"type": "meta.ledger"}, state_changes=sheet("npc_menina", None, birth=(445, "primavera", 1)))  # criança fora
        stub = sheet("npc_otto", None)
        stub[0]["value"]["stub"] = True
        self.play(intent={"type": "meta.ledger"}, state_changes=stub)  # esboço fora
        # a ficha antiga avisa quando entra em cena e na prosa; o validate, enquanto ela está em cena
        old = character("npc_hans", name="Hans", location="loc_vila")
        old["profile"].pop("outfit", None)
        old["profile"]["build"] = "1,85 m, magro, alto"
        self.reopen().write_now("entities/characters/npc_hans.json", old)
        prose = self.play(narrative=GOOD, menu=MENU, mentions=[PC, "npc_hans"])
        self.assertIn("OUTFIT_MISSING", [w["code"] for w in prose["warnings"]])
        enters = self.play(narrative=HANS_GOOD, menu=MENU, mentions=[PC, "npc_hans"], scene={"present": [PC, "npc_bruno", "npc_hans"]})
        self.assertIn("OUTFIT_MISSING", [w["code"] for w in enters["warnings"]])
        self.assertIn("OUTFIT_MISSING", [w["code"] for w in validate_campaign(self.reopen()).warnings])
        fixed = self.play(narrative=GOOD, menu=MENU, mentions=[PC, "npc_hans"],
                          state_changes=[op("rules", "set", "entities/characters/npc_hans.json", "profile.outfit",
                                            "gibão de lã cinza até o quadril, calça de couro, botas de cano curto")])
        self.assertNotIn("OUTFIT_MISSING", [w["code"] for w in validate_campaign(self.reopen()).warnings])
        self.assertNotIn("OUTFIT_MISSING", [w["code"] for w in fixed["warnings"]])

    def test_stub_completed_in_the_turn_rolls_like_a_new_sheet(self):
        """Achado giraud_ashton T000010: a Serafina era esboço, o turno completou a ficha com op set por campo e stub false, e o
        turn add não rolou os dados dela. O esboço que sai no turno rola como a ficha nova (leva 355: as marcas do corpo, o
        degrau e a marca de pele; a cadeia velha saiu), as linhas 💗 e 💞 saem no turn add, e refazer o lote não rola de novo."""
        alone = {"location": "loc_vila", "time_label": "manhã", "present": [PC], "situation": "praça vazia", "last_image": "o poço"}
        self.play(intent={"type": "meta.config"}, resolution="mesa", scene=alone, state_changes=[
            op("gm", "set", f"entities/characters/{PC}.json", "profile.desire", {"attracted_to": ["f"], "taste": "ruivas", "draws": ["estrangeiro", "a voz"]})])
        stub = {"id": "npc_sera", "kind": "npc", "stub": True, "status": "alive", "profile": {"name": "Sera"}, "location": "loc_vila"}
        self.play(intent={"type": "meta.config"}, resolution="mesa", state_changes=[
            {"by": "gm", "op": "create", "file": "entities/characters/npc_sera.json", "value": stub}])
        full = character("npc_sera", name="Sera", body="pele clara, ventre macio, pelos ruivos")
        full["profile"].update(sex="f", build="1,70 m, forte de trabalho, ombros largos, cintura marcada", sheet="curta",
                               person={"quem": "lavadeira do poço", "voz": "baixa"}, with_pc={"bate": [], "pensa": "quem é ele"})
        rel = "entities/characters/npc_sera.json"
        old = oracle.dice_mod.default_rng
        oracle.dice_mod.default_rng = lambda sides: sides
        try:
            tid, _ = turns.new_turn(self.reopen(), "", "creation.npc")
            pieces = [["op", "set", "npc_sera", k, json.dumps(v)] for k, v in full.items() if k not in ("id", "kind", "stub", "status")]
            report = turns.add_pieces(self.reopen(), pieces + [["op", "set", "npc_sera", "stub", "false"]])
            turns.add_pieces(self.reopen(), [["set", "resolution", "Sera aparece."]])  # refazer o lote não rola de novo
        finally:
            oracle.dice_mod.default_rng = old
        rolled = {o["path"]: o["value"] for o in self.c.load(f"turns/{tid}.json")["state_changes"]
                  if o["file"] == rel and o.get("by") == "rules"}
        self.assertEqual(set(rolled) & {"profile.body_scale", "profile.with_pc.degrau", "profile.desire_match", "profile.temperament"},
                         {"profile.body_scale", "profile.with_pc.degrau"})
        self.assertEqual(len([o for o in self.c.load(f"turns/{tid}.json")["state_changes"] if o.get("path") == "profile.with_pc.degrau"]), 1)
        lines = turns.sheet_roll_lines(self.reopen(), self.c.load(f"turns/{tid}.json"))
        self.assertTrue(any(line.startswith("💞 npc_sera") for line in lines), lines)
        self.assertIn("💗", report.get("sheet") and report["sheet"][0] or "💗")
        apply_turn(self.reopen(), tid)
        prof = self.reopen().character("npc_sera")["profile"]
        self.assertEqual(prof["with_pc"]["degrau"], rolled["profile.with_pc.degrau"])
        self.assertNotIn("temperament", prof)

    def test_npc_of_the_pc_desire_is_born_with_the_body_under_the_clothes(self):
        """Recado nº 36 do Designer (dante T000218: as aréolas da Frida gravadas no build, o corpo vestido; 18 de 19 adultas da
        dante sem profile.body, e os 4 body das duas mesas sem aréola ou sem mamilo): a NPC adulta de um sexo do
        profile.desire.attracted_to do PC nasce com profile.body, na mesma volta das marcas; a ficha antiga avisa quando
        aparece sem ele (rules/narration.json#portrait). PC sem desire (a klein) não cobra nada. Recado nº 38 B: o peito pelas
        quatro perguntas em profile.chest, recusado vazio ou com o tamanho sem comparação («aréolas largas e redondas» em 4 de 5
        fichas do gosto da dante; ninguém desenha)."""
        full = "pele clara, ventre macio, pelos ruivos"
        vague = dict(CHEST, size="grandes e pesados", areolae="largas e redondas, cor de cobre")

        def sheet(cid, body=None, sex="f", marks=True, chest=None, **kw):
            npc = character(cid, name="Elsa", location="loc_vila", **kw)
            npc["profile"].update(sex=sex, build="1,70 m, forte de trabalho, ombros largos, cintura marcada")
            if body:
                npc["profile"]["body"] = body
            if chest:
                npc["profile"]["chest"] = chest
            if not marks:
                npc["profile"].pop("marks")
            return npc

        def born(cid, npc):  # pelo turn add, que rola o desire_match e o interesse da nova (o d100 no 100: nem nota)
            old = oracle.dice_mod.default_rng
            oracle.dice_mod.default_rng = lambda sides: sides
            tid, _ = turns.new_turn(self.reopen(), "", "")
            try:
                turns.add_pieces(self.reopen(), [["op", "create", cid, json.dumps(npc)], ["set", "intent.type", "creation.npc"]])
            except ValidationFailed as exc:
                turns.discard_turn(self.reopen(), tid)
                return exc.report.codes()
            finally:
                oracle.dice_mod.default_rng = old
            apply_turn(self.reopen(), tid)
            return []

        self.assertEqual(born("npc_ana2", sheet("npc_ana2")), [])  # sem profile.desire no PC, nada
        self.play(intent={"type": "meta.config"}, resolution="mesa", state_changes=[
            op("gm", "set", f"entities/characters/{PC}.json", "profile.desire", {"attracted_to": ["f"], "taste": "ruivas", "draws": ["estrangeiro", "a voz"]})])
        self.assertIn("BODY_MISSING", born("npc_elsa", sheet("npc_elsa")))
        self.assertIn("PORTRAIT_MARKS", born("npc_elsa", sheet("npc_elsa", marks=False)))  # a mesma volta corrige as duas
        self.assertIn("BODY_MISSING", born("npc_elsa", sheet("npc_elsa", marks=False)))
        self.assertIn("BODY_MISSING", born("npc_elsa", sheet("npc_elsa", full)))  # o body sem o peito
        self.assertIn("BODY_MISSING", born("npc_elsa", sheet("npc_elsa", full, chest=vague)))  # o tamanho sem comparação
        # achado don_asura T000003: o objeto passava como régua («do tamanho de um melão», «pesado como um odre»)
        melon = dict(CHEST, size="cada um com uns 26 cm de lado a lado, pesado como um odre de vinho cheio")
        self.assertIn("BODY_MISSING", born("npc_elsa", sheet("npc_elsa", full, chest=melon)))
        head = sheet("npc_elsa", full, chest=CHEST)
        head["profile"]["build"] += "; seios enormes, cada um do tamanho de uma cabeça"
        self.assertIn("BODY_MISSING", born("npc_elsa", head))
        from engine.portrait import chest_objects
        self.assertEqual(chest_objects(self.reopen(), {"chest": {"size": "menores que um ovo, do tamanho de uma pera"}}), ["ovo", "pera"])
        self.assertEqual(chest_objects(self.reopen(), {"chest": {"size": "mais largo que um palmo aberto e pesado como um cântaro"}}),
                         ["cantaro"])  # a Elin da dante: a segunda comparação da frase
        self.assertEqual(chest_objects(self.reopen(), {"build": "1,58 m; seios mais largos que a caixa das costelas", "chest": {
            "size": "uns 25 cm, maiores que a palma da mão dela, mais pesado do que parece",
            "areolae": "largas como o fundo de uma tigela, rosadas como a parte de dentro do lábio",
            "nipples": "grossos como a ponta do polegar"}}), ["tigela"])
        # achado don_asura T000033: a régua da pinta no seio não é o peito comparado a objeto
        pin = {"body": "Pele branca, com uma pinta castanha do tamanho de uma cabeça de alfinete na curva de cima do seio esquerdo",
               "chest": {"areolae": "largas, uns 9 cm, com uma pinta rosada do tamanho de uma cabeça de alfinete"}}
        self.assertEqual(chest_objects(self.reopen(), pin), [])
        self.assertEqual(chest_objects(self.reopen(), {"build": "seios do tamanho de melões, com uma pinta castanha de 2 mm"}),
                         ["meloes"])  # a comparação antes da marca ainda é do peito
        self.assertEqual(born("npc_elsa", sheet("npc_elsa", full, chest=CHEST)), [])
        self.assertEqual(born("npc_otto", sheet("npc_otto", sex="m")), [])  # fora do attracted_to
        self.assertEqual(born("npc_menina", sheet("npc_menina", birth=(445, "primavera", 1))), [])  # criança fora
        # a ficha antiga avisa na prosa e em cena; o body sem aréola ainda avisa; o completo cala
        old = sheet("npc_hans")
        old["profile"].update(name="Hans", pc_interest="nem_nota")  # o dado do interesse já saiu (rules/social.json#npc_interest)
        self.reopen().write_now("entities/characters/npc_hans.json", old)
        hans = lambda ws: [w["message"] for w in ws if w["code"] == "BODY_MISSING" and "npc_hans" in w["message"]]  # noqa: E731
        self.assertTrue(hans(self.play(narrative=GOOD, menu=MENU, mentions=[PC, "npc_hans"])["warnings"]))
        enters = self.play(narrative=HANS_GOOD, menu=MENU, mentions=[PC, "npc_hans"], scene={"present": [PC, "npc_bruno", "npc_hans"]})
        self.assertTrue(hans(enters["warnings"]))
        self.assertTrue(hans(validate_campaign(self.reopen()).warnings))
        self.play(narrative=GOOD, menu=MENU, mentions=[PC, "npc_hans"], state_changes=[
            op("rules", "set", "entities/characters/npc_hans.json", "profile.body", full)])
        self.assertIn("sem profile.chest", hans(validate_campaign(self.reopen()).warnings)[0])
        self.assert_refused("BODY_MISSING", narrative=GOOD, menu=MENU, mentions=[PC, "npc_hans"], state_changes=[  # a tocada recusa
            op("rules", "set", "entities/characters/npc_hans.json", "profile.chest", vague)])
        fixed = self.play(narrative=GOOD, menu=MENU, mentions=[PC, "npc_hans"], state_changes=[
            op("rules", "set", "entities/characters/npc_hans.json", "profile.chest", CHEST)])
        self.assertEqual(hans(fixed["warnings"]) + hans(validate_campaign(self.reopen()).warnings), [])
        # a ficha antiga com objeto que aparece num turno recusa (achado don_asura: o aviso da dante ficou 2 levas sem conserto)
        c = self.reopen()
        sheet_h = c.character("npc_hans")
        sheet_h["profile"]["chest"] = dict(CHEST, size="cada um do tamanho de um melão pequeno")
        c.write_now("entities/characters/npc_hans.json", sheet_h)
        self.assert_refused("BODY_MISSING", narrative=GOOD, menu=MENU, mentions=[PC, "npc_hans"])
        self.assert_refused("BODY_MISSING", narrative=GOOD, menu=MENU, mentions=[PC, "npc_bruno"], scene={"present": [PC, "npc_hans"]})
        self.play(intent={"type": "meta.config"}, resolution="mesa", scene={"present": [PC, "npc_hans"]})  # o turno de mesa não cobra
        self.assertTrue(hans(validate_campaign(self.reopen()).warnings))  # o validate avisa
        self.play(narrative=GOOD, menu=MENU, mentions=[PC, "npc_hans"], state_changes=[  # o mesmo turno conserta
            op("rules", "set", "entities/characters/npc_hans.json", "profile.chest.size", CHEST["size"])])

    def test_partial_exposure_in_the_prose_needs_its_flag(self):
        """Recado nº 36 (dante T000218: a blusa molhada com aréolas e mamilos e content_flags []): sem flag, o engine não
        confere a idade de quem fica exposto. A lista estreita (rules/narration.json#scene_altitude.exposure_words) achou nas
        duas mesas só o T000218; a larga (nu, nua, transparente) dava 10 falsos em 11 (pedra nua, cortina transparente)."""
        elsa = character("npc_elsa", name="Elsa", location="loc_vila", birth=(420, "verao", 3))
        elsa["profile"]["body"] = "seios fartos de aréolas largas e rosadas, mamilos grossos, sardas castanhas de 2 mm descendo pelo colo até o ventre"
        self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_elsa.json", elsa)])
        wet = GOOD.replace("A trilha some", "A blusa molhada de Elsa cola no peito, e os mamilos marcam o linho. A trilha some")
        scene = dict(intent={"type": "social.talk", "targets": ["npc_elsa"]}, player_input="espero", menu=MENU,
                     mentions=[PC, "npc_elsa"])
        self.assert_refused("EXPOSURE_UNFLAGGED", narrative=wet, **scene)
        self.assert_refused("EXPOSURE_UNFLAGGED", narrative=wet.replace("os mamilos", "as aréolas"), **scene)
        for false in ("pedra nua", "ombro nu", "cortina transparente"):  # a lista larga fica fora
            self.play(narrative=GOOD.replace("A trilha some", f"Elsa passa pela {false}. A trilha some"), **scene)
        self.play(narrative=wet, content_flags=["exposicao"], **scene)

    def test_nipple_is_named_with_its_color(self):
        """O autor (don_asura T000009): «pontas grossas» não é descrição de mamilo. No corpo à mostra, a «ponta» junto do seio
        sem nomear mamilo ou bico recusa (NIPPLE_AS_TIP); no corpo nu, o mamilo leva a cor (NIPPLE_UNDESCRIBED)."""
        elsa = character("npc_elsa", name="Elsa", location="loc_vila", birth=(420, "verao", 3))
        elsa["profile"]["body"] = "seios fartos de aréolas largas e rosadas, mamilos grossos, sardas castanhas de 2 mm descendo pelo colo até o ventre"
        self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_elsa.json", elsa)])
        scene = dict(intent={"type": "social.talk", "targets": ["npc_elsa"]}, player_input="espero", menu=MENU,
                     mentions=[PC, "npc_elsa"], content_flags=["exposicao"])
        tip = GOOD.replace("A trilha some", "A blusa molhada de Elsa cola nos seios, e as pontas duras marcam o linho. A trilha some")
        self.assert_refused("NIPPLE_AS_TIP", narrative=tip, **scene)
        self.play(narrative=tip.replace("as pontas duras", "os mamilos duros"), **scene)
        self.play(narrative=GOOD.replace("A trilha some", "Elsa fica na ponta dos pés. A trilha some"), **scene)
        nude = dict(scene, content_flags=["nudez"])
        bare = GOOD.replace("A trilha some", "Elsa tira a blusa: seios fartos, sardas no colo e no ventre, os mamilos grossos "
                                             "endurecendo no frio. A trilha some")
        self.assert_refused("NIPPLE_UNDESCRIBED", narrative=bare, **nude)
        self.play(narrative=bare.replace("os mamilos grossos", "os mamilos grossos, rosados como as aréolas largas,"), **nude)
        # cada um com a sua (giraud_ashton T000014): a cor da aréola não passa pelo mamilo que vem depois dela
        areola = bare.replace("os mamilos grossos", "as aréolas largas, rosadas e lisas, e os mamilos grossos")
        self.assert_refused("NIPPLE_UNDESCRIBED", narrative=areola, **nude)
        self.play(narrative=areola.replace("e os mamilos grossos", "e os mamilos grossos, castanhos,"), **nude)
        self.play(narrative=GOOD.replace("A trilha some", "Elsa se vira para a janela, e os mamilos grossos, do mesmo rosado "
                                                          "das aréolas, se arrepiam. A trilha some"), **nude)

    def test_partial_exposure_shows_the_part_from_the_sheet_without_the_catalog(self):
        """Recado nº 36: 'exposicao' cobra o piso de 3 palavras do profile.body de quem fica exposto, não os 50% da 'nudez'
        (a cena da blusa mostra a parte que aparece, e a parte sai da ficha; portrait.prose: nunca catálogo)."""
        elsa = character("npc_elsa", name="Elsa", location="loc_vila", birth=(420, "verao", 3))
        elsa["profile"]["body"] = ("seios fartos e pesados, aréolas largas e rosadas, mamilos grossos, sardas castanhas de 2 mm descendo pelo colo "
                                   "até o ventre, quadris largos, cicatriz de queimadura rosada de 4 cm no antebraço, pelos ruivos e curtos")
        self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_elsa.json", elsa)])
        scene = dict(intent={"type": "social.talk", "targets": ["npc_elsa"]}, player_input="espero", mentions=[PC, "npc_elsa"])
        part = GOOD.replace("A trilha some", "O linho molhado cola em Elsa: as aréolas largas e rosadas aparecem. A trilha some")
        self.assertTrue(self.audit(narrative=part, content_flags=["exposicao"], **scene)["BODY_SHOWN"])
        self.assertFalse(self.audit(narrative=part, content_flags=["nudez"], **scene)["BODY_SHOWN"])  # a nudez quer a metade
        vague = GOOD.replace("A trilha some", "O linho molhado cola em Elsa e mostra o peito. A trilha some")
        self.assertFalse(self.audit(narrative=vague, content_flags=["exposicao"], **scene)["BODY_SHOWN"])

    def test_body_shown_says_what_is_missing(self):
        """Achado don_asura T000268: o BODY_SHOWN dizia só 'sem o que a ficha descreve' e o Mestre não via que faltavam os
        pelos, que a roupa cobria. O aviso diz quantas palavras e quais faltam."""
        elsa = character("npc_elsa", name="Elsa", location="loc_vila", birth=(420, "verao", 3))
        elsa["profile"]["body"] = "pele clara, pinta castanha de 3 mm na base do pescoço, ventre liso e firme, pelos negros aparados curtos"
        self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_elsa.json", elsa)])
        part = GOOD.replace("A trilha some", "Elsa abre o uniforme: pele clara, a pinta castanha no pescoço. A trilha some")
        res = self.play(menu=MENU, narrative=part, content_flags=["nudez"], player_input="espero", mentions=[PC, "npc_elsa"],
                        intent={"type": "social.talk", "targets": ["npc_elsa"]})
        notes = {ch["code"]: ch.get("note") for ch in narration.audit(self.reopen(), [res["turn"]])["turns"][0]["checks"]}
        self.assertIn("4 de 5 palavras; faltam: ventre, firme, pelos", notes["BODY_SHOWN"])

    def test_npc_in_the_scene_place_is_flagged_even_in_a_turn_of_many_events(self):
        """Achado dante_silbern T000176–T000180 (visto pelo Designer no recado nº 33; decisão do autor, 2026-11-07: "avisar só
        nos casos mais claros"): a Frida e o Konrad agiam e assistiam no palácio sem entrar em scene.present, e o
        EVENT_OUTSIDE_SCENE só olhava o turno de um evento só (decisão do autor, 2026-10-26: sem filtro, 63 e 31 disparos de
        montagem). No turno de vários eventos, conta só o evento do local da cena: o que se passa em outro lugar (o Elo do
        T000181, da guilda para o labirinto) fica fora; a viagem não descarta o turno de vários eventos (o T000176 chega ao palácio).
        Medido no replay: dante 9 de 144 turnos de cena, todos em corpo; klein 24 de 161."""
        def ev(where, actors=(PC,), witnesses=()):
            return {"type": "social", "summary": "Davi conversa com Ana", "actors": list(actors), "witnesses": list(witnesses),
                    "location": where, "importance": 2}
        warned = lambda r: [w for w in r["warnings"] if w["code"] == "EVENT_OUTSIDE_SCENE"]  # noqa: E731
        far = ev("loc_ars", actors=("npc_davi",), witnesses=(PC,))  # de longe: o Elo, a carta
        watches = self.play(narrative=GOOD, menu=MENU, events=[far, ev("loc_vila", witnesses=("npc_davi",))])
        self.assertTrue(warned(watches) and "npc_davi" in warned(watches)[0]["message"], watches["warnings"])
        self.assertIn("@1", warned(watches)[0]["message"])
        only_far = self.play(narrative=GOOD, menu=MENU, events=[far, ev("loc_vila")])
        self.assertFalse(warned(only_far), only_far["warnings"])
        there = self.play(narrative=GOOD, menu=MENU, events=[far, ev("loc_vila", actors=(PC, "npc_davi"))],
                          scene={"present": [PC, "npc_bruno", "npc_carla", "npc_davi"]})
        self.assertFalse(warned(there), there["warnings"])

    def test_portrait_asks_age_silhouette_outfit_and_keeps_the_list_out_of_the_prose(self):
        """Recado nº 33: o portrait pede a idade, a silhueta no corpo e a roupa; a lista é da ficha, a prosa a mostra presa
        ao gesto (a condição do autor: legível para humano, não como a trilha 'cordas e metálicos')."""
        portrait = self.reopen().universe.rules("narration")["portrait"]
        self.assertIn("idade", portrait["slots"])
        self.assertIn("roupa", portrait["slots"])
        self.assertIn("silhueta", portrait["slots"]["corpo"])
        self.assertIn("profile.outfit", portrait["slots"]["roupa"])
        self.assertIn("gesto", portrait["prose"])
        self.assertIn("IA de imagem", portrait["test"])

    def test_long_lived_race_carries_the_apparent_age_and_the_line_dresses_who_enters_or_moves(self):
        """Recado nº 33, crítica do DEV aceita pelo Designer: a idade aparente de raça longeva não sai de conta (a Ithriel,
        elfa de 120, tem 'corpo de uns vinte e cinco anos humanos'; 18 + 102×80/500 daria 34), então é profile.apparent_age,
        só para raça com lifespan diferente do humano (6 de 62 fichas nas duas mesas); a linha do NPC a mostra. A roupa
        gravada chega ao Mestre na linha de quem entra e de todos os presentes quando o local muda (os companheiros não
        'entram': do T000176 ao T000181 da dante mudou o local e ninguém entrou), e não nos turnos em que nada disso muda."""
        lia = character("npc_lia", name="Lia", race="race_elfo", birth=(330, "primavera", 1), location="loc_vila")
        lia["profile"]["build"] = "1,78 m, alta e magra, ombros finos, cintura estreita"
        lia["profile"]["outfit"] = "túnica de linho verde-musgo presa num ombro só, calça justa de couro claro, sandálias de tiras"
        # a ficha nova sem ela é recusada (recado nº 39 A); a antiga só avisa quando aparece
        lia["profile"].pop("apparent_age", None)
        self.assert_refused("APPARENT_AGE_MISSING", intent={"type": "meta.ledger"},
                            state_changes=[create("rules", "entities/characters/npc_lia.json", lia)])
        lia["profile"]["apparent_age"] = 25
        self.play(intent={"type": "meta.ledger"}, state_changes=[create("rules", "entities/characters/npc_lia.json", lia)])
        # humano: a idade da linha é a real, sem 'aparenta' e sem aviso; o humano que passou do tempo de vida da raça avisa
        self.assertNotIn("APPARENT_AGE_MISSING", [w["code"] for w in validate_campaign(self.reopen()).warnings])
        old = character("npc_velho", name="Ger", birth=(-999550, "primavera", 1), location="loc_vila")
        old["profile"]["build"] = "1,95 m, enorme, peito de barril"
        self.assert_refused("APPARENT_AGE_MISSING", intent={"type": "meta.ledger"},
                            state_changes=[create("rules", "entities/characters/npc_velho.json", old)])
        tid, _ = turns.new_turn(self.reopen(), "chamo a Lia", "social.talk")
        res = turns.add_pieces(self.reopen(), [f"set scene.present {PC},npc_bruno,npc_carla,npc_lia"])
        lia_line = "\n".join(ln for ln in res["npcs_entering"] if "(npc_lia" in ln or ln.startswith("      veste: túnica"))
        self.assertIn("Lia (npc_lia, 120 anos, aparenta ~25, 1,78 m)", lia_line)
        self.assertIn("veste: túnica de linho verde-musgo", lia_line)
        self.assertFalse(any("(npc_bruno" in ln for ln in res["npcs_entering"]))  # quem fica não sai de novo
        turns.discard_turn(self.reopen(), tid)
        plain = "\n".join(memory.npc_lines(self.reopen()))  # o turn new de todo turno: sem a roupa
        self.assertNotIn("veste:", plain)
        self.assertIn("Bruno (npc_bruno, 20 anos, 1,64 m)", plain)
        # o local muda: todos os presentes saem com a roupa (ou o aviso de que não há)
        tid, _ = turns.new_turn(self.reopen(), "vamos à mata", "explore.travel")
        moved = turns.add_pieces(self.reopen(), ["set scene.location loc_mata"])
        text = "\n".join(moved["npcs_entering"])
        self.assertIn("(npc_bruno, 20 anos, 1,64 m)", text)
        self.assertIn("veste: roupa de npc_bruno", text)
        # quem não é novo sai curto: o nome com a idade e a roupa; o bloco inteiro já saiu no turn new (o Designer mediu
        # na volta à guilda da leva 101: 3.118 bytes, dos quais 296 eram a roupa)
        bruno = next(ln for ln in moved["npcs_entering"] if "(npc_bruno" in ln)
        self.assertEqual(bruno, "   Bruno (npc_bruno, 20 anos, 1,64 m)\n      veste: roupa de npc_bruno (teste)")
        self.assertFalse(any(ln.lstrip().startswith(("entre eles", "lembram juntos")) for ln in moved["npcs_entering"]))
        turns.discard_turn(self.reopen(), tid)

    def test_dc_without_source_is_counted(self):
        """Achado klein_caelwyn T000146 (88334ff:dev/plano_cd_quem_resiste.md §4): a CD que não saiu de ficha nem de tabela é a
        métrica que o piloto do jogador cego conta; o número à mão aparece na auditoria do fim da sessão."""
        def dc_source(dc):
            tid = self.propose(narrative=GOOD, menu=MENU, player_input="sigo o rastro até a cerca", mentions=[PC, "npc_bruno"])
            checks.run_check(self.c, PC, "INT", dc, turn=tid, rng=lambda sides: 10)
            apply_turn(self.c, tid)
            return {ch["code"]: ch["ok"] for ch in narration.audit(self.reopen(), [tid])["turns"][0]["checks"]}.get("DC_SOURCE")

        self.assertFalse(dc_source("17"))
        self.assertTrue(dc_source("mundo:C"))

    def test_pc_worn_item_is_the_players_to_remove(self):
        """Achado klein_caelwyn T000067: 'Ele tirou a faixa por último' sem o jogador pedir. Item que o PC usa por escolha
        (vestuário ou equipado) só sai pela ação dele; um NPC pode tirar, e isso é evento (NARUTO RPG 53-5)."""
        band = {"id": "item_faixa", "name": "Faixa preta de seda", "qty": 1, "weight_kg": 0.05, "value_copper": 40, "tags": ["vestuario"]}
        self.play(state_changes=[op("rules", "append", f"entities/characters/{PC}.json", "inventory.carried", band)])
        took = GOOD.replace("A trilha some", "Ela tirou a faixa por último. A trilha some")
        self.assertFalse(self.audit(narrative=took, player_input="sigo o rastro até a cerca", mentions=[PC, "npc_bruno"])["PC_ITEM"])
        self.assertTrue(self.audit(narrative=took, player_input="tiro a faixa e sigo", mentions=[PC, "npc_bruno"])["PC_ITEM"])
        npc = GOOD.replace("A trilha some", "Bruno desamarrou a faixa dela sem pedir. A trilha some")
        self.assertTrue(self.audit(narrative=npc, player_input="sigo o rastro até a cerca", mentions=[PC, "npc_bruno"])["PC_ITEM"])
        # don_asura T000101: mentions vazio, o Erik só na cena, e quem tira a espada é ele
        self.assertTrue(self.audit(narrative=npc, player_input="sigo o rastro até a cerca", mentions=[],
                                   scene={"present": [PC, "npc_bruno"]})["PC_ITEM"])
        # dante T000159: o item 'Três conjuntos…' não é 'três', e o vinhateiro que tira três garrafas não tira roupa do PC
        suits = {"id": "item_trajes", "name": "Três conjuntos brancos", "qty": 1, "weight_kg": 3, "value_copper": 40, "tags": ["vestuario"]}
        self.play(state_changes=[op("rules", "append", f"entities/characters/{PC}.json", "inventory.carried", suits)])
        wine = GOOD.replace("A trilha some", "Um velho tira três garrafas do caixote. A trilha some")
        self.assertTrue(self.audit(narrative=wine, player_input="sigo o rastro até a cerca", mentions=[PC])["PC_ITEM"])

    def test_exposed_body_is_narrated_from_the_sheet(self):
        """Achado klein_caelwyn T000067 ('branca e comprida como uma vela'): em turno 'nudez', a prosa usa o corpo gravado
        em profile.body de cada NPC envolvido (policies/content.md §2), não um contorno genérico."""
        elsa = character("npc_elsa", name="Elsa", location="loc_vila", birth=(420, "verao", 3))
        elsa["profile"]["body"] = "seios fartos e pesados, sardas castanhas de 2 mm descendo pelo colo até o ventre, quadris largos, cicatriz de queimadura rosada de 4 cm no antebraço"
        self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_elsa.json", elsa)])
        scene = dict(intent={"type": "social.intimacy", "targets": ["npc_elsa"]}, content_flags=["nudez"], player_input="espero",
                     mentions=[PC, "npc_elsa"])
        vague = GOOD.replace("A trilha some", "Elsa se despiu, bonita e branca como uma vela. A trilha some")
        self.assertFalse(self.audit(narrative=vague, **scene)["BODY_SHOWN"])
        # o beat 'sexual' despe como 'nudez' (decisão do autor, 2026-10-22; o T000067 era 'sexual' e escapou)
        yes = {"npc": "npc_elsa", "decision": "quer", "consent": True, "uses_knowledge": [], "perceived": []}
        self.assertFalse(self.audit(narrative=vague, **dict(scene, content_flags=["sexual"], npc_decisions=[yes]))["BODY_SHOWN"])
        real =GOOD.replace("A trilha some", "Elsa se despiu: as sardas desciam pelo colo até o ventre, os seios fartos e pesados, "
                                             "e a cicatriz de queimadura brilhava no antebraço. A trilha some")
        self.assertTrue(self.audit(narrative=real, **scene)["BODY_SHOWN"])
        # pedido do autor: a descrição inteira entra, não um pedaço; 3 palavras da ficha e o resto pulado reprova
        half = GOOD.replace("A trilha some", "Elsa se despiu: seios fartos e pesados. A trilha some")
        self.assertFalse(self.audit(narrative=half, **scene)["BODY_SHOWN"])

    def test_persist_before_narrating(self):
        """Rodada 2 (88334ff:dev/medicao_narracao.md): a barqueira de trança loira descrita um turno antes de existir, e a
        multidão dizendo o epíteto antes do feito — a máquina só via o turno isolado."""
        early = ("Na margem, uma barqueira alta, de trança loira até a cintura, larga o remo.\n\n"
                 "— É ele — sussurra alguém. — O que segurou o rio.\n\n" + MENU_TXT)
        first = self.play(menu=MENU, narrative=early, player_input="olho a margem")["turn"]
        clean = self.play(menu=MENU, narrative=GOOD, player_input="sigo o rastro")["turn"]
        sig = character("npc_sigrun", name="Sigrun", location="loc_vila")
        sig["profile"]["appearance"] = "alta, ombros largos de remadora, trança loira até a cintura, cicatriz branca de 2 cm no queixo"
        feat = {"type": "world", "summary": "Ana segura o rio", "actors": [PC], "location": "loc_vila", "witnesses": ["npc_bruno"], "importance": 7}
        self.play(intent={"type": "creation.npc"}, events=[feat], menu=MENU, narrative=GOOD, state_changes=[
            create("rules", "entities/characters/npc_sigrun.json", sig),
            {"by": "world", "op": "set", "file": "world/fame.json", "path": "regions",
             "value": {"loc_vila": {"renome": 20, "reputacao": 70, "epithets": ["o que segurou o rio"]}}}])
        rep = {t["turn"]: {ch["code"]: ch for ch in t["checks"]} for t in narration.audit(self.reopen())["turns"]}
        self.assertFalse(rep[first]["PERSIST_FIRST"]["ok"])
        self.assertIn("npc_sigrun", rep[first]["PERSIST_FIRST"]["note"])
        self.assertIn("o que segurou o rio", rep[first]["PERSIST_FIRST"]["note"])
        self.assertTrue(rep[clean]["PERSIST_FIRST"]["ok"])

    def test_unregistered_name_in_prose(self):
        """Achado klein_caelwyn T000007: "Tobi da estrebaria" citado sem ficha; o MENTION_UNREGISTERED só lê a lista
        'mentions' que o GM declara. Agora a prosa é lida: nome com maiúscula fora do começo de frase e sem registro."""
        tobi = ("O vento traz cheiro de chuva e de fumaça de lenha.\n\n"
                "Bruno aponta o estábulo. — Quem viu foi o Tobi, da estrebaria. Pergunte a Carla também.\n\n"
                "A trilha some na lama perto da cerca velha.\n\n" + MENU_TXT)
        res = self.play(menu=MENU, narrative=tobi, player_input="procuro quem viu")
        warned = [w["message"] for w in res["warnings"] if w["code"] == "NAME_UNREGISTERED"]
        self.assertTrue(warned and "Tobi" in warned[0] and "Carla" not in warned[0], warned)
        clean = ("Ninguém responde. A Excelência da vila manda chamar Bruno, e Lady Carla espera na porta.\n\n"
                 "Bruno dá de ombros. — Amanhã, então.\n\nA chuva engrossa.\n\n" + MENU_TXT)
        res = self.play(menu=MENU, narrative=clean, player_input="espero")
        self.assertNotIn("NAME_UNREGISTERED", {w["code"] for w in res["warnings"]})

    def test_work_title_fixed_in_the_state_is_not_an_unregistered_name(self):
        """Achado giraud_ashton T000006: «Jardim» (O Jardim dos Doces Pecados, o livro do PC) avisava NAME_UNREGISTERED, e
        título de obra não tem ficha onde morar como alias. O que o 📌 Fixo do PC, um fato ou um rumor já nomeia é conhecido."""
        prose = ("Bruno ergue o livro contra a luz.\n\nNa praça, Bruno lê o Jardim em voz alta, e o padre fecha a janela.\n\n"
                 + MENU_TXT)
        res = self.play(menu=MENU, narrative=prose, player_input="escuto")
        self.assertIn("Jardim", " ".join(w["message"] for w in res["warnings"] if w["code"] == "NAME_UNREGISTERED"))
        res = self.play(menu=MENU, narrative=prose, player_input="escuto de novo",
                        facts=[{"statement": "O Jardim dos Doces Pecados corre de mão em mão na vila", "about": ["loc_vila"]}])
        self.assertNotIn("NAME_UNREGISTERED", {w["code"] for w in res["warnings"]})

    def test_name_in_a_recorded_schedule_is_not_unregistered(self):
        """DEV-20261129-01 (giraud T000067): 'Lene', a mentira do Aldric no texto do agendado, avisava NAME_UNREGISTERED a
        cada 📅 do cabeçalho (16 turnos). O texto de um schedule gravado é conhecido, como fato e rumor."""
        prose = "📍 Vila · 📅 Bruno conta na praça que o ladrão era a Lene (amanhã)\n\nA chuva engrossa.\n\n" + MENU_TXT
        res = self.play(menu=MENU, narrative=prose, player_input="espero")
        self.assertIn("Lene", " ".join(w["message"] for w in res["warnings"] if w["code"] == "NAME_UNREGISTERED"))
        self.play(state_changes=[op("world", "append", "agent_state/world.json", "scheduled", {
            "id": "SCH0009", "day": self.reopen().today() + 1, "status": "pending", "agenda": True,
            "description": "Bruno conta na praça que o ladrão era a Lene",
            "event": {"type": "social", "summary": "Bruno mente na praça", "location": "loc_vila", "importance": 3}})])
        res = self.play(menu=MENU, narrative=prose, player_input="espero de novo")
        self.assertNotIn("NAME_UNREGISTERED", {w["code"] for w in res["warnings"]})

    def test_name_inside_a_carried_item_is_not_unregistered(self):
        """DEV-20261202-SL-23 (klein T000073): 'Jun' (Seo Jun, morto) está no name da licença que o PC carrega; o nome
        dentro de item que uma ficha carrega é conhecido, como o do fato e do agendado."""
        prose = "📍 Vila\n\nBruno vira a licença de Jun na mão e a devolve.\n\nA chuva engrossa.\n\n" + MENU_TXT
        res = self.play(menu=MENU, narrative=prose, player_input="olho")
        self.assertIn("Jun", " ".join(w["message"] for w in res["warnings"] if w["code"] == "NAME_UNREGISTERED"))
        self.play(state_changes=[op("rules", "append", f"entities/characters/{PC}.json", "inventory.carried",
                                    {"id": "item_licenca_jun", "name": "Licença de caçador de Seo Jun, morto", "qty": 1, "weight_kg": 0.01})])
        res = self.play(menu=MENU, narrative=prose, player_input="olho de novo")
        self.assertNotIn("NAME_UNREGISTERED", {w["code"] for w in res["warnings"]})

    def test_portrait_family_refuses_and_chest_office_warns(self):
        """Recado nº 39 B (dante: cicatriz em 10 de 19 fichas; a aréola da curtidora 'como casca de carvalho' e da vendedora de
        cebola 'como casca de cebola roxa'): a ficha nova de famílias acima de 1/4 da mesa é recusada (PORTRAIT_COMMON); a
        comparação pelo ofício avisa. O objeto repetido na mesa não avisa mais (recado nº 40 A: o aviso empurrava para outro)."""
        c = self.reopen()
        hand = dict(CHEST, size="cada um maior que a mão aberta de um homem", areolae="largas como uma moeda, rosadas")
        for i in range(8):
            npc = character(f"npc_m{i}", name=f"Mara{i}", location="loc_vila")
            npc["profile"].update(marks=[f"sarda no ombro de M{i}", f"cicatriz no queixo de M{i}"], chest=dict(hand), body="pele clara")
            c.write_now(f"entities/characters/npc_m{i}.json", npc)

        def born(cid, marks, chest):
            npc = character(cid, name="Elsa", location="loc_vila")
            npc["profile"].update(build="1,70 m, forte", marks=marks, chest=chest, body="pele clara")
            return dict(intent={"type": "meta.ledger"}, state_changes=[create("rules", f"entities/characters/{cid}.json", npc)])
        self.assert_refused("PORTRAIT_COMMON", **born("npc_elsa", ["sarda no nariz", "cicatriz na mão"], dict(hand)))
        res = self.play(**born("npc_elsa", ["anel de cobre no polegar", "voz rouca de fumo"], dict(hand)))
        self.assertNotIn("CHEST_COMPARISON_COMMON", [w["code"] for w in res["warnings"]])
        res = self.play(**born("npc_anke", ["mãos manchadas de casca de carvalho", "voz grave"],
                               dict(CHEST, size="cada um do tamanho de uma tigela funda", areolae="como casca de carvalho molhada")))
        self.assertIn("PORTRAIT_OFFICE", [w["code"] for w in res["warnings"]])
        from engine.portrait import office_words  # achado dante T000262: o verbo da marca não é o ofício
        self.assertEqual(office_words({"body": "pelos cor de cobre entre as pernas",
                                       "marks": ["o avental de couro cobre o peito porque a faísca queima"]}), set())

    def test_portrait_copy_refuses_the_sheet_the_last_scene_and_the_ruler(self):
        """Recado nº 40 B (o autor, 2026-11-09: «25 cm» e «melões pequenos» não geram visual; o vício é repetir a mesma coisa):
        a prosa reescreve o corpo a cada cena. PORTRAIT_COPY recusa 5+ trechos de 5 palavras iguais à ficha (a Liesel do
        T000259 da dante, 12, descrita antes do nome), iguais às frases do corpo dela na última aparição e a régua (cm) na
        prosa; na primeira aparição da adulta do attracted_to com as marcas do corpo, só os seios nomeados (PORTRAIT_FIRST_LOOK). Os dois parágrafos do DEV
        (fixture, nunca regra) passam."""
        c = self.reopen()
        pc = c.character(PC)
        pc["profile"]["desire"] = {"attracted_to": ["f"]}  # a adulta do attracted_to com as marcas do corpo (leva 355)
        c.write_now(f"entities/characters/{PC}.json", pc)
        liesel = character("npc_liesel", name="Liesel", location="loc_vila", birth=(410, "verao", 3), body="pele clara")
        liesel["profile"].update(body_scale={"seio": "muito_grande"}, build=(
            "1,72 m, magra de cintura e de ombros largos de quem puxou arado; seios pesados e altos, que tomam a frente inteira "
            "do corpete de couro amarrado, que ele mal segura, e que balançam no passo comprido dela pelo sulco; quadril estreito"),
            chest=dict(CHEST, shape="altos e pesados, de base larga, que tomam a frente inteira do corpete de couro amarrado e "
                                    "balançam no passo comprido dela pelo sulco",
                       size="extremamente grandes para o corpo magro de lavradora: cada um passa da mão aberta de um homem, e "
                            "as duas mãos juntas não cobrem um só"))
        c.write_now("entities/characters/npc_liesel.json", liesel)
        meet = dict(intent={"type": "social.talk", "targets": ["npc_liesel"]}, menu=MENU, mentions=[PC, "npc_liesel"],
                    scene={"present": [PC, "npc_bruno", "npc_carla", "npc_liesel"]})
        t259 = ("Uma mulher para junto da capela, de uns 40 anos. É meia-elfa, de 1,72 m. É magra de cintura e larga de ombros, "
                "de quem puxou arado. Os seios, altos e pesados, de base larga, extremamente grandes para o corpo magro de "
                "lavradora, tomam a frente inteira do corpete de couro amarrado, que mal os segura: cada um passa da mão aberta "
                "de um homem. Liesel não sorri.")
        sun = ("Liesel, de uns 40 anos e 1,72 m, para junto da capela. O vestido foi cortado para uma mulher menor. Do pescoço "
               "à cintura, a lã é obrigada a fazer uma curva que a costureira não previu: os botões do peito esticam as casas. "
               "Os seios são altos e largos, tomam o peito dela de um braço ao outro, e quando ela se curva para pegar a caneca "
               "o pano desce junto, pesado, e demora um instante para assentar.")
        dark = ("Liesel volta à noite. Sem o corpete, eles descem e se abrem para os lados. A lareira pega só a borda de cada um, "
                "uma meia-lua laranja na pele, e o resto fica no escuro; quando ela respira, a sombra entre os dois se fecha e abre.")
        end = "\n\n" + MENU_TXT
        self.assert_refused("PORTRAIT_FIRST_LOOK", narrative="Liesel, de uns 40 anos e 1,72 m, não sorri." + end, **meet)
        self.assert_refused("PORTRAIT_COPY", narrative=t259 + end, **meet)
        plural = ("Liesel, de uns 40 anos e 1,72 m, para junto da capela. Os seios, extremamente grande para os corpos magros de lavradoras, cada um passa "
                  "das mãos abertas de uns homens.")  # a ficha com o número trocado (AC-20261112-02, a Mila do don T000069)
        self.assert_refused("PORTRAIT_COPY", narrative=plural + end, **meet)
        self.assert_refused("PORTRAIT_COPY", narrative=sun.replace("tomam o peito", "uns 25 cm cada, tomam o peito") + end, **meet)
        self.play(narrative=sun + end, **meet)
        self.assert_refused("PORTRAIT_COPY", narrative="Liesel volta. " + sun.split(". ", 1)[1] + end, **meet)
        self.play(narrative=dark + end, **meet)

    def test_declared_pc_speech_is_direct_speech(self):
        """O autor (don_asura T000008): «Don deveria conversar, não você dizer que ele ditou, ele fez a piada». Entrada com
        vocativo ou aspas pede o PC falando em travessão (PC_SPEECH_INDIRECT); ação sem fala passa sem travessão."""
        said = "Bom dia, Bruno. Me mostra esse rastro?"
        self.assert_refused("PC_SPEECH_INDIRECT", player_input=said, menu=MENU, mentions=[PC, "npc_bruno"],
                            narrative="Ele cumprimenta Bruno e pede o rastro.\n\nBruno aponta a cerca.\n\n" + MENU_TXT)
        self.play(player_input=said, menu=MENU, mentions=[PC, "npc_bruno"],
                  narrative="— Bom dia, Bruno. Me mostra esse rastro?\n\nBruno aponta a cerca.\n\n" + MENU_TXT)
        self.play(player_input="sigo o rastro até a cerca", menu=MENU, mentions=[PC, "npc_bruno"], narrative=GOOD)
        for act in ("Instalo a cópia no baú de Bruno, alinhando o eixo com cuidado", "Avanço até Bruno, seguro-o com um braço",
                    "Extraio o lobo como nomeado, como Bruno, o Lobo, e volto ao andar"):  # DEV-20261210-NR-02: o nome dado
            self.play(player_input=act, menu=MENU, mentions=[PC, "npc_bruno"], narrative=GOOD)  # leva E LE-01: complemento
        # DEV-20261122-07 (giraud T000027, «No meio do caminho, Giraud compra»): o nome do PC é 3ª pessoa, não vocativo
        self.play(player_input="No meio do caminho, Ana compra pão e queijo para levar à vila", menu=MENU,
                  mentions=[PC, "npc_bruno"], narrative=GOOD)
        self.assert_refused("PC_SPEECH_INDIRECT", player_input="Calma, Bruno, segura a corda comigo", menu=MENU,
                            mentions=[PC, "npc_bruno"], narrative=GOOD)
        # achado shaka T000022: o nome depois da vírgula, com verbo, é sujeito («ou seja, Kakashi pode me achar»), e na lista também
        for act in ("Jogo as shuriken escondido, em nível genin, ou seja, Bruno pode me achar",
                    "Sentar com Ana, Bruno e o ferreiro e ouvir o fim do relato"):
            self.play(player_input=act, menu=MENU, mentions=[PC, "npc_bruno"], narrative=GOOD)
        # achado shaka T000095: a lista de nomes no pedido de ritmo é sujeito, não chamado
        self.play(player_input="O Mestre pode seguir e me parar se Bruno, Ana e o ferreiro falarem algo de importância",
                  menu=MENU, mentions=[PC, "npc_bruno"], narrative=GOOD)
        self.assert_refused("PC_SPEECH_INDIRECT", player_input="É uma boa oferta, Bruno Lobo. Aceito", menu=MENU,
                            mentions=[PC, "npc_bruno"], narrative=GOOD)

    def test_speech_verb_is_declared_speech_and_silent_pc_gets_a_line(self):
        """DEV-20261123-03 (o autor, giraud T000039 e T000040: «falar com um mudo é de fuder»): o verbo de fala sem aspas
        («avisar o Bruno que…») pede o PC em travessão, e o recado contado na prosa recusa; NPC que fala com o PC calado no
        fim do turno pede no menu uma opção com a fala dele (PC_SILENT_MENU, aviso)."""
        said = "Avisar o Bruno que o rastro segue até o vau velho da cerca"
        kw = dict(player_input=said, menu=MENU, mentions=[PC, "npc_bruno"])
        told = "Ana chama Bruno com dois dedos. O recado sai curto: o rastro segue até o vau velho da cerca.\n\n"
        self.assert_refused("PC_SPEECH_INDIRECT", narrative=told + "— Já vou — diz Bruno.\n\n" + MENU_TXT, **kw)
        self.assert_refused("PC_SPEECH_INDIRECT", narrative="Bruno aponta a cerca.\n\n" + MENU_TXT, **kw)
        self.play(narrative="— Bruno. O rastro segue até o vau velho, depois da cerca.\n\nBruno assente.\n\n" + MENU_TXT, **kw)
        # DEV-20261125-01 (giraud T000057): o cabeçalho 📍/🕰️/📅 com as palavras do recado não é o recado contado
        head = "📍 Vila · 🕰️ Dia 1, tarde · 📅 Bruno leva o rastro que segue até o vau velho da cerca (hoje)\n\n"
        self.play(narrative=head + "— Bruno. O rastro segue até o vau velho, depois da cerca.\n\nBruno assente.\n\n" + MENU_TXT, **kw)
        self.play(player_input="Sigo o rastro sem dizer nada a Bruno", menu=MENU, mentions=[PC, "npc_bruno"], narrative=GOOD)
        # achado shaka T000095: «o Bruno vem falar com a Ana» é a fala dele ao PC, não a do PC; o PC no recado ainda é fala
        self.play(player_input="Sigo o rastro. Me pare se o Bruno vier falar com a Ana", menu=MENU, mentions=[PC, "npc_bruno"],
                  narrative=GOOD)
        self.assert_refused("PC_SPEECH_INDIRECT", player_input="Avisar o Bruno que a Ana volta amanhã cedo para a cerca", menu=MENU,
                            mentions=[PC, "npc_bruno"], narrative=GOOD)
        # DEV-20261210-NR-01 (klein T000188): «responder … e ir ao posto assinar o relatório» é fala e ação; a cena da ação
        # com as palavras dela não é o recado contado
        self.play(player_input="Responder ao Bruno e ir ao posto da guarda assinar o relatório da cerca", menu=MENU,
                  mentions=[PC, "npc_bruno"],
                  narrative="— Já vou, Bruno.\n\nNo posto da guarda, Bruno estende o relatório da cerca para assinar.\n\n" + MENU_TXT)
        self.play(player_input="Agradecer (OOC: e avisar o autor do placar)", menu=MENU, mentions=[PC, "npc_bruno"],
                  narrative="— Obrigada, Bruno.\n\nBruno ri.\n\n" + MENU_TXT)
        quiet = "Bruno para na cerca.\n\n— Vai querer seguir ou voltar? A chuva vem.\n\n" + MENU_TXT
        res = self.play(player_input="Sigo o rastro até a cerca", menu=MENU, mentions=[PC, "npc_bruno"], narrative=quiet)
        self.assertIn("PC_SILENT_MENU", [w["code"] for w in res["warnings"]])
        menu = {**MENU, "options": MENU["options"][:4] + ["— Segue. Chuva não apaga rastro."]}
        res = self.play(player_input="Sigo o rastro até a cerca", menu=menu, mentions=[PC, "npc_bruno"], narrative=quiet)
        self.assertNotIn("PC_SILENT_MENU", [w["code"] for w in res["warnings"]])

    def test_group_question_is_answered_by_who_leads_the_group(self):
        """shaka T000085 (o jogador, recorrente): «Time 7. Aceitam a missão?» é do sensei; o PC_SILENT_MENU empurrava o PC
        a responder pelo time. Pergunta ao grupo sem o PC líder (facção com leader = PC) → GROUP_QUESTION, menu sem fala;
        com o PC líder, a vez é dele (PC_SILENT_MENU)."""
        asked = "Bruno para na cerca.\n\n— Vocês vão seguir ou voltar? A chuva vem.\n\n" + MENU_TXT
        kw = dict(player_input="Sigo o rastro até a cerca", menu=MENU, mentions=[PC, "npc_bruno"], narrative=asked)
        codes = [w["code"] for w in self.play(**kw)["warnings"]]
        self.assertIn("GROUP_QUESTION", codes)
        self.assertNotIn("PC_SILENT_MENU", codes)
        self.play(intent={"type": "meta.config"},
                  state_changes=[op("world", "set", "entities/factions/fac_guarda.json", "leader", PC)])
        codes = [w["code"] for w in self.play(**kw)["warnings"]]
        self.assertIn("PC_SILENT_MENU", codes)
        self.assertNotIn("GROUP_QUESTION", codes)

    def test_height_on_the_sheet_and_age_and_height_on_the_first_look(self):
        """Recado nº 39 A (o autor: falta muitas vezes a altura e, principalmente, a idade; na dante, a idade saía em 9 de 30
        primeiras aparições e a altura em 8; 16 de 43 fichas adultas sem altura): o build abre com a altura em metro
        (PORTRAIT_HEIGHT), e a primeira aparição com o PC traz idade e altura na prosa (PORTRAIT_FIRST_LOOK)."""
        elsa = character("npc_elsa", name="Elsa", location="loc_vila", birth=(420, "verao", 3))
        elsa["profile"]["build"] = "forte, ombros largos"
        self.assert_refused("PORTRAIT_HEIGHT", intent={"type": "meta.ledger"}, state_changes=[create("rules", "entities/characters/npc_elsa.json", elsa)])
        elsa["profile"]["build"] = "1,70 m, forte, ombros largos"
        self.play(intent={"type": "meta.ledger"}, state_changes=[create("rules", "entities/characters/npc_elsa.json", elsa)])
        self.assertIn("(npc_elsa, 29 anos, 1,70 m)", memory.npc_head(self.reopen(), "npc_elsa"))
        self.assert_refused("PORTRAIT_HEIGHT", intent={"type": "meta.ledger"},
                            state_changes=[op("rules", "set", "entities/characters/npc_elsa.json", "profile.build", "forte")])
        meet = dict(intent={"type": "social.talk", "targets": ["npc_elsa"]}, menu=MENU, mentions=[PC, "npc_elsa"],
                    scene={"present": [PC, "npc_bruno", "npc_carla", "npc_elsa"]})
        self.assert_refused("PORTRAIT_FIRST_LOOK", narrative="Elsa entra e acena.\n\n" + MENU_TXT, **meet)
        # o retrato antes do nome conta, e a idade por extenso também (DEV-20261115-03, don_asura T000158: «— Gerd» depois)
        self.play(narrative="Entra uma mulher de vinte e nove anos, beirando os 30, quase da altura de Bruno.\n\n— Sou a Elsa "
                            "— diz, e acena.\n\n" + MENU_TXT, **meet)
        self.play(narrative="Elsa acena de novo.\n\n" + MENU_TXT, **meet)  # só a primeira aparição

    def test_giant_height_counts_on_the_sheet_and_in_the_prose(self):
        """Naruto-04 (shaka_tenshinkage T000002: a Kurama de 70 m recusada por PORTRAIT_HEIGHT): a altura com mais de um dígito
        antes da vírgula, ou sem decimal, vale na ficha e na prosa; '10 mil' não é altura."""
        from engine import portrait
        from engine.apply_narrative import HEIGHT_SAID
        self.assertEqual([portrait.height_of({"build": b}) for b in ("70 m em pé", "12,5 m, quatro braços", "1,70 m", "forte, 10 mil ryō")],
                         ["70 m", "12,5 m", "1,70 m", None])
        self.assertTrue(HEIGHT_SAID.search("a raposa se ergue, 70 m de pelo"))
        elsa = character("npc_elsa", name="Elsa", location="loc_vila", birth=(420, "verao", 3))
        elsa["profile"]["build"] = "70 m em pé, nove caudas"
        self.play(intent={"type": "meta.ledger"}, state_changes=[create("rules", "entities/characters/npc_elsa.json", elsa)])
        self.assertIn("(npc_elsa, 29 anos, 70 m)", memory.npc_head(self.reopen(), "npc_elsa"))

    def test_skin_mark_needs_size_and_named_color(self):
        """Achado don_asura (2026-11-11): «uma pinta escura no alto do seio esquerdo» virou borrão na IA de imagem; com o
        tamanho e a cor com nome leu como sinal. MARK_VAGUE recusa a marca nova sem eles, não cobra a antiga que o lote não
        mexeu, e avisa a ficha antiga quando a pessoa aparece (rules/narration.json#portrait.mark_detail)."""
        vague = "1,62 m, cheia; pele muito branca e lisa, com uma pinta escura no alto do seio esquerdo"
        good = ("1,62 m, cheia; pele muito branca e lisa, com uma pinta castanha do tamanho de uma cabeça de alfinete no alto "
                "do seio esquerdo; o rubor pinta de rosa o pescoço")
        elsa = character("npc_elsa", name="Elsa", location="loc_vila")
        elsa["profile"]["build"] = vague
        meta = {"intent": {"type": "meta.ledger"}}
        self.assert_refused("MARK_VAGUE", state_changes=[create("rules", "entities/characters/npc_elsa.json", elsa)], **meta)
        elsa["profile"]["build"] = good
        self.play(state_changes=[create("rules", "entities/characters/npc_elsa.json", elsa)], **meta)
        self.assert_refused("MARK_VAGUE", state_changes=[op("rules", "set", "entities/characters/npc_elsa.json", "profile.marks",
                                                             ["sardas no nariz", "a voz rouca (teste)"])], **meta)
        self.play(state_changes=[op("rules", "set", "entities/characters/npc_elsa.json", "profile.marks",
                                    ["sardas castanho-claras de 1 a 2 mm no nariz", "a voz rouca (teste)"])], **meta)
        path = self.c.path("entities/characters/npc_elsa.json")  # a ficha antiga, de antes da regra
        data = json.loads(path.read_text(encoding="utf-8"))
        data["profile"]["build"] = vague
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
        self.c = self.reopen()
        self.play(state_changes=[op("rules", "set", "entities/characters/npc_elsa.json", "profile.outfit", "vestido azul (teste)")], **meta)
        res = self.play(intent={"type": "social.talk", "targets": ["npc_elsa"]}, menu=MENU, mentions=[PC, "npc_elsa"],
                        narrative="Elsa, uns 29 anos e 1,62 m, acena.\n\n" + MENU_TXT)
        warned = [w["message"] for w in res["warnings"] if w["code"] == "MARK_VAGUE"]
        self.assertTrue(warned and "pinta escura" in warned[0] and "sem o tamanho e a cor com nome" in warned[0], warned)

    def test_homonym_introduced_as_someone_new(self):
        """Achado dante_silbern T000087: 'há um curtidor, Otto' com npc_otto (carroceiro) já em jogo; o NAME_UNREGISTERED
        calava porque o nome existe. NAME_CLASH: apresentado pelo ofício, fora de mentions e sem ficha nova no turno."""
        clash = lambda res: [w["message"] for w in res["warnings"] if w["code"] == "NAME_CLASH"]  # noqa: E731
        text = "Junto ao rio há um curtidor, Davi, que raspa carapaça de monstro.\n\nA chuva engrossa.\n\n" + MENU_TXT
        warned = clash(self.play(menu=MENU, narrative=text, player_input="examino o couro"))
        self.assertTrue(warned and "npc_davi" in warned[0], warned)
        self.assertEqual(clash(self.play(menu=MENU, narrative=text, player_input="examino o couro", mentions=[PC, "npc_davi"])), [])
        twin = character("npc_davi_rio", name="Davi", location="loc_vila")
        res = self.play(intent={"type": "creation.npc"}, menu=MENU, mentions=[PC, "npc_davi_rio"],
                        narrative=text.replace("Davi,", "Davi, uns 40 anos e 1,75 m,"),
                        state_changes=[create("rules", "entities/characters/npc_davi_rio.json", twin)])
        self.assertEqual(clash(res), [])

    def test_names_on_the_sheet_abilities_are_registered(self):
        """Achado klein_caelwyn T000112: 'Jutsushiki Junten: Ao' e 'Jutsushiki Hanten: Aka' são nomes de
        abilities.heritage do Klein, e o NAME_UNREGISTERED os acusava. Nome de técnica, herança e traço da ficha é
        vocabulário registrado (origins.json#heritage.names_are_pc_vocabulary).."""
        power = {"name": "Jutsushiki Hanten: Aka", "effect": "repulsão", "discipline": "agua", "cost": "custo do rank",
                 "rank": "intermediario", "stage": "contida"}
        self.play(intent={"type": "meta.config"}, config={"heritage": "on"}, state_changes=[
            op("rules", "set", f"entities/characters/{PC}.json", "abilities.heritage", [power]),
            op("rules", "append", f"entities/characters/{PC}.json", "abilities.techniques",
               {"name": "Kyoshiki: Murasaki", "mechanics": {"initiative": 1}, "source": "criada:teste"}),
            op("rules", "append", f"entities/characters/{PC}.json", "abilities.traits", {"id": "olhos", "name": "Olhos de Rikugan", "narrative_only": True})])
        text = "Ela solta, sem esforço, o Jutsushiki Hanten, depois o Murasaki e os olhos de Rikugan; atrás, o Zorvath."
        self.assertEqual(narration.unregistered_names(text, narration.name_vocab(self.reopen())), ["Zorvath"])

    def test_removed_trait_and_effect_names_are_registered(self):
        """Achados don_asura T000286 e T000291: 'Degenerado' (traço que o próprio lote remove, sacrificado no Festival) e
        'Reforçada' (de 'Réplica Reforçada', habilidade escrita no effect de um traço novo) caíam no NAME_UNREGISTERED. A
        ficha de antes do lote e o nome com maiúscula no effect do traço são vocabulário de quem os tem."""
        self.play(intent={"type": "meta.config"}, state_changes=[
            op("rules", "append", f"entities/characters/{PC}.json", "abilities.traits",
               {"id": "degenerado", "name": "Degenerado", "narrative_only": True})])
        c = self.reopen()
        rel = f"entities/characters/{PC}.json"
        sheet = c.load_copy(rel)
        sheet["abilities"]["traits"] = [t for t in sheet["abilities"]["traits"] if t.get("id") != "degenerado"]
        sheet["abilities"]["traits"].append({"id": "lorde", "name": "Lorde Desperto", "narrative_only": True,
                                             "effect": "o corpo se refez. Réplica Reforçada: faz um corpo duplo"})
        c.stage(rel, sheet)
        text = "Ela sacrifica o Degenerado; a Réplica Reforçada ergue o corpo, e o Zorvath olha."
        self.assertEqual(narration.unregistered_names(text, narration.name_vocab(c)), ["Zorvath"])

    def test_titles_and_stage_names_are_registered(self):
        """'Viscondessa' (título de nobreza) e 'Vislumbre' (nome de
        estágio de um traço) caíam no NAME_UNREGISTERED. Título de nobreza é termo de tratamento
        (narration.json#honorifics); título da ficha e apelido do traço (aliases) são vocabulário da ficha."""
        self.play(intent={"type": "meta.config"}, state_changes=[
            op("rules", "append", f"entities/characters/{PC}.json", "titles", "Maré Serena", reason="concedido:npc_bruno"),
            op("rules", "append", f"entities/characters/{PC}.json", "abilities.traits",
               {"id": "previsao", "name": "Olho da Previsão", "aliases": ["Vislumbre"], "narrative_only": True})])
        text = "Na sala, a Viscondessa e o Barão esperam; Ana, a Maré Serena, vê pelo Vislumbre o Zorvath chegar."
        self.assertEqual(narration.unregistered_names(text, narration.name_vocab(self.reopen())), ["Zorvath"])

    def test_emoji_and_middle_dot_open_sentence_without_hiding_names(self):
        """AM-20261111-10: símbolo, marca combinante e · abrem frase; nome no meio continua sem registro."""
        vocab = tuple(part - {"restituição", "dia"} for part in narration.name_vocab(self.reopen()))
        self.assertTrue(all(word not in part for word in ("restituição", "dia") for part in vocab))
        for text, expected in (
            ("🪙 Restituição: 4 cobres a Bruno.", []),
            ("📍 Praça · 🕰️ Dia 3, manhã", []),
            ("· Restituição: 4 cobres a Bruno.", []),
            ("🪙 Restituição de Zorvath.", ["Zorvath"]),
            ("Ela fala com Zorvath.", ["Zorvath"]),
        ):
            with self.subTest(text=text):
                self.assertEqual(narration.unregistered_names(text, vocab), expected)

    def test_markdown_line_start_is_sentence_start(self):
        """Achado dante_silbern T000093: carta em citação ('> Proponho recebê-los…') pôs o verbo no NAME_UNREGISTERED.
        Começo de linha depois da marcação (citação, lista, título) é começo de frase; nome no meio da linha segue cobrado."""
        text = "> Proponho recebê-los no dia 16.\n> > Aguardo resposta.\n- Seguem os papéis.\n## Chegada\n> Veio o Zorvath."
        self.assertEqual(narration.unregistered_names(text, narration.name_vocab(self.reopen())), ["Zorvath"])

    def test_nicknames_of_factions_people_and_court_address_are_registered(self):
        """'Vossa Senhoria', o apelido de corte de uma casa
        ('os Cervos') e o apelido de família ('Dan') caíam no NAME_UNREGISTERED. Facção e local têm 'aliases' como a ficha
        (profile.aliases) e o cânone; 'Vossa' é tratamento (narration.json#honorifics)."""
        text = "Ela sorri: sim, Vossa Senhoria. Os Cervos chegaram, Dan, com o Zorvath."
        self.assertEqual(narration.unregistered_names(text, narration.name_vocab(self.reopen())), ["Cervos", "Dan", "Zorvath"])
        self.play(intent={"type": "meta.config"}, state_changes=[
            op("world", "set", "entities/factions/fac_guarda.json", "aliases", ["os Cervos"]),
            op("rules", "set", f"entities/characters/{PC}.json", "profile.aliases", ["Dan"])])
        self.assertEqual(narration.unregistered_names(text, narration.name_vocab(self.reopen())), ["Zorvath"])

    def test_name_of_a_faction_project_is_registered(self):
        """Achado dante_silbern T000146: 'Lichtreich' estava em fac_casa_silbern.imperial_project.name e saiu no
        NAME_UNREGISTERED; o checador lia só name e aliases do topo. Bloco dentro da facção ou do local com nome conta."""
        text = "Ela sorri: o Lichtreich começa aqui, perto do Zorvath."
        self.assertEqual(narration.unregistered_names(text, narration.name_vocab(self.reopen())), ["Lichtreich", "Zorvath"])
        self.play(intent={"type": "meta.config"}, state_changes=[
            op("world", "set", "entities/factions/fac_guarda.json", "imperial_project", {"name": "Lichtreich", "stage": "plano"})])
        self.assertEqual(narration.unregistered_names(text, narration.name_vocab(self.reopen())), ["Zorvath"])

    def test_persist_first_ignores_loose_words(self):
        """Achado klein_caelwyn S0001: 33 turnos acusados porque 3 palavras soltas ("olhos", "cabelo", "veludo") de uma ficha
        futura apareciam em qualquer narração longa. Só a sequência descreve alguém, e não atravessa pontuação."""
        other = ("Margit tinha os olhos castanhos de sempre e o cabelo preso; o gibão do porteiro era verde e de veludo, "
                 "e grisalho só o humor dele.\n\n" + MENU_TXT)
        tid = self.play(menu=MENU, narrative=other, player_input="olho a cozinha")["turn"]
        ulr = character("npc_ulrich", name="Ulrich", location="loc_vila")
        ulr["profile"]["appearance"] = "magro e alto, cabelo grisalho curto, olhos castanhos pequenos, gibão de veludo"
        self.play(intent={"type": "creation.npc"}, menu=MENU, narrative=GOOD,
                  state_changes=[create("rules", "entities/characters/npc_ulrich.json", ulr)])
        rep = {t["turn"]: {ch["code"]: ch for ch in t["checks"]} for t in narration.audit(self.reopen())["turns"]}
        self.assertTrue(rep[tid]["PERSIST_FIRST"]["ok"], rep[tid]["PERSIST_FIRST"]["note"])


class DepthTest(SandboxCase):
    def test_depth_measures_what_the_two_tables_compare(self):
        """Recomendação 1 da pesquisa: a régua das duas mesas. Citação
        válida é K do próprio NPC; mudar humor, intenção ou plano zera a sequência parada; o evento sem o PC conta, e a
        cadência sai no maior intervalo (klein T000213: seis eventos num turno só)."""
        kid = next(i["id"] for i in self.load("knowledge/npc_bruno.json")["items"] if "moleiro" in i["belief"])
        still = {"npc": "npc_bruno", "decision": "acena para Ana", "uses_knowledge": [], "perceived": []}
        self.play(npc_decisions=[still])
        self.play(npc_decisions=[still, dict(still, uses_knowledge=[kid], agent_state={"mood": "desconfiado"})])
        self.play(npc_decisions=[still], events=[{"type": "social", "summary": "Bruno cobra o moleiro", "actors": ["npc_bruno"],
                                                  "location": "loc_vila", "witnesses": [], "importance": 2}])
        rep = narration.depth(self.reopen())
        self.assertEqual((rep["turns"], rep["decisions"], rep["cited"], rep["moved"]), (3, 4, 1, 1))
        self.assertEqual((rep["offstage_events"], rep["offstage_turns"], rep["offstage_widest_gap"]), (1, 1, 2))
        self.assertEqual(rep["static_streaks"], [("npc_bruno", 2)])
        self.assertEqual(narration.depth(self.reopen(), last=1)["decisions"], 1)


class ProseTicTest(SandboxCase):
    """Auditoria don_asura T000106–T000130: «devagar» em todas as narrações (6 no T000119). Variar, não proibir."""

    def codes(self, narrative):
        return [w["code"] for w in self.play(narrative=narrative)["warnings"]]

    def test_phrase_of_every_turn_warns(self):
        for _ in range(3):
            self.assertNotIn("PROSE_TIC", self.codes("Ela se vira devagar."))
        self.assertIn("PROSE_TIC", self.codes("Ela anda devagar."))
        self.assertNotIn("PROSE_TIC", self.codes("Ela anda."))

    def test_many_in_one_turn_and_the_table_list(self):
        self.assertIn("PROSE_TIC", self.codes("Devagar, devagar, ela anda devagar."))
        (self.c.root / "memory").mkdir(exist_ok=True)
        (self.c.root / "memory/narration_dna.md").write_text("# DNA\n\n## Muletas\n- mordendo o lábio\n\n## Vozes\n- x\n",
                                                             encoding="utf-8")
        self.assertIn("PROSE_TIC", self.codes("Mordendo o lábio, mordendo o lábio, mordendo o lábio."))
        self.assertNotIn("PROSE_TIC", self.codes("Ela ri."))


if __name__ == "__main__":
    unittest.main()


class MenuTagTest(SandboxCase):
    """narration.md §6.5 (etiquetas estilo BG3, exceção e não enfeite), agora conferidas no apply (achado klein_caelwyn
    T000081): perícia da tabela com o atributo dela; [Antecedente: <domínio>] só com domínio declarado no config (as 26
    etiquetas [Antecedente] genéricas do histórico); teto de opções etiquetadas por menu (rules/narration.json#menu_tags)."""

    def menu(self, *tagged):
        opts = list(tagged) + [f"Ação simples {i}" for i in range(5 - len(tagged))]
        return {"options": opts, "free": "6. Outra ação (descreva)"}

    def codes(self, *tagged):
        menu = self.menu(*tagged)
        lines = "\n".join(f"{i}. {o}" for i, o in enumerate(menu["options"], 1))
        tid = self.propose(menu=menu, narrative=f"Prosa.\n\n{lines}\n6. Outra ação (descreva)")
        from engine.apply import ValidationFailed, apply_turn
        from engine import turns as turns_mod
        try:
            apply_turn(self.reopen(), tid)
            return []
        except ValidationFailed as exc:
            turns_mod.discard_turn(self.reopen(), tid)
            return exc.report.codes()

    def test_the_word_the_player_banned_never_comes_back_in_the_pcs_mouth(self):
        """DEV-20261202-SL-35 (klein T000043, T000095, T000101: 'tio soa paulista', e o menu pôs 'tio' no Gu Man-sik e 'tia'
        na Sun-hee): a palavra da seção '## Nunca na boca do PC' da DNA recusa o menu que a põe na fala do PC, para
        qualquer pessoa; a ação sem fala e a palavra dentro de outra passam."""
        self.assertEqual(self.codes("Baixar a voz: — Esquece o papel de B, tio."), [])
        (self.c.root / "memory").mkdir(exist_ok=True)
        (self.c.root / "memory/narration_dna.md").write_text(
            "# DNA\n\n## Nunca na boca do PC\n- tio — soa paulista, T000043\n- tia (idem)\n\n## Da mesa\n- x\n", encoding="utf-8")
        self.assertIn("PC_WORD_NEVER", self.codes("Baixar a voz: — Esquece o papel de B, Tio."))
        self.assertIn("PC_WORD_NEVER", self.codes("Responder: — Guarda dois copos, tia… digo, chefe."))
        self.assertEqual(self.codes("Ir à casa do tio da Sun-hee", "Sorrir: — Titia nada, coroa."), [])

    def test_skill_tag_uses_the_attribute_of_the_table(self):
        self.assertIn("MENU_TAG_ATTRIBUTE", self.codes('[Persuasão · INT] "Fica."'))
        self.assertNotIn("MENU_TAG_ATTRIBUTE", self.codes('[Persuasão · CAR] "Fica."'))
        self.assertEqual(self.codes("[Seis Olhos · CON] Ler a sala"), [])  # capacidade, não perícia: fica com o DM

    def test_antecedent_tag_names_a_declared_domain(self):
        self.play(intent={"type": "meta.config"}, config={"origin": "reincarnated_no_patron", "background": {
            "previous_life": "físico", "profile": "especialista", "domains": ["física"]}})
        self.assertIn("MENU_TAG_ANTECEDENT", self.codes("[Antecedente] Explicar a trama"))
        self.assertIn("MENU_TAG_ANTECEDENT", self.codes("[Antecedente: Professor] Explicar a trama"))
        self.assertEqual(self.codes("[Antecedente: física] Explicar a trama"), [])

    def test_soul_echo_speaks_with_the_character_voice(self):
        """Pedido do jogador (klein_caelwyn T000101): reencarnado cuja alma ERA um personagem de outra obra (SM XI-5-A,
        caminho 1: 'Goku com outro nome') fala com a voz dele; a voz chega a todo turno e [Antecedente: Goku] vale como
        etiqueta. Sem essa alma declarada, o nome do personagem não é antecedente (Klein: alma própria, antecedente físico)."""
        bg = {"previous_life": "Son Goku, lutador de outro mundo", "profile": "especialista", "domains": ["artes marciais"]}
        self.play(intent={"type": "meta.config"}, config={"origin": "reincarnated_no_patron", "background": bg})
        self.assertIn("MENU_TAG_ANTECEDENT", self.codes('[Antecedente: Goku] "Você é forte? Vamos lutar!"'))
        self.assert_refused("BACKGROUND_SOUL", intent={"type": "meta.config"}, config={"background": dict(bg, soul={"name": "Son Goku"})})
        soul = {"name": "Son Goku", "work": "Dragon Ball", "voice": "alegre, ingênuo, faminto; quer lutar com o mais forte"}
        self.play(intent={"type": "meta.config"}, config={"origin": "reincarnated_no_patron", "background": dict(bg, soul=soul)})
        self.assertEqual(self.codes('[Antecedente: Goku] "Você é forte? Vamos lutar!"'), [])
        self.assertEqual(self.codes('[Antecedente: Son Goku] "Você é forte? Vamos lutar!"'), [])
        self.assertIn("MENU_TAG_ANTECEDENT", self.codes('[Antecedente: Vegeta] "Verme."'))
        self.assertIn("🎭 Alma de Son Goku (Dragon Ball)", memory.recap_text(memory.recap(self.reopen())))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            cli.main(["turn", "new", str(self.c.root), "--input", "ação de teste"])
        self.assertIn("🎭 Alma de Son Goku (Dragon Ball)", buf.getvalue())

    def test_soul_name_is_registered(self):
        """Achado dante_silbern T000003: o NAME_UNREGISTERED acusava a alma declarada (Yhwach) e o GM a pôs em
        profile.aliases, que não é apelido do PC. O nome da alma (config.background.soul.name, origins.json#soul_echo)
        é vocabulário registrado do PC."""
        text = "A alma de Zorvath Kael acorda inteira; atrás, o Morvane."
        self.assertEqual(narration.unregistered_names(text, narration.name_vocab(self.reopen())), ["Zorvath", "Kael", "Morvane"])
        bg = {"previous_life": "rei de outro mundo", "profile": "especialista", "domains": ["guerra"],
              "soul": {"name": "Zorvath Kael", "work": "Obra Teste", "voice": "majestade calma"}}
        self.play(intent={"type": "meta.config"}, config={"origin": "reincarnated_no_patron", "background": bg})
        self.assertEqual(narration.unregistered_names(text, narration.name_vocab(self.reopen())), ["Morvane"])

    def test_inspired_voice_keeps_own_soul_and_previous_life(self):
        """Pedido do jogador (klein_caelwyn T000101, opção B): alma própria com a personalidade tirada de um personagem
        (Klein: físico de Tóquio com o jeito do Gojo) também declara a voz, sem trocar a vida anterior; a régua diz que a
        alma é própria, e [Antecedente: Gojo] vale."""
        bg = {"previous_life": "físico de Tóquio", "profile": "especialista", "domains": ["física"]}
        soul = {"name": "Satoru Gojo", "work": "Jujutsu Kaisen", "voice": "brincalhão, desleixado, fraco por doce", "kind": "inspirada"}
        self.assert_refused("BACKGROUND_SOUL", intent={"type": "meta.config"},
                            config={"origin": "reincarnated_no_patron", "background": dict(bg, soul=dict(soul, kind="clone"))})
        self.play(intent={"type": "meta.config"}, config={"origin": "reincarnated_no_patron", "background": dict(bg, soul=soul)})
        self.assertEqual(self.codes('[Antecedente: Gojo] "Relaxa. Eu cuido disso."'), [])
        recap = memory.recap_text(memory.recap(self.reopen()))
        self.assertIn("🎭 Voz inspirada em Satoru Gojo (Jujutsu Kaisen), alma própria", recap)
        self.assertNotIn("Alma de Satoru Gojo", recap)

    def test_tagged_options_have_a_ceiling(self):
        cap = self.u.rules("narration")["menu_tags"]["max_tagged"]
        tags = [f"[Persuasão · CAR] fala {i}" for i in range(cap + 1)]
        self.assertIn("MENU_TAGS_MAX", self.codes(*tags))
        self.assertNotIn("MENU_TAGS_MAX", self.codes(*tags[:cap]))

    def test_menu_edge_in_thread_against_pc(self):
        """Achado DON-20261118-05 (don_asura T000235): com a prova de que a Consorte mandou o dragão matar o herdeiro, o rei
        diz 'viva' e o menu só trazia exílio e esperar na cela. Cena de fio against_pc declara a opção mais dura (--edge) ou
        por que nenhuma cabe (--edge-skip); fio sem a marca, turno meta e combate passam."""
        thread = {"id": "thread_atentado", "title": "Quem mandou o dragão", "nature": "aventura", "status": "active",
                  "hook": "alguém mandou o dragão matar o PC", "related": []}
        self.play(intent={"type": "meta.config"}, state_changes=[
            {"by": "gm", "op": "append", "file": "threads.json", "path": "threads", "value": thread}])

        def codes(menu_extra=None, **intent):
            menu = dict(self.menu(), **(menu_extra or {}))
            lines = "\n".join(f"{i}. {o}" for i, o in enumerate(menu["options"], 1))
            tid = self.propose(intent=dict({"type": "social.audiencia", "actor": "pc", "thread": "thread_atentado"}, **intent),
                               menu=menu, narrative=f"Prosa.\n\n{lines}\n6. Outra ação (descreva)")
            from engine.apply import ValidationFailed, apply_turn
            from engine import turns as turns_mod
            try:
                apply_turn(self.reopen(), tid)
                return []
            except ValidationFailed as exc:
                turns_mod.discard_turn(self.reopen(), tid)
                return exc.report.codes()

        self.assertNotIn("MENU_EDGE", codes())  # fio sem a marca: nada muda
        self.play(intent={"type": "meta.config"}, state_changes=[
            {"by": "gm", "op": "set", "file": "threads.json", "path": "threads[id=thread_atentado].against_pc", "value": True}])
        self.assertIn("MENU_EDGE", codes())
        self.assertIn("MENU_EDGE", codes({"edge": 9}))
        self.assertNotIn("MENU_EDGE", codes({"edge": 3}))
        self.assertNotIn("MENU_EDGE", codes({"edge_skip": "a presa ainda não tem rosto"}))
        self.assertNotIn("MENU_EDGE", codes(type="meta.ooc"))
        self.assertNotIn("MENU_EDGE", codes(thread="thread_outro"))
        # com quem atentou, a cena com ele conta mesmo sem o fio; o resto do fio (o pai em toda cena) não
        self.play(intent={"type": "meta.config"}, state_changes=[
            {"by": "gm", "op": "set", "file": "threads.json", "path": "threads[id=thread_atentado].against_pc", "value": ["npc_davi"]}])
        self.assertIn("MENU_EDGE", codes(thread=None, targets=["npc_davi"]))
        self.assertNotIn("MENU_EDGE", codes(thread=None, targets=["npc_bruno"]))
        self.assert_refused("REF", intent={"type": "meta.config"}, state_changes=[
            {"by": "gm", "op": "set", "file": "threads.json", "path": "threads[id=thread_atentado].against_pc", "value": ["npc_ninguem"]}])

    def test_edge_skip_loop_and_who(self):
        """Leva 193 (os dois riscos da 192, decisão do autor): o 2º --edge-skip seguido avisa e o 3º é recusado, um --edge no
        meio zera; fio true cuja revelação é achada no turno avisa para gravar quem atentou, e o recap mostra ⚔️."""
        thread = {"id": "thread_atentado", "title": "Quem mandou o dragão", "nature": "aventura", "status": "active",
                  "hook": "alguém mandou o dragão matar o PC", "related": [], "against_pc": True,
                  "mystery": {"question": "Quem mandou?", "revelations": [{"id": "R1", "text": "foi o Davi"}]}}
        self.play(intent={"type": "meta.config"}, state_changes=[
            {"by": "gm", "op": "append", "file": "threads.json", "path": "threads", "value": thread}])
        self.assertIn("⚔️ contra o PC, ainda sem quem", memory.recap_text(memory.recap(self.reopen())))

        def run(menu_extra, **fields):
            menu = dict(self.menu(), keep=[1, 2, 3, 4, 5], **menu_extra)
            lines = "\n".join(f"{i}. {o}" for i, o in enumerate(menu["options"], 1))
            tid = self.propose(intent={"type": "social.audiencia", "thread": "thread_atentado"}, menu=menu,
                               narrative=f"Prosa.\n\n{lines}\n6. Outra ação (descreva)", **fields)
            from engine.apply import ValidationFailed, apply_turn
            from engine import turns as turns_mod
            try:
                return [w["code"] for w in apply_turn(self.reopen(), tid)["warnings"]]
            except ValidationFailed as exc:
                turns_mod.discard_turn(self.reopen(), tid)
                return exc.report.codes()

        found = [{"by": "gm", "op": "set", "file": "threads.json",
                  "path": "threads[id=thread_atentado].mystery.revelations[id=R1].found", "value": "T000001"}]
        self.assertIn("AGAINST_PC_WHO", run({"edge": 1}, state_changes=found))
        self.assertNotIn("MENU_EDGE_REPEAT", run({"edge_skip": "a presa ainda não tem rosto"}))
        self.assertIn("MENU_EDGE_REPEAT", run({"edge_skip": "a presa ainda não tem rosto"}))
        self.assertIn("MENU_EDGE_LOOP", run({"edge_skip": "a presa ainda não tem rosto"}))
        self.assertNotIn("MENU_EDGE_LOOP", run({"edge": 2}))
        self.assertNotIn("MENU_EDGE_REPEAT", run({"edge_skip": "de novo, depois do --edge"}))
        self.play(intent={"type": "meta.config"}, state_changes=[
            {"by": "gm", "op": "set", "file": "threads.json", "path": "threads[id=thread_atentado].against_pc", "value": ["npc_davi"]}])
        self.assertIn("⚔️ contra o PC: npc_davi", memory.recap_text(memory.recap(self.reopen())))

    def test_menu_piece_records_edge(self):
        """A peça do menu grava --edge e --edge-skip; a do fio, --against-pc (turn add --help)."""
        from engine import turns as turns_mod
        turn = {}
        turns_mod._menu(self.reopen(), turn, turns_mod.piece_parser().parse_args(["menu", "a", "b", "c", "--edge", "2"]))
        self.assertEqual(turn["menu"]["edge"], 2)
        a = turns_mod.piece_parser().parse_args(["thread", "thread_x", "X", "--nature", "aventura", "--hook", "h", "--against-pc"])
        self.assertTrue(a.against_pc)

    def test_menu_never_offers_another_model(self):
        """Leva 183 (autor, 17/11; don_asura T000171): o menu do limiar era corte, corte e «Continuar a cena com outro modelo
        (/externa npc_greta)». O /externa é comando do jogador: o Mestre não o oferece, a cena segue com ele."""
        self.assertIn("MENU_EXTERNAL", self.codes("Continuar a cena com outro modelo (/externa npc_greta)"))
        self.assertIn("MENU_EXTERNAL", self.codes("Seguir com outro agente"))
        self.assertNotIn("MENU_EXTERNAL", self.codes("Deitá-la na cama e seguir, no ritmo dela"))
