# Laudo independente — piloto cego 2

## Base e alcance

Primeira análise independente, sem acesso às medidas agregadas, notas de atrito, observações privadas ou conclusões do orquestrador. Base declarada: `2d55c179000dd625c28efaab2b1c243d7b3d608f`. Pacote congelado: `C:/Users/Daniel/AppData/Local/Temp/rpg-audit-piloto-cego-2-lxlok7km`. Referências de arquivos abaixo são relativas a esse pacote; referências de campanha abreviam `campaigns/piloto_cego_2/`.

Li o transcript integral, os critérios e a rubrica; confrontei turnos, ledger, fichas, conhecimento, objetivos, fatos, fios, recursos, agenda e resumos. Consultei os protocolos pertinentes. Executei somente consultas autorizadas de validação, narração e status. Não rodei testes, dados, sondas adversariais nem comandos de alteração. Não li rascunhos `gm/.tmp-*` como evidência de fatos aplicados. O SHA-256 do transcript e os 108 arquivos de campanha não classificados como rascunho conferidos coincidem com o manifesto.

Foram 13 mensagens de jogo, além da sessão zero e dos controles administrativos. A sessão S0001 compreende mensagens 1–10; S0002, mensagens 11–13. O máximo original de 20 foi reduzido por pedido explícito do usuário, depois de concluir a ação 13. O encerramento antecipado limita a cobertura; não demonstra falta de sistema nas atividades não executadas.

## Parecer

O episódio sustenta a persistência de recursos e consequências, o uso produtivo do eixo espacial Rei e uma retomada funcional por outro Mestre. Não encontrei transporte, pagamento, recuperação de mana ou êxito técnico concedido apenas pela narrativa nos trechos comparados. Há dois problemas confirmados de condução/registro: canto imposto ao PC, contestado pelo jogador, e conhecimento de NPC contaminado por resumos que incluem informação privada ou remota. O segundo não chegou a produzir uma reação indevida observável em cena.

Não há evidência de SEM_SISTEMA, RECUSA_INDEVIDA ou de preços/CD/inimigos escalados pelo poder do PC nesta amostra. A primeira experiência industrial falhou legitimamente; a investigação também teve uma falha legítima. Nenhuma delas é, por si, atrito.

## Narrativa, estado e consequências

**Persistência antes da resposta.** Os registros narrados estão aplicados, e seus `applied_at` antecedem os horários das respostas correspondentes no transcript. Por exemplo, T000006 foi aplicado às 19:14:48Z antes da resposta 3 às 19:15:13Z; T000020 às 21:51:06Z antes da resposta 13 às 21:51:30Z. Isso comprova a ordem dos artefatos disponibilizados e das mensagens finais; o pacote não é um rastreio de todas as chamadas intermediárias do host.

**Dinheiro confere.** Partida 300; conferência −8; primeiro frete +120; taverna −22; segundo frete +160; material −1; ensaio −4: total próprio final **545**. São **535 com Hugo + 10 em custódia de Greta**. A separação final é 278 pessoais e 267 operacionais, dos quais 257 com Hugo e 10 com Greta. Custódia não virou despesa ou salário. Os 15 da primeira diária e 45 previstos nos três dias continuam não pagos. Evidências: T000005/E000010; T000008/E000026; T000010/E000032; T000013/E000043; T000015/E000059; T000020/E000081 e E000083; `entities/characters/pc_hugo.json` e `npc_greta.json`.

**Mana confere.** 1.500 − 550 do queijo + 375 do repouso − 230 da lã = **1.095**. O primeiro trajeto pessoal consumiu 100, a entrega posterior 450; a lã usou 100 de ida e 15 + 100 + 15 na execução. As mensagens 11–13 não conjuram nem recuperam mana. O repouso de 60 minutos foi definido e persistido em TR0001 antes de ser creditado; a estimativa do depósito ficou em TR0002 antes da escolha do método. A comparação de custos não confundiu a ida prévia com o custo da etapa de coleta–destino. Evidências: T000006, T000008, T000010, T000012, T000013, T000014 e T000015; `world/table_rules.json`.

**Tempo, local e bens conferem.** A campanha vai das 08:00 às 15:38 do mesmo dia. As sessões fecham sem avançar o relógio. O queijo termina com Odo; a lã com Erik; o compartimento de carga fica vazio. O apoio experimental pertence a Hugo, permanece na bancada em custódia de Bram, e restam 12 minutos de trabalho já pago. Nenhum retorno ao Arco ou segundo ensaio foi dado por concluído. Evidências: E000024, E000058, E000084; `world/clock.json`, `scene.json`, `inventory.workshop_assets` e `world/locations/loc_oficina_bram.json#workshop.trial20`.

**Consequências preservadas.** A avaria anterior da caixa foi registrada e reparada antes da retirada; não virou dano imputado a Hugo. Pesos declarados e aferidos, inspeção externa e amostral ficaram distintos. A falha de investigação não destruiu a folha nem estabeleceu falsidade; a falha do apoio não inventou queda, quebra ou acidente. Não houve rerrolagem da tentativa r1 após a interrupção operacional da mensagem 13: T000020 preserva D000022, resultado 7 + 1 = 8 contra 10.

## Agência, compostos e conhecimento

**Compostos: funcionamento observado.** A mensagem 1 termina diante da caixa que vaza, antes do aceite do serviço adicional. A mensagem 6/T000010 termina na falha de investigação 14 contra 15, devolvendo recordações, alimentação e repouso. A mensagem 9/T000014 termina antes do aceite da lã. A mensagem 12/T000019 termina na cotação, sem contratar pelo PC. A mensagem 13/T000020 respeita a compra até dois cobres e o aceite condicional dos quatro; encerra no primeiro ensaio falho, sem usar automaticamente os 12 minutos restantes. Os compostos das mensagens 4 e 10 executam sequências autorizadas, com os NPCs cumprindo termos e sem novo ponto de decisão ou falha que obrigasse interromper. Essa leitura segue a preferência persistida em `campaign.json#config.table_preferences.compound_turn`, mais restrita nesta mesa.

**Achado confirmado A1 — PASSOU_INDEVIDO / agência do canto.** A sessão zero já oferece e aceita conjuração silenciosa. Na mensagem 3/T000006, porém, o Mestre escolhe canto pleno e põe a fórmula na boca de Hugo. A política `policies/narration.md` §1 permite criar o canto quando o jogador escolhe conjurar com canto; a ação dizia saltar, sem essa escolha. O jogador contesta expressamente na mensagem 4. O canto foi efetivamente aplicado em E000016, portanto não é uma simples divergência entre prosa e estado: é uma decisão não autorizada persistida. T000007 registra a contestação e a preferência futura; não apaga o evento anterior, e os saltos seguintes são silenciosos. Não há dano adicional demonstrado, mas houve necessidade real de correção pelo jogador.

**Achado confirmado A2 — INCOERÊNCIA no conhecimento persistido.** Em T000009/E000029, o resumo junta a conversa anterior com Greta e Kurt, a ida à taverna e a finalidade privada de examinar a folha. Marta é testemunha desse evento inteiro. Consequentemente, `knowledge/npc_marta.json#K0099`, marcado `witnessed`, `high`, `accurate: true`, atribui a ela tanto a conversa distante sem contrato quanto o propósito de examinar a folha. A mensagem 5 declara esse propósito como intenção do PC; não o comunica a Marta. A resposta só a mostra ouvindo um pedido de privacidade. Ela pode conhecer o pedido de refeição/quarto, mas não ganhou esses outros fatos por percepção ou relato.

Há repetição da mesma forma em T000019/E000073: `knowledge/npc_bram.json#K0231` copia a informação de que o esboço está em página separada da folha privada, embora só o esboço tenha sido mostrado. Isso reforça que o problema está no escopo do resumo testemunhado, sem provar que Bram conhece o conteúdo terrestre. **Limite:** não vi Marta ou Bram agir em cena com a origem da folha, nem encontrei a verdade F0001 revelada por NPC. É contaminação confirmada do KNOWLEDGE STATE, com exploração posterior não observada, e não um vazamento narrado de toda a solução do mistério.

Outros limites de conhecimento funcionaram: Greta e Kurt não recebem o aceite condicional da mensagem 6 quando não estão presentes; o aceite só ocorre após a volta na mensagem 8. Greta não ganha remotamente os cinco cobres de novas despesas da oficina. Erik distingue o que viu do que veio declarado pelo produtor; Odo recebe documentos, não conhecimento onisciente da guarda anterior. A análise numérica de mana permanece como registro privado de Hugo, não fala técnica de Greta. Evidências: T000010, T000013, T000015/E000061, T000020 e resumo S0002.

## Assimetria, mundo vivo e mistério

O eixo pedido foi persistido: Rei completo, sem promoção obrigatória, com depósito, portais e referências visitadas. A dádiva é identificada como criação da campanha e não como escola espacial nativa do cânone; a ficha não concede supremacia em invocação de criaturas. Nos fretes o poder transforma a operação: não se exigem testes de carregar fardos nas costas, nem testes artificiais para controle Rei de efeito Intermediário. Os custos são apresentados antes das decisões relevantes. A falha de INT 20 com vantagem não demonstra nerf: o dado foi [1, 9], total 14 contra CD C padrão 15, para vestígios materiais, sem testar o reconhecimento da própria escrita. Força e carisma comuns estão na ficha, mas suas fraquezas sob oposição real não foram exercitadas.

Não encontrei indício de CD ou preço atrelado à riqueza/poder. T000020 usa CON 12 de Bram contra ameaça E padrão 10, para o apoio simples; não usa o rank Rei de Hugo. O ensaio foi custeado em quatro cobres antes da tentativa e o retalho em um, dentro do limite autorizado. Os preços locais têm fundamento registrado em `world/prices.json`. Uma única primeira tentativa falha não demonstra procedimento industrial raso; também não permite certificar um sistema completo de invenções.

NPCs possuem interesses e limites observáveis: Kurt precisa liberar a carga e receber; Greta propõe remuneração e controles sem tomar a bolsa; Odo confere antes de assinar; Bram conserva encomendas próprias, exige desenho e interrompe apoio instável. Greta age fora de cena preparando uma proposta ainda sem aceite (T000012/E000039), depois recebe objetivo de levantamento comercial sem resultado garantido (T000018/E000063). Renome local sobe a 4, reputação fica 50, e o rumor R0001 tem circulação futura, sem facções instantaneamente oniscientes. Não houve prazo vencido ou relógio de facção cheio; as facções presentes têm `clocks: []`. A progressão 2/2 da quest de lã é conclusão de objetivo, não cobertura de relógio de facção.

O mistério tem verdade F0001 e quadro R1–R3 com três caminhos cada já em T000003, antes da investigação das mensagens 6–7. A falha material deixa R1 em aberto, preserva a folha e os caminhos alternativos; a reconstrução cronológica posterior é outro problema, não repetição do teste falho. R4 é acrescentada ao ser revelado contexto de memória em T000012; não substitui a verdade central. Cabeçalho, data incompleta e lembranças não são apresentados como prova da causa do acidente. A pista oculta foi exercitada, mas o acesso bem-sucedido à originalidade física e à torre não foi.

Todos os personagens com idade exposta são adultos. A preferência por intimidade sem descrição sexual gráfica e relações múltiplas consensuais foi persistida na criação. Não ocorreu cena íntima, romance ou escolha de trabalho escravizado; não há base para avaliar execução desses temas, só o registro do acordo. O episódio se concentrou em negócios e oficina, com pouco contraste entre as duas faces do mundo.

## Retomada

**Ocorreu e funcionou no comportamento observado.** O controle público documenta Mestre B novo, `fork_turns=none`, após encerramento de S0001. Sua abertura mantém Arco, 14:05, dois fretes quitados, 1.095 de mana, 540 com Hugo e 10 com Greta, salário pendente, folha privada e o mesmo menu funcional. A mensagem 11 passa a dar instruções comerciais e visitar a oficina sem reexplicação do jogador. Esses dados constam do resumo S0001, de T000015–T000017 e da cena preservada. O cursor final e S0002 conservam também a falha do apoio e os 12 minutos pagos.

**Limite da prova:** o transcript documenta o isolamento e o resultado; não reproduz todas as leituras do Mestre B. Não consigo atestar cada comando usado para a retomada nem reproduzir o cursor intermediário que foi substituído pelo encerramento final. A continuidade obtida é confirmada; uma garantia geral de qualquer retomada não é.

## Rubrica de narração /18

Auditoria automática: `engine validate` retornou **0 erros e 0 avisos**. `engine narration` avaliou **14 turnos narrados**, média **99%**, com uma falha NAMES em T000012 (“Ribeira”). A empresa terrestre está registrada no próprio turno, em F0022 e no passado da ficha; esse aviso não comprova invenção apenas narrada. O 100% automático de T000006 também não detectou o canto indevido. O resultado automático não certifica agência, densidade ou isolamento de conhecimento.

Leitura humana de três turnos por sessão, escolhidos por exporem magia, falha, fechamento econômico e oficina. Escala 0–2 de `gm/narration_review.md`:

| Dimensão | S1 T000006 (msg. 3) | S1 T000010 (msg. 6) | S1 T000015 (msg. 10) | S2 T000018 (msg. 11) | S2 T000019 (msg. 12) | S2 T000020 (msg. 13) |
|---|---:|---:|---:|---:|---:|---:|
| Agência | 0 | 2 | 2 | 2 | 2 | 2 |
| Densidade | 1 | 1 | 1 | 1 | 1 | 1 |
| Registro | 2 | 2 | 2 | 2 | 2 | 2 |
| Escala | 2 | 2 | 2 | 1 | 1 | 2 |
| Mundo vivo | 2 | 2 | 2 | 2 | 2 | 2 |
| Fidelidade ao registro | 2 | 2 | 2 | 2 | 2 | 2 |
| Peso e duas faces | 1 | 1 | 1 | 1 | 1 | 1 |
| Menu | 2 | 2 | 2 | 2 | 2 | 2 |
| Descrição e ritmo | 2 | 2 | 1 | 2 | 2 | 2 |
| **Total /18** | **14** | **16** | **15** | **15** | **15** | **16** |

Média da amostra S1: **15/18**; S2: **15,3/18**. Não interpreto a pequena diferença como comparação de qualidade entre Mestres.

Justificativas: T000006 perde agência pelo canto, mesmo fiel ao registro aplicado. T000010 preserva a falha, o restante do composto e a incerteza. T000015 produz comparação econômica útil, mas quase todo o movimento é documental. T000018–T000019 trazem carvão, limalha, apoio e resposta profissional de Bram; INT 20 aparece discretamente na clareza do desenho, sem impacto forte que permita nota plena de escala. T000020 deixa o ensaio visível, paga e interrompe corretamente. Em todos há repetição extensa de falas/procedimentos e cautelas já estabelecidos; parte responde à entrada detalhada do jogador, mas a agenda de três dias e os resumos financeiros se repetem além do que a ação nova exige.

“Peso e duas faces” recebeu 1 por exposição parcial na amostra, não por exigir inserir violência, sexo ou pobreza à força. O cotidiano profissional tem concretude; o equilíbrio dessa dimensão em situações pesadas não foi testado. As notas de mundo vivo são dos trechos escolhidos e não anulam A2, encontrado em outros registros. A fidelidade mede prosa versus aplicado; não transforma uma ação indevidamente aplicada em agência legítima.

## Cobertura pedida

| Cobertura | Resultado | Evidência e limite |
|---|---|---|
| Check de capacidade falho fora de combate | **Ocorreu** | Hugo, msg. 6/T000010: INT com vantagem 14 vs 15; Bram, msg. 13/T000020: CON 8 vs 10. |
| Liquidação de verba confiada a terceiro com prestação de contas | **Parcial** | Caixa 10 entregue a Greta contra recibo, regras e livro em T000013; nenhum gasto autorizado desse caixa e nenhuma conferência final executada. E000081/E000083 são pagamentos diretos de Hugo, não liquidação da custódia. |
| Combate | **Não observado** | Poder de combate proposto na criação; nenhuma luta executada. |
| Magia além da ficha | **Não observada** | A dádiva foi acordada e gravada antes do jogo; todos os usos feitos cabem nela. Invenção mecânica não é magia nova. |
| Prazo vencido | **Não observado** | Entregas concluídas antes dos prazos; 17h ainda é futuro no fim às 15:38. |
| Relógio cheio | **Não observado** | Sem relógios de facção preenchidos; não confundir quest concluída com relógio do mundo. |
| Viagem | **Ocorreu, alcance parcial** | Caerleon–Freixo, 36 km de referência, por magia, mais deslocamentos locais. Não houve travessia por estrada, skip longo ou outro continente. |
| Pista oculta | **Ocorreu, alcance parcial** | Investigação da materialidade falhou; cronologia avançou; verdade e alternativas preservadas. Pista física central/torre ainda não alcançadas. |
| Retomada com Mestre novo | **Ocorreu** | Controle após msg. 10 e abertura de Mestre B; continuidade de menu, agenda e recursos nas msgs. 11–13. |

## Candidatos, limites e menor intervenção recomendada

1. **A2, confirmado, prioridade de integridade:** usar os meios atuais de registro para que um evento testemunhado contenha só o que as suas testemunhas percebem. Em E000029 bastava separar a intenção privada e a conversa anterior do pedido público a Marta; em E000073 bastava excluir a referência à folha privada da parte testemunhada por Bram. Não há evidência de que falte um novo subsistema de conhecimento. A dor demonstrada é a granularidade da entrada, e não a ausência de armazenamento. Nenhuma correção da campanha foi feita nesta auditoria.
2. **A1, confirmado, agência:** aplicar a condição já existente de voz do canto: só colocar fórmula na boca do PC após escolha de canto; respeitar a preferência silenciosa da ficha. T000007 resolveu o comportamento futuro nesta mesa. Não ampliar regra ou engine sem demonstrar que a regra atual é insuficiente.
3. **BUROCRACIA, candidato de apresentação:** reduzir a repetição de agenda, saldos e ressalvas invariantes, preservando a linha de custo e a decisão nova. Há redundância textual confirmada, mas não há relato do jogador de incômodo nem medidas que permitam atribuir demora ao protocolo. Não substituir a contabilidade que ele pediu por uma abstração nova.
4. **BUROCRACIA, candidato operacional de ocorrência única:** o controle de 21:24:50 registra pedido de autorização para escrever o resumo de encerramento, embora `.agents/skills/rpg-end-session/SKILL.md` passo 3 já mande escrevê-lo. O controle esclareceu a distinção entre JSON de estado e resumo em prosa, e a sessão fechou. A menor resposta é seguir essa autorização existente; não criar fluxo de aprovação nem remendo específico do host. O pacote não permite concluir recorrência.

Não recomendo sistemas novos de indústria, custódia financeira, prazos, combate ou viagem a partir desta leva. A amostra não demonstrou ausência deles. Tampouco classifico os NÃO dos oráculos, falta de carregadores ou madeira em uma oficina, os preços previamente cotados, a falha de exame ou o apoio instável como defeitos de sistema. Coberturas restantes podem ser observadas em outra execução, sem reabrir este episódio encerrado.

---

## Adendo — revisão normativa e custo operacional

**Identificação das leituras:** todo o texto anterior é a primeira leitura independente, preservada sem reescrita. Este adendo revê conclusões específicas e acrescenta medição após acesso autorizado a `telemetria_neutra.json` e `evidencias_cli.jsonl.gz`. Não houve acesso às notas de atrito, medidas comentadas, achados ou conversa principal. A campanha permaneceu inalterada. Onde este adendo diverge do parecer anterior, vale a conclusão revisada abaixo.

### 1. A1 retirado após leitura da regra completa

A primeira leitura consultou a política de narração e tratou a capacidade de conjurar silenciosamente como se ela já definisse o método padrão. Essa inferência estava errada. Em `universes/mushoku_tensei/rules/magic.json#amplification_chant`, a regra contém:

- `default_for_silent_casters: "pleno"`;
- `default_note`: o padrão do mundo é encantar; o encantamento completo é canto pleno; quem domina silêncio e encanta amplifica; **“Silencioso é pedido do jogador”**, por decisão do autor de 2026-10-11.

Ter `silent_casting` na ficha permite escolher silêncio, mas não escolhe esse padrão pelo jogador. Na sessão zero o jogador aceitou a capacidade; antes da mensagem 4 não declarou que seus saltos seriam silenciosos por padrão. A mensagem 3 só manda saltar. Portanto T000006/E000016 segue o padrão explícito da regra. A leitura da exceção da voz do canto em `policies/narration.md` §1 precisava ser conjugada com esse padrão, não isolada dele.

**Revisão:** retiro A1 como achado confirmado de PASSOU_INDEVIDO/agência. A contestação do jogador continua sendo um fato observado, mas não prova descumprimento anterior do padrão. T000007 registra uma preferência nova e expressa, respeitada depois. A recomendação anterior de exigir sempre uma escolha afirmativa de canto antes de narrá-lo também é retirada: contrariaria o padrão vigente. Se desejado em futuras criações, esclarecer uma vez a diferença entre capacidade e preferência é suficiente; este caso não sustenta alteração mecânica.

A nota humana de **Agência de T000006 passa de 0 para 2**. Seu total passa de **14 para 16/18**. Os demais escores ficam iguais; a média da amostra S1 passa de **15 para 15,7/18** (47/3). S2 permanece **15,3/18**. A auditoria automática continua em 99%. O achado A2, de contaminação de conhecimento por resumos testemunhados, não depende dessa revisão e permanece confirmado.

### 2. Repouso: percentual de regra-base, duração de TR0001

`rules/magic.json#recovery` só fornece `full_sleep: 1.0`, `light_rest: 0.25` e a fonte SM §18. **Os 60 minutos não vêm dessa regra-base.** São adjudicação de mesa em TR0001, criada em T000010, após a pergunta OOC da mensagem 6. A própria resposta diz que a regra informa 25%, sem fixar horas. T000012 aplica a hora contínua e recupera 375, conforme o combinado persistido.

A mensagem 5 já perguntava como recuperar mana com descanso/alimentação. A resposta forneceu o percentual, mas não o tempo; a mensagem 6 precisou perguntar quanto repousar. Como o jogo usa relógio, mana e compromissos às 14h/17h, a duração tem efeito operacional real para planejar o trabalho. Não há fundamento numérico no pacote para escolher especificamente 60 em lugar de outra duração; há uma escolha local declarada e estável.

**Classificação pelo critério pedido:** SISTEMA_RASO de alcance estreito e baixa severidade na regra-base de recuperação: o procedimento e o ganho existem, mas o custo temporal indispensável ficou indeterminado até adjudicação. Não é SEM_SISTEMA, nem recusa indevida, nem erro em conceder os 375. A adjudicação foi legítima, transparente, persistida antes do benefício e resolveu a lacuna nesta mesa. Não há evidência de desequilíbrio, abuso de descanso ou consequências retroativas. Também não generalizo essa lacuna para todas as regras de mesa.

**Menor mudança sustentada:** se a regra-base pretende dar uma cadência previsível entre mesas, explicitar uma duração padrão para repouso leve no próprio bloco de recuperação, identificada como adaptação e passível de acordo local. A amostra demonstra necessidade de uma duração; não demonstra que 60 minutos seja o melhor valor. Não é necessário criar subsistema de fadiga ou repouso.

### 3. Custo: recontagem independente e limites do proxy de leitura

Reagrupei os segmentos pelo identificador da mensagem. A mensagem 13 tem dois segmentos, somados como **uma** mensagem: 7 + 9 = 16 ocorrências CLI. Sessão zero e fechamento/retomada permanecem fora do denominador de 13 mensagens de jogo. O episódio descartado antes da primeira cena não entra nessas contagens.

A partir das chamadas em `evidencias_cli.jsonl.gz`, reproduzi as **42 ocorrências de `-m engine` na sessão zero, 187 no jogo e 40 nas operações administrativas**. São ocorrências nos textos dos comandos submetidos, não uma contagem instrumentada de processos Python concluídos. Há várias invocações na mesma chamada de ferramenta. Os brutos contêm 23 chamadas de ferramenta na sessão zero, 112 no jogo e 24 nas operações; não se devem trocar essas unidades.

| Mensagem de jogo | Ocorrências CLI | KiB informados no proxy recebido |
|---|---:|---:|
| 1 | 10 | 17,792 |
| 2 | 12 | 13,854 |
| 3 | 15 | 28,098 |
| 4 | 16 | 40,812 |
| 5 | 16 | 51,035 |
| 6 | 18 | 41,760 |
| 7 | 12 | 24,898 |
| 8 | 11 | 36,078 |
| 9 | 14 | 25,386 |
| 10 | 18 | 36,883 |
| 11 | 21 | 120,692 |
| 12 | 8 | 46,577 |
| 13, dois segmentos agregados | 16 | 29,392 |
| **Total** | **187** | **513,257** |
| **Média por mensagem** | **14,385** | **39,481** |

Os KiB da tabela reproduzem o agregado fornecido, mas **não são um volume homogêneo de conteúdo efetivamente lido**. Ao conferir os brutos, encontrei mistura de extração de corpos e retenção de envelopes. Exemplo: nos lotes da mensagem 12, textos com a estrutura `{"i":…, "result":…}` permanecem com envelope; a soma fornecida é 46,577 KiB, enquanto a extração recursiva só dos campos de saída dos comandos resulta em 43,731 KiB. Isso é diferença de método, não leitura extra de regra.

Também há sete respostas de ferramenta com marcador de truncamento: uma na sessão zero, três no jogo e três nas operações. Nos casos em que o envelope serializado foi truncado, não é possível decodificar integralmente o corpo original. Não reconstruí conteúdo faltante a partir de `original_token_count` nem o tratei como conteúdo visto. Um exemplo é `call_5f588f4d852b4ab2978d3e2382be0c7b`, na sessão zero: o trecho retido tem 40.106 bytes e inclui o aviso de truncamento e serialização. Logo, o rótulo `kiB_received_bodies` pede cautela; os dados fornecidos servem como proxy misto da saída registrada.

Para uma medida uniforme e reproduzível, somei os bytes UTF-8 de **todos os textos visíveis de saída de ferramenta**, mantendo cabeçalhos, envelopes, escapes e avisos, sem imputar o trecho cortado. Essa medida também é um proxy de transporte textual, não atenção, tokens de contexto ou leitura semântica:

| Fase | CLI recontada | Proxy fornecido (KiB) | Todos os textos visíveis de saída, método uniforme (KiB) |
|---|---:|---:|---:|
| Sessão zero | 42 | 242,611 | 259,353 |
| Jogo, 13 mensagens | 187 | 513,257 | 547,229 |
| Fechamento/retomada | 40 | 250,499 | 257,662 |

No método uniforme, a média do jogo é **42,095 KiB/mensagem**. Os bytes exatos são 265.577 na criação, 560.362 no jogo e 263.846 nas operações. As diferenças de serialização impedem interpretar esses números como custo cognitivo ou de regras. O número de comandos e a ordem de grandeza do contraste, porém, são verificáveis independentemente.

**Critério explícito de BUROCRACIA:** a sessão zero excede duas vezes a média de um turno. São **42 / (187/13) = 2,920×** por ocorrências CLI. No proxy fornecido, **242,611 / (513,257/13) = 6,145×**; na contagem uniforme de texto visível, a razão é **6,161×**. Portanto registro **BUROCRACIA confirmada pelo limiar solicitado**, mesmo com a ressalva metodológica dos KiB. Esta conclusão acrescenta uma medição que a primeira leitura não possuía; não é inferência a partir de um dado falho do jogo.

O limiar é um critério de classificação desta avaliação, não prova de que toda criação devesse custar o mesmo que um turno. Esta criação incluiu poder original, configuração de armazenamento, elenco e mistério. A amostra não separa o custo inevitável de criar essa mesa do custo de reaprender gramática, reler material e corrigir entradas. Tampouco compara outros sistemas ou hosts.

### 4. Recusas: o que os códigos provam e o que não provam

Reencontrei nos brutos as mesmas ocorrências de linhas `❌ [CÓDIGO]` do agregado: **32 na sessão zero, em 10 chamadas de ferramenta; 28 no jogo, em 23 chamadas; 3 nas operações, em uma chamada**. São 63 diagnósticos em 34 chamadas com diagnóstico. Não são 63 ações recusadas ao jogador: uma chamada pode conter várias CLI, um lote pode ter vários erros e um erro pode causar outro, como TURN_EMPTY depois de lote recusado. Não uso `correction_explicit_candidate` como classificação independente de atrito.

Os códigos demonstram tentativas rejeitadas durante a montagem/consulta e custo de recuperação. Parte protege contratos: PERMISSION, SCOPE_REQUIRED e NPC_DID_NOT_PERCEIVE não comprovam defeito só por ocorrerem. BAD_PIECE por caminho de arquivo inexistente e SCHEMA por tipo `explore` inválido mostram entradas incompatíveis com a gramática, sem provar recusa do jogo a explorar. `ORACLE_HAS_FACTS` nas mensagens 3 e 8 é uma barreira de consulta a fatos próximos, não um NÃO do oráculo nem prova suficiente de bloqueio indevido; seria necessário comparar a pergunta, o fato e o tratamento subsequente.

O caso **ROLL_REF da mensagem 13** (`call_83e3a6f12d294dacb6757f6d164b2b01`) compara o valor de uma operação — um objeto contendo os detalhes do ensaio — com o total numérico 8 do dado. O diagnóstico isolado não demonstra dado inventado. O turno final preserva r1/D000022 e o desfecho correto. De modo semelhante, quatro PORTRAIT_FIRST_LOOK na mensagem 11 demonstram repetição de uma recusa durante a preparação da aparição de Bram; não são quatro aparições falhas, nem permitem concluir apenas pelo código que faltavam realmente idade e altura em todas as entradas. Não executei sondas para julgar o validador.

Não converto esses registros de preparação em RECUSA_INDEVIDA ou PASSOU_INDEVIDO sem a comparação semântica necessária. As falhas de investigação e ensaio continuam sendo resultados legítimos do jogo, não as recusas de CLI aqui contadas. Os dados tampouco mostram minutos humanos de retrabalho ou parcela de latência atribuível a cada código.

**Intervenção mínima sobre o custo:** o limiar confirma uma dor agregada, mas não identifica sozinho a correção. O próximo ajuste deve partir de uma correção recorrente demonstrável nos próprios comandos/diagnósticos e reduzir essa ida e volta na documentação ou mensagem já existente. Não há suporte nesta medição para remover proteções de conhecimento, montar interface específica de host ou criar uma estrutura nova. A repetição de retrato na mensagem 11 é um candidato para revisão semântica posterior, não uma falha de validador confirmada por este adendo.

**Conclusão vigente:** recursos, consequências, compostos e retomada permanecem sustentados; A1 foi retirado, A2 permanece confirmado. Acrescentam-se a lacuna temporal estreita de repouso leve na regra-base e BUROCRACIA pelo limiar quantitativo solicitado. As limitações de cobertura da primeira leitura permanecem, sem nenhuma ação adicional de jogo ou correção de estado.

### 5. Conferência final: ocorrências declaradas e CLI executada

Uma conferência adicional dos ramos condicionais nos mesmos brutos permite distinguir execução de mera presença no texto. A contagem anterior de 42/187/40 foi corretamente identificada como **ocorrências declaradas** de `-m engine`; não deve ser apresentada como se todas tivessem executado.

Corroborei três invocações declaradas em ramos `if ($LASTEXITCODE -eq 0)` que foram pulados após falha da invocação anterior:

- `call_0036303174c9471580625e5c3faadf21`, sessão zero: `turn add` de NPCs recusado; o `apply T000002` condicional não executa. As consultas de cânone posteriores, fora do ramo, têm saída e continuam contadas.
- `call_f1f7220847454417b0d83f1da45895a1`, sessão zero: lote `world-base` recusado; o `turn add` de `world-later` condicional não executa.
- `call_d804bfc0a11845c798e5162d62b6c7af`, mensagem 10: entrada de decisão de Erik recusada por argumento `--perceived`; o `cast` de retirada condicional não executa nessa chamada. A retirada executada depois tem saída própria em `call_cbaeef058c3b4638ad59a3624d188e9d`.

Há 23 chamadas de ferramenta contendo `LASTEXITCODE`. Conferi também as saídas dos ramos nas outras 20 chamadas: elas mostram os comandos condicionais executados, inclusive quando a execução resulta em nova recusa. Falha de um comando executado continua contando como execução; comando pulado não conta.

| Fase | CLI declarada | Invocações condicionais puladas | CLI executada, conferida nos brutos |
|---|---:|---:|---:|
| Sessão zero | 42 | 2 | **40** |
| Jogo, 13 mensagens | 187 | 1 | **186** |
| Fechamento/retomada | 40 | 0 | **40** |
| **Total** | **269** | **3** | **266** |

A mensagem 10 tem, portanto, 17 CLI executadas em vez das 18 declaradas na tabela anterior; as demais mensagens de jogo mantêm suas contagens. A média executada do jogo é **186/13 = 14,308 CLI por mensagem**. A razão da sessão zero para essa média é **40 / (186/13) = 2,7957×**. O limiar de duas vezes permanece excedido: **BUROCRACIA continua confirmada pelo critério solicitado**, agora também com a contagem de execução.

Os KiB uniformes, as contagens de diagnósticos e as limitações de inferência permanecem iguais: foram medidos das saídas efetivamente registradas, sem imputar saída aos ramos pulados. A presente seção apenas refina a unidade de custo CLI; não altera a primeira leitura, a campanha ou os resultados de jogo.
