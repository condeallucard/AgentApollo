"""Leva 111: a regra que só o GM aplica tem caminho de descoberta? Paráfrase → `engine rules <frase>` (lookup.search).

Acerto = o ponteiro esperado num 📇 do índice ou nos 3 primeiros 🔎. O conjunto A foi escrito antes das entradas novas
do rules/index.json e serviu para desenvolvê-las; o B, escrito junto com o A, só foi lido no fim (controle).

    python3 dev/playtest/leva111/replay.py [A|B]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3]))
from engine.lookup import search  # noqa: E402

A = [("o PC voa durante a luta", "combat.json#flight"), ("dois exércitos se enfrentam no campo", "combat.json#mass_battle"),
     ("o mago inimigo tenta anular meu feitiço no ar", "combat.json#counterspell"),
     ("o que pode de fato ameaçar o PC no topo", "combat.json#legitimate_threats_to_top_pc"),
     ("derrubar sem matar o guarda", "combat.json#nonlethal"),
     ("golpe no mago enquanto ele canta o encantamento", "combat.json#interrupt_caster"),
     ("a mana do santo esmaga quem está perto", "combat.json#mana_pressure"),
     ("duelo entre dois espadachins de elite", "combat.json#elite_duel"),
     ("até onde alcança o feitiço de um santo", "combat.json#range_by_rank"),
     ("escudo de barreira absorve o dano", "combat.json#barrier"), ("ficou sem mana nenhuma", "magic.json#depletion"),
     ("círculo mágico, pergaminho, armadilha rúnica", "magic.json#circles"),
     ("lista de feitiços de fogo por rank", "magic.json#spells"),
     ("usar física da Terra para calibrar a magia", "magic.json#applied_physics"),
     ("sobrecarregar o feitiço com mais mana", "magic.json#overcharge"),
     ("ouro e dinheiro como prêmio do feito", "rewards.json#not_reward"),
     ("esse prêmio conta como recompensa de verdade?", "rewards.json#tests"),
     ("nível de vínculo com a NPC", "social.json#bond_levels"), ("dois NPCs disputam a mesma coisa", "social.json#npc_contest"),
     ("ministro da fazenda, banco, papel-moeda", "domain.json#fazenda"), ("dívida pública do reino", "domain.json#debt"),
     ("nomear um ministro", "domain.json#ministers"), ("calabouço, labirinto, guardião da camada", "guild.json#labyrinths"),
     ("montar o grupo de aventureiros, formação", "guild.json#party"),
     ("reclassificar o rank da quest", "guild.json#reclassification"),
     ("falar a língua dos elfos ou do deus-fera", "languages.json#racial"), ("o camponês sabe ler?", "languages.json#literacy"),
     ("quantos dias para subir de rank na espada", "progression.json#training_days"),
     ("caminho até virar Deus da Espada", "progression.json#paths_to_top"),
     ("preconceito contra demônios em Milis", "races.json#discrimination"),
     ("o povo daqui conhece pólvora? nível de tecnologia", "origins.json#world_knowledge_level"),
     ("criar minha própria escola de espada", "swordsmanship.json#own_school"),
     ("teleporte por círculo antigo", "travel.json#teleport"),
     ("erguer uma muralha de terra com magia, obra", "ranks.json#work_scale"),
     ("multidão vem ver o evento", "domain.json#crowd_rule"),
     ("câmbio de moeda entre continentes", "economy.json#exchange_between_continents"),
     ("quanto vale uma moeda de ouro na vida comum", "economy.json#purchasing_power_anchor"),
     ("trilha sonora da cena, música", "narration.json#soundtrack"), ("caçar monstro e vender as partes", "fauna.json#hunting"),
     ("monstro acima da faixa da região", "fauna.json#rules"), ("lei própria da mesa no domínio", "laws.json#campaign_override"),
     ("outras curas: veneno, doença", "magic.json#other_healing"), ("grimório memoriza feitiço que vê", "origins.json#grimoire"),
     ("chuva na grande floresta, estação da região", "calendar.json#regional_seasons"),
     ("Espada-Rei como CD de pessoa", "checks.json#people_rule"), ("a CD sobe porque o PC é forte?", "checks.json#invariants"),
     ("voar em combate", "combat.json#flight"), ("batalha de exércitos", "combat.json#mass_battle"),
     ("contrafeitiço anular magia", "combat.json#counterspell"),
     ("ameaça legítima ao PC do topo", "combat.json#legitimate_threats_to_top_pc")]  # as 4 do recado do DEV DO MESTRE
B = [("Dante sai voando e ataca de cima", "combat.json#flight"), ("a guerra entre os reinos, batalha campal", "combat.json#mass_battle"),
     ("corto o feitiço dele antes de chegar", "combat.json#counterspell"),
     ("quem consegue machucar um PC desse nível", "combat.json#legitimate_threats_to_top_pc"),
     ("quero só desacordar ele", "combat.json#nonlethal"), ("ele perdeu toda a mana", "magic.json#depletion"),
     ("posso dar dinheiro como prêmio pelo feito?", "rewards.json#not_reward"),
     ("aquela aura de mana pesada sufoca os soldados", "combat.json#mana_pressure"), ("entrar na masmorra", "guild.json#labyrinths"),
     ("pergaminho de feitiço de uso único", "magic.json#circles"), ("o escudo mágico aguenta quanto", "combat.json#barrier"),
     ("a moça entende a língua dos demônios?", "languages.json#racial"), ("abrir um dojo meu", "swordsmanship.json#own_school"),
     ("banco central do reino e empréstimo", "domain.json#fazenda"),
     ("rivalidade entre dois NPCs pela mesma mulher", "social.json#npc_contest"),
     ("atacar o conjurador no meio do canto", "combat.json#interrupt_caster"),
     ("mais mana para a bola de fogo ficar maior", "magic.json#overcharge"),
     ("quanto tempo de treino até santo", "progression.json#training_days"),
     ("eles têm ciência, sabem de química?", "origins.json#world_knowledge_level"),
     ("multidão na praça para ver o duelo", "domain.json#crowd_rule")]


def hit(query: str, want: str) -> str | None:
    res = search(query)
    for e in res["index"]:
        if any(p.startswith(f"rules/{want}") for p in e.get("see", [])):
            return "📇"
    return "🔎" if any(b["pointer"].startswith(f"universes/mushoku_tensei/rules/{want}") or
                       b["pointer"].startswith(f"rules/{want}") for b in res["blocks"][:3]) else None


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    cases = {"A": A, "B": B}[(sys.argv[1:] or ["A"])[0]]
    got = [(q, w, hit(q, w)) for q, w in cases]
    for q, w, h in got:
        print(f"{h or '✗ '} {q} → {w}")
    print(f"\n{sum(1 for *_, h in got if h)} de {len(got)} (📇 {sum(1 for *_, h in got if h == '📇')})")
