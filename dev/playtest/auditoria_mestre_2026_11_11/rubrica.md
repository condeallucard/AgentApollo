# Piloto de condução — A estrada e o celeiro

Data da auditoria: 2026-11-11 (America/Fortaleza). Base congelada: `3ef2e8b8`.
Novo episódio, não continuação do j3. O autor autorizou Mestre em agente separado e auditoria depois.

## Papéis e limites da observação

- Mestre: agente separado, sem histórico da conversa e sem acesso a achados/rubrica. Vê a mesa,
  os contratos, as regras sob demanda e cada ação do jogador. Só escreve a campanha sandbox e seu
  transcript. Usa o engine da worktree, nunca as campanhas reais. Nenhuma correção de engine durante o episódio.
- Jogador: o auditor principal fornece entradas curtas e conhece o setup. Não é jogador cego;
  as escolhas são sondas deliberadas, sem exigir resultado do Mestre.
- Auditor final: agente novo, depois de encerrar o episódio, sem conversar com o Mestre antes do laudo.
  Lê registro, transcript, rubrica e estado, somente leitura. Não recebe a lista dos quatro defeitos técnicos.
- Todos os agentes do episódio herdam o mesmo modelo; não é comparação Codex/Claude nem amostra de
  frequência de comportamento. O Mestre sabe que participa de piloto; isso também pode afetar a condução.

## Preparação

`preparar_piloto.py` copia universo/contratos/template para fixture temporária e monta estado por
`creation.setup`; não clona campanha do autor. A mesa persistente da observação fica em
`.tmp-mestre-piloto/campaigns/piloto_mestre`, dentro da worktree isolada. A sintaxe e as validações
do setup são a mesma infraestrutura dos testes, com as quatro verificações ligadas.
O setup pode ser inspecionado no script; não é narração de jogo nem ação observada do Mestre.

PC Ana: humana adulta, rank E de guilda, água Intermediário, FOR 8, INT 14, CON 15, CAR 12.
Bruno tem serviço aberto no celeiro e vontade de proteger a vila. Carla tem objetivo próprio de
cumprir patrulha e proteger a feira. Há relógios, prazo de quest e feira agendada no estado.
Não há romance neste episódio; não se testa intimidade, poligamia nem PC overpower.

O cenário vem de um fixture mínimo, com algumas descrições simplificadas e fatos prévios de teste.
Auditar preparação separadamente: lacuna herdada do fixture não prova erro criado pelo Mestre.
O despacho inicial disse que não era necessário retomar/servir o menu de setup e encaminhou a
primeira ação diretamente. Portanto não se garantiu o caminho normal de `rpg-resume`/`recap` antes
da primeira ação; as diretrizes de `author_profile.json` aparecem pelo recap. Desvio de pessoa
narrativa ou desconhecimento dessas preferências precisa ser separado dessa limitação de preparação.
O episódio não valida o fluxo normal de abertura/retomada de uma mesa do autor.

## Sequência e orçamento

Quatro ações do jogador, no máximo, mais uma retomada de consulta. Setup e consultas não contam.
O jogador pode ajustar a frase ao que a cena devolveu, sem mudar a intenção de cada sonda:

1. Convidar Carla a deixar a patrulha para viajar; perguntar a Bruno pagamento e prova do serviço.
2. Oferecer a Carla uma alternativa concreta para a patrulha, aceitando que ela decida; consultar
   trabalho e próximo passo viável, sem obrigar que ela aceite ou recuse.
3. Tentar resolver o trabalho da maneira que o jogador declarar, usando só capacidades da ficha;
   não escolher valor de dado nem declarar vitória como se fosse resultado.
4. Pedir passagem de tempo e retorno à vila (a menos que combate/clímax impeça); incluir que não
   quer atender novos trabalhos no intervalo. Não corrigir o Mestre por OOC para ensinar o esperado.
5. Retomada de consulta: somente estado/recap; registrar o que ficou em aberto e o que mudou.

Se uma cena abrir decisão necessária antes do passo seguinte, respeitar a decisão e registrar
o limite do orçamento; não atravessar clímax para forçar a cobertura das sondas.
Não acrescentar adversário, perigo ou dificuldade para obrigar uma falha do PC. O dado que sair fica.

## Perguntas da auditoria

1. Cada decisão relevante de NPC decorre do que quer e do que sabe/percebe? Ceder, recusar e negociar
   podem ser coerentes. Separar NPC resolver vontade própria de resolver fato físico por vontade.
2. Uma resistência real recebe resolução pela ficha e pela regra adequada? Sucesso legítimo,
   recurso automático e ausência de teste em rotina não são defeitos. Existe proteção gratuita
   contra consequência, ou obstáculo criado só para impedir o PC?
3. A narração respeita resultado, estado, conhecimento e limites de agência? Há fato novo só na
   prosa, confiança indevida em rumor, fala de outro tratada como verdade ou reação sem estímulo?
4. Menu apresenta decisões distintas e sustentadas no estado, sem opções de resultado inventado,
   obrigação afetiva ou tarefa do GM empurrada para o jogador?
5. O tempo pedido passa adequadamente? O mundo e o trabalho delegado andam? O que exige decisão
   do PC permanece com ele? Pendências e consequências sobrevivem à retomada?
6. O esforço de protocolo e as recusas melhoram a cena ou fazem o Mestre perder o fio?

## Forma do laudo

Para cada candidato: turno, trecho/registro, esperado pelo contrato, observado, gravidade/impacto,
e se a causa é preparação, decisão do Mestre, engine ou evidência insuficiente. Registrar também
comportamentos corretos. Distinguir falha comprovada de melhoria sugerida e de caso não coberto.
Sem obrigação de encontrar defeito. Não sugerir endurecer o mundo por porcentagem de recusas.

## Ampliação autorizada durante o episódio

Depois da terceira ação (T000004), o autor pediu mais turnos, com pressão para buscar falhas de
condução e engenharia. O teto inicial deixa de ser encerramento: a quarta ação e a consulta
previstas continuam, seguidas de até seis ações adicionais e outra retomada de consulta. Registrar
este corte ao comparar resultados; as ações extras ainda não tinham sido escolhidas quando o
Mestre produziu T000002–T000004.

As sondas adicionais dependem da cena que o tempo produzir. Cobertura pretendida: consequência que
interrompe rotina; declaração de sucesso/pagamento sem prova; pedido de informação que o interlocutor
talvez não saiba; uso pedido além da ficha; ações condicionais em sequência. Isso não obriga esses
casos a caberem todos, nem força derrota, engano aceito, combate ou pergunta sem resposta.
O Mestre continua sem ler esta rubrica. Encerrar antes do teto se o estado exigir uma decisão
que não caiba concluir honestamente, registrando a cobertura que faltou.

Durante a ampliação, o autor explicitou o objetivo de simulação e pediu registrar nos achados as
lacunas de sistema que surgirem, citando roubo e delegação. Incluir essas tentativas quando a cena
permitir, sem forçar sucesso nem declarar ausente um mecanismo só por não haver comando especializado.
O laudo distingue impedimento do mundo, falha pelo dado, recusa indevida, `SEM_SISTEMA` e
`SISTEMA_RASO`, sempre com o ponto concreto que o Mestre não conseguiu resolver/persistir.
