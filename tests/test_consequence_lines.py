"""Recado nº 37 do Designer, Partes A e D (leva 119, 2026-11-08): a linha 🤝 do vínculo que muda e a 💧 do feitiço do PC
conferidas no apply (CONSEQUENCE_LINE), e o rótulo do gosto do PC ao lado da forma na ficha de outro (TASTE_WORD_BARE) e
uma vez por pessoa no trecho da prosa (TASTE_WORD_REPEAT; recado nº 38 A)."""

from __future__ import annotations

import re
import unittest
from unittest import mock

from support import PC, SandboxCase, character, create, op

from engine import dice as dice_mod, magic
from engine.apply import apply_turn
from engine.memory import recap
from engine.validate import validate_campaign

CARLA = "relationships/npc_carla.json"


class Recado39Test(SandboxCase):
    """Recado nº 39 C e F: o menu em que o jogador escreve tudo (dante, 6 de 47 menus com 2+ opções «(escreva…)») e o tesouro
    do domínio que a mesa nunca mostrou (o Vale nasceu com renda 506.250 e a conta não chegou ao jogador)."""

    def test_menu_with_two_write_ins_is_refused(self):
        menu = lambda *o: {"options": list(o), "free": "4. Outra ação (descreva)"}  # noqa: E731
        text = "Liesel espera.\n\n1. a\n2. b\n3. c\n4. Outra ação (descreva)"
        self.assert_refused("MENU_WRITE_IN", narrative=text, menu=menu("Responder a Liesel (escreva o que diz)",
                                                                     "Chamar Magda (diga o que oferece)", "Subir ao Silbern"))
        self.play(narrative=text, menu=menu("— Fique com as chaves, Magda.", "Chamar Magda (diga o que oferece)", "Subir ao Silbern"))

    def test_domain_treasury_line_reaches_the_prose(self):
        dom = {"id": "dom_vale", "nome": "Vale", "escala": "baronia", "populacao": 2500, "capital": "loc_vila", "tesouro_copper": 0,
               "renda_estacao": 506250, "despesa_estacao": 350000, "prosperidade": "mediano",
               "sentimento": {"loc_vila": {"aprovacao": 50, "devocao": 40}}}
        born = dict(intent={"type": "social.politics"}, state_changes=[create("rules", "world/domains/dom_vale.json", dom)])
        said = self.assert_refused("CONSEQUENCE_LINE", narrative="O conde assina.", **born)
        self.play(narrative="O conde assina.\n\n🏛️ Vale: tesouro 0 · renda 506.250 · despesa 350.000 · saldo +156.250/estação", **born)
        from engine.domain import treasury_line
        self.assertEqual(treasury_line(dom), "🏛️ Vale: tesouro 0 · renda 506.250 · despesa 350.000 · saldo +156.250/estação")
        self.assertTrue(said)


class FameLineTest(SandboxCase):
    def test_fame_change_needs_the_line(self):
        """DEV-20261210-SL-70 (klein T000189: o anúncio do rank S pagou o renome sem nada na página; nas cinco mesas, 8 de 17
        turnos com fama calados): a fama que muda pede a linha 📈 com a região; a recusa traz a linha pronta; o meta avisa."""
        fame = lambda v: [op("world", "set", "world/fame.json", "regions.loc_roa", v, reason="sete_potencias:assento 7")]  # noqa: E731
        tid = self.propose(narrative="O arauto lê o nome dela na praça.", state_changes=fame({"renome": 20, "reputacao": 60}))
        with self.assertRaises(Exception) as ctx:
            apply_turn(self.reopen(), tid)
        self.assertIn("FAME_LINE", str(ctx.exception))
        self.assertIn("· renome — → 20 · reputacao — → 60", str(ctx.exception))
        roa = str((self.reopen().location("loc_roa") or {}).get("name"))
        self.play(narrative=f"O arauto lê o nome dela.\n\n📈 {roa} · renome — → 20: a praça inteira ouviu",
                  state_changes=fame({"renome": 20, "reputacao": 60}))
        self.play(narrative="Ninguém fala dela.", state_changes=[op("world", "set", "world/fame.json", "regions.loc_roa.renome", 20)])
        res = self.play(intent={"type": "meta.session"}, resolution="revisão",
                        state_changes=fame({"renome": 25, "reputacao": 60, "epithets": ["a do rio"]}))
        said = " ".join(w["message"] for w in res["warnings"] if w["code"] == "BOND_CHANGED")
        self.assertIn("renome 20 → 25 · epíteto *a do rio*", said)
        # DEV-20261211-SL-71 (klein T000206): a linha ditada passa no ANGLE_QUOTES, com o epíteto em itálico e a região inteira
        tid = self.propose(narrative="A praça repete o apelido.", state_changes=fame({"renome": 30, "reputacao": 60, "epithets": ["a do rio", "a da maré"]}))
        with self.assertRaises(Exception) as ctx:
            apply_turn(self.reopen(), tid)
        line = re.search(r"«(📈 [^»]*)»", str(ctx.exception)).group(1).replace("<o que o mundo ouviu, numa frase>", "a praça repete")
        self.assertIn(f"📈 {roa} · renome 25 → 30 · epíteto *a da maré*", line)
        self.play(narrative=f"A praça repete o apelido.\n\n{line}", state_changes=fame({"renome": 30, "reputacao": 60, "epithets": ["a do rio", "a da maré"]}))


class ConsequenceLineTest(SandboxCase):
    def _bond(self, bond: int) -> None:
        self.play(state_changes=[create("rules", CARLA, {"from": "npc_carla", "edges": [
            {"to": PC, "bond": bond, "attitude": "friendly", "romance": False, "wants": "", "wound": "", "last_scene": None,
             "history": []}]})])

    def _rise(self, **fields) -> dict:
        return dict(state_changes=[op("rules", "inc", CARLA, "edges[to=pc_ana].bond", 1),
                                   op("rules", "append", CARLA, "edges[to=pc_ana].history", {"turn": "T", "change": 1, "why": "teste"})],
                    **fields)

    def test_bond_change_needs_the_line_with_the_level_names(self):
        """Klein: 6 subidas de vínculo em turno de jogo e 0 linhas. A recusa traz a linha pronta; a descida também pede."""
        self._bond(1)
        codes = self.assert_refused("CONSEQUENCE_LINE", **self._rise(narrative="Carla sorri."))
        self.assertEqual(codes.count("CONSEQUENCE_LINE"), 1)
        tid = self.propose(**self._rise(narrative="Carla sorri."))
        with self.assertRaises(Exception) as ctx:
            apply_turn(self.reopen(), tid)
        self.assertIn("🤝 Carla: afinidade → confiança", str(ctx.exception))
        # DON-20261118-01: o nível inventado (don_asura, T000226) não vale como a linha
        self.assert_refused("CONSEQUENCE_LINE", **self._rise(narrative="Carla sorri.\n\n🤝 Carla: afinidade → próximo"))
        self.play(**self._rise(narrative="Carla sorri.\n\n🤝 Carla: afinidade → confiança"))
        self.assert_refused("CONSEQUENCE_LINE", narrative="Carla vira a cara.",
                            state_changes=[op("rules", "inc", CARLA, "edges[to=pc_ana].bond", -1),
                                           op("rules", "append", CARLA, "edges[to=pc_ana].history", {"turn": "T", "change": -1, "why": "x"})])

    def test_review_that_keeps_the_bond_needs_no_line_and_meta_turn_warns(self):
        """O 'fica' (change 0) não pede linha; a revisão do /salvar (meta.session, sem prosa) não recusa: avisa com o 🤝 para o
        fechamento mostrar (rpg-end-session, passo 6)."""
        self._bond(1)
        self.play(narrative="Carla segue igual.", state_changes=[
            op("rules", "append", CARLA, "edges[to=pc_ana].history", {"turn": "T", "change": 0, "why": "nada mudou"})])
        res = self.play(intent={"type": "meta.session"}, resolution="revisão", state_changes=[
            op("rules", "inc", CARLA, "edges[to=pc_ana].bond", 1),
            op("rules", "append", CARLA, "edges[to=pc_ana].history", {"turn": "T", "change": 1, "why": "a revisão"})])
        self.assertIn("🤝 Carla: afinidade → confiança", " ".join(w["message"] for w in res["warnings"] if w["code"] == "BOND_CHANGED"))

    def test_pc_cast_with_cost_needs_the_mana_line(self):
        """Casts do PC sem o 💧: dante 7 de 18 turnos, klein 3 de 11. A recusa traz a linha do primeiro antes ao último depois."""
        tid = self.propose(narrative="A água sobe da mão de Ana.")
        magic.cast_on_turn(self.reopen(), tid, PC, "agua", "iniciante", forma="um jato fino", sem_nome="o teste é do 💧")
        rec = self.reopen().load(f"turns/{tid}.json")["casts"][0]
        with self.assertRaises(Exception) as ctx:
            apply_turn(self.reopen(), tid)
        self.assertIn("CONSEQUENCE_LINE", str(ctx.exception))
        self.assertIn(f"💧 mana {rec['mana_before']} → {rec['mana_after']}", str(ctx.exception))
        c = self.reopen()
        t = c.load_copy(f"turns/{tid}.json")
        c.write_now(f"turns/{tid}.json", dict(t, narrative=f"A água sobe da mão de Ana.\n\n💧 mana {rec['mana_before']} → {rec['mana_after']}"))
        apply_turn(self.reopen(), tid)

    def test_two_casts_chain_the_mana(self):
        """DON-20261118-03 (don_asura T000229): dois casts de 40 saíram 5710→5670 os dois, e a recusa pedia 5710 → 5670 com a
        ficha gravada em 5630."""
        tid = self.propose(narrative="A água sobe duas vezes.")
        for forma in ("um jato fino", "um segundo jato"):
            magic.cast_on_turn(self.reopen(), tid, PC, "agua", "iniciante", forma=forma, sem_nome="o teste é do 💧")
        one, two = self.reopen().load(f"turns/{tid}.json")["casts"]
        self.assertEqual(two["mana_before"], one["mana_after"])
        self.assertEqual(two["mana_after"], one["mana_before"] - one["cost"] - two["cost"])
        with self.assertRaises(Exception) as ctx:
            apply_turn(self.reopen(), tid)
        self.assertIn(f"💧 mana {one['mana_before']} → {two['mana_after']}", str(ctx.exception))


class TasteWordTest(SandboxCase):
    TASTE = {"attracted_to": ["f"], "taste": "mulheres adultas com seios extremamente grandes",
             "taste_words": ["extremamente grande"]}

    def _taste(self, desire: dict) -> None:
        self.play(intent={"type": "meta.config"}, resolution="mesa", state_changes=[
            op("gm", "set", f"entities/characters/{PC}.json", "profile.desire", desire)])

    def test_taste_word_on_another_sheet_comes_only_beside_the_form(self):
        """Recado nº 38 A (o nº 37 D proibia; o autor: «pode usar, só não toda hora»): na ficha nova ou tocada, o rótulo sozinho
        é recusado e ao lado da forma passa. Na dante, as 8 frases do rótulo nas 5 fichas do gosto tinham adjetivo («pesados e
        altos») e nenhuma comparação; a régua de «pelo menos uma forma» não pegaria nenhuma."""
        self._taste(self.TASTE)
        bare = "Larga de ombros, seios extremamente grandes, pesados e altos, que o gibão mal segura"
        self.assert_refused("TASTE_WORD_BARE", state_changes=[op("rules", "set", "entities/characters/npc_carla.json", "profile.build", bare)])
        self.play(state_changes=[op("rules", "set", "entities/characters/npc_carla.json", "profile.build",
                                    "1,80 m, larga de ombros, seios extremamente grandes, cada um maior que a mão aberta, que puxam os "
                                    "ombros dela para trás no passo")])
        self.assertIn("só ao lado da forma", recap(self.reopen())["content_tone"]["desire"])
        c = self.reopen()  # a ficha velha com o rótulo sozinho: o validate avisa até o OOC limpar
        carla = c.load_copy("entities/characters/npc_carla.json")
        carla["profile"]["body"] = bare
        c.write_now("entities/characters/npc_carla.json", carla)
        self.assertIn("TASTE_WORD_BARE", [w["code"] for w in validate_campaign(self.reopen()).warnings])

    def test_taste_word_in_the_prose_once_per_person_in_the_stretch(self):
        """Recado nº 38 A2: na dante, a Tália no T140, T141, T143 e T144 (a mesma noite) e a Frida no T217 a T219; a janela
        de 3 aparições deixa o primeiro e pega os seguintes. A pessoa é a da ficha que casa com o parágrafo."""
        self._taste(self.TASTE)
        self.enterContext(mock.patch.object(dice_mod, "default_rng", lambda sides: sides))  # o d100 no 100: nem nota
        self.play(state_changes=[op("rules", "set", "entities/characters/npc_carla.json", "profile.build",
                                    "1,80 m, larga de ombros, cintura marcada no cinto de couro tacheado, quadris largos")])
        once = "Carla para no balcão, o cinto de couro tacheado marcando a cintura, os seios extremamente grandes subindo com o fôlego."
        self.assert_refused("TASTE_WORD_REPEAT", mentions=["npc_carla"], narrative=once + "\n\nCarla ri, e os seios extremamente grandes balançam.")
        self.play(mentions=["npc_carla"], narrative=once + "\n\n💞 Bruno: d100 100 → nem nota\n💞 Carla: d100 100 → nem nota")  # a primeira vez
        # no trecho passa; o 💞 que rolou neste turno vai à prosa (recado nº 39 I)
        codes = self.assert_refused("TASTE_WORD_REPEAT", mentions=["npc_carla"], narrative="Carla volta com o cinto tacheado frouxo, os seios "
                                                                                          "extremamente grandes contra o avental.")
        self.assertEqual(codes, ["TASTE_WORD_REPEAT"])
        for _ in range(3):  # três aparições sem o rótulo: o trecho acabou
            self.play(mentions=["npc_carla"], narrative="Carla serve a mesa do canto.")
        self.play(mentions=["npc_carla"], narrative=once)

    def test_pc_without_taste_words_changes_nothing_and_validate_asks_for_them(self):
        """A klein não tem profile.desire: nada muda. Com taste e sem taste_words, o validate pede o campo."""
        self.play(narrative="Carla passa, os seios extremamente grandes balançando.")
        self._taste({"attracted_to": ["f"], "taste": "seios extremamente grandes"})
        self.assertIn("TASTE_WORDS_MISSING", [w["code"] for w in validate_campaign(self.reopen()).warnings])


if __name__ == "__main__":
    unittest.main()
