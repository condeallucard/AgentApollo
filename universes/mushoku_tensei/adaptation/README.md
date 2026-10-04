# adaptation/ — obra original × este mundo, e escolhas de mesa

O mundo deste RPG é o do **projeto** (`../source/`, camada 1), registrado em
`../canon/`. Esta pasta NÃO muda o mundo: ela guarda o que ajuda o Mestre a
não errar a camada.

| Arquivo | Para quê |
|---|---|
| `obra_original.json` | Onde a obra original difere deste mundo (Hitogami não existe; Deus Dragão sem nome nem missão; ordem da pedra do SM §4; Fittoa de pé; mais povos; Deus Exterior). **Não são opções**: o projeto vale sempre. Cada nota tem `blocked_patterns`, que o `canon lint` recusa no cânone. |
| `table_choices.json` | Escolhas de mesa que o próprio projeto prevê (L-NPC): ocupantes sugeridos dos postos em K440–470, vagas sem nome. A campanha mantém, renomeia ou substitui e registra no seu estado. |
| `presets/` | Ponto de partida de campanha nova (data inicial, diais padrão do PC). O mundo não tem diais (SM XI-1). |

## Hierarquia de fontes

1. **Projeto** (`project`): os arquivos `MUSHOKU_TENSEI_*`. Vencem sempre.
2. **Obra** (`obra`): pode somar onde o projeto não fala, sem contradizê-lo,
   marcada com a fonte (`OBRA (wiki)`, `FW-…`).
3. **Outros RPGs / sistema** (`rpg_interpretation`): lacunas, adaptadas à
   física do mundo (SM §39 erro 20: nada de painel de status, Voz do Mundo,
   skills de outro cenário).

Conteúdo **novo criado em jogo** (o PC matou alguém, fundou uma casa) não vem
para cá: fica no estado da campanha. Regra ou fato novo do mundo entra no
projeto por decisão do autor.
