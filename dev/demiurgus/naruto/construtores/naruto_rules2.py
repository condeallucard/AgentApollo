# Segunda parte do construtor (exec pelo naruto_rules.py: usa rules, nsm, PROV, SRC, FAME, MS).

rules["calendar"]["world_pace"] = {
    "source": "rpg_adaptation (o ritmo do engine; a régua da renda semanal veio deste Naruto RPG)", "default": "realista",
    "levels": {"realista": {"divide": 1, "close_days": 90, "close_name": "estação"},
               "rapido": {"divide": 3, "close_days": 30, "close_name": "mês"},
               "instantaneo": {"divide": 12, "close_days": 7, "close_name": "semana"}},
    "rule": "config.world_pace: os prazos do mundo ÷ divide; o domínio fecha a cada close_days"}
rules["calendar"]["day_periods"].update({"anoitecer": [18, 20], "meia-noite": [23, 25], "tarde da noite": [22, 26]})

rules["checks"] = {
    "source": nsm("32, 33, 57", "rules/TESTES.md"),
    "check": {"formula": "d20 + o atributo (cru, 1–20) + o bônus do domínio na disciplina + outros (NSM §32)",
              "attribute_aliases": {"PER": "INT", "VONTADE": "VONT", "CARISMA": "CAR", "FORCA": "FOR", "VELOCIDADE": "VEL",
                                    "INTELIGENCIA": "INT"},
              "advantage": "rolar 2d20 e usar o maior; desvantagem usa o menor; não acumulam (NSM §32-5)",
              "critical": "20 natural é sucesso com algo a mais; 1 natural é falha que custa (posição, tempo, chakra, exposição), "
                          "nunca mutilação por surpresa; o crítico não burla regra dura (NSM §32)"},
    "skills": {
        "source": "rpg_adaptation: a grade de perícias do engine com os atributos do Naruto; percepção = INT + sensoriamento "
                  "(NSM §9-4); persuadir e intimidar = CARISMA (NSM §32-2, §57-2)",
        "atletismo": {"name": "Atletismo", "attribute": "FOR", "verbs": "escalar, nadar, saltar, carregar", "arts": [], "resists_with": "atletismo"},
        "acrobacia": {"name": "Acrobacia", "attribute": "VEL", "verbs": "equilíbrio, queda, esquiva no terreno", "arts": [], "resists_with": "acrobacia"},
        "furtividade": {"name": "Furtividade", "attribute": "VEL", "verbs": "esconder-se, andar sem ruído, seguir sem ser visto",
                        "arts": [], "against": "pessoa", "resists_with": "percepcao"},
        "suprimir_chakra": {"name": "Suprimir o chakra", "attribute": "CHAKRA", "verbs": "esconder a própria presença de chakra",
                            "arts": ["ninjutsu"], "against": "pessoa", "resists_with": "percepcao"},
        "maos_leves": {"name": "Mãos leves", "attribute": "VEL", "verbs": "furtar, plantar, trocar o selo na mão", "arts": [], "resists_with": "percepcao"},
        "resistencia": {"name": "Resistência", "attribute": "VONT", "verbs": "aguentar dor, veneno, fome, tortura", "arts": []},
        "investigacao": {"name": "Investigação", "attribute": "INT", "verbs": "examinar, deduzir, achar pista", "arts": []},
        "conhecimento": {"name": "Conhecimento", "attribute": "INT", "verbs": "história, clãs, técnicas, política", "arts": []},
        "medicina": {"name": "Medicina", "attribute": "INT", "verbs": "diagnóstico, anatomia, veneno", "arts": ["iryo"]},
        "percepcao": {"name": "Percepção", "attribute": "INT", "verbs": "notar, ouvir, ver o escondido",
                      "arts": ["sensoriamento"], "resists_with": "furtividade"},
        "intuicao": {"name": "Intuição", "attribute": "INT", "verbs": "ler a pessoa, achar a mentira", "arts": [], "against": "pessoa",
                     "resists_with": "enganacao"},
        "persuasao": {"name": "Persuasão", "attribute": "CAR", "verbs": "convencer, negociar", "arts": [], "against": "pessoa",
                      "resists_with": "vontade", "social": True},
        "intimidacao": {"name": "Intimidação", "attribute": "CAR", "verbs": "ameaçar, Killing Intent", "arts": [], "against": "pessoa",
                        "resists_with": "vontade", "social": True},
        "enganacao": {"name": "Enganação", "attribute": "CAR", "verbs": "mentir, disfarçar a intenção", "arts": [], "against": "pessoa",
                      "resists_with": "intuicao", "social": True, "listener": True},
        "vontade": {"name": "Vontade", "attribute": "VONT", "verbs": "resistir a genjutsu, a Killing Intent, à ordem", "arts": ["genjutsu"]},
    },
    "threat_dc": {"source": nsm("33-C e 56", "rules/TESTES.md") + ": CD = 10 + o eixo do oponente, o eixo na faixa do rank da "
                            "missão (padrão = o piso da faixa, chefe = o teto); o PV é " + PROV,
                  "D": {"standard": 13, "boss": 16, "hp": [20, 45]}, "C": {"standard": 17, "boss": 22, "hp": [45, 90]},
                  "B": {"standard": 23, "boss": 28, "hp": [90, 160]}, "A": {"standard": 29, "boss": 34, "hp": [160, 300]},
                  "S": {"standard": 35, "boss": 40, "hp": [300, 600]}, "provisional_hp": True},
    "difficulty": {"source": nsm("33", "rules/TESTES.md"), "trivial": 5, "facil": 10, "moderado": 13, "dificil": 16,
                   "muito_dificil": 20, "heroico": 25, "lendario": 30, "sobre_humano": 35, "monstruoso": 40, "divino": 45,
                   "rule": "CD = 10 + o eixo do que se opõe, nunca de quem rola; obstáculo de gente comum não sobe porque o PC é forte"},
    "social_dc": {"source": nsm("33", "rules/TESTES.md") + ": pela natureza do NPC, tabela fixa; acima de elite mortal é disputa "
                            "CARISMA × CARISMA (empate favorece o NPC)",
                  "comum": {"range": [8, 10], "training": 0, "example": "civil comum"},
                  "profissional": {"range": [12, 14], "training": 2, "example": "mercador, burocrata"},
                  "elite_mortal": {"range": [14, 16], "training": 4, "example": "conselheiro, chefe de clã, jōnin veterano (TETO)"},
                  "rule": "a rolagem social ganha a SALA, nunca o TABULEIRO: sucessão, voto de conselho e verba do Daimyō correm "
                          "pela governança (NSM XIII), não por um d20"},
    "contests": {"source": nsm("20, 21, 9-4", "rules/GENJUTSU.md, PROGRESSAO.md"),
                 "genjutsu": {"apply": "d20 + CHAKRA + domínio em genjutsu", "resist": "d20 + VONT + domínio em genjutsu",
                              "depth": {"raso": [1, 4], "firme": [5, 9], "total": [10, None]},
                              "layers_dc": 3, "body": "não fere de verdade, mas o corpo acredita: choque, desmaio, trauma",
                              "vectors": {"visual": "contato ocular; anulado por névoa, escuridão, olhos fechados, olhar os pés",
                                          "sonoro": "som, sino, flauta, voz; ignora os olhos; Fūton dispersa",
                                          "tatil": "contato físico", "ambiental": "selo, armadilha, área preparada"},
                              "breaks": ["Genjutsu Kai (perceber + Controle bom)", "chakra de terceiro", "dor real",
                                         "obstruir o vetor", "dōjutsu ou mente treinada"],
                              "rule": "a quebra fica visível no menu (genjutsu sem saída é sequestro); a palavra Yin tem data (TM-10)"},
                 "sensing": {"hide": "d20 + CHAKRA + domínio em ninjutsu", "find": "d20 + INT + domínio em sensoriamento",
                             "rule": "esconder o chakra × sentir é disputa; sensoriamento é órgão, quase ninguém tem"}},
    "passive_resistance": {"source": nsm("21", "rules/GENJUTSU.md") + " (TM-19, T-071)",
                           "by_will": {"16-20": 2, "21-25": 3, "26+": 4},
                           "declared": "Uzumaki, Aburame e jinchūriki declaram na ficha (valor 2–4, fonte); com as duas, vale a maior",
                           "rule": "o número sai da régua, nunca de cabeça"},
}

GATES = [("Kaimon", "exaustão pesada, dores por dias", 2, "Dai-Ichi", "Kai!"),
         ("Kyūmon", "exaustão pesada, dores por dias", 3, "Dai-Ni", "Kai!"),
         ("Seimon", "rasgos musculares: semanas de recuperação", 5, "Dai-San", "Kai!"),
         ("Shōmon", "rasgos musculares; −1 permanente em Força se repetido sem descanso", 7, "Dai-Yon", "KAAAI!"),
         ("Tomon", "meses de reabilitação; a carreira encurta", 9, "Dai-Go", "KAAAI!"),
         ("Keimon", "dano estrutural; sequela permanente definida em cena", 12, "Dai-Roku", "KAAAI!"),
         ("Kyōmon", "dano estrutural; o corpo nunca volta ao que era", 16, "Dai-Nana", "KAAAI!"),
         ("Shimon", "MORTE", "fora de escala", "Dai-Hachi", "KAAAI!")]
stages = [{"name": n, "price": p, "bonus": b, "chant": f"Hachimon Tonkō: {o}: {n}, {k}"} for n, p, b, o, k in GATES]
stages[-1]["warning"] = ("o oitavo portão mata: o DM avisa em texto claro antes (CAN-07); só uma intervenção de nível SS salvou "
                         "alguém, e aleijado")
rules["combat"] = {
    "source": nsm("17, 18, 32", "rules/TAIJUTSU.md, TESTES.md"),
    "monster_by_rank": {"source": "rpg_adaptation — o ataque do engine = CD padrão − 8 (" + PROV + ")", "provisional": True,
                        "D": {"attack": 5, "damage": "1d8+2", "ac": 13}, "C": {"attack": 9, "damage": "2d6+3", "ac": 15},
                        "B": {"attack": 15, "damage": "3d8+4", "ac": 18}, "A": {"attack": 21, "damage": "4d10+5", "ac": 21},
                        "S": {"attack": 27, "damage": "6d10+6", "ac": 25}},
    "body_price": {"source": nsm("18", "rules/TAIJUTSU.md") + " (T-066, T-067); CAN-07",
                   "powers": {"hachimon": {
                       "discipline": "taijutsu", "discount_by_rank": {"A": 2, "S": 4, "SS": 6},
                       "discount_note": "desconto = bônus de taijutsu − 4 (Mestre +6 → 2 portões, Lendário +8 → 4, Transcendente +10 → 6)",
                       "stages": stages,
                       "rule": "o DM nunca sugere abrir portão; o preço é declarado antes; destrave por treino + tutor + marco (1–3 médio, "
                               "4–5 maior, 6–7 maior + anos, 8º supremo); empilha com Modo Sábio e sobrecarga; o KAI se ouve, mais "
                               "longo quanto mais o corpo paga",
                       "speech": {"source": nsm("18-5", "rules/TAIJUTSU.md"),
                                  "always": "a invocação do portão seguinte, o nome da técnica e o grito passam sempre",
                                  "conversation_by_rank": {"C": "uma palavra ou um nome", "B": "frase curta com desvantagem na ação seguinte",
                                                           "A": "frase curta sem custo", "S": "fala", "SS": "fala"}},
                       "hp_note": PROV + " (o preço é texto; o PV por degrau espera o autor)"}}},
    "gap_ceiling": {"source": nsm("32-6", "rules/TESTES.md") + " (T-093, revista: só neste universo)",
                    "rule": "o muito mais fraco não fere quem está muito acima: custa posição, tempo ou recurso; a folga mede a escala"},
    "taijutsu_without_chakra": {"source": nsm("17", "rules/TAIJUTSU.md") + " (T-064)",
                                "rule": "taijutsu não gasta chakra e funciona sob supressão; o rank alto pede atributo físico (FOR, VEL), "
                                        "não domínio de chakra"},
}

rules["swordsmanship"] = {
    "source": nsm("17, 19, 27", "rules/TAIJUTSU.md, DISCIPLINAS.md") + ": a arte do corpo é o taijutsu (e a lâmina, o kenjutsu); "
              "a ficha usa abilities.sword com a escola do estilo",
    "own_school": {"source": nsm("17", "rules/TAIJUTSU.md"), "field": "abilities.sword.school",
                   "rule": "estilo próprio é escola da mesa, com o nome do jogador", "damage": 0},
    "schools": {
        "goken": {"name": "Punho Forte (Gōken)", "source": nsm("17", "rules/TAIJUTSU.md") + " (T-065)",
                  "note": "Gai e Lee: dano ao corpo, força bruta, velocidade; ignora o eixo de chakra", "mechanics": {"damage": 1}},
        "juken": {"name": "Punho Gentil (Jūken)", "source": nsm("17", "rules/TAIJUTSU.md") + " (T-065)",
                  "note": "Hyūga, exige Byakugan: injeta chakra nos 361 tenketsu e SELA o sistema do alvo (sem jutsu)", "mechanics": {}},
        "nintaijutsu": {"name": "Nintaijutsu", "source": nsm("17", "rules/TAIJUTSU.md"),
                        "note": "taijutsu potencializado por chakra ou modo (Modo Kurama, Shikotsumyaku)", "mechanics": {}},
        "interceptacao": {"name": "Interceptação", "source": nsm("17", "rules/TAIJUTSU.md"),
                          "note": "o Sharingan lendo o movimento antes de acontecer", "mechanics": {}},
        "kenjutsu": {"name": "Kenjutsu", "source": nsm("27", "rules/DISCIPLINAS.md") + " (T-079)",
                     "note": "espada + chakra (Chakra Nagashi: a natureza no corte); Sete Espadachins da Névoa, Kumo, Iaidō, os "
                             "samurai do País do Ferro (chakra sem ninjutsu)", "mechanics": {}},
    },
    "ranks": "o rank da arte é o domínio (E..SS, rules/ranks.json)",
    "touki": {"source": "o Touki é do MT; o Naruto não tem", "levels": {}},
    "techniques": {"source": nsm("19", "rules/TAIJUTSU.md") + "; rank do databook (canon/techniques/jutsu.json)",
                   "goken": [{"name": "Konoha Senpū", "rank": "D", "mechanics": {}}, {"name": "Kage Buyō", "rank": "C", "mechanics": {}},
                             {"name": "Omote Renge", "rank": "B", "mechanics": {}, "note": "exige o 1º portão"},
                             {"name": "Ura Renge", "rank": "A", "mechanics": {}, "note": "exige o 3º portão; kinjutsu de fato"},
                             {"name": "Asa Kujaku", "rank": "A", "mechanics": {}, "note": "6º portão"},
                             {"name": "Hirudora", "rank": "A", "mechanics": {}, "note": "7º portão"},
                             {"name": "Sekizō", "rank": "A", "mechanics": {}, "note": "7º portão"},
                             {"name": "Yagai", "rank": "S", "mechanics": {}, "note": "8º portão"}]},
    "technique_mechanics": {"source": "rpg_adaptation (o vocabulário do engine)", "vocabulary": {}, "origins": {}},
    "kenjutsu": {"source": nsm("27", "rules/DISCIPLINAS.md") + " (T-079)",
                 "tools": ["kunai", "shuriken", "senbon", "makibishi", "fumaça", "papel-bomba", "fio de aço", "pergaminho de armazenamento"],
                 "seven_swords": ["Kubikiribōchō", "Samehada", "Nuibari", "Kabutowari", "Shibuki", "Kiba", "Hiramekarei"],
                 "puppetry": "marionete (Kugutsu), hiden de Suna: fios de chakra, um dedo por boneco; Controle e INT altos",
                 "science_tool": "a ferramenta científica ninja só existe na linha pós-guerra"},
}

rules["races"] = {
    "source": "o mundo shinobi é humano (CAN-08: clã é sangue, não raça); bijū e invocações são criaturas com ficha, não raça de PC",
    "races": {"race_humano": {"name": "Humano", "aliases": ["humano", "humana", "humanos", "humanas"], "bonuses": {},
                              "lifespan_years": 80, "childlike_appearance": False, "source": "obra", "pc_availability": "comum"}},
    "demography": {"source": "rpg_adaptation", "rule": "o mundo shinobi é humano: NPC novo nasce humano, e a prosa não precisa dizer",
                   "filters": [], "weights": {lid: {"race_humano": 100} for lid in (
                       "loc_continente_shinobi", "loc_pais_do_fogo", "loc_pais_do_vento", "loc_pais_da_agua", "loc_pais_do_raio",
                       "loc_pais_da_terra")}},
    "stature": {"source": "rpg_adaptation (a régua do engine)", "height_cm": {"default": {"f": [150, 172], "m": [160, 186]}}},
    "content_minors": {"source": "AGENTS.md §13 e races.json#content_rule (base): inviolável",
                       "rule": "a geração do cânone tem 12 anos no ano 0 (DB1) e 16–17 em Shippuden (DB3): personagem com menos de 18 "
                               "na data da campanha (canon get --year dá a idade da era) nunca entra em romance, sensualidade nem sexo, "
                               "sob enquadramento nenhum"},
}

rules["guild"] = {
    "source": nsm("36", "rules/ECONOMIA-E-MAPA.md") + ": a missão substitui a guilda (o PC recebe designação; toda recusa é registrada)",
    "institution": "missão designada pela vila",
    "ranks": ["D", "C", "B", "A", "S"],
    "meaning": {"D": "serviço civil (genin): 5k–50k ryō", "C": "escolta, entrega, bandido comum: 30k–100k",
                "B": "inimigo shinobi provável, espionagem (chūnin+): 80k–200k", "A": "shinobi de elite, guerra (jōnin): 150k–1M",
                "S": "risco de morte estrutural, segredo de estado (o Kage designa): 1M+"},
    "pay_source": "FB1 (os cinco valores), a coluna é o que o PC recebe (TM-28); CAN-33: o pagamento passa pela vila",
    "accept_above": 1,
    "accept_rule": "a vila designa; o PC pode pedir missão um rank acima do posto; recusar é registrado",
    "promotion": {"source": nsm("10", "rules/PROGRESSAO.md") + "; CAN-41",
                  "D": {"to": "C", "rule": "Exame Chūnin (liderança e julgamento, não força) ou nomeação"},
                  "C": {"to": "B", "rule": "nomeação a jōnin"}, "B": {"to": "A", "rule": "nomeação"},
                  "A": {"to": "S", "rule": "o Kage designa"}, "how": "posto é título, nunca nível; o DM nunca sugere promoção"},
    "rank_s": {"source": "world/dados/regua-missao-s.json (TM-21, TM-38)", **{k: MS[k] for k in MS if k in ("o_que_e", "como_se_le", "piso", "piso_fonte")}},
}

rules["fauna"] = {
    "source": "rpg_adaptation: no mundo shinobi a ameaça é gente; animal comum é rank D (NSM §56)",
    "rank_order": ["D", "C", "B", "A", "S"],
    "bands": {}, "rules": "invocação e bijū têm ficha (rules/magic.json#summon_contract; canon/creatures)",
}

rules["languages"] = {"source": "obra", "common": {"id": "lingua_comum", "name": "Língua comum",
                                                   "rule": "o continente fala uma língua só; o sotaque é da vila"},
                      "racial": {}, "racial_rule": "não há língua de raça", "literacy": "shinobi sabe ler (Academia); o civil, varia"}

routes = [{"from": "loc_konoha", "to": k, "km": v, "source": "world/dados/distancias.json (lore-geografia l.40-45)"}
          for k, v in SRC["km"].items() if v is not None]
rules["travel"] = {
    "source": "world/lore-geografia.md, world/dados/distancias.json (T-036, T-113)",
    "scale_days": {"source": "rpg_interpretation", "pais_vizinho": [2, 6], "atravessar_o_continente": [14, 30]},
    "pc_speed": {"source": nsm("32", "rules/TESTES.md") + ": a VEL na escala (feito casual acima de 20)",
                 "rule": "shinobi viaja pelas árvores; a distância encolhe com a VEL e o Shunshin"},
    "routes": routes,
    "teleport": "Hiraishin, Kamui e invocação reversa existem e são técnica, nunca transporte de graça",
}

rules["economy"] = {
    "source": nsm("36", "rules/ECONOMIA-E-MAPA.md"),
    "unit": "ryo", "unit_note": "o dinheiro do estado é inteiro em ryō (o campo de estado é money.copper em todo universo)",
    "coins": {"ryo": {"copper": 1, "feel": "a moeda do mundo shinobi"}},
    "quest_rewards": {"D": [5000, 50000], "C": [30000, 100000], "B": [80000, 200000], "A": [150000, 1000000], "S": [1000000, None],
                      "source": "FB1 (NSM §36, TM-28)"},
    "teaching": "o ensino segue a regra do engine (horas de prática para quem ensina); o ensino pago de lá não vem (T-015, o engine vence)",
}

rules["laws"] = {
    "source": "CAN-31, CAN-35, world/lore-cultura.md §6 (T-114)",
    "themes": {"desercao": {"name": "deserção", "rule": "crime capital: a vila manda caçadores (CAN-31)"},
               "kinjutsu": {"name": "técnica proibida", "rule": "proibida por custo; consequência só com testemunha e decisão de facção"}},
}

rules["narration"] = {
    "source": nsm("7-4, 7-4-B, 15", "rules/CHAKRA.md, NINJUTSU.md"),
    "shout": {"source": nsm("7-4-B", "rules/CHAKRA.md") + " (T-052)",
              "rule": "o nome se grita como se fala, em romaji, nunca kanji (\"Katon: Gōkakyū no Jutsu!\"); a tradução serve ao leitor "
                      "entre travessões; o grito é proporcional ao esforço (Kai! · KAAAI!) e raro: esforço que não custa não ganha grito; "
                      "sob furtividade declarada, nada se grita"},
    "honorifics": {"source": "obra", "terms": ["sensei", "sama", "senpai", "dono", "kun", "chan", "san", "Hokage", "Kazekage",
                                               "Mizukage", "Raikage", "Tsuchikage", "Daimyō"]},
    "jutsu_sense": "todo jutsu tem cara, som, cheiro e temperatura; nunca 'ele usa Katon' (NSM §15)",
}

rules["social"] = {
    "source": nsm("11", "world/ORDEM.md") + " (T-036)",
    "fame": {"source": "world/dados/regua-fama.json (11-C, regra de mesa de 01/10/2026)", "registry": "Livro Bingo (CAN-32)",
             "rule": FAME.get("o_que_e", ""), "how": FAME.get("como_se_le", ""),
             "epithets": "a alcunha é do mundo, nunca do jogador (NSM §11)"},
}

rules["origins"] = {
    "source": "dm/CRIACAO.md (41, 42), rules/PATRONO.md (43), rules/LINHAGEM.md (29–31)",
    "origins": {"native": {"name": "Nativo (de clã ou sem clã)"}, "reincarnated": {"name": "Reencarnado"},
                "adapted": {"name": "Personagem adaptado (herança de alma, recriação nativa ou híbrido)"}},
    "patron": {"source": nsm("43", "rules/PATRONO.md") + " (T-101, T-102)",
               "what": "Opção A: Deus Exterior (de fora do cosmos de chakra); Opção B: camada Ōtsutsuki, entidade do cânone",
               "native_allowed": ["char_otsutsuki_hagoromo", "char_otsutsuki_hamura", "char_indra", "char_ashura", "char_kurama"],
               "native_allowed_note": "patrono nativo do cânone (Besta, ancestral, eco de Indra/Ashura) com o mesmo teto do externo",
               "native_ceiling": {"source": nsm("43-2, 29", "rules/PATRONO.md, LINHAGEM.md") + ": o maior pacote nativo é o jinchūriki",
                                  "items": [{"item": "reserva", "path": "stats.mana.max", "min": 2500, "why": "jinchūriki: Descomunal (NSM §6, §29)"}]},
               "dials": {}},
    "clan": {"source": nsm("31, 31-2", "rules/LINHAGEM.md") + " (T-088, revista: só neste universo); CAN-08, CAN-11",
             "rule": "clã é sangue; o hiden é saber: ensina, rouba, perde; a linhagem não se ensina",
             "clans": {"nara": "Kagemane", "yamanaka": "Shintenshin", "akimichi": "Baika (pílulas: a verde mata)",
                       "inuzuka": "ninken, olfato, Gatsūga", "aburame": "kikaichū (o corpo é ninho)", "uchiha": "Sharingan + Katon",
                       "hyuga": "Byakugan + Jūken", "senju": "vitalidade; Mokuton em Hashirama",
                       "uzumaki": "reserva vasta, longevidade, fūinjutsu, Corrente Adamantina", "kaguya": "Shikotsumyaku",
                       "sarutobi": "Enma, todas as naturezas", "hozuki": "o corpo vira água", "kurama": "genjutsu que se torna real"}},
    "dojutsu": {"source": nsm("30", "rules/LINHAGEM.md") + " (T-087); CAN-12, CAN-13, CAN-44",
                "sharingan": {"awakens": "trauma emocional intenso", "stages": {"1": "chakra visível, leitura básica",
                                                                              "2": "leitura preditiva; começo de cópia",
                                                                              "3": "cópia completa do que o corpo executa (não kekkei genkai nem hiden de corpo)"},
                              "cost": "chakra contínuo; não-Uchiha não desliga"},
                "mangekyo": {"awakens": "a morte de quem é mais próximo", "techniques": ["Amaterasu", "Tsukuyomi", "Susanoo", "Kamui",
                                                                                         "Kotoamatsukami", "Izanagi", "Izanami"],
                             "cost": "cada uso corrói a visão; uso continuado = cegueira permanente (T-014 no tempo longo)",
                             "eternal": "os olhos de um irmão de sangue: tira a cegueira, mantém o poder"},
                "byakugan": "quase 360° (ponto cego na base do pescoço), quilômetros, através da matéria, os 361 tenketsu",
                "rinnegan": "os Seis Caminhos (Deva, Asura, Humano, Animal, Preta, Naraka); Rinne Tensei custa a vida; rank S/SS"},
    "jinchuriki": {"source": nsm("29", "rules/LINHAGEM.md") + " (T-086); CAN-15, CAN-16",
                   "gains": "reserva Descomunal, regeneração, sensor de emoção negativa, o chakra da Besta",
                   "pays": "o ódio da vila, a solidão, a Besta querendo sair", "extraction": "a extração mata o jinchūriki (Uzumaki aguenta um pouco)"},
    "sealed_power": {"source": nsm("29", "rules/LINHAGEM.md") + " (T-084)",
                     "ladder": ["vazamento (manto de 1–3 caudas, o corpo queima)", "manto completo (4–8, perda de controle: tragédia, nunca vantagem)",
                                "trégua (cena de confronto interno real)", "parceria (nome dito, ódio resolvido: +6 físicos, voo, Bijūdama)",
                                "Modo Kurama / fusão (S sustentado)"],
                     "rule": "a escada é emocional, não de treino; a Besta é NPC pleno com voz e agenda; não conhece o que vem de fora do cosmos"},
    "divergence": {"source": "world/governanca.md XIII-1 (T-002)", "default": "off",
                   "rule": "opção de sessão zero, desligada de padrão; como liga, o autor decide (T-002)"},
}

rules["progression"] = {
    "source": nsm("10, 34, 35", "rules/PROGRESSAO.md"),
    "rule": "sem XP: treino narrado + marcos (NSM §34); posto ≠ nível (CAN-29)",
    "milestones": {"menor": ["jutsu novo de rank baixo", "+1 atributo por treino focado"],
                   "medio": ["domínio sobe um degrau até Proficiente", "selo reduzido", "portões 1–3"],
                   "maior": ["Especialista em diante", "uma mão só", "portões 4–7", "Modo Sábio"],
                   "supremo": ["Lendário+", "o 8º portão", "peça do jogo cósmico"],
                   "validation": "o marco é o que a cena demonstrou, nunca a contagem"},
    "tutor": {"source": nsm("34", "rules/PROGRESSAO.md") + " (T-098)", "from_rank": "B",
              "feat_required": "acima de Especialista o salto pede fonte (tutor, lugar, escola): reason 'marco:<feito>' (PROMOTION_FEAT)",
              "without_tutor_days_factor": 1.5, "tutor_bonus": "vantagem no teste do feito"},
    "training_days": {"source": nsm("34", "rules/PROGRESSAO.md") + " (talento médio; gênio corta ~40 %; Kage Bunshin muito mais)",
                      "D": {"label": "meses"}, "C": {"label": "1–2 anos"}, "B": {"label": "anos"}, "A": {"label": "anos e um marco"},
                      "S": {"label": "uma vida ou um marco de campanha"}, "SS": {"label": "campanha inteira"}},
    "life_phases": {"infancia": {"ages": [0, 6], "note": "antes da Academia"},
                    "academia": {"ages": [6, 12], "note": "a Academia (o genin se forma por volta dos 12)"},
                    "shinobi": {"ages": [12, None], "note": "a carreira; a curva de declínio é do T-014 (pendência do autor)"}},
    "technique_creation": {"source": nsm("16", "rules/NINJUTSU.md") + " (T-061, revista: só neste universo)",
                           "time": {"C": "dias", "B": "semanas", "A": "meses (uma semana com Kage Bunshin em massa)", "S": "anos ou um marco"},
                           "rule": "declarar efeito, naturezas e o eixo (forma ou natureza); o rank pela escala de impacto, honesto; a falha "
                                   "produtiva dá a versão instável; o nome é do jogador, a alcunha é do mundo"},
}

rules["domain"] = {
    "source": "world/governanca.md XIII-2 (a ficha da vila; a mecânica do suserano e do território é da leva D)",
    "population_floor": {"source": "world/lore-geografia.md (o mundo em número)", "aldeia": [50, 500], "vila_grande": [500, 3000],
                         "cidade_pequena": [5000, 20000], "vila_oculta": [10000, 100000], "capital_do_daimyo": [100000, None]},
    "gdp": {"source": "rpg_adaptation (" + PROV + ")", "provisional": True,
            "per_capita_gold_per_year": {"pobre": [0.3, 0.8], "mediano": [0.8, 2], "prospero": [2, 5], "potencia": [5, 15]},
            "tax_share": [0.1, 0.25]},
    "legitimacy": {"source": "CAN-27, CAN-29", "rule": "o Kage é escolhido pelo conselho e aprovado pelo Daimyō; o posto é título"},
}

# leva D: as instituições do mundo shinobi (a mecânica genérica é do engine; aqui os dados)
ORG = json.loads((ROOT / "source/world/dados/regua-organizacao.json").read_text(encoding="utf-8"))
rules["domain"].update({
    "suzerain": {"source": "world/governanca.md XIII-2 (T-011); CAN-27", "rule": "o Daimyō assina a verba e pode demitir o Kage; a verba "
                 "entra na estação (domain --season: suserano.verba_estacao_copper); o conselho freia; overpower militar não é overpower político"},
    "tenure": {"source": "world/governanca.md XIII-2-F (T-012)", "rule": "três camadas sobre o mesmo chão: jurisdição (sempre da vila), "
               "propriedade (escritura), concessão com encargo que aponta um cargo; o titular resolve o encargo fora de cena, nunca anzol no PC"},
    "organization_qualities": {
        "source": "world/dados/regua-organizacao.json (REIGN, ACKS; regra de mesa de 28/09/2026) (T-033); a nota sai dos insumos",
        "forca": {"weights": ORG["forca"]["pesos_por_posto"], "thresholds": ORG["forca"]["limiares"]},
        "tesouro": {"thresholds": ORG["tesouro"]["limiares"]},
        "influencia": {"weights": ORG["influencia"]["pesos_por_canal"], "thresholds": ORG["influencia"]["limiares"]},
        "patrimonio": {"weights": ORG["patrimonio"]["pesos_por_tipo"], "holding_multiplier": ORG["patrimonio"]["multiplicador_por_posse"],
                       "thresholds": ORG["patrimonio"]["limiares"]},
        "lealdade": {"base": ORG["lealdade"]["base_por_adesao"], "queue_bonus": 1, "limits": ORG["lealdade"]["limites"]}},
})
rules["social"]["threat_registry"] = {
    "source": "CAN-32; world/ORDEM.md §11 (T-015)", "name": "Livro Bingo",
    "rule": "mantido pelas vilas: quem entra tem rank e recompensa por cabeça (ficha bingo {rank, recompensa_copper, fonte}); entra o que "
            "foi testemunhado (sobrecarga ×10 vira entrada); quem lê é shinobi de vila e caçador"}

# a faixa da tarefa pela CD de ameaça (base: attributes.json#task_bands): a ameaça D..S do Naruto no índice das scale_bands
# dele, pelo ATR do meio da faixa da escada de oponente (NSM §56: D 3–6, C 7–10, B 11–14, A 15–18, S 19–22)
rules["attributes"]["task_bands"] = {"source": nsm("56", "rules/TESTES.md") + ": o ATR do meio da faixa de cada rank de missão "
                                               "no índice das scale_bands do Naruto", "threat": {"D": 0, "C": 1, "B": 2, "A": 3, "S": 4}}

# A fama: o motor do engine vence (T-016, T-036); o bloco do MT é o motor com nomes do MT; aqui, o mesmo motor com os
# nomes do Naruto. Dívida registrada (P-05 em dev/demiurgus/naruto/triagem.json): subir a parte genérica à base.
MT = Path(sys.argv[1]) / "universes" / "mushoku_tensei" / "rules"


def mt(file, key):
    return json.loads((MT / f"{file}.json").read_text(encoding="utf-8"))[key]


fame = mt("social", "fame")
fame.update({
    "source": nsm("11, 11-B, 11-C", "world/ORDEM.md") + " e world/dados/regua-fama.json; o motor (métricas, ganho, prazo, procura) é o "
              "do engine (rpg_adaptation, os mesmos números do MT)",
    "global_exception": "entrar no Livro Bingo com recompensa de rank S ou virar Kage: a notícia corre o continente (CAN-32)",
    "racial": "o jinchūriki carrega o medo da vila de nascença (NSM §29); o desertor, a sentença (CAN-31)",
    "registry": "Livro Bingo (CAN-32): mantido pelas vilas, com recompensa por cabeça (T-015, leva D)",
    "anomaly_reaction": {"source": "world/lore-organizacoes.md (PROTOCOLO DE REAÇÃO À ANOMALIA)", "renome_threshold": 60,
                         "threshold_source": "rpg_adaptation (o do engine)", "reactors": [],
                         "rule": "quem reage à anomalia é a facção do mapa político com motivo (Raiz, ANBU, Akatsuki); o universo não "
                                 "nomeia reator fixo: a reação é decisão de NPC (rpg-npc-act)"},
})
rules["social"]["fame"] = fame

# o que nos blocos da base é dado do MT, o Naruto troca por chave (a fusão funde fundo)
rules["checks"]["forms"] = {"mundo_why_from_band": 6, "mundo_why_from_band_source": nsm("33-C", "rules/TESTES.md") + ": a CD do "
                            "Naruto é 10 + o eixo; acima do teto humano (eixo 21+) a CD passa de 31, a faixa 6 da escala dele"}
rules["magic"]["casting"] = {"source": nsm("7", "rules/CHAKRA.md"),
                             "announced_label": "selos (anuncia; interrompível: acertar durante os selos cancela e queima o chakra)",
                             "rule": "o jutsu sai pelos selos; nome dito anuncia; sob furtividade declarada, sem anúncio"}
rules["checks"]["oracle"] = {"price_words": ["ryo", "ryō", "ryos", "ryōs"]}
rules["combat"]["death"] = {"permanence": "a morte é real e não se desfaz de graça (CAN-24); o corpo reanimado não é o morto de volta "
                                          "(CAN-26); o que devolve vida custa outra (Kishō Tensei, Rinne Tensei: kinjutsu)",
                            "grave_wounds": "crítico brutal pode custar cicatriz, dedo, olho, mão; a medicina não devolve membro nem olho "
                                            "(rules/magic.json#healing_table)"}
rules["progression"]["training_clock"] = {
    "dc": 20, "dc_source": "rpg_adaptation — " + PROV + "; o relógio do engine com CD 10 foi medido na escala do modificador; "
                           "na escala crua do Naruto (d20 + atributo 1–20 + domínio) a mesma folga pede 10 a mais",
    "provisional": True, "attributes": {"espada": ["FOR", "VEL"], "default": ["INT"]}}
