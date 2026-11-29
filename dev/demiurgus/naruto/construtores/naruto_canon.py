"""Construtor do cânone do Naruto (Demiurgus leva C). Uso: python naruto_canon.py <worktree>.

Lê universes/naruto/source/ (intocado) e escreve universes/naruto/canon/**.json: invariantes NT-CAN-NN (T-119), técnicas
do JUTSU-DATABOOK (T-063), fichas do PERSONAGENS-DATABOOK por era (T-118, T-109), e as seções de lore como registros
(T-110 a T-115), cada um com fonte e camada. Tudo sob demanda: o Mestre lê pelo canon search|get.
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(sys.argv[1]) / "universes" / "naruto"
SRC = ROOT / "source"
OUT = ROOT / "canon"


def slug(text):
    t = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", t).strip("_")[:60]


def flat(text):
    return re.sub(r"\s+", " ", text.replace("```", " ")).strip()


def write(rel, category, desc, entries, conf="project"):
    p = OUT / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    data = {"category": category, "description": desc, "defaults": {"confidence": conf}, "entries": entries}
    p.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return len(entries)


counts = {}
# ---------------------------------------------------------------- invariantes (T-119)
text = (SRC / "world/CANONE.md").read_text(encoding="utf-8")
inv = []
for m in re.finditer(r"^CAN-(\d\d) (⬛|⬜) (.+?)$(.*?)(?=^CAN-\d\d |^```|\Z)", text, re.M | re.S):
    num, mark, title, body = m.groups()
    fonte = re.findall(r"\[(DB\d|FB\d)\]", body)
    lines = [flat(x) for x in re.split(r"\n\s*\n", body.strip()) if flat(x)]
    inv.append({"id": f"NT-CAN-{num}", "type": "invariant", "name": flat(title).rstrip("."), "mark": mark,
                "summary": lines[0] if lines else flat(title),
                "facts": [{"claim": x} for x in lines[1:12]],
                "confidence": "project" if mark == "⬛" else "rpg_interpretation",
                "source": [f"N-CAN CAN-{num}"] + sorted(set(fonte))})
counts["invariants"] = write("invariants.json", "invariants",
                             "Os invariantes do mundo shinobi (world/CANONE.md): ⬛ firme (a obra afirma), ⬜ inferido (a mesa pode decidir). "
                             "O arquivo de lá avisa que a lista foi escrita de memória e só a linha com FONTE [DBn]/[FBn] foi conferida "
                             "nos databooks; a autoridade é o jogador ter lido. Cite o id ao afirmar algo do mundo.", inv)

# ---------------------------------------------------------------- técnicas (T-063)
jt = []
seen = set()
for line in (SRC / "world/JUTSU-DATABOOK.md").read_text(encoding="utf-8").splitlines():
    if not line.startswith("JUTSU │") or "romaji" in line:
        continue
    cols = [c.strip() for c in line.split("│")]
    if len(cols) < 10:
        continue
    _, romaji, english, rank, classe, tipo, efeito, alcance, users, fonte = cols[:10]
    cid = "jutsu_" + slug(romaji)
    if cid in seen:
        cid += "_" + slug(fonte)
    seen.add(cid)
    db = (re.findall(r"DB\d", fonte) or ["DB4"])[0]
    macron = re.sub(r"uu", "ū", re.sub(r"ou", "ō", romaji))  # o databook escreve Goukakyuu; a mesa, Gōkakyū
    aliases = [a for a in (english, macron) if a and a != romaji]
    jt.append({"id": cid, "type": "technique", "name": romaji, "aliases": aliases,
               "summary": f"{romaji} ({english}): rank {rank}, {classe}" + (f", {tipo}" if tipo != "—" else "") +
                          (f"; {efeito}" if efeito != "—" else "") + (f"; alcance {alcance}" if alcance != "—" else "") +
                          (f"; usuários: {users}" if users != "—" else ""),
               "rank": rank, "class": classe, "kind": tipo, "effect": efeito, "range": alcance, "users": users,
               "source": [db], "confidence": "obra"})
counts["techniques"] = write("techniques/jutsu.json", "techniques",
                             "As técnicas canônicas do JUTSU-DATABOOK (DB1–DB4): rank, classe, tipo, efeito, alcance e usuários; a nota de "
                             "mesa de cada técnica fica nas regras (rules/magic.json, swordsmanship.json). KEKKEI GENKAI, HIDEN e SENJUTSU "
                             "na coluna do rank são o rank deles: a força é de quem usa.", jt, conf="obra")

# ---------------------------------------------------------------- personagens por era (T-118, T-109)
ERA = {"DB1 · ano 0": (0, 0), "DB2 · ano ~1": (1, 2), "DB3 · Shippuden": (3, 3), "DB4 · fim da série": (4, 99)}
FIELDS = ["nome", "fonte_era", "idade", "vila", "nascimento", "sangue", "altura", "peso", "posto", "academia", "chunin",
          "missoes", "numeros", "especialidade", "personalidade", "comida", "nao_come", "palavra", "interesses", "quer_lutar"]
people = {}
for line in (SRC / "world/PERSONAGENS-DATABOOK.md").read_text(encoding="utf-8").splitlines():
    if not line.startswith("PESSOA │"):
        continue
    cols = [c.strip() for c in line.split("│")][1:]
    row = dict(zip(FIELDS, cols + [""] * (len(FIELDS) - len(cols))))
    people.setdefault(row["nome"], []).append(row)
chars = []
for name, rows in sorted(people.items()):
    eras = []
    for r in rows:
        lo, hi = ERA.get(r["fonte_era"], (None, None))
        era = {"from_year": lo, "to_year": hi, "databook": r["fonte_era"].split(" ")[0]}
        for k in ("idade", "vila", "posto", "altura", "peso", "missoes", "especialidade", "personalidade", "palavra", "interesses"):
            if r.get(k) and r[k] != "—":
                era[k] = r[k]
        nums = r.get("numeros")
        if nums and nums != "—":
            vals = nums.split("/")
            keys = ["nin", "tai", "gen", "int", "for", "vel", "sta", "selos"]
            try:
                era["databook_numbers"] = dict(zip(keys, [float(v) for v in vals]))
                era["piso_atributos"] = {"INT": round(float(vals[3]) * 4), "FOR": round(float(vals[4]) * 4),
                                         "VEL": round(float(vals[5]) * 4)}
            except ValueError:
                era["databook_numbers_raw"] = nums
        eras.append(era)
    eras.sort(key=lambda e: (e["from_year"] if e["from_year"] is not None else 999))
    last = eras[-1]
    summ = f"{name}: " + ", ".join(f"{k} {last[k]}" for k in ("vila", "posto", "especialidade") if last.get(k))
    chars.append({"id": "char_" + slug(name), "type": "character", "name": name, "summary": summ, "eras": eras,
                  "facts": [{"claim": f"{e['databook']}: " + ", ".join(f"{k} {e[k]}" for k in ("idade", "posto", "personalidade") if e.get(k))}
                            for e in eras],
                  "source": sorted({e["databook"] for e in eras}), "confidence": "obra"})
counts["characters"] = write("characters/databook.json", "characters",
                             "Pessoas do cânone pela fotografia do databook, uma era por databook (DB1 ano 0, DB2 ano 1–2, DB3 Shippuden "
                             "ano 3, DB4 fim da série, ano 4+). canon get <id> --year <ano> devolve a da era (T-109). Os números 1–5 ×4 são "
                             "o PISO do canônico em INT, FOR e VEL; a idade da era decide o que a política de conteúdo permite.", chars, conf="obra")


# ---------------------------------------------------------------- lore por seção (T-110 a T-115)
def sections(path):
    t = path.read_text(encoding="utf-8")
    parts = re.split(r"^## ", t, flags=re.M)[1:]
    for p in parts:
        head, _, body = p.partition("\n")
        yield head.strip(), body


def lore(file, rel, category, sig, prefix, typ, desc, only=None, skip=()):
    recs = []
    for head, body in sections(SRC / file):
        if only and not any(o in head for o in only) or any(s in head for s in skip):
            continue
        paras = [flat(x) for x in re.split(r"\n\s*\n", body) if flat(x) and not flat(x).startswith(">")]
        if not paras:
            continue
        recs.append({"id": f"{prefix}_{slug(head)}", "type": typ, "name": flat(head).strip("` "), "summary": paras[0][:700],
                     "facts": [{"claim": x[:500]} for x in paras[1:40]], "source": [f"{sig} §{flat(head)[:60]}"]})
    return write(rel, category, desc, recs)


counts["geography"] = lore("world/lore-geografia.md", "world/geography.json", "places", "N-GEO", "place", "place",
                           "Geografia (world/lore-geografia.md): países, vilas, o mundo em número, rotas e perigo (T-113)")
counts["culture"] = lore("world/lore-cultura.md", "culture/culture.json", "culture", "N-CULT", "cult", "culture",
                         "Cultura (world/lore-cultura.md): doutrina, Vontade do Fogo, estrutura social, clã e casamento, religião, tabus "
                         "e crimes, infância shinobi, vida cotidiana, luto, como cada vila soa (T-114)")
counts["organizations"] = lore("world/lore-organizacoes.md", "organizations/organizations.json", "organizations", "N-ORG", "org",
                               "organization", "Organizações (world/lore-organizacoes.md): Akatsuki, Raiz, ANBU, Sannin, Oto, Aliança, Sete "
                               "Espadachins, instituições civis e do mercado, protocolo de reação à anomalia (T-115)")
counts["chronology"] = lore("world/lore-cronologia.md", "history/chronology.json", "history", "N-CRON", "hist", "era",
                            "Cronologia (world/lore-cronologia.md): as eras, do mítico à Quarta Guerra (a fila do T-001)",
                            skip=("PONTOS DE ENTRADA", "RELÓGIOS"))
counts["entry_points"] = lore("world/lore-cronologia.md", "history/entry_points.json", "history", "N-CRON", "entry", "entry_point",
                              "Pontos de entrada da campanha por era: o que cada uma abre e fecha (T-111; sessão zero)", only=("PONTOS DE ENTRADA",))
counts["clocks"] = lore("world/lore-cronologia.md", "organizations/clocks.json", "clocks", "N-CRON", "clock", "clock",
                        "Relógios que correm sozinhos (Akatsuki, Orochimaru, Raiz, tensão Uchiha, Suna, Kiri, Kumo, mercado negro): o "
                        "motor de relógio de facção é do engine (T-110)", only=("RELÓGIOS",))
counts["npc_groups"] = lore("world/lore-npcs.md", "characters/groups.json", "characters", "N-NPC", "npcs", "character_group",
                            "O elenco de reação por grupo (world/lore-npcs.md): comando de Konoha, jōnin e clãs, Sannin, Akatsuki, os "
                            "outros Kage, a geração nova, as Bestas, as figuras míticas (T-116: numerar com o autor)",
                            skip=("POSTOS COM OCUPANTE",))
counts["posts"] = lore("world/lore-npcs.md", "organizations/posts.json", "posts", "N-NPC", "post", "post",
                       "Postos com ocupante em aberto: o Mestre propõe, o jogador confirma, fica registrado (T-112)",
                       only=("POSTOS COM OCUPANTE",))

BIJU = [("Shukaku", 1, "guaxinim, areia"), ("Matatabi", 2, "gato, chama azul"), ("Isobu", 3, "tartaruga"),
        ("Son Gokū", 4, "macaco, lava"), ("Kokuō", 5, "cavalo-golfinho, vapor"), ("Saiken", 6, "lesma, ácido"),
        ("Chōmei", 7, "besouro"), ("Gyūki", 8, "boi-polvo, tinta"), ("Kurama", 9, "raposa, a mais forte")]
counts["bijuu"] = write("creatures/bijuu.json", "creatures",
                        "As nove Bestas com Cauda (NSM §29, CAN-15): chakra consciente, NPC pleno com voz e agenda; a extração mata o "
                        "jinchūriki (CAN-16)",
                        [{"id": "biju_" + slug(n), "type": "creature", "name": n, "summary": f"{n}, a besta de {c} caudas: {d}",
                          "facts": [{"claim": "não reconhece o que vem de fora do cosmos de chakra (NSM §29, limite de conhecimento)"}],
                          "source": ["NSM §29", "N-CAN CAN-15"]} for n, c, d in BIJU])
# a palavra com data (T-072): Yin/Yang em boca de personagem só da Quarta Guerra em diante (cap. 503–548, ano 4)
counts["concepts"] = write("magic/concepts.json", "concepts",
                           "Conceitos do mundo cujo NOME tem data (T-072): a física vale em qualquer era; a palavra, só a partir do ano",
                           [{"id": "con_yin_yang", "type": "concept", "name": "Yin e Yang (Inton, Yōton)",
                             "summary": "Yin dá forma, Yang dá vida (CAN-49); genjutsu é Inton. Até a Quarta Guerra, professor e livro "
                                        "explicam genjutsu como o chakra tomando os nervos cranianos (cap. 259); 'Yin' em boca de "
                                        "personagem só a partir dos caps. 503–548 ou de quem sabe a era mítica",
                             "named_from": {"year": 4, "terms": ["Yin", "Inton", "Onmyōton"]},
                             "source": ["NSM §20", "N-CAN CAN-49"]}])
# ---------------------------------------------------------------- a fila datada (T-001) e os geradores (T-013)
# a cronologia dá o ANO e a ORDEM, não o dia; o World agenda com o dia e o porquê (engine/world.py#canon_queue_due)
FILA = [(0, "Formação dos times de genin", "Time 7 (Kakashi), Time 8 (Kurenai), Time 10 (Asuma); Time Guy um ano à frente"),
        (0, "País das Ondas", "Zabuza Momochi e Haku; Gatō; a ponte"),
        (0, "Exame Chūnin em Konoha", "Orochimaru se infiltra e marca Sasuke; Gaara revelado jinchūriki; Neji × Hinata"),
        (0, "Invasão de Konoha", "Suna e Oto atacam durante o exame; Hiruzen morre selando os braços de Orochimaru; Konoha sai "
                                 "com menos da metade da força (DB2)"),
        (0, "Tsunade, a Quinta Hokage", "Jiraiya a recruta"),
        (0, "Sasuke deserta", "o resgate falha; Naruto sai da vila com Jiraiya para treinar"),
        (3, "Naruto volta; a Akatsuki começa a coleta", "Naruto com 15/16 anos"),
        (3, "Gaara capturado", "o Shukaku é extraído e ele morre; Chiyo o revive com a própria vida; Sasori morre"),
        (3, "Ponte Tenchi", "Yamato e Sai no Time Kakashi; Kabuto, Orochimaru, as quatro caudas"),
        (3, "Kakuzu e Hidan; Asuma morre", "Shikamaru cobra"),
        (3, "Sasuke mata Orochimaru", "forma o Time Hebi/Taka; Deidara morre na própria explosão"),
        (3, "Jiraiya morre em Amegakure", "o código na coluna do sapo"),
        (3, "Itachi × Sasuke", "Itachi morre; Obito conta a verdade a Sasuke"),
        (3, "Assalto de Pain", "Konoha apagada por Shinra Tensei; Nagato usa Rinne Tensei e morre"),
        (3, "Danzō, Sexto Hokage interino; a Cúpula dos Cinco Kage", "Danzō exposto, morre pelas mãos de Sasuke"),
        (4, "A Quarta Guerra Mundial Shinobi", "a Aliança Shinobi; Edo Tensei em massa; Juubi, Madara, Kaguya; DB4: 8 a 10 de outubro")]
counts["queue"] = write("history/fila.json", "history",
                        "A linha canônica como relógio (T-001): os eventos datados por ano e ordem, que chegam como notícia, com ou sem o "
                        "PC, no regime sincronizado (world/governanca.md XIII-1); a figura da fila ocupa o lugar canônico dela e nunca vira "
                        "antagonista, aliada ou obsessão do PC por conta do Mestre",
                        [{"id": f"fila_{i:02d}_{slug(n)[:40]}", "type": "queue_event", "name": n, "summary": f"ano {y}: {s}",
                          "year": y, "order": i, "source": ["N-CRON §PARTE I — ANO 0" if y == 0 else "N-CRON §SHIPPUDEN — ANOS +3 a +4"]}
                         for i, (y, n, s) in enumerate(FILA, 1)])
gov = (SRC / "world/governanca.md").read_text(encoding="utf-8")
gens = []
for m in re.finditer(r"⚙️ GERADOR (\d) — (.+?)\n(.*?)(?=⚙️ GERADOR|\n```|\Z)", gov, re.S):
    n, name, body = m.groups()
    gens.append({"id": f"gen_{n}_{slug(name)[:40]}", "type": "generator", "name": flat(name), "summary": flat(body)[:600],
                 "source": [f"N-GOV XIII-4 gerador {n}"]})
counts["generators"] = write("history/generators.json", "history",
                             "Os geradores de conflito do regime aberto, pós-cânone (world/governanca.md XIII-4, T-013): entram como relógio de "
                             "facção quando a mesa muda de regime (config.canon_regime aberto); nunca menu nem chamado", gens)
print(json.dumps(counts, ensure_ascii=False))
