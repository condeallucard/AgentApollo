"""O traço único por famílias e o desejo de cada NPC (recado nº 38 do Designer, Partes C e D; decisões do autor de
2026-11-08): rules/narration.json#portrait.trait_families (a sugestão sai da contagem da mesa, nunca de exemplo literal) e
rules/social.json#npc_temperament (o temperamento e a guarda pelo dado, a guarda que abre com o vínculo no 🫂)."""

from __future__ import annotations

import json
import unittest
from unittest import mock

from engine import dice as dice_mod
from engine import oracle
from engine import turns as turns_mod
from engine.apply import ValidationFailed, apply_turn
from engine.memory import npc_lines
from engine.turns import next_turn_id
from engine.validate import validate_campaign
from support import BODY, CHEST, PC, SandboxCase, character, create, op


def seq(*values):
    """O rng que devolve os valores em ordem (o d7 do temperamento, depois o dado da guarda)."""
    it = iter(values)
    return lambda sides: next(it)


class TraitFamiliesTest(SandboxCase):
    def refusal(self, **fields) -> str:
        tid = self.propose(**fields)
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(self.reopen(), tid)
        turns_mod.discard_turn(self.reopen(), tid)
        return " ".join(e["message"] for e in ctx.exception.report.errors if e["code"] == "PORTRAIT_MARKS")

    def test_marks_refusal_suggests_the_least_used_families_without_a_literal_example(self):
        """A Hilda tem as duas marcas do exemplo da recusa quase palavra por palavra («sardas miúdas no dorso do nariz», «pinta
        junto ao canto esquerdo da boca»): a recusa agora mostra as 2 famílias menos usadas na mesa, com a pergunta de cada."""
        npc = character("npc_gerda", name="Gerda")
        npc["profile"].pop("marks")
        msg = self.refusal(intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_gerda.json", npc)])
        self.assertIn("menos usadas na mesa", msg)
        self.assertNotIn("sardas miúdas", msg)
        self.assertNotIn("pinta junto", msg)

    def test_two_marks_of_the_same_family_are_refused_and_smooth_skin_passes(self):
        """De famílias diferentes, nenhuma obrigatória: o calo e a queimadura são da mesma (a Grete da dante); a voz e o gesto,
        sem marca na pele, valem."""
        same = character("npc_gerda", name="Gerda")
        same["profile"]["marks"] = ["um calo grosso na base do polegar", "uma queimadura pequena no dorso da mão"]
        msg = self.refusal(intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_gerda.json", same)])
        self.assertIn("marca da vida", msg)
        smooth = character("npc_gerda", name="Gerda")
        smooth["profile"]["marks"] = ["a voz rouca de quem grita preço na feira", "morde o lábio quando faz conta"]
        self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_gerda.json", smooth)])

    def test_the_image_that_dominates_the_table_gets_a_warning(self):
        """Variar, não proibir (C6): na dante, cicatriz em 10 de 19 fichas e sarda em 6. A imagem em mais de 1/4 das fichas com
        marcas avisa na ficha nova; a marca de família pouco usada cala o aviso de família."""
        c = self.reopen()
        for i in range(9):
            sheet = character(f"npc_cic{i}", name=f"Cic{i}")
            sheet["profile"]["marks"] = [f"uma cicatriz fina no braço {i}", f"a voz grave {i}"]
            c.write_now(f"entities/characters/npc_cic{i}.json", sheet)
        scar = character("npc_gerda", name="Gerda")
        scar["profile"]["marks"] = ["uma cicatriz fina e branca de 2 cm no queixo", "um anel de latão no polegar"]
        warns = self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_gerda.json", scar)])["warnings"]
        common = [w["message"] for w in warns if w["code"] == "PORTRAIT_COMMON"]
        self.assertTrue(any("«cicatriz» já está em" in m for m in common), common)
        self.assertTrue(all("menos usadas" not in m or "varie" in m for m in common))
        rare = character("npc_hedda", name="Hedda")
        rare["profile"]["marks"] = ["cheira a fumaça de cedro", "veste sempre o avental do avesso"]
        warns = self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_hedda.json", rare)])["warnings"]
        self.assertEqual([w for w in warns if w["code"] == "PORTRAIT_COMMON"], [])


class TemperamentTest(SandboxCase):
    roll_temperament = True

    def setUp(self) -> None:
        super().setUp()
        for target in ("engine.oracle.desire_roll", "engine.oracle.interest_roll"):  # o rng fixo é só do 🌹 aqui
            patcher = mock.patch(target, return_value=None)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.desire(["f"])

    def desire(self, sexes):
        """O PC homem que deseja esses sexos: o 🌹 rola só para eles (decisão do autor, 2026-11-09)."""
        c = self.reopen()
        pc = c.character(PC)
        pc["profile"].update(sex="m", desire={"attracted_to": sexes, "taste": "ruivas"})
        c.write_now(f"entities/characters/{PC}.json", pc)

    def born(self, cid, sheet, rng):
        """A NPC nova pelo turn add, com o dado fixo; devolve o resultado do lote. Do sexo do gosto, nasce com o corpo."""
        sheet["profile"].setdefault("body", BODY)
        sheet["profile"].setdefault("chest", dict(CHEST))
        with mock.patch.object(dice_mod, "default_rng", lambda sides: 1):  # quem já está na cena com o PC rola no turn new
            turns_mod.new_turn(self.reopen(), "", "")
        with mock.patch.object(dice_mod, "default_rng", rng):
            return turns_mod.add_pieces(self.reopen(), [["op", "create", cid, json.dumps(sheet)], ["set", "intent.type", "creation.npc"]])

    def apply_pending(self):
        c = self.reopen()
        return apply_turn(c, next_turn_id(c))

    def test_the_dice_sets_temperament_and_guard_and_the_gm_cannot_change_them(self):
        """D1 e D2: toda NPC adulta e romance_eligible de um sexo do attracted_to do PC, sem o gosto dele; 7 temperamentos e a
        guarda 64/12/12/12. O 4 é exibicionista; 70 cai na tímida (65–76). O homem, fora do attracted_to, não rola."""
        res = self.born("npc_gerda", character("npc_gerda", name="Gerda"), seq(1, 4, 70))
        self.assertIn("🌹 npc_gerda: temperamento 1d3 → 1; 1d7 → 4: exibicionista", "\n".join(res["temperament"]))
        self.assertIn("1d88 → 70: tímida", "\n".join(res["temperament"]))  # exibicionista: sem o pouco interesse, 1d88
        # achado DEV-20261124-03 e adendo (giraud T000050–T000053): na ficha nova, o 🌹 pede o desejo da vida dela, não da tabela
        self.assertIn("saem da vida dela (ferida, ofício, história)", "\n".join(res["temperament"]))
        self.apply_pending()
        prof = self.reopen().character("npc_gerda")["profile"]
        self.assertEqual((prof["temperament"], prof["guard"]), (["exibicionista"], "timida"))
        self.assert_refused("TEMPERAMENT_ROLL_OVERRIDE", state_changes=[
            op("gm", "set", "entities/characters/npc_gerda.json", "profile.temperament", "carinhosa")])
        self.play(intent={"type": "meta.retcon"}, state_changes=[  # a troca do autor (achado dante T000255)
            op("gm", "set", "entities/characters/npc_gerda.json", "profile.temperament", "carinhosa", reason="retcon:autor:como foi narrada")])
        self.assertEqual(self.reopen().character("npc_gerda")["profile"]["temperament"], "carinhosa")
        man = character("npc_otto2", name="Otto")
        man["profile"]["sex"] = "m"
        self.born("npc_otto2", man, seq(1, 1))
        self.apply_pending()
        self.assertNotIn("temperament", self.reopen().character("npc_otto2")["profile"])
        child = character("npc_menina", name="Lise", birth=(445, "primavera", 1))
        self.born("npc_menina", child, seq(1, 1))
        self.apply_pending()
        self.assertNotIn("temperament", self.reopen().character("npc_menina")["profile"])

    def test_the_author_change_survives_her_next_scene(self):
        """Achado dante_silbern T000262: a guarda da Magda trocada por retcon:autor voltava ao dado do log no turn new seguinte
        com ela em cena com o PC (o temperament_ops via a ficha diferente do dado e regravava os dois)."""
        self.born("npc_gerda", character("npc_gerda", name="Gerda"), seq(1, 4, 70))  # exibicionista, tímida
        self.apply_pending()
        self.play(intent={"type": "meta.retcon"}, state_changes=[
            op("gm", "set", "entities/characters/npc_gerda.json", "profile.guard", "nenhuma", reason="retcon:autor:a nova Gerda")])
        c = self.reopen()
        c.write_now("scene.json", dict(c.load("scene.json"), present=[PC, "npc_gerda"]))
        tid, _ = turns_mod.new_turn(self.reopen(), "olho", "")
        self.assertEqual([o for o in self.reopen().load(f"turns/{tid}.json")["state_changes"]
                          if o.get("path") in ("profile.temperament", "profile.guard")], [])

    def test_the_fetish_already_written_is_not_rolled(self):
        """Achado don_asura T000056: a Clara, de fetiche com profile.fetish «ser vista pelo príncipe» e sem o tipo, entrou em
        cena com o PC e o dado gravou obediência por cima. Com o fetiche já escrito, o tipo não rola: o Mestre o grava."""
        c = self.reopen()
        sheet = character("npc_gerda", name="Gerda")
        sheet["profile"].update(temperament="fetiche", guard="nenhuma", fetish="a vela posta onde ele vai olhar")
        sheet["profile"].pop("fetish_kind", None)
        c.write_now("entities/characters/npc_gerda.json", sheet)
        c.write_now("scene.json", dict(c.load("scene.json"), present=[PC, "npc_gerda"]))
        with mock.patch.object(dice_mod, "default_rng", seq(1, 3, 5, 7)):  # fetiche, guarda nenhuma; o 7 seria o tipo
            tid, _ = turns_mod.new_turn(self.reopen(), "olho", "")
        c = self.reopen()
        self.assertEqual([o for o in c.load(f"turns/{tid}.json")["state_changes"] if o.get("path") == "profile.fetish_kind"], [])
        self.assertFalse(any(r.get("kind") == "fetish" for r in dice_mod.read_log(c.root).values()))
        turns_mod.discard_turn(c, tid)
        self.play(state_changes=[op("gm", "set", "entities/characters/npc_gerda.json", "profile.fetish_kind", "ser_vista")])
        self.assertEqual(self.reopen().character("npc_gerda")["profile"]["fetish_kind"], "ser_vista")

    def test_the_guard_needs_the_line_and_the_fetish_says_which(self):
        """D4: com guarda, a linha «como os dois convivem»; com fetiche, qual. O lote do dado fica pendente; o apply recusa."""
        sheet = character("npc_gerda", name="Gerda")
        sheet["profile"].pop("guard_line")
        sheet["profile"].pop("fetish")
        sheet["profile"].pop("desire_line")
        res = self.born("npc_gerda", sheet, seq(1, 3, 80, 1, 7))  # fetiche, reservada; o tipo 7 da lista (leva 133)
        self.assertIn("TEMPERAMENT_LINE", [e["code"] for e in res["pending"]])
        kinds = list(self.reopen().universe.rules("social")["npc_temperament"]["fetishes"])
        made = next(o for o in json.loads((self.reopen().root / "turns" / f"{next_turn_id(self.reopen())}.json").read_text(encoding="utf-8"))
                    ["state_changes"] if o.get("op") == "create")
        self.assertEqual(made["value"]["profile"]["fetish_kind"], [kinds[6]])  # o tipo é do dado, não do Mestre
        with self.assertRaises(ValidationFailed) as ctx:
            self.apply_pending()
        for need in ("profile.guard_line", "profile.fetish", "profile.desire_line"):
            self.assertIn(need, str(ctx.exception))
        turns_mod.add_pieces(self.reopen(), [["op", "set", "npc_gerda", "profile.guard_line", json.dumps("reservada, guarda o fetiche até confiar")],
                                             ["op", "set", "npc_gerda", "profile.fetish", json.dumps("a venda de linho do avental")],
                                             ["op", "set", "npc_gerda", "profile.desire_line", json.dumps("pede a venda e espera")]])
        self.apply_pending()
        self.assertIn(kinds[6], self.reopen().character("npc_gerda")["profile"]["fetish_kind"])
        self.assert_refused("FETISH_ROLL_OVERRIDE", state_changes=[op("gm", "set", "entities/characters/npc_gerda.json",
                                                                       "profile.fetish_kind", kinds[0])])

    def test_the_missing_line_is_charged_in_the_desire_scene_not_in_the_ooc(self):
        """O dado que saiu num turno meta (o OOC de mesa) não trava o OOC; a cena com desejo de quem ainda não tem a linha
        recusa, no ponto de uso."""
        c = self.reopen()
        sheet = character("npc_gerda", name="Gerda")
        sheet["profile"].pop("guard_line")
        c.write_now("entities/characters/npc_gerda.json", sheet)
        c.write_now("scene.json", dict(c.load("scene.json"), present=[PC, "npc_gerda"]))
        with mock.patch.object(dice_mod, "default_rng", seq(1, 1, 70)):  # carinhosa, tímida
            self.play(intent={"type": "meta.config"}, resolution="mesa", narrative="OOC: nota.")
        self.assertEqual(self.reopen().character("npc_gerda")["profile"]["guard"], "timida")
        self.assert_refused("TEMPERAMENT_LINE", intent={"type": "social.flirt", "targets": ["npc_gerda"]}, content_flags=["romance"])

    def test_forbidden_pairs_never_come_out_of_the_dice(self):
        """D3: pouco interesse com libido alta, com exibicionista e na raça bestial sai da tabela, e as outras se redistribuem."""
        c = self.reopen()
        self.assertNotIn("pouco_interesse", oracle.guard_table(c, "libido_alta", "race_humano"))
        self.assertNotIn("pouco_interesse", oracle.guard_table(c, "exibicionista", "race_humano"))
        self.assertNotIn("pouco_interesse", oracle.guard_table(c, "carinhosa", "race_bestial"))
        self.assertIn("pouco_interesse", oracle.guard_table(c, "carinhosa", "race_humano"))
        res = self.born("npc_gerda", character("npc_gerda", name="Gerda"), seq(1, 2, 88))  # libido alta: 1d88, o 88 é reservada
        self.assertIn("1d88 → 88: reservada", "\n".join(res["temperament"]))

    def test_she_rolls_up_to_three_temperaments_and_three_fetishes(self):
        """Leva 242 (decisão do autor, 2026-11-30: 'limitar em um é quase capar o NPC'): 1d3 temperamentos distintos e, com
        fetiche, 1d3 tipos; a guarda proibida por qualquer um deles sai da tabela (a libido alta tira o pouco interesse)."""
        res = self.born("npc_gerda", character("npc_gerda", name="Gerda"), seq(3, 1, 1, 1, 70, 2, 1, 1))
        lines = "\n".join(res["temperament"])
        self.assertIn("temperamento 1d3 → 3; 1d7 → 1; 1d6 → 1; 1d5 → 1: carinhosa, libido alta, fetiche", lines)
        self.assertIn("1d88 → 70", lines)
        self.apply_pending()
        prof = self.reopen().character("npc_gerda")["profile"]
        kinds = list(self.reopen().universe.rules("social")["npc_temperament"]["fetishes"])
        self.assertEqual((prof["temperament"], prof["fetish_kind"]), (["carinhosa", "libido_alta", "fetiche"], kinds[:2]))
        self.assertIn("temperamento carinhosa, libido alta, fetiche", "\n".join(npc_lines(self.reopen(), [PC, "npc_gerda"])))

    def test_the_pc_likes_seed_the_roll_in_the_taste_chance(self):
        """Leva 243 (decisão do autor, 2026-11-30): o PC diz o que gosta (profile.desire.likes); a NPC rola d100 na chance do 💗
        pela raça (humana do MT 30%): no SIM, um item das listas dele é um dos 1d3 (o fetiche dá o temperamento e o tipo)."""
        c = self.reopen()
        pc = c.character(PC)
        pc["profile"]["desire"]["likes"] = {"temperaments": ["entrega"], "fetishes": ["cordas"], "free": "a voz baixa"}
        c.write_now(f"entities/characters/{PC}.json", pc)
        res = self.born("npc_gerda", character("npc_gerda", name="Gerda"), seq(10, 2, 1, 70, 1))  # SIM; 1d2 → cordas
        self.assertIn("gosto do PC d100 10 contra 30%", "\n".join(res["temperament"]))
        self.apply_pending()
        prof = self.reopen().character("npc_gerda")["profile"]
        self.assertEqual((prof["temperament"], prof["fetish_kind"]), (["fetiche"], ["cordas"]))
        res = self.born("npc_hilde", character("npc_hilde", name="Hilde"), seq(90, 1, 1, 70))  # NÃO: o dado de sempre
        self.assertIn("gosto do PC d100 90 contra 30% → NÃO", "\n".join(res["temperament"]))
        pc["profile"]["desire"]["likes"] = {"fetishes": ["nao_existe"]}
        c = self.reopen()
        c.write_now(f"entities/characters/{PC}.json", pc)
        self.assertIn("SCHEMA", validate_campaign(self.reopen()).codes())

    def test_after_an_intimate_scene_the_fetish_and_temperament_evolve(self):
        """Leva 242 (decisão do autor, 2026-11-30: 'ele evolui e ainda pode mudar o fetiche'): sem cena íntima, o dado manda;
        com ela, o Mestre soma ou troca pelo que a cena mostrou (reason 'cena:<turno>'), e o dado não volta por cima."""
        self.born("npc_gerda", character("npc_gerda", name="Gerda"), seq(1, 3, 5, 1, 7))  # fetiche, nenhuma; o tipo 7
        self.apply_pending()
        kinds = list(self.reopen().universe.rules("social")["npc_temperament"]["fetishes"])
        grow = [op("gm", "set", "entities/characters/npc_gerda.json", "profile.fetish_kind", [kinds[6], kinds[0]], reason="cena:T000009"),
                op("gm", "set", "entities/characters/npc_gerda.json", "profile.temperament", ["fetiche", "curiosa"], reason="cena:T000009")]
        self.assert_refused("FETISH_ROLL_OVERRIDE", state_changes=grow)
        with mock.patch.object(oracle, "intimate_history", lambda c, npc: npc == "npc_gerda"):
            self.assert_refused("TEMPERAMENT_ROLL_OVERRIDE", state_changes=[dict(grow[1], value=["safada"])])
            self.play(state_changes=grow)
        prof = self.reopen().character("npc_gerda")["profile"]
        self.assertEqual((prof["fetish_kind"], prof["temperament"]), ([kinds[6], kinds[0]], ["fetiche", "curiosa"]))
        c = self.reopen()
        c.write_now("scene.json", dict(c.load("scene.json"), present=[PC, "npc_gerda"]))
        tid, _ = turns_mod.new_turn(self.reopen(), "olho", "")
        self.assertEqual([o for o in self.reopen().load(f"turns/{tid}.json")["state_changes"]
                          if o.get("path") in ("profile.temperament", "profile.guard", "profile.fetish_kind")], [])

    def test_the_guard_opens_with_the_bond_in_the_npc_block(self):
        """D5 e D6: o 🫂 mostra a guarda no estado de agora, pelo vínculo com o PC (0–2 inteira, 3 abrindo, 5 aberta)."""
        self.born("npc_gerda", character("npc_gerda", name="Gerda"), seq(1, 4, 70))
        self.apply_pending()
        c = self.reopen()
        block = lambda: "\n".join(npc_lines(self.reopen(), [PC, "npc_gerda"]))  # noqa: E731
        self.assertIn("guarda tímida: inteira com ele, vínculo 0", block())
        for level, state in ((3, "abrindo"), (5, "aberta")):
            c.write_now("relationships/npc_gerda.json", {"from": "npc_gerda", "edges": [
                {"to": PC, "attitude": "amistosa", "bond": level, "history": [{"turn": "T000001", "change": 0, "why": "teste"}]}]})
            self.assertIn(f"guarda tímida: {state} com ele, vínculo {level}", block())

    def test_the_old_sheet_rolls_once_in_its_first_scene_unless_the_table_already_showed_her(self):
        """D9: a ficha antiga rola na primeira cena com o PC; a que já teve cena íntima não rola, e o Mestre grava pelo que a
        mesa mostrou (a outra não pode)."""
        c = self.reopen()
        c.write_now("entities/characters/npc_gerda.json", character("npc_gerda", name="Gerda"))
        c.write_now("scene.json", dict(c.load("scene.json"), present=[PC, "npc_gerda"]))
        with mock.patch.object(dice_mod, "default_rng", seq(1, 6, 10)):
            tid, _ = turns_mod.new_turn(self.reopen(), "olho", "")
        ops = [o for o in self.reopen().load(f"turns/{tid}.json")["state_changes"] if o.get("path") in ("profile.temperament", "profile.guard")]
        self.assertEqual([o["value"] for o in ops], [["entrega"], "nenhuma"])
        turns_mod.discard_turn(self.reopen(), tid)
        c = self.reopen()
        c.write_now("entities/characters/npc_hilde.json", character("npc_hilde", name="Hilde"))
        self.assert_refused("TEMPERAMENT_ROLL_OVERRIDE", state_changes=[
            op("gm", "set", "entities/characters/npc_hilde.json", "profile.temperament", "conduz")])
        with mock.patch.object(oracle, "intimate_history", lambda c, npc: npc == "npc_hilde"):
            c = self.reopen()
            c.write_now("scene.json", dict(c.load("scene.json"), present=[PC, "npc_hilde"]))
            self.assertIn("grave pelo que a mesa já mostrou", "\n".join(npc_lines(self.reopen(), [PC, "npc_hilde"])))
            self.play(state_changes=[op("gm", "set", "entities/characters/npc_hilde.json", "profile.temperament", "conduz"),
                                     op("gm", "set", "entities/characters/npc_hilde.json", "profile.guard", "nenhuma")])
        self.assertEqual(self.reopen().character("npc_hilde")["profile"]["temperament"], "conduz")

    def test_who_cannot_have_romance_with_the_pc_never_rolls(self):
        """Achado dante_silbern T000241 (decisão do autor, 2026-11-09): Gerard e Rolf (homens) e Pernida (andrógino, tratado
        no masculino) rolaram, e o Dante só tem romance com mulheres. Fora do attracted_to ninguém rola, nem na primeira cena
        com o PC; sem profile.desire, ninguém."""
        c = self.reopen()
        for cid, sex in (("npc_gerard", "m"), ("npc_pernida", "andrógino")):
            sheet = character(cid, name=cid)
            sheet["profile"].update(sex=sex, **({"grammatical_gender": "m"} if sex != "m" else {}))
            c.write_now(f"entities/characters/{cid}.json", sheet)
        c.write_now("scene.json", dict(c.load("scene.json"), present=[PC, "npc_gerard", "npc_pernida"]))
        with mock.patch.object(dice_mod, "default_rng", seq(7, 1, 3, 1)):
            tid, _ = turns_mod.new_turn(self.reopen(), "olho", "")
        self.assertEqual([o for o in self.reopen().load(f"turns/{tid}.json")["state_changes"]
                          if o.get("path") in ("profile.temperament", "profile.guard")], [])
        turns_mod.discard_turn(self.reopen(), tid)
        rolf = character("npc_rolf", name="Rolf")
        rolf["profile"]["sex"] = "m"
        self.assertEqual(self.born("npc_rolf", rolf, seq(7, 1))["temperament"], [])
        self.apply_pending()
        self.assertNotIn("temperament", self.reopen().character("npc_rolf")["profile"])
        c = self.reopen()
        pc = c.character(PC)
        pc["profile"].pop("desire")
        c.write_now(f"entities/characters/{PC}.json", pc)
        self.born("npc_gerda", character("npc_gerda", name="Gerda"), seq(1, 4, 70))
        self.apply_pending()
        self.assertNotIn("temperament", self.reopen().character("npc_gerda")["profile"])

    def test_close_kin_of_the_pc_never_rolls_and_desire_with_him_is_refused(self):
        """Leva 147 (a Rainha Isolde da don_asura, decisão do autor): mãe, irmã, prima de 1º grau não rolam gosto, interesse
        nem temperamento; a prima de 2º grau rola. Cena de desejo do PC com a mãe recusa CONTENT_KIN; o autor libera por
        profile.kin_romance."""
        mae = character("npc_mae", name="Isolde")
        mae["profile"]["kin_of_pc"] = "mae"
        mae["profile"]["chest"] = {"shape": "altos e cheios", "size": "uns 21 cm de lado a lado cada um"}  # sem aréola nem mamilo
        self.assertFalse([t for t in self.born("npc_mae", mae, seq(1, 4, 70))["temperament"] if "npc_mae" in t])
        self.apply_pending()
        c = self.reopen()
        ch = c.character("npc_mae")
        self.assertNotIn("temperament", ch["profile"])
        self.assertIsNone(oracle.desire_roll(c, "npc_mae", ch, draw=False))
        self.assertIsNone(oracle.interest_roll(c, "npc_mae", ch, draw=False))
        longe = character("npc_prima", name="Greta")
        longe["profile"]["kin_of_pc"] = "prima_segunda"
        self.assertTrue([t for t in self.born("npc_prima", longe, seq(1, 4, 70))["temperament"] if "npc_prima" in t])
        self.apply_pending()
        from engine.apply_narrative import _check_mentions_and_content
        from engine.errors import Report

        def kin_errors():
            rep = Report()
            _check_mentions_and_content(self.reopen(), {"intent": {"actor": PC, "targets": ["npc_mae"]},
                                                        "content_flags": ["intimidade"], "narrative": "", "events": []}, rep)
            return [e for e in rep.errors if e["code"] == "CONTENT_KIN"]

        self.assertEqual(len(kin_errors()), 1)
        c = self.reopen()
        ch = c.character("npc_mae")
        ch["profile"]["kin_romance"] = True
        c.write_now("entities/characters/npc_mae.json", ch)
        self.assertEqual(kin_errors(), [])
    def test_the_man_who_rolls_gets_the_masculine_labels(self):
        """Decisão do autor, 2026-11-09: para homem sai tímido, e não tímida. Com o PC que deseja homens, o 🌹 e o 🫂 dizem o
        rótulo no gênero da ficha; o id gravado é o mesmo."""
        self.desire(["m"])
        man = character("npc_otto2", name="Otto")
        man["profile"]["sex"] = "m"
        res = "\n".join(self.born("npc_otto2", man, seq(1, 7, 70))["temperament"])  # curiosa, tímida
        self.assertIn("1d3 → 1; 1d7 → 7: curioso", res)
        self.assertIn("1d100 → 70: tímido", res)
        self.assertNotIn("tímida", res)
        turns_mod.add_pieces(self.reopen(), [["op", "set", "npc_otto2", "profile.guard_line", json.dumps("cora e quer provar")]])
        self.apply_pending()
        self.assertEqual(self.reopen().character("npc_otto2")["profile"]["guard"], "timida")
        block = "\n".join(npc_lines(self.reopen(), [PC, "npc_otto2"]))
        self.assertIn("temperamento curioso · guarda tímido: inteiro com ele", block)

    def test_what_rolled_outside_the_rule_warns_and_comes_off_without_retcon(self):
        """As fichas da dante que já rolaram (Gerard, Rolf, Pernida): o validate avisa e o Mestre tira com op remove, que o
        apply aceita só para quem está fora da regra."""
        c = self.reopen()
        sheet = character("npc_gerard", name="Gerard")
        sheet["profile"].update(sex="m", temperament="curiosa", guard="nenhuma")
        c.write_now("entities/characters/npc_gerard.json", sheet)
        dice_mod.append_log(c.root, {"kind": "temperament", "npc": "npc_gerard", "expr": "1d7", "total": 7, "temperament": "curiosa",
                                     "guard_expr": "1d100", "guard_total": 1, "guard": "nenhuma", "guard_table": {}})
        self.assertIn("TEMPERAMENT_OFF_RULE", [w["code"] for w in validate_campaign(self.reopen()).warnings])
        self.play(intent={"type": "meta.config"}, resolution="mesa", narrative="OOC: nota.", state_changes=[
            op("gm", "remove", "entities/characters/npc_gerard.json", "profile.temperament", None),
            op("gm", "remove", "entities/characters/npc_gerard.json", "profile.guard", None)])
        self.assertNotIn("temperament", self.reopen().character("npc_gerard")["profile"])
        self.assertNotIn("TEMPERAMENT_OFF_RULE", [w["code"] for w in validate_campaign(self.reopen()).warnings])
        self.assert_refused("TEMPERAMENT_ROLL_OVERRIDE", state_changes=[  # e não volta pela mão do Mestre
            op("gm", "set", "entities/characters/npc_gerard.json", "profile.temperament", "curiosa")])

    def test_dead_npc_keeps_the_sheet_without_warning(self):
        """Achado don_asura DON-20261119-02 (T000254): na cena da morte da Consorte, o validate mandou tirar o temperamento,
        porque a morta sai da regra do 🌹. A ficha da morta é história: sem TEMPERAMENT_OFF_RULE."""
        self.desire(["f"])
        c = self.reopen()
        sheet = character("npc_morta", name="Cassia")
        sheet["profile"].update(sex="f", temperament="curiosa", guard="nenhuma")
        sheet["status"] = "dead"
        c.write_now("entities/characters/npc_morta.json", sheet)
        self.assertNotIn("TEMPERAMENT_OFF_RULE", [w["code"] for w in validate_campaign(self.reopen()).warnings])

    def test_validate_knows_the_ids(self):
        c = self.reopen()
        sheet = character("npc_gerda", name="Gerda")
        sheet["profile"]["temperament"] = "safada"
        c.write_now("entities/characters/npc_gerda.json", sheet)
        self.assertTrue(any("npc_temperament" in e["message"] for e in validate_campaign(self.reopen()).errors))


if __name__ == "__main__":
    unittest.main()
