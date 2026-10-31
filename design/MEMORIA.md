# Memória do Designer

> O cursor do chat DESIGNER: estado, decisões e próximo passo. Leia `design/README.md`
> antes (o contrato e o fluxo). Vence a memória da conversa.

## Estado (2026-10-31)

- **F0, F2 e F3 feitas:** `PLANO.md`, `DIAGNOSTICO.md` e `BIBLIA.md` (caps. 1–5).
- **Recado ao DEV nº 2 aplicado** (31/10, main `ace8240`, pela aba DEV): a assinatura do poder.
  O rascunho saiu de `design/`; o porquê e a medida estão em "Próximo passo".
- **Os [Design] do Grok de `66074a3` respondidos** (31/10, decisões do autor pelo pop-up):
  - os 14 medidos no disco das duas mesas;
  - `recado-dev-3.md` enviado ao DEV: aviso ☠️ de morte, e o texto dos avisos de sessão longa
    e de importance;
  - recado nº 4 ao Grok no `dev/recado-grok-pendente.md`, junto com o do DEV (o autor pediu
    `.md`, como o DEV usa): 4 assinaturas, DNA −15 B, recomendações e recusas;
  - saíram da lista dele em `b97549e`; o registro está no `dev/achados_feitos.md` (`d01e2f9`).
  - **Lição do autor:** "achei você aceitando muito fácil tudo". Medir derrubou 6 pedidos e
    corrigiu duas causas: a crônica parada vem da importance, não do "fechar"; o T000278 foi
    entrada dupla do jogador, e o §7 já mandava parar ali (`README.md`, "Crítico").
- **Recados ao DEV nº 0 e nº 1: rascunhos, não enviados.** O autor acha cedo, e o Designer se
  estrutura antes.
  - `recado-dev-0.md`: a estrutura do Designer no projeto (modo, cursor, skills).
  - `recado-dev-1.md`: o mundo em camadas (cinco pedidos). Depende do nº 0.
- **Divisão revista** (autor, 2026-10-27: "cuidado para não pegar algo que seja melhor no
  DEV"): o Designer escreve só em `design/`; o DEV é o único que escreve o que o jogo lê; o
  Designer entrega especificação e texto pronto por troca (`README.md`).
- O DEV fez a leva 47 e sabe que `design/` é desta sessão e não deve ser commitado por ele
  (`dev/RETOMAR.md`). Desde 31/10 quem commita `design/` é o Designer, ao fechar, num commit só
  dela, com push (autor: "é igual ao Dev"). Os recados ao Grok aplicados saem da pasta e ficam
  no histórico do git.
- F1 (enxugar `docs/research/`, 440 KB) espera: destilar aqui, o DEV apaga e reponta as citações.
- **Aprendizado nas duas mãos** (`APRENDIZADO.md`), a pedido do autor ("tudo seu é daqui do
  Claude? tem improvements para o Grok?"). Por que o Grok narra melhor: (1) o host do Claude
  puxa para engenharia (prompt de sistema de engenheiro, plugin ponytail; os turnos da klein
  medidos são de antes da leva 45); (2) as correções de estilo do autor ficaram só no DNA do
  Dante (cortes de cena, menos prosa e mais conversa, avançar até algo parar, presente); (3)
  o DNA do Dante é mais denso: a voz de cada NPC numa linha e as correções **por
  substituição** (o Grok o enxugou de 21 para 6,6 KB em `6b817b8`; a lição é a forma, não o
  tamanho). Propostas, todas agnósticas: a postura do Mestre no AGENTS.md §2 (texto pronto
  no `APRENDIZADO.md` §2.1) e as correções gerais no projeto, pelo DEV.
- **`recado-grok-1.md` entregue pelo autor e aplicado pelo Grok** (`ba06851`, 27/10), por
  substituição no DNA. Medido em T000232–235: presente nos 4; dados repetidos numa linha
  (o feudo do T000233, o treino do T000234); a beleza dentro da agenda de quem repara (a
  padeira do T000234: "Tira o pão bom da frente!"); ⚙️ sem plano em 3 de 4 (o T000235 ainda
  põe o motivo de Edric no ⚙️). O mundo do Dante começou a sair do solar pela regra: a Coroa
  entrou no mapa com a ficha de domínio (T000233), a vila fala da casa e o cobrador dos
  Goldhart larga a ponte por motivo próprio (T000234).
- **Novas correções do autor no Grok** (t284–t287, no DNA do Dante): sem gancho novo (o menu
  sai do estado), extra se resolve dentro da cena, oráculo não fabrica drama, turno composto
  só quando o jogador manda várias ações. Somadas à lista do `APRENDIZADO.md` §2.2 e ao
  `BIBLIA.md` §3.1.

## Decisões do autor (2026-10-27, salvo indicação)

- **O Designer responde pelo design do Mestre** (2026-10-28): a condução do GM e o que a
  move, perto de cada GM; os Mestres "falham muito no design e têm tudo". Economia máxima de
  uso; passo a passo até o autor confiar no fluxo (`README.md`). Quem escreve o que o jogo lê
  segue sendo o DEV; o Designer pode abrir uma sessão DEV numa segunda aba para isso, depois
  do OK do autor ao passo (`README.md`, "A aba do DEV").
- **Ao Demiurgus, recomendar** (2026-10-28): pode-se sugerir mudança nas instruções de bot
  dele, sempre como recomendação e pedindo que ele veja se é bom para ele; ele é o melhor
  Mestre (`README.md`).
- **Máquina lê melhor** (2026-10-28, regra do DEV e do Designer): no que o Mestre lê, JSON,
  campo, índice e caminho no lugar de `.md` sempre que der (`README.md`).

- **Agnóstico ao agente** (já no AGENTS.md, topo e §1; o autor lembrou em 2026-10-28, ao
  recusar o estilo de saída só do Claude): "tem que melhorar todos ou não implementamos". O
  que é de host só aponta para o projeto. Toda proposta mede as duas mesas.

- Estúdio aprovado; referências "quanto mais, melhor" (Mushoku Tensei com o ecchi só
  adulto); desejo nunca é consequência (mundos poligâmicos).
- Orçamento por troca; retrato só quando o autor pede (o Grok gera e salva).
- Fraqueza nº 1: **mundo vivo, um universo**; depois cenário, personagens e mecânica.
- **Presente do indicativo** nas duas mesas; o pretérito do Grok é evasão, e o autor fala com ele.
- **Apeiron é de graça e livre:** não tem o que ele quer (BIBLIA §3.6).
- **A marca deste mundo no Klein é o avô** (Gerhardt mandou matá-lo duas vezes; BIBLIA §4.5).
  O caso do nêmesis da klein (o avô) está encerrado.
- **Causa antes de drama** (BIBLIA §0): nada acontece para entreter o PC; nêmesis só com
  motivo gravado e decisão do NPC; o pacificador tem, no máximo, alguém incomodado com o
  porquê explicado; o teste é o PC que não faz nada (o autor já o fez num projeto parecido);
  o curador escolhe por causa e percepção, nunca por tensão; a bíblia é do sistema, não de
  uma mesa. O autor recusou o "nêmesis pronto" e o "espelho por arco": era drama forçado.

## Achados que guiam o trabalho

- **O mundo é uma casa:** 76% e 46% dos eventos no solar do PC, e os 13 fios são todos
  sobre o PC. A causa é de regra: o mapa político só nasce "quando a campanha vira política",
  e o sorteio de fora de cena (`engine/world.py`, `forgotten_offstage`) só olha o elenco com
  `agent_state`.
- **O tempo não anda:** mais de 200 turnos = 18 a 25 dias, com relógios de 7 a 45 dias.
- **O Dante vence pela estrutura:** arco que paga (o riso do Edric na Câmara), menu de ação,
  cortes de cena. Os tiques de LLM são raros na amostra.
- Os turnos da klein são anteriores às levas 44–47 e a mesa está parada no T000226 desde
  27/10: medir de novo depois de 20 turnos novos.
- Consigo ler os chats DEV e SESSÃO (list_events, busca); o Grok, só pelo branch
  `origin/mestre-grokbot` (lido até `149d267`, 28/10).
- `medir.py` no Windows: rodar com `PYTHONIOENCODING=utf-8` (o console cp1252 quebra no ↔).

## Próximo passo (ao retomar depois do /clear)

1. **A fazer ao voltar** (Grok lido até `66074a3`; a lista dele em `e013e22`, sem [Design] aberto):
   - Começar com `git fetch` e ler a lista do Grok inteira: tem [Design] novo? Medir cada um no
     disco antes do veredito (`README.md`, "Crítico").
   - O DEV aplicou o nº 3? Conferir o diff: a ☠️ só no limiar, e o texto dos avisos de sessão
     longa e de importance como no §2. O DEV apaga o recado e registra.
   - O autor colou o recado nº 4 (`dev/recado-grok-pendente.md`)? Quando o Grok aplicar,
     conferir as 4 assinaturas, as trocas do DNA e a regra no perfil de bot ("nenhuma cena sem
     turn new, turn add e apply nesta mesma resposta").
   - O recado da leva 49 foi aplicado inteiro (6 assinaturas na ficha, DNA l.36 trocada, lista
     enxuta) e saiu do `dev/recado-grok-pendente.md`, que agora guarda o nº 4. O DEV junta ali
     a leva 50 dele e apaga o arquivo quando o Grok aplicar.
   - Ainda falta medir a 🎨 numa cena de poder da herança (nenhuma do T000280 ao T000284; a
     Cura do T000284 já saiu com "estalo seco, eco curto").
   - **Passo 3, feito (31/10):** a aba DEV entregou e foi arquivada; main em `ace8240` (com a
     leva 49), 634 testes OK, push feito. Entrou: `abilities.heritage[].assinatura` = {escala,
     cor, som}; a linha 🎨 no `turn add` (nome exato na `narrative`, dono em `scene.present`) e
     no `cast --power`; `origins.json#origins.heritage.signature.som`: som na ordem da cena,
     corte mudo e sino só no poder grande. Este último é a resposta ao t346 (o autor: "não tem
     como encaixar trilha sonora"): a trilha do SM §38 é som de dentro do mundo nas batidas da
     cena, e o sino em todo disparo que o Grok pôs no DNA vira bordão.
   No main de `design/`: o `recado-dev-3.md`, enviado; o DEV o apaga quando aplicar.
2. **Passo a passo** (`README.md`): um passo por vez, mostrado, liberado, medido e registrado.
   - **Passo 1, feito e conferido (28/10):** `recado-grok-2.json` aplicado pelo Grok em
     `5ae3c95`: as 8 trocas entraram como estavam, o JSON de assinaturas idêntico. Efeito na
     página: ainda sem poder em cena (T000236–237 são conversa e treino); no treino do T000237
     o reishi sai "como um sussurro" (escada antiga). Medir de novo na primeira cena com poder.
   - **Passo 2, feito (28/10):** o Grok aplicou 3 das 4 trocas do `recado-grok-3.json` em
     `8edc724` (DNA 7186 → 6837 bytes) e manteve a do turno composto e do menu (o §8 dele não
     tinha o composto; é o erro mais cobrado; o DNA é o canal sempre carregado). O perfil fica
     como está (âncora contra o resumo). Resposta da D1: o `cast` imprimir uma linha de
     assinatura (escala, cor, som), com o JSON como fonte. Lições em `APRENDIZADO.md` §4. O nº 3
     saiu do main.
   - **Medido em 31/10** (Grok até `6b72e3d`, T000238–T000279): a primeira cena com poder é o
     T000277 (aula de Heilig Pfeil/Bogen), **sem `cast`**: nenhum `cast` do PC nos 42 turnos.
     Nome dito, cor e gesto certos; som à deriva ("zumbido", "ronco" contra "assobio e estalo"
     do JSON) e sem sino (t346: o JSON da mesa não tem). Trechos no pretérito e aula em resumo
     (o próprio Grok anotou). t348: turno não composto juntou noite e manhã (aviso pedido).
   - **Passo 3, rascunho revisto (31/10):** `recado-dev-2.md`, a assinatura do poder (D1), agora
     com o canal principal no `turn add` (nome exato do poder na `narrative` → linha 🎨) e o
     `cast` como segundo. Serve às duas mesas (Dante 22 poderes herdados, Klein 7). Espera o OK
     do autor para abrir a aba DEV.
   - **O antigo candidato a passo 4, o aviso do t348, foi medido e recusado** (31/10): cena que
     pula 6 h ou mais aconteceu 22 vezes nas duas mesas, quase todas a pedido, e o aviso acertaria
     1. O `gm_conduct.md` §7 já para o composto em "cena de vínculo".
   - **Fila:** a de `pesquisa/dores-demiurgus.md` ("Ordem proposta"), que substitui a anterior:
     texto do Mestre por troca (parada, montagem, extras, postura, correções do Grok) → recap
     menor e `retcon.kind` → assinatura de poder → objetivos que fecham com o arco → menu até 5
     (decisão do autor) → mundo em camadas, estrutura do Designer e o resto.
3. Depois: a F4 (ficha visual), a F5 (as policies por troca, com simulação nas duas mesas) e a
   F1 (destilar a pesquisa em `CONHECIMENTO.md`).
4. Sempre: causa antes de drama (BIBLIA §0); o design é do sistema e de todo agente; o que
   não melhora todos não entra; nada que aumente o uso por turno.
