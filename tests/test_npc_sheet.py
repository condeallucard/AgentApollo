"""A ficha nova da pessoa (rules/social.json#npc_sheet; decisões do autor de 2026-12-27, P-11): as marcas do corpo e o degrau
da escada pelo dado, a ficha curta e a inteira, o íntimo só em adulta, a escada que só sobe e os gatilhos."""

from __future__ import annotations

import json

from engine import dice as dice_mod
from engine import turns as turns_mod
from engine.campaign import Campaign
from engine.errors import Report
from engine.npc_sheet import validate_sheet
from engine.turns import next_turn_id
from support import BODY, PC, SandboxCase, character, op

PC_FILE = f"entities/characters/{PC}.json"
DRAWS = ["estrangeiro", "mais novo"]


def person(**over) -> dict:
    keys = ("governa", "contradicao", "ferida", "crenca", "quer", "metodo", "teme", "voz", "fio", "quem")
    return {k: f"{k} dela (teste)" for k in keys} | over


def with_pc(**over) -> dict:
    return {"degrau": "nota", "bate": [], "pensa": "acha o PC estranho (teste)", "imagina": "o que ela imagina (teste)",
            "por_degrau": {k: f"{k} (teste)" for k in ("curiosa", "quer", "quer_muito")},
            "primeira_vez": {k: f"{k} (teste)" for k in ("onde", "conduz", "pede", "trava", "destrava")},
            "sozinha": "sozinha (teste)", "esconde": "esconde (teste)", "como_quer": "como quer (teste)"} | over


def trig(n: int, anchored: int, fired: int = 0) -> list:
    out = [{"id": f"G{i}", "horizonte": "meio", "se": "se algo (teste)", "entao": "ela muda (teste)",
            "estado": "disparou" if i < fired else "pendente"} for i in range(n)]
    for t in out[fired:fired + anchored]:
        t["ancora"] = {"kind": "person", "ref": PC}
    return out


class SheetTest(SandboxCase):
    def want(self, car=10):
        self.play(intent={"type": "meta.config"}, resolution="mesa", scene={"present": [PC]}, state_changes=[
            op("gm", "set", PC_FILE, "profile.desire", {"attracted_to": ["f"], "taste": "ruivas", "draws": DRAWS}),
            op("gm", "set", PC_FILE, "stats.attributes.CAR", car)])

    def sheet(self, cid="npc_x", tier="inteira", **prof) -> dict:
        ch = character(cid, body=BODY)
        ch["profile"].update(sheet=tier, person=person(), taste="gosta de quem ri alto (teste)", with_pc=with_pc(),
                             intimate_body="o corpo íntimo (teste)", triggers=trig(4, 2),
                             body_scale={"seio": "grande", "quadril": "medio", "coxas": "medio", "cintura": "fina"})
        ch["profile"].update(prof)
        return ch

    def codes(self, ch) -> list:
        rep = Report()
        validate_sheet(self.reopen(), ch, rep, "teste")
        return rep.codes()

    def born(self, ch, value):
        old = dice_mod.default_rng
        try:
            dice_mod.default_rng = lambda sides: min(value, sides)
            c = self.reopen()
            if c.exists(f"turns/{next_turn_id(c)}.json"):  # o lote da ficha anterior fica proposto: descarta
                turns_mod.discard_turn(c, next_turn_id(c))
            turns_mod.new_turn(self.reopen(), "", "")
            turns_mod.add_pieces(self.reopen(), [["op", "create", ch["id"], json.dumps(ch)], ["set", "intent.type", "creation.npc"]])
        finally:
            dice_mod.default_rng = old
        return {r["kind"]: r for r in dice_mod.read_log(self.reopen().root).values() if r.get("npc") == ch["id"]}

    def test_the_new_sheet_rolls_the_body_and_the_ladder_and_not_the_old_chain(self):
        self.want(10)
        logs = self.born(self.sheet(with_pc=with_pc(bate=[])), 1)
        self.assertEqual(set(logs), {"body_scale", "ladder", "skin_mark"})  # sem desire, interest nem temperament
        self.assertEqual(logs["body_scale"]["marks"], {"seio": "pequeno", "quadril": "pequeno", "coxas": "pequeno", "cintura": "fina"})
        self.assertEqual((logs["ladder"]["band"], logs["ladder"]["cuts"], logs["ladder"]["step"]), (0, [1, 3, 13, 38], "quer_muito"))

    def test_the_ladder_start_reads_the_taste_row_and_the_charisma_band(self):
        """Faixa 0, bate 0: 3% quer ou mais; bate 2+: 10%; o d100 alto é nem_nota (nunca menos de 5%)."""
        self.want(10)
        for n, (bate, value, step) in enumerate([([], 3, "quer"), ([], 4, "curiosa"), (DRAWS, 10, "quer"), (DRAWS, 96, "nem_nota"),
                                                 (DRAWS, 45, "nota")]):
            logs = self.born(self.sheet(f"npc_l{n}", with_pc=with_pc(bate=bate)), value)
            self.assertEqual(logs["ladder"]["step"], step, (bate, value, logs["ladder"]))

    def test_the_ladder_needs_the_pc_draws_rolls_again_once_they_exist_and_the_divine_band_always_notices(self):
        """Naruto-05 (shaka_tenshinkage T000002; autor 2026-12-28): sem os draws do PC a escada rolava toda NPC com bate 0 em
        silêncio. Agora a ficha nova é recusada (DRAWS_MISSING); a rolada antes dos draws rola de novo quando o Mestre grava o
        bate dela, e vale o maior degrau; com o CAR 31+ o pior degrau é nota."""
        from engine.errors import EngineError
        self.play(intent={"type": "meta.config"}, resolution="mesa", scene={"present": [PC]}, state_changes=[
            op("gm", "set", PC_FILE, "profile.desire", {"attracted_to": ["f"], "taste": "ruivas"})])
        with self.assertRaises(EngineError) as err:
            self.born(self.sheet("npc_sem"), 50)
        self.assertIn("DRAWS_MISSING", str(err.exception))
        turns_mod.discard_turn(self.reopen(), next_turn_id(self.reopen()))
        self.assertIn("DRAWS_MISSING", self.validate_codes())
        # a NPC que o rework rolou sem os draws (o registro velho, sem a chave draws)
        dice_mod.append_log(self.reopen().root, {"kind": "ladder", "npc": "npc_velha", "expr": "1d100", "car": 10, "band": 0,
                                                 "bate": 0, "cuts": [1, 3, 13, 38], "total": 90, "step": "nem_nota"})
        self.want(31)
        self.assertNotIn("DRAWS_MISSING", self.validate_codes())
        self.play(intent={"type": "creation.npc"}, resolution="mesa", state_changes=[
            {"by": "gm", "op": "create", "file": "entities/characters/npc_velha.json",
             "value": self.sheet("npc_velha", with_pc=with_pc(degrau="nem_nota", bate=[]))}])
        self.assertEqual([r["step"] for r in dice_mod.read_log(self.reopen().root).values() if r.get("npc") == "npc_velha"
                          and r.get("kind") == "ladder"], ["nem_nota"])  # o dado velho fica até o Mestre gravar o bate
        old = dice_mod.default_rng
        try:
            dice_mod.default_rng = lambda sides: min(1, sides)
            c = self.reopen()
            turns_mod.new_turn(c, "", "")
            turns_mod.add_pieces(self.reopen(), [["op", "set", "npc_velha", "profile.with_pc.bate", json.dumps(DRAWS)],
                                                 ["set", "intent.type", "creation.npc"]])
        finally:
            dice_mod.default_rng = old
        c = self.reopen()
        redo = [r for r in dice_mod.read_log(c.root).values() if r.get("kind") == "ladder" and r.get("npc") == "npc_velha"][-1]
        self.assertEqual((redo["redo_of"], redo["bate"], redo["draws"], redo["step"]), ("nem_nota", 2, 2, "quer_muito"))
        turn = c.load(c.listdir("turns")[-1])
        self.assertIn(("profile.with_pc.degrau", "quer_muito"), [(o.get("path"), o.get("value")) for o in turn["state_changes"]])
        turns_mod.discard_turn(self.reopen(), next_turn_id(self.reopen()))
        # a faixa divina: o d100 100 seria nem_nota, e sobe a nota
        divine = self.born(self.sheet("npc_girassol", with_pc=with_pc(bate=[])), 100)["ladder"]
        self.assertEqual((divine["car"], divine["rolled"], divine["step"]), (31, "nem_nota", "nota"))

    def validate_codes(self) -> list:
        from engine.validate import validate_campaign
        return validate_campaign(self.reopen()).warning_codes()

    def test_the_short_and_the_full_sheet_ask_their_fields(self):
        self.want()
        short = character("npc_c", body=BODY)
        short["profile"].update(sheet="curta", person={"quem": "a moça da mesa (teste)", "voz": "baixa (teste)"},
                                with_pc={"degrau": "nota", "bate": [], "pensa": "olhou duas vezes (teste)"},
                                body_scale={"seio": "medio", "quadril": "medio", "coxas": "medio", "cintura": "media"})
        self.assertEqual(self.codes(short), [])
        self.assertEqual(self.codes(self.sheet()), [])
        bare = self.sheet(person={"quem": "só isso"}, triggers=None)
        self.assertIn("SHEET_FIELD", self.codes(bare))
        self.assertIn("SHEET_DRAW_UNKNOWN", self.codes(self.sheet(with_pc=with_pc(bate=["ruivo"]))))

    def test_the_intimate_never_exists_on_who_is_not_an_adult(self):
        self.want()
        young = self.sheet()
        young["profile"]["birth"]["year"] = self.reopen().clock["year"] - 15
        self.assertIn("SHEET_INTIMATE_NOT_ADULT", self.codes(young))
        for key in ("imagina", "por_degrau", "primeira_vez", "sozinha", "como_quer", "degrau", "bate"):
            young["profile"]["with_pc"].pop(key)
        young["profile"].pop("intimate_body"), young["profile"].pop("body_scale")
        self.assertEqual(self.codes(young), [])  # a ficha dela sem o íntimo, só o que pensa do PC

    def test_the_ladder_only_goes_up_and_says_why(self):
        self.want(10)
        self.born(self.sheet(with_pc=with_pc(bate=[])), 20)  # faixa 0, bate 0: 20 cai em nota (14–38)
        up = with_pc(degrau="quer", subiu=[{"turn": "T000002", "para": "quer", "porque": "ele pediu que ela ficasse (teste)"}])
        self.assertEqual(self.codes(self.sheet(with_pc=up)), [])
        self.assertIn("LADDER_NO_WHY", self.codes(self.sheet(with_pc=with_pc(degrau="quer"))))
        self.assertIn("LADDER_DOWN", self.codes(self.sheet(with_pc=with_pc(degrau="nem_nota"))))
        down = with_pc(degrau="curiosa", subiu=[*up["subiu"], {"turn": "T000003", "para": "curiosa", "porque": "brigaram (teste)"}])
        self.assertIn("LADDER_DOWN", self.codes(self.sheet(with_pc=down)))

    def test_the_triggers_are_four_to_six_half_anchored_and_never_under_three_pending(self):
        self.want()
        for t, ok in [(trig(4, 2), True), (trig(3, 2), False), (trig(7, 4), False), (trig(4, 1), False),
                      (trig(4, 2, fired=1), True), (trig(4, 1, fired=2), False)]:
            self.assertEqual("SHEET_TRIGGERS" not in self.codes(self.sheet(triggers=t)), ok, t)
        lost = trig(4, 2)
        lost[0]["ancora"] = {"kind": "person", "ref": "npc_ninguem"}
        self.assertIn("SHEET_ANCHOR_UNKNOWN", self.codes(self.sheet(triggers=lost)))

    def test_the_full_sheet_born_in_a_turn_applies(self):
        from engine.apply import apply_turn

        self.want(10)
        self.born(self.sheet(with_pc=with_pc(bate=["estrangeiro"])), 30)
        c = self.reopen()
        apply_turn(c, next_turn_id(c))
        prof = self.char("npc_x")["profile"]
        self.assertEqual((prof["with_pc"]["degrau"], prof["body_scale"]["seio"]), ("nota", "grande"))  # a marca escrita fica
        self.assertNotIn("pc_interest", prof)


class LiveSheetTest(SandboxCase):
    """A ficha viva (leva B): o 🌱, o 'disparou?' na âncora, a promoção da curta e o tick sem o PC."""

    def setUp(self):
        super().setUp()
        self.play(intent={"type": "meta.config"}, resolution="mesa", scene={"present": [PC]}, state_changes=[
            op("gm", "set", PC_FILE, "profile.desire", {"attracted_to": ["f"], "taste": "ruivas", "draws": DRAWS})])

    def put(self, tier="inteira", triggers=None, **prof):
        ch = SheetTest.sheet(self, "npc_x", tier, **prof)
        if tier == "curta":
            for k in ("governa", "contradicao", "ferida", "crenca", "quer", "metodo", "teme", "fio"):
                ch["profile"]["person"].pop(k)
            for k in ("imagina", "por_degrau", "primeira_vez", "sozinha", "esconde", "como_quer"):
                ch["profile"]["with_pc"].pop(k)
            ch["profile"].pop("triggers"), ch["profile"].pop("intimate_body"), ch["profile"].pop("taste")
        elif triggers is not None:
            ch["profile"]["triggers"] = triggers
        ch["profile"]["sheet_day"] = self.reopen().today()
        wants = [{"by": "gm", "op": "create", "file": "agent_state/npc_x.json", "value": {
            "npc": "npc_x", "goals": [], "plan": None, "intentions": [], "mood": None, "next_initiative": None, "last_decision": None,
            "reflections": [], "trajectory": {"procura": "o PC (teste)", "evita": "—", "oferece": "—"}}}] \
            if ch["profile"]["with_pc"].get("degrau") in ("quer", "quer_muito") else []  # INTEREST_NO_TRAJECTORY (leva 355)
        self.play(intent={"type": "creation.npc"}, resolution="ficha", state_changes=[
            {"by": "gm", "op": "create", "file": "entities/characters/npc_x.json", "value": ch}] + wants)
        return ch

    def place_triggers(self):
        t = trig(4, 1)
        t[1]["ancora"] = {"kind": "place", "ref": "loc_vila"}
        return t

    def test_the_anchor_touched_asks_if_the_trigger_fired(self):
        self.put(triggers=self.place_triggers())
        here = {"location": "loc_vila", "present": [PC, "npc_x"]}
        self.assert_refused("TRIGGER_UNCHECKED", scene=here)
        self.assert_refused("TRIGGER_FIRED_NO_CHANGE", scene=here, triggers_checked=[{"npc": "npc_x", "id": "G1", "fired": True}])
        self.play(scene=here, triggers_checked=[{"npc": "npc_x", "id": "G1", "fired": False}])
        tid = next_turn_id(self.reopen())
        fired = self.place_triggers()
        fired[1].update(estado="disparou", turn=tid)
        fired.append({"id": "G9", "horizonte": "longe", "se": "se outra coisa (teste)", "entao": "ela muda (teste)", "estado": "pendente",
                      "ancora": {"kind": "person", "ref": PC}})
        rel = "entities/characters/npc_x.json"
        self.play(scene=here, triggers_checked=[{"npc": "npc_x", "id": "G1", "fired": True}], state_changes=[
            op("gm", "set", rel, "profile.triggers", fired),
            op("gm", "set", rel, "profile.changed", [{"turn": tid, "line": "deixou de esconder a cicatriz porque ele viu (teste)"}])])
        self.assertEqual(self.char("npc_x")["profile"]["triggers"][1]["estado"], "disparou")

    def test_the_short_sheet_waits_for_the_full_one_before_the_intimate_scene(self):
        self.put("curta")
        self.assert_refused("SHEET_SHORT_INTIMATE", scene={"present": [PC, "npc_x"]}, content_flags=["intimidade"],
                            content_participants=["npc_x"])

    def test_the_turn_new_shows_the_triggers_and_the_promotion(self):
        from engine.npc_sheet import sheet_lines

        self.put("curta", with_pc=with_pc(degrau="quer"))
        self.play(scene={"present": [PC, "npc_x"]})
        lines = "\n".join(sheet_lines(self.reopen()))
        self.assertIn("Promover", lines)
        self.assertIn("a escada em quer", lines)

    def test_the_day_tick_lists_the_living_sheet_without_the_pc(self):
        from engine.npc_sheet import tick_lines

        today = self.reopen().today()
        t = trig(4, 2)
        t[2]["ancora"] = {"kind": "day", "ref": str(today + 1)}
        self.put(triggers=t, with_pc=with_pc(degrau="curiosa"))
        lines = "\n".join(tick_lines(self.reopen(), today, today + 6))
        self.assertIn("chegou o dia do gatilho G2", lines)
        self.assertIn("sozinha, pensa no PC", lines)
        self.assertIn("dias sem a ficha andar", lines)
        self.assertNotIn("dias sem", "\n".join(tick_lines(self.reopen(), today, today + 1)))

    def test_the_full_sheet_with_a_pending_trigger_can_evolve_off_scene(self):
        from engine.world import initiative_moves, motive_refs

        self.put()
        self.assertIn("evoluir", [m for m, _ in initiative_moves(self.reopen(), "npc_x", True)])
        self.assertIn("gatilho:G0", motive_refs(self.reopen(), "npc_x"))


class DefaultSheetTest(SandboxCase):
    """A leva C: a mesa nova nasce com config.npc_sheet nova e a NPC nasce na ficha da pessoa; o turn add mostra os dois dados."""

    def test_the_new_table_creates_npcs_on_the_person_sheet_and_shows_the_dice(self):
        from engine.newcamp import new_campaign

        new_campaign("mesa_nova_p11")
        self.assertEqual(Campaign.open("mesa_nova_p11").meta["config"]["npc_sheet"], "nova")
        meta = self.reopen().load_copy("campaign.json")
        meta["config"]["npc_sheet"] = "nova"
        self.c.write_now("campaign.json", meta)
        self.play(intent={"type": "meta.config"}, resolution="mesa", state_changes=[
            op("gm", "set", PC_FILE, "profile.desire", {"attracted_to": ["f"], "taste": "ruivas", "draws": DRAWS})])
        old = character("npc_velha", body=BODY)
        self.assert_refused("SHEET_REQUIRED", intent={"type": "creation.npc"}, state_changes=[
            {"by": "gm", "op": "create", "file": "entities/characters/npc_velha.json", "value": old}])
        ch = SheetTest.sheet(self, "npc_y", "inteira", with_pc=with_pc(bate=["estrangeiro"]))
        ch["profile"].pop("body_scale")
        logs = SheetTest.born(self, ch, 30)
        lines = "\n".join(turns_mod.sheet_roll_lines(self.reopen(), self.reopen().load(f"turns/{next_turn_id(self.reopen())}.json")))
        self.assertIn("💗 npc_y: o corpo pelo povo dela", lines)
        self.assertIn(f"💞 npc_y: começa em {logs['ladder']['step']}", lines)


class SkinMarkTest(SheetTest):
    """O autor (2026-12-27, 'todo mundo tem uma pinta'): a marca de pele da ficha nova sai do dado (15%), verruga nunca, a
    canônica fica só com as marcas da obra e o teto da família cai a 0,15."""

    def test_the_skin_mark_comes_only_from_the_die_and_never_a_wart(self):
        self.assertEqual(self.born(self.sheet("npc_a"), 15)["skin_mark"]["mark"], "mancha de nascença")  # 15 ≤ 15; o 1d4 dá 4
        self.assertIsNone(self.born(self.sheet("npc_b"), 16)["skin_mark"]["mark"])
        spotted = self.sheet(marks=["uma pinta castanha de 2 mm no canto da boca", "fala arrastando o r"])
        self.assertIn("SKIN_MARK_NO_DIE", self.codes(spotted))
        spotted["profile"]["skin_mark"] = "pinta"
        self.assertNotIn("SKIN_MARK_NO_DIE", self.codes(spotted))
        self.assertNotIn("SKIN_MARK_NO_DIE", self.codes(self.sheet(body="pele clara sem sardas nem pintas, " + BODY)))
        self.assertIn("SKIN_MARK_WART", self.codes(self.sheet(marks=["verruga de 3 mm no queixo", "fala baixo"], skin_mark="sinal")))
        self.assertNotIn("SKIN_MARK_WART", self.codes(self.sheet(marks=["verruga de 3 mm no queixo", "fala baixo"], skin_mark="sinal",
                                                                  migrated_from={"leva": "P-11 D"})))  # o texto velho fica
        canon = self.sheet(marks=["pinta de 2 mm na testa"])
        canon["canon_ref"] = "char_qualquer"
        self.assertNotIn("SKIN_MARK_NO_DIE", self.codes(canon))

    def test_the_canon_npc_keeps_only_the_marks_of_the_work(self):
        from engine.validate import marks_ok
        ch = character("npc_c", body=BODY, canon_ref="char_qualquer")
        ch["profile"]["marks"] = ["o selo em losango na testa"]
        self.assertTrue(marks_ok(ch))
        ch.pop("canon_ref")
        self.assertFalse(marks_ok(ch))
