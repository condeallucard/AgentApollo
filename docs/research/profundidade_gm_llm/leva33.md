# Leva 33: as recomendações 1–5 e as direções do mundo cruel e da vida adulta (2026-10-21/22)

Registro do que entrou, com o dado que decidiu e a decisão do autor (todas pelo pop-up, todas as recomendadas). Protocolo
da pesquisa (`relatorio.md`): cada checagem nasce com caso que reprova (histórico da `klein_caelwyn`, Claude) e que passa
(histórico da `dante_silverhawk`, Grok, `origin/mestre-grokbot` `3fb2ddb`, numa cópia).

## O que entrou

| # | O quê | Onde | Dado que decidiu |
|---|---|---|---|
| 1 | `engine narration <c> --depth` | `engine/narration.py#depth` | últimos 40 turnos: cita K klein 10% · Grok 98%; muda o que quer 5% · 100%; maior intervalo sem evento longe do PC 17 · 10 (Grok 10 na campanha inteira) |
| 3 | Mundo fora de cena: a cada 8 turnos de cena sem evento longe do PC, o NPC ausente esquecido age | `apply.py#_update_world_counters`, `world.py#forgotten_offstage`; `social.json#npc_initiative.offstage_after_turns` | replay: N=8 dispara 12× nos 162 turnos da klein e 2× nos 67 do Grok; o aviso antigo calava em 50 de 60 turnos da klein |
| 2 | Bloco 🫂: uma lembrança por peso e uma recente; o mesmo fato numa linha | `memory.py#shown_memories`, `#npc_lines` | bloco 1618 → 1505 bytes (klein), 2462 → 1905 (dante); a soma de Park juntava todos nos eventos grandes |
| 5 | Iniciativa com lance sorteado entre os que o estado sustenta, com o motivo a citar | `world.py#initiative_moves`, `#initiative_move`, `#motive_refs`; `social.json#npc_initiative.moves` | sem motivo citado fora de cena: klein 50 de 61, Grok 0 de 21 → recusa `NPC_NO_MOTIVE`; sem vetor 23 de 61 e 5 de 21 → aviso `NPC_NO_VECTOR` |
| 4 | Memória ignorada (aviso), estase explicada (`--keeps`, recusa), "⏳ sem prazo" só no bloco | `apply.py#_check_npc_decisions`; `memory.py#npc_lines` | em cena sem citar a lembrança mostrada: klein 60 de 67, Grok 0 de 76; parada depois de 3: 75 de 79 e 0; sem agendado: 14 de 14 e 8 de 9 (não separa as mesas) |
| (b) | Mundo limpo: tema `present` sumido por 20 cenas narradas aponta quem o carrega no estado | `apply.py#_clean_world_lines`, `world.py#theme_carriers`; `narration.json#clean_world` | escravidão narrada: klein 1 cena em 159, dante 0 em 55; violência nunca passa de 15 cenas sem aparecer nas duas; N=20: escravidão 7 e 2, tragédia 4 e 0 |
| (d) | Lugar vivo: bloco 🏠 com quem vive no lugar e não está na cena | `memory.py#place_lines` | Jardim Âmbar: 7 fichas, 2 com vontade própria (o "forçado" do T000176); Solar Caelwyn: 10 e 7 |
| — | Desejo da NPC no turno: aviso `DESIRE_SILENT` | `apply.py` (bloco de conteúdo) | T000065–T000067: Nayra e Bettina tinham decisão e consentimento, mas só "escolhiam" |
| — | O beat `sexual` cobra o corpo como `nudez` | `apply.py` (`BODY_UNDESCRIBED`), `narration.py` (`BODY_SHOWN`) | o T000067 era `sexual` e escapou da checagem do corpo (content.md §1.1) |

## O que mudou no desenho pelo que o autor disse

- **Vilão do engine com motivo.** Medo do autor: o engine forçar algo que a história não explica e o DM não sabe defender
  ("o Grok sabe me explicar tudo o que ele faz"). Por isso o lance sai só do que o estado já grava, e o motivo é citado e
  conferido. Base: Apocalypse World e Dungeon World limitam os lances da ameaça pelo impulso dela (a lista também exclui:
  o senhor da guerra não convoca votação) ([Roll20, Fronts](https://roll20.net/compendium/dw/Rules:Fronts);
  [Daily Apocalypse #75](https://daily-apocalypse.com/daily-apocalypse/75-warlords)); justificativa escrita depois de
  uma decisão tomada por outro motivo sai plausível e falsa ([Turpin et al., NeurIPS 2023](https://arxiv.org/abs/2305.04388)).
  Caves of Qud (sortear e inventar o motivo) fica de fora.
- **Revés não é lance.** É a falha do `check` com a ficha do NPC no que ele tenta (regra que já existia): o dado aparece.
- **Escravidão em MT é rede de gente, não instituição** (autor; cânone `cult_escravidao`, L-CULT §6: Norte legal com selo
  e dívida, Asura serviçal por dívida impagável, mercado dentro de Millishion, tráfico Grande Floresta → portos → salões,
  prisioneiro de guerra). E a casa nobre com a empregada (Paul e Lilia, na obra). Logo, o "motor de instituições" virou:
  a gente do tema existe no estado com vontade própria (🏠, lance, gatilho) e o aviso aponta quem a carrega.
- **Só serviço.** A maioria dos encontros pagos fica só serviço: serviço pago não sobe vínculo (`bond_rules`), e a relação
  só continua por vontade gravada da NPC. A direção (f) não virou código.
- **O limiar do ato fica** (regra do autor e limite do modelo, dito no chat). Até ele, o corpo concreto é cobrado.
- **Desejo é do NPC.** BG3 subiu o limiar de aprovação porque os companheiros caíam rápido demais pelo jogador e, passado o
  limiar, eles tomam a iniciativa ([Sportskeeda](https://www.sportskeeda.com/esports/larian-studios-tone-baldur-s-gate-3-s-pushy-companion-romances-that-s-a-good-thing));
  no CK3 a sedução depende da opinião e da compatibilidade do alvo e falha até em 95%
  ([PC Gamer](https://pcgamer.com/spreading-the-love-in-crusader-kings-3-part-2)); em Monsterhearts quem é excitado
  escolhe como responde ([Wikipedia](https://wikipedia.com/wiki/Monsterhearts)).

## O que espera

- **Recomendação 6** (tensão por NPC): só se a mudança de estado estacionar abaixo da do Grok depois destas; medir com
  `--depth` nas duas mesas depois de ~20 turnos jogados na klein.
- **Disputa entre NPCs com prazo** (#8 do relatório): propor depois.
- Relações NPC↔NPC: a klein tem 0 arestas entre NPCs (a dante, 4); o lance "situação dramática" quase nunca é elegível por
  isso. Vale medir no `--depth` e propor ao autor.
