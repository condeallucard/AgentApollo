"""Mesa-sandbox do Solo Leveling pelo caminho do jogo (Demiurgus, leva D do goal). Uso: python sandbox_sl.py <worktree> <raiz>.

Cria a raiz (cópia do worktree sem campanhas), abre sandbox_solo_leveling no universo solo_leveling e joga pelo apply real:
a criação de um Jogador do Sistema, o celular com a lista de portais, o leilão de um C, a raide solo, a venda com 40%, uma
extração de sombra e a Loja em ouro. Para no primeiro turno recusado e mostra os erros. As escolhas são de teste, nunca
decisão do autor.
"""
import json
import os
import shutil
import sys
from pathlib import Path

WT, ROOT = Path(sys.argv[1]), Path(sys.argv[2])
if not ROOT.exists():
    shutil.copytree(WT, ROOT, ignore=shutil.ignore_patterns(".git", "campaigns", "__pycache__", "source"))
    shutil.copytree(WT / "campaigns" / "_template", ROOT / "campaigns" / "_template")
os.environ["RPG_ROOT"] = str(ROOT)
sys.path.insert(0, str(WT))
from engine import checks, opt_in  # noqa: E402
from engine import turns as T  # noqa: E402
from engine.apply import ValidationFailed, apply_turn  # noqa: E402
from engine.campaign import Campaign  # noqa: E402
from engine.newcamp import new_campaign  # noqa: E402
from engine.validate import validate_campaign  # noqa: E402

CID, PC = "sandbox_solo_leveling", "pc_jin"
STEP = sys.argv[3] if len(sys.argv) > 3 else "all"
if not (ROOT / "campaigns" / CID).exists():
    new_campaign(CID, universe="solo_leveling", preset="sessao_zero_sl_depois", pc=PC)
MENU = {"free": "4. Outra ação (descreva)"}


def play(player_input, itype, fields, label, build=None):
    c = Campaign.open(CID)
    tid, _ = T.new_turn(c, player_input, "")
    sub = build(Campaign.open(CID), tid) if build else {}
    c = Campaign.open(CID)
    if callable(fields):  # o turno que depende do dado: a narração e o estado seguem o resultado
        fields = fields(sub)
    rel = f"turns/{tid}.json"
    t = c.load_copy(rel)
    t["intent"] = {**t["intent"], "type": itype, "actor": PC if not itype.startswith("creation") else None, "summary": player_input}
    for k, v in fields.items():
        if isinstance(v, str):
            for a, b in sub.items():
                v = v.replace("{" + a + "}", str(b))
        t[k] = v
    raw = json.dumps(t.get("state_changes") or [], ensure_ascii=False)
    for a, b in sub.items():  # o valor do dado no estado: bool e número entram como JSON, texto como texto
        raw = raw.replace(f'"{{{a}}}"', json.dumps(b, ensure_ascii=False)).replace("{" + a + "}", str(b))
    t["state_changes"] = json.loads(raw)
    c.write_now(rel, t)
    try:
        res = apply_turn(Campaign.open(CID), tid)
        print(f"✅ {label} {tid}", [w["code"] for w in res.get("warnings", [])][:14])
        return tid
    except ValidationFailed as e:
        print(f"❌ {label} {tid}")
        for x in e.report.errors[:14]:
            print("   ", x["code"], x["message"][:300])
        T.discard_turn(Campaign.open(CID), tid)
        sys.exit(1)


def sheet(cid, kind, name, birth_year, attrs, hp, mana, rank, location, appearance, build, marks, outfit, sex="m", extra=None):
    s = {"id": cid, "kind": kind, "canon_ref": None, "status": "alive",
         "profile": {"name": name, "race": "race_humano", "sex": sex, "birth": {"year": birth_year, "season": "primavera", "day": 1},
                     "physically_adult": True, "origin": "native", "appearance": appearance, "build": build,
                     "personality": "contido, observador", "voice": "baixa e seca", "background": "caçador de Seul",
                     "marks": marks, "outfit": outfit, "stance": {"nao_suporta": "quem larga o grupo no portal"},
                     "guard_line": "a guarda é a do ofício", "desire_line": "", "fetish": "", "earth_background": None,
                     "wants": "sair vivo do próximo portal", "wound": ""},
         "stats": {"attributes": attrs, "hp": {"current": hp, "max": hp},
                   "mana": {"current": mana, "max": mana, "category": "rank_e"}, "ac": 10, "physical_milestones": 0},
         "abilities": {"disciplines": {}, "silent_casting": [], "sword": {"school": None, "rank": None}, "touki": None,
                       "techniques": [], "traits": [], "languages": ["coreano"]},
         "training": {}, "inventory": {"carried": [], "equipped": {}},
         "location": location, "conditions": [], "injuries": [], "titles": [],
         "guild": {"rank": rank, "completed": {}, "consecutive": 0}, "faction_ids": []}
    for k, v in (extra or {}).items():
        s[k] = v
    return s


c0 = Campaign.open(CID)
TODAY = c0.today()
ATTRS = {"FOR": 24, "VIT": 20, "AGI": 26, "INT": 18, "PER": 22, "CAR": 12, "SOR": 14}
BASE = {"FOR": 14, "VIT": 14, "AGI": 14, "INT": 14, "PER": 14, "CAR": 12, "SOR": 14}

if STEP in ("all", "criacao"):
    jin = sheet(PC, "pc", "Jin", -22, dict(ATTRS), 20, 60, "E", "loc_seul_gangnam",
                "cabelo preto liso cortado curto como escova, rosto magro de maçãs altas, olhos escuros e fundos",
                "1,78 m, magro e seco, ombros estreitos, braços de veias aparentes",
                ["cicatriz de garra no antebraço direito", "a janela azul do Sistema que só ele vê"],
                "moletom cinza gasto nos punhos, calça cargo preta, tênis com a sola descolando",
                extra={"money": {"copper": 150_000_000, "ouro": 100_000}})
    xp_table = c0.universe.rules("progression")["levels"]["xp"]
    spent = sum(ATTRS[a] - BASE[a] for a in ATTRS)
    jin["stats"]["casual_feats"] = {
        "FOR": ["arranca a porta do carro pela maçaneta sem fazer força", "segura o orc pelo pulso e ele não avança"],
        "AGI": ["está atrás do monstro antes de o monstro virar", "pega a faca no ar pelo cabo"],
        "PER": ["ouve o passo do chefe três salas antes", "vê o fio de mana da armadilha no chão"]}
    jin["stats"]["casual_feats_band"] = {"FOR": "Rank A (a elite oficial)", "AGI": "Rank S e Nível Nacional (o teto humano; o Nacional no topo, 28–30)",
                                        "PER": "Rank A (a elite oficial)"}
    jin["stats"].update(level=12, xp=xp_table[11], attributes_base=dict(BASE), points={"unspent": 5 * 11 + 2 - spent, "extra": 2})
    creation = {
        "player_input": "sessão zero (sandbox do Demiurgus): Jogador do Sistema, graça livre, depois de Jeju",
        "intent": {"type": "creation.setup", "targets": [], "summary": "Jin, Jogador do Sistema, rank E público, em Gangnam"},
        "state_changes": [{"by": "rules", "op": "create", "file": f"entities/characters/{PC}.json", "value": jin},
                          {"by": "world", "op": "set", "file": "world/political_map.json", "path": "powers", "value": [
                              {"id": "pot_associacao", "name": "Associação Coreana de Caçadores", "scale": "reino", "seat": "loc_seul",
                               "relation_to_pc": "unaware", "agenda": "manter os portais fechados e a Coreia de pé depois de Jeju",
                               "face": "Go Gunhee", "next_move_day": TODAY + 7},
                              {"id": "pot_monarcas", "name": "Os Monarcas", "scale": "mundo", "seat": None, "relation_to_pc": "unaware",
                               "agenda": "achar quem herdou o poder das sombras", "face": "Rakan", "next_move_day": TODAY + 5}]}],
        "events": [{"type": "creation", "summary": "Jin acorda com a janela azul do Sistema no quarto de Gangnam", "actors": [PC],
                    "location": "loc_seul_gangnam", "importance": 3}],
        "scene": {"location": "loc_seul_gangnam", "time_label": "manhã", "present": [PC], "situation": "o quarto alugado em Gangnam",
                  "last_image": "a janela azul flutuando sobre a cama"},
        "menu": {**MENU, "options": ["abrir o celular e ver os portais do dia", "abrir a janela de status", "sair para a rua"]},
        "memory": {"episodic": "Jin acorda Jogador", "persistent": [{"kind": "goal", "text": "Jin quer subir de nível", "importance": 5}],
                   "resolve_persistent": [], "chronicle": None},
        "mentions": [PC, "loc_seul_gangnam"],
        "narrative": "O quarto de Gangnam cheira a ramen frio e a poeira de ventilador. A janela azul flutua sobre a cama.",
    }
    play(creation.pop("player_input"), "creation.setup", creation, "criação")


def board_line(c, tid):
    return {"BOARD": opt_in.board_text(Campaign.open(CID)).replace("\n", " · ")}


if STEP in ("all", "jogo"):
    play("Jin abre o celular e olha os portais de hoje em Seul", "explore.search", {
        "resolution": "o celular lista o quadro do dia",
        "time": {"advance_minutes": 30},
        "narrative": "Jin senta na beira da cama e destrava o celular. 📱 {BOARD}\n\nUm C no Gangnam, a quatro quadras dali.",
        "menu": {**MENU, "options": ["dar lance no direito do C de Gangnam", "olhar os E e D da Associação", "fechar o celular"]},
        "mentions": [PC],
    }, "celular (board)", build=board_line)

    c = Campaign.open(CID)
    board = c.load("world/board.json")["portais_seul"]
    row = next((r for r in board if r["category"] == "C" and r["day"] == c.today()), None) or next(r for r in board if r["category"] == "C")
    pid = f"loc_portal_{row['id'].lower().replace('-', '_')}"
    haul = c.universe.rules("economy")["raid_haul"]["by_rank"]["C"]

    def auction(c, tid):
        r = checks.run_roll(c, "1d15", purpose="aparelho falho no dia da medida", turn=tid,
                            why="rules/portals.json#hidden_truth.faulty_device: 1 em 15 por dia de medida")
        return {"FAULTY": r["roll"]["total"] == 1, "ROLL": r["line"]}

    portal = {"id": pid, "name": f"Portal C de Gangnam ({row['id']})", "kind": "portal", "parent": "loc_seul_gangnam", "fauna_band": ["C", "C"],
              "rank_apparent": "C", "rank_real": "C", "rights_owner": PC, "red": False, "measure_day": row["day"], "measure_faulty": "{FAULTY}",
              "clock": {"name": "ruptura", "segments": 7, "filled": c.today() - row["day"], "cadence_days": 1, "next_tick_day": c.today() + 1,
                        "on_complete": "os monstros saem do portal (dungeon break)"}}
    play("Jin dá o lance mínimo no direito do portal C de Gangnam", "social.trade", {
        "resolution": f"Jin leva o direito do C pelo lance mínimo de 1/3 do saque esperado ({haul // 3} won); nenhuma guilda cobre",
        "time": {"advance_minutes": 60},
        "state_changes": [{"by": "world", "op": "create", "file": f"world/locations/{pid}.json", "value": portal},
                          {"by": "rules", "op": "inc", "file": f"entities/characters/{PC}.json", "path": "money.copper", "value": -(haul // 3),
                           "reason": f"leilao:{pid}"}],
        "events": [{"type": "trade", "summary": f"Jin compra o direito do portal C {row['id']} no leilão da Associação", "actors": [PC],
                    "location": "loc_seul_gangnam", "importance": 3}],
        "narrative": "O aplicativo da Associação pisca: lance mínimo aceito.\n\n{ROLL}\n\nO dinheiro sai da conta antes de ele piscar.",
        "menu": {**MENU, "options": ["ir ao portal agora, sozinho", "comprar equipamento antes", "esperar até a noite"]},
        "mentions": [PC, pid],
    }, "leilão do C", build=lambda c, tid: {k: v for k, v in auction(c, tid).items()})

    # ------------------------------------------------------------ a raide solo
    crys = c.universe.rules("economy")["crystals"]["by_rank"]["C"]
    eq_c = c.universe.rules("system")["shop"]["catalog"]["equipment_by_rank"]["C"]

    def raid(c, tid):
        lines, won = [], False
        for k in (1, 2, 3):  # cada troca com o chefe é um teste; a terceira falha manda Jin para fora
            r = checks.run_check(c, PC, "FOR", "mundo:C", turn=tid, purpose=f"troca {k} com o chefe do portal C, sozinho")
            lines.append(r["line"])
            if r["roll"]["degree"] in ("success", "critical_success", "auto_success"):
                won = True
                break
        out = {"CHECK": "\n".join(lines), "WON": won, "DROP": "", "DROPTXT": ""}
        if won:
            d = checks.run_roll(c, "1d20", purpose="drop do Sistema do chefe C", turn=tid,
                                why="rules/system.json#shop.system_drop: d20 15–19 = item do rank do chefe; o crítico do PC, um acima")
            out["DROP"] = d["line"].splitlines()[0]
            out["DROPTXT"] = "uma presa negra cai do chefe e some na janela do inventário" if d["roll"]["total"] >= 15 else \
                "nada do Sistema cai do chefe"
        print("   ", lines, won)
        return out

    loot = [{"by": "rules", "op": "append", "file": f"entities/characters/{PC}.json", "path": "inventory.carried",
             "value": {"id": "cristal_c", "name": "cristal de mana C", "qty": 49, "value_copper": crys}, "reason": f"saque:{pid}"},
            {"by": "world", "op": "set", "file": f"world/locations/{pid}.json", "path": "closed", "value": True}]
    back = {"by": "gm", "op": "set", "file": f"entities/characters/{PC}.json", "path": "location", "value": "loc_seul_gangnam"}
    WON = {}

    def raid_fields(sub):
        WON["v"] = sub["WON"]
        won = sub["WON"]
        return {
            "resolution": "Jin limpa o portal C sozinho e mata o chefe; minera os 49 cristais; o portal fecha uma hora depois" if won else
                          "Jin não derruba o chefe em três trocas e sai do portal; o direito e o relógio seguem",
            "time": {"advance_minutes": 240},
            "state_changes": (loot if won else []) + [back],
            "events": [{"type": "combat", "summary": "Jin mata o chefe do portal C de Gangnam sozinho", "actors": [PC], "location": pid,
                        "importance": 4},
                       {"type": "world", "summary": "O portal C de Gangnam fecha uma hora depois do chefe", "actors": [],
                        "location": "loc_seul_gangnam", "importance": 2}] if won else
                      [{"type": "combat", "summary": "Jin não derruba o chefe do portal C de Gangnam e recua", "actors": [PC], "location": pid,
                        "importance": 3}],
            "scene": {"location": "loc_seul_gangnam", "time_label": "tarde", "present": [PC], "situation": "a calçada de Gangnam",
                      "last_image": "a fenda azul se apagando" if won else "a fenda azul ainda aberta"},
            "narrative": "O chefe vem de frente, um orc de três metros com um machado de açougue.\n\n" + sub["CHECK"] + "\n\n" + (
                "O golpe de Jin entra pelo queixo e o orc cai de joelhos.\n\n" + sub["DROP"] + "\n\n" + sub["DROPTXT"]
                + ". Quarenta e nove cristais na mochila; uma hora depois a fenda se apaga." if won else
                "O machado passa rente três vezes; Jin recua até a fenda e sai para a calçada, o braço dormente."),
            "menu": {**MENU, "options": (["vender os cristais no Leilão dos Caçadores", "tentar extrair a sombra do chefe", "voltar para casa"]
                                         if won else ["voltar ao portal amanhã", "comprar uma poção na Loja", "voltar para casa"])},
            "mentions": [PC, pid],
        }

    for attempt in (1, 2, 3):  # a raide que falha volta no turno seguinte, como na mesa (o relógio do portal segue)
        play("Jin entra sozinho no portal C e caça até o chefe", "combat.fight", raid_fields, f"raide solo ({attempt})", build=raid)
        if WON["v"]:
            break
    if not WON["v"]:
        sys.exit("a raide falhou três vezes pelo dado: a sandbox para aqui")

    # ------------------------------------------------------------ a venda com 40%
    tax = c.universe.rules("economy")["sale_tax"]
    net = 49 * crys * 60 // 100
    play("Jin vende os cristais sozinho no Leilão dos Caçadores", "social.trade", {
        "resolution": f"os 49 cristais C a {crys} won cada, menos os 40% de quem vende sozinho: {net} won líquidos",
        "time": {"advance_minutes": 60},
        "state_changes": [{"by": "rules", "op": "remove", "file": f"entities/characters/{PC}.json", "path": "inventory.carried[id=cristal_c]",
                           "reason": "venda:cristal_c"},
                          {"by": "rules", "op": "inc", "file": f"entities/characters/{PC}.json", "path": "money.copper", "value": net,
                           "reason": "venda:cristal_c (49 × cristal C, 40% de imposto de quem vende sozinho: rules/economy.json#sale_tax)"}],
        "events": [{"type": "trade", "summary": f"Jin vende 49 cristais C sozinho e recebe {net} won depois do imposto", "actors": [PC],
                    "location": "loc_seul_gangnam", "importance": 2}],
        "narrative": f"O aplicativo do Leilão mostra a venda fechada: 49 cristais C, {net:,} won depois dos 40% da Associação.".replace(",", "."),
        "menu": {**MENU, "options": ["abrir a Loja do Sistema", "procurar uma guilda (imposto de 10%)", "dormir"]},
        "mentions": [PC],
    }, "venda com 40%")

    # ------------------------------------------------------------ a extração de sombra
    def extract(c, tid):
        lines = []
        for k in (1, 2, 3):
            r = checks.run_check(c, PC, "INT", "mundo:C", turn=tid, purpose=f"extração {k}/3: o orc chefe do portal C")
            lines.append(r["line"])
            if r["roll"]["degree"] in ("success", "critical_success", "auto_success"):
                return {"TRIES": "\n".join(lines), "OUT": "a sombra do orc se ergue do chão, ajoelhada", "OK": True}
        return {"TRIES": "\n".join(lines), "OUT": "a sombra se desfaz no ar: o orc se perde para sempre", "OK": False}

    play("Jin estende a mão sobre o corpo do orc: — Levante-se.", "magic.cast", {
        "resolution": "a extração de sombra do orc chefe, até 3 tentativas (rules/system.json#shadows.extraction)",
        "time": {"advance_minutes": 10},
        "facts": [{"statement": "Jin tentou extrair a sombra do orc chefe do portal C de Gangnam (3 tentativas no máximo)", "about": [PC],
                   "tags": ["sombra"], "secret": True}],
        "narrative": "— Levante-se — diz Jin, a mão aberta sobre o corpo ainda quente.\n\n{TRIES}\n\n{OUT}.",
        "menu": {**MENU, "options": ["olhar o que sobrou do orc", "abrir a Loja do Sistema", "voltar para casa"]},
        "mentions": [PC],
    }, "extração de sombra", build=extract)

    # ------------------------------------------------------------ a Loja em ouro
    pot = eq_c // 100
    play("Jin abre a Loja do Sistema e compra uma poção C com ouro", "social.trade", {
        "resolution": f"poção C pelo catálogo: equipamento C ({eq_c}) × 1/100 = {pot} de ouro; sem câmbio para won",
        "state_changes": [{"by": "rules", "op": "inc", "file": f"entities/characters/{PC}.json", "path": "money.ouro", "value": -pot,
                           "reason": "loja:pocao:C (rules/system.json#shop.catalog)"},
                          {"by": "rules", "op": "append", "file": f"entities/characters/{PC}.json", "path": "inventory.carried",
                           "value": {"id": "pocao_c", "name": "poção de recuperação C", "qty": 1, "value_copper": 0}, "reason": "loja:pocao:C"}],
        "narrative": f"A janela azul abre a Loja. Poção de recuperação C: {pot} de ouro. Jin toca em comprar; o frasco pesa na mão.",
        "menu": {**MENU, "options": ["beber a poção agora", "guardar para o próximo portal", "fechar a Loja"]},
        "mentions": [PC],
    }, "Loja em ouro")
    cc = Campaign.open(CID)
    rep = validate_campaign(cc)
    print("validate:", rep.ok, [e["code"] for e in rep.errors][:8])
    print("PC:", cc.character(PC)["money"], [i["id"] for i in cc.character(PC)["inventory"]["carried"]])
