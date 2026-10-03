# Salvar, retomar e recuperar

## O estado está sempre em disco

Cada `apply` grava atomicamente. Não existe "jogo não salvo" além do turno
em andamento. Por isso:

- **`/salvar`** = `python3 -m engine validate <c>` + checkpoint (opcional:
  commit git **de campanha**, separado de commits de desenvolvimento:
  `git add campaigns/<c> && git commit -m "campanha <c>: …"`).
- O GM **não oferece** salvar por iniciativa própria (quebra a imersão;
  narutorpg 48).

## Sessões

- Sessão é declaração do jogador ("nova sessão" / `/sair`), nunca
  inferência. Chat novo ≠ sessão nova.
- Abrir: `python3 -m engine session open <c>`.
- **`/sair`**:
  1. reflexões de NPC (`gm/memory.md`);
  2. escreva `memory/sessions/S<n>.md` (seções obrigatórias);
  3. `python3 -m engine session close <c> --next "<próximo passo>"` →
     grava `RETOMAR.md` (modo JOGO, campanha, próximo passo).

## Retomar (`/continuar`, ou conversa nova)

1. Leia `RETOMAR.md` (diz o modo).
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
| arquivo JSON corrompido | `git diff`/`git checkout` do arquivo; nunca "reescrever de memória" |
| jogador quer desfazer | `/retcon`: só com aprovação explícita, como evento compensatório (`type: retcon`), nunca apagando eventos |
