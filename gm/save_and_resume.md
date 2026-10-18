# Salvar, retomar e recuperar

## O estado está sempre em disco

Cada `apply` grava atomicamente. Não existe "jogo não salvo" além do turno
em andamento. Por isso:

- **`/salvar`** = `python3 -m engine validate <c>` + commit git **de
  campanha**, separado de commits de desenvolvimento:
  `git add -A campaigns/<c> $(git ls-files --deleted -- RETOMAR.md) && git commit -m "campanha <c>: …"`
  (o `$(…)` leva a remoção do cursor antigo da raiz).
  Disco não é git: sem esse commit, o app mostra as mudanças como
  pendentes. O `/sair` faz o mesmo commit depois do `session close`.
- O GM **não oferece** salvar por iniciativa própria (quebra a imersão;
  narutorpg 48).

## Sessões

- Sessão é declaração do jogador ("nova sessão" / `/sair`), nunca
  inferência. Chat novo ≠ sessão nova.
- Abrir: `python3 -m engine session open <c>`.
- **`/sair`**:
  1. reflexões de NPC (`gm/memory.md`) e, no mesmo turno, a revisão de
     vínculo e fama da sessão (`python3 -m engine session review <c>`; SM
     §32, §28);
  2. escreva `memory/sessions/S<n>.md` (seções obrigatórias);
  3. `python3 -m engine session close <c> --next "<próximo passo>"` →
     grava `campaigns/<c>/RETOMAR.md` (modo JOGO, campanha, próximo passo):
     um cursor por mesa, e o `/sair` de uma não mexe no de outra.

## Retomar (`/continuar`, ou conversa nova)

1. `python3 -m engine retomar` lista os cursores (diz o modo). Um só → ele;
   vários → pergunte qual mesa, se o jogador não a disse.
2. `python3 -m engine recap <c>` e `validate <c>`.
3. Mostre ao jogador **um bloco curto** do que foi recuperado: onde, quando,
   estado do PC, pendências e fios (SM §42).
4. Se há **menu em aberto**: um parágrafo de "anteriormente" + o **mesmo**
   menu (mesmos números, mesmas opções). Não re-narre a cena.
5. Senão, continue de onde parou.

## Recuperação

| Situação | O que fazer |
|---|---|
| `validate` vermelho | corrigir antes de narrar (turno `meta.fix`, `by: gm`) |
| turno `proposed` sobrando | aplicar (se completo e ainda válido) ou `turn discard` |
| `STALE_REVISION` | `turn discard` + `turn new` (outro turno foi aplicado antes) |
| `PERMISSION` | papel escrevendo fora do contrato: troque o `by` ou o canal (conhecimento vai em `knowledge_changes`) |
| `ROLL_UNVERIFIED` | rolagem "engine" sem log: role pelo engine com `--turn` |
| JSON corrompido, `TURN_TAMPERED` | `git checkout` do arquivo; sem original, `turn reseal` com /retcon; nunca "reescrever de memória" |
| jogador quer desfazer | `/retcon`: só com aprovação explícita, como evento compensatório (`type: retcon`), nunca apagando eventos; conhecimento que não deveria existir sai por `knowledge_changes: [{"holder", "retract": "K…", "reason": "retcon:<motivo>"}]` |

## Os blocos do save (SM §42-A) — onde cada um mora

O save do SM era um arquivo único; aqui é a pasta da campanha, e cada bloco
tem endereço. Nenhum bloco pode faltar; o que não existe registra-se vazio.

| Bloco do SM §42-A | Onde está |
|---|---|
| ⚙️ CONFIG (origem, antecedente, poder, deslocamento, patrono com diais, dádivas com contornos, bênçãos, heranças com estágios, ritmo, dificuldade, registro) | `campaign.json#config` (o `recap` mostra) |
| 📜 Regras de mesa ativas com escopo | `world/table_rules.json` |
| 🧍 Ficha | `entities/characters/<pc>.json` |
| 💰 Finanças e patrimônio | `money`, `inventory` do PC; negócios e propriedades em `world/` ou na ficha; preço nunca fixado = "a fixar no primeiro uso" |
| 🏛️ Governança | `world/domains/<id>.json` ("não iniciado" = pasta vazia) |
| 💞 Vínculos com ficha cheia | `relationships/<npc>.json` (nível, quer, ferida, última cena) + `profile` do NPC |
| 🗣️ Vozes dos NPCs | `profile.voice` de cada NPC |
| 🎬 DNA da narração | `memory/narration_dna.md` (com 2–3 trechos reais) |
| 🤫 Mapa do segredo | `knowledge/` — `python3 -m engine who-knows <c> <pc>` |
| 📢 Fama por região + epítetos | `world/fame.json` |
| 🌍 Mapa político + ocupantes escolhidos | `world/political_map.json` |
| 🧵 Fios vivos com relógios | `threads.json` + relógios das facções |
| 🤝 Promessas e pendências com prazos | `memory/persistent.json` (kind promise/debt) + `quests/` |
| 📆 Data, idade, estação | `world/clock.json` |
| 📍 Onde parou + último menu | `scene.json` (`pending_menu`) |

**Calibração de estilo (SM §42-A, 7.6):** numa conversa nova, antes da
primeira narração, leia `memory/narration_dna.md` e as últimas linhas de
`turns/` (campo `narrative`) para absorver COMO esta campanha é narrada.
Abrir a retomada em estilo diferente é violação de load.

## Depois de atualizar o engine

Regra nova pode reprovar estado antigo (ex.: PV que não bate com a fórmula
do SM §6). Ao retomar uma campanha depois de atualizar o projeto, rode
`python3 -m engine validate <c>` antes do primeiro turno. Se houver erro,
nada se edita à mão: um turno `meta.retcon` (`relevant: false`, sem
`player_input`, operações com `reason: retcon:<motivo>`) corrige a ficha,
fica no ledger e preserva o menu em aberto. Conte ao jogador em uma linha
(`/ooc`) o que mudou e por quê.
