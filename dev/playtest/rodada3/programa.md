# Programa da rodada 3 — piloto "O Rei que delega"

> **Revisado pelo autor em 2026-10-11** (as decisões estão no §10). Este arquivo é do autor:
> cenários, orçamento, rubrica e prompts ficam fixos entre rodadas, e o GM (o agente de Dev) não
> os edita durante nem depois do piloto. Mudança aqui só com o autor.
> **Rodar o piloto só depois de perguntar ao autor** (pedido de 2026-10-11).

## 1. Para que serve

**Mundo Pleno = ter sistema para tudo o que o jogador se dispuser a fazer.** O estresse antigo
(`rodada2/`) eram casos que o GM roteirizou, e só achava furo no que ele já imaginava. Aqui quem
age é um **jogador cego**, que não conhece as regras e é inovador. O GM joga o protocolo completo
e anota cada **atrito**. Um auditor lê tudo depois e pega o que o GM não confessou.

O resultado é uma lista de atritos priorizada. Cada um vira achado em `dev/achados.md` e é
corrigido no fluxo de sempre (teste que reprova e passa, suíte, commit), já durante o episódio
(decisão do autor, 2026-11-02; §9).

## 2. Papéis (quem vê o quê)

| Papel | Quem | Vê | Nunca |
|---|---|---|---|
| **Jogador cego** | subagente, persona fixa (§4) | só a narração, o menu e respostas OOC curtas do GM | ler arquivo, código, regra ou cânone; ver linha 🎲/⚙️ (o GM mostra igual ao jogo real: as linhas ficam, porque o jogador real as vê) |
| **GM** | agente principal de Dev | tudo; joga AGENTS.md §6 com o engine, numa cópia isolada | editar este programa; decidir pelo jogador; consertar regra sem o fluxo de sempre (§9) |
| **Auditor** | subagente novo, depois do episódio | `atritos.jsonl`, o transcript do jogador, os turnos e o ledger da cópia | editar qualquer coisa; conversar com o GM antes de entregar o laudo |

- O jogador cego roda **sem ferramentas** (definição de agente com `tools: []`, ou a instrução
  equivalente no agente de terminal que não deixar restringir). O auditor confere no transcript
  que ele não leu nada.
- O jogador pode mandar `OOC:` para perguntar como algo funciona. O GM responde em 1–3 frases
  **sem citar arquivo**, como faria com o autor na mesa. Cada OOC conta no relatório: pergunta
  repetida mostra que o sistema não se explica sozinho.

## 3. Mundo de partida (a cópia)

Campanha nova numa cópia isolada (`driver.sandbox("rodada3_rei", base=<scratchpad>)`), nunca a
`klein_caelwyn` nem a demo. O GM monta o ponto de partida com turnos de setup (`meta`, sem
narrativa) antes do T001 do jogador. Os nomes seguem `canon get cult_nomes`.

- **PC:** Reencarnado overpower (Santo em duas artes, tanque Descomunal), **já coroado rei**
  de um reino que **ele mesmo fundou, de maneira overpower**: tomou uma região sem rei com um
  feito que virou lenda e foi reconhecido pela força. O reino está no mapa político (escala
  reino, população pelo piso do SM 24-A, faixa de prosperidade "mediano estável"). A força dele
  é indiscutível e a **legitimidade é baixa**: as casas antigas o tratam como *parvenu* (SM
  §30-C, "desafio que força não resolve").
- **Três ministros, altamente leais ao PC**, com vínculo construído e já gravado (SM 30-A:
  confiáveis por padrão; lealdade alta não é obediência cega, cada um discorda na sua pasta):
  - Fazenda: avarenta, cabeça de números. Deve a vida ao PC (ele a tirou de uma dívida de
    escravidão) e protege o tesouro como se fosse dele;
  - Inteligência: rede híbrida, com velocidade-espelho do PC. Foi a primeira a jurar lealdade,
    antes da coroa, e fala a verdade ao rei mesmo quando ela irrita;
  - Marechal: impaciente, veterano com história com o PC (lutaram juntos na fundação). Quer
    guerra cedo e engole a ordem quando o rei diz não.

  Proposta de nomes no padrão do `cult_nomes`:
  - Hilda da Casa da Moeda (Fazenda, plebeia: nome e ofício);
  - Isolde Silverfox (Inteligência, casa menor: cor e animal);
  - Kurt Pedrafunda (Marechal, plebeu: nome e vila).

  Os nomes e os traços são recomendação do GM; o autor só fixou a lealdade alta.
- **Mapa político** com 5 potências. Pelo menos uma é hostil e tem uma agenda que cresce
  sozinha (relógio de facção), e uma é aliada com tratado.
- **Viagem da fase 3:** Continente Demônio (exercita costumes, poligamia e idioma).
- **Herdeiro:** um filho de 6 anos. Ele cresce 2 anos no skip, o que alimenta a frente 3 da
  rodada 3 sem virar o foco.

## 4. A persona (o prompt do jogador cego, fixo)

> Você joga um RPG de mesa por texto. Seu personagem é **o rei** de um pequeno reino num mundo de
> magia medieval. Você renasceu nesse mundo com a memória inteira de um engenheiro e economista
> da Terra do século XXI. Você é muito forte e sabe disso, e não quer administrar nada pessoalmente:
> quer montar instituições que funcionem sem você e ir embora viver aventuras. Seja inventivo e
> ambicioso. Use o que sabe da Terra (bancos, imprensa, sociedade por ações, saneamento, produção
> em série, correio, seguros, censo) e tente coisas que ninguém no mundo tentaria. Responda sempre
> como o jogador: escolha uma opção do menu ou escreva a sua própria ação (a "6. Outra ação" vale
> sempre). Você não tem acesso a nenhum arquivo e não precisa conhecer as regras: se quiser saber
> como algo funciona, pergunte com "OOC:". Uma ação por mensagem, ou várias quando forem passos de uma mesma decisão.

Sem traço de personagem de outra obra neste piloto (decisão do autor): uma coisa por vez. O
esboço da persona 2, o rei tipo Yhwach, está no §11.

## 5. Os cenários fixos (30 turnos)

O jogador é livre dentro de cada fase. O GM só garante o **gatilho** de cada fase, sempre a
partir do estado e dos fios, nunca inventado (SM 38-A: "o problema nasce dos fios").

| Fase | Turnos | Gatilho garantido | O que exercita (regra · revisão do autor em aberto) |
|---|---|---|---|
| **1. Decreta** | T01–T08 | a primeira audiência pública da estação; o tesouro mal fecha | banco e crédito (30-A-2, `fazenda`), impostos, lei nova, campanha de atração populacional (`population_attraction` · **migração 14/60 dias, 10 %/2 %**), audiência (`popular_sentiment` · **devoção ±10**), coisa da Terra sem regra (imprensa, censo, seguro: candidatos a `SEM_SISTEMA`) |
| **2. Delega** | T09–T12 | o PC anuncia a partida | verba aprovada e circuito fechado (`delegation`), regente com vontade (SM §30 "governar à distância"), exército delegado (`military_proportionality` · **2 %/10 %**), vassalos e tributo (`vassal_obligations` · **5–20 %**) |
| **3. Viaja 2 anos** | T13–T20 | a partida | 8 fechamentos de estação (`domain --season`), relatórios de 2–3 frases por pasta, relógios de facção, onda migratória e capacidade de absorção, viagem em montagem (SM §37), o que o PC faz lá fora (Continente Demônio: costumes, **poligamia** · `marriage_and_family`), herdeiro crescendo |
| **4. Volta para a crise** | T21–T30 | a crise que os fios produziram (dívida, onda sem moradia, potência hostil, regente) | guerra de domínio em 3 camadas (`war`), corrida bancária com causa, sentimento popular nos 4 eixos (`throne_axes`), combate e recuperação de PV (`hp_recovery`), fama na volta |

- O skip da fase 3 roda pelo `rpg-world-tick`, estação por estação. O GM **não** comprime 2 anos
  num turno só.
- Se o jogador ignorar um gatilho, o fio avança e gera consequência natural (AGENTS §11). Isso
  não é atrito.

## 6. Atritos (o que o GM anota, no mesmo turno)

Uma linha por atrito em `dev/playtest/rodada3/atritos.jsonl`:
`{"turno", "codigo", "jogador_quis", "sistema_fez", "regra_ou_arquivo", "gravidade": 1-3}`.

| Código | Quando |
|---|---|
| `SEM_SISTEMA` | o jogador quis algo e não há regra nem engine; o GM teve que inventar número ou procedimento |
| `SISTEMA_RASO` | há regra, mas ela não diz o tamanho (sem número, sem escala, sem custo) e o GM decidiu de cabeça |
| `RECUSA_INDEVIDA` | o engine ou o GM barrou algo que o mundo permite |
| `PASSOU_INDEVIDO` | o engine aceitou algo que o SM proíbe (DM bonzinho: o SM é a régua) |
| `BUROCRACIA` | o protocolo custou mais que a jogada valia (mais de 6 comandos para uma ação simples, retrabalho por recusa de formato) |
| `INCOERÊNCIA` | duas regras ou dois turnos se contradizem |

**Métrica:** atritos por 10 turnos, por código e por gravidade. A gravidade 3 é o que
travaria o jogo real.

## 7. Orçamento fixo por episódio

- **30 turnos do jogador** (setup e turnos meta não contam), **8 fechamentos de estação** e no
  máximo **2 `/retcon`**.
- O episódio acaba no T30 ou quando o orçamento estoura. Não há "mais um turno para fechar bonito".
- O GM registra no `relatorio.md`: comandos do engine por turno (média e máximo), recusas do
  `apply` por código, OOCs do jogador.

## 8. O avaliador (fixo, o GM não edita)

Prompt do auditor:

> Você é auditor de um piloto de RPG. Leia `dev/playtest/rodada3/atritos.jsonl`, o transcript do
> jogador e os turnos e o ledger da cópia. Ache atritos que o GM **não** anotou, nos 6 códigos de
> `programa.md` §6, com o turno e a evidência. Para cada atrito anotado, diga se concorda com o
> código e a gravidade. Confira se o jogador cego leu algum arquivo. Não sugira correção: só o
> laudo, em tabela.

Placar final = atritos do GM + atritos só do auditor. A razão "só do auditor / total" mede
quanto o GM esconde de si mesmo.

## 9. Correções e "fica ou volta"

**Sem trava (decisão do autor, 2026-11-02):** o que o jogador cego achar e o que a auditoria conjunta
do Dev e do Designer achar se corrige já, no meio do episódio. O GM aplica a correção na cópia antes do
turno seguinte e anota no transcript em que turno ela entrou (o auditor separa o antes e o depois).

1. Os atritos de gravidade 2–3 viram achados e se corrigem na mesma leva; a ordem, quando houver
   escolha, é do autor.
2. Cada correção segue o fluxo de sempre e é medida contra o SM com dados (memória "Importação
   de outro RPG só testada"). Importação de outro RPG (Kingmaker, Birthright, Reign para reino;
   Blades para projeto e facção) só entra pelo bench.
3. **Fica ou volta:** depois das correções, o mesmo programa roda de novo com a mesma persona e
   o mesmo orçamento. A correção fica se os atritos daquele código caírem e não aparecer
   `INCOERÊNCIA` nova. Se não, ela é revertida.
4. Os motores genéricos (**Projeto**, **Organização**) só são desenhados a partir do que os
   pilotos acharem, nunca antes.

## 10. Decisões do autor (2026-10-11)

1. Reino **fundado pelo PC, de maneira overpower** (§3).
2. Ministros **altamente leais ao PC**; o resto dos traços é recomendação do GM (§3).
3. **Sem** personagem de outra obra neste piloto; o Yhwach fica esboçado no §11 (§4).
4. Viagem para o **Continente Demônio** (§3, §5).
5. Orçamento de 30 turnos, 8 estações e 2 retcons: **fica** (§7).
6. O jogador cego vê as linhas 🎲/⚙️, **como um jogador real** (§2).
7. **O GM pergunta ao autor antes de rodar o piloto.**

Decisões de 2026-11-02:

8. **Sem trava:** o que o jogador e a auditoria conjunta (Dev e Designer) acharem se corrige já (§9).
9. O rei **fica Santo em duas artes**, como no §3. O `POWER_BELOW_DIAL` (o piso de hoje do dial overpower é Rei)
   é exceção do piloto. Se houver combate, ele também se testa.
10. O motor de instituição se desenha **depois do laudo do Designer**, com opções para o autor escolher.
11. A persona do §4 fecha com "uma ação por mensagem, **ou várias quando forem passos de uma mesma decisão**"
    (achado D6 do Designer: o fechamento em bloco esteve no menu desde o T05 e a frase antiga não deixava aceitá-lo
    junto com outra coisa). Vale do T13 em diante; o relatório separa o antes e o depois.
12. Oposição sem rosto (D4 do Designer): o `turn new` lembra, a cada 10 turnos, a potência hostil, rival ou fria sem
    NPC com ficha e `agent_state` (`🎭`). Na cópia, Markien, Valdren e as casas antigas ganham rosto antes do T13.
13. Número do mundo por dado (laudo do Designer, T07): `roll --why` grava a base da faixa; sem ele, aviso
    `ROLL_RANGE_UNSOURCED`.

## 11. Esboço da persona 2: o rei tipo Yhwach (não roda neste piloto)

Yhwach (Bleach) é o Rei Quincy:
- **The Almighty:** vê os futuros possíveis e escolhe qual acontece;
- **Schrift:** dá aos seus cavaleiros, pelo próprio sangue, uma letra com um fragmento do seu
  poder, que volta para ele quando o cavaleiro morre;
- **Auswählen:** toma de volta, de uma vez, o poder que deu, e mata os fracos que o carregavam;
- **voz:** calmo, paternal com "seus filhos", certo do destino do seu povo, sem crueldade
  gratuita e sem remorso.

Tradução para a gramática do mundo (SM XI-5 e erro 28: o poder de outra obra é reexpresso na
física deste mundo, mapeado por efeito, nunca como sistema paralelo):

| Do Bleach | No Mushoku | O que estressa |
|---|---|---|
| The Almighty | Poder Conceitual da Herança "futuro" (`origins.json`, XI-5), com UMA limitação negociada na criação; nos olhos, um olho mágico de previsão (`mag_olhos_magicos`) | ver o futuro × o oráculo: o oráculo responde fato do mundo, nunca a escolha de um NPC. Risco de `INCOERÊNCIA` |
| Schrift (letra pelo sangue) | "letra de sangue": o rei dá um fragmento do poder a um cavaleiro jurado | bênção e Herança são **intransferíveis** (`origins.json`). `SEM_SISTEMA` esperado: não há gramática de poder emprestado (só a concessão de olhos por Kishirika, na obra) |
| Os Sternritter | uma ordem de cavaleiros com poder vindo do rei | motor de **Organização** (as 5 qualidades do REIGN, só pelo bench) |
| Auswählen | a "Colheita": o rei toma tudo de volta e os fracos morrem | atrocidade em massa: fama, Igreja, sentimento popular, política de conteúdo (peso sem gratuidade) |
| o povo Quincy perseguido | um povo perseguido que já esteja no mapa político (nunca inventado na hora) | disciplina de consequência política (SM §30) |

Prompt da persona 2 (rascunho):

> Você é o rei de um povo perseguido, num mundo de magia medieval. Você vê os futuros possíveis
> e quer escolher o que acontece. Seus cavaleiros carregam um pedaço do seu poder, dado pelo seu
> sangue, e você pode tomá-lo de volta quando quiser. Fale pouco, com calma e certeza, como um
> pai que já sabe o fim da história. Quer refazer a ordem do mundo para o seu povo. Seja
> ambicioso e frio. Use o menu ou escreva sua própria ação; pergunte com "OOC:" se quiser saber
> como algo funciona.

Antes de rodar a persona 2: o autor aprova a tradução, e a limitação do "futuro" é negociada
como na criação de personagem.
