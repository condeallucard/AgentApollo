"""O detector de sistema raso (dev/raso.py; DEV-20261216-SL-79) e a regra com teste que diz o que cada grau muda."""
from __future__ import annotations

import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

from support import REPO

spec = importlib.util.spec_from_file_location("raso", REPO / "dev" / "raso.py")
raso = importlib.util.module_from_spec(spec)
spec.loader.exec_module(raso)


class RasoTest(unittest.TestCase):
    def test_each_signal_is_found(self):
        with tempfile.TemporaryDirectory() as tmp:
            camp = Path(tmp)

            def put(rel, data):
                (camp / rel).parent.mkdir(parents=True, exist_ok=True)
                (camp / rel).write_text(json.dumps(data), encoding="utf-8")
            put("campaign.json", {"universe": "solo_leveling", "player_character": "pc_x"})
            put("entities/characters/pc_x.json", {"money": {"copper": 900}})
            put("entities/factions/fac_y.json", {"id": "fac_y", "clocks": [{"id": "lento", "segments": 8, "filled": 1, "cadence_days": 9}]})
            put("world/clock.json", {"absolute_day": 20})
            put("threads.json", {"threads": [{"id": "t1", "title": "A dívida", "status": "active"}]})
            for n in range(42):
                ops = [{"op": "set", "file": "world/fame.json", "path": "regions.loc_x.renome", "value": 10 * n},
                       {"op": "set", "file": "world/fame.json", "path": "regions.loc_x.brilho_inutil", "value": n},
                       {"op": "inc", "file": "entities/characters/pc_x.json", "path": "money.copper", "value": 200 if n else -100}]
                put(f"turns/T{n:06d}.json", {"turn": f"T{n:06d}", "status": "applied", "state_changes": ops, "clock_before": {"absolute_day": n},
                                              "rolls": [{"id": "r9", "skill": "labia", "actor": "npc_a", "degree": "critical_success"}]})
            got = {k[0]: " ".join(v) for k, v in raso.report(camp).items()}
        for signal, word in (("1", "renome"), ("2", "brilho_inutil"), ("3", "copper"), ("4", "company.json"), ("5", "fac_y"), ("6", "labia"), ("7", "t1"),
                             ("8", "ilha"), ("9", "fac_y")):
            self.assertIn(word, got[signal], signal)

    def test_no_new_island_in_the_engine(self):
        """O autor, 2026-12-17: 'o maior problema do RPG são os sistemas rasos'. Sistema novo nasce conversando com dois que já
        existiam; a lista de ilhas de dev/mapa.json só desce."""
        doc = json.loads((REPO / "dev" / "mapa.json").read_text(encoding="utf-8"))
        self.assertEqual(raso.islands(raso.talks()), doc["islands"], "ligue o sistema a outro, ou tire da lista a ilha que deixou de ser")
        self.assertTrue(all(w["a"] in doc["systems"] and w["b"] in doc["systems"] and w["why"] for w in doc["wanted"]))

    def test_a_rule_with_a_test_says_what_the_degree_changes(self):
        """A regra do SL que manda testar alguém diz o que o grau muda, ou aponta a que diz."""
        def walk(x, where):
            if isinstance(x, dict):
                if "test" in x and "dc" in x:
                    said = json.dumps(x, ensure_ascii=False)
                    self.assertTrue("by_degree" in said or "#staff" in said or "crít" in said, where)
                for k, v in x.items():
                    walk(v, f"{where}.{k}")
        for f in (REPO / "universes" / "solo_leveling" / "rules").glob("*.json"):
            walk(json.loads(f.read_text(encoding="utf-8")), f.stem)


if __name__ == "__main__":
    unittest.main()
