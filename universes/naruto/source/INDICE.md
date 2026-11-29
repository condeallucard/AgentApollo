# INDICE — SEÇÃO → ONDE MORA

> ⚠️ **ESTE ARQUIVO É O §5 DO `SISTEMA.md`, E SÓ ELE.** Saiu de lá
> em 21/09/2026 por recorte literal, provado por sha256. O número
> da seção NÃO mudou: continua sendo o §5, e todo ponteiro
> `SISTEMA.md §5` do corpus foi atualizado no mesmo commit.
>
> **POR QUE SAIU.** Ele é um MAPA — 135 linhas respondendo "onde
> mora a seção 22?" — e carregava em TODA cena dentro do
> `SISTEMA.md`, ~2.000 tokens, para uma consulta que a maioria dos
> turnos não faz. É o mesmo movimento que a 57-2 fez com a grade de
> eixos e que a 48-3 fez com o save: **muda-se a UNIDADE, não se
> pede disciplina** (`REFERENCIAS.md` §2, a lição do Vellum).
>
> ⚠️ **QUEM ABRE ISTO, E QUANDO.** O `SISTEMA.md` §4 continua
> carregando SEMPRE e é ele que roteia por INTENÇÃO — este arquivo
> não é o roteador do turno. Abra-o quando uma regra citar um
> número de seção que você não tem em mão. O `check_refs.py` o lê
> a cada portão e reprova índice que prometa o módulo errado.

---

# 5. ÍNDICE — SEÇÃO → ONDE MORA → MÓDULO ALVO

```
✅ = migrado; a fonte é o módulo. Depois do passo 7 TODAS estão
marcadas — o arquivo mestre não guarda mais regra alguma.

 §     ASSUNTO                            MÓDULO ALVO
 ────  ─────────────────────────────────  ──────────────────────
  1    Pilares e tom                      core/INVARIANTES ✅
  2    Morte real                         core/INVARIANTES ✅
  3    Registro adulto e os dois limites  core/INVARIANTES ✅
       └ 3-2 cena íntima roda em turnos [v2.6]
  4    Países, vilas e daimyos            world/ORDEM ✅
  5    O que é chakra                     rules/CHAKRA ✅
  6    Reserva × Controle                 rules/CHAKRA ✅
       └ 6-2 a tabela vale para os NPCs [v2.7]
  7    Selos, nome, velocidade            rules/CHAKRA ✅
       └ 7-4 a técnica se anuncia em voz alta [v2.6]
         7-4-B o nome se grita em ROMAJI, nunca em kanji [v2.8]
  8    Custo, exaustão, sobrecarga        rules/CHAKRA ✅
       └ 8-2 recuperação · 8-2-B a fonte emprestada ·
         8-3 estoque selado · 8-4 transferência [v2.7]
  9    Ranks de jutsu e domínio           rules/TESTES ✅
       └ 9-2 SOCIAL como disciplina ⚠️ REVOGADA [v3.0] — virou o
         atributo CARISMA · 9-3 CD do esforço [v2.5]
         9-4 SENSORIAMENTO é disciplina; PERCEPÇÃO é DERIVADA [v2.8]
 10    Postos shinobi                     rules/PROGRESSAO ✅
 11    Livro Bingo, fama, alcunha         world/ORDEM ✅
       └ 11-C a fama medida e a procura (fama.py) [01/10/2026]
 12    Cinco naturezas · 12-3 a fonte     rules/NINJUTSU ✅
 13    Natureza × forma                   rules/NINJUTSU ✅
 14    Kekkei genkai, tōta, yin/yang      rules/NINJUTSU ✅
 15    DATABASE ninjutsu                  rules/NINJUTSU ✅
 16    Jutsu livre                        rules/NINJUTSU ✅
 17    Taijutsu e escolas                 rules/TAIJUTSU ✅
 18    Os Oito Portões                    rules/TAIJUTSU ✅
       └ 18-5 do sexto em diante se fala menos; golpe e portão sempre [v2.6 · 01/10]
 19    DATABASE taijutsu                  rules/TAIJUTSU ✅
 20    Como genjutsu funciona             rules/GENJUTSU ✅
 21    As cinco rotas de quebra           rules/GENJUTSU ✅
 22    DATABASE genjutsu                  rules/GENJUTSU ✅
 23    Fūinjutsu                          rules/DISCIPLINAS ✅
 24    Iryō ninjutsu                      rules/DISCIPLINAS ✅
 25    Senjutsu e Modo Sábio              rules/DISCIPLINAS ✅
 26    Kuchiyose (26-1 a 26-9)            rules/DISCIPLINAS ✅
 27    Bukijutsu, kenjutsu, ferramentas   rules/DISCIPLINAS ✅
 28    Kinjutsu                           rules/DISCIPLINAS ✅
 29    Jinchūriki e bijū                  rules/LINHAGEM ✅
       └ a trava de conhecimento das bijū fica AQUI, inteira:
         é COSMOLOGIA DO MUNDO (o que uma nativa deste cosmos
         tem categoria para nomear), não sigilo. dm/SEGREDO ✅
         apenas aponta para ela. Seção não se divide.
 30    Dōjutsu                            rules/LINHAGEM ✅
 31    Clãs e hiden                       rules/LINHAGEM ✅
       └ 31-2 hiden se ensina, o clã não [v2.6]
  32    Combate, atributos, estados        rules/TESTES ✅
       └ crítico 20 nat · 32-2 VONTADE, 9º atributo [v2.5]
         32-3 supressão vencida só cai por rolagem [v2.8]
         32-4 a escada de ferimento sai da MARGEM [T-13]
         32-5 VANTAGEM/DESVANTAGEM (2d20), com o motivo impresso
         32-6 A FOLGA MEDE A ESCALA — não SE, mas QUANTO
         (as duas [v3.2], do JOGADOR)
  33    Tabela de CD  +  social oposta     rules/TESTES ✅
       └ [v3.2] CD = `10 + eixo`, segue acima do teto humano ·
         33-C: se a coisa TEM rank, a CD sai dele, e fora da
         faixa da 56 REPROVA
       └ a REGRA DA JUSTIÇA ABSOLUTA      core/INVARIANTES ✅
         Única seção dividida do corpus. A tabela é consulta
         sob demanda; a regra é invariante e carrega sempre.
         `ver 33` resolve nas duas — cada metade aponta para
         a outra no próprio texto.
 34    Progressão, marcos, time skip      rules/PROGRESSAO ✅
       └ 34-2 havendo professor, o exercício é dele [v2.6.2]
 35    Ferimento, cicatriz, mutilação     rules/PROGRESSAO ✅
 36    Missões, ranks e economia          rules/ECONOMIA-E-MAPA ✅
       └ 36-2 o tempo fora entra no rank e no pagamento [v2.8]
       └ 36-4 o negócio: mercado, rota e fama [25/09/2026]
 37    A vila por dentro                  world/ORDEM ✅
 38    Viagem e mapa · 38-2 velocidade    rules/ECONOMIA-E-MAPA ✅
 39    Política entre vilas               world/ORDEM ✅
 40    Diais e Tabela de Postura          core/INVARIANTES ✅
 41    Criação — menu visível             dm/CRIACAO ✅
 42    Origens                            dm/CRIACAO ✅
 43    Patrono · 43-2 bênçãos e régua     rules/PATRONO ✅
 44    Estrutura do turno                 dm/TURNO ✅
       └ 44-C a fala dirigida: o PC tem voz [25/09/2026]
       └ 44-D elenco: os NPCs falam entre si [25/09/2026]
       └ 44-2 o menu mostra o que é possível [v2.6]
 45    Mundo vivo                         dm/MUNDO-VIVO ✅
 45-A  Densidade, sangue, recompensa      dm/MUNDO-VIVO ✅
 45-B  O segredo do PC e a exposição      dm/SEGREDO ✅
 45-C  Fio com dono · tamanho da iniciativa  dm/MUNDO-VIVO ✅
       └ 45-C-1 o fio tem dono · 45-C-2 o teste do tamanho
         45-C-3 o afeto é a exceção ao teste do tamanho: NPC com
         trajetória que anda sozinha            [v3.1 — T-22]
         45-C-4 o NPC ORIGINAL nasce pessoa (físico que se
         enxerga · voz própria · defeito · algo só dele) e o
         cânone não é teto de nada              [v3.2 — JOGADOR]
         45-C-5 a AGENDA separa a dona do DM (🎬 QUANDO · QUER · PRÓXIMO)
 46    Erros canônicos (N1..N20)          dm/CHECKLIST ✅
 47    Referência rápida                  rules/REFERENCIA-RAPIDA ✅
 48    Save/load e arquitetura (48-1..12) state/SAVE-SCHEMA ✅
       └ 48-11 o menu em aberto atravessa o chat [v2.6.2]
         48-12 a CABEÇA da ficha, legível por máquina [v2.6.2]
 49    Zoom, skip e colheita (49-1..13)   dm/TEMPO ✅
 50    Iniciativa permitida               dm/TURNO ✅
       └ 50-2 o buraco do save tem três saídas [v2.6.2]
       └ 50-3 o oráculo do mundo (mundo.py --oraculo) [25/09/2026]
       └ 50-4 o encontro: a fama em lugar público (--encontro) [25/09/2026]
 51    ── ABSORVIDA POR 48 na v2.4 ──     (número aposentado)
 52    Anti-violação (V-01..V-35)         dm/CHECKLIST ✅
       └ V-33 gente original · V-34 dor inventada
         V-35 o teste do tamanho (45-C-2)
 53    Consolidados, inertes, cortados    core/INVARIANTES ✅
 54    ── ABSORVIDA POR 49 na v2.4 ──     (número aposentado)
 55    Recompensa de mundo (55-1..11)     dm/RECOMPENSA ✅
 56    A escada de oponente — o 4º número rules/TESTES ✅
       └ 56-1 posto não entra · 56-2 é teto do DM, não do PC ·
         56-3 governa teste, não ficção            [v2.7 — T-11]
       └ a emenda 33-B (o adversário também se infla) mora em
         core/INVARIANTES, junto da Justiça Absoluta que ela
         corrige. Mesma divisão da 33: regra invariante lá,
         tabela de consulta aqui.
 57    A troca — contra o quê a rolagem   rules/TESTES ✅
       entra
       └ 57-1 a forma se DERIVA (① mundo · ② defesa derivada ·
         ③ disputa, lista fechada de três) · 57-2 a tabela de
         eixos · 57-3 DEFESA = 10 + eixo · 57-4 o que ela NÃO
         governa                                   [v2.9 — T-12]
       └ executável: `roll.py --acao <nome>` deriva forma e
         eixos da tabela do 57-2 e RECUSA `--dif` onde há
         alguém do outro lado. A regra e o script mudam juntos.
       └ ⚠️ [T-18 · 19/09] A GRADE DO 57-2 e a derivação do 57-3
         saíram do kernel para `dev/DERIVACOES.md` por recorte
         literal. A REGRA ficou: 57-1, as notas de eixo do 57-2
         e as quatro travas do 57-4. O que saiu foi o PORQUÊ.
 XIII  Governança e mundo aberto (1..6)   world/governanca ✅

⚠️ 51 E 54 NÃO SE RECICLAM. Número de seção é identificador;
reaproveitar quebraria referência cruzada em todo o corpus.
Regra nova recebe o próximo número livre: 58.
```
