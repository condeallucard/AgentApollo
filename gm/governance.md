# Nobreza, casas e governo — como mestrar

> Fonte: SM §24-A, §29, §30, §30-A, §30-A-1, §30-A-2, §30-B, §30-C, §38
> (arco-mestre). Números em `rules/domain.json`; contas pelo engine:
> `python3 -m engine domain <c> <domínio>`.

## Ascensão social (SM §29)

Escada (padrão Asura): plebeu → cidadão próspero → **cavaleiro** (a porta
plebeia) → baronete/barão → visconde → conde → marquês → duque → rei.
Caminhos: feito a serviço da coroa · casamento (famílias PROPÕEM ao PC
valioso) · serviço de corte · compra disfarçada (cara, malvista) ·
conquista/fundação na periferia. O título dá terra, corte, imunidades,
casamentos e ACESSO — e obrigações (impostos, leva militar, política).
Corte é masmorra social: testes de CAR/INT; erro de etiqueta em Asura custa
mais que erro de espada.

**Toda casa, família ou organização criada em jogo nasce com soberania**
(o engine exige `sovereignty` na facção): `vassala` (de quem — `of`),
`mercante_sem_titulo`, `soberana` (com `justification`: por que ninguém a
anexou) ou `subordinada` (opera dentro de outro poder — guilda local,
bando, ordem — `of`). **Toda regra de mesa** registrada carrega escopo
(`world/table_rules.json`: `mundo`, `reino:<id>` ou `dominio:<id>`).

## Mapa político e disciplina (SM §30)

Quando a campanha vira política, registre em `world/political_map.json`
4–8 potências: nome, escala, capital, população (régua do §24-A),
`relation_to_pc`, agenda (o que cada uma quer) e, para governo, os 4 eixos
da régua entre tronos (economia, militar, legitimidade, sentimento popular).
O mapa é FIXO: reino não muda de tamanho nem surge do nada. **Nenhuma
retaliação de reino/facção fora do mapa** (o engine recusa evento hostil
de facção ausente — `POLITICAL_DISCIPLINE`). Ameaça nova entra no mapa
primeiro, nomeada e com motivo.

## A ficha de domínio (SM §30)

`world/domains/<id>.json` (o engine valida):

```json
{"id": "dom_vale", "nome": "Vale de …", "escala": "condado", "escala_populacao": "cidade_media",
 "populacao": 30000, "capital": "loc_…", "prosperidade": "prospero",
 "tesouro_copper": 400000, "renda_estacao": 900000, "despesa_estacao": 600000,
 "fontes": ["agricultura", "rota"], "militar": "…", "faccoes_internas": ["…"], "vizinhos": {"fac_…": "neutro"},
 "problemas_abertos": ["…"], "projetos": [{"nome": "muralha", "custo": 0, "estacoes_restantes": 3}],
 "ministros": [{"npc": "npc_…", "pasta": "fazenda", "traco": "avarento", "origem_da_confianca": "…"}],
 "sentimento": {"loc_…": {"aprovacao": 60, "devocao": 40}}}
```

**Piso de população** (SM §24-A, fonte única): na dúvida, para cima; vila
"com dezenas de habitantes" é erro (`POPULATION_FLOOR`).

Campos de governo que o engine confere (todos opcionais, exceto onde dito):
`imposto` (fração; fora de 10–25 % avisa `TAX_OUT_OF_BAND`) · `ministros[]`
com `verba_estacao_copper` e `delegacao` (`verba` | `circuito_fechado` +
`gatilhos`) — a soma das verbas cabe na `despesa_estacao` (`DOMAIN_BUDGET`),
uma pessoa por pasta, nunca o PC · `projetos[]` (`nome`,
`custo_estacao_copper`, `estacoes_restantes`, `status`) · `divida[]`
(`credor`, `principal_copper`, `juros_estacao`) — tesouro negativo exige
dívida que o cubra (`DEBT_UNREGISTERED`) · `militar` (`guarda`,
`cavaleiros`, `leva`) proporcional à população (`MILITARY_PROPORTION`,
exceção com `reason`) · `regente` (NPC vivo) · `casa` (facção), `suserano` e
`tributo` (vassalo sem eles avisa `VASSAL_OBLIGATIONS`) · `tratados[]`
(`com` no mapa político) · `estacao_processada` e `historico` (escritos pelo
fechamento da estação).

## Ciclo da estação (4x por ano)

Num turno `world.domain` por estação (a troca de estação aparece nas
pendências do tick como "Estação nova em <domínio>"):

```bash
python3 -m engine turn new <c> --input "" --type world.domain
python3 -m engine domain <c> <domínio> --season --turn T…   # conta + operações no turno
```

O engine fecha a estação **aberta mais antiga** (skip não apaga estação:
feche uma por vez, em ordem; `DOMAIN_SEASON_OPEN` avisa o atraso) e recusa
fechar a mesma duas vezes (`DOMAIN_SEASON_TWICE`). O `apply` recalcula a
conta (`DOMAIN_SEASON_MISMATCH` se alguém mexeu) e exige ≥ 1 evento com
`"domain": "<id>"` (`DOMAIN_EVENT_REQUIRED`) e, para cada pasta com verba, a
linha em `domain_reports` (`{"domain", "pasta", "ministro", "relatorio"}` —
`DELEGATION_REPORT`). Passos:
1. renda − (despesa declarada + juros da dívida + tributo + custo dos
   projetos) = saldo do tesouro; projetos avançam e os concluídos viram
   evento;
2. **um evento de domínio** no mínimo (colheita, disputa, proposta de
   vizinho, bandidos, oportunidade);
3. projetos avançam;
4. o **conselho age com personalidade**; pasta com verba aprovada
   **executa sozinha** e o relatório mostra o que foi feito (SM §30).
**Leis locais** com efeito mecânico: `world/table_rules.json` com
`scope: dominio:<id>` e `lei: {"tema": "escravidao", "status": "crime"}`
torna crime no domínio o que é legal no reino ao redor (e vice-versa,
`rules/laws.json`); a partir daí o engine exige evento `crime` para o ato ali.
Decisões de governante (conteúdo real): impostos, justiça, leis locais,
diplomacia, sucessão. Guerra de domínio: estratégica → tática (1–2 batalhas
em cena) → consequência (mapa, mortos com nome, tratados). Na ficha,
`guerras: {<id>: {contra, casus_belli, fase, estrategica: {comandante, roll},
batalhas: [{id, local, pc_presente, moral_roll, resultado}], consequencia:
{mortos_com_nome, mapa|tratado}}}` — `contra` no mapa político
(`POLITICAL_DISCIPLINE`); a fase só avança com a camada anterior feita
(`WAR_LAYERS`): INT do comandante rolado (`check`, log_id) e moral 2d6 +
liderança (`roll`) por batalha (`WAR_ROLL`); encerrar exige mortos com nome
(status `dead`) e mapa ou tratado (`WAR_CONSEQUENCE`).

**Atração populacional** (SM §30): `campanhas_atracao: {<id>: {alvo,
mensagem, inicio_day}}`; população sobe com `reason: migracao:<id>` — nada
antes de 14 dias, onda (> 10 %) só depois de 60 (`ATTRACTION_TOO_FAST`);
sem causa, acima de 2 % num turno é `POPULATION_JUMP`; mirar quem tem
tratado com o domínio é `ATTRACTION_ALLY`. O tick lembra a reação do alvo
até existir fio com ele e o domínio em `related`.

## Ministros (SM §30-A)

Toda pasta é uma **pessoa** introduzida e desenvolvida em cena ANTES de
assumir (o engine exige um evento anterior com o NPC como ator ou
testemunha — `MINISTER_UNINTRODUCED`); o critério de escolha é do PC.
Ministro morto deixa a pasta órfã: o mesmo turno remove-o da ficha e, se
houver, nomeia um sucessor já apresentado (`MINISTER_REF`). Nomeado = **confiável por padrão**:
traição só como arco construído com sinais anteriores, nunca twist de
bandeja. Continua NPC do mundo vivo (opina, discorda, tem limites).
- **Inteligência** (§30-A-1): rede híbrida humana + mágica, velocidade-
  espelho do dial de deslocamento do PC; proativa ("Enviado da Ministra:
  …"); ordens resolvem **sem rolagem** por padrão — o risco é político
  (exposição, incidente), não falha de dado. Vira cena jogada só contra
  rede rival de porte comparável ou se o jogador quiser jogar.
- **Fazenda** (§30-A-2): banco central, crédito estruturado, papel-moeda
  com lastro, dívida pública são **monopólio** do PC (mundo
  pré-científico); vizinhos só reagem (inveja, aliança, espionagem). Nunca
  suprimir o ganho; colapso só com causa narrativa real.
  Na ficha: `banco` = `{nome, moeda: {nome, emitido_copper, lastro},
  reservas_copper, reserva_minima, depositos_copper, emprestimos_copper,
  juros_estacao, confianca}` (`BANK_SCHEMA`). Só com PC reencarnado; facção
  nativa com banco é `MONOPOLY_REPLICATED`. Tesouro e reservas mudam com
  `reason` (`TREASURY_UNSOURCED`); notas e depósitos sobem só com reservas ≥
  mínimo (`BANK_RESERVE`); confiança cai com `causa:<…>` e causa real no
  turno ou reserva já abaixo do mínimo (`BANK_RUN_UNCAUSED`). O tick lembra a
  reação dos vizinhos até existir fio com o domínio e um poder do mapa
  político em `related`.
- **Delegação em circuito fechado** (opcional): gatilhos objetivos +
  relatório periódico de 2–3 frases; o governante intervém só em mudança
  estrutural.

## PIB e régua entre tronos (SM §30-B)

Produção anual ≈ população × per capita (faixa de prosperidade); tesouro é
fração (impostos 10–25 %). Rodar a conta em momentos de decisão (guerra,
tratado, bloqueio) e registrar no mapa político. Rotas comerciais são
mecânica ativa: quem controla os pontos de passagem; cortar/abrir uma rota
muda a faixa de prosperidade na estação seguinte. Proporcionalidade: casa
pequena não banca exército de reino.

## Governo vivo (SM §30-C)

- **Órgãos com rosto:** ministérios, guarda com comandantes nomeados,
  **guilda local** com aventureiros recorrentes, corte com cotidiano, o povo.
- **Sentimento popular** por região (0–100): aprovação (o governo é bom?) e
  devoção (amam o governante?). Atualize a cada decisão pública e estação
  e **narre o nível na rua** sem o jogador pedir.
- **Presença pública (regra dura):** toda cena do PC em espaço público do
  próprio domínio mostra a reação do povo, proporcional à devoção; beleza
  ou CAR 20+ é notada SEMPRE, em qualquer terra.
- **Ritos do poder:** audiências (1 memorável por estação), cerimônias
  (palco e alvo de conspiração), petições e delegações.
- **Atração populacional:** rumor em dias-semanas, migrantes em semanas,
  onda em meses; capacidade de absorção escala junto ou vira crise; reino
  que perde gente reage.

## Arco-mestre (SM §38): o Canto → a Casa → o Território → o Reino → o que o jogador perseguir

O GM sabe em que escala está e PLANTA a seguinte desde cedo; cada escala
contém as anteriores vivas; o jogador dita o ritmo. O inimigo final de uma
campanha ascensional não ataca o poder do PC: ataca o que ele construiu.
