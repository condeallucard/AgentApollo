# Recado nº 11 (liberado pelo autor, 2026-11-02) — o checkpoint de chat e a consulta que acaba em decisão

> Responde ao [Design] da `dante_silbern` no T000046. O autor, no chat do Mestre: "o Mestre tá
> deixando a conversa avançar sem sugerir fechar e abrir um outro chat, porque aqui não tem clear.
> E sem commitar a sessão"; e "o Mestre deveria ter resolvido a venda, se eles aceitam então
> deveria ter vendido. Acho que não fui explícito. Pode vender se todo mundo concordou."
> O [DEV] do mesmo dia (`QUEST_SCALE` sem os dados dos aliados) é do DEV e não entra aqui.

## Medida

**Checkpoint de chat:**

- Cursores da dante: T000003 → T000026 → T000046. São 23 e 20 turnos de jogo no mesmo chat, sem
  cursor nem commit no meio. O autor reclamou no 20º.
- **A regra manda o contrário do que o autor quer.** `gm/save_and_resume.md`: "O GM **não
  oferece** salvar por iniciativa própria". O Mestre a citou para explicar o silêncio.
- **O aviso que existe não cobre isso.** O `⏳ sessão longa` (`engine/memory.py`,
  `session_long_line`) conta os turnos da *sessão*, com teto de 50. Uma sessão atravessa vários
  chats ("chat novo ≠ sessão nova"), e a dante está na S0001 com 46 turnos: o aviso nunca disparou.
- **O agente não lê o próprio contexto.** Contar turnos desde o último cursor serve a qualquer
  host. O que a mesa gravou no DNA ("tamanho e complexidade da conversa") depende do julgamento de
  cada agente, e por isso não entra na regra geral.
- Com teto 15, o aviso dispararia 2 vezes em 46 turnos: no T000019 e no T000042. O T000042 é luta,
  e por isso o salvar fica para o primeiro menu fora de luta, que aqui é o T000043. Os dois disparos
  caem nos dois chats que passaram do ponto. Não há falso positivo, porque a dante não teve chat
  curto.

**A venda (T000044–T000046):**

- T000044: o menu oferece "aceitar os 18.500" (1) e "levar a oferta para conversar" (5). O jogador
  escolhe conversar.
- T000045: o Gerard diz "Eu venderia". O Pernida só quer "ver o trabalho depois", o que não é
  recusa. Ninguém se opõe, e mesmo assim a narração fecha com "a conversa termina sem fechar a
  venda". O ⚙️ diz "ainda pendente", e o menu seguinte **nem traz mais a venda**.
- T000046: o jogador precisa pedir de novo, por texto livre.
- **Causa:** nenhuma regra diz o que uma consulta pedida produz. O GM tratou "conversar sobre a
  oferta" como fim em si mesmo. O §7 do `gm_conduct.md` só diz onde o turno composto para.
- **Por que isso não fere a agência:** o jogador entregou a decisão ao grupo, e o autor o confirma.
  Se o grupo se divide, a decisão volta ao PC e o turno para ali.
- **Recusado (a mesa sugeriu):** "executar decisões autorizadas em turno composto até a próxima
  decisão real" é largo demais. Abre a porta para o GM agir pelo PC sem consulta nenhuma. O que
  entra é só o caso medido: a consulta pedida termina em decisão.

## Trocas (texto pronto, saldo −16 bytes)

### 1. `universes/mushoku_tensei/policies/gm_conduct.md` §7 (+16)

Atual:
```
- **Turno composto** (SM §34) só a pedido do jogador (ou opção do
  menu), parando em
  decisão real, revelação ou cena de vínculo. Pulo pedido pelo jogador só
  para no que não espera; iniciativa de NPC vira evento (`SKIP_SHORT`).
```
Novo:
```
- **Turno composto** (SM §34) só a pedido do jogador (ou opção do menu),
  parando em decisão real, revelação ou cena de vínculo; pulo: `SKIP_SHORT`.
  Consulta pedida ("vê com eles") acaba em decisão: unânime, executa-se;
  dividida, para no PC.
```
Sai: a frase do pulo, que já está inteira no `rules/narration.json#SKIP_SHORT` (o aviso a mostra).

### 2. `gm/save_and_resume.md`, "O estado está sempre em disco" (−24)

Atual:
```
  Disco não é git: sem esse commit, o app mostra as mudanças como
  pendentes. O `/sair` faz o mesmo commit depois do `session close`.
- O GM **não oferece** salvar por iniciativa própria (quebra a imersão;
  narutorpg 48).
```
Novo:
```
  O `/sair` faz o mesmo commit depois do `session close`.
- O GM não para a cena para salvar (narutorpg 48). No `⏳ checkpoint`,
  faz o `/salvar` no próximo menu fora de luta e sugere chat novo no OOC.
```
Sai: "o app mostra" é coisa de host; a frase anterior já diz que o git só guarda o que é commitado.

### 3. `.agents/skills/rpg-end-session/SKILL.md`, `description` (−8)

Atual: `Use em "/salvar", "/sair", "vou fechar", "vou dar /clear" ou quando o jogador encerrar o jogo.`
Novo: `Use em "/salvar", "/sair", "vou fechar", troca de chat, ⏳ checkpoint ou fim de jogo.`
Sai: `/clear`, que só existe num host (o Codex não tem).

## Engine (o DEV escolhe o como)

- **`⏳ checkpoint`** no `turn new`, como o `session_long_line`. Conta os turnos de jogo aplicados
  (sem `meta.` e `creation.`) depois do último cursor da mesa (`campaigns/<c>/RETOMAR.md`, campo
  "Escrito em", ou o último turno, se o DEV preferir gravá-lo no cursor). Teto em
  `config.checkpoint_turns`, padrão 15. Mostra no primeiro turno acima do teto e de 5 em 5 depois.
  Texto: o número, o teto e "no próximo menu fora de luta: /salvar sem fechar a sessão e uma linha
  OOC sugerindo chat novo".
- O `/salvar` já grava o cursor (`retomar --mode jogo`), e é isso que zera a conta. Não precisa de
  estado novo.
- Sem cursor da mesa, conta desde o primeiro turno.
- **Testes:** dispara no 16º turno depois do cursor e não no 15º; zera depois de `retomar --mode
  jogo`; turno `meta.` não conta.
- Simulação: na cópia da dante, com o cursor no T000026, o `turn new` do T000042 mostra o `⏳`.

## Recusado

- **Aviso `CONSULT_UNRESOLVED`** (consulta sem decisão): o gatilho seria texto livre do
  `player_input` ("conversar", "discutir", "ver com"). Teria falso positivo em toda conversa social.
  Fica só a regra.
- **Medir pelo tamanho da narrativa em vez de turnos:** é mais fiel ao contexto, mas cada host tem
  uma janela diferente. Turno é a mesma régua para todos. Mas é uma régua grossa: se uma mesa
  reclamar antes de 15 turnos (luta longa), medir os bytes por chat.

## OOC para a dante (depois da leva)

A preferência que a mesa gravou no DNA e no caderno (T000046) passa a ser regra geral. As duas
linhas podem sair do DNA e do caderno, para não ficarem duplicadas. O teto padrão de 15 cabe nos
dois chats medidos.
