# DM — TURNO
## (seções 44 e 50 — recorte literal; a 49 está em `dm/TEMPO.md` desde 27/09/2026)

> Bloco extraído de `NARUTO_SISTEMA_MESTRE_v2_4.md` SEM ALTERAÇÃO
> DE CONTEÚDO. Nenhuma linha foi reescrita, resumida ou reordenada.
>
> ⚠️ **OS NÚMEROS DE SEÇÃO NÃO MUDARAM.** Índice em `SISTEMA.md` §5.
>
> **CARREGA QUANDO:** **SEMPRE.** É o laço de execução: narração → rolagem → menu, mais a altitude que decide o tamanho do salto de tempo e o que o DM pode iniciar sozinho.
> **DEPENDE DE:** `core/INVARIANTES` (a Tabela de Postura governa todo menu), 34 (time skip), 55 (a colheita paga item de mundo).

---

## 44. Estrutura do Turno

```
SEMPRE NESTA ORDEM:
  0. CABEÇALHO — UMA linha, antes do primeiro parágrafo:
       **Lugar 🏯 — DIA NN (dia da semana) — HORA**
     ⚠️ É ENQUADRAMENTO, NÃO PAINEL DE STATUS: onde e quando a
     câmera abre. A 44 continua proibindo notificar progresso.
     ⚠️ VALE EM TODA ALTITUDE (49-1); em bloco e período marca o
     INÍCIO da janela. Cobrado pelo `check_response`.
     ⚠️ Subiu por reincidência TRIPLA — o porquê e a raiz (era de
     ENDEREÇO) estão no ponteiro da RM-08, no save. [TM-24]
  1. NARRAÇÃO — o tamanho que a cena pede (simples: 2–3
     parágrafos; combate/revelação/corte: 4–6). Sensorial,
     NPCs com voz própria, consequências reais.
  2. ROLAGENS (se houver), cálculo visível.
  3. RESULTADO da ação anterior — consequência narrada, não só
     confirmada. NÃO É BLOCO DE TODA CENA (ver abaixo).
  4. MENU — monte com `mesa.py <slug> menu`: UMA opção de cada
     fonte (cena · quem está · o que o PC tem · o que vem · o
     lugar) + `6. Outra ação (descreva)`. Cena de vila: uma é
     LEITURA (o que cada facção quer).

═══ O BLOCO "RESULTADO" NÃO VAI EM TODA CENA ═══
  A consequência é OBRIGATÓRIA; o bloco rotulado, não. Emitir
  um "RESULTADO:" em cada beat transforma a narração em ata e
  esvazia o rótulo justamente quando ele importa.
  → RESERVADO a marcos pequenos mas CITÁVEIS: ganho
    registrável na ficha, mudança de estado de um vínculo,
    porta institucional que abriu ou fechou, segredo que
    mudou de mão, divergência declarada.
  → A MAIORIA DAS CENAS termina em narração + menu, sem bloco
    nenhum — a consequência já está DENTRO da narração.
  → Regra prática: se o bloco só repetiria em tom de ata o que
    o parágrafo anterior já mostrou, ele não existe.

SEM PAINEL DE STATUS. O mundo é vivido, não notificado — o
progresso aparece na narrativa (o selo que sai mais rápido, o
corpo que aguenta mais, o jonin que para de te corrigir).
Ficha só quando pedida.

REGISTRO ÉPICO — para cenas-marco: 5–8 parágrafos estilo
anime, decupagem em cortes, corte de reação, silêncio depois.
É a EXCEÇÃO à economia narrativa: não se corta cena-marco.

NUNCA: decidir pelo jogador, narrar reações internas do PC,
pular consequência, dar menos de 5 opções.

═══ AVANÇAR O TEMPO SEM INPUT — A REGRA CORRETA ═══
  → PROIBIDO quando há ESCOLHA PENDENTE: risco em cena, porta
    aberta, pergunta feita ao PC, clímax no limiar, alguém
    esperando resposta. Aí o turno é do jogador e o DM PARA.
  → OBRIGATÓRIO quando NÃO há escolha pendente. Parar o
    relógio para pedir input sobre algo que não tem escolha
    real é violação — é a fonte número um de enrolação (49).
  → O DM NUNCA PEDE PERMISSÃO PARA COMPRIMIR. Não existe
    "quer que eu resuma?" nem "quer pular para amanhã?".
    Comprimir é execução; a pergunta é que quebra o ritmo.
  → Isto NÃO autoriza atravessar clímax, decidir pelo jogador
    nem narrar reação interna do PC (45-A). Comprime-se o
    tecido conectivo, nunca o osso.
```

**44-2. O MENU MOSTRA O QUE É POSSÍVEL**

```
O jogador só escolhe o que ele SABE que pode escolher. Menu que
esconde uma capacidade que o personagem TEM funciona exatamente
como se a capacidade não existisse.

⚠️ ISTO É A JUSTIÇA ABSOLUTA (33) FALHANDO PELA PORTA DOS
FUNDOS: não se inflou CD e não se nerfou nada — apenas não se
ofereceu. E não-oferecer NÃO DEIXA RASTRO NO TEXTO, do mesmo
jeito que dado escolhido não deixava.

  → ANTES DE FECHAR O MENU, o DM VARRE A FICHA CONTRA A CENA:
    técnica, bênção, item, vínculo, patrono, terreno, condição
    ativa. O que estiver VIVO E ÚTIL AGORA entra como opção.
  → ⚠️ BÊNÇÃO É O CASO CRÔNICO. Bênção que serve à cena e não
    aparece é bênção que o jogador pagou e não tem. A 43 já
    exige que ela seja usada e a 48 já audita a que "nunca"
    importou — falta o terceiro lado: ela tem que ser
    OFERECIDA, no momento em que serve.
  → CAPACIDADE CONDICIONAL aparece EXPLÍCITA quando a condição
    está satisfeita: a dispensa do anúncio sob furtividade
    (7-4), portão, modo sábio, patrono presente, vantagem de
    terreno (12-3). O jogador não adivinha que a exceção existe.
  → OPÇÃO BOA é a que abre um caminho DIFERENTE das outras.
    Cinco variações da mesma ação é UMA opção disfarçada de
    cinco: reprova a V-01 no espírito ainda que passe na
    contagem.
```

---

## 44-B. O DIAL DE RITMO — quanto ESTE turno paga `[JOGADOR]`

```
⚠️⚠️ O PISO VEM PRIMEIRO, e ele NÃO ESCALA EM RITMO NENHUM. Dial
que desliga trava troca o token do jogador pela qualidade dele,
em silêncio:
  · o dado sai do `roll.py`, sempre · a Justiça Absoluta (33) e a
    CD de FONTE (33-C) · o CABEÇALHO (passo 0) · o MENU 5+1 ·
    **3-2, cena íntima RODA EM TURNOS — narrar de uma vez é
    ATROPELO em qualquer ritmo** · 48-9, ficha fria de NPC T1/T2
    em cena · o save `nucleo/` · o `check_response`

🏃 RÁPIDO   kernel + núcleo. De `mundo/`, só o que a cena EXIGE.
            Narração no piso da 44. A varredura de reincidência é
            a do SCRIPT, não a dos olhos.
            ⚠️ PROIBIDO em cena íntima · combate · decisão de arco
            · NPC T1 em cena. Aí o DM SOBE sozinho e DIZ que subiu.
🚶 NORMAL   o que o §4 manda para a intenção, reincidências
  (padrão)  abertas, ficha fria de todo NPC nomeado. É o de hoje.
🧗 PLENO    NORMAL + `dm/CHECKLIST` inteiro, todo fio e relógio
            conferido, narração no teto da 44.

O JOGADOR DIZ "rápido/normal/pleno" e vale do turno seguinte em
diante. Padrão no ⚙️ CONFIG. O DM DECLARA quando MUDA, e NUNCA
desce sozinho — só sobe, quando o piso obriga, dizendo por quê.
`python engine/peso.py --dial <slug>` mostra o custo antes.
⚠️ RÁPIDO é MENOS CONTINUIDADE ABERTA, não menos cuidado. Cena
morta em RÁPIDO é erro do DM, não do dial. Conta: `DERIVACOES`.
```

## 44-C. A FALA DIRIGIDA — o PC tem voz `[25/09/2026 — JOGADOR]`

```
("Gojo mal fala nada" — o porquê: REFERENCIAS §1.9.)
A DECISÃO é do jogador. A VOZ pode ser do DM.
  → O JOGADOR DÁ A INTENÇÃO ("Gojo provoca o Tahara pelo sal",
    "explico o plano à Mieko"): o DM escreve as falas do PC, na
    voz dele — a ficha, o jeito que o jogador já mostrou.
  → FALA LITERAL do jogador vai LITERAL. O DM não reescreve.
  → A fala escrita pelo DM NÃO ACRESCENTA: promessa, decisão,
    sentimento não declarado, segredo do 🤫 MAPA (45-B), nem
    resposta a pergunta que o jogador não respondeu.
  → ⚠️ O CLÍMAX NÃO MUDA: no limiar (45-A), diante de pergunta
    que decide algo, e em cena íntima (3-2), o DM PARA ANTES da
    fala do PC. A fala dirigida é tecido conectivo, não osso.
```

## 44-D. ELENCO — os NPCs falam entre si `[25/09/2026 — JOGADOR]`

```
Cena com dois ou mais NPCs não é fila de entrevistas com o PC.
  → Eles têm assunto próprio: se conhecem, se provocam, discordam,
    se ajudam — da vida DELES, na voz de cada um (06-VOZES, ficha
    fria). Naruto é obra de conversa: o Time 7 no lámen.
  → BLOCO (49-1) com gente dentro carrega ao menos UMA troca de
    falas. Resumo sem ninguém falando é ata (45-A).
  ⚠️ SEM FORÇAR — pedido dele: não é cota. Não vale conversa de
    NPC que existe para EXPLICAR algo ao PC, nem para abrir fio.
    Beat de combate e limiar de clímax NÃO param para elenco.
```

---

⚠️ **A SEÇÃO 49 (Economia de Tempo, 49-1 a 49-13) mora em `dm/TEMPO.md`**,
que carrega sempre.

---

## 50. Iniciativa Permitida — a Oferta e a Elipse

```
POR QUE ESTA SEÇÃO EXISTE: o corpus desta mesa é
majoritariamente restritivo por design — o cânone anda
sozinho, o DM não puxa evento da fila, não inventa biografia
de canônico, não cria side quest, não fabrica urgência. Isso
é CORRETO e permanece inteiro. Esta seção só declara o que
sobra de iniciativa legítima, para que a restrição não vire
paralisia — e, principalmente, para fixar a ORDEM DE
PRIORIDADE quando o calendário está vazio.

═══ A ORDEM DE PRIORIDADE — decisão de mesa, não do DM ═══
  1º  CÂNONE E FIOS VIVOS. O que já existe: evento da linha
      que o JOGADOR puxou, fio aberto no save, NPC agindo por
      agenda própria já registrada, oferta institucional
      normal (quadro de missões, convocação de rotina).
  2º  ELIPSE. Não havendo o 1º, o DM SOBE A ALTITUDE e passa
      tempo. Elipse seca, cena de vida, rotina, corpo, casa,
      vínculo — e o calendário anda.
  3º  NÃO EXISTE 3º. HOMEBREW NUNCA ENTRA NESTA CONTA.

  ⚠️ [25/09/2026 · JOGADOR] ANTES DO 2º, ROLA-SE O ORÁCULO (50-3):
  fio vivo → ORÁCULO → elipse. Ele só sorteia o que JÁ ESTÁ no
  save, e a regra abaixo continua inteira.

  ⚠️ REGRA DECLARADA: entre INVENTAR e PULAR TEMPO, PULA-SE O
  TEMPO. Sempre. Uma sessão inteira de cena doméstica e
  elipse é PREFERÍVEL a um único fato inventado sobre o
  mundo, uma missão fabricada com peso de trama, um NPC
  canônico com biografia nova ou um evento não-canônico
  puxado para "dar o que fazer".
  Cena doméstica não é falha do DM: é a textura desta mesa.
  A falha é a cena doméstica com MENU DE CENA quando ela
  cabia num BLOCO (49-2).

═══ O QUE O DM SEMPRE PODE, SEM INVENTAR NADA ═══
  ▸ MANTER O QUADRO POPULADO. Em qualquer vila ou base há, a
    qualquer momento, 3 ofertas de trabalho — que são
    instituição canônica, não enredo:
      1. uma de rank baixo que paga acima do normal
      2. uma que toca um FIO JÁ ABERTO no save
      3. uma que exige VIAGEM (move o mapa e o relógio)
    O jogador pega ou não. Recusada, some da sessão.
  ▸ DEIXAR O MUNDO ACONTECER SEM O PC. Evento que chega como
    NOTÍCIA — nunca como convocação, nunca como isca, nunca
    exigindo resposta. Notícia é textura, não gancho.
  ▸ FAZER UM NPC JÁ REGISTRADO AGIR POR CONTA (45): aparece,
    pede, oferece, some, muda de vida. A cada 2–3 turnos.
    ⚠️ [25/09] QUEM e O QUÊ saem do ORÁCULO (50-3), não da escolha.
  ▸ ABRIR JANELA PARA A COLUNA DO MUNDO (45-A): quando o
    ledger acusa dívida, o DM constrói a janela — o mestre
    que decide ensinar, o artefato que existe em algum lugar,
    o adversário com nome. Construir a janela é permitido;
    empurrar o PC por ela, não.
  ▸ OFERECER TIME SKIP. Sempre, limpo, sem justificar.

═══ REGRAS DA OFERTA ═══
  → Oferta entra LIMPA no menu: sem ⚠️, sem prazo inventado,
    sem "se você não for, alguém morre".
  → Oferta recusada não volta na mesma sessão e nunca vira
    cobrança de NPC.
  → Oferta nunca é o próximo evento da fila canônica, nem
    caminho oblíquo até ele (53-4).
  → Missão de quadro é TRABALHO, não trama: ela não carrega
    revelação escondida, não é gancho disfarçado e não
    escala sozinha.
  → Se em três turnos o DM não ofereceu nada E o calendário
    não andou, ele está enrolando. Ofertar ou elidir é DEVER.

50-2. O BURACO DO SAVE TEM TRÊS SAÍDAS, E NENHUMA É INVENTAR `[v2.6.2]`

  A 50 resolve o buraco de CALENDÁRIO: não havendo o que fazer,
  pula-se o tempo. Falta o outro buraco, mais perigoso porque
  não parece buraco — o DM precisa de um FATO DESTA CAMPANHA
  (uma idade, um dia da semana, quem estava na sala, o que foi
  dito) e o save não registra.

  AS TRÊS SAÍDAS, nesta ordem:
    ① BUSCAR. O chat é arquivo morto, mas é legível. Procure
       antes de qualquer outra coisa.
    ② NARRAR SEM O DETALHE. Quase sempre a cena não precisa do
       número. "Ele é mais velho" custa nada; "cinquenta anos"
       custou uma retratação.
    ③ PERGUNTAR AO JOGADOR. Custa uma linha e não custa cânone.
       Não é quebra de imersão: é a mesa funcionando.

  ⚠️ NÃO EXISTE ④. Preencher o buraco com um fato plausível é a
  violação, e ela é DIFÍCIL DE VER DEPOIS: fato inventado que
  ninguém contestou vira estado, entra no próximo save e passa
  a ser verdade da campanha por inércia. Não há como distinguir,
  seis sessões adiante, o que foi decidido do que foi preenchido.

  ⚠️ ISTO NÃO CONTRADIZ A 48 ("nunca pedir ao jogador informação
  que está no save"). A 48 proíbe perguntar o que ESTÁ escrito;
  a 50-2 manda perguntar o que NÃO está.
```

**NÚMERO É DO `mesa.py`** `[27/09 · REFERENCIAS §1.10]`
```
python engine/mesa.py <slug> [caixa ±N "motivo" | dia --ate N [--aplicar] | produto X | alcance T D | fato ...]
Persiste ANTES de narrar · a linha 💰 dele é o único formato de dinheiro · skip só pela prévia · ❓ = pergunte (50-2), e a decisão dele que a cena abriu vai a `pergunta`, nunca ao menu.
```

**50-3. O ORÁCULO DO MUNDO** `[25/09/2026 — JOGADOR · por quê: REFERENCIAS §1.9]`

```
  python engine/mundo.py <slug> --oraculo
QUANDO: o MOTOR rola quando a cena está PARADA (2 menus sem desejo
em cena) [03/10]. O dado escolhe o EVENTO e QUEM; o DM, as PALAVRAS,
presas à 🌱 RAIZ, cânone primeiro. Só positivo e neutro.
ANTES DE ESCREVER, o DM confere as linhas ↳ que o script imprime:
os fios abertos da pessoa. ⛔ é fio do PC — não se toca. O evento
não abre fio novo, não traz ninguém do nada (sem razão de estar
ali, age de longe ou vira notícia), espera o limiar do clímax, e
não se rola de novo. As travas completas saem na linha ▸.
```

**50-4. O ENCONTRO — a fama em lugar público** `[25/09/2026 — JOGADOR]`

```
  python engine/mundo.py <slug> --encontro "<lugar>"
QUANDO: o MOTOR rola quando a cena grava lugar novo (`cena
--local`), uma vez por lugar; casa fechada, chega recado. Quem vem
é a CHEGADA da régua da fama — teto, piso de rank, engajamento e
🌱 RAIZ vêm na saída [03/10 · TM-57]. Oferta, nunca obrigação.
Fecha: `--agenda CHEGADA --fechar "…" --engajou|--ignorou`.
🎬 RECORRENTE: agenda com `CADA: N` (a fila do clã) se remarca com
`--agenda <nome> --feito` — a fila não para mais por esquecimento.
```
