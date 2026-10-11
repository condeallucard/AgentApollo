# Programa da rodada 3 — piloto "O Rei que delega"

> **Rascunho para o autor revisar antes de rodar** (2026-10-11). Este arquivo é do autor: cenários,
> orçamento, rubrica e prompts ficam fixos entre rodadas, e o GM (o agente de Dev) não os edita
> durante nem depois do piloto. Mudança aqui só com o autor. As perguntas abertas estão marcadas
> **❓ Autor** e resumidas no fim.

## 1. Para que serve

**Mundo Pleno = ter sistema para tudo o que o jogador se dispuser a fazer.** O estresse antigo
(`rodada2/`) eram casos que o GM roteirizou, e só achava furo no que ele já imaginava. Aqui quem
age é um **jogador cego**, que não conhece as regras e é inovador. O GM joga o protocolo completo
e anota cada **atrito**. Um auditor lê tudo depois e pega o que o GM não confessou.

O resultado é uma lista de atritos priorizada. Cada um vira achado em `dev/achados.md` e só é
corrigido no fluxo de sempre (teste que reprova e passa, suíte, commit).

## 2. Papéis (quem vê o quê)

| Papel | Quem | Vê | Nunca |
|---|---|---|---|
| **Jogador cego** | subagente, persona fixa (§4) | só a narração, o menu e respostas OOC curtas do GM | ler arquivo, código, regra ou cânone; ver linha 🎲/⚙️ (o GM mostra igual ao jogo real: as linhas ficam, porque o jogador real as vê) |
| **GM** | agente principal de Dev | tudo; joga AGENTS.md §6 com o engine, numa cópia isolada | editar este programa; decidir pelo jogador; "consertar" regra no meio do episódio |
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
  de um reino pequeno que já está no mapa político (escala reino, população pelo piso do
  SM 24-A, faixa de prosperidade "mediano estável").
  **❓ Autor:** reino novo (fundado pelo PC, legitimidade baixa, "parvenu" do SM §30-C) ou trono
  herdado?
- **Três ministros**, todos com vínculo construído e já gravado (SM 30-A: confiáveis por padrão):
  - Fazenda: avarenta, cabeça de números;
  - Inteligência: rede híbrida, com velocidade-espelho do PC;
  - Marechal: impaciente, veterano com história com o PC.

  Proposta de nomes no padrão do `cult_nomes`:
  - Hilda da Casa da Moeda (Fazenda, plebeia: nome e ofício);
  - Isolde Silverfox (Inteligência, casa menor: cor e animal);
  - Kurt Pedrafunda (Marechal, plebeu: nome e vila).

  **❓ Autor:** os nomes e os traços.
- **Mapa político** com 5 potências. Pelo menos uma é hostil e tem uma agenda que cresce
  sozinha (relógio de facção), e uma é aliada com tratado.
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
> como algo funciona, pergunte com "OOC:". Uma ação por mensagem.

**❓ Autor:** acrescentar um traço de personagem de outra obra (ex.: o rei tipo Yhwach, que
"empresta" poder aos súditos e o toma de volta)? Recomendação: **não neste piloto**, para medir
uma coisa por vez; o Yhwach fica para a persona 2.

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

## 9. Depois do piloto: "fica ou volta"

1. Os atritos de gravidade 2–3 viram achados. O autor escolhe a ordem.
2. Cada correção segue o fluxo de sempre e é medida contra o SM com dados (memória "Importação
   de outro RPG só testada"). Importação de outro RPG (Kingmaker, Birthright, Reign para reino;
   Blades para projeto e facção) só entra pelo bench.
3. **Fica ou volta:** depois das correções, o mesmo programa roda de novo com a mesma persona e
   o mesmo orçamento. A correção fica se os atritos daquele código caírem e não aparecer
   `INCOERÊNCIA` nova. Se não, ela é revertida.
4. Os motores genéricos (**Projeto**, **Organização**) só são desenhados a partir do que os
   pilotos acharem, nunca antes.

## 10. Para o autor decidir antes de rodar

1. Reino fundado pelo PC (legitimidade baixa) ou trono herdado? (§3)
2. Nomes e traços dos 3 ministros. (§3)
3. Traço de personagem de outra obra neste piloto? Recomendação: não. (§4)
4. Destino da viagem de 2 anos: Continente Demônio (exercita a poligamia e os costumes) ou outro? (§5)
5. Orçamento de 30 turnos, 8 estações e 2 retcons: fica? (§7)
6. O jogador cego vê as linhas 🎲/⚙️? Recomendação: **sim**, como o jogador real. (§2)
