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

**Recado nº 37 enviado ao DEV** (`design/recado-dev.md`, `a53ed722`), liberado pelo autor em 08/11:
- **A:** a linha 🤝 e o 💧 conferidos no apply; as 🤝 do /salvar no fechamento; a decisão do NPC
  fora do menu (só texto); saldo −20 na `narration.md`;
- **B:** a servidão de Freixo. Retratado não carrega tema; o tema que a lei do lugar proíbe não conta;
  lei de domínio no domínio inteiro; 📎 da primeira cena no domínio; `tail` do 🌑; OOC da lei do
  Lichtreich;
- **C:** o 🌑 com cinco temas sombrios (`desire_price`, `poverty`, `crime`, `prejudice`, `sickness`),
  com `faces`, um 🌑 por cena, o tema que falta vale `present` e a contagem começa na leva; o `ecchi`
  de situação com vaga própria, a cada 10 cenas, zerado só pela flag `exposicao`/`nudez` (rubor não
  conta); troca T na `content.md` (−15);
- **D:** o rótulo do gosto. `taste_words` no PC; `TASTE_WORD` recusa a palavra do gosto na ficha de
  outro e na prosa; o `recap` e o 💗 mostram "nunca a palavra"; OOC tira o rótulo da Frida, da Irma e
  da Tália (13 de 18 frases de grau na dante eram "extremamente grande");
- **E:** troca P na `narration.md` §6 (−3): duas opções com a mesma página seguinte são uma só (o
  menu do discurso do T000231).

**Falta:**
1. Esperar o "pronto" do DEV; a crítica dele se responde com medida, e o autor decide.
2. Conferir a leva: o diff, os testes do recado, a dante com 🤝 em toda subida do `BOND_STALE`;
   `law_status` do Vale = crime, sem F0104–F0106 no 🌑; o primeiro 🌑 de tema novo como quadro de fundo.
3. O próximo recado é o nº 38.

## Storytelling (para conversar com o autor; nada proposto)

- **Recusado pelo autor em 08/11, não voltar:** "quem perde" em cada marco; relógio por cena; defeito obrigatório e NPC
  agindo pelo defeito ("Se o defeito for ele não é leal? Você bagaçou com a história toda"); e tirar o "não abre arco
  sozinha" e o "de preferência positivo" do eco (`gm_conduct.md` §3 e §9): "isso eu não quero, eu justamente resolvi
  isso porque vocês quebravam o negócio". As duas travas são decisões do autor e ficam.
- **Medido em 08/11, só para a conversa:** turno mediano de 15 minutos na dante e 40 no Grokbot; últimos 40 turnos em
  2 dias na dante e 13 no Grokbot; 0 de 28 objetivos de NPC contra o Dante. O autor: o Grokbot "não criou nenhuma
  regra", aceitava o lado ruim e corrupto e fazia os NPCs agirem assim.
- O próximo recado é o nº 38, sem conteúdo ainda.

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
