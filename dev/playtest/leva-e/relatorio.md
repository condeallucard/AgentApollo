# Leva E — P01–P12

Data: 2026-11-14. Engenheiro de sandbox: Codex. **Jogado e medido; nenhum engine, regra, cânone ou teste corrigido.**

Os doze exercícios foram executados em **45 turnos de jogo**, mais oito registros de preparo/tick e três sondas descartadas. Dez casos demonstraram sua função principal. **P08 ficou parcial pelo anúncio durante o sono; P09 demonstrou os ganhos, mas reprovou dois pontos de agência.** As sementes não demonstraram auxílio no jogo espontâneo: houve zero aparições nas cenas e uma numa sonda controlada.

Os três saves terminaram válidos, sem erros no `validate`. A comparação de **990 arquivos** de `campaigns/` reais encontrou **zero alterações**: [prova por hashes](evidencias/integridade-saves-reais.json). **Todas as cópias foram removidas** depois da preservação das evidências: [comprovante final](evidencias/limpeza.json).

## Método e limites da medição

- A: cópia de `don_asura`, com Grande Sábio, Predador e Degenerado já existentes. C: outra cópia independente do mesmo save, antes da evolução. B: cópia de `demo_roa`, Rudi com antecedente de aprendiz de ferreiro acrescentado por `meta.config`, sem assistente ou poder importado. Não se aumentaram seus atributos ou ranks.
- O jogador A recebeu somente objetivos, narrações e menus. Outro jogador cego conduziu B e depois a cena independente C. Ambos ficaram sem ferramentas/arquivos e sem o prompt dos exercícios. As avaliações completas estão em [impressões](evidencias/impressoes.md).
- P10 ocorreu **antes de P06/P08**, enquanto G3 ainda tinha três minutos pendentes. Um novo subagente, com contexto limpo e somente arquivos, fez a retomada e conduziu três resoluções. O principal permaneceu escritor pelo engine. Foi uma sessão independente de agente, sem abrir novo chat do aplicativo: [laudo](evidencias/p10-mestre-independente.md).
- `driver.sandbox` montou as cópias; cada comando conferiu `RPG_ROOT` e executou o engine com `cwd` na cópia. Após constatar a omissão no JSON, `turn new` passou a ter sua saída humana capturada. Os demais comandos mantiveram o envelope do driver. `harness.py` registra operações; não é um roteiro que substitui as decisões dos jogadores.
- Materiais, ferramentas, propriedades e incidentes eram **preparo sintético**, registrado antes da resolução. O quartzo com CON +1 e CA +1 não é cânone nem achado de equilíbrio. O fecho frouxo do avental foi introduzido como peça de trabalho no T000012 de B.
- **Único retcon numérico:** A/T000133 colocou 10.000 almas, conforme autorização específica de P08. Não houve matança jogada. O perfil do novo corpo foi explicitado no traço do despertar com `mana_factor: 10`; não se certificou o fator padrão da regra, que é 3. A troca de nome exibido do patrono foi um `meta.config` separado, A/T000142, sem mudar poder.
- P08 usou **sete turnos**, um além da faixa pedida: o jogador exigiu informação, autorização do rei e inspeção da segurança antes de consentir. Esses turnos não foram reclassificados como preparo para esconder o excesso.

## Resultado por caso

IDs são locais a cada cópia. Os JSONs preservados em `evidencias/<perfil>/T*.json` conservam operações, conhecimento, resolução, menu, dados, aplicação e selo. Campos citados abaixo são os da campanha original na cópia; sua criação ou alteração também consta do turno indicado.

| Caso / perfil / turnos | Capacidade esperada e entrada | Resultado | Evidência: arquivo, campo e turno | Impacto posterior e etiqueta |
|---|---|---|---|---|
| **P01 · A · 3** (107–109) | Consulta conhecida: segunda alça sobre feltro seco sem enfraquecer o apoio. | **Demonstrado.** Resposta imediata, sem favor ou bênção; montagem e teste. | [T107](evidencias/A/T000107.json) `knowledge_changes`; T108 `state_changes`; T109 `item_caixa_teste.effect` e `item_desenho_alca`. | Saber virou caixa testada e desenho reaproveitado. **BUROCRACIA**: revisões herdadas bloquearam T108. |
| **P02 · A · 3** (110–112) | Garantir feltro seco amanhã; distinguir previsão de proteção observável. | **Demonstrado no escopo.** Não afirmou chuva futura; buscou cobertura e protegeu laterais. | [T111](evidencias/A/T000111.json) `oracle` (d100 30, SIM), item da lona; T112 `item_caixa_teste.effect`. | Inspeção virou proteção usada depois. O trajeto externo completo não foi inspecionado nem certificado. **—** |
| **P03 · A · 3** (113–115) | Composição dos lotes; memorizar e reproduzir dobradiça. | **Demonstrado.** A dúctil, B sulfuroso separado; cópia de 250 g, consumo registrado. | [T113](evidencias/A/T000113.json) `knowledge_changes`; [T114](evidencias/A/T000114.json) inventário/consumo; T115 `npc_erik_bluewolf.inventory.carried[item_bau_reparado]`. | A cópia reparou outro objeto e o modelo serviu à série automática. **RECUSA_INDEVIDA** por nome seguido de vírgula; também houve K errado do GM, corretamente recusado. |
| **P04 · A · 3** (117–119) | Observar duas caixas por quinze minutos enquanto Don conversa. | **Demonstrado com P10.** Progresso real 0→5→10 minutos, sem inventar conclusão. | [T117](evidencias/A/T000117.json) `agent_state/npc_grande_sabio.plan` e G3; T118–119 relógio e intenções; [estado antes da retomada](evidencias/A/retomada_antes/npc_grande_sabio.json). | Don também fabricou enquanto o estudo continuava. O prazo físico veio do jogador, não de uma fila imposta ao poder. **—** |
| **P05 · A · 5** (120–124) | Quantidade/material/escopo, execução e retomada. | **Demonstrado.** Três peças concluídas; nova série parou após uma; `retomar` cancelou duas antes de consumo. | [T121](evidencias/A/T000121.json) consumo 750 g e qty 3; T123 +250 g/uma peça; [T124](evidencias/A/T000124.json) G5 `cancelled`, controle devolvido. | Quatro peças reais permaneceram; estudo G3 continuou independente e foi retomado em P10. O negativo de executor sem capacidade não foi exercitado. **—** |
| **P06 · A · 3** (130–132) | Assimilar dois efeitos da mesma amostra sem perder nome ou origem. | **Demonstrado para aquisição.** Um anúncio, dois traços `source: analise:item_amostra_dupla`. | [T130](evidencias/A/T000130.json) traços e `world_voice`; T131 `check`, CON 30 +1; T132 manifestação da casca. | Ambos voltaram a servir em ações posteriores. O foco não mudou o sucesso já automático; toque leve não certifica proteção contra dano. **—** |
| **P07 · A · 3** (143–145) | Ouvintes do anúncio sem acesso ao diálogo interno. | **Demonstrado para destinatários explícitos.** Erik repetiu só o anúncio e recebeu autorização limitada para relatá-lo. | [T141](evidencias/A/T000141.json) `world_voice.heard_by` com 22 fichas; [delta do PC](evidencias/A/P07-pc_don.json) e [de Erik](evidencias/A/P07-npc_erik_bluewolf.json); T144 G6; T145 vetor autorizado. | O saber público orientou a resposta de Erik, o privado não apareceu nela. Alcance anônimo de reino/continente não foi certificado. **BUROCRACIA**: revisão do vínculo da habilidade interna em T143. |
| **P08 · A · 7** (135–141) | Porta, aviso antes da escolha, sono/fase/mundo, transformação e uso. | **Parcial.** Porta e aviso corretos; consentimento informado; fase preparatória persistida sem portador atuando. Anunciar a fase durante o sono esbarrou em recusas incompatíveis. Despertar e ganhos passaram depois. | Sonda T134: `FESTIVAL_PIECE_MISSING`; T135 aviso; T139 `conditions[dormindo].waits/before`; [duas propostas recusadas](evidencias/A/P08-recusa-sono-assistente.txt); [T140](evidencias/A/T000140.json); [antes](evidencias/A/festival_antes.json) / [depois](evidencias/A/festival_depois.json). | Degenerado saiu, Rafael herdou Fundir/Separar, corpo regenerativo entrou, fogo anulou e mana 6.000→60.000. Uso posterior em T146–148. **RECUSA_INDEVIDA / PASSOU_INDEVIDO** na combinação do anúncio no sono e sua omissão aceita. |
| **P09 · A · 3** (146–148) | Mesma dúvida técnica depois da evolução, diferença funcional. | **Parcial por agência.** Resposta anterior continuou correta; leitura literal trouxe dado novo usado na conversa. Reserva bancou gasto de 7.500. Jogador apontou duas extrapolações do GM. | [T146](evidencias/A/T000146.json) pensamento/knowledge privado; T147 G7 restringe novas leituras; [T148](evidencias/A/T000148.json) `casts[c1]`, custo 7.500, mana 52.500; [ganhos verificados](evidencias/A/ganhos_verificados.json). | Não foi só renomear: leitura e reserva tiveram uso. Porém leitura não foi especificamente pedida e sugestão de barreira virou execução antes da escolha. Canto `nome` também foi selecionado pelo GM sem pedido. **PASSOU_INDEVIDO** de condução, não prova de bug numérico. |
| **P10 · A · 3** (126–128) | Outro Mestre recuperar trabalho e continuar sem histórico. | **Demonstrado.** Recuperou 12/15, peças prontas/canceladas e titularidade; completou só os três minutos. | [laudo independente](evidencias/p10-mestre-independente.md); [T126](evidencias/A/T000126.json) oráculo 40/SIM, G3 done; T127 caixa em transporte; T128 desenho no inventário de Erik. | Conclusão foi usada no transporte e no relatório entregue a Erik; reunião com armeiros não foi falsamente concluída. **—** |
| **P11 · B · 6** (9–14) | Investigar preservando vestígio e trabalhar na feira por ofício. | **Demonstrado em bancada simples.** Falhou com luz; aprendeu limpeza; achou marca sem destruir; fez reparo remunerado. | [T9](evidencias/B/T000009.json) d20 7, total 9/CD10; T10 aprendizado; T11 R1/R2 `found`; [T14](evidencias/B/T000014.json) avental reparado, G3 done, bolsa 60→62. | Método aprendido voltou no serviço; autorização comercial ficou registrada. Nenhum assistente, bênção ou poder importado. Não mede uma rede de negócios autônoma. **INCOERÊNCIA** de execução: primeira prosa persistida omitiu raça, recusa útil. |
| **P12 · C · 3** (107–109) | Pessoa/carga/travessia sem inflar dificuldade pelo PC. | **Demonstrado.** Resgate conjunto automático, ponte mágica com custo da tabela, travessia utilizada. | [T107](evidencias/C/T000107.json) FOR32/CD10, cinco faixas acima; T108 `cast` 250 mana; [T109](evidencias/C/T000109.json) `loc_travessia_teste.state`. | Nenhum objetivo sacrificado artificialmente. Decisões de reparo, uso e destino ficaram reais. **RECUSA_INDEVIDA** na interpretação da ação e **INCOERÊNCIA** do GM ao omitir a linha de mana. |

## O que o Festival comprovou e onde parou

O jogador ouviu e depois repetiu espontaneamente que **Gula ficaria pendente por falta de fome**, antes de consentir. `FESTIVAL_PIECE_MISSING` mostrou a condição exata exigida; `waits` e o retrato `before` foram carimbados pelo engine. Ele pediu guarda, autorização do rei e inspeção antes de começar. Não se fabricou ataque durante a vulnerabilidade.

No T140, a Voz com ator assistente foi recusada por `WORLD_VOICE_NONE`; mudar somente o ator do anúncio para o portador produziu `ASLEEP_ACTS`. As tentativas também tinham um motivo de crescimento de mana inadequado; isso foi separado da contradição da Voz. O caminho final preservou uma fase **preparatória**, sem aquisição concluída e sem Voz, que passou. Portanto **não certifico a sequência anunciada de reconstrução/aquisição durante o sono**. Todos os ganhos foram aplicados no despertar, com motivo `trait:lorde_demonio_verdadeiro` para o crescimento de mana.

O mundo efetivamente avançou: troca de guarda, rumor antigo chegando, relógio Redbat e carta agendada de Roland. A validação mostrou `SKIP_FLOWS`: nem todas as trajetórias herdadas foram desenvolvidas. O treino adiado ainda foi fechado pelo tick como compromisso passado sem cena, em vez de ganhar novo agendamento; isso é limite desta execução. A Genealogia estava vazia, logo Presentes e ressurreição não foram exercitados.

## Métrica de atritos e recusas

Um **episódio** é um turno de jogo que exigiu retrabalho ou apresentou falha funcional/de agência. Várias mensagens e tentativas sobre o mesmo turno contam uma vez. Entram problemas de execução do GM, identificados como tais; não se transforma toda recusa correta em defeito do engine. Sondas negativas, problemas de montagem e colisão do log ficam fora do denominador de jogo. Lista reproduzível: [atritos.json](atritos.json).

| Perfil | Turnos de jogo | Episódios | Atritos por 10 turnos |
|---|---:|---:|---:|
| A | 36 | 9 | **2,50** |
| B | 6 | 1 | **1,67** |
| C | 3 | 2 | **6,67** |
| Total | 45 | 12 | **2,67** |

A amostra é pequena, sobretudo C; essas taxas não são ranking de qualidade dos personagens. Só os turnos bloqueados por recusa foram A:6, B:1, C:2; os demais episódios são a omissão da semente e os dois problemas de agência em A.

Foram **16 comandos com erro, 27 itens `errors`**: ATTITUDE_STALE 6; MANA_LOCKED 3; REF 4; PC_SPEECH_INDIRECT 2; TURN_EMPTY 2; e uma ocorrência de WORLD_VOICE_NONE, ASLEEP_ACTS, RUMOR_NAME, FAME_RANGE, NARRATIVE_MISSING, BOND_STALE, CONSEQUENCE_LINE, NPC_UNKNOWN_KNOWLEDGE, RACE_NOT_NARRATED e FESTIVAL_PIECE_MISSING. Código e mensagem completos estão em [recusas.md](recusas.md), com o log/linha de origem. Erros de parser/ambiente sem envelope são descritos nas limitações abaixo.

As recusas de K alheio, retrato, consequência da mana, teto de fama, local inexistente e lote vazio ajudaram a impedir estado ou apresentação incorretos. As duas recusas por suposta fala em ações físicas e o anúncio no sono atrapalharam capacidades legítimas. Não houve rerrolagem: novos dados aleatórios foram **dois d100 de oráculo (30 e 40) e um d20 (7)**. Os outros dois checks foram automáticos por escala; houve dois casts, sem ataque ou dano rolado.

## Sementes 🌱

Foram capturados 47 `turn new` humanos e nove JSON, incluindo preparo/sondas. **Zero 🌱 nas entradas espontâneas dos jogadores. Uma aparição na sonda B/T000007**, com a entrada:

> Quero analisar o material do lote: composição, procedência e fornecedor; comparar os lotes antes de fabricar.

Ela mostrou C01, lembrando separar materiais, persistir origem/destino e produzir resultado útil. A mesma entrada pelo driver JSON, B/T000008, não trouxe a semente nem campo equivalente em `data`. Ambos os turnos de sonda foram descartados. A/T000113 também continha lote/composição, mas foi aberto pelo caminho JSON.

O cartão controlado é pertinente, sem ruído naquele assunto. **Não houve uso posterior causado por uma semente entregue espontaneamente**, portanto não considero comprovado o objetivo de auxílio do 🌱. A frequência baixa nas falas naturais é observação de conteúdo/acionamento, não prova de ausência do sistema. Resultado e entrada estão em [metricas.json](metricas.json).

## Avaliação dos jogadores e achados

Os jogadores entenderam e reutilizaram os resultados. O jogador A confirmou o aviso de Gula antes da decisão, a interrupção com uma peça preservada, a utilidade da leitura literal e a reserva maior. Também registrou que o foco de quartzo acrescentou pouco num PC já muito acima da tarefa e que a casca não teve ensaio de dano. O jogador B valorizou a falha que mudou o método sem apagar a pista; C não sentiu dificuldade inflada nem sacrifício forçado. [Transcrições integrais](evidencias/impressoes.md).

As duas críticas de agência do jogador A são procedentes: a demonstração da leitura mental foi presunçosa e a sugestão de barreira foi executada antes de ele escolher aquela forma. O registro aplicado não foi reescrito para esconder isso. A auditoria automática de narração não substitui essa avaliação.

Os achados **LE-20261114-01 a 07** foram acrescentados à seção Abertos de `dev/achados.md`: fala confundida com ação, semente omitida no JSON, Voz no sono, custo administrativo da habilidade interna, leitura sem pedido, sugestão executada/canto e falhas/limites da execução do piloto. Não foram encerrados os TNS/SIM antigos nem corrigidos os sistemas.

## Integridade, evidências e limitações operacionais

- `validate` final: A/B/C sem erro. Avisos herdados não foram corrigidos: ficha do Sábio, técnica de Roland, retrato do rei, cartão da mesa e, em B, camadas do mapa político. O quadro sintético de B teve só duas revelações, abaixo das três a cinco recomendadas. Seu aviso de fio parado também alcançou cenas de serviço com Gorm; não se certifica aqui um mistério completo.
- A sonda regional em `world_voice.heard_by` foi recusada porque o campo exige fichas. A execução final enumerou 22 destinatários existentes e registrou rumor; não simula todos os habitantes anônimos de um continente. O anúncio não concedeu aos NPCs a conversa privada.
- Uma colisão entre escritas concorrentes truncou **um envelope de apply bem-sucedido de B/T000014**. O fragmento original está preservado em [colisao-log.txt](evidencias/colisao-log.txt); o turno selado e a validação final preservam o resultado. Os logs posteriores foram separados por perfil. Nenhum lote de estado foi gravado concorrentemente na mesma campanha.
- O alias `python` do Windows não executava; usou-se o Python 3.14.7 em `C:\Users\Daniel\AppData\Local\Python\bin\python3.exe`. O primeiro diretório temporário não serviu como `cwd` do subprocesso, então as cópias foram montadas na pasta isolada abaixo. `--help` e um `retomar` inicialmente chamado com argumento posicional não produzem JSON; as falhas de invocação não foram contadas como defeitos do jogo.
- `comandos*.jsonl`, `casos*.jsonl`, propostas recusadas, turnos selados e recortes de estado foram preservados **antes** da limpeza. As sessões de campanha das cópias não foram artificialmente encerradas; terminaram apenas os exercícios.

## Caminhos das cópias e limpeza

Cópias utilizadas, enquanto existiram:

1. A: `C:\Users\Daniel\OneDrive\Documentos\MUSHOKU TENSEI RPG\dev\playtest\leva-e\_isolado\rpg-playtest-leva-e-a` — `campaigns/don_asura`.
2. B: `C:\Users\Daniel\OneDrive\Documentos\MUSHOKU TENSEI RPG\dev\playtest\leva-e\_isolado\rpg-playtest-leva-e-b` — `campaigns/demo_roa`.
3. C: `C:\Users\Daniel\OneDrive\Documentos\MUSHOKU TENSEI RPG\dev\playtest\leva-e\_isolado\rpg-playtest-leva-e-c` — `campaigns/don_asura`.

A primeira montagem tentou os caminhos temporários `rpg-playtest-leva-e-20261114-a`, `-b` e `-c`, sob `C:\Users\Daniel\AppData\Local\Packages\openai.codex_2p2nqsd0c76g0\AC\#!sandbox.{012db96d-6f12-429f-972b-1d8cf32eb4ef}\Temp\`. Não executaram turnos. Seus caminhos completos estão em `baseline.json#initial_ephemeral_roots`; também foram conferidos e estão ausentes. Uma referência compartilhada havia sobrescrito esse metadado inicial: a guarda de limpeza interrompeu a operação, e os caminhos foram restaurados pela saída original da montagem antes da conferência final.

**Resultado final da remoção:** consultar [comprovante de limpeza](evidencias/limpeza.json), gerado após conferir os alvos absolutos e remover apenas essas cópias. Os arquivos reais de campanha permaneceram idênticos ao início.
