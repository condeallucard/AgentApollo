"""Construtor das regras do universo Naruto (Demiurgus leva C). Uso: python naruto_rules.py <worktree>.

Transpõe o Naruto Sistema Mestre do autor (universes/naruto/source/) para universes/naruto/rules/*.json no formato
do engine daqui. Cada bloco cita a seção (NSM §N) ou o arquivo de lá. O que o engine precisa e a fonte não dá
(número sem fonte) sai marcado "provisional" e entra nas pendências do autor (triagem.json#pendencias_do_goal).
"""
import json
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]) / "universes" / "naruto"
SRC = json.loads((ROOT / "source/world/dados/distancias.json").read_text(encoding="utf-8"))
FAME = json.loads((ROOT / "source/world/dados/regua-fama.json").read_text(encoding="utf-8"))
MS = json.loads((ROOT / "source/world/dados/regua-missao-s.json").read_text(encoding="utf-8"))
RANKS = ["E", "D", "C", "B", "A", "S", "SS"]
PROV = "provisório: o Naruto RPG não tinha o número (não tinha PV, T-092); vale o do engine até o autor decidir"


def nsm(sec, file):
    return f"NSM §{sec} (source/{file})"


rules = {}

rules["ranks"] = {
    "source": nsm("9", "rules/TESTES.md"),
    "order": RANKS,
    "labels": {"E": "E — Academia (Aprendiz)", "D": "D — Genin (Competente)", "C": "C — Chūnin (Proficiente)",
               "B": "B — Jōnin (Especialista)", "A": "A — Elite/ANBU (Mestre)", "S": "S — Kage (Lendário)",
               "SS": "SS — mitológico (Transcendente)"},
    "scope": "Por disciplina, nunca global: o domínio de cada arte (ninjutsu, cada natureza, genjutsu, fūinjutsu, iryō, "
             "senjutsu, sensoriamento...) é a escada Aprendiz → Transcendente e o teto do que se executa com segurança "
             "(Aprendiz=E … Transcendente=SS). O posto ao lado do rank é o repertório que a vila espera do título, nunca o "
             "teto de quem o tem (CAN-29); SS é regra de mesa, escala mitológica (NSM §9)",
    "domain_names": {"E": "Aprendiz", "D": "Competente", "C": "Proficiente", "B": "Especialista", "A": "Mestre",
                     "S": "Lendário", "SS": "Transcendente"},
    "attack_bonus": {"source": nsm("9", "rules/TESTES.md") + ": o bônus do domínio na disciplina",
                     "E": 0, "D": 1, "C": 2, "B": 4, "A": 6, "S": 8, "SS": 10},
    "spell_damage": {"source": "rpg_adaptation — " + PROV + "; a escada de dano do engine pelo índice do rank",
                     "provisional": True, "E": "1d8", "D": "2d8", "C": "4d8", "B": "8d8", "A": "12d8", "S": "narrative",
                     "SS": "narrative", "plus": "mod(INT) do conjurador, uma vez por técnica (o engine; o Naruto pode querer o CHAKRA, a potência)"},
    "mana_cost": {"source": nsm("6", "rules/CHAKRA.md") + " — tabela v2.7 (T-9), escolhida por benchmark (média 9,71 de 7,5)",
                  "E": 2, "D": 5, "C": 12, "B": 30, "A": 75, "S": 190, "SS": 600},
    "scale_resolution": {
        "source": nsm("33 e 56", "rules/TESTES.md, core/INVARIANTES.md") + ": a Justiça Absoluta e a escada de oponente",
        "narrative_if_rank_diff_at_least": 2, "advantage_if_rank_diff": 1, "narrative_miss_if_rank_below_at_least": 3,
        "same_rank": "combate pleno", "below": "desvantagem; vencer exige plano, terreno, sacrifício ou milagre",
        "rule": "A escala decide antes do dado; o rank é o da ficha (domínio na disciplina), nunca o posto (CAN-29). O muito "
                "mais fraco não fere: custa posição, tempo ou recurso (T-093, NSM §32-6)",
        "guild_rank_to_rank": {"D": "D", "C": "C", "B": "B", "A": "A", "S": "S"},
        "guild_rank_to_rank_source": "a missão D–S e o rank de técnica usam as mesmas letras (NSM §36, §56)"},
    "impact_scale": {"source": nsm("9", "rules/TESTES.md") + " (o que cada rank faz) e §15 (narrar no rank)",
                     "E": "utilidade de Academia: clone ilusório, transformação, substituição",
                     "D": "utilidade e armadilha; elemental básico; fere uma pessoa",
                     "C": "elemental de combate real; derruba um grupo; casa em chamas",
                     "B": "técnica de assinatura; dano de esquadrão; muralha de terra ou d'água",
                     "A": "decide uma batalha (Chidori, Rasengan, Kage Bunshin em massa)",
                     "S": "redesenha o campo (Susanoo, Mokuton de escala, Bijūdama, Edo Tensei)",
                     "SS": "escala mitológica: Ōtsutsuki, Juubi, Tsukuyomi Infinito, Rinne Tensei",
                     "rule": "Narrar no rank da ficha, nunca abaixo; todo jutsu tem cara, som, cheiro e temperatura (NSM §15)"},
    "elite_from": "A",
}

rules["magic"] = {
    "source": nsm("5 a 8, 12 a 16, 23 a 26", "rules/CHAKRA.md, NINJUTSU.md, DISCIPLINAS.md"),
    "disciplines": {"naturezas": ["katon", "futon", "raiton", "doton", "suiton"],
                    "formas": ["ninjutsu"], "genjutsu": ["genjutsu"], "cura": ["iryo"],
                    "outras": ["fuuinjutsu", "kuchiyose", "senjutsu", "sensoriamento"],
                    "kekkei_genkai": ["mokuton", "hyoton", "yoton", "ranton", "shakuton", "futton", "bakuton", "jiton",
                                      "enton", "jinton"]},
    "rarity": "chakra todo ser vivo tem; moldar é treino (NSM §5)",
    "mana_categories": {"source": nsm("6", "rules/CHAKRA.md") + " — a RESERVA, tabela v2.7",
                        "civil": 10, "baixa": 60, "media": 120, "alta": 300, "vasta": 900, "descomunal": 2500, "biju": 7000},
    "maturation_source": "a reserva sobe com idade, treino físico e linhagem (NSM §6): sem trava de maturação (o engine "
                         "não aplica o MANA_LOCKED aqui)",
    "control": {"source": nsm("6", "rules/CHAKRA.md") + " — o eixo duplo (T-041)",
                "multipliers": {"ruim": 3, "medio": 2, "bom": 1.5, "otimo": 1, "perfeito": 0.75},
                "rule": "CONTROLE sobe só com exercício de precisão; reserva alta e controle baixo é o Naruto genin; o custo "
                        "da tabela é o ideal, e o controle o multiplica",
                "ladder": ["grudar folha na testa", "escalar árvore sem as mãos", "andar sobre a água", "cascata",
                           "Palma Mística sobre peixe vivo", "concentração de força (Byakugō)"]},
    "depletion_bands": {"source": nsm("8", "rules/CHAKRA.md") + " (T-044)",
                        "bands": [{"below": 0.5, "name": "ofegante", "penalty": -1,
                                   "body": "respiração pesada, selos mais lentos"},
                                  {"below": 0.25, "name": "trêmulo", "penalty": -3,
                                   "body": "visão embaça, mãos tremem; jutsu A pede Vontade CD 13 para não falhar"},
                                  {"below": 0.10, "name": "de joelhos", "penalty": -6,
                                   "body": "de joelhos, chakra visível se esgarçando; só jutsu D ou abaixo"}],
                        "zero": {"penalty": 0, "body": "inconsciência; abaixo de zero é morte (CAN-02): chakra é energia vital"},
                        "rule": "nunca mostrado como barra: sempre narrado no corpo"},
    "recovery": {"source": nsm("8-2", "rules/CHAKRA.md") + " (T-045, revista: só neste universo)",
                 "full_sleep": 0.9, "light_rest": 0.15, "light_rest_minutes": 60, "in_combat": 0,
                 "rule": "duas operações DECLARADAS pelo jogador: curto (~1 h, 15 % da reserva máxima) e longo (uma noite, "
                         "90 %); em combate, 0; sem descanso declarado não há recuperação",
                 "multipliers": {"controle_perfeito": 1.25, "reserva_descomunal_ou_mais": 1.25, "uzumaki": 1.5,
                                 "ferido_grave": 0.5, "fome_frio_sem_dormir": 0.5, "reencarnado_ou_adaptado": 1.25,
                                 "patrono_ativo": 1.25, "patrono_presente": 1.5},
                 "ceiling": 1.75, "lock": "nenhum descanso curto vale mais que um longo",
                 "soldier_pill": "pílula de soldado: +50 % na hora, 3 dias de colapso depois; vicia"},
    "source_refill": {"source": nsm("8-5", "rules/CHAKRA.md") + " (T-046, já aqui)",
                      "per_exchange": {"nenhuma": 0, "regenerativa": 0.02, "biju_senjutsu": 0.05, "seis_caminhos": 0.10,
                                       "dadiva_de_patrono": 0.15},
                      "rule": "fonte é quanto da reserva máxima volta por troca em combate; o teto é a reserva; fora de combate "
                              "não muda nada; dádiva de patrono é escopo de personagem, nunca lei do mundo"},
    "stock": {"source": nsm("8-3", "rules/CHAKRA.md") + " (T-047)", "discipline": "fuuinjutsu", "daily_fraction": 0.05,
              "cap_by_rank": {"C": 0.5, "B": 1, "A": 2, "S": 4},
              "rule": "selo de acúmulo: fora da reserva, não decai; encher é lento e é cena (5 %/dia, e no dia não se recupera); "
                      "sacar é instantâneo; o selo é visível e quebrável; nenhum ponto nasce (o Byakugō da Tsunade)"},
    "transfer": {"source": nsm("8-4", "rules/CHAKRA.md") + " (T-048)", "max_fraction_per_scene": 0.25,
                 "fit": {"casa": 1.0, "nao_casa": 0.5, "moldado": 1.0},
                 "misfit_note": "encaixe que não casa: o excesso queima tenketsu (−2 em Controle até tratamento médico, CAN-01)",
                 "rule": "Chakra Transfer no Jutsu (C, exige contato); quem molda o chakra doado (Minato, Naruto) entrega 100 %; "
                         "a via Uzumaki (Karin) é mordida; dar a própria vida é kinjutsu (CAN-35)",
                 "absorb": "absorver de inimigo NÃO é regra geral: só com via na ficha (traço com mechanics.absorb_energy: Preta do "
                           "Rinnegan, técnica de absorção, artefato, bênção); se virasse padrão, a economia do chakra morria"},
    "overcharge": {"source": nsm("8", "rules/CHAKRA.md"), "steps": {"2": "+75 % de efeito", "3": "+150 %", "5": "um rank acima",
                                                                     "10": "feito lendário (entra no Livro Bingo)"}},
    "overcharge_price": {"source": nsm("8", "rules/CHAKRA.md") + " (T-049)",
                         "rule": "sobrecarga acima de ×3 queima tenketsu: −2 em Controle até tratamento médico; ×10 pode matar por si só; "
                                 "empilha com os Oito Portões e o Modo Sábio"},
    "seals": {"source": nsm("7", "rules/CHAKRA.md") + " (T-050)",
              "twelve": ["Rato", "Boi", "Tigre", "Lebre", "Dragão", "Serpente", "Cavalo", "Carneiro", "Macaco", "Galo", "Cão", "Javali"],
              "speed": {"completa": "o normal; interrompível (acertar durante os selos cancela e queima o chakra)",
                        "reduzida": "maestria real; destrave: marco médio",
                        "uma_mao": "elite absoluta; jutsu segurando arma ou pessoa; destrave: marco maior",
                        "sem_selo": "treinado à exaustão, dōjutsu ou técnica pessoal de Kage; marco maior + treino declarado"},
              "rule": "os selos são cena: a sequência se narra (mãos, som, o ar mudando), nunca 'ele conjura'"},
    "speaking": {"source": nsm("7 e 7-4", "rules/CHAKRA.md") + " (T-051)",
                 "name_bonus": 0.10, "rule": "declarar o nome anuncia a técnica (quem a reconhece ganha reação) e dá +10 % de "
                 "efeito; a técnica nomeada é gritada no nome original; sob FURTIVIDADE DECLARADA o anúncio é dispensado, sem "
                 "custo, e a dispensa aparece no menu",
                 "stealth_waiver": True},
    "false_seal": {"source": nsm("7", "rules/CHAKRA.md") + " (T-053)",
                   "rule": "selo inverso ou falso: começar sequência conhecida e trocar no último selo; INT contra a Percepção "
                           "do alvo (INT + sensoriamento); sucesso engana a reação dele"},
    "nature_wheel": {"source": nsm("12", "rules/NINJUTSU.md") + " (T-054, T-055); CAN-03",
                     "beats": {"katon": "futon", "futon": "raiton", "raiton": "doton", "doton": "suiton", "suiton": "katon"},
                     "advantage": "a natureza vantajosa anula a fraca de rank igual ou menor",
                     "higher_rank": "o rank maior atravessa a desvantagem",
                     "neutral": "sem vantagem de natureza: a escala decide (rules/ranks.json#scale_resolution)",
                     "same_nature": {"source": "DB3, Cem Folhas p. 236 (aprovado pelo jogador, 23/09/2026)",
                                     "equal": "chakra igual: as duas técnicas se anulam",
                                     "more": "quem pôs mais atravessa e o outro leva o dano dobrado"}},
    "affinity": {"source": nsm("12", "rules/NINJUTSU.md") + " (T-056); CAN-04",
                 "paper": {"queima": "katon", "corta": "futon", "amassa": "raiton", "esfarela": "doton", "umedece": "suiton"},
                 "inside": {"cost": 0.75, "ceiling": "A"}, "outside": {"cost": 1.25, "ceiling": "B", "learn": "anos por natureza"},
                 "rule": "uma natureza de nascença, revelada pelo papel de chakra; duas até jōnin é comum, três é notável, cinco é "
                         "Kakashi (Sharingan) ou Kage"},
    "environment": {"source": nsm("12-3", "rules/NINJUTSU.md") + " (T-057, revista: só neste universo)",
                    "rule": "o chakra cria o elemento: nenhuma natureza exige fonte no ambiente; o ambiente amplifica (custo −25 %, "
                            "efeito um degrau acima na descrição, CD de Controle −2) ou atrapalha (custo +25 %, nunca impede); os "
                            "elementos interagem com o cenário e o terreno fica mudado",
                    "favorable": 0.75, "hostile": 1.25},
    "form_change": {"source": nsm("13", "rules/NINJUTSU.md"),
                    "rule": "mudar a forma de um jutsu conhecido sem aprender outro: Controle CD 12–16 pela ousadia; o DM recompensa"},
    "collaborative": {"source": nsm("13", "rules/NINJUTSU.md") + " (T-059, revista: só neste universo)",
                      "rule": "dois shinobi combinam naturezas no mesmo alvo (Fūton + Katon = inferno de sucção); ação coordenada e "
                              "teste dos dois; sucesso = efeito de um rank acima do maior dos dois"},
    "bloodline": {"source": nsm("14", "rules/NINJUTSU.md") + " (T-060); CAN-09",
                  "kekkei_genkai": {"mokuton": ["doton", "suiton"], "hyoton": ["suiton", "futon"], "yoton": ["katon", "doton"],
                                    "ranton": ["raiton", "suiton"], "shakuton": ["katon", "futon"], "futton": ["katon", "suiton"],
                                    "bakuton": ["doton", "raiton"], "jiton": ["futon", "doton"], "enton": ["mangekyo"]},
                  "kekkei_tota": {"jinton": ["doton", "futon", "raiton"]},
                  "yin_yang": {"inton": "Yin: forma a partir do nada (genjutsu)", "yoton_yang": "Yang: vida e vigor (cura)",
                               "onmyoton": "os dois: cria existência; rank SS, só com justificativa de campanha"},
                  "rule": "técnica de linhagem não tem rank D–S: a força é de quem usa; a CD sai do eixo de quem usa e o custo da "
                          "escala do uso (a derivação do custo é do Diretor e ele pode vetar); onde o databook deu rank, vale o dele"},
    "above_rank": {"source": nsm("9 e 9-3", "rules/TESTES.md") + " (T-090, revista: só neste universo)",
                   "dc": {"D": 13, "C": 16, "B": 20, "A": 25, "S": 30, "SS": 35},
                   "rule": "tentar UM rank acima do domínio: CD pelo rank alvo; a falha aborta e custa o dobro; DOIS acima é "
                           "kinjutsu de fato (CD +5) e o DM avisa ANTES"},
    "fuinjutsu": {"source": nsm("23", "rules/DISCIPLINAS.md") + " (T-073); CAN-34",
                  "uses": ["armazenamento", "contenção (Besta com Cauda)", "barreira (kekkai)", "supressão (Gogyō Fūin)",
                           "explosivo (fuda)", "amaldiçoado (juinjutsu: a língua selada da Raiz)", "Hiraishin (espaço-tempo)"],
                  "improvised_dc": 18, "prepared": "automático com horas de preparo",
                  "rule": "exige INTELIGÊNCIA e tempo, não reserva; o rank do selo é o rank do que ele contém"},
    "healing_table": {"source": nsm("24", "rules/DISCIPLINAS.md") + " (T-075); CAN-25, DB2",
                      "applies_to": ["iryo"],
                      "E": "estancar sangramento, corte, veneno leve, diagnóstico",
                      "D": "Shōsen Jutsu (Palma Mística): tecido superficial, sutura, dor",
                      "C": "fratura, hemorragia interna, veneno grave, cirurgia de campo",
                      "B": "órgão danificado, reanimação de parada recente, Chakra no Mesu",
                      "A": "corpo destroçado, transplante, antídoto único (Tsunade-tier)",
                      "S": "Byakugō no In e Sōzō Saisei: refaz órgão e parte do corpo, encurta a própria vida",
                      "SS": "narrativo",
                      "never": ["devolver membro amputado", "devolver olho", "ressuscitar", "curar destruição celular (Rasenshuriken)",
                                "veneno de Sasori sem antídoto"],
                      "requires": "Controle ótimo ou perfeito + INT (anatomia); reserva é irrelevante",
                      "konoha_rules": ["médico-nin não luta na linha de frente", "não morre antes do último do esquadrão",
                                       "Sōzō Saisei proibido antes dos 50 anos"]},
    "senjutsu": {"source": nsm("25", "rules/DISCIPLINAS.md") + " (T-076); CAN-18 a CAN-20",
                 "schools": ["Myōboku (sapos)", "Ryūchidō (serpentes)", "Shikkotsu (lesmas)"],
                 "absorption": {"roll": "VONT + domínio senjutsu", "dc_rank": "S", "dc": 30, "two_below_dc": 35,
                                "failure": "petrificação parcial; falha crítica, permanente", "clone": "o clone que absorve passa a energia ao desfazer"},
                 "mode": "Modo Sábio: +4 nos físicos, +6 em Percepção, +1 rank efetivo nos jutsu; dura o que se acumulou",
                 "rule": "absorver energia natural exige imobilidade perfeita; aprender pede fonte (uma das três escolas ou o sangue); "
                         "nenhum outro clã ensina Modo Sábio; imobilidade não é senjutsu"},
    "summon_contract": {"source": nsm("26", "rules/DISCIPLINAS.md") + " (T-077, T-078); CAN-21 a CAN-23",
                        "disciplines": ["kuchiyose"],
                        "rule": "o invocado é NPC pleno: ficha de vínculo na primeira aparição relevante, chefe que negocia e pode "
                                "recusar, ferida grave volta ao território e lembra, golpe letal mata (o clã fica sabendo)",
                        "clan_anchors": ["território jogável", "chefe rank S", "elenco de 4+ com função", "dom do clã", "política interna"],
                        "roles": ["chefe", "peso", "faro", "correio", "ofício", "o velho"],
                        "cost": {"C": "correio ou filhote", "B": "especialista de função", "A": "parceiro de combate pleno",
                                 "S": "o chefe (negocia)"},
                        "doors": ["herança", "pergaminho", "ser levado (gyaku kuchiyose)", "ser escolhido (recompensa de mundo)"],
                        "clans_seen": ["sapos", "serpentes", "lesmas", "ninken", "macacos", "corvos", "falcões", "gatos", "doninha",
                                       "tartaruga", "coruja", "salamandra", "tubarão", "aranhas", "insetos", "as invocações de Pain"]},
    "kinjutsu": {"source": nsm("28", "rules/DISCIPLINAS.md") + " (T-081); CAN-35",
                 "list": {"Kage Bunshin": "divide o chakra; pode matar por esgotamento", "Edo Tensei": "amarra a alma num corpo sacrificado",
                          "Shiki Fūjin": "a alma do conjurador vai junto", "Izanagi / Izanami": "custa o olho",
                          "Sōzō Saisei / Byakugō": "encurta a vida", "Ura Renge e portões acima do 3º": "o corpo",
                          "Kishō Tensei (Chiyo)": "a sua vida pela dele", "Selo Amaldiçoado": "1 em 10 sobrevive",
                          "Jashin": "imortalidade por dor compartilhada"},
                 "rule": "proibido por CUSTO; a consequência política só com testemunha E decisão de facção com motivo e custo; o que "
                         "o cânone faz sem processo, o PC faz sem processo"},
    "transplant": {"source": nsm("28 e 30", "rules/DISCIPLINAS.md, LINHAGEM.md") + " (T-082); CAN-10",
                   "rule": "implante, transplante e enxerto são permitidos e funcionam com atrito: rejeição, exaustão, custo dobrado, a "
                           "vontade do doador; não faz de ninguém membro do clã"},
    "sensing": {"source": nsm("9-4", "rules/PROGRESSAO.md") + " (T-096)",
                "rule": "percepção = INT + domínio em sensoriamento (derivada, não atributo); sensoriamento é disciplina sem teto de "
                        "rank; esconder o próprio chakra rola NINJUTSU contra a Percepção de quem procura"},
}

rules["attributes"] = {
    "source": nsm("32 (v3.0) e 32-2", "rules/TESTES.md") + " (T-091)",
    "attributes": {"CHAKRA": {"name": "Chakra", "governs": "a POTÊNCIA que sai (não é reserva nem controle): jutsu que alcança, que prende, esconder"},
                   "INT": {"name": "Inteligência", "governs": "saber, tática, leitura de terreno, fūinjutsu, anatomia, marionete, Kagemane; percepção (+ sensoriamento)"},
                   "FOR": {"name": "Força", "governs": "golpe, carga, taijutsu de rank alto"},
                   "VEL": {"name": "Velocidade", "governs": "deslocamento, esquiva, iniciativa, taijutsu"},
                   "VONT": {"name": "Vontade", "governs": "resistir a genjutsu e Killing Intent, conjurar sob exaustão, tortura; nunca governa o que o PC quer"},
                   "CAR": {"name": "Carisma", "governs": "persuadir e intimidar (CARISMA × CARISMA de elite mortal para cima)"}},
    "modifier": {"source": nsm("32", "rules/TESTES.md") + ": d20 + o atributo + o domínio (sem conversão)",
                 "base": 0, "divisor": 1, "rounding": "floor", "formula": "valor (o atributo cru, escala 1–20)"},
    "scale_bands": [{"min": 1, "max": 5, "category": "civil, estudante de academia"},
                    {"min": 6, "max": 10, "category": "treinado de campo (genin e chūnin comuns)"},
                    {"min": 11, "max": 15, "category": "veterano de elite (jōnin comum; 15 é o topo do treino comum)"},
                    {"min": 16, "max": 20, "category": "elite absoluta; 20 é o teto humano"},
                    {"min": 21, "max": 25, "category": "sobre-humano (Hashirama, Madara, Gai no 8º Portão)"},
                    {"min": 26, "max": 30, "category": "monstro vivo (Ōtsutsuki, Bijū)"},
                    {"min": 31, "max": None, "category": "divindade encarnada"}],
    "databook_scale": "os números 1–5 do databook ×4 são o piso do canônico (world/PERSONAGENS-DATABOOK.md)",
    "derived": {"hp_max": {"formula": "10 + 2*mod(VIT do engine) + 2*marcos_fisicos", "source": "rpg_adaptation — " + PROV,
                           "provisional": True, "rank_floor": {"A": 160, "S": 300}},
                "ac": {"formula": "10 + VEL + bônus de estilo", "source": "rpg_adaptation — " + PROV, "provisional": True},
                "initiative": {"formula": "VEL + bônus de estilo", "source": nsm("32", "rules/TESTES.md")},
                "mana": "a RESERVA (magic.json#mana_categories) e o CONTROLE (stats.mana.control)",
                "carry_capacity_kg": {"per_point_of": "FOR", "kg_per_point": 7, "source": "rpg_adaptation (a do engine)"}},
}

rules["calendar"] = {
    "id": "calendario_shinobi", "name": "Calendário shinobi (anos contados da Parte I)",
    "source": "rpg_adaptation — o cânone conta por era (world/lore-cronologia.md); ano 0 = a Parte I começa (DB1: a geração com 12)",
    "year_zero": "ano 0: a Parte I começando (DB1)", "notation": "ano N", "seasons": ["primavera", "verao", "outono", "inverno"],
    "season_labels": {"primavera": "Primavera", "verao": "Verão", "outono": "Outono", "inverno": "Inverno"},
    "days_per_season": 90, "days_per_year": 360, "minutes_per_day": 1440,
    "day_periods": {"madrugada": [0, 5], "amanhecer": [5, 7], "alvorada": [5, 7], "manhã": [6, 12], "meio-dia": [11, 13],
                    "tarde": [12, 18], "entardecer": [17, 19], "pôr do sol": [17, 19], "noite": [18, 24], "meia-noite": [23, 24]},
    "day_periods_source": "rpg_adaptation (as horas do engine)",
    "absolute_day_formula": "year*360 + season_index*90 + (day-1)",
    "suggested_campaign_start": "a era da sessão zero (canon/history/entry_points.json)",
    "world_pace": {"source": "rpg_adaptation (o ritmo do engine)", "realista": {"divide": 1}, "instantaneo": {"divide": 1000}},
}
