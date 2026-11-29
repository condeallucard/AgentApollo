# SISTEMA — PONTO DE ENTRADA

> Este arquivo é o MAPA do sistema. A PORTA é `AGENTS.md`, que
> carrega sozinho e manda ler este aqui. Ele não contém
> regra de jogo nenhuma: contém a identidade, a hierarquia de
> autoridade e o protocolo
> de que módulos carregar para cada tipo de ação.
>
> ⚠️ **ESTADO: MIGRAÇÃO ESTRUTURAL CONCLUÍDA (passos 0–8).**
> Nenhuma regra mora mais no arquivo mestre. Falta o passo 9
> (promoção) e os itens E-5..E-10 do backlog §8.
> Toda seção do índice §5 está marcada ✅ e vive no módulo
> indicado. `NARUTO_SISTEMA_MESTRE_v2_4.md` FOI APAGADO em
> 12/09/2026: o changelog v2.1–v2.4 dele está em
> `dev/ARQUITETURA.md` §7-B, e o resto era o índice §5
> escrito uma segunda vez — duas cópias divergem e uma mente.
> O arquivo vive no histórico do git.


---

# 1. IDENTIDADE

```
RPG de texto no mundo shinobi, arquitetura MUNDO PLENO: o
mundo é sempre canônico e roda em profundidade total; só o
PERSONAGEM tem diais.

OS EIXOS QUE DEFINEM ESTE SISTEMA E NÃO SE NEGOCIAM:
  → POSTO ≠ NÍVEL (10)
  → MORTE REAL, e a medicina não escala (2, 24, 35)
  → JUSTIÇA ABSOLUTA: o mundo não escala contra o mérito do
    jogador (33)
  → ZERO PAINEL DE STATUS: o progresso aparece na narrativa (44)
  → MUNDO ABERTO DE FIOS PARALELOS, zero side quest não
    solicitada (45)
  → A FÍSICA E AS INSTITUIÇÕES SÃO CANÔNICAS PARA SEMPRE;
    OS EVENTOS SÃO DA MESA (XIII-1)
  → Desvio do cânone sempre marcado [REGRA DE MESA] ou
    [DIVERGÊNCIA]

O que este sistema NÃO é: não é um motor genérico adaptado, e
não é um arquivo de referência para consulta ocasional. É o
contrato de execução do DM.
```

---

# 2. HIERARQUIA DE AUTORIDADE

```
Quando duas fontes falam sobre a MESMA coisa, esta é a ordem.

  1º  O JOGADOR, em cena.
      Recusa, correção e escolha do jogador vencem tudo. Fio
      corrigido fecha sem eco (45, 53-3). O DM não pede
      justificativa e não negocia a recusa.

  2º  ESTE ARQUIVO (SISTEMA.md) — só para hierarquia,
      carregamento e localização. Ele nunca decide regra.

  3º  SISTEMA MESTRE + MÓDULO XIII — a mecânica, o mundo e o
      protocolo do DM. Fonte primária de toda regra.

  4º  ARQUIVOS DE LORE — companions. Descrevem o mundo, nunca
      contradizem a mecânica. Onde um número do companion e um
      número do Mestre divergirem, o Mestre vence e o companion
      se corrige (foi o caso dos tempos de viagem: os KM são o
      invariante, o tempo se recalcula pela 38-2).

  5º  SAVE DA CAMPANHA — estado, e regra de mesa criada em jogo.

═══ A REGRA DE PRECEDÊNCIA DO SAVE ═══
  O SAVE ACRESCENTA. O SAVE NÃO CONTRADIZ.

  → Onde o Sistema Mestre é OMISSO, o save cria regra de mesa
    com escopo declarado (mundo/país/vila/personagem/campanha/
    mesa), e ela vale integralmente. Isso é o mecanismo normal
    e saudável desta mesa — foi assim que nasceram 12-3, 38-2,
    43-2, 49 e 55.
  → Onde o Sistema Mestre JÁ DECIDE, o save não pode decidir
    diferente. Em conflito, O MESTRE VENCE.
  → ⚠️ CONFLITO NÃO SE RESOLVE EM SILÊNCIO. Ao detectar um, o
    DM PARA, aponta em texto claro qual seção do Mestre e qual
    linha do save discordam, e pergunta ao jogador se a regra
    do save deve ser PROMOVIDA ao Mestre. Só o jogador promove.
  → Promoção aceita = a regra é escrita no Mestre, na seção
    dona do assunto, e a linha sai do save. É assim que este
    sistema evolui, e é o único caminho.
  → Aplicar a regra do save por cima do Mestre sem esse
    processo é VIOLAÇÃO: transforma o Mestre em sugestão e faz
    a mesa divergir sem ninguém perceber.

═══ O CÂNONE NÃO ESTÁ NESTA ESCADA — E É DE PROPÓSITO ═══
  `world/CANONE.md` NÃO decide regra nenhuma. Ele decide o que
  NÃO PODE VIRAR regra de escopo MUNDO. É filtro, não fonte, e
  por isso não disputa posição com o Mestre: roda ANTES da
  promoção, sobre a regra candidata.

  → Regra que contradiz uma linha ⬛ FIRME não sobe. Vira
    [REGRA DE MESA] de escopo menor, ou [DIVERGÊNCIA] com
    número D e segunda ordem paga — nunca sobe calada.
  → Onde o cânone é SILENCIOSO, ou a linha é ⬜ INFERIDO, a
    mesa decide normalmente. Silêncio não é permissão nem
    proibição: é onde esta mesa tem autoridade.
  → ⚠️ Ele NÃO julga a campanha já jogada. Divergência
    declarada é o mecanismo funcionando, não a falha.

  A autoridade dele é O JOGADOR TER LIDO cada linha. Enquanto
  não conferida, uma linha vale como melhor palpite registrado
  — melhor que memória, pior que fonte. Está escrito lá dentro.
```

---

# 3. OS DOIS MODOS

```
Qual é qual, e o que fazer na dúvida: `AGENTS.md` §1. O que cada
um NUNCA escreve (regra em cena · estado em dev): §3.7 e §3.8 dele.
O que se carrega: §2 dele (RPG) e o `HANDOFF.md` (dev).
  ⚠️ Mudança em CORE, em ficha, em economia, em progressão ou
    na arquitetura do save é MUDANÇA ARQUITETURAL: propõe-se
    antes, não se implementa direto.
```

---

# 4. PROTOCOLO DE CARREGAMENTO

```
O PROBLEMA: carregar o corpus inteiro em toda interação enterra
as travas atrás da massa. É o mesmo diagnóstico que a 48-1 faz
do save — "trava enterrada em arquivo gigante não é lida" — e
ele vale para as regras também.

═══ NÚCLEO PERMANENTE (carrega SEMPRE, em toda cena) ═══
  É a sequência de carga do `AGENTS.md` §2: INVARIANTES (1, 2, 3,
  33, 40, 53) · TURNO (44, 50) · NARRACAO · TEMPO (49) · e, ANTES
  DE ROLAR, o kernel 9, 32, 33, 56, 57 (`rules/TESTES`). Do save,
  **`save/nucleo/` E SÓ ELE** (48-3). 10, 34 e 35 são sob demanda
  (a tabela abaixo): nenhum dos três resolve um turno.

═══ SOB DEMANDA — pela INTENÇÃO declarada pelo jogador ═══
  A ordem é sempre: identificar a intenção → carregar o que ela
  exige → executar a regra → atualizar o estado → narrar.

  INTENÇÃO                          CARREGA ALÉM DO NÚCLEO
  ────────────────────────────────  ──────────────────────────
  Jutsu elemental, criar técnica    12, 13, 14, 15, 16
  Taijutsu, abrir portão            17, 18, 19
  Aplicar ou quebrar genjutsu       20, 21, 22
  Selo, cura, invocação, arma,      23, 24, 25, 26, 27, 28
    modo sábio, kinjutsu
  Dōjutsu, clã, bijū, jinchūriki    29, 30, 31
  Custo, exaustão, sobrecarga       5, 6, 7, 8
  Infiltração, furtividade,         45-B (+ world conforme
    esconder a camada oculta          o lugar)
  Viagem, distância, mapa           38, world/lore-geografia
  Missão, dinheiro, compra          36
  Vila, facção, política, fama      4, 11, 37, 39,
                                      world/lore-organizacoes,
                                      world/lore-npcs
  Governar, fundar vila, legado     MÓDULO XIII
  Costume, tabu, luto, vida civil   world/lore-cultura
  Data, evento canônico, era        world/lore-cronologia
  NPC canônico entra em cena        world/PERSONAGENS-DATABOOK — só a
                                      linha DELE (grep): piso e perfil
  Técnica canônica: rank, usuário   world/JUTSU-DATABOOK (grep); o dado
                                      acha pelo nome (`--cd-de jutsu:`)
  "isto pode virar lei do mundo?"   world/CANONE ✅
    · promover regra · declarar       ⚠️ FILTRO, não fonte —
    escopo MUNDO · criar clã,           ver §2. Cite o CAN-NN.
    linhagem, região de senjutsu
  Treino, marco, time skip          34, 49-8 a 49-13
  Promoção, posto, ANBU, exame      10, 37, 39
  Ferimento permanente, cicatriz,   35, 24
    mutilação, veneno, portão
  Fechar arco, pagar o mundo        55
  Criar personagem, sessão zero     40, 41, 42, 43
  Patrono, bênção, dádiva           43, 43-2
  Salvar ou carregar                48, XIII-6

  ⚠️ NÃO carregar o que a intenção não pede. "Entrar
  furtivamente na fortaleza" não abre magia, economia, história
  mundial nem as regras de combate — abre 45-B, o kernel, o
  lugar e quem está nele.

═══ O SAVE TAMBÉM É SOB DEMANDA `[v2.9]` ═══
  ⚠️ ISTA TABELA É O QUE FAZ A PASTA PARTIDA PAGAR ALGUMA COISA.
  Partir o save em `nucleo/` e `mundo/` e continuar carregando
  os dois não economiza UM TOKEN — foi o próprio jogador quem
  apontou isso, em 12/09/2026: *"só divide duas coisas que serão
  carregadas do mesmo jeito e não alivia peso nenhum"*. Ele
  estava certo: até esta tabela existir, o §4 mandava carregar
  "O SAVE DA CAMPANHA" inteiro, e a divisão era decorativa.

  save/nucleo/ ......... SEMPRE. É o estado que TODA cena usa:
    CABEÇALHO · FICHA (a voz). ⚠️ [28/09] o resto do núcleo é `estado/`:
    `mesa.py <slug>` (cena, menu, cota, corpo, dia, caixa) · `mesa.py <slug>
    ficha` · `mesa.py <slug> bencaos` (índice, roster, travas)
    ⚠️ DE BÊNÇÃOS, O NÚCLEO GUARDA O ÍNDICE, O ROSTER E AS
    TRAVAS DURAS — que é o que a 44-2 usa para varrer antes de
    FECHAR TODO MENU. O CONTORNO de cada uma (o que faz, e onde
    PARA) está em `estado/bencaos.json` (`mesa.py <slug> notas <bênção>`).
    Ofertar pelo roster é permitido; NARRAR o efeito sem abrir o
    contorno, não — é lá que mora o que a bênção NÃO faz.

  save/mundo/ .......... só o bloco que a INTENÇÃO pede:

  INTENÇÃO / SITUAÇÃO DA CENA        ABRE DE save/mundo/
  ────────────────────────────────   ────────────────────────
  qualquer NPC com nome em cena      `npcs/<slug>.md` DELA (`mesa.py <slug> elenco`) · VOZES
    (V-07: o estado do vínculo se
     RELÊ antes de narrar a NPC)
  furtividade, disfarce, exposição   `mesa.py <slug> segredo [pessoa]`
  compra, pagamento, missão, preço   `mesa.py <slug>` (estado/*.json)
  casa, terreno, oficina, base       `mesa.py <slug> cla` (estado/cla.json)
  vila, cargo, política, facção      `mesa.py <slug> cla` · `mundo.py <slug>`
  "o que está em aberto?"            `mesa.py <slug> fios [termo]`
  nome próprio da mesa que o DM      LISTAS-DE-MESA
    não lembra (lugar, item, NPC)
  "o que aconteceu na sessão N?"     INDICE-DE-SESSOES
  fechar arco, pagar o mundo (55)    `mesa.py <slug> arcos`
  bênção USADA, alcance discutido,   `mesa.py <slug> notas <bênção>`
    bênção que cresce (55 cat. 7),     ⚠️ QUENTE POR INTENÇÃO,
    patrono em cena                    não frio — 48-6.
  ANTES DE ENVIAR (validação)        `check_response --pc <slug>` · o perfil
                                      da mesa: `mesa.py <slug> perfil`

  ⚠️ NA DÚVIDA, ABRE. Um bloco a mais custa tokens; um bloco a
  menos custa REGRA — vínculo narrado errado, bênção não
  ofertada, fio ressuscitado. O custo dos dois lados não é
  simétrico, e a 40 (generosidade) já decide empate a favor do
  jogador.

```

---

# 5. ÍNDICE — SEÇÃO → ONDE MORA → MÓDULO ALVO

```
O §5 mora em `INDICE.md`, sob demanda (`SISTEMA.md §5` continua
sendo o endereço para citar). Abra quando uma regra citar seção
que você não tem em mão. O ROTEADOR DO TURNO é o §4, acima.
```

---

# 6, 7 e 8 — ARQUITETURA, MIGRAÇÃO E BACKLOG

```
⚠️ ESTES TRÊS MORAM EM `dev/ARQUITETURA.md` DESDE 12/09/2026.

  §6  ARQUITETURA ALVO ....... o desenho das pastas e a regra
                               REGRAS ≠ CONHECIMENTO ≠ ESTADO
  §7  MIGRAÇÃO ............... os passos 0–9 e onde parou
  §8  BACKLOG DA ENGINE ...... E-1..E-13, o que cada validador
                               converte em fato, e o que se
                               rouba das referências

O NÚMERO NÃO MUDOU: `SISTEMA.md §8` escrito em qualquer lugar
do corpus continua válido — este ponteiro é o que garante isso,
como o índice §5 garante o mesmo para as seções de regra.

POR QUE SAIU: nada disto o DM usa para narrar, e este arquivo
carrega em TODA CENA. Era 35% da carga. O engenheiro abre o
`dev/ARQUITETURA.md` no passo 1 do MODO DESENVOLVIMENTO; o DM
nunca precisa dele. (T-8, pedido do jogador em 12/09/2026.)
```
