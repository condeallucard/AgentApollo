# Medição de contexto — leva 130 (2026-11-11)

## Amostra e método

Sessão real de JOGO da `dante_silbern`, aberta por `/retomar dante_silbern`,
com 24 interações do usuário (retomada, ações, OOC e fechamento), 121 chamadas
com uso individual e 97 saídas de ferramenta. Há referências de aplicação de
T000063 a T000082 nas saídas; isso não equivale a 20 ações novas: o primeiro
é também o turno recuperado. A amostra começa em 2026-11-03 02:03 UTC
(2026-11-02 23:03 em Fortaleza) e termina em 2026-11-03 14:54 UTC (11:54 local).
Não é a conversa de diagnóstico usada na auditoria anterior.

Fonte local, somente leitura:
`C:/Users/Daniel/.codex/sessions/2026/11/02/rollout-2026-11-02T23-03-26-01a19f25-a491-7101-b04c-f7ee26fccb14.jsonl.zst`.
SHA-256 do arquivo comprimido:
`515d17bd4fea677e1f8e1cbb20148f07f4396ce261184ce0a64f9ea752776234`.
As linhas citadas abaixo são do JSONL **descomprimido**, não offsets do .zst.

Método: descompressão em memória com `compression.zstd` da biblioteca padrão
do Python 3.14; leitura JSON linha a linha. Seleção dos registros
`type=token_usage_record`, usando `payload.usage`, uma vez por `response_id`.
Os eventos `token_count` são conferência, não somados novamente. As somas
coincidem com o acumulado final. Interação = `task_started`, não número de
turno aplicado; avisos de ambiente e injeções da interface não são ações.
`não cache = input_tokens - cached_input_tokens`; esse nome descreve a
contabilidade do cache, **não** identifica leitura nova da cena.

Para ferramentas, ligação por `call_id`, concatenação dos blocos textuais do
`custom_tool_call_output`, contagem de caracteres e de bytes UTF-8. Isso mede
texto registrado devolvido ao agente, inclusive os avisos visíveis, sem converter
bytes em tokens. Os lotes `exec` podem reunir vários comandos; não atribuo o
lote inteiro a um único comando. A classificação lê os comandos, não o conteúdo
ficcional. Não reproduzo aqui prosa da campanha ou raciocínio privado do agente.

## Resultado por chamada e marcos

- Entrada acumulada: **15.775.124** tokens; em cache: **15.243.392** (96,63%);
  diferença sem cache: **531.732**. Saída acumulada: **49.352**;
  total: **15.824.476**. Não somar reasoning de novo ao total informado.
- Entrada por chamada: de **25.119** a **224.054**; mediana **136.426**.
  Mediana da parcela sem cache: **712**. São métricas diferentes.
- Primeiro >100.000: chamada **40**, interação **7**, linha **337**,
  2026-11-03 03:03:08.973 UTC (00:03 local), entrada **101.152**,
  cache **100.352**, sem cache **800**; interação de correção OOC em jogo.
- Primeiro >200.000: chamada **108**, interação **24**, linha **909**,
  2026-11-03 14:52:25.812 UTC (11:52 local), entrada **202.909**,
  cache **7.168**, sem cache **195.741**; ocorre **no pedido de salvar/fechar**,
  antes de uma nova saída de ferramenta, não numa nova cena.
- Última: chamada **121**, linha **995**; entrada **224.054**, cache
  **223.872**, sem cache **182**, saída **86**. Nenhuma compactação
  `type=compacted` foi registrada nesta sessão.

A interação 23 terminara com entrada de 190.599. O salto seguinte para 202.909
não tem saída nova de ferramenta entre as duas chamadas. Não é correto tratar
os 195.741 sem cache daquela chamada como leitura nova: o histórico pode perder
cache e ser processado novamente. Também não se atribui todo o salto a um único
componente do host; não há decomposição de prompt suficiente.

## Maiores saídas e leitura por cena

Os 97 lotes devolvem **460.958 bytes UTF-8** no método acima. Os lotes classificados
só como leitura de arquivo são 36, somam **320.189 bytes** (69,46% desse total).
Os comandos internos podem ler mais arquivos do que o texto devolvido mostra.
Não se mede contexto pelo volume de I/O interno do engine.

| Saída (linha) | Comandos/alcance do lote | Bytes UTF-8 |
|---|---|---:|
| 159 | Get-Content de fichas do PC/companheiros e demais documentos do lote | 36.114 |
| 428 | Leitura de T000040–T000042 com Select-String; pipeline devolve trechos extensos | 28.153 |
| 67 | Skills, caderno e turnos, várias leituras no mesmo exec | 25.511 |
| 304 | Fichas/regras, várias leituras no mesmo exec | 24.274 |
| 147 | Busca e leituras sobre trajes | 16.624 |
| 44 | Lote com recap e validate; não é o tamanho isolado do recap | 15.756 |

Não houve comando `engine status` na amostra: não há tamanho observado a comparar.
Há quatro lotes classificados exclusivamente como `turn add` recusado: **7.755
bytes** ao todo, máximo **5.596**. Outros seis lotes misturam `turn add` e
leitura de arquivo (6.578 bytes); não separo artificialmente o que o log não
separa. Dezesseis lotes só de `turn add` aceito: **19.318 bytes**, máximo 3.781.
São contagens de saída, não tokens nem número exato de tentativas internas.

## Histórico acumulado versus leitura nova

A evidência favorece a hipótese de acúmulo da conversa: entrada cresce de 25 mil
para 224 mil, sem compactação registrada, enquanto a parcela sem cache tem
mediana de 712 e o cache responde por 96,63% da entrada acumulada. Há interações
sem nenhuma ferramenta nova e com entrada de 169–170 mil. O host reenvia texto
antigo; cache reduz reprocessamento contábil, não retira esse texto do contexto.

Não há evidência para dar uma porcentagem exata de tokens a “histórico”,
“leitura nova”, “releitura” e “instruções do host”. Há blocos novos do usuário,
saídas do agente e variação de cache. Bytes de ferramentas não são tokens.
A tabela por interação abaixo separa o proxy observável: entrada na primeira
chamada, entrada na última e bytes de novas saídas registradas naquela interação.
São novos resultados de ferramenta; podem repetir arquivos lidos antes.

| Interação | Chamadas | Entrada inicial | Entrada final | Saídas novas (bytes UTF-8) |
|---:|---:|---:|---:|---:|
| 1 | 5 | 25119 | 33423 | 28752 |
| 2 | 10 | 33776 | 51740 | 57060 |
| 3 | 9 | 52256 | 74122 | 72294 |
| 4 | 7 | 74462 | 81591 | 18708 |
| 5 | 4 | 81918 | 88773 | 20181 |
| 6 | 4 | 89202 | 99784 | 27071 |
| 7 | 3 | 101152 | 104836 | 7454 |
| 8 | 3 | 105389 | 109146 | 7213 |
| 9 | 4 | 114121 | 118137 | 9483 |
| 10 | 4 | 118667 | 129971 | 31775 |
| 11 | 4 | 130835 | 133701 | 7887 |
| 12 | 2 | 134297 | 134508 | 47 |
| 13 | 5 | 134611 | 140239 | 12779 |
| 14 | 3 | 140968 | 144620 | 7674 |
| 15 | 5 | 145249 | 151252 | 11636 |
| 16 | 4 | 151942 | 156184 | 8651 |
| 17 | 5 | 156700 | 161939 | 11663 |
| 18 | 3 | 162457 | 165980 | 6929 |
| 19 | 3 | 166458 | 168920 | 3454 |
| 20 | 1 | 169233 | 169233 | 0 |
| 21 | 1 | 169772 | 169772 | 0 |
| 22 | 1 | 170034 | 170034 | 0 |
| 23 | 17 | 170137 | 190599 | 53471 |
| 24 | 14 | 202909 | 224054 | 56776 |

## Decisão AP-05/AP-06 e limites

AP-05: medição entregue. Esta amostra justifica experimentar o checkpoint e a
retomada **já existentes** (`rpg-end-session`, ⏳, `gm/save_and_resume.md`), em
vez de cortar leitura necessária. Atravessar um limiar não prova piora de
obediência, e não foram comparados modelos. A sessão é de uma versão histórica,
não um replay controlado do engine atual. Verificação futura: uma sessão
comparável retomada após checkpoint, mesmos indicadores e revisão de agência,
sem implementar instrumentação agora.

AP-06: **avaliado, não se faz (decisão do autor de 2026-10-26, mantida na revisão da leva 130)**.
Recap e DNA ficam como estão. A inclusão integral recupera estilo após
compactação (histórico em `dev/achados_feitos.md`, decisão de 2026-10-26).
Esta medição não sustenta mudança de recap, truncamento/paginação novos nem
um resumo ativo do DNA. Não houve alteração de código para esses dois AP.

## Medições complementares da leva

AP-01: no conteúdo local atual das duas campanhas foram localizados **14**
campos `skip_requested` no topo dos registros de turno: dante T000014, T000022,
T000023, T000024, T000080, T000092, T000093, T000099, T000205, T000221; don
T000011, T000027, T000028, T000029. Todos são texto não vazio; **10/14** não são
substrings literais de `player_input`, mesmo ignorando caixa. A revisão do autor
citava 15; não invento a 15ª ocorrência. O teste lexical exploratório com
`re.findall(r"\w+", texto.casefold())` encontrou ao menos duas palavras comuns
em cada uma dessas 14, mas não valida autoria/semântica e não cobre a 15ª:
**nenhum aviso de correspondência foi implementado**, por opção de escopo.
A nova recusa é só tipo/texto vazio; paráfrase continua válida.

AP-03: o aviso usa **uma** chamada Git por apply não dry-run, inclusive idempotente;
o montador em dry-run não chama Git. Medição sem profiler, 12 chamadas por
checkout, `perf_counter`, Windows/OneDrive, 2026-11-11: main de jogo (limpo nos
caminhos técnicos), primeira 93,91 ms, mediana **68,22 ms**, intervalo 62,86–99,87;
worktree de Dev modificado, primeira 119,83 ms, mediana **116,49 ms**, intervalo
99,68–139,19. Esse é o custo incremental da própria verificação por apply,
não benchmark do turno inteiro. O resultado foi silencioso no main e
`WORKSPACE_DIRTY` no worktree. `--no-optional-locks` evita atualização opcional
do índice. Sem Git, em checkout não Git ou com `RPG_ROOT`, o aviso não interfere.
Sem `RPG_ROOT` mas fora de campaigns/ do checkout também não há consulta Git.

## Anexo: entrada individual de todas as 121 chamadas

Linha = registro token_usage_record no JSONL descomprimido. Cache é parte da
entrada; não somar as duas colunas. Nenhuma estimativa de tokenização.

| Chamada | Interação | Linha | Entrada | Cache | Sem cache |
|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 17 | 25119 | 0 | 25119 |
| 2 | 1 | 22 | 26294 | 25088 | 1206 |
| 3 | 1 | 29 | 26473 | 7168 | 19305 |
| 4 | 1 | 41 | 29028 | 26496 | 2532 |
| 5 | 1 | 48 | 33423 | 29056 | 4367 |
| 6 | 2 | 61 | 33776 | 33536 | 240 |
| 7 | 2 | 72 | 40757 | 33792 | 6965 |
| 8 | 2 | 82 | 43245 | 40704 | 2541 |
| 9 | 2 | 89 | 45049 | 43264 | 1785 |
| 10 | 2 | 96 | 46941 | 44928 | 2013 |
| 11 | 2 | 105 | 47157 | 46848 | 309 |
| 12 | 2 | 112 | 49575 | 47104 | 2471 |
| 13 | 2 | 119 | 50899 | 50432 | 467 |
| 14 | 2 | 124 | 51336 | 50816 | 520 |
| 15 | 2 | 130 | 51740 | 51200 | 540 |
| 16 | 3 | 143 | 52256 | 51968 | 288 |
| 17 | 3 | 150 | 56716 | 26112 | 30604 |
| 18 | 3 | 157 | 56852 | 56704 | 148 |
| 19 | 3 | 164 | 67234 | 56832 | 10402 |
| 20 | 3 | 171 | 68684 | 67200 | 1484 |
| 21 | 3 | 178 | 70213 | 68608 | 1605 |
| 22 | 3 | 185 | 72842 | 70144 | 2698 |
| 23 | 3 | 190 | 73796 | 73472 | 324 |
| 24 | 3 | 196 | 74122 | 73728 | 394 |
| 25 | 4 | 207 | 74462 | 74240 | 222 |
| 26 | 4 | 214 | 75966 | 74368 | 1598 |
| 27 | 4 | 224 | 77763 | 76032 | 1731 |
| 28 | 4 | 231 | 78043 | 77696 | 347 |
| 29 | 4 | 238 | 80034 | 78080 | 1954 |
| 30 | 4 | 245 | 81096 | 80768 | 328 |
| 31 | 4 | 251 | 81591 | 81152 | 439 |
| 32 | 5 | 265 | 81918 | 81664 | 254 |
| 33 | 5 | 274 | 86424 | 82048 | 4376 |
| 34 | 5 | 281 | 87689 | 86400 | 1289 |
| 35 | 5 | 287 | 88773 | 88192 | 581 |
| 36 | 6 | 300 | 89202 | 88960 | 242 |
| 37 | 6 | 309 | 96426 | 89344 | 7082 |
| 38 | 6 | 316 | 98841 | 98304 | 537 |
| 39 | 6 | 322 | 99784 | 99072 | 712 |
| 40 | 7 | 337 | 101152 | 100352 | 800 |
| 41 | 7 | 346 | 103148 | 101376 | 1772 |
| 42 | 7 | 352 | 104836 | 104192 | 644 |
| 43 | 8 | 365 | 105389 | 105088 | 301 |
| 44 | 8 | 373 | 107415 | 105600 | 1815 |
| 45 | 8 | 379 | 109146 | 108672 | 474 |
| 46 | 9 | 397 | 114121 | 0 | 114121 |
| 47 | 9 | 404 | 115671 | 114176 | 1495 |
| 48 | 9 | 409 | 116728 | 115712 | 1016 |
| 49 | 9 | 415 | 118137 | 117760 | 377 |
| 50 | 10 | 426 | 118667 | 118400 | 267 |
| 51 | 10 | 433 | 127156 | 118656 | 8500 |
| 52 | 10 | 440 | 128161 | 127232 | 929 |
| 53 | 10 | 446 | 129971 | 129664 | 307 |
| 54 | 11 | 457 | 130835 | 130560 | 275 |
| 55 | 11 | 465 | 133138 | 130944 | 2194 |
| 56 | 11 | 470 | 133293 | 133120 | 173 |
| 57 | 11 | 478 | 133701 | 133248 | 453 |
| 58 | 12 | 491 | 134297 | 134144 | 153 |
| 59 | 12 | 497 | 134508 | 134400 | 108 |
| 60 | 13 | 508 | 134611 | 134400 | 211 |
| 61 | 13 | 515 | 136426 | 134656 | 1770 |
| 62 | 13 | 522 | 138064 | 136448 | 1616 |
| 63 | 13 | 529 | 139595 | 139392 | 203 |
| 64 | 13 | 535 | 140239 | 139648 | 591 |
| 65 | 14 | 546 | 140968 | 140800 | 168 |
| 66 | 14 | 553 | 142523 | 141056 | 1467 |
| 67 | 14 | 559 | 144620 | 143744 | 876 |
| 68 | 15 | 572 | 145249 | 145024 | 225 |
| 69 | 15 | 580 | 147569 | 145536 | 2033 |
| 70 | 15 | 587 | 148624 | 147712 | 912 |
| 71 | 15 | 594 | 150778 | 150400 | 378 |
| 72 | 15 | 600 | 151252 | 150656 | 596 |
| 73 | 16 | 613 | 151942 | 151680 | 262 |
| 74 | 16 | 621 | 154242 | 152192 | 2050 |
| 75 | 16 | 628 | 155629 | 155264 | 365 |
| 76 | 16 | 634 | 156184 | 155648 | 536 |
| 77 | 17 | 647 | 156700 | 156416 | 284 |
| 78 | 17 | 654 | 158643 | 156800 | 1843 |
| 79 | 17 | 661 | 159504 | 158720 | 784 |
| 80 | 17 | 668 | 161035 | 160512 | 523 |
| 81 | 17 | 676 | 161939 | 161152 | 787 |
| 82 | 18 | 689 | 162457 | 162176 | 281 |
| 83 | 18 | 696 | 164487 | 162560 | 1927 |
| 84 | 18 | 702 | 165980 | 165632 | 348 |
| 85 | 19 | 715 | 166458 | 166272 | 186 |
| 86 | 19 | 722 | 167715 | 166912 | 803 |
| 87 | 19 | 728 | 168920 | 168448 | 472 |
| 88 | 20 | 740 | 169233 | 168960 | 273 |
| 89 | 21 | 750 | 169772 | 169600 | 172 |
| 90 | 22 | 760 | 170034 | 169856 | 178 |
| 91 | 23 | 773 | 170137 | 169984 | 153 |
| 92 | 23 | 782 | 173981 | 170496 | 3485 |
| 93 | 23 | 789 | 175517 | 174080 | 1437 |
| 94 | 23 | 796 | 177066 | 176640 | 426 |
| 95 | 23 | 803 | 177400 | 177024 | 376 |
| 96 | 23 | 810 | 178579 | 177408 | 1171 |
| 97 | 23 | 817 | 178997 | 178560 | 437 |
| 98 | 23 | 824 | 180258 | 178944 | 1314 |
| 99 | 23 | 833 | 181701 | 180224 | 1477 |
| 100 | 23 | 840 | 183600 | 181888 | 1712 |
| 101 | 23 | 847 | 184084 | 183680 | 404 |
| 102 | 23 | 854 | 184550 | 184064 | 486 |
| 103 | 23 | 861 | 185021 | 184704 | 317 |
| 104 | 23 | 868 | 185947 | 184960 | 987 |
| 105 | 23 | 875 | 187830 | 186112 | 1718 |
| 106 | 23 | 882 | 188691 | 187904 | 787 |
| 107 | 23 | 890 | 190599 | 189312 | 1287 |
| 108 | 24 | 909 | 202909 | 7168 | 195741 |
| 109 | 24 | 917 | 207201 | 202880 | 4321 |
| 110 | 24 | 925 | 212186 | 207232 | 4954 |
| 111 | 24 | 934 | 212669 | 212352 | 317 |
| 112 | 24 | 939 | 214414 | 212736 | 1678 |
| 113 | 24 | 946 | 215421 | 214400 | 1021 |
| 114 | 24 | 953 | 217835 | 216192 | 1643 |
| 115 | 24 | 960 | 218548 | 217984 | 564 |
| 116 | 24 | 969 | 221005 | 220160 | 845 |
| 117 | 24 | 974 | 221254 | 221056 | 198 |
| 118 | 24 | 979 | 223552 | 221184 | 2368 |
| 119 | 24 | 984 | 223788 | 223488 | 300 |
| 120 | 24 | 989 | 223929 | 223616 | 313 |
| 121 | 24 | 995 | 224054 | 223872 | 182 |
