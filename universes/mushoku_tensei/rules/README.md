# Regras de Mushoku Tensei — dados mecânicos (JSON)

Números e procedimentos extraídos do Sistema Mestre v7.8 (`../source/`).
Estes JSON são a **fonte única** dos números: o engine Python
(`engine/`) os lê e não tem cópia própria das tabelas. O papel **Rules**
(`agents/rules.md`) consulta estes arquivos, de preferência pelo comando
`python3 -m engine check`.

## Convenção de fonte

Cada bloco declara de onde veio:

- `"source": "SM §34"` — número ou regra presente no Sistema Mestre.
- `"source": "rpg_adaptation"` — lacuna preenchida pelo projeto (ver
  `docs/system_audit.md` §5), sempre com `note` explicando o porquê.
- `"source": "rpg_interpretation"` — leitura de uma regra ambígua (ex.:
  maturação aos 12 anos onde o SM diz "~10–12").

Nada aqui é afirmação sobre o cânone da obra: são as regras **do RPG**.

## Arquivos

| Arquivo | Conteúdo |
|---|---|
| `attributes.json` | 6 atributos, modificador, geração, derivadas, escala, carga |
| `checks.json` | teste d20, graus de sucesso, CD de ameaça e social, testes de morte |
| `ranks.json` | escada de 7 ranks, bônus, dano de feitiço, custo de mana, escalas, resolução por escala |
| `magic.json` | mana, maturação, sobrecarga, encantamento/silenciosa/canto, cura, feitiços |
| `combat.json` | iniciativa, ações, ataques, dano de arma e de monstro, condições, morte, pressão, barreira, duelo, moral |
| `swordsmanship.json` | escolas de espada, Touki, técnicas nomeadas |
| `progression.json` | treino, marcos, tutor, tempos de rank, time skip |
| `origins.json` | nativo/reencarnado, diais do Mundo Pleno, bênçãos, maldições, olhos mágicos, criação |
| `races.json` | bônus raciais, longevidade, idade e aparência para a política de conteúdo |
| `economy.json` | moedas, câmbio, custo de vida, preços, aquisições, negócios, anti-inflação/anti-miséria |
| `guild.json` | ranks F–S, quests, promoção, labirintos |
| `fauna.json` | faixas de fauna por região, ecologia, caça |
| `social.json` | vínculos, fama e rumor, nobreza, Sete Potências |
| `seeds.json` | sementes de atividade fora de combate (análise, fabricação, ensino, encomenda, feira): o `turn new` mostra 🌱 quando a fala toca o assunto |
| `travel.json` | tempos de viagem, dial de deslocamento do PC, rotas |
| `calendar.json` | calendário K, estações, cálculo do dia absoluto |
| `domain.json` | régua de população, governo, PIB de domínio, aprovação/devoção |
| `languages.json` | línguas (seção 2-A reconstruída) |

## Como o agente aplica uma regra

1. Identifique a ação (ex.: ataque com espada) e abra o arquivo relevante.
2. Com Python: `python3 -m engine check <campanha> --actor <id> --attr AGI
   --rank-of espada --dc mundo:C` (ou `vs:<quem>` se alguém resiste). O engine lê atributo e rank **da ficha**,
   a CD **da tabela**, rola e imprime a procedência. Sem Python: monte a
   fórmula com os números da ficha e role com `tools/roll` (AGENTS.md §8).
3. **A CD vem da natureza do alvo ou da ameaça, nunca do PC** (`checks.json`).
4. Verifique a **resolução por escala** (`ranks.json`): com 2+ ranks de
   diferença, não há rolagem — sucesso automático narrado.
5. Converta o resultado em `state_changes` no registro do turno.
