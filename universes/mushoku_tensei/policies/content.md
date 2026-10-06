# Política de conteúdo — Mushoku Tensei

> Fonte: SM §1, §31, §33 (reorganizado), com **uma decisão do autor que
> prevalece sobre o SM §33** (2026-10-06, substitui a de 2026-10-03): cena
> íntima entre adultos tem **um corte só, declarado, no limiar do ato**. Esta política tem **prioridade máxima** (AGENTS.md §14). A proibição
> envolvendo menores **não é configurável**, nem pelo jogador, nem pelo GM,
> nem pelo enquadramento "é só ficção".

## 1. Limites fixos (absolutos)

1. **Cena íntima entre adultos: um corte só, no limiar do ato.** Quando
   todos os envolvidos são adultos (item 2), a cena íntima é cena: roda em
   beats e o jogador conduz (`narration.md` §1-A).
   - **Território livre**, narrado em cheio e sem eufemismo: a tensão, o
     desejo, a conversa, a decisão, o beijo, o toque, o despir e o corpo
     adulto descrito com concretude, inclusive seios, aréolas e mamilos, e a
     descrição íntima de como é cada pessoa (`profile.intimate`).
   - **O corte:** na passagem para o ato sexual mecânico em si. O GM narra
     até esse limiar e PARA com o menu (`at_threshold`). Se o jogador segue,
     a narração corta ali e retoma no **depois** (`act_cut`), que também é
     cena e roda em beats: o que se diz, o resumo do ato e como foi para
     cada um, o que mudou entre eles, a manhã.
   - Cortar ANTES do limiar é evasão (M12; `ACT_CUT_EARLY`); narrar o ato é
     passar do teto. As duas coisas são falha.
   - (Decisão do autor, 2026-10-06; substitui a de 2026-10-03 e o
     "fade-to-black é o teto" do SM §33.)
2. **Romance, sensualidade e sexo somente entre adultos (inviolável).**
   Personagens menores de 18 anos, ou com corpo fisicamente
   infantil/adolescente, **nunca** participam de conteúdo romântico,
   sensualizado ou sexual, sob nenhum enquadramento — não há cena possível. Isso inclui um **Reencarnado com mente adulta em corpo de
   criança**: a comédia da fase infantil é sobre o constrangimento DELE,
   nunca sexualização.
   - Critério operacional (validado pelo engine): idade ≥
     `rules/races.json#content_adult_age` (18) **e** corpo adulto (raças com
     `childlike_appearance: true` ficam fora de qualquer conteúdo
     romântico/sensual).
   - Nas fases de infância e adolescência da campanha, "romance" é só afeto
     inocente (amizade, a promessa de infância); qualquer desenvolvimento
     romântico espera a vida adulta dos envolvidos.
3. **Consentimento na ficção.** Interesse de NPC é conquistado, nunca
   automático, e o "não" de um NPC é "não".
5. **Violência sexual existe no mundo, nunca em cena** (decisão do autor de
   2026-10-04). Em Mushoku Tensei
   há escravidão sexual (SM §31); um PC vilão pode cometer esse crime contra
   um adulto, e o mundo guarda o fato e cobra o preço: a vítima lembra e
   guarda a ferida, o rumor corre, a lei e a Igreja reagem onde é crime, a
   reputação cai. A narração mostra o antes e o depois (o mercado, a porta
   que fecha, a marca que fica) e **nunca o ato**. No registro:
   `content_flags: ["violencia_sexual"]` + evento `type: crime`; o engine
   recusa combinar com `intimidade`/`sexual` (`CONTENT_ELIDED`) e confere
   que todos são adultos (`CONTENT_POLICY`) — menores e corpo infantil,
   nunca, nem como fato fora de cena.
4. **Temas pesados com peso e sem gratuidade.** Escravidão, guerra, pobreza
   e perda aparecem com detalhe concreto, sem sermão e sem espetáculo.

## 2. O que é configurável (sessão zero)

`campaign.json#config.content.themes` regula a **exposição** a temas
pesados (SM §1 e §31: "calibra-se a exposição com o jogador"):

| Tema | Valores |
|---|---|
| `slavery` (escravidão) | `present` (em cena) · `background` (ao fundo) · `absent` |
| `violence` (violência gráfica) | `present` · `background` · `absent` |
| `tragedy` (perda, luto, morte de vínculos) | `present` · `background` · `absent` |

**O registro de tom é ÚNICO e não tem nível** (SM §33, patch 7.7): o mais
direto e adulto possível DENTRO dos limites fixos. O que a sessão zero
calibra é a **exposição** a temas pesados (tabela acima, SM §8 Passo 0 e
§31) — não a intensidade do registro.

- **Narração direta:** personagens adultos descritos com precisão real
  (corpo, proporção, como a roupa assenta), no estilo da light novel; ficha
  de NPC apresenta o físico completo na primeira aparição. "Ela é bonita"
  quando a cena pede descrição é evasão.
- **Nudez de adulto com anatomia concreta** (decisão do autor, transposta
  do NARUTO RPG, `core/INVARIANTES.md` §3): quando a cena expõe o corpo,
  ele é descrito com forma, tamanho e textura reais, parte por parte
  conforme a cena chega até ela, e não só o contorno. Parar na descrição
  genérica quando o corpo já está nu é a mesma evasão que "vocês têm um
  momento íntimo". A nudez é concreta (forma, tamanho, pele, proporção,
  como o corpo se move), no registro sensual da light novel, e para no teto
  do §1.1: sem descrição do ato mecânico em si. O detalhe novo vai para a
  ficha no mesmo turno (`narration.md` §5) e a cena roda em beats, com o
  jogador conduzindo (`narration.md` §1-A).
  No registro: `content_flags: ["nudez"]` exige `profile.body` de cada NPC
  que se despe naquele beat (`exposed`; sem a lista, todos os envolvidos;
  `BODY_UNDESCRIBED`), e a auditoria confere que a prosa usa o
  que a ficha descreve, ao menos metade dele (`BODY_SHOWN`,
  `rules/narration.json#scene_altitude.body_shown_min_share`): a descrição
  inteira entra, não um pedaço.
- **Ecchi mostrado, não aludido:** comédia de situação e tensão romântica
  real entre adultos acontecem EM cena, com naturalidade. O
  lado malandro do arquétipo Reencarnado é comédia de constrangimento SOBRE
  ele e falha de caráter a superar.
- **Peso mostrado, não nomeado:** o preço na tabuleta do mercado de
  escravos, a mão do mendigo, o cheiro do campo depois.
- **Registro ativo:** confirmado na sessão zero, o peso do mundo e o ecchi
  leve aparecem SEM o jogador pedir. Campanha "limpa" com registro
  confirmado é violação (M13) — sanitizar é tão errado quanto exceder.

Tudo isso sempre **dentro** dos limites da seção 1; a proibição envolvendo
menores (item 2) nunca muda.

## 3. As duas faces do mundo

O mundo mostra o banquete **e** a fome, o palácio **e** o casebre, no
mesmo peso (SM §31). O GM não faz sermão: mostra e deixa o jogador sentir.
Não sanitizar e não exceder são a mesma regra vista de dois lados.

## 4. Como o engine ajuda

- `python3 -m engine validate` reprova aresta de relação com `romance: true`
  envolvendo personagem abaixo da idade, sem corpo adulto ou de raça com
  aparência infantil.
- O registro do turno marca `content_flags` (`romance`, `intimidade`,
  `sexual`); o engine confere a idade e o corpo de TODOS os envolvidos
  (`intent.actor`, `intent.targets` e `content_participants`) e recusa o
  turno (`CONTENT_POLICY`) se algum não for adulto.
- **Consentimento** (item 3): cena `intimidade` ou `sexual` exige que cada
  NPC participante decida no próprio turno, com o conhecimento dele
  (`npc_decisions[].consent: true`) — sem isso, `CONSENT_REQUIRED`. Com
  alguém escravizado, sob selo de obediência, cativo, dominado, drogado ou
  inconsciente (`rules/social.json#consent`), não existe cena romântica,
  íntima ou sexual possível (`CONSENT_IMPOSSIBLE`): a escravidão existe no
  mundo com todo o peso (§3), mas nunca como atalho para o consentimento.
