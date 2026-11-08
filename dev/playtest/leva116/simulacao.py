"""Leva 116 (recado nº 36 do Designer, [DEV] dante T000218): replay do T000218 e simulação jogada numa cópia da dante.

Uso (no worktree): python3 dev/playtest/leva116/simulacao.py <checkout com a dante ao vivo>  > dev/playtest/leva116/simulacao.txt

1. replay do T000218 (a blusa molhada da Frida): a prosa como foi aplicada, sem flag, recusa (EXPOSURE_UNFLAGGED); com
   'exposicao' e sem o body da Frida (o estado de antes do T000219), BODY_UNDESCRIBED; com o body, passa, e a medida diz
   quantas palavras do body a prosa usou (o piso é 3, a nudez pediria a metade);
2. a Berta (adulta, f, sem body) entra em cena: o apply avisa BODY_MISSING; o Mestre grava o body no turno seguinte e o aviso cala;
3. a cena da chuva: a prosa mostra a parte exposta tirada da ficha, sem catálogo; sem a flag recusa, com ela passa.
A cópia (campaigns/dante_copia) é apagada no fim; a dante ao vivo não é tocada.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

W = Path(__file__).resolve().parents[3]
SRC = Path(sys.argv[1]) / "campaigns" / "dante_silbern"
CP = W / "campaigns" / "dante_copia"
TMP = Path(tempfile.mkdtemp(prefix="leva116-"))
ENV = {**os.environ, "PYTHONIOENCODING": "utf-8"}


def out(*a):
    print(*a, flush=True)


def engine(*argv, stdin=None, show=True):
    r = subprocess.run([sys.executable, "-m", "engine", *argv], cwd=W, env=ENV, input=stdin, capture_output=True,
                       text=True, encoding="utf-8", errors="replace")
    text = (r.stdout + r.stderr).rstrip()
    if show:
        out("$ engine " + " ".join(a if " " not in a else repr(a) for a in argv))
        if stdin:
            out("  (lote)\n" + "\n".join("  | " + s for s in stdin.strip().splitlines()))
        out(text)
    return text


def new(inp, kind, show=False):
    text = engine("turn", "new", "dante_copia", "--input", inp, "--type", kind, show=show)
    return re.search(r"T\d{6}", text).group(0)


def sheet(cid):
    return json.loads((CP / f"entities/characters/{cid}.json").read_text(encoding="utf-8"))


def put(cid, fn):
    """Só na cópia: põe a ficha no estado de antes (o body que o T000219 gravou sai)."""
    p = CP / f"entities/characters/{cid}.json"
    d = json.loads(p.read_text(encoding="utf-8"))
    fn(d)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")


def text_file(name, body):
    p = TMP / name
    p.write_text(body, encoding="utf-8")
    return p.as_posix()


def codes(text):
    return sorted(set(re.findall(r"\[([A-Z][A-Z0-9_]+)\]", text)) - {"VALIDATION_FAILED"})


def words(s):
    return {w.lower() for w in re.findall(r"[A-Za-zÀ-ÿ]{5,}", s)}


shutil.rmtree(CP, ignore_errors=True)
shutil.copytree(SRC, CP)
KC = W / "campaigns" / "klein_copia"
shutil.rmtree(KC, ignore_errors=True)
shutil.copytree(SRC.parent / "klein_caelwyn", KC)
try:
    out("=" * 100 + "\n0) MEDIDA: quem o BODY_MISSING cobra (a ficha do gosto do PC sem body, ou sem aréola/mamilo)\n" + "=" * 100)
    sys.path.insert(0, str(W))
    os.environ["RPG_ROOT"] = str(W)
    from engine.campaign import Campaign  # noqa: E402
    from engine.validate import body_missing, portrait_applies  # noqa: E402
    for cid in ("dante_copia", "klein_copia"):
        c = Campaign.open(cid)
        adults = [k for k, ch in c.characters().items() if portrait_applies(c, ch) and (ch.get("profile") or {}).get("sex") == "f"]
        owed = {k: body_missing(c, ch) for k, ch in c.characters().items() if body_missing(c, ch)}
        out(f"{cid}: desire do PC = {bool(((c.character(c.meta['player_character']) or {}).get('profile') or {}).get('desire'))}; "
            f"adultas (portrait.applies_to, f): {len(adults)}; cobradas: {len(owed)}")
        for k, why in sorted(owed.items()):
            out(f"   {k}: {why}")
    out("")
    t218 = json.loads((SRC / "turns/T000218.json").read_text(encoding="utf-8"))
    frida_body = sheet("npc_frida")["profile"]["body"]
    put("npc_frida", lambda d: d["profile"].pop("body", None))
    menu = t218["menu"]["options"]
    f218 = text_file("t218.txt", t218["narrative"])
    out("=" * 100 + "\n1) REPLAY DO T000218 (a prosa aplicada, inteira; content_flags [] no original)\n" + "=" * 100)
    tid = new(t218["player_input"], "social.interaction")
    base = f"set narrative --from {f218}\nmenu " + " ".join(json.dumps(o, ensure_ascii=False) for o in menu) + "\n"
    r1 = engine("turn", "add", "dante_copia", stdin=base)
    out(f"→ códigos: {codes(r1)}\n")
    r2 = engine("turn", "add", "dante_copia", stdin=base + "set content_flags '[\"exposicao\"]'\nset exposed '[\"npc_frida\"]'\n")
    out(f"→ códigos: {codes(r2)}\n")
    r3 = engine("turn", "add", "dante_copia", stdin=base + "set content_flags '[\"exposicao\"]'\nset exposed '[\"npc_frida\"]'\n"
                + f"op set npc_frida profile.body {json.dumps(frida_body, ensure_ascii=False)}\n")
    out(f"→ códigos: {codes(r3)}")
    bw, pw = words(frida_body), words(t218["narrative"])
    out(f"→ medida: {len(bw & pw)} de {len(bw)} palavras (5+ letras) do body da Frida na prosa do T000218 "
        f"({100 * len(bw & pw) // len(bw)}%): 'exposicao' pede 3; a 'nudez' pediria {(len(bw) + 1) // 2}")
    engine("turn", "discard", "dante_copia", tid, show=False)
    put("npc_frida", lambda d: d["profile"].__setitem__("body", frida_body))

    out("\n" + "=" * 100 + "\n2) A BERTA (57, f, sem body) ENTRA EM CENA\n" + "=" * 100)
    b = sheet("npc_berta_viuva")["profile"]
    out(f"ficha: build={b['build']!r}\n       body={b.get('body')!r}\n")
    tid = new("Saio da tina e me visto.", "social.interaction", show=True)
    berta = text_file("berta.txt", """📍 Casa da viúva Berta, rua dos Tanoeiros · 🕰️ Dia 22 da primavera de K450, entardecer

Dante ainda está amarrando a camisa quando a porta da cozinha se abre sem bater.

Berta para na soleira com uma gamela de massa azeda no quadril, a touca engomada e o avental de linho sobre o vestido de lã marrom, e olha o chão. A água da tina correu até a mesa de doze e ainda brilha entre as pedras.

— A tina chegou — diz. — E o chão também, pelo visto. A rua inteira ouviu o Gerard.

Ela atravessa a poça de tamancos, sem pressa, larga e firme, e assenta a gamela na mesa. Só então limpa as mãos no avental. O calo da base do polegar direito está branco de farinha.

— Pedra não estraga com água, moço. Mas a mesa é de pinho.""")
    sit = (f"set narrative --from {berta}\nset mentions pc_dante,npc_berta_viuva,npc_frida\n"
           "set scene.present pc_dante,npc_frida,npc_berta_viuva\nset time.advance_minutes 40\n"
           "menu \"Pagar o chão e a mesa\" \"Perguntar da tina que ela vendeu\" \"Oferecer ajuda com a massa\" \"Mandar Frida secar o chão\"\n")
    r = engine("turn", "add", "dante_copia", stdin=sit)
    a = engine("apply", "dante_copia", tid, "--json", show=False)
    data = json.loads(a)
    out("$ engine apply dante_copia")
    out(f"ok={data['ok']} erros={[e['code'] for e in data['errors']]}")
    for w in data["warnings"]:
        if w["code"] in ("BODY_MISSING", "BUILD_MISSING", "PORTRAIT_MARKS", "OUTFIT_MISSING"):
            out(f"  ⚠️ {w['code']}: {w['message']}")
    out("\n$ engine validate dante_copia  (só BODY_MISSING)")
    v = json.loads(engine("validate", "dante_copia", "--json", show=False))
    for w in v["warnings"]:
        if w["code"] == "BODY_MISSING":
            out(f"  ⚠️ {w['message']}")
    out("\n— o Mestre grava o corpo sob a roupa da Berta no turno seguinte (a ficha cresce), e o build segue vestido:")
    berta_body = ("pele branca de quem vive à sombra do forno, mais corada no colo e nos antebraços; seios grandes, pesados e "
                  "baixos, que descansam sobre o ventre quando ela tira o espartilho, de aréolas largas e ovais, castanho-claras, "
                  "e mamilos grossos e curtos, um pouco mais escuros; ventre redondo e macio, com as marcas prateadas de dois "
                  "partos de filhos que não vingaram; coxas grossas, joelhos marcados de ajoelhar no chão; pelos grisalhos e ralos "
                  "entre as pernas; uma mancha de nascença cor de vinho no quadril direito, do tamanho de uma moeda")
    tid = new("Pago pelo chão e pergunto da tina.", "social.negotiation")
    pay = text_file("pay.txt", """Dante conta as moedas na mesa, ao lado da massa.

Berta olha o cobre, depois Dante, e varre as moedas para o bolso do avental com a mão cheia de farinha, sem contar. Contou com os olhos.

— A tina era dele — diz. — Trinta anos fazendo tina para a rua inteira, e a dele era a mais feia. Torta de um lado. Dizia que era para ninguém roubar.

Ela volta para a massa. Os ombros redondos sobem e descem.

— Vendi para o enterro. Não me arrependo. Tina não chora defunto.""")
    engine("turn", "add", "dante_copia", stdin=f"set narrative --from {pay}\nset mentions pc_dante,npc_berta_viuva\nset time.advance_minutes 10\n"
           f"op set npc_berta_viuva profile.body {json.dumps(berta_body, ensure_ascii=False)}\n"
           "menu \"Perguntar do marido\" \"Agradecer e voltar\" \"Oferecer comprar pão para a casa\" \"Perguntar dos filhos\"\n", show=False)
    data = json.loads(engine("apply", "dante_copia", tid, "--json", show=False))
    out(f"$ engine apply dante_copia  → ok={data['ok']}, BODY_MISSING: "
        f"{[w['message'] for w in data['warnings'] if w['code'] == 'BODY_MISSING'] or 'nenhum'}")
    v = json.loads(engine("validate", "dante_copia", "--json", show=False))
    out(f"$ engine validate dante_copia  → BODY_MISSING: {[w['message'] for w in v['warnings'] if w['code'] == 'BODY_MISSING'] or 'nenhum'}")
    out(f"build da Berta (intacto, vestido): {sheet('npc_berta_viuva')['profile']['build']!r}")

    out("\n" + "=" * 100 + "\n3) A CENA DA CHUVA (Frida volta pelo pátio debaixo do aguaceiro; a parte que aparece, da ficha)\n" + "=" * 100)
    out(f"body da Frida (ficha): {frida_body!r}\n")
    tid = new("Vou ao pátio atrás da Frida.", "social.interaction")
    rain = text_file("rain.txt", """📍 Casa da viúva Berta, rua dos Tanoeiros · 🕰️ Dia 22 da primavera de K450, anoitecer

O céu fecha de uma vez quando Berta desce a rua com a gamela vazia. A primeira gota estala na pedra do pátio; a segunda já vem com as outras, grossas, mornas, e o poço começa a cantar.

Frida está no meio do pátio, recolhendo do varal as camisas dele, e não corre. Termina a fila inteira, prende o último pregador na boca, e só então se vira.

A chuva colou a camisa curta de linho no corpo dela. O pano fino ficou da cor da pele, cor de pão cru, e por baixo dele as aréolas largas e redondas aparecem escuras, castanho-rosadas, com os mamilos grossos marcando o tecido. Ela segura a trouxa de roupa contra a barriga, não contra o peito.

— Estão secas, Rei — diz, com o pregador entre os dentes. — Por dentro.

As orelhas de cão pingam. A da ponta cortada treme uma vez para tirar a água.

— Por fora, nem tanto.""")
    menu3 = "menu \"Tirar o próprio casaco e pôr nos ombros dela\" \"Pegar a trouxa e mandá-la para dentro\" \"Ficar na chuva com ela\" \"Rir e dizer que ela está mais molhada que as camisas\"\n"
    base3 = (f"set narrative --from {rain}\nset mentions pc_dante,npc_frida\n"
             "set scene.present pc_dante,npc_frida\nset time.advance_minutes 10\n" + menu3)
    r = engine("turn", "add", "dante_copia", stdin=base3)
    out(f"→ códigos: {codes(r)}\n")
    r = engine("turn", "add", "dante_copia", stdin=base3 + "set content_flags '[\"exposicao\"]'\nset exposed '[\"npc_frida\"]'\n")
    bw, pw = words(frida_body), words(Path(rain).read_text(encoding="utf-8"))
    out(f"→ medida: {len(bw & pw)} de {len(bw)} palavras do body na prosa ({sorted(bw & pw)}): o piso é 3; sem catálogo")
    data = json.loads(engine("apply", "dante_copia", tid, "--json", show=False))
    out(f"$ engine apply dante_copia  → ok={data['ok']}, erros={[e['code'] for e in data['errors']]}")
    aud = engine("narration", "dante_copia", "--last", "1", show=False)
    out("$ engine narration dante_copia --last 1\n" + aud)
finally:
    shutil.rmtree(CP, ignore_errors=True)
    shutil.rmtree(KC, ignore_errors=True)
    shutil.rmtree(TMP, ignore_errors=True)
