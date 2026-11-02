# Cobertura dos arquivos do autor (`source/`) → módulos

> Os arquivos `MUSHOKU_TENSEI_*` são a **matéria-prima** do projeto: o
> conteúdo é transposto para módulos que o agente carrega sob demanda
> (`canon/`, `rules/`, `policies/`, `gm/`, `agents/`, skills). O jogo **não**
> lê `source/` em tempo de execução. Quando toda linha abaixo estiver ✅ e o
> autor aprovar, `source/` sai do projeto (fica no histórico do git) — e
> deste ponto em diante a autoridade do projeto passa a ser os módulos.
>
> ✅ transposto · 🟡 parcial (o que falta está dito)

## Sistema Mestre v7.8

| Seção | Onde vive agora | Estado |
|---|---|---|
| §1 Pilares e tom | `policies/gm_conduct.md` §0; `policies/content.md` | ✅ |
| §2 Mundo de Seis Faces e continentes | `canon/world/*`, `canon/invariants.json` | ✅ |
| §3 Raças | `canon/races/povos.json`, `rules/races.json` | ✅ |
| §4 Sete Potências, POSTO ≠ NÍVEL | `canon/characters/sete_potencias.json`, `canon/organizations/organizacoes.json#org_sete_potencias`, `rules/social.json#seven_powers`, `adaptation/table_choices.json` | ✅ |
| §4-A Deus Dragão | `canon/characters/sete_potencias.json#char_deus_dragao` | ✅ |
| §4-B Caminhos ao topo | `rules/progression.json#paths_to_top`, `canon/world/cosmologia.json#cosm_deuses_mortos` | ✅ |
| §5, §5-A Origens e pacote do Reencarnado | `rules/origins.json#origins`, `gm/character_creation.md` §3; engine (`BACKGROUND_REQUIRED`, `EARTH_KNOWLEDGE`, `TOO_MANY_REINCARNATED`) | ✅ |
| §6 Atributos, escala, impacto cotidiano, proibido puxar para trás, descrição física | `rules/attributes.json`, `policies/gm_conduct.md` §9, `policies/narration.md` | ✅ |
| §7 Bênçãos de nascença, maldições, Miko, olhos mágicos | `rules/origins.json#traits`, `canon/magic/sistema_magico.json` | ✅ |
| §8 Criação passo a passo | `gm/character_creation.md`, `rules/origins.json#character_creation_steps` | ✅ |
| §9–§12 Fases da vida, educação | `policies/gm_conduct.md` §10, `rules/progression.json#life_phases`, `rules/economy.json#items` | ✅ |
| §13 Time skip | `gm/time_and_world.md`, `rules/progression.json#time_skip`; engine (`BOND_IN_SKIP`, tick) | ✅ |
| §14–§18 Magia, ranks, cura, feitiços, conjuração, canto, mana, sobrecarga | `rules/magic.json`, `rules/ranks.json`; `engine cast` (`CAST_MISMATCH`, `MANA_LOCKED`) | ✅ |
| §19–§20 Escolas, Touki, técnicas | `rules/swordsmanship.json` | ✅ |
| §21–§23 Guilda, quests, labirintos | `rules/guild.json`; engine (`QUEST_RANK`) | ✅ |
| §24, §24-A Moedas, custo de vida, anti-inflação/anti-miséria, régua de escala | `rules/economy.json`, `rules/domain.json#population_floor`; engine (`price`, `QUEST_REWARD`, `PRICE_RANGE`, `PRICE_DRIFT`, `POPULATION_FLOOR`) | ✅ |
| §25–§27 Aquisições, negócios, formas de ganhar | `rules/economy.json#acquisitions_gold`, `#business`, `#income_sources` | ✅ |
| §28 Fama | `rules/social.json#fame`, `world/fame.json`; engine (rumores, `FAME_RANGE`) | ✅ |
| §29 Nobreza, soberania, escopo | `gm/governance.md`, `rules/social.json#nobility`; engine (`FACTION_SOVEREIGNTY`, `SCOPE_REQUIRED`) | ✅ |
| §30–§30-C Governo, ministros, inteligência, fazenda, PIB, governo vivo | `gm/governance.md`, `gm/domain.md`, `rules/domain.json`; `engine domain`; engine (`MINISTER_REF`, `SENTIMENT_RANGE`, `POLITICAL_DISCIPLINE`) | ✅ |
| §31 Religião, escravidão, duas faces | `policies/content.md`, `canon/culture/costumes.json`, `canon/organizations` | ✅ |
| §32 Romance, casamento, poligamia, família | `rules/social.json#bond_levels`, `#marriage_and_family`; engine (bond 0–5) | ✅ |
| §33 Tom adulto | `policies/content.md` (com a decisão do autor de 2026-10-03 sobre cenas íntimas entre adultos); engine (`CONTENT_POLICY`) | ✅ |
| §34–§35 Combate, CD, Justiça Absoluta, escala de impacto | `rules/combat.json`, `rules/checks.json`, `rules/ranks.json`, `gm/combat.md`; `engine check`; engine (`MONSTER_STATS`, `ROLL_REF`) | ✅ |
| §36 Progressão | `rules/progression.json`; engine (`PROMOTION_FEAT`: Santo+ sobe por feito; o tutor é bônus, `TUTOR_RANK`) | ✅ |
| §37 Viagem, ritmo de arco | `rules/travel.json`, `policies/gm_conduct.md` §7 | ✅ |
| §38, §38-A Guia do Mestre, mundo vivo/aberto, registros, anime, arco-mestre | `policies/gm_conduct.md`, `policies/npc_conduct.md`, `policies/narration.md`, `gm/governance.md`; engine (iniciativa, `FEW_THREADS`, rotação de elenco) | ✅ |
| §39 Erros 1–43 | `policies/erros_canonicos.md` | ✅ |
| §40 Referência rápida | derivada de `rules/` (não precisa de cópia) | ✅ |
| §41 Checklist | `gm/checklist.md` | ✅ |
| §42, §42-A Load e save | `gm/save_and_resume.md` (os blocos do save mapeados para arquivos), `memory/narration_dna.md` | ✅ |
| §43 Povos | `canon/races/povos.json` | ✅ |
| §44 Geografia viva | `canon/world/*` | ✅ |
| §45 Bestiário e faixas de fauna | `canon/creatures/bestiario.json`, `rules/fauna.json`; engine (`FAUNA_BAND`, `MONSTER_RANK`) | ✅ |
| XI-1 Contrato do Mundo Pleno | `policies/gm_conduct.md` §8, `rules/origins.json#mundo_pleno_dials` | ✅ |
| XI-2 Criação Express | `gm/character_creation.md`, skill `rpg-start-campaign` | ✅ |
| XI-3 Deus Exterior | `gm/patron.md`, `rules/origins.json#patron`, `canon/world/cosmologia.json#cosm_deus_exterior`; engine (`PATRON_INCOMPLETE`, `PATRON_SILENT`, `PATRON_STINGY`), skill `rpg-patron` | ✅ |
| XI-4 Bênçãos de origem | `rules/origins.json#traits.origin_blessings`; engine (`UNUSED_TRAIT`) | ✅ |
| XI-5, XI-5-A Herança, personagem existente | `rules/origins.json#origins.heritage`, `#existing_character_paths`; engine (`HERITAGE_SCHEMA`) | ✅ |
| XI-6 Raças expandidas | `canon/races/povos.json`, `rules/races.json` | ✅ |
| XI-7 Tensão, M1–M18 | `policies/gm_conduct.md` §8, `policies/erros_canonicos.md` | ✅ |

## Lores

| Arquivo | Onde vive agora | Estado |
|---|---|---|
| `LORE_CRONOLOGIA` | `canon/history/eras.json`, `canon/timeline/calendario.json`, `canon/characters/historicos.json`, `adaptation/obra_original.json` | ✅ |
| `LORE_GEOGRAFIA` | `canon/world/*`, `rules/travel.json` | ✅ |
| `LORE_CULTURA` | `canon/culture/costumes.json`, `canon/organizations/organizacoes.json`, `canon/items/relevantes.json` | ✅ |
| `LORE_ORGANIZACOES` | `canon/organizations/organizacoes.json` (estrutura, agenda de era, reação à anomalia) | ✅ |
| `LORE_NPCS_MUNDO` | `canon/characters/*`, `adaptation/table_choices.json` (régua de uso) | ✅ |

## Para retirar `source/`

1. O autor revisa este mapa e os módulos.
2. Trocar as siglas de fonte (`SM §N`, `L-…`) por "projeto" no manifesto
   apenas se desejado — elas continuam úteis como referência histórica.
3. `git rm -r universes/mushoku_tensei/source` num commit de
   desenvolvimento próprio. O engine e os testes não dependem de `source/`
   (os dois testes que conferem o texto original pulam quando a pasta não
   existe).
