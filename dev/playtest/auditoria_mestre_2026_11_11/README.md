# Auditoria do Mestre e da ligação com o engine

Auditoria iniciada em 2026-11-11; achados em `dev/achados.md`, série `AM-20261111`.
Só auditoria/evidências: nenhuma correção do engine, regra ou campanha real nesta entrega.
As recomendações são do Codex, para decisão posterior do autor com o Claude.

## Duas fontes de evidência

1. **Sondas adversariais do engine:** `reproduzir.py` e `evidencias.json`. Elas propõem registros
   contraditórios deliberadamente para verificar a cobertura do apply. Não medem comportamento
   espontâneo de um Mestre. Executadas em fixtures temporárias com as quatro verificações ligadas.
2. **Piloto de condução:** outro agente mestrou dez ações (T000002–T000011) sem ler os candidatos a
   defeito. O jogador foi o orquestrador, que conhecia o setup. Um terceiro agente recebeu os registros
   depois para escrever `laudo_independente.md`. É um único modelo/episódio, sem comparação com Claude.

## Onde conferir

- `rubrica.md`: perguntas, limites, ampliação pedida pelo autor e regra de encerramento.
- `preparar_piloto.py`: criação do cenário por `creation.setup`, sem copiar campanha do autor.
- `transcript_mestre.md`: entradas, consultas declaradas, recusas/correções, lotes e saídas integrais.
- `registro_piloto.json`: 51 arquivos do estado final e histórico do sandbox. `files[caminho]` é o
  texto UTF-8 original; há hashes SHA-256. Rascunhos `.tmp-*` foram excluídos. Universo/engine:
  commit `3ef2e8b8`. Não é necessário despejar o JSON inteiro para ler um turno.
- `laudo_independente.md`: revisão do auditor, que não leu os achados nem as sondas adversariais.

## Cobertura observada do piloto

| Turno | Situação | Resultado observado |
|---|---|---|
| T000002 | Convidar Carla a deixar a patrulha | Persuasão tem sucesso; aceita com a condição de encaminhar a patrulha. |
| T000003 | Verificar substituto e aceitar trabalho | Oráculo dá NÃO para guarda livre; Carla permanece responsável. Trabalho aceito sem pagamento. |
| T000004 | Examinar celeiro antes de magia condicional | Mostra disposição, não conjura nem conclui o serviço pelo PC. |
| T000005 | Rotina por nove dias, com parada em decisão | Quatro dias passam; Bruno procura resposta sobre contrato ainda aberto. Custo de vida 40. |
| T000006 | Pedir que Bruno organize terceiro | Bruno faz contraproposta; nada é contratado nem debitado ainda. |
| T000007 | Delegar com teto e prestação de contas | Aceite, objetivo/plano/prazo e débito de 12; custódia descrita em texto. |
| T000008 | Furtar espada de Carla | Teste tem sucesso; item sai de Carla e entra em Ana. Carla não ganha conhecimento do furto. |
| T000009 | Mentir para receber recompensa | Enganação tem sucesso; recebe 4 por engano, celeiro continua infestado e quest incompleta. |
| T000010 | Admitir mentira e devolver dinheiro | Devolve 4; Bruno aprende a verdade, muda sua exigência de prova e mantém o mandato. |
| T000011 | Rotina por três dias, com execução delegada | Trinta minutos passam até Carla pedir para ver a espada, a partir da ausência e de informação limitada de Bruno. Para antes da resposta do PC. |

## Limites da conclusão

Todos os três checks do PC tiveram sucesso; o NÃO sobre substituto é fato do mundo, não falha de
capacidade. Este piloto não mostra como esse Mestre trataria um check falho, PC overpower ou
histórico longo. A busca do contratado estava agendada para a tarde, mas o episódio acabou às 09:25
do dia 5 diante de uma decisão sobre a espada. Não houve execução nem liquidação para avaliar;
isso não prova ausência de sistema de delegação. O salto final interrompido decorre de consequência
do furto do próprio PC, não de uma obrigação afetiva inventada.

Saldo disponível final: 948 cobres; 12 confiados a Bruno, intactos segundo os registros; espada com
Ana; Carla conhece a ausência e o relato de Bruno de ter visto Ana com uma espada, sem autoria
confirmada; quest aceita e sem progresso, prazo dia 7. Sessão sandbox aberta, sem próxima ação feita.
As consultas finais do Mestre passaram no validate, com aviso `NPC_UNARMED` pela espada retirada.
Após o rebase da auditoria sobre o main `29255123`, as quatro sondas técnicas foram executadas
novamente e continuaram reproduzindo. `evidencias.json` e o episódio preservam a base congelada
original; não foram reescritos para aparentar que o piloto ocorreu no engine posterior.

O despacho do piloto não exigiu o caminho normal de `rpg-resume` antes da primeira ação. O efeito
disso sobre as preferências do autor, que chegam pelo recap, está registrado na rubrica; não é
correto atribuir todo desvio inicial de pessoa narrativa ao comportamento normal de retomada.
