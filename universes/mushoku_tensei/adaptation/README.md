# Adaptação do RPG — Mushoku Tensei

O que esta linha de campanha **muda** em relação ao cânone, e o que o RPG
**cria** porque o cânone não tem. Nada aqui é apresentado como cânone.

| Arquivo | Conteúdo | Nível |
|---|---|---|
| `divergences.json` | divergências declaradas (ex.: Hitogami removido), cada uma apontando o registro canônico que sobrepõe | `rpg_created` |
| `table_choices.json` | escolhas de mesa: ocupantes de postos em K440–470, vagas sem nome | `rpg_interpretation` / `rpg_created` |
| `rpg_content/deus_exterior.json` | o Deus Exterior (patrono do Reencarnado), criado pelo SM XI-3 | `rpg_created` |
| `rpg_content/racas_expandidas.json` | goblins, hobgoblins, ogros, kijin, daemons (SM XI-6) | `rpg_created` |
| `presets/mundo_pleno_v7.json` | o pacote que uma campanha nova aplica: divergências ativas, ano inicial, diais padrão | — |

## Como uma campanha usa isto

1. `python3 -m engine new <id> --preset mundo_pleno_v7` copia
   `campaigns/_template/` e registra no `campaign.json` o preset e as
   divergências ativas.
2. Durante o jogo, o GM consulta o cânone (`canon/`) e **depois** a
   divergência que o sobrepõe (campo `adaptation` do registro canônico).
3. Divergências **novas**, nascidas do jogo (o PC matou alguém, mudou a
   história), não vêm para cá: ficam no estado da campanha. Esta pasta só
   muda em modo de desenvolvimento.
