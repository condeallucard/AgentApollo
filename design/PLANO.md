# Plano do Designer (em discussão, 2026-10-27)

> Nada aqui está aplicado. Cada fase espera o OK do autor. Tese → antítese →
> síntese em cada ponto; as perguntas abertas estão no fim.

## 1. A divisão: "Designer é o Demiurgo, DEV é o motor"? — **estúdio aprovado (2026-10-27)**

- **Tese:** a metáfora separa vontade (o que o mundo quer) de mecanismo (como se
  garante). O DEV como motor é literal: engine, números, guardas, testes.
- **Antítese:** (a) "Demiurgus" era o nome do GM da mesa da dante, e o AGENTS.md §1 diz que
  o demiurgo é o mestre **em jogo** ("o mestre é o mundo"). O Designer não joga: se ele
  decidisse o que o mundo faz numa cena, quebraria o estado e a agência (só o GM em
  jogo, pelo engine, decide). (b) O DEV não é só motor: os números de
  `rules/*.json` e as guardas de narração (NPC_STATIC, DESIRE_SILENT, PATRON_CLOSING)
  também são design, só que codificado.
- **Síntese — o estúdio de mangá:**
  - **Autor (Daniel):** o mangaká dono da obra, palavra final.
  - **Designer:** roteirista-chefe e editor (o *tantō* que refina cada capítulo):
    bíblia do mundo, personagens, voz, estrutura de cena e de arco; dono dos textos.
  - **DEV:** o motor, literal.
  - **Mesas (hoje a klein; a dante saiu em 2026-11-01):** desenham a página ao vivo; o GM em
    jogo é o agente da mesa, em qualquer host.
  - **Fronteira:** guarda de narração no engine nasce de uma especificação do
    Designer (o quê e por quê); o DEV decide o como e se cabe. O Designer pode pedir
    para tirar uma guarda que deixa a prosa mecânica.
  - **Revisto em 2026-10-27** ("cuidado para não pegar algo que seja melhor no DEV"): o
    Designer escreve só em `design/`; o DEV é o único que escreve o que o jogo lê; o
    Designer entrega especificação e texto pronto por troca. Contrato em `design/README.md`.

## 2. Pesquisas: enxugar e virar workflow

Inventário (`docs/research/`, 440 KB, nenhum arquivo lido em jogo). Em 2026-11-01 o DEV tirou
`docs/research/` inteiro da árvore (leva 51); a leitura e a F1 partem do git (`cec4c92`):

| Grupo | Tamanho | Estado | Destino proposto |
|---|---|---|---|
| 20 `grokbot_dante_*.md` | ~117 KB | registros de achados da mesa da dante, todos resolvidos nas levas 31–44 | uma linha cada em `dev/achados_feitos.md`; sai da árvore (fica no git) |
| `profundidade_gm_llm/` (5 pesquisas brutas + `relatorio.md` + `leva33.md`) | ~200 KB | as brutas não são citadas por ninguém; o `relatorio.md` é citado 14× (engine, testes, rules) | o que ainda vale vira `design/CONHECIMENTO.md`; o bruto sai |
| `npc_design.md`, `profundidade_npc.md` | ~11 KB | design de NPC, citados por `gm_conduct.md` e `social.json` | destilar em `design/CONHECIMENTO.md` |
| `turn_builder.md`, `rpg_architecture_research.md`, `replay_poda_atritos.md`, `revisao_projeto.md` | ~44 KB | engenharia, não design | o DEV decide (para `dev/` ou fora) |
| Pesquisa externa da mesa da dante | página externa + seção na lista de achados dela | resolvida na leva 43 | só o que vale entra no `CONHECIMENTO.md` |
| `campaigns/dante_silverhawk/gm/research/` | — | material de mesa | fica com a mesa (AGENTS.md §16) |

- **Custo escondido:** testes, `rules/*.json`, `engine/` e `gm_conduct.md` citam esses
  arquivos como `source`. Apagar exige repontar as citações (as do engine, testes e
  rules são do DEV; a do `gm_conduct.md` é minha).
- **Workflow daqui em diante:** pesquisa aberta mora em `design/pesquisa/<tema>.md`.
  Aplicada → (1) linha em `dev/achados_feitos.md` com a leva e o commit; (2) o que
  ensinou vai para `design/CONHECIMENTO.md`, uma seção por tema, com "já virou regra
  em…" e "ainda falta…"; (3) o bruto sai da árvore.
- `dev/` também pesa 1,6 MB (`achados_feitos.md` 139 KB, `session-handoff.md` 70 KB,
  `playtest/`): é do DEV, só aponto.

## 3. Personagens: profundidade e aparência (medido em 2026-10-27)

- **Fichas:** aparência em 43 de 45 (Klein) e 18 de 18 (Dante); mediana 253 e 152
  caracteres. `unique` (o traço só dela) em 30/45 e 15/18; nenhum dos dois PCs tem.
  **`topics` (assuntos próprios) em só 8 de 45 na Klein** (15/18 no Dante): NPC sem
  assunto próprio fala do PC, e isso explica parte do "todos giram em torno do Klein".
- **Narração:** termos de corpo e roupa por mil palavras nos últimos 30 turnos:
  Dante 8,8, Klein 9,2 (medida grosseira). A frequência é igual; o que falta é o
  **tipo**: a aparência entra como inventário na primeira cena e depois não volta
  como motivo visual (o brinco do Tanjiro aparece em todo capítulo e conta a história).
- **Imagem:** a ficha dos PCs dá um bom retrato. A de NPC (~150–250 caracteres) dá um
  retrato genérico, não um único. Falta uma **ficha visual** (folha de modelo de
  mangá): silhueta, assinatura (um item ou traço que só ela tem), paleta de 3 cores,
  rosto, corpo e postura, como se move, expressão de repouso, roupa por contexto, o
  que a história já marcou no corpo, e um retrato de referência para manter a
  consistência (texto sozinho não segura o mesmo rosto entre imagens).
- **Antítese que levanto:** os PCs são "no molde de" Gojo e Haschwalth/Yhwach. Uma IA
  de imagem desenha a cópia. "Único" pede que o mundo de MT marque o personagem
  (cicatriz, desgaste, moda local, o que a vida dele aqui fez com o corpo).

## 4. A visão: mangá interativo, "a cena é o motor da próxima página"

- **Tese:** cada turno é uma página: quadro de abertura (lugar e hora), closes, o
  virar de página (*mekuri*: a revelação vem depois de um corte), splash raro no
  clímax, e a última página com gancho (*hiki*) = o menu.
- **Antítese:** prosa não é quadro; um molde fixo por turno é exatamente o que deixa a
  narração mecânica. Gancho em todo turno cansa. A força de Demon Slayer vem do arco
  (família, luto, o vilão com ferida revelada na morte), não da forma da página. E no
  RPG o enredo é do jogador: o gancho é uma situação, nunca uma decisão.
- **Síntese — duas camadas:**
  1. **O turno pega o ritmo do mangá:** contraste de volume, quadro mudo (a linha
     sozinha), corte antes da revelação, gancho que é situação.
  2. **O arco pega a estrutura do mangá:** arco como volume, com quatro movimentos
     (*kishōtenketsu*), vilão com ferida, motivos visuais que voltam, técnica dita no
     momento certo, laço posto à prova. O engine já tem fios e arcos (leva 44): o
     Designer escreve o "arco como volume" por cima deles.

### 4-A. Referências

O catálogo fica em `design/REFERENCIAS.md` (mangá, anime, jogos, RPG de mesa e
prosa, por eixo, com o filtro de conteúdo no topo). **O denominador comum:** (1) o antagonista é uma pessoa; (2) o poder tem ritual e
custo; (3) o personagem tem silhueta e uma assinatura que carrega a história; (4) a
cena quieta entre as batalhas é onde o laço se faz; (5) o lugar tem tema. São os
cinco capítulos da bíblia da F3.

## 5. Fases propostas

- **F0 (agora):** contrato, divisão, este plano.
- **F1:** enxugar a pesquisa (seção 2). Precisa do OK; o DEV reponta as citações dele.
- **F2 — feita em 2026-10-27, ver `design/DIAGNOSTICO.md`:** diagnóstico com dados, só
  escrevendo em `design/`:
  - **a página:** ler 20 turnos de cada mesa como leitor de mangá, marcar as páginas
    fortes e as fracas, montar o banco "antes/depois" com o porquê;
  - **o mundo vivo** (a fraqueza nº 1 do autor): medir no ledger quanto o mundo se
    mexe sem o PC: iniciativas fora de cena, eventos NPC↔NPC, facções que agem,
    rumores que chegam, e quantas vezes isso aparece na página;
  - **cenário, personagens e mecânica:** os outros três eixos fracos, pela
    `REFERENCIAS.md`;
  - **pesquisa com fontes** para conferir e ampliar o catálogo.
- **F3 — feita (`design/BIBLIA.md`, caps. 1–5; recado nº 1 ao DEV em
  `design/recado-dev-1.md`):** bíblia: voz, cena-página, arco-volume, NPC (vontade + ferida + assinatura +
  assuntos), mundo (cada lugar com assinatura visual, som e problema; cada facção com
  rosto, vontade e ferida).
- **F4:** ficha visual + retrato: especificação ao DEV; geração de imagem onde o host
  permitir.
- **F5:** reescrever as policies **por troca** (regra vira exemplo curto, sem crescer),
  simular numa cópia e mostrar o transcript antes de entregar.

## 6. Respostas do autor (2026-10-27)

1. **Divisão:** estúdio aprovado.
2. **Orçamento:** por troca; cada linha nova sai de uma velha, o teto não cresce.
3. **Imagem:** só quando o autor pede o retrato de um personagem. Logo, a ficha visual (F4) precisa bastar sozinha para um retrato
   único sob pedido; nada de retrato automático.
4. **O que está fraco:** **mundo vivo, "como realmente é, um universo"**, e também
   cenário, personagens e mecânica. O drama não foi marcado.
5. **Referências:** quanto mais, melhor, Mushoku Tensei incluído (tem ecchi; só a
   parte adulta, pelo filtro de conteúdo).
6. **Próxima fase:** F2 (diagnóstico), quando o autor liberar.
