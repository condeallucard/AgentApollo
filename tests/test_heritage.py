"""Herança de outra obra em liberação (SM XI-5).

Regras: rules/origins.json#heritage.release_stages — contida (custo normal), inicial
(×2 efeito, ×2 custo, destrave por marco MÉDIO, testemunhas = fama de anomalia), total
(+1 rank, ×5 custo, destrave por marco MAIOR/SUPREMO, esgotamento severo ao fim);
teto de cena = total + canto pleno + sobrecarga ×10; intransferível por alma (nativo
nenhum aprende, o mundo apelida com palavras próprias). Achados da rodada 2 do Mundo
Pleno (dev/achados_feitos.md): o estágio subia sem marco, o `cast` não conhecia liberação, e
nada impedia um NPC de carregar o poder ou a técnica pelo nome. Criação do Klein Caelwyn
(dev/achados_feitos.md, 2026-10-04): o traço de eficiência da obra-fonte (os Seis Olhos) não tinha
como baratear o custo herdado — rules/origins.json#heritage.cost_reduction.
"""

from __future__ import annotations

import contextlib
import copy
import io
import json
import unittest

from support import PC, SandboxCase, character, create, op

from engine import checks, cli, combat, magic
from engine import turns as turns_mod
from engine.apply import ValidationFailed, apply_turn
from engine.errors import EngineError
from engine.validate import validate_campaign
from test_combat import scripted

PCF = f"entities/characters/{PC}.json"
POWER = {"name": "Maré do Fim", "effect": "água que dissolve o que toca (mapeada por efeito)", "discipline": "agua",
         "cost": "custo do rank", "rank": "intermediario", "stage": "contida"}
WITNESSED = [{"type": "combat", "summary": "Ana libera a Maré do Fim na praça", "actors": [PC], "location": "loc_vila",
              "witnesses": ["npc_bruno"], "importance": 6}]
EXHAUSTED = {"id": "esgotamento_severo", "since_turn": "T", "until": "horas"}


def stage(name: str) -> list[dict]:
    return [dict(POWER, stage=name)]


class HeritageTest(SandboxCase):
    def setUp(self) -> None:
        super().setUp()
        self.play(intent={"type": "meta.config"}, config={"heritage": "on"},
                  state_changes=[op("rules", "set", PCF, "abilities.heritage", stage("contida"))])

    def cast_turn(self, release: str | None, rank: str = "intermediario", extra=(), events=(), **kw) -> str:
        fame = "\n📈 Vila de Teste" if any(o.get("file") == "world/fame.json" for o in extra) else ""  # a fama que muda pede a linha (SL-70)
        tid = self.propose(events=list(events), narrative="— Maré do Fim! — e a maré sobe.\n\n💧 mana" + fame)  # a do custo (nº 37 A)
        c = self.reopen()
        magic.attach_cast(c, tid, magic.plan_cast(c, PC, "agua", rank, release=release, forma="a maré sobe", **kw)["cast"])
        if extra:
            turn = c.load_copy(f"turns/{tid}.json")
            turn["state_changes"] += list(extra)
            c.write_now(f"turns/{tid}.json", turn)
        return tid

    def applied(self, tid: str) -> dict:
        return apply_turn(self.reopen(), tid)

    def refused(self, code: str, tid: str) -> None:
        with self.assertRaises(ValidationFailed) as ctx:
            apply_turn(self.reopen(), tid)
        self.assertIn(code, ctx.exception.report.codes())
        turns_mod.discard_turn(self.reopen(), tid)

    def test_stage_unlocks_only_by_milestone_of_the_tier(self):
        self.assert_refused("RELEASE_UNLOCK", state_changes=[op("rules", "set", PCF, "abilities.heritage", stage("inicial"))])
        self.assert_refused("RELEASE_UNLOCK", state_changes=[op("rules", "set", PCF, "abilities.heritage", stage("inicial"),
                                                                reason="marco:sobreviveu")])  # sem o nível do marco
        self.assert_refused("RELEASE_UNLOCK", state_changes=[op("rules", "set", PCF, "abilities.heritage", stage("total"),
                                                                reason="marco:medio:sobreviveu ao cerco")])
        self.play(state_changes=[op("rules", "set", PCF, "abilities.heritage", stage("inicial"), reason="marco:medio:sobreviveu ao cerco")])
        self.play(state_changes=[op("rules", "set", PCF, "abilities.heritage", stage("total"), reason="marco:maior:venceu o wyrm")])
        self.assertEqual(self.char()["abilities"]["heritage"][0]["stage"], "total")

    def test_arc_milestone_is_not_a_power_tier(self):
        """Recado nº 31, decisão do autor ('sem Herança'): o marco de arco não é degrau; 'marco:arco:…' não libera estágio."""
        self.assert_refused("RELEASE_UNLOCK", state_changes=[op("rules", "set", PCF, "abilities.heritage", stage("inicial"),
                                                                reason="marco:arco:fundou a casa da represa")])

    def test_approved_retcon_fixes_the_stage_without_a_fake_milestone(self):
        """O estágio corrigido por decisão do autor (o efeito declara a natureza,
        release_stages.contida.effect) só passava com um 'marco:medio:…' que não houve. Como na promoção de rank, o
        /retcon aprovado (turno meta.retcon com 'retcon:<motivo>') corrige a ficha sem marco; fora dele, segue o marco."""
        fix = op("rules", "set", PCF, "abilities.heritage", stage("inicial"), reason="retcon:o efeito declara a natureza (decisão do autor)")
        self.assert_refused("RELEASE_UNLOCK", intent={"type": "meta.review"}, state_changes=[fix])
        self.play(intent={"type": "meta.retcon"}, state_changes=[fix])
        self.assertEqual(self.char()["abilities"]["heritage"][0]["stage"], "inicial")

    def test_trait_named_in_the_scene_marks_its_last_turn(self):
        """SM XI-4 (origins.json#mandatory_use): a bênção que a narração nomeia, pelo nome, pelo nome sem os parênteses ou
        por alias, ou que o turno cita como trait:<id>, registra last_relevant_turn sozinha. À mão, a dante marcou 4 vezes
        em 227 turnos e o UNUSED_TRAIT acusava o Vislumbre que a prosa nomeou 9 vezes (achado dante T000225)."""
        sight = {"id": "olho", "name": "Olho Antigo (Vislumbre)", "kind": "major", "aliases": ["Pupila Dupla"], "narrative_only": True}
        luck = [{"id": f"sorte_{n}", "name": f"Sorte de Apeiron: {n}", "kind": "minor", "narrative_only": True} for n in ("o rio", "a ponte")]
        self.play(intent={"type": "meta.config"}, state_changes=[op("rules", "append", PCF, "abilities.traits", t) for t in [sight, *luck]])
        unused = lambda: {w["message"].split("'")[1] for w in validate_campaign(self.reopen()).warnings if w["code"] == "UNUSED_TRAIT"}  # noqa: E731
        self.play(narrative="Ana espera na beira da estrada.")  # leva 337: o UNUSED_TRAIT só cobra depois do primeiro turno de jogo
        self.assertTrue({"olho", "sorte_o rio"} <= unused())
        self.play(narrative="Ana fecha os olhos; o vislumbre abre um segundo à frente.")
        tid = self.reopen().meta["current"]["turn"]
        self.assertEqual(self.char()["abilities"]["traits"][-3]["last_relevant_turn"], tid)
        self.assertNotIn("olho", unused())
        self.play(narrative="Uma Sorte de Apeiron qualquer.")  # o prefixo de duas bênçãos não marca nenhuma
        self.assertTrue({"sorte_o rio", "sorte_a ponte"} <= unused())
        self.play(state_changes=[op("rules", "set", PCF, "abilities.traits[id=sorte_a ponte].name", "Sorte de Apeiron: a ponte",
                                    reason="trait:sorte_a ponte")])
        self.assertNotIn("sorte_a ponte", unused())
        # klein T000010 (SL-09): o traço manda gravar a mana com reason invocacao:<turno>; o prefixo do id marca o uso
        army = {"id": "invocacao_de_exercito", "name": "Invocação de exército (semente)", "kind": "minor", "narrative_only": True}
        self.play(intent={"type": "meta.config"}, state_changes=[op("rules", "append", PCF, "abilities.traits", army)])
        self.assertIn("invocacao_de_exercito", unused())
        self.play(narrative="O soldadinho cinza corre para o lobo.",
                  state_changes=[op("rules", "set", PCF, "abilities.traits[id=invocacao_de_exercito].kind", "minor", reason="invocacao:rodada 1")])
        self.assertNotIn("invocacao_de_exercito", unused())

    def test_locked_trait_waits_for_its_milestone(self):
        """traits[].locked_until (a trava num campo que o engine
        ignorava acusava UNUSED_TRAIT): travado não acusa; a trava sai pelo marco do nível ou acima,
        como o estágio da Herança (RELEASE_UNLOCK)."""
        lock = {"id": "usurpacao", "name": "Usurpação", "kind": "supreme", "locked_until": "marco:medio", "narrative_only": True}
        self.play(intent={"type": "meta.config"}, state_changes=[op("rules", "append", PCF, "abilities.traits", lock)])
        unused = [w["message"] for w in validate_campaign(self.reopen()).warnings if w["code"] == "UNUSED_TRAIT"]
        self.assertFalse([m for m in unused if "usurpacao" in m], unused)
        path = "abilities.traits[id=usurpacao].locked_until"
        self.assert_refused("TRAIT_LOCKED", state_changes=[op("rules", "set", PCF, path, None)])
        self.assert_refused("TRAIT_LOCKED", state_changes=[op("rules", "set", PCF, path, None, reason="marco:menor:aprendeu a ler")])
        self.play(state_changes=[op("rules", "set", PCF, path, None, reason="marco:maior:venceu o wyrm")])
        self.assertIsNone(self.char()["abilities"]["traits"][-1]["locked_until"])
        self.assert_refused("SCHEMA", intent={"type": "meta.config"}, state_changes=[op("rules", "set", PCF, path, "medio")])
        # o texto da regra do marco (milestones.origin_work, leva 47) não é um nível de marco
        self.assert_refused("SCHEMA", intent={"type": "meta.config"}, state_changes=[op("rules", "set", PCF, path, "marco:origin_work")])

    def test_reading_the_player_and_the_contained_stage(self):
        """Decisões do autor de 2026-10-20, só regra: o 'mapear por
        efeito' é da criação, e no lance o elemento declarado vence ('Feuer Bogen' virou Qual Kreis de terra); a contida passa
        por magia comum; o redutor vale na disciplina inteira; manter efeito contínuo tem teste, e o sempre ligado fica de fora."""
        her = self.u.rules("origins")["origins"]["heritage"]
        self.assertIn("no lance, o elemento", " ".join(her["protocol"]))
        self.assertIn("efeito canônico", " ".join(her["protocol"]))
        self.assertIn("quem vê não vê anomalia", her["release_stages"]["contida"]["effect"])
        self.assertNotIn("witnesses_fame", her["release_stages"]["contida"])
        self.assertIn("disciplina inteira", her["cost_reduction"]["rule"])
        sustain = self.u.rules("magic")["sustain"]
        self.assertEqual(sustain["second_effect_dc"], 10)
        self.assertIn("sempre ligado", sustain["rule"])

    def test_release_costs_and_ceiling(self):
        c = self.reopen()
        with self.assertRaises(EngineError) as ctx:
            magic.plan_cast(c, PC, "agua", "intermediario", release="inicial")
        self.assertEqual(ctx.exception.code, "RELEASE_LOCKED")
        normal = magic.plan_cast(c, PC, "agua", "intermediario", release="contida")["cast"]
        self.assertEqual(normal["cost"], 15)
        self.play(state_changes=[op("rules", "set", PCF, "abilities.heritage", stage("total"), reason="marco:supremo:desafiou uma Potência")])
        c = self.reopen()
        first = magic.plan_cast(c, PC, "agua", "intermediario", release="inicial")["cast"]
        self.assertEqual((first["cost"], first["potency_multiplier"], first["effective_rank"]), (30, 2.0, "intermediario"))
        res = magic.plan_cast(c, PC, "agua", "intermediario", release="total")
        total = res["cast"]
        self.assertEqual((total["cost"], total["effective_rank"]), (75, "avancado"))

        # diz que a escala é da ficha, com o rank efetivo só no choque de potência (decisão do autor, 2026-10-20)
        self.assertIn(f"liberação total de {total['heritage_power']}", res["line"])
        self.assertIn("scale --potencia avancado", res["provenance"])
        with self.assertRaises(EngineError) as ctx:
            magic.plan_cast(c, PC, "agua", "iniciante", release="total", overcharge=20)
        self.assertEqual(ctx.exception.code, "BAD_OVERCHARGE")
        with self.assertRaises(EngineError) as ctx:  # ×10 é o teto aceito: o limite agora é a mana (5 × 10 × 5 = 250 > 100)
            magic.plan_cast(c, PC, "agua", "iniciante", release="total", overcharge=10)
        self.assertEqual(ctx.exception.code, "MANA_INSUFFICIENT")
        self.play(state_changes=[op("rules", "set", PCF, "abilities.disciplines.fogo", "iniciante")])
        with self.assertRaises(EngineError) as ctx:
            magic.plan_cast(self.reopen(), PC, "fogo", "iniciante", release="contida")  # fogo nativo: sem poder herdado
        self.assertEqual(ctx.exception.code, "RELEASE_LOCKED")

    def test_release_stage_is_per_power(self):
        """Com dois poderes herdados na mesma disciplina, o estágio era o
        do primeiro, e --release inicial valia para o que ainda está contido. O estágio é do poder (SM XI-5): com
        estágios diferentes, --power diz qual. O redutor de custo segue valendo para a disciplina (decisão do autor)."""
        sealed = dict(POWER, name="Selo Fundo", stage="contida")
        self.play(state_changes=[op("rules", "set", PCF, "abilities.heritage", [dict(POWER, stage="inicial"), sealed],
                                    reason="marco:medio:sobreviveu ao cerco")])
        c = self.reopen()
        with self.assertRaises(EngineError) as ctx:
            magic.plan_cast(c, PC, "agua", "intermediario", release="inicial")
        self.assertEqual(ctx.exception.code, "HERITAGE_AMBIGUOUS")
        with self.assertRaises(EngineError) as ctx:
            magic.plan_cast(c, PC, "agua", "intermediario", release="inicial", power="Selo Fundo")
        self.assertEqual(ctx.exception.code, "RELEASE_LOCKED")
        cast = magic.plan_cast(c, PC, "agua", "intermediario", release="inicial", power="Maré do Fim")["cast"]
        self.assertEqual(cast["heritage_power"], "Maré do Fim")
        self.assertTrue(self.applied(self.cast_turn("inicial", power="Maré do Fim"))["ok"])  # o apply recomputa com o mesmo poder

    def cli(self, *argv: str) -> str:
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(cli.main(list(argv)), 0)
        return out.getvalue()

    def test_signature_shows_where_the_gm_looks(self):
        """Recado nº 2 do Designer (2026-10-31): a cena de poder é a que mais se refaz; o som saiu
        'zumbido' contra o 'assobio e estalo' do JSON da mesa, que ninguém abre na hora do golpe. A assinatura
        (abilities.heritage[].assinatura, rules/origins.json#origins.heritage.signature) sai numa linha 🎨 no turn add, só
        pelo nome exato da ficha e de quem está em scene.present, e no cast do poder conhecido. Formato errado é schema."""
        sig = {"escala": "onda que cobre a praça", "cor": "verde-escuro", "som": "rugido de maré; sino depois"}
        line = "🎨 Maré do Fim: onda que cobre a praça · verde-escuro · rugido de maré; sino depois"
        for bad in ({"escala": "x", "cor": "y"}, dict(sig, som="z" * 61), "rugido"):
            self.assert_refused("HERITAGE_SCHEMA", state_changes=[op("rules", "set", PCF, "abilities.heritage", [dict(POWER, assinatura=bad)])])
        calm = dict(POWER, name="Véu Calmo")
        self.play(state_changes=[op("rules", "set", PCF, "abilities.heritage", [dict(POWER, assinatura=sig)])])
        root = str(self.c.root)
        self.assertIn(line, self.cli("cast", root, "--caster", PC, "--discipline", "agua", "--forma", "a maré sobe", "--rank", "intermediario"))
        turns_mod.new_turn(self.reopen(), "ergo a maré", "magic.cast")
        said = "set narrative 'Ana ergue a mão; a Maré do Fim sobe.'"
        self.assertEqual(turns_mod.add_pieces(self.reopen(), [said])["signatures"], [line])
        self.assertIn(line, self.cli("turn", "add", root, said))
        self.assertEqual(json.loads(self.cli("turn", "add", root, said, "--json"))["data"]["signatures"], [line])
        self.assertEqual(turns_mod.add_pieces(self.reopen(), ["set narrative 'Ana ergue a mão; a maré sobe.'"])["signatures"], [])
        self.assertEqual(turns_mod.add_pieces(self.reopen(), [said, "set scene.present npc_bruno"])["signatures"], [])  # dono fora
        turns_mod.discard_turn(self.reopen(), turns_mod.next_turn_id(self.c))
        # dois poderes na disciplina: o cast só mostra o do --power; sem assinatura, nada; o nome longo vence o que contém
        self.play(state_changes=[op("rules", "set", PCF, "abilities.heritage", [dict(POWER, assinatura=sig), calm,
                                                                                 dict(POWER, name="Maré", assinatura=sig)])])
        cast = ("cast", root, "--caster", PC, "--discipline", "agua", "--forma", "a maré sobe", "--rank", "intermediario")
        self.assertNotIn("🎨", self.cli(*cast))
        self.assertNotIn("🎨", self.cli(*cast, "--power", "Véu Calmo"))
        self.assertIn(line, self.cli(*cast, "--power", "Maré do Fim"))
        turns_mod.new_turn(self.reopen(), "ergo a maré", "magic.cast")
        self.assertEqual(turns_mod.add_pieces(self.reopen(), ["set narrative 'o Véu Calmo cai; a Maré do Fim sobe.'"])["signatures"], [line])

    def test_trait_reduces_inherited_cost_only(self):
        eyes = {"id": "seis_olhos", "name": "Seis Olhos", "last_relevant_turn": None, "mechanics": {"heritage_cost_multiplier": 0.2}}
        self.play(state_changes=[op("rules", "append", PCF, "abilities.traits", eyes),
                                 op("rules", "set", PCF, "abilities.disciplines.fogo", "iniciante"),
                                 op("rules", "set", PCF, "abilities.heritage", stage("total"), reason="marco:maior:venceu o wyrm")])
        c = self.reopen()
        self.assertEqual(magic.plan_cast(c, PC, "agua", "intermediario")["cast"]["cost"], 3)  # 15 × 0,2
        plan = magic.plan_cast(c, PC, "agua", "intermediario", release="total")
        self.assertEqual(plan["cast"]["cost"], 15)  # 15 × 5 × 0,2: os Seis Olhos pagam a liberação total
        self.assertIn("seis_olhos: custo herdado 75 × 0.2 → 15", plan["provenance"])
        self.assertEqual(magic.plan_cast(c, PC, "agua", "iniciante")["cast"]["cost"], 1)  # 5 × 0,2 = 1, nunca 0
        self.assertEqual(magic.plan_cast(c, PC, "fogo", "iniciante")["cast"]["cost"], 5)  # fogo nativo: sem redutor
        self.assertTrue(self.applied(self.cast_turn("contida"))["ok"])  # o apply recomputa o mesmo custo
        self.play(state_changes=[op("rules", "set", PCF, "abilities.traits", [dict(eyes, mechanics={"heritage_cost_multiplier": 1.5})])])
        with self.assertRaises(EngineError) as ctx:
            magic.plan_cast(self.reopen(), PC, "agua", "intermediario")
        self.assertEqual(ctx.exception.code, "BAD_COST_MULTIPLIER")

    def test_total_release_exhausts_and_blocks_the_next(self):
        self.play(state_changes=[op("rules", "set", PCF, "abilities.heritage", stage("total"), reason="marco:maior:venceu o wyrm")])
        self.refused("RELEASE_EXHAUSTION", self.cast_turn("total"))
        self.assertTrue(self.applied(self.cast_turn("total", extra=[op("rules", "append", PCF, "conditions", EXHAUSTED)]))["ok"])
        c = self.reopen()
        with self.assertRaises(EngineError) as ctx:
            magic.plan_cast(c, PC, "agua", "iniciante", release="inicial")
        self.assertEqual(ctx.exception.code, "EXHAUSTED")
        self.assertEqual(magic.plan_cast(c, PC, "agua", "iniciante")["cast"]["cost"], 5)  # magia comum segue possível

    def test_witnessed_release_is_anomaly_fame(self):
        self.play(state_changes=[op("rules", "set", PCF, "abilities.heritage", stage("inicial"), reason="marco:medio:sobreviveu ao cerco")])
        self.refused("HERITAGE_FAME", self.cast_turn("inicial", events=WITNESSED))
        fame = op("world", "set", "world/fame.json", "regions", {"loc_vila": {"renome": 25, "reputacao": 40, "epithets": ["a da maré"]}})
        self.assertTrue(self.applied(self.cast_turn("inicial", events=WITNESSED, extra=[fame]))["ok"])
        self.assertTrue(self.applied(self.cast_turn("inicial"))["ok"])  # sem testemunha, sem fama

    def test_heritage_is_intransferable(self):
        npc = character("npc_varek", name="Varek")
        self.assert_refused("HERITAGE_NOT_PC", intent={"type": "creation.npc"},
                            state_changes=[create("rules", "entities/characters/npc_varek.json", dict(npc, abilities=dict(npc["abilities"], heritage=[POWER])))])
        taught = copy.deepcopy(npc)
        taught["abilities"]["techniques"] = ["maré do fim"]
        self.assert_refused("HERITAGE_NOT_PC", intent={"type": "creation.npc"},
                            state_changes=[create("rules", "entities/characters/npc_varek.json", taught)])
        self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_varek.json", npc)])
        self.assert_refused("HERITAGE_SCHEMA", state_changes=[op("rules", "set", PCF, "abilities.heritage", [dict(POWER, discipline="terra")])])
        res = self.play(events=WITNESSED, state_changes=[op("world", "set", "world/fame.json", "regions",
                                                            {"loc_vila": {"renome": 10, "reputacao": 50, "epithets": ["Maré do Fim"]}})])
        self.assertIn("HERITAGE_NAME_LEAK", [w["code"] for w in res["warnings"]])


def beast(cid: str, guild_rank: str) -> dict:
    b = character(cid, name=cid, hp=30, mana=(0, 0), location="loc_vila")
    b["profile"]["race"] = None
    b["monster"] = {"guild_rank": guild_rank, "species": "fera_teste", "stats_reason": "teste de barreira"}
    return b


class BodyAndBarrierTest(SandboxCase):
    """rules/origins.json#heritage.body_and_barrier (Klein Caelwyn, 2026-10-05): mecânicas OPT-IN da ficha — barreira
    sempre ligada barra o golpe antes do dado; técnica herdada carrega o golpe com o rank e o custo da disciplina."""

    def setUp(self) -> None:
        super().setUp()
        self.play(intent={"type": "meta.config"}, config={"heritage": "on"},
                  state_changes=[op("rules", "set", PCF, "abilities.heritage", stage("contida"))])
        self.play(intent={"type": "creation.npc"}, state_changes=[
            create("world", "entities/characters/npc_fera_d.json", beast("npc_fera_d", "D")),
            create("world", "entities/characters/npc_fera_b.json", beast("npc_fera_b", "B"))])

    def trait(self, **mechanics):
        self.play(intent={"type": "meta.config"},
                  state_changes=[op("rules", "set", PCF, "abilities.traits", [{"id": "vazio", "name": "Infinito", "mechanics": mechanics}])])

    def test_without_the_trait_nothing_changes(self):
        tid = self.propose(intent={"type": "combat.attack"})
        res = combat.run_attack(self.reopen(), "npc_fera_d", PC, turn=tid, rng=scripted(10))
        self.assertNotEqual(res["degree"], "blocked")
        with self.assertRaises(EngineError) as ctx:
            combat.run_attack(self.reopen(), PC, "npc_fera_d", weapon="desarmado", discipline="agua")
        self.assertEqual(ctx.exception.code, "HERITAGE_STRIKE")

    def test_barrier_blocks_at_or_below_its_rank_for_free(self):
        self.trait(always_on_barrier="agua")  # Ana: água intermediário; fera D = intermediário
        tid = self.propose(intent={"type": "combat.attack"})
        res = combat.run_attack(self.reopen(), "npc_fera_d", PC, turn=tid, rng=scripted(20))
        self.assertEqual((res["degree"], len(res["rolls"])), ("blocked", 1))  # o golpe rola; o que pousa, ela barra
        self.assertFalse(self.reopen().load(f"turns/{tid}.json")["state_changes"])

    def test_barrier_acts_only_on_what_lands(self):
        """O attack barrava antes do dado e da reação, e a barreira
        se mostrava num golpe que erraria ou que o PC esquivaria. Ordem do autor: escala → acerto → reação → barreira só
        no que pousa (rules/origins.json#heritage.body_and_barrier)."""
        self.trait(always_on_barrier="agua")
        tid = self.propose(intent={"type": "combat.attack"})
        res = combat.run_attack(self.reopen(), "npc_fera_d", PC, turn=tid, rng=scripted(1))
        self.assertNotEqual(res["degree"], "blocked")
        self.assertNotIn("Infinito", res["line"])  # errou: nada encostou na barreira
        turns_mod.discard_turn(self.reopen(), tid)
        tid = self.propose(intent={"type": "combat.attack"})
        res = combat.run_attack(self.reopen(), "npc_fera_d", PC, turn=tid, rng=scripted(15, 20), esquiva=True)
        self.assertTrue(res.get("defended"))
        self.assertNotIn("Infinito", res["line"])  # esquivou: a barreira fica escondida
        turns_mod.discard_turn(self.reopen(), tid)
        tid = self.propose(intent={"type": "combat.attack"})
        combat.run_attack(self.reopen(), "npc_fera_b", PC, turn=tid, rng=scripted(1))  # acima do rank dela, mas errou
        self.assertFalse(self.reopen().load(f"turns/{tid}.json")["state_changes"])  # sem mana gasta

    def test_barrier_only_stops_what_comes_in(self):
        """Achado klein_caelwyn T000190–T000192: com o 'barrado' na tela, o GM ofereceu 'abrir a barreira para aparar
        de verdade', como se ela travasse o portador. A régua do turn new e a linha do attack dizem que ela só para o
        que entra (rules/origins.json#heritage.body_and_barrier.always_on_barrier.outgoing; SM §39 erro 32)."""
        from engine import rules as R

        u = self.reopen().universe
        self.assertFalse(any("barreira sempre ligada" in line for line in R.scale_ruler(u, self.char())))
        self.trait(always_on_barrier="agua")
        ruler = R.scale_ruler(u, self.char())
        self.assertTrue(any(line.startswith("barreira sempre ligada — Infinito (agua intermediario): só para o que entra")
                            for line in ruler), ruler)
        tid = self.propose(intent={"type": "combat.attack"})
        res = combat.run_attack(self.reopen(), "npc_fera_d", PC, turn=tid, rng=scripted(20))
        self.assertIn(f"{PC} segue agindo: a barreira só para o que entra", res["line"])

    def test_three_ranks_below_does_not_reach(self):
        """Decisão do autor (2026-10-19, Intermediário contra
        Rei): golpe 3+ ranks abaixo não chega, narrado e sem dado; 2 abaixo rola com desvantagem, e a surpresa existe
        (rules/ranks.json#scale_resolution.narrative_miss_if_rank_below_at_least)."""
        self.play(state_changes=[op("rules", "set", PCF, "abilities.disciplines.agua", "santo", reason="marco:teste"),
                                 create("world", "entities/characters/npc_fera_f.json", beast("npc_fera_f", "F"))])
        tid = self.propose(intent={"type": "combat.attack"})
        res = combat.run_attack(self.reopen(), "npc_fera_f", PC, turn=tid, rng=scripted(20))  # iniciante × santo: 3 abaixo
        self.assertEqual((res["degree"], res["rolls"]), ("auto_failure", []))
        self.assertIn("não chega", res["line"])
        self.assertIn("não chega", checks.run_scale(self.reopen(), "npc_fera_f", "espada", vs=PC)["line"])
        res = combat.run_attack(self.reopen(), "npc_fera_d", PC, turn=tid, rng=scripted(20, 20))  # intermediário: 2 abaixo
        self.assertEqual(res["rolls"][0]["mode"], "dis")

    def test_barrier_above_its_rank_costs_mana_and_falls_without_it(self):
        self.trait(always_on_barrier="agua")
        tid = self.propose(intent={"type": "combat.attack"})
        res = combat.run_attack(self.reopen(), "npc_fera_b", PC, turn=tid, rng=scripted(20))  # B = avançado > intermediário
        self.assertEqual(res["degree"], "blocked")
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])
        self.assertEqual(self.char()["stats"]["mana"]["current"], 100 - 40)  # ranks.json#mana_cost.avancado
        self.play(state_changes=[op("rules", "set", PCF, "stats.mana.current", 10)])
        tid = self.propose(intent={"type": "combat.attack"})
        res = combat.run_attack(self.reopen(), "npc_fera_b", PC, turn=tid, rng=scripted(20))
        self.assertNotEqual(res["degree"], "blocked")
        self.assertIn("cai", res["line"])

    def test_dome_covers_the_chosen_ally_with_the_bearers_barrier(self):
        """Achado dante T000193: a cúpula Anhaben do Dante cobre quem ele escolhe, e o vocabulário não tinha palavra para
        isso. Decisões do autor (2026-11-07): barrier_over_others + attack --cupula <portador>; a régua e a mana são as da
        barreira do portador; não gasta reação (rules/origins.json#heritage.body_and_barrier.always_on_barrier.over_others)."""
        from engine import outside_powers

        self.trait(always_on_barrier="agua")  # sem a palavra, a cúpula recusa antes do dado
        tid = self.propose(intent={"type": "combat.attack"})
        with self.assertRaises(EngineError) as ctx:
            combat.run_attack(self.reopen(), "npc_fera_d", "npc_carla", turn=tid, rng=scripted(20), cupula=PC)
        self.assertEqual(ctx.exception.code, "DOME")
        self.assertFalse(self.reopen().load(f"turns/{tid}.json").get("rolls"))
        turns_mod.discard_turn(self.reopen(), tid)
        self.trait(always_on_barrier="agua", barrier_over_others=True)
        u = self.reopen().universe
        self.assertEqual(outside_powers.trait_issues(u, self.char()["abilities"]["traits"][0]), ([], []))
        tid = self.propose(intent={"type": "combat.attack"})
        res = combat.run_attack(self.reopen(), "npc_fera_d", "npc_carla", turn=tid, rng=scripted(20), cupula=PC)
        self.assertEqual(res["degree"], "blocked")  # D = intermediário: até o rank, sem custo
        self.assertIn(f"a cúpula de {PC} sobre npc_carla", res["line"])
        res = combat.run_attack(self.reopen(), "npc_fera_b", "npc_carla", turn=tid, rng=scripted(20), cupula=PC)
        self.assertEqual(res["degree"], "blocked")  # B acima do rank: a mana sai do portador
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])
        self.assertEqual(self.char()["stats"]["mana"]["current"], 100 - 40)
        self.play(state_changes=[op("rules", "set", PCF, "stats.mana.current", 10)])
        tid = self.propose(intent={"type": "combat.attack"})
        res = combat.run_attack(self.reopen(), "npc_fera_b", "npc_carla", turn=tid, rng=scripted(20, 4, 4), cupula=PC)
        self.assertNotEqual(res["degree"], "blocked")
        self.assertIn("sobre npc_carla cai", res["line"])
        for who, code in (("npc_davi", "DOME_FAR"), (PC, "BAD_ARGS")):  # Davi está em Ars; o próprio portador não se cobre
            with self.assertRaises(EngineError) as ctx:
                combat.run_attack(self.reopen(), "npc_fera_d", who, turn=tid, rng=scripted(20), cupula=PC)
            self.assertEqual(ctx.exception.code, code)

    def test_heritage_strike_uses_the_discipline_rank_and_costs_mana(self):
        self.trait(heritage_strike=["agua"])
        tid = self.propose(intent={"type": "combat.attack"})
        res = combat.run_attack(self.reopen(), PC, "npc_fera_d", weapon="desarmado", discipline="agua", turn=tid, rng=scripted(15, 4))
        self.assertEqual(res["rolls"][0]["formula"], "1d20+1")  # FOR 8 → −1; água intermediário +2 (não a espada, que ela não tem)
        self.assertEqual(res["rolls"][1]["formula"], "1d8")  # extra intermediário + (1 + mod −1)
        self.assertTrue(apply_turn(self.reopen(), tid)["ok"])
        self.assertEqual(self.char()["stats"]["mana"]["current"], 100 - 15)  # mana_cost.intermediario
        self.play(state_changes=[op("rules", "set", PCF, "stats.mana.current", 10)])
        with self.assertRaises(EngineError) as ctx:
            combat.run_attack(self.reopen(), PC, "npc_fera_d", weapon="desarmado", discipline="agua")
        self.assertEqual(ctx.exception.code, "NO_MANA")

    def test_chosen_curse_turns_the_barrier_off_while_sleeping(self):
        """A maldição que o jogador escolheu desliga a barreira numa
        situação definida (origins.json#heritage.body_and_barrier.always_on_barrier.source_limits). O traço declara
        mechanics.barrier_off_when com condições de combat.json#conditions; com o portador nela, o golpe passa."""
        self.play(intent={"type": "meta.config"}, state_changes=[op("rules", "set", PCF, "abilities.traits", [
            {"id": "vazio", "name": "Infinito", "mechanics": {"always_on_barrier": "agua"}},
            {"id": "sono_do_pai", "name": "O Sono do Pai", "mechanics": {"barrier_off_when": ["dormindo"]}}])])
        tid = self.propose(intent={"type": "combat.attack"})
        self.assertEqual(combat.run_attack(self.reopen(), "npc_fera_d", PC, turn=tid, rng=scripted(20))["degree"], "blocked")
        turns_mod.discard_turn(self.reopen(), tid)
        self.play(state_changes=[op("rules", "append", PCF, "conditions", {"id": "dormindo", "since_turn": "T"})])
        tid = self.propose(intent={"type": "combat.attack"})
        res = combat.run_attack(self.reopen(), "npc_fera_d", PC, turn=tid, rng=scripted(20))
        self.assertNotEqual(res["degree"], "blocked")
        self.assertIn("O Sono do Pai", res["line"])
        for wrong in (["dormido"], [{"id": "dormindo"}], "dormindo"):
            bad = [{"id": "sono", "name": "Sono", "mechanics": {"barrier_off_when": wrong}}]
            self.assert_refused("SCHEMA", state_changes=[op("rules", "set", PCF, "abilities.traits", bad)])

    def test_attack_never_writes_into_an_applied_turn(self):
        """Caminho do próprio engine: o custo da Herança entrava no registro já
        aplicado antes de o attach_roll recusar o turno (engine/combat.py#_stage_inc; AGENTS.md §4)."""
        self.trait(heritage_strike=["agua"])
        tid = self.propose(intent={"type": "combat.attack"})
        apply_turn(self.reopen(), tid)
        before = self.reopen().load(f"turns/{tid}.json")
        with self.assertRaises(EngineError) as ctx:
            combat.run_attack(self.reopen(), PC, "npc_fera_d", weapon="desarmado", discipline="agua", turn=tid, rng=scripted(15, 4))
        self.assertEqual(ctx.exception.code, "TURN_NOT_PROPOSED")
        self.assertEqual(before, self.reopen().load(f"turns/{tid}.json"))


ANCHOR ={"id": "todo_poderoso", "name": "Todo-Poderoso", "mechanics": {}, "narrative_only": True}
ANCHORED = {"name": "Visão do Futuro", "effect": "vê os futuros possíveis (sem disciplina natural)", "discipline": "heranca",
            "anchor": "todo_poderoso", "stage": "contida"}
GIFT = {"id": "letra_a", "name": "Letra A", "source": f"dom:{PC}", "mechanics": {"FOR": 2}}
NPCF = "entities/characters/npc_varek.json"


class AnchorAbsorbLendTest(SandboxCase):
    """Poder herdado sem disciplina natural ancora num traço
    (rules/origins.json#heritage.anchor); a barreira absorve com o teto de um descanso leve por dia (#heritage.absorption);
    o Reencarnado empresta um fragmento a um NPC com a mana reservada (#heritage.lent_power)."""

    def setUp(self) -> None:
        super().setUp()
        self.play(intent={"type": "meta.config"}, config={"heritage": "on"},
                  state_changes=[op("rules", "set", PCF, "abilities.heritage", stage("contida"))])

    def test_power_without_natural_discipline_anchors_on_a_trait(self):
        self.assert_refused("HERITAGE_SCHEMA", state_changes=[op("rules", "set", PCF, "abilities.heritage", [POWER, ANCHORED])])
        self.play(state_changes=[op("rules", "append", PCF, "abilities.traits", ANCHOR),
                                 op("rules", "set", PCF, "abilities.heritage", [POWER, ANCHORED])])
        c = self.reopen()
        self.assertEqual(magic.plan_cast(c, PC, "heranca", "intermediario", forma="lê o próximo golpe")["cast"]["cost"], 15)
        with self.assertRaises(EngineError) as ctx:  # o rank é o maior da ficha (agua = intermediario)
            magic.plan_cast(c, PC, "heranca", "avancado", forma="lê a batalha inteira")
        self.assertEqual(ctx.exception.code, "RANK_TOO_LOW")
        self.assertEqual(checks.actor_rank(self.char(), "heranca", c.universe), "intermediario")  # scale e check --rank-of

    def test_absorption_stops_at_a_light_rest_per_day(self):
        absorb = op("rules", "inc", PCF, "stats.mana.current", 15, reason="absorcao:vazio")
        self.play(state_changes=[op("rules", "set", PCF, "stats.mana.current", 50)])
        self.assert_refused("ABSORB_CAP", state_changes=[absorb])  # sem traço com mana_absorb
        self.play(state_changes=[op("rules", "append", PCF, "abilities.traits",
                                    {"id": "vazio", "name": "Infinito", "mechanics": {"always_on_barrier": "agua", "mana_absorb": True}})])
        self.play(state_changes=[absorb])  # 15 ≤ 25 = 0,25 × 100
        self.assert_refused("ABSORB_CAP", state_changes=[absorb])  # 30 no mesmo dia
        turns_mod.advance_time(self.reopen(), 1440)
        self.play(state_changes=[absorb])
        self.assertEqual(self.char()["stats"]["mana"]["current"], 80)

    def test_lent_power_reserves_the_pcs_mana(self):
        npc = character("npc_varek", name="Varek", traits=[GIFT])
        reserve = op("rules", "set", PCF, "stats.mana.reserved", [{"to": "npc_varek", "trait": "letra_a", "amount": 30}])
        self.assert_refused("LENT_POWER", intent={"type": "creation.npc"}, state_changes=[create("rules", NPCF, npc)])
        self.assert_refused("LENT_POWER", intent={"type": "creation.npc"}, state_changes=[create("rules", NPCF, npc), reserve])
        self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", NPCF, npc), reserve,
                                                                   op("rules", "set", PCF, "stats.mana.current", 70)])
        res = self.play(state_changes=[op("rules", "set", NPCF, "status", "dead")])
        self.assertIn("LENT_POWER_BACK", [w["code"] for w in res["warnings"]])

    def test_lend_free_and_blood_need_no_reserve(self):
        """Quem nasce de portador ou do PC leva o dom com source 'sangue:<PC>', sem reserva; traço do PC com
        mechanics.lend_free dispensa a reserva do dom (origins.json#origins.heritage.lent_power, autor 2026-11-02)."""
        child = character("npc_filho", name="Filho", traits=[{**GIFT, "source": f"sangue:{PC}"}])
        self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", "entities/characters/npc_filho.json", child)])
        npc = character("npc_varek", name="Varek", traits=[GIFT])
        self.assert_refused("LENT_POWER", intent={"type": "creation.npc"}, state_changes=[create("rules", NPCF, npc)])
        self.play(state_changes=[op("rules", "append", PCF, "abilities.traits",
                                    {"id": "doador", "name": "Doador", "mechanics": {"lend_free": True}})])
        self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", NPCF, npc)])

    def test_rest_does_not_list_the_lent_mana_as_recovery(self):
        """Com 30 emprestados o teto é max − 30, e a pendência
        'Recuperação … mana 70/100' voltava a cada turno (origins.json#origins.heritage.lent_power)."""
        npc = character("npc_varek", name="Varek", traits=[GIFT])
        reserve = op("rules", "set", PCF, "stats.mana.reserved", [{"to": "npc_varek", "trait": "letra_a", "amount": 30}])
        self.play(intent={"type": "creation.npc"}, state_changes=[create("rules", NPCF, npc), reserve,
                                                                   op("rules", "set", PCF, "stats.mana.current", 70)])
        rec = lambda res: [p for p in (res.get("world_tick") or {}).get("pending", []) if p.startswith("Recuperação")]
        self.assertFalse(rec(turns_mod.advance_time(self.reopen(), 1440)))
        self.play(state_changes=[op("rules", "set", PCF, "stats.mana.current", 60)])
        self.assertIn("mana 60/70", rec(turns_mod.advance_time(self.reopen(), 1440))[0])

    def test_table_rule_opens_the_heritage_names_to_who_carries_the_gift(self):
        """A regra de mesa TR0001 manda o PC dar os nomes da obra aos seus
        portadores, e o HERITAGE_NOT_PC recusava. A exceção é dado da campanha (world/table_rules.json, 'nomes_herdados': as
        fontes de traço cujo portador pode usar o nome da técnica herdada); o sistema não muda: sem a regra, ou sem o dom,
        segue recusado, e a Herança em ficha de NPC nunca passa."""
        reserve = op("rules", "set", PCF, "stats.mana.reserved", [{"to": "npc_varek", "trait": "letra_a", "amount": 30}])
        carrier, stranger = character("npc_varek", name="Varek", traits=[GIFT]), character("npc_lis", name="Lis")
        for ch in (carrier, stranger):
            ch["abilities"]["techniques"] = [{"name": "Maré do Fim", "mechanics": {"initiative": 1}, "source": f"tutor:{PC}"}]
        born = dict(intent={"type": "creation.npc"}, state_changes=[create("rules", NPCF, carrier), reserve,
                                                                     op("rules", "set", PCF, "stats.mana.current", 70)])
        self.assert_refused("HERITAGE_NOT_PC", **born)
        rule = {"id": "TR0001", "scope": "mundo", "turn": "T", "text": "o PC dá os nomes da obra aos seus", "nomes_herdados": [f"dom:{PC}"]}
        self.play(intent={"type": "meta.config"}, state_changes=[op("world", "set", "world/table_rules.json", "rules", [rule])])
        self.play(**born)
        self.assert_refused("HERITAGE_NOT_PC", intent={"type": "creation.npc"},
                            state_changes=[create("rules", "entities/characters/npc_lis.json", stranger)])

    def test_power_dial_floor_warns_below_it(self):
        res = self.play(intent={"type": "meta.config"}, config={"starting_power": "overpower"})
        self.assertIn("POWER_BELOW_DIAL", [w["code"] for w in res["warnings"]])
        self.play(state_changes=[op("rules", "set", PCF, "abilities.disciplines", {"agua": "rei", "fogo": "santo"}, reason="marco:a ficha da criação"),
                                 op("rules", "set", PCF, "stats.attributes.INT", 18),
                                 op("rules", "set", PCF, "stats.attributes.CON", 18),
                                 op("rules", "set", PCF, "stats.attributes.CAR", 18)])
        self.assertNotIn("POWER_BELOW_DIAL", [w["code"] for w in validate_campaign(self.reopen()).warnings])  # o apply só mostra aviso novo


if __name__ == "__main__":
    unittest.main()


BOW = {"name": "Arco Santo", "effect": "flechas de luz do céu", "discipline": "heranca", "anchor": "todo_poderoso", "stage": "contida",
       "assinatura": {"escala": "arco do tamanho da praça", "cor": "azul-branco", "som": "zumbido → estrondo → sino",
                      "gesto": "grita o nome; cai calmo"}}
SHADOW = {"name": "Passo de Sombra", "effect": "atravessa a própria sombra", "discipline": "heranca", "anchor": "todo_poderoso",
          "stage": "contida"}
HYMN = {"name": "Hino: Muralha", "effect": "muralha de luz", "discipline": "heranca", "anchor": "todo_poderoso", "stage": "contida"}
VERSE = "Pecadores, a minha luz"


class NamedPowerTest(SandboxCase):
    """Recado nº 34 do Designer (dante T000189): o jogador gritou 'SANKT BOGEN', e o nome ficou só no 💧. O cast na
    heranca grava o poder (--power obrigatório com mais de um, magic.json#speaking.power); o canto nome e o gesto que
    diz o nome cobram o nome na boca (POWER_NAME_UNSAID), fora das linhas de procedência e do menu."""

    def setUp(self) -> None:
        super().setUp()
        self.play(intent={"type": "meta.config"}, config={"heritage": "on"},
                  state_changes=[op("rules", "append", PCF, "abilities.traits", ANCHOR),
                                 op("rules", "set", PCF, "abilities.silent_casting", ["heranca"]),
                                 op("rules", "set", PCF, "abilities.heritage", [POWER, BOW, SHADOW, HYMN])])

    def cast(self, narrative: str, power: str | None, **kw) -> str:
        tid = self.propose(narrative=narrative if "💧" in narrative else narrative + "\n\n💧 mana")  # recado nº 37 A
        magic.cast_on_turn(self.reopen(), tid, PC, "heranca", "iniciante", forma="luz no céu", power=power, **kw)
        return tid

    def outcome(self, tid: str) -> list[str]:
        try:
            apply_turn(self.reopen(), tid)
        except ValidationFailed as exc:
            turns_mod.discard_turn(self.reopen(), tid)  # o turno recusado sairia com o cast seguinte
            return exc.report.codes()
        return []

    def test_gesture_is_optional_in_the_signature(self):
        sig = BOW["assinatura"]
        self.assertEqual(magic.signature_line(self.reopen(), BOW),
                         "🎨 Arco Santo: arco do tamanho da praça · azul-branco · zumbido → estrondo → sino · grita o nome; cai calmo")
        plain = {k: v for k, v in sig.items() if k != "gesto"}
        self.assertEqual(magic.signature_line(self.reopen(), dict(BOW, assinatura=plain)),
                         "🎨 Arco Santo: arco do tamanho da praça · azul-branco · zumbido → estrondo → sino")
        for bad in (dict(sig, cheiro="ozônio"), dict(sig, gesto="g" * 61), dict(sig, gesto=" ")):
            self.assert_refused("HERITAGE_SCHEMA", state_changes=[op("rules", "set", PCF, "abilities.heritage", [dict(BOW, assinatura=bad)])])
        self.play(state_changes=[op("rules", "set", PCF, "abilities.heritage", [POWER, dict(BOW, assinatura=plain)])])

    def test_signature_carries_the_beats_of_the_scene(self):
        """Leva 110 (dante, Sankt Bogen): antecipação, impacto e resíduo estavam só em gm/quincy_assinaturas.json, que o
        Mestre não abre na hora do golpe. Opcionais na assinatura, saem na 🎨 com o rótulo, na ordem da cena (SM §38)."""
        full = dict(BOW["assinatura"], antecipacao="uma flecha sobe acima das nuvens", impacto="torres de luz caem",
                    residuo="crateras fumegando")
        self.assertEqual(magic.signature_line(self.reopen(), dict(BOW, assinatura=full)),
                         "🎨 Arco Santo: arco do tamanho da praça · azul-branco · zumbido → estrondo → sino · grita o nome; cai calmo"
                         " · antes: uma flecha sobe acima das nuvens · impacto: torres de luz caem · depois: crateras fumegando")
        self.assert_refused("HERITAGE_SCHEMA", state_changes=[op("rules", "set", PCF, "abilities.heritage",
                                                                 [dict(BOW, assinatura=dict(full, impacto="i" * 61))])])
        self.play(state_changes=[op("rules", "set", PCF, "abilities.heritage", [POWER, dict(BOW, assinatura=full)])])

    def test_heranca_cast_records_which_power(self):
        c = self.reopen()
        with self.assertRaises(EngineError) as ctx:
            magic.plan_cast(c, PC, "heranca", "iniciante", forma="luz")
        self.assertEqual(ctx.exception.code, "HERITAGE_AMBIGUOUS")
        with self.assertRaises(EngineError) as ctx:
            magic.plan_cast(c, PC, "heranca", "iniciante", forma="luz", power="Arco Errado")
        self.assertEqual(ctx.exception.code, "HERITAGE_UNKNOWN")
        self.assertEqual(magic.plan_cast(c, PC, "heranca", "iniciante", forma="luz", power="Arco Santo")["cast"]["heritage_power"], "Arco Santo")
        # nas outras disciplinas o feitiço comum não é o poder (a klein): só o --power o aponta
        self.assertNotIn("heritage_power", magic.plan_cast(c, PC, "agua", "iniciante", forma="jato")["cast"])
        self.assertEqual(magic.plan_cast(c, PC, "agua", "iniciante", forma="jato", power="Maré do Fim")["cast"]["heritage_power"], "Maré do Fim")
        root = str(self.c.root)
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            cli.main(["cast", root, "--caster", PC, "--discipline", "heranca", "--forma", "luz", "--rank", "iniciante", "--power", "Arco Santo"])
        self.assertIn("· grita o nome; cai calmo", out.getvalue())
        # o cast gravado antes da leva 103 (sem heritage_power) ainda aplica
        tid = self.propose(narrative="A luz cai.\n\n💧 mana")
        rec = magic.plan_cast(c, PC, "heranca", "iniciante", forma="luz", power="Passo de Sombra", chant="curto",
                              sem_nome="registro de antes da leva 103")["cast"]
        rec.pop("heritage_power")
        magic.attach_cast(self.reopen(), tid, rec)
        self.assertEqual(self.outcome(tid), [])

    def test_power_name_must_be_said(self):
        prov = "💧 Arco Santo (Herança): 5 de mana\n"
        menu = "\n\n1. Arco Santo de novo.\n2. Recuar."
        said_only_off_mouth = f"— {VERSE}! — e o arco se abre no céu.\n{prov}{menu}"
        self.assertIn("POWER_NAME_UNSAID", self.outcome(self.cast(said_only_off_mouth, "Arco Santo", chant="curto", verso=VERSE)))
        self.assertEqual(self.outcome(self.cast(f"— {VERSE}! Arco Santo! — e o arco se abre.\n{prov}", "Arco Santo",
                                                chant="curto", verso=VERSE)), [])
        # o PC diz o nome mesmo sem gesto que o diga (o Schatten; o autor, dante T000246); o --sem-nome cala com motivo
        self.assertIn("POWER_NAME_UNSAID", self.outcome(self.cast(f"— {VERSE}. — e ele some na sombra.", "Passo de Sombra",
                                                                  chant="pleno", verso=VERSE)))
        self.assertEqual(self.outcome(self.cast(f"— {VERSE}. — e ele some na sombra.", "Passo de Sombra", chant="pleno", verso=VERSE,
                                                sem_nome="some sem anunciar, na emboscada")), [])
        # o canto nome é o nome: cobra, sem caixa e sem pontuação
        self.assertIn("POWER_NAME_UNSAID", self.outcome(self.cast("Ele some na sombra.\n💧 Passo de Sombra", "Passo de Sombra", chant="nome")))
        self.assertEqual(self.outcome(self.cast("— PASSO DE SOMBRA. — e ele some.", "Passo de Sombra", chant="nome")), [])
        self.assertEqual(self.outcome(self.cast("— Hino… Muralha! — e a luz se ergue.", "Hino: Muralha", chant="nome")), [])
        self.assertIn("POWER_NAME_UNSAID", self.outcome(self.cast("— Hino… e a luz se ergue.", "Hino: Muralha", chant="nome")))
        # o silencioso não fala
        self.assertEqual(self.outcome(self.cast("O arco se abre no céu, sem uma palavra.", "Arco Santo", silent=True)), [])

    def test_every_voiced_pc_cast_says_its_name(self):
        """Achado dante T000246 (o autor: «o RPG é isso»): «Kirchenlied: Relax and Healing» saiu só com o verso; 31 de 32
        casts do PC com voz não gravavam poder, e nada cobrava. O cast do PC com voz pede --nome, --power ou --sem-nome
        (CAST_NO_NAME), e o --nome vai à boca (POWER_NAME_UNSAID; rules/magic.json#speaking.name_said)."""
        def heal(narrative: str, **kw) -> str:
            tid = self.propose(narrative=narrative + "\n\n💧 mana")
            magic.cast_on_turn(self.reopen(), tid, PC, "agua", "iniciante", forma="a mão no peito", **kw)
            return tid
        tid = self.propose(narrative="A água corre.\n\n💧 mana")
        with self.assertRaises(EngineError) as ctx:
            magic.cast_on_turn(self.reopen(), tid, PC, "agua", "iniciante", forma="a mão no peito")
        self.assertEqual(ctx.exception.code, "CAST_NO_NAME")
        self.assertIn("em inglês", str(ctx.exception))  # o padrão, sem profile.spell_language (leva 137)
        turns_mod.discard_turn(self.reopen(), tid)
        c = self.reopen()
        pc = c.character(PC)
        pc["profile"]["spell_language"] = "alemão"  # o Yhwach do Dante: a língua da obra do poder
        c.write_now(f"entities/characters/{PC}.json", pc)
        tid = self.propose(narrative="A água corre.\n\n💧 mana")
        with self.assertRaises(EngineError) as ctx:
            magic.cast_on_turn(self.reopen(), tid, PC, "agua", "iniciante", forma="a mão no peito")
        self.assertIn("em alemão", str(ctx.exception))
        turns_mod.discard_turn(self.reopen(), tid)
        name = "Kirchenlied: Relax and Healing"
        self.assertIn("POWER_NAME_UNSAID", self.outcome(heal("A água corre, e o verso acaba.", nome=name)))
        self.assertEqual(self.outcome(heal("— Kirchenlied… Relax and Healing. — e a água corre.", nome=name)), [])
        self.assertEqual(self.outcome(heal("A água corre sem palavra de nome.", sem_nome="o jogador pediu sem nome")), [])
        # o registro sem nome nenhum (montado à mão) também recusa no apply
        tid = self.propose(narrative="A água corre.\n\n💧 mana")
        rec = magic.plan_cast(self.reopen(), PC, "agua", "iniciante", forma="a mão no peito")["cast"]
        magic.attach_cast(self.reopen(), tid, rec)
        self.assertIn("CAST_NO_NAME", self.outcome(tid))


class SealedBeingTest(SandboxCase):
    """TNS-20261114-02 (decisão do autor 14/11): o True Dragon dentro do PC é ficha própria, selada por dentro dele; pensa e
    decide, mas não age nem vê fora do selo até a libertação (rules/combat.json#conditions.selado)."""

    DRAGON = "npc_dragao"
    SEAL = {"id": "selado", "source": "selo:prisao_infinita", "inside": PC}

    def setUp(self) -> None:
        super().setUp()
        ficha = character(self.DRAGON, name="Dragão")
        ficha["location"] = None
        ficha["conditions"] = [dict(self.SEAL)]
        self.play(intent={"type": "creation.npc"}, state_changes=[create("gm", f"entities/characters/{self.DRAGON}.json", ficha)])

    def event(self):
        return [{"type": "social", "summary": "o dragão ruge", "actors": [self.DRAGON], "location": "loc_vila", "importance": 3}]

    def test_sealed_thinks_but_does_not_act_until_freed(self):
        self.play(npc_decisions=[{"npc": self.DRAGON, "decision": "analisa o selo por dentro", "uses_knowledge": []}])
        self.assert_refused("SEALED_ACTS", events=self.event())
        free = [op("gm", "remove", f"entities/characters/{self.DRAGON}.json", "conditions[id=selado]", None, reason="libertacao:teste"),
                op("gm", "set", f"entities/characters/{self.DRAGON}.json", "location", "loc_vila", reason="libertacao:teste")]
        self.play(events=self.event(), state_changes=free)

    def test_sealed_watches_through_open_host_senses(self):
        """DEV-20261114-03: o portador abre os sentidos (shares_senses_with) e o selado testemunha o evento em que o portador
        está; não age, nem assiste evento sem o portador."""
        seen = [{"type": "social", "summary": "Ana fala com o rei", "actors": [PC], "witnesses": [self.DRAGON],
                 "location": "loc_vila", "importance": 3}]
        self.assert_refused("SEALED_ACTS", events=seen)
        rel = f"entities/characters/{self.DRAGON}.json"
        res = self.play(events=seen, state_changes=[op("gm", "set", rel, "conditions[id=selado].shares_senses_with", PC,
                                                       reason="ordem do portador")])
        # DEV-20261114-04: fora do scene.present (dentro do portador), mas vê pelo portador que está no evento
        self.assertEqual([w for w in res["warnings"] if w["code"] == "EVENT_OUTSIDE_SCENE"], [])
        self.assertTrue(self.reopen().load(rel)["conditions"][0]["shares_senses_with"] == PC)
        self.assert_refused("SEALED_ACTS", events=self.event())
        self.assert_refused("SEALED_ACTS", events=[{**seen[0], "actors": ["npc_outro"]}])

    def test_the_sealed_initiative_only_acts_inside_the_seal(self):
        """Achado shaka T000098: a iniciativa fora de cena sorteou à Kurama (selada no Shaka) 'situação dramática com o Sasuke';
        o selado só tem o lance por dentro do selo (falar com o portador, pressionar o selo), e o portador vale como motivo."""
        from engine.world import initiative_moves, motive_refs
        moves = initiative_moves(self.reopen(), self.DRAGON)
        self.assertEqual([m for m, _ in moves], ["por_dentro", "nada"])
        self.assertIn(PC, moves[0][1])
        self.assertIn(PC, motive_refs(self.reopen(), self.DRAGON))

    def test_the_sealed_name_does_not_ride_the_summary(self):
        """Leva 382 (achado do DEV shaka_tenshinkage T000068; o autor, 2026-12-31: 'Sim, os dois'): 'o Shaka deixou a raiva da
        Kurama vazar' virou saber do Sasuke, que não sabe da Kurama. Quem não sabe do selado aprende só o public_summary; quem
        já sabe (o portador, um saber com ele) ou fica sabendo no turno (know) aprende o summary."""
        ev = {"type": "social", "summary": "Ana deixa a fúria do Dragão vazar diante de Bruno", "actors": [PC],
              "witnesses": ["npc_bruno"], "location": "loc_vila", "importance": 3}
        codes = self.assert_refused("SEALED_NAME_LEAK", events=[ev])
        self.assertEqual(codes.count("SEALED_NAME_LEAK"), 1)
        self.play(events=[dict(ev, public_summary="um fio de chakra vermelho na pele de Ana, por um instante")])
        self.play(events=[dict(ev, witnesses=[])])  # só o portador: ele sabe
        told = {"holder": "npc_bruno", "item": {"belief": "Ana carrega um dragão selado", "about": [self.DRAGON, PC],
                                                "source": "told", "via": PC, "confidence": "high"}}
        self.play(events=[ev], knowledge_changes=[told])
        self.play(events=[ev])  # e no turno seguinte ele já sabe

    def test_voice_only_the_host_hears_does_not_ride_the_summary(self):
        """Achado don_asura T000197–T000296 (decisão do autor 22/11, pelo cânone de Tensura): o Raphael (profile.visible_to:
        só o Don) falava no summary e o Erik, o Konrad, a Berta e as cinco do quarto aprendiam a fala como 'witnessed'. Quem
        não ouve a voz aprende só o public_summary; o selado dentro de quem ouve ouve junto (o Veldora no Estômago)."""
        voz = character("npc_voz", name="Sábio")
        voz["location"] = None
        voz["profile"]["visible_to"] = [PC]
        self.play(intent={"type": "creation.npc"}, state_changes=[create("gm", "entities/characters/npc_voz.json", voz)])
        rel = f"entities/characters/{self.DRAGON}.json"
        self.play(state_changes=[op("gm", "set", rel, "conditions[id=selado].shares_senses_with", PC, reason="ordem do portador")])
        ev = {"type": "social", "summary": "o Sábio avisa Ana de que Bruno mente", "actors": [PC, "npc_voz"],
              "witnesses": ["npc_bruno", self.DRAGON], "location": "loc_vila", "importance": 3}
        codes = self.assert_refused("GIFT_VOICE_LEAK", events=[ev])
        self.assertEqual(codes.count("GIFT_VOICE_LEAK"), 1)
        self.play(events=[dict(ev, witnesses=[self.DRAGON])])  # o selado dentro de Ana ouve a voz dela
        seen = "Ana olha Bruno em silêncio"
        res = self.play(events=[dict(ev, public_summary=seen)])
        from engine.knowledge import knowledge_of

        mine = [i["belief"] for i in knowledge_of(self.reopen(), "npc_bruno") if i.get("event") == res["assigned"]["events"][0]]
        self.assertEqual(mine, [seen])
