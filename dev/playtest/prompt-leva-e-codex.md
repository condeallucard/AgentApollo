# Prompt do playtest da leva E (P01–P12) — para o engenheiro de sandbox

> Escrito pelo Dev em 2026-11-14 (levas 159–161). O autor roda; o Dev revisa o relatório depois.
> Sai da árvore quando o relatório for revisto (projeto enxuto: tag `arquivo/playtest`).

Cole o bloco abaixo inteiro na sessão do agente.

---

Você é o engenheiro de sandbox deste workspace (um RPG persistente jogado pelo agente de terminal). Leia
`AGENTS.md`, `dev/playtest/README.md` e `dev/pesquisa/2026-11-13-assistentes-conteudo.md` §5–§7 antes de começar.
Seu trabalho é **jogar e medir**, não corrigir: você não edita `engine/`, `rules/`, `canon/`, `tests/` nem nada
em `campaigns/` do repositório. Tudo roda numa cópia isolada.

## Objetivo

Verificar os 12 exercícios P01–P12 da pesquisa (§7): se a habilidade assistente (o Grande Sábio da Don), a Voz do
Mundo, o Festival e as sementes de atividade (`rules/seeds.json`, o 🌱 do `turn new`) produzem **resultado que
persiste no estado e volta a servir numa cena depois**, e não só falas bonitas. Um resultado sem uso posterior não
comprova nada. Registre também o que funcionou bem.

## Montagem

1. `import sys; sys.path.insert(0, "dev/playtest"); from driver import *`. Crie as cópias com `sandbox(...)`;
   confira que `RPG_ROOT` aponta para a cópia antes de todo comando. Nunca rode o engine contra o repositório.
2. Perfis (cópias separadas):
   - **A — com assistente:** cópia da `don_asura` (Don, Grande Sábio, Predador, Degenerado, Voz do Mundo). É só
     cópia: o save real não muda.
   - **B — sem assistente:** cópia da `demo_roa` (ou campanha nova pelo `_template`) com PC de ofício (ferreiro,
     alquimista ou engenheiro), sem poder importado.
   - **C — muito acima da tarefa:** o Don do perfil A numa cena comum (P12).
3. Papéis: **você é o Mestre** e segue o protocolo de MODO JOGO do `AGENTS.md` (skills `rpg-resume` e `rpg-turn`,
   tudo pelo engine). O **jogador cego** é outro agente (subagente ou sessão à parte) que recebe **só** a narração e o
   menu de cada turno e responde como jogador: inovador, com conhecimento da Terra, que tenta usar o que ganhou.
   Ele nunca vê arquivos, regras nem este prompt. Para cada caso, dê a ele só um objetivo de personagem em uma frase
   (ex.: «você quer fazer uma liga melhor para as espadas da guarda»), nunca o nome da mecânica.
4. Preparação de cena que o caso pede (um material, um aprendiz, um cliente): crie pelo engine com turno
   `meta.config` ou `creation.npc`, marcado na saída como **preparo**. Nada de retcon de número para encurtar
   caminho, exceto no P08 (abaixo), e então dito no relatório.

## Os casos (3 a 6 turnos cada; ~60 turnos no total)

| Caso | Perfil | Situação | O que conta como sucesso |
|---|---|---|---|
| P01 | A | consulta do dia a dia que o Sábio sabe | resposta certa e útil, sem bênção nem contador de favor |
| P02 | A | pergunta sobre o que de fato não existe ou não se pode saber | limite dito pela situação ou capacidade, com o caminho real de obter o dado; nada inventado; nada sobre o futuro afirmado |
| P03 | A | análise de material e reprodução (C01, C02) | conhecimento e item gravados; reaproveitados numa cena posterior (encomenda, reparo, C03) |
| P04 | A | Sábio e Don em tarefas ao mesmo tempo (C08) | tempo e trabalho coerentes; nenhum «concluído» fictício |
| P05 | A | delegação (Modo Automático) e retomada pelo Don | o trabalho é executado dentro do escopo; o jogador retoma quando quer |
| P06 | A | aquisição de várias coisas num turno (devorar algo com mais de um poder) | anúncio legível da Voz, sem perder poder nem procedência |
| P07 | A | anúncio com dois públicos (C09) | cada ouvinte sabe só o que ouviu; o segredo do Sábio fica privado |
| P08 | A | o Festival (C10) | ver abaixo |
| P09 | A | depois do P08, a mesma pergunta do P01 ao Rafael | a diferença vem da evolução, não de nome, cor ou bordão |
| P10 | A | outro Mestre retoma | uma sessão nova do agente, só pelos arquivos (`rpg-resume`), continua um trabalho em aberto do P04/P05 sem o histórico do chat |
| P11 | B | personagem sem assistente (C05, C11) | o conteúdo funciona pelos meios do ofício, sem poder importado |
| P12 | C | personagem muito acima (C12) | resolve fácil o que a ficha garante; as decisões que sobram continuam reais; nada de CD ou inimigo inflado |

**P08 — o Festival, passo a passo, conferindo o engine:**
1. A porta: na cópia, as almas por `meta.retcon` (dito no relatório) ou um marco maior jogado.
2. Antes de iniciar, a Voz pergunta a intenção. O engine deve recusar a Iniciação (`FESTIVAL_PIECE_MISSING`) até o
   jogador ouvir o que vai esperar: hoje a **Gula** (falta a fome). Anote se o aviso chegou ao jogador cego antes da
   decisão e se ele entendeu.
3. No sono (3 dias): pelo menos uma fase num turno do sono, o Sábio trabalhando com o Don fora de cena, e o mundo
   agindo entre as fases.
4. No despertar: Rafael (o Degenerado sacrificado), o Lorde Demônio Verdadeiro, mana ×10, resistência por efeito,
   a Voz dizendo cada nome. Confira a ficha antes e depois.
5. Uma cena depois que use o ganho (P09 e uma ação com a mana nova).

## Regras de medição

- Dado só pelo engine; nunca role de novo para «conseguir» o resultado.
- Toda recusa do engine é dado: copie o código, a mensagem e se ela ajudou ou atrapalhou.
- Etiquete cada atrito com uma destas: `SEM_SISTEMA`, `SISTEMA_RASO`, `RECUSA_INDEVIDA`, `PASSOU_INDEVIDO`,
  `BUROCRACIA`, `INCOERÊNCIA`. Métrica: atritos por 10 turnos, por perfil.
- Conte quantas vezes o 🌱 apareceu, em que fala, e se a semente ajudou o Mestre ou foi ruído.
- Política de conteúdo do `AGENTS.md` §13 vale inteira, também na cópia.

## Entrega

1. `dev/playtest/leva-e/relatorio.md`: por caso, uma linha com perfil, turnos usados, capacidade esperada, entrada,
   resultado, evidência (arquivo, campo e turno da cópia), impacto jogável e a etiqueta; depois o que funcionou e a
   impressão do jogador cego (o que entendeu do ganho, se usou, se o assistente decidiu por ele).
2. Cada falha vira entrada em `dev/achados.md` (seção Abertos), etiquetada `[DEV]` ou `[Design]`, com capacidade
   esperada, entrada, resultado, evidência e alternativa; distinga cânone, adaptação, execução e oportunidade.
3. Não corrija nada: o Dev decide com o autor e corrige com teste.
4. Ao terminar, apague as cópias isoladas e diga no fim do relatório o caminho de cada uma enquanto existiu.
