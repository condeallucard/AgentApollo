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

**Recado nº 39 aplicado na leva 123 e conferido** (09/11; resumo em `design/recado-dev.md`): diff A–I, −313 bytes,
129 testes dos arquivos tocados passam, validate da dante limpo; a Magda nova e a Greta SIM no T000261. Os 7 [Design]
foram para o `dev/achados_feitos.md`. Sobra na dante (avisos, viram recusa quando a ficha for tocada): o build da
Magda sem comparação (`TASTE_WORD_BARE`) e Irma, Tália e Vera, SIM sem a palavra do gosto nem `chest`
(`DESIRE_BODY_MISMATCH`). A linha do OOC foi dada ao autor em 09/11, sem número nem objeto no peito, para ele colar
com o OOC da leva 123. **Recado nº 40 liberado e mandado ao DEV em 09/11** (o peito copiado da ficha, achados
1402818b; `PORTRAIT_COPY`, a régua só na ficha, sem `chest.objects`, as 8 fichas por OOC; −194 bytes). O autor: se o
DEV discordar, manda mensagem ao Designer; se concordar, segue. Depois: conferir e mover os 2 achados. **A mesa está
parada e o autor não colou nada:** depois do "pronto", ler o OOC do DEV, juntar a linha das 4 fichas (ajustada à regra
nova) e mandar ao autor um OOC só, pronto para colar. Medir: a
recompensa sai no turno do feito (o DEV mediu 15 de 16 turnos antigos sem ela).

**Recado nº 37 aplicado na leva 119 (`1a8b079a`) e conferido** (08/11): o diff bate com as Partes A–E e com os
saldos (narration.md −23, content.md −15, skill −3); test_consequence_lines 5, test_world_tick 52 e test_narration 44
passam, rodados pelo Designer. As sete divergências do DEV foram aceitas: os padrões medidos (dote, furt, tosse, nomes
de raça fora e "aberração" dentro), o 💧 só do PC, o desempate do 🌑 pela ordem, o ecchi como 🌶️ separado, o
BOND_CHANGED em todo meta.*, o TASTE_WORD também no validate, e a 📎 só na primeira cena do domínio (na dante não sai
mais).

**Falta:**
1. O OOC da dante (B6, a lei do Lichtreich; D4, as `taste_words` e as fichas da Frida, da Irma e da Tália) vai ao
   SESSÃO pelo DEV quando o autor liberar.
2. Medir uma sessão da dante: toda subida de vínculo com 🤝; nenhum cast sem 💧; o ruído do 🌑 com oito temas (o DEV
   estima um a cada 2–3 cenas; nada de trégua sem medida, nem regra que force); o primeiro 🌑 de tema novo e o
   primeiro 🌶️ entram sem cena solta; 0 "extremamente grande" depois do OOC.
3. Os falsos portadores, para medir: a Pernida carrega a pobreza por "com fome" numa intenção, e o Gerard carrega a
   violência pelo "sangue" do Fragmento. É anterior à leva; levar ao DEV só se repetir, com o número.

## Storytelling (para conversar com o autor; nada proposto)

- **Recusado pelo autor em 08/11, não voltar:** "quem perde" em cada marco; relógio por cena; defeito obrigatório e NPC
  agindo pelo defeito ("Se o defeito for ele não é leal? Você bagaçou com a história toda"); e tirar o "não abre arco
  sozinha" e o "de preferência positivo" do eco (`gm_conduct.md` §3 e §9): "isso eu não quero, eu justamente resolvi
  isso porque vocês quebravam o negócio". As duas travas são decisões do autor e ficam.
- **Medido em 08/11, só para a conversa:** turno mediano de 15 minutos na dante e 40 no Grokbot; últimos 40 turnos em
  2 dias na dante e 13 no Grokbot; 0 de 28 objetivos de NPC contra o Dante. O autor: o Grokbot "não criou nenhuma
  regra", aceitava o lado ruim e corrupto e fazia os NPCs agirem assim.
- **Recado nº 38 aplicado na leva 120 (`1bd4ea25`) e conferido** (08/11; resumo em `design/recado-dev.md`): o rótulo
  do gosto volta, as quatro perguntas (`profile.chest`), as famílias de traço sem exemplo literal (nenhuma marca
  obrigatória), o temperamento e a guarda pelo dado. Falta: o autor liberar o OOC da leva 120; depois, medir uma sessão
  da dante (proporção do dado, famílias das fichas novas, rótulo a cada 3 aparições, a comparação virando molde).
  Lição: exemplo literal no que o Mestre lê vira a resposta dele (as marcas da Hilda copiadas da recusa do PORTRAIT_MARKS).

## Medir na dante (abertos de recados já aplicados)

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
3. Os pedidos abertos da BIBLIA §1.8 (sorteio de fora de cena com os poderes, relógio de camada alta
   por cena, aviso de órbita, porta declarada), o motivo de NPC fora do ⚙️ (D7) e duas falas reais por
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
