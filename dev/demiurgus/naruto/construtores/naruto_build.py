"""Monta universes/naruto (manifesto + rules/*.json). Uso: python naruto_build.py <worktree>."""
import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
ns = {"__name__": "naruto_rules"}
sys.argv = [sys.argv[0], sys.argv[1]]
exec((HERE / "naruto_rules.py").read_text(encoding="utf-8"), ns)
exec((HERE / "naruto_rules2.py").read_text(encoding="utf-8"), ns)
rules, ROOT = ns["rules"], ns["ROOT"]

manifest = {
    "id": "naruto",
    "name": "Naruto — o mundo shinobi",
    "module_version": 1,
    "system": "Naruto Sistema Mestre do autor (v2.4–v3.2), transposto pelo Demiurgus (source/)",
    "language": "pt-BR",
    "attributes": ["CHAKRA", "INT", "FOR", "VEL", "VONT", "CAR"],
    "attribute_aliases": {"AGI": "VEL", "VIT": "FOR", "CON": "CHAKRA", "PER": "INT", "VONTADE": "VONT", "CARISMA": "CAR",
                          "FORCA": "FOR", "VELOCIDADE": "VEL", "INTELIGENCIA": "INT"},
    "attribute_aliases_note": "o papel do engine → o atributo do Naruto (Demiurgus T-034); VIT → FOR é provisório: o Naruto RPG cortou "
                              "a resistência e não tinha PV (o autor decide)",
    "resource": {"label": "chakra", "axes": ["reserva", "controle"]},
    "ranks": ["E", "D", "C", "B", "A", "S", "SS"],
    "guild_ranks": ["D", "C", "B", "A", "S"],
    "max_reincarnated_per_campaign": 1,
    "turn_size_cap": {"default": 16000, "creation": 32000, "source": "rpg_adaptation (o teto do engine)"},
    "rules_dir": "rules",
    "policies": {},
    "policies_note": "sem policies/*.md: o que é do Naruto (grito, conteúdo, conduta da física) mora nos JSON, lido sob demanda pelo 📇; "
                     "a conduta e o conteúdo de toda mesa são o AGENTS.md §13",
    "canon_dir": "canon",
    "adaptation_dir": "adaptation",
    "templates_dir": "templates",
    "presets": {},
    "authority": "Hierarquia de fontes: 1) project = os arquivos do autor em source/ (o Naruto RPG; vencem sempre); 2) obra = a obra "
                 "original e os databooks (DB1–DB4, FB1), que só somam onde o projeto não fala; 3) rpg_interpretation = lacuna "
                 "preenchida, adaptada à física do mundo. O engine daqui vence: o que de lá contradiz o engine saiu (triagem.json).",
    "source_siglas": {
        "project": ["NSM", "N-CAN", "N-CRON", "N-GEO", "N-CULT", "N-ORG", "N-NPC", "N-GOV", "N-ORDEM", "N-MV", "DB1", "DB2", "DB3", "DB4", "FB1", "FB2"],
        "obra": ["DB1", "DB2", "DB3", "DB4", "FB1", "OBRA"],
        "rpg_interpretation": ["NSM", "N-CAN", "N-CRON", "N-GEO", "N-CULT", "N-ORG", "N-NPC", "N-GOV", "DB1", "DB2", "DB3", "DB4",
                               "FB1", "OBRA", "RPG", "REIGN", "PF2e", "D&D"]},
    "source_documents": ["source/SISTEMA.md", "source/core/INVARIANTES.md", "source/rules/", "source/dm/", "source/world/"],
}

index = {
    "source": "rpg_adaptation (Demiurgus leva C): o índice de situações do Naruto; soma com o da base (o universo primeiro)",
    "note": "as palavras do Mestre numa cena → onde está a regra; só ponteiro",
    "situations": [
        {"when": "custo de jutsu, chakra, reserva, controle, quanto gasta", "see": ["rules/ranks.json#mana_cost", "rules/magic.json#control", "rules/magic.json#mana_categories"]},
        {"when": "exaustão de chakra, cansado, de joelhos, chakra acabando", "see": ["rules/magic.json#depletion_bands"]},
        {"when": "descanso, recuperar chakra, dormir, pílula de soldado", "see": ["rules/magic.json#recovery"]},
        {"when": "estoque de chakra, selo de acúmulo, Byakugō", "see": ["rules/magic.json#stock"]},
        {"when": "transferir chakra, doar chakra, absorver chakra", "see": ["rules/magic.json#transfer"]},
        {"when": "selos de mão, velocidade de conjuração, sem selo, uma mão", "see": ["rules/magic.json#seals"]},
        {"when": "nome do jutsu, gritar o nome, furtividade, anunciar a técnica", "see": ["rules/magic.json#speaking", "rules/narration.json#shout"]},
        {"when": "natureza, katon, suiton, raiton, doton, futon, vantagem elemental, choque de jutsu", "see": ["rules/magic.json#nature_wheel", "rules/magic.json#affinity"]},
        {"when": "elemento sem fonte, ambiente, terreno, água por perto", "see": ["rules/magic.json#environment"]},
        {"when": "kekkei genkai, mokuton, linhagem, técnica de sangue", "see": ["rules/magic.json#bloodline"]},
        {"when": "um rank acima, técnica acima do domínio", "see": ["rules/magic.json#above_rank"]},
        {"when": "genjutsu, ilusão, quebrar genjutsu, kai", "see": ["rules/checks.json#contests.genjutsu", "rules/checks.json#passive_resistance"]},
        {"when": "oito portões, hachimon, abrir portão", "see": ["rules/combat.json#body_price.powers.hachimon"]},
        {"when": "taijutsu, punho gentil, punho forte, estilo", "see": ["rules/swordsmanship.json#schools", "rules/combat.json#taijutsu_without_chakra"]},
        {"when": "fūinjutsu, selo, barreira, selamento", "see": ["rules/magic.json#fuinjutsu"]},
        {"when": "ninjutsu médico, cura, iryō, membro perdido, ressuscitar", "see": ["rules/magic.json#healing_table"]},
        {"when": "senjutsu, modo sábio, energia natural, petrificar", "see": ["rules/magic.json#senjutsu"]},
        {"when": "invocação, kuchiyose, contrato, sapo, chefe da invocação", "see": ["rules/magic.json#summon_contract"]},
        {"when": "kinjutsu, técnica proibida, Edo Tensei", "see": ["rules/magic.json#kinjutsu"]},
        {"when": "transplante, implante, olho transplantado", "see": ["rules/magic.json#transplant"]},
        {"when": "sentir chakra, sensor, esconder chakra, percepção", "see": ["rules/checks.json#contests.sensing", "rules/magic.json#sensing"]},
        {"when": "jinchūriki, besta com cauda, bijū, manto", "see": ["rules/origins.json#jinchuriki", "rules/origins.json#sealed_power"]},
        {"when": "sharingan, mangekyō, byakugan, rinnegan, dōjutsu", "see": ["rules/origins.json#dojutsu"]},
        {"when": "clã, hiden, técnica de família", "see": ["rules/origins.json#clan"]},
        {"when": "missão, rank de missão, pagamento, ryō, designação", "see": ["rules/guild.json#meaning", "rules/economy.json#quest_rewards"]},
        {"when": "CD, dificuldade, oponente, escada de oponente", "see": ["rules/checks.json#difficulty", "rules/checks.json#threat_dc"]},
        {"when": "treino, marco, subir domínio, tutor, criar jutsu", "see": ["rules/progression.json#tutor", "rules/progression.json#technique_creation"]},
        {"when": "fama, alcunha, Livro Bingo", "see": ["rules/social.json#fame"]},
        {"when": "idade, menor, romance, geração jovem", "see": ["rules/races.json#content_minors"]},
    ],
}

out = ROOT / "rules"
out.mkdir(parents=True, exist_ok=True)
(ROOT / "universe.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
for name, body in {**rules, "index": index}.items():
    (out / f"{name}.json").write_text(json.dumps(body, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
print("arquivos", len(rules) + 2)
