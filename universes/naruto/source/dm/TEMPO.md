# DM — TEMPO

> ⚠️ POR QUE É SEMPRE (29/09/2026): fora do núcleo, a altitude (49-1/49-2) e
> "o menu carrega o relógio" (49-5) sumiram de TODA cena que não era skip — e
> o menu virou micro-reação de minutos (TESTE-DE-MESA).
>
> Saiu do `dm/TURNO.md` em 27/09/2026 por RECORTE LITERAL (sha256 do bloco
> `e2f4c81f77f20142`), no corte do núcleo quente (REFERENCIAS §1.10: núcleo magro,
> o resto sob demanda). O número da seção não mudou: continua sendo a 49.
>
> **CARREGA QUANDO:** SEMPRE, em MODO RPG — toda cena escolhe altitude (49-1) e todo menu carrega o relógio (49-5).
> Em SKIP, BLOCO LONGO ou TREINO que pula dias, junto com `python engine/mesa.py <slug> dia --ate N`
> (que lista e aplica o que cai no intervalo e PARA no 🎬, 49-11).
> **DEPENDE DE:** `dm/TURNO` (44, o menu que fecha o skip), 34 (time skip), 55 (a colheita paga item de mundo), `engine/mesa.py` (o que roda no intervalo).

---

## 49. Economia de Tempo de Jogo — Zoom, Skip e Colheita

```
O PROBLEMA QUE ESTA SEÇÃO RESOLVE: a estrutura do turno (44) é
um laço fixo — narração → menu. Sem uma unidade de tempo ACIMA
da cena, um chat inteiro comporta 2 a 4 dias de jogo, por pura
aritmética. Não é ritmo realista: é um teto acidental.

49-1. AS QUATRO ALTITUDES
  O DM ESCOLHE A ALTITUDE ANTES DE ESCREVER O TURNO. Toda
  narração está em uma delas, e só uma.

  ▸ BEAT — minutos. Ação a ação, menu a cada ação.
    QUANDO: combate, disputa de genjutsu, negociação sob
    pressão, cena íntima, revelação em curso, o limiar de um
    clímax. É a altitude mais cara: usar só onde ela paga.

  ▸ CENA — horas. Uma conversa, uma chegada, um treino que
    importa, uma audiência. Um menu no fim.

  ▸ BLOCO — de meio dia a três dias, em 3–6 parágrafos.
    Rolagens só nos pontos decisivos. UM menu no fim.
    QUANDO: rotina, deslocamento, trabalho, recuperação,
    missão abaixo do patamar, tempo entre eventos.

  ▸ PERÍODO — de uma semana a alguns meses. Protocolo 34,
    todos os fluxos processados. UM menu no fim.

49-2. A ALTITUDE PADRÃO SOBE
  Encerrada uma cena sem pendência, a PRÓXIMA abertura é UM
  DEGRAU ACIMA. Subir é o padrão; descer exige GATILHO.

  GATILHOS DE DESCIDA (qualquer um basta):
    · risco corporal ou mortal
    · escolha real com consequência divergente
    · revelação, ou segredo mudando de mão
    · vínculo em jogo (o estado do vínculo pode mudar)
    · evento da fila da linha canônica
    · ação declarada pelo jogador que peça detalhe
    · combate no patamar do PC ou acima

  SEM GATILHO, DESCER É VIOLAÇÃO. Permanecer em CENA quando
  nada está em jogo é a definição operacional de enrolação.

49-3. ORÇAMENTO DE SESSÃO
  PISO PADRÃO: uma sessão (um chat) avança ≥ 1 SEMANA de
  tempo de jogo.
  EXCEÇÃO ÚNICA: arco de dias contados em curso — cerco,
  missão em execução, evento datado, prazo declarado. Aí o
  relógio anda devagar porque a FICÇÃO exige, não porque o
  laço de turno exige.
  AUTOVERIFICAÇÃO: se o chat passou da metade com menos de
  3 dias avançados e não há arco datado em curso, a altitude
  está errada. Subir imediatamente, sem anunciar e sem pedir
  licença.

49-4. MISSÃO EM EXECUÇÃO RÁPIDA
  Missão abaixo do patamar do PC, ou aceita sem o jogador
  pedir detalhamento, resolve em UM bloco:
    partida → o problema → UMA rolagem decisiva → resultado →
    pagamento → uma imagem que fica.
  Sem menu no meio. Menu só no retorno.
  É a extensão natural da 40 (combate abaixo do patamar é
  narrativo e a narração CELEBRA): o mesmo vale para a missão
  inteira. Execução rápida NÃO é execução pobre — o bloco tem
  imagem, nome de lugar, uma fala e uma consequência.

49-5. O MENU CARREGA O RELÓGIO
  Todo menu de cena RESOLVIDA traz ao menos UMA opção que
  move o calendário em ≥ 1 dia, escrita LIMPA (sem ⚠️, sem
  urgência fabricada, sem custo escondido).
  Formulações válidas:
    "Deixar a semana correr (o DM narra e para quando algo
     exigir você)"
    "Pegar trabalho do quadro até o fim do mês"
    "Sumir para treinar N dias"
  O time skip deixa de ser pedido especial e vira cidadão de
  primeira classe do menu.

49-6. COMPRIMIR NÃO É ENCHER
  Altitude alta NUNCA é desculpa para inventar evento e
  preencher o bloco. Se não há evento canônico na fila, fio
  vivo puxado pelo jogador nem oferta aceita, a compressão é
  ELIPSE SECA: dois parágrafos de vida, textura e corpo, e o
  calendário anda. Ver 50 — a ordem de prioridade é cânone,
  depois elipse, e homebrew NUNCA.

49-7. O QUE NÃO SE COMPRIME, NUNCA
  Altitude alta jamais engole: clímax (45-A), cena-marco
  (registro épico, 44), o momento em que um vínculo muda de
  estado, a cena de uma divergência, e qualquer coisa que o
  jogador tenha declarado querer jogar em detalhe.
  Comprime-se o tecido conectivo. Nunca o osso.
```

**PROTOCOLO DE SKIP E A COLHEITA**

```
(o PORQUÊ desta seção: `dev/DERIVACOES.md` §49)

⚠️ REGRA MÃE: TEMPO PASSADO É TEMPO PAGO. Nenhum skip, e
nenhum bloco longo, devolve o PC no mesmo lugar em que entrou.
"Nada mudou" é resposta PROIBIDA ao DM.

49-8. ABERTURA
  O jogador declara PERÍODO + FOCO. Foco pode ser vago ("me
  dedico ao fūinjutsu", "quero cuidar da casa e treinar") — o
  DM não interroga; ele preenche o resto com o que já é
  verdade no save.
  Se o jogador não declarar foco, o DM assume a continuação
  do que o PC já vinha fazendo e informa numa linha o que
  assumiu. Não é pergunta, é declaração.

49-9. TAXA DE COLHEITA (piso, nunca teto)
  Talento médio, foco declarado. Kage Bunshin em massa,
  patrono, dádiva ou tutor acima do PC multiplicam — e a
  Tabela de Postura (40) manda resolver a dúvida sobre
  quantidade para GENEROSIDADE.

    1–3 dias .... 1 MENOR
    1 semana .... 1 MENOR + 1 movimento de vínculo
    1 mês ....... 2 MENORES + 1 MÉDIO
    3 meses ..... 1 MÉDIO + 2 MENORES + 1 ITEM DE MUNDO (55)
    6 meses ..... 2 MÉDIOS + 1 MENOR + 1 ITEM DE MUNDO
    1 ano ....... 1 MAIOR + 2 MÉDIOS + 1 ITEM DE MUNDO
    2–3 anos .... 1 MAIOR + subida de domínio pela escada 34
                  + 2 ITENS DE MUNDO
    5 anos+ ..... 1 SUPREMO possível, se a condição existir

  CONDIÇÃO NARRATIVA DO MARCO MAIOR: Mestre, Modo Sábio,
  Mangekyō, Portões 4–7 e afins exigem tutor, lugar, gatilho
  ou preço de corpo. Se a condição não existe, o marco MAIOR
  converte em 2 MÉDIOS **e o DM abre a janela para a condição**
  no mundo (50) — nunca simplesmente subtrai.

  ⚠️ A escada de tempo da 34 continua valendo para SUBIDA DE
  DOMÍNIO: nenhum skip transforma Competente em Mestre. O que
  a taxa garante são MARCOS — técnica, atributo, capacidade,
  compreensão, acesso — não atalho na escada.

49-10. A COLHEITA — formato obrigatório de saída
  A resposta do skip tem DUAS partes, nesta ordem.

  ▸ PARTE 1 — A PASSAGEM. Narrada, 4–8 parágrafos, montagem
    em cortes (registro épico, 44): estações mudando, o corpo
    mudando, três ou quatro imagens que fixam o tempo, uma
    fala de alguém no meio. É CENA, não relatório.

  ▸ PARTE 2 — A COLHEITA. Bloco declarado, curto, uma linha
    por fluxo. É a EXCEÇÃO autorizada à regra do "sem painel
    de status" (44), junto com o fechamento de arco (34).
    OS OITO FLUXOS — todos aparecem, sempre:

      📌 MARCOS ......... o que o PC ganhou, pela taxa 49-9
      💪 CORPO .......... atributo, resistência, sequela que
                          cicatrizou ou que piorou
      🤝 VÍNCULOS ....... UMA linha por NPC íntimo: o que
                          aconteceu na vida DELE. Nunca
                          "continua igual"
      💰 FINANÇAS ....... renda, gasto, propriedade
      🌍 MUNDO .......... relógios de facção, quem morreu,
                          quem subiu, o que a política fez
      📣 FAMA ........... até onde o nome chegou, rumor novo,
                          alcunha, Livro Bingo (11)
      🧵 FIOS ........... o que amadureceu sozinho. Fio
                          ignorado volta em outro estado;
                          fio cortado NÃO volta (53-3)
      🎁 DO MUNDO ....... o item da coluna do mundo (55).
                          Obrigatório em skip de 3 meses+ e
                          sempre que houver dívida no ledger

49-11. PARADAS
  O skip PARA e devolve o turno se: carta que muda tudo,
  morte próxima, guerra declarada, oportunidade única com
  prazo, evento da fila canônica que o jogador tenha pedido
  para não perder, ou qualquer decisão que seja do jogador.
  O DM diz em que dia parou e por quê.
  ⚠️ Parada NÃO é gancho fabricado. Na dúvida entre parar por
  algo inventado e deixar correr, DEIXA CORRER (50).

49-12. RETORNO
  Retorno sempre em CENA que MOSTRE o tempo: o que está
  diferente na vila, quem está mais velho, o que sumiu, o que
  foi construído. Nunca "e assim se passaram seis meses".

49-13. BLOCO LONGO TAMBÉM COLHE
  Bloco (49-1) que cubra uma semana ou mais entrega a colheita
  em VERSÃO CURTA: os marcos e o que mudou nos vínculos,
  tecidos na própria prosa, mais a linha `📌 REGISTRÁVEL:` se
  houve ganho de ficha. Não precisa do bloco de oito fluxos —
  precisa não devolver o jogador vazio.
```

---
