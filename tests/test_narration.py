"""Auditoria da narração (engine narration): o que a máquina mede na `narrative`.

Regras: policies/narration.md — menu 5 + 1 (SM §38), rolagens visíveis com procedência,
nada de ids/arquivos/ferramentas na prosa, nunca sentir ou decidir pelo PC (SM §38-A),
tamanho pelo registro sem teto rígido, sem recapitular o jogador, nativo sem conceito da
Terra (SM §5-A), consequência mecânica visível, descrição física na primeira aparição
(SM §6), e persistir antes de narrar (AGENTS.md §4): nem pessoa descrita nem epíteto
dito antes de existir no estado. A auditoria não bloqueia o jogo: mede.
"""

from __future__ import annotations

import unittest

from support import PC, SandboxCase, character, create

from engine import narration

MENU = {"options": ["Seguir o rastro", "Voltar à vila", "Falar com Bruno", "Montar guarda", "Dormir"], "free": "6. Outra ação (descreva)"}
MENU_TXT = "1. Seguir o rastro\n2. Voltar à vila\n3. Falar com Bruno\n4. Montar guarda\n5. Dormir\n6. Outra ação (descreva)"
GOOD = ("O vento traz cheiro de chuva e de fumaça de lenha.\n\n"
        "Bruno aponta o rastro com o queixo. — Três homens, um mancando. Foram pro vau.\n\n"
        "A trilha some na lama perto da cerca velha.\n\n" + MENU_TXT)
BAD = ("Você pega a picada e sente medo, porque você sabe que o vau é perigoso.\n"
       "— Isso aqui é mais rápido que um carro — diz Bruno, apontando npc_davi no mapa.")  # um parágrafo só: ralo


class NarrationAuditTest(SandboxCase):
    def audit(self, **fields):
        res = self.play(menu=MENU, **fields)
        return {ch["code"]: ch["ok"] for ch in narration.audit(self.reopen(), [res["turn"]])["turns"][0]["checks"]}

    def test_good_narration_passes(self):
        checks = self.audit(narrative=GOOD, player_input="sigo o rastro até a cerca", mentions=[PC, "npc_bruno"])
        self.assertTrue(all(checks.values()), checks)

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

    def test_bad_narration_is_caught(self):
        checks = self.audit(narrative=BAD, player_input="pego a picada", mentions=[PC, "npc_bruno", "npc_davi"])
        for code in ("MENU", "AGENCY", "NO_IDS", "NO_EARTH", "REGISTER"):
            self.assertFalse(checks[code], code)

    def test_declared_speech_is_not_recap_and_dialogue_has_no_ceiling(self):
        # policies/narration.md §1 (fala declarada em discurso direto) × §2 (não recapitular; sem teto rígido)
        said = "Pode cortar o dinheiro, tio. Eu me viro sozinho."
        talk = "\n\n".join(f"— Fala {i} de Bruno, curta e seca." for i in range(12))
        speech = f"— {said} — Ana cruza os braços.\n\n{talk}\n\n" + GOOD
        checks = self.audit(narrative=speech, player_input=f'"{said}"', mentions=[PC, "npc_bruno"])
        self.assertTrue(checks["NO_RECAP"] and checks["REGISTER"], checks)
        recap = f"Ana diz ao tio que ele pode cortar o dinheiro, que ela se vira sozinho.\n\n" + GOOD
        self.assertFalse(self.audit(narrative=recap, player_input=f'"{said}"', mentions=[PC, "npc_bruno"])["NO_RECAP"])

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

    def test_first_appearance_needs_a_body(self):
        npc = character("npc_elsa", name="Elsa", location="loc_vila")
        npc["profile"]["appearance"] = "ruiva sardenta de tranças longas, avental de ferreira"
        checks = self.audit(intent={"type": "creation.npc"}, narrative=GOOD, state_changes=[create("rules", "entities/characters/npc_elsa.json", npc)],
                            mentions=[PC, "npc_bruno", "npc_elsa"])
        self.assertFalse(checks["FIRST_LOOK"])


    def test_persist_before_narrating(self):
        """Rodada 2 (dev/medicao_narracao.md): a barqueira de trança loira descrita um turno antes de existir, e a
        multidão dizendo o epíteto antes do feito — a máquina só via o turno isolado."""
        early = ("Na margem, uma barqueira alta, de trança loira até a cintura, larga o remo.\n\n"
                 "— É ele — sussurra alguém. — O que segurou o rio.\n\n" + MENU_TXT)
        first = self.play(menu=MENU, narrative=early, player_input="olho a margem")["turn"]
        clean = self.play(menu=MENU, narrative=GOOD, player_input="sigo o rastro")["turn"]
        sig = character("npc_sigrun", name="Sigrun", location="loc_vila")
        sig["profile"]["appearance"] = "alta, ombros largos de remadora, trança loira até a cintura, cicatriz no queixo"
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
        res = self.play(menu=MENU, narrative=tobi, player_input="pergunto quem viu")
        warned = [w["message"] for w in res["warnings"] if w["code"] == "NAME_UNREGISTERED"]
        self.assertTrue(warned and "Tobi" in warned[0] and "Carla" not in warned[0], warned)
        clean = ("Ninguém responde. A Excelência da vila manda chamar Bruno, e Lady Carla espera na porta.\n\n"
                 "Bruno dá de ombros. — Amanhã, então.\n\nA chuva engrossa.\n\n" + MENU_TXT)
        res = self.play(menu=MENU, narrative=clean, player_input="espero")
        self.assertNotIn("NAME_UNREGISTERED", {w["code"] for w in res["warnings"]})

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


if __name__ == "__main__":
    unittest.main()
