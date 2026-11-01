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

O mapa (`world/political_map.json`) nasce em camadas no `creation.world`:
os vizinhos do PC e, do cânone, um poder de `reino` e um de `mundo`
(`rules/domain.json#political_discipline`); na política, 4–8. Cada poder:
nome, `scale`, capital, população (§24-A), `relation_to_pc`, `agenda` (o
que quer), `face` (rosto com nome), `wound` (por que quer), `clock` (ou o da
facção; anda no tick; `on_complete`: se ninguém impedir) e, para governo,
`throne_axes`.
O mapa é FIXO: reino não muda de tamanho nem surge do nada. **Nenhuma
retaliação de reino/facção fora do mapa** (`POLITICAL_DISCIPLINE`). Ameaça
nova entra no mapa primeiro, nomeada e com motivo.

## A ficha de domínio (SM §30)

`world/domains/<id>.json` (o engine valida e avisa; opcional o que não é dito):

```json
{"id": "dom_vale", "nome": "Vale de …", "escala": "condado", "escala_populacao": "cidade_media",
 "populacao": 30000, "capital": "loc_…", "prosperidade": "prospero", "imposto": 0.15,
 "tesouro_copper": 400000, "renda_estacao": 900000, "despesa_estacao": 600000,
 "fontes": ["agricultura", "rota"], "militar": {"guarda": 300, "cavaleiros": 20, "leva": 1500},
 "faccoes_internas": ["…"], "vizinhos": {"fac_…": "neutro"}, "problemas_abertos": ["…"],
 "projetos": [{"nome": "muralha", "custo_estacao_copper": 20000, "estacoes_restantes": 3, "status": "andamento"}],
 "ministros": [{"npc": "npc_…", "pasta": "fazenda", "traco": "avarento", "origem_da_confianca": "…",
                "verba_estacao_copper": 50000, "delegacao": "verba"}],
 "divida": [{"credor": "fac_…", "principal_copper": 0, "juros_estacao": 0.02}],
 "casa": "fac_…", "suserano": "fac_…", "tributo": 0.1, "regente": "npc_…", "tratados": [{"com": "fac_…"}],
 "sentimento": {"loc_…": {"aprovacao": 60, "devocao": 40}}}
```

- **Piso de população** (SM §24-A, fonte única): na dúvida, para cima; vila
  "com dezenas de habitantes" é erro.
- Imposto de 10–25 %; a soma das verbas cabe na `despesa_estacao`; uma
  pessoa por pasta, nunca o PC; `delegacao: circuito_fechado` exige
  `gatilhos`; tesouro negativo exige dívida que o cubra; militar
  proporcional à população (exceção com `reason`); `regente` é NPC vivo;
  vassalo tem `suserano` e `tributo`; `tratados[].com` está no mapa político.

## Ciclo da estação (4x por ano)

Num turno `world.domain` por estação (a troca de estação aparece nas
pendências do tick como "Estação nova em <domínio>"):

```bash
python3 -m engine turn new <c> --input "" --type world.domain
python3 -m engine domain <c> <domínio> --season --turn T…   # conta + operações no turno
```

O engine fecha a estação **aberta mais antiga** (skip não apaga estação:
uma por vez, em ordem), recalcula a conta no `apply` e exige ≥ 1 evento com
`"domain": "<id>"` e, por pasta com verba, a linha em `domain_reports`
(`{"domain", "pasta", "ministro", "relatorio"}`). Passos:
1. renda − (despesa declarada + juros da dívida + tributo + custo dos
   projetos) = saldo do tesouro; projetos avançam e os concluídos viram
   evento;
2. **um evento de domínio** no mínimo (colheita, disputa, proposta de
   vizinho, bandidos, oportunidade);
3. o **conselho age com personalidade**; pasta com verba aprovada
   **executa sozinha** e o relatório mostra o que foi feito (SM §30).

**Leis locais** com efeito mecânico: `world/table_rules.json` com
`scope: dominio:<id>` e `lei: {"tema": "escravidao", "status": "crime"}`
torna crime no domínio o que é legal no reino ao redor (e vice-versa,
`rules/laws.json`); a partir daí o engine exige evento `crime` para o ato ali.
Decisões de governante (conteúdo real): impostos, justiça, leis locais,
diplomacia, sucessão. **Guerra de domínio:** estratégica → tática (1–2
batalhas em cena) → consequência (mapa, mortos com nome, tratados). Na
ficha, `guerras: {<id>: {contra, casus_belli, fase, estrategica: {comandante,
roll}, batalhas: [{id, local, pc_presente, moral_roll, resultado}],
consequencia: {mortos_com_nome, mapa|tratado}}}`: `contra` no mapa político;
a fase só avança com a camada anterior feita (INT do comandante pelo
`check`, moral 2d6 + liderança pelo `roll` por batalha); encerrar exige
mortos com nome (`status dead`) e mapa ou tratado.

**Atração populacional** (SM §30): `campanhas_atracao: {<id>: {alvo,
mensagem, inicio_day}}`; população sobe com `reason: migracao:<id>`, nada
antes de 14 dias e onda (> 10 %) só depois de 60; sem causa, no máximo 2 %
por turno; não se mira quem tem tratado com o domínio. O tick lembra a
reação do alvo até existir fio com ele e o domínio em `related`.

## Ministros (SM §30-A)

Toda pasta é uma **pessoa** introduzida e desenvolvida em cena ANTES de
assumir (evento anterior com o NPC como ator ou testemunha); o critério de
escolha é do PC. Ministro morto deixa a pasta órfã: o mesmo turno o remove e,
se houver, nomeia um sucessor já apresentado. Nomeado = **confiável por
padrão**: traição só como arco construído com sinais anteriores, nunca twist
de bandeja. Continua NPC do mundo vivo (opina, discorda, tem limites).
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
  juros_estacao, confianca}`, só com PC reencarnado (facção nativa com banco
  é recusada). Tesouro e reservas mudam com `reason`; notas e depósitos sobem
  só com reservas ≥ mínimo; confiança cai com `causa:<…>` real. O tick lembra
  a reação dos vizinhos até existir fio com o domínio e um poder do mapa
  político em `related`.
- **Delegação em circuito fechado** (opcional): gatilhos objetivos +
  relatório periódico de 2–3 frases; o governante intervém só em mudança
  estrutural.

## Cargos e mandatos

Quando um órgão (conselho, guilda, coroa, casa) cria um cargo, uma
investigação ou uma delegação, o fato diz o que ele **pode ver, pedir ou
ordenar, de quem, e com a ordem de quem** ("a investigação abre qualquer
livro e quarto da Casa sem pedir licença"). O que o fato não limita **não
está limitado**: o GM não inventa limite que o estado não tem. Um NPC pode
contestar o escopo (papel NPC), mas a contestação é fala dele, nunca regra
do mundo; mudar o escopo pede o mesmo órgão, em cena.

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
