# Memória do Designer

> O cursor do chat DESIGNER: o que vale hoje, o que está aberto e o próximo passo. Leia o
> `design/README.md` antes. Vence a memória da conversa. **Só o que vale hoje:** ao fechar, o
> que foi feito e conferido sai daqui. O histórico fica no git (`git log -- design/`) e no
> `dev/achados_feitos.md`; as lições ficam na `BIBLIA.md` §7.

## As mesas (08/11)

- **dante** (`dante_silbern`, "O Império Invisível"): joga ao vivo neste app. O Dev edita o engine
  sempre em worktree. Está na S0006, a proclamação do Lichtreich em Freixo.
- **klein** (`klein_caelwyn`): parada desde 27/10 (S0009 aberta). O OOC dela se acumula em
  `dev/ooc-pendente.md`.
- **A mesa antiga da dante** (o Grokbot, até 01/11): só corpus, na tag `arquivo/mestre-grokbot`, que o
  `medir.py` lê.

## Próximo passo

**Recado nº 41 liberado pelo autor (29/11), esperando o DEV** (`design/recado-dev.md`): o recado de NPC não é pulo
(DEM-20261129-01, dante T000218), duas trocas de texto com saldo −3. Quando a leva voltar: conferir o diff e medir o
próximo recado a NPC nas mesas. O DEM-20261129-03 (o floreio do jogador achatado) fechou sem texto: 7 de 8 turnos com
floreio voltam mais fortes; o morno (dante T000123) é anterior à leva 216 do Carisma. **Tudo do Designer vale nas duas
pastas** (o RPG e o MUSHOKU TENSEI - DEV; autor, 29/11). Resto pequeno: o `TASTE_WORD_BARE` ainda pede «comparação».
Medir na dante: a recompensa no turno do feito; o `PORTRAIT_COPY` recusando demais na primeira cena da Magda ou da Liesel.

## Storytelling (para conversar com o autor; nada proposto)

- **Recusado pelo autor em 08/11, não voltar:** "quem perde" em cada marco; relógio por cena; defeito obrigatório e NPC
  agindo pelo defeito ("Se o defeito for ele não é leal? Você bagaçou com a história toda"); e tirar o "não abre arco
  sozinha" e o "de preferência positivo" do eco (`gm_conduct.md` §3 e §9): "isso eu não quero, eu justamente resolvi
  isso porque vocês quebravam o negócio". As duas travas são decisões do autor e ficam.
- **Medido em 08/11, só para a conversa:** turno mediano de 15 minutos na dante e 40 no Grokbot; últimos 40 turnos em
  2 dias na dante e 13 no Grokbot; 0 de 28 objetivos de NPC contra o Dante. O autor: o Grokbot "não criou nenhuma
  regra", aceitava o lado ruim e corrupto e fazia os NPCs agirem assim.

## Medir na dante (abertos de recados já aplicados)

- DA-20261117-01 (fechado sem regra, 17/11): turno composto que joga a cena marcada inteira (don T000197, 7
  decisões). Se repetir em qualquer mesa: a cena marcada como parada do `gm_conduct.md` §7, troca de 0 byte.
  Lição: o achado aponta o sintoma (a balança); a causa era o pulo que passou da parada.
- DA-20261117-02, 03 e 04 (leva 184, 17/11, o Designer e o Dev no mesmo chat): a ameaça ou o insulto de NPC fecha
  o beat (`narration.md` §1)? Algum NPC repete o temor como trava (§7)? Leva 185: o `WORLD_REVIEW_DUE` trava o turno de
  jogo na retomada e na virada de dia até o `world.revisao`. Medir nas revisões quanto é `review.why` ("fica") e quanto é
  mudança de campo; muito "fica" é carimbo sem leitura, e aí se endurece. A 1ª trava da dante tem 36 itens. O que a lista
  não mede (premissa vencida, desejo, bolsa, teia da casa, a conduta contra a ficha) é a parte do Designer.

- Auditoria AM-05 (12/11), nas mesas reais e não em piloto novo: com PC overpower e histórico longo, o
  NPC sustenta interesse próprio, resiste com fundamento e a consequência passa de uma cena a outra?
  O check de capacidade falho fora de combate fica com o AM-01; a prestação de contas, com o AM-07.

- nº 40 e 39: o `PORTRAIT_COPY` recusa demais na primeira cena da Magda ou da Liesel? a recompensa sai no turno
  do feito? as 11 fichas do OOC das levas 123 e 124 saem sem objeto?
- nº 38: proporção do dado de temperamento e guarda nas NPCs novas; famílias das fichas novas; rótulo do gosto a cada
  3 aparições. Lição: exemplo literal no que o Mestre lê vira a resposta dele.
- nº 37: toda subida de vínculo com 🤝; nenhum cast sem 💧; o ruído do 🌑 com oito temas (o DEV estima um a cada 2–3
  cenas; nada de trégua sem medida); o primeiro 🌑 de tema novo e o primeiro 🌶️ sem cena solta. O B6 (a lei do
  Lichtreich) foi para a mesa? Os falsos portadores (Pernida "com fome", Gerard "sangue"): ao DEV só se repetir.
- nº 36: o SESSÃO aplicou o OOC da leva 116 (aréolas fora do `build` da Frida, as da Hilda)? quantas
  adultas novas ganham o `body` completo; a `exposicao` aparece?
- nº 35: a linha 💞 sai? a NPC que "quer" ganha `trajectory.procura` e vai atrás? o `--stance` aparece?
  O OOC da klein espera o `profile.desire` do Klein (autor: depois).
- nº 30: o 🚪 em 8 e os menus sem pedaço de informação.
- nº 26 e 23: o 🚪 do dia longo, o primeiro `FAME_DRAW`, a primeira luta de chefe em rodadas.
- nº 22: o eco e a recompensa A do mundo no prazo; a fama sobe na entrega dos rumores.

## Fila (um passo por vez, com o OK do autor)

1. Recap menor e em ordem (D12: 23,8 KB na klein e 17,5 KB na dante em 08/11) e `retcon.kind` (D11).
2. Objetivos de NPC que fecham com o arco (D3).
3. Os pedidos abertos da BIBLIA §1.8 (sorteio de fora de cena com os poderes, aviso de arco fechado sem
   salto, aviso de órbita, porta declarada), o motivo de NPC fora do ⚙️ (D7) e duas falas reais por
   NPC na ficha (D4).
4. A raridade por rank (pesquisa) e a auditoria do j3, quando o autor despausar o jogador cego (T14 de 30).
5. Ler o `caminho_do_gm.md` (`git show cec4c92:docs/research/caminho_do_gm.md`) e levar o que valer.

Recusados ou arquivados, não voltar: o aviso por palavra do menu; o "zero side quest"; o
`validate --recado`; a troca do AGENTS.md §2 (o autor: "não rola"); as regras do Mestre D6/D4/D9
(medido sem ganho em 08/11); devolver contador do 🌑 no retcon.

## Decisões do autor que guiam o Designer

- **O Designer responde pelo design do Mestre** (28/10): como o GM conduz e o que move a condução.
  Quem escreve o que o jogo lê é o DEV (`README.md`).
- **Passo a passo:** mostrar, o autor libera, enviar, medir, registrar. **Nunca mandar mensagem ao DEV
  sem avisar o autor antes.** Recomendação que muda a mesa diz o efeito medido.
- **Crítico com o rigor do DEV:** medir no disco antes do veredito; aceito, ajustado ou recusado, com o
  número. Divergir do DEV com medida; o autor decide com os dois lados.
- **O fluxo normal do Dev basta:** o Designer não pede replay nem simulação a mais (custo).
- **Agnóstico ao agente;** máquina lê melhor (JSON, campo, índice no que o Mestre lê).
- **Orçamento por troca:** saldo de bytes ≤ 0 no texto que o Mestre lê.
- **Causa antes de drama** (BIBLIA §0); nada de nêmesis ou espelho fabricado.
- **Mundo Pleno com peso** (BIBLIA §6): o lado sombrio é peso, não romance; quadro de fundo antes; a
  lei do lugar pausa só o tema que ela proíbe. Desejo nunca é preço nem castigo para o PC (mundos
  poligâmicos).
- **Poder de obra sem nerf;** o cânone de obra se pesquisa, não se pergunta.
- **Presente do indicativo** em toda mesa. **Apeiron é de graça e livre.** **A marca do Klein é o avô**
  (caso encerrado).

## Ferramentas

- `PYTHONIOENCODING=utf-8 python3 design/medir.py` (o console cp1252 quebra no ↔).
- Os chats da SESSÃO e do DEV se leem pelo `list_events` e pela busca de transcrições.
