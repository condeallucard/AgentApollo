"""Lacunas da criação de campanha.

Decisões do autor (pop-up de 2026-10-18): 'via' com rótulo para quem contou sem ficha (C1); verdade de mistério com
'@' do turno (C3); data narrada do feito de antes (item 7); o feito de antes visto semeia fama (item 8); teto de turno
de 16 KB e criação em etapas de até 32 KB (106 KB num turno só; o DM se perde em sessão longa).
"""

from __future__ import annotations

import copy
import unittest

from support import PC, SandboxCase, op

from engine import turns as turns_mod
from engine.apply import _check_turn_size, apply_turn
from engine.errors import Report
from engine.validate import validate_campaign

PCF = f"entities/characters/{PC}.json"
MYSTERY = {"question": "Quem leva as carroças pelo bosque?",
           "truth": {"statement": "Os Eurus desviam a prata pelo bosque", "source": "@f0",
                     "means": [{"created": "carroças de fundo falso", "rank": "D", "who": "npc_bruno"}]},
           "revelations": [{"id": "R1", "text": "As rodas vêm carregadas de prata", "paths": ["sulco", "ferreiro", "guarda"]}],
           "open": [{"q": "Para onde vai a prata?", "link": "quem recebe a prata desvia a prata"}]}
POWER = {"name": "Flechas Azuis", "effect": "flechas de mana pura", "discipline": "agua", "cost": "custo do rank",
         "rank": "intermediario", "stage": "inicial"}
FEAT = {"type": "creation", "summary": "Aos 14 anos, Ana derruba os bandidos com flechas azuis", "actors": [PC],
        "witnesses": ["npc_bruno"], "location": "loc_vila", "importance": 6, "happened": "K446, inverno"}


class CreationGapsTest(SandboxCase):
    def creation(self, **fields):
        fields.setdefault("intent", {"type": "creation.world"})
        return self.play(**fields)

    def test_told_by_someone_without_a_sheet(self):
        """C1: 'told' exige 'via'; quem contou e não tem ficha entra como 'fora:<quem>', sem conhecimento próprio."""
        told = {"holder": "npc_carla", "item": {"belief": "Ana é a noiva prometida", "source": "told", "via": "fora:barão, pai de Carla"}}
        self.creation(knowledge_changes=[told])
        self.assertIn("fora:barão, pai de Carla", [i.get("via") for i in self.load("knowledge/npc_carla.json")["items"]])
        for bad in ("fora:", "npc_ninguem"):
            self.assert_refused("REF", intent={"type": "creation.world"},
                                knowledge_changes=[{"holder": "npc_carla", "item": dict(told["item"], via=bad)}])

    def test_mystery_truth_points_to_a_fact_of_the_same_turn(self):
        """C3: truth.source '@f<n>' (facts[n] do turno) ou '@<n>' (events[n]) vira o id que o apply dá
        (rules/checks.json#mystery)."""
        thread = {"id": "thread_bosque", "title": "As carroças do bosque", "nature": "aventura", "status": "active",
                  "hook": "Carroças passam à noite", "related": [], "mystery": copy.deepcopy(MYSTERY)}
        res = self.creation(facts=[{"statement": "Os Eurus desviam a prata pelo bosque", "secret": True}],
                            state_changes=[op("world", "append", "threads.json", "threads", thread)])
        fid = res["assigned"]["facts"][0]
        truth = next(t for t in self.load("threads.json")["threads"] if t["id"] == "thread_bosque")["mystery"]["truth"]
        self.assertEqual(truth["source"], fid)
        self.assertNotIn("MYSTERY_NO_TRUTH", validate_campaign(self.reopen()).warning_codes())
        thread2 = dict(thread, id="thread_dois", mystery=dict(copy.deepcopy(MYSTERY), truth={"statement": "x", "source": "@f3"}))
        self.assert_refused("REF", intent={"type": "creation.world"}, facts=[{"statement": "um fato"}],
                            state_changes=[op("world", "append", "threads.json", "threads", thread2)])

    def test_feat_before_the_campaign_keeps_its_narrated_date(self):
        """Item 7: 'happened' é a data narrada do feito de antes (só em creation.*); o ledger fica no relógio e a
        crônica mostra a data narrada."""
        res = self.creation(events=[dict(FEAT, witnesses=[])])
        self.assertIn("- K446, inverno: Aos 14 anos", self.reopen().load_text("memory/chronicle.md"))
        ev = next(e for e in self.load("events/S0001.json")["events"] if e["id"] == res["assigned"]["events"][0])
        self.assertEqual(ev["happened"], "K446, inverno")
        self.assertIsInstance(ev["day"], int)
        self.assert_refused("EVENT_HAPPENED", events=[dict(FEAT, witnesses=[])])  # em jogo o evento é do relógio

    def test_witnessed_feat_before_the_campaign_seeds_fame(self):
        """Item 8: a liberação vista vira fama (origins.json#heritage.release_stages.*.witnesses_fame); o feito de antes
        que destravou o estágio, com testemunha, grava world/fame.json na criação, como em jogo (HERITAGE_FAME)."""
        self.play(intent={"type": "meta.config"}, config={"heritage": "on"},
                  state_changes=[op("rules", "set", PCF, "abilities.heritage", [dict(POWER, stage="contida")])])
        unlock = op("rules", "set", PCF, "abilities.heritage", [POWER], reason="marco:medio:noite das flechas azuis")
        self.assert_refused("HERITAGE_FAME", intent={"type": "creation.backstory"}, events=[FEAT], state_changes=[unlock])
        fame = op("world", "set", "world/fame.json", "regions", {"loc_vila": {"renome": 10, "reputacao": 50, "epithets": []}})
        self.creation(intent={"type": "creation.backstory"}, events=[FEAT], state_changes=[unlock, fame])
        self.assertEqual(self.char()["abilities"]["heritage"][0]["stage"], "inicial")

    def test_starting_fame_is_born_of_a_feat(self):
        """origins.json#starting_position (decisão do autor, 2026-11-13): a fama de criação nasce de feito de antes ou de
        rumor, como em jogo (FAME_UNSOURCED vale na criação); o número solto é recusado."""
        fame = op("world", "set", "world/fame.json", "regions", {"loc_vila": {"renome": 40, "reputacao": 60, "epithets": []}})
        self.assert_refused("FAME_UNSOURCED", intent={"type": "creation.backstory"}, state_changes=[fame])
        self.creation(intent={"type": "creation.backstory"}, events=[FEAT], state_changes=[fame])
        self.assertEqual(self.load("world/fame.json")["regions"]["loc_vila"]["renome"], 40)

    def test_position_mid_campaign_touches_only_fame_and_domain(self):
        """creation.posicao liga a posição numa mesa que já começou: fama, rumor, domínio e títulos, nunca a ficha
        (POSITION_SCOPE; rules/origins.json#starting_position)."""
        fame = op("world", "set", "world/fame.json", "regions", {"loc_vila": {"renome": 40, "reputacao": 60, "epithets": []}})
        self.assert_refused("POSITION_SCOPE", intent={"type": "creation.posicao"}, events=[FEAT],
                            state_changes=[fame, op("rules", "set", PCF, "stats.attributes.FOR", 20)])
        self.creation(intent={"type": "creation.posicao"}, events=[FEAT], state_changes=[fame])
        self.assertEqual(self.load("world/fame.json")["regions"]["loc_vila"]["renome"], 40)

    def test_turn_size_cap(self):
        """Teto do turno (manifest.json#turn_size_cap): 16 KB no turno comum (2× a mediana da klein_caelwyn), 32 KB por
        etapa da criação; acima, TURN_LARGE (aviso)."""
        big = "A chuva cai sobre a vila. " * 800  # ~20 KB
        warned = lambda res: "TURN_LARGE" in [w["code"] for w in res["warnings"]]
        self.assertTrue(warned(self.play(narrative=big)))
        self.assertFalse(warned(self.play(narrative="A chuva cai.")))
        # a fala do jogador não é texto do GM
        self.assertFalse(warned(self.play(player_input=big, narrative="A chuva cai.")))
        # com a rolagem já no turno, dividir seria rolar de novo: o aviso só pede para enxugar
        def advice(**turn):
            rep = Report()
            _check_turn_size(self.c, {"intent": {"type": "explore.search"}, "narrative": big, **turn}, rep)
            return rep.warnings[0]["message"]
        self.assertIn("duas decisões do jogador num turno se dividem", advice())
        self.assertIn("as rolagens já estão neste turno", advice(oracle=[{"question": "chove?"}]))
        self.assertFalse(warned(self.creation(narrative=big)))
        self.assertTrue(warned(self.creation(narrative=big * 2)))
        # na cena o registro de estado não conta: a montagem honesta não se corta nem se divide (decisão do autor, 2026-10-21)
        record = [{"type": "social", "summary": f"{n}: " + "a vila conversa sobre a chuva " * 30, "actors": [PC],
                   "location": "loc_vila", "importance": 2} for n in range(25)]
        self.assertFalse(warned(self.play(narrative="A chuva cai.", events=record)))
        self.assertTrue(warned(self.creation(narrative=big, events=record)))  # a criação segue contando tudo

    def test_creation_turn_has_no_actor(self):
        """gm/character_creation.md §5: o turno de criação tem intent.actor null (o turn new punha o PC)."""
        tid, _ = turns_mod.new_turn(self.c, "", "creation.npc")
        self.assertIsNone(self.c.load(f"turns/{tid}.json")["intent"]["actor"])
        turns_mod.discard_turn(self.c, tid)
        tid, _ = turns_mod.new_turn(self.reopen(), "olho a vila", "explore.search")
        self.assertEqual(self.reopen().load(f"turns/{tid}.json")["intent"]["actor"], PC)


if __name__ == "__main__":
    unittest.main()
