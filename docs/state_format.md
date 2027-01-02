# Formato dos arquivos de estado (JSON)

> Contrato entre o agente, o engine (`engine/`) e o validador.
> `schema_version: 1`. Prosa (resumos, crônica, episódica) é Markdown;
> **todo número e todo estado é JSON**.

## Convenções

- JSON UTF-8, indentação de 2 espaços, chaves em `snake_case`, texto em
  português. Arquivos terminam com newline.
- **IDs**: `pc_*`, `npc_*`, `fac_*`, `loc_*`, `quest_*`, `thread_*`,
  `item_*` (livres, snake_case); séries do engine: `T000001` (turno),
  `S0001` (sessão), `E000001` (evento), `K0001` (conhecimento), `F0001`
  (fato), `R0001` (rumor), `M0001` (memória persistente), `SCH0001`
  (agendado). No cânone: `char_*`, `race_*`, `loc_*`, `org_*`, `era_*`,
  `evt_*`, `creature_*`, `item_*`, `MT-CAN-NN`.
- **Ranks**: `iniciante`, `intermediario`, `avancado`, `santo`, `rei`,
  `imperial`, `deus`. Rank de guilda: `F`…`S`.
- **Dinheiro**: inteiro em **cobres** (1 prata = 100; 1 ouro Asura = 2.000).
- **Tempo**: `day` = dia absoluto (`year*360 + season_index*90 + day-1`);
  `minute` = 0–1439.
- **Caminhos** em operações: relativos à raiz da campanha.
- Arquivos **gerenciados pelo engine** (o agente não os altera por
  operação): `campaign.json`, `world/clock.json`, `events/`, `turns/`
  aplicados, `memory/episodic/`, `memory/chronicle.md`,
  `memory/persistent.json`, `knowledge/`, `world/facts.json`,
  `world/rumors.json`, `scene.json`. Eles mudam pelos campos dedicados do
  turno (`events`, `knowledge_changes`, `facts`, `rumors`, `memory`,
  `time`, `scene`).

---

## `campaign.json`

```json
{
  "schema_version": 1,
  "id": "demo_roa",
  "title": "Cinzas de Fittoa",
  "universe": "mushoku_tensei",
  "preset": "mundo_pleno_v7",
  "status": "active",
  "revision": 3,
  "player_character": "pc_rudi",
  "config": {
    "origin": "native",
    "background": null,
    "starting_power": "definido_na_criacao",
    "travel": "canonico",
    "patron": null,
    "_comment": "Reencarnado: background = {previous_life, profile: especialista|generalista, domains: [...], domain_skills: {domínio: [perícias de rules/checks.json#skills]}} (SM §5-A; domain_skills opcional, é onde o check --domain dá vantagem; soul = {name, work, voice, kind: alma|inspirada} opcional, voz de personagem de outra obra: alma = a alma anterior era ele (SM XI-5-A caminho 1), inspirada = alma própria com a personalidade dele; a voz vai à régua 🎭 e o nome vale em [Antecedente: <nome>]). Com patrono: patron = {id, name, domain, personality, why_this_soul, presence, counterpart, intervention} (SM XI-3)",
    "supreme_gifts": [],
    "blessings": [],
    "heritage": "off",
    "pace": "acelerado_total",
    "world_pace": "instantaneo",
    "difficulty": "narrativa",
    "content": {"themes": {"slavery": "present", "violence": "present", "tragedy": "present"}},
    "language": "pt-BR",
    "offline_time": "none",
    "npc_initiative_every_turns": 3
  },
  "session": {"current": "S0001", "open": true},
  "current": {"turn": "T000003"},
  "counters": {"turn": 4, "event": 5, "knowledge": 12, "fact": 4, "rumor": 2, "memory": 3},
  "last_checkpoint": {"revision": 3, "note": "fim da cena na guilda"}
}
```

`start_day` é o dia absoluto em que a campanha nasceu (o marco da fila do cânone). `config.pc_no_lugar_de` (um id do
cânone ou lista): a figura cujo lugar o PC ocupa (o PC no lugar do Naruto) não existe no mundo (`PC_TOOK_THE_PLACE`), o
`canon get|search` da mesa a marca 👤 e o evento da fila com `protagonist` dela é do PC. O preset do universo
(`engine new --preset`; sem ele, o 1º) pode trazer `seed`: `{"entities/factions/<id>.json": {…}, "world/locations/<id>.json":
{…}}`, o mundo que o ponto de entrada já tem, e `append`: `{"world/political_map.json": {"powers": [...]}, "threads.json":
{"threads": [...]}}`, itens somados às listas que o `_template` já tem (o mapa político e os fios do cânone).

`revision` sobe 1 a cada turno aplicado. `counters` guardam o próximo
número livre de cada série. O agendado não tem contador: o `SCH` sai do maior
id em `agent_state/world.json#scheduled` (o `schedule` que campanha antiga
traz é morto). `config.session_long_turns` (padrão 50): passou disso em turnos
de jogo na sessão aberta, o recap e o `turn new` lembram o `/salvar` e o `/sair`.
`config.checkpoint_turns` (padrão 12; 0 desliga): passou disso em turnos de jogo aplicados depois do
cursor da mesa (`campaigns/<c>/RETOMAR.md`, "Escrito em"), ou `config.checkpoint_kb` (padrão 120; 0 desliga) em KB dos
turnos aplicados depois dele, com os meta, o `turn new` mostra o `⏳ checkpoint` a cada turno acima de um dos tetos:
`/salvar` no próximo menu fora de luta, sem fechar a sessão, e chat novo sugerido no OOC. O `retomar --mode jogo` do
`/salvar` imprime a revisão de vínculo, fama e ganchos da sessão aberta.

## `scene.json` — memória imediata

```json
{
  "location": "loc_roa_guilda",
  "time_label": "fim de tarde",
  "present": ["pc_rudi", "npc_hanna"],
  "situation": "Hanna estende o cartão da quest dos lobos; Lilia espera a resposta.",
  "recent": ["Rudi pergunta pelos lobos", "Hanna explica o moinho"],
  "last_image": "o cartão de madeira entre os dedos de Hanna",
  "pending_menu": {
    "options": ["Aceitar a quest", "Pedir detalhes do moleiro", "Convidar Lilia", "Ir ao ferreiro", "Recusar"],
    "free": "6. Outra ação (descreva)",
    "served_turn": "T000003"
  },
  "pending_question": null,
  "updated_turn": "T000003"
}
```
`time_label` é texto livre, mas o período ("começo da noite", "fim da manhã") e o "dia N"
são lidos pelo `validate`: fora de `rules/calendar.json#day_periods` (folga de 1 h) dá
`TIME_LABEL_CLOCK`. Turno que consome horas avança o relógio com `time`; o rótulo que o turno
não regravou e que o relógio desmente o apply refaz como "<período> do dia N". A hora que a
narração afirma ("São 17h12.", "Às 18h30," abrindo a frase) cai entre o relógio do início e o do
fim do turno, com folga de 10 min, ou o apply recusa (`NARRATED_HOUR`); o 🧭 do `turn new` traz o
relógio em hh:mm. Quem está em
`present` tem a ficha no `location` da cena (`SCENE_LOCATION_MISMATCH`; o patrono fica de fora).
`present` é a cena do **fim** do turno: no turno composto, quem decide e sai no meio (o time a
buscou, o agendado) fica fora dele, e a decisão dela vale (`SKIP_PAST_DESIRE` lê o `present`).

`pending_menu` = menu servido e ainda não escolhido. Na retomada, o GM o
serve igual (mesmos números, mesmas opções). Só o turno de cena com `narrative` o
consome: o turno `meta.*` (mesmo com nota OOC), o `world.revisao` e o tick sem narrativa preservam o menu
e o `last_image`; o meta que traz `menu` o serve de novo.

---

## `world/`

```json
// world/clock.json
{"calendar": "k_armored_dragon", "year": 450, "season": "primavera", "day": 12, "minute": 540, "absolute_day": 162011}

// world/state.json
{"conditions": [{"id": "cond_chuvas", "kind": "clima", "scope": "loc_grande_floresta", "description": "Estação de chuvas", "since_day": 161990, "until_day": 162080, "price_modifiers": {}}]}

// world/political_map.json  (SM §30)
{"powers": [{"id": "fac_casa_boreas", "name": "Casa Boreas Greyrat", "scale": "regiao", "capital": "loc_roa", "population": 1500000, "prosperity": "prospero", "relation_to_pc": "neutral", "agenda": "…", "face": "Sauros", "wound": "…", "clock": {"name": "…", "segments": 6, "filled": 0, "cadence_days": 30, "next_tick_day": 162030, "on_complete": "se ninguém impedir: …"}}]}
// scale ∈ rules/domain.json#political_discipline.scales; a criação exige um poder de reino e um de mundo (WORLD_LAYERS)

// world/facts.json
{"facts": [{"id": "F0001", "statement": "Gorm compra metal roubado", "about": ["npc_gorm"], "tags": ["crime"], "domain": "world", "secret": true, "established": {"turn": "T000002", "day": 162011, "by": "oracle"}}]}

// world/rumors.json
{"rumors": [{"id": "R0001", "about_event": "E000003", "statement": "um mago matou VINTE bandidos", "accurate": false, "origin": "loc_roa", "started_day": 162011, "reach": [{"to": "loc_roa", "day": 162012}, {"to": "loc_fittoa", "day": 162041}], "delivered": ["loc_roa"]}]}
// rumor que conhece o PC por outro nome (profile.aliases, guild.alias) leva "as": "<nome>" no campo rumors do turno: a fama
// dele vai para world/fame.json#names.<nome> (rules/social.json#fame.names); nome que a ficha não tem é recusado (REF).
// Rumor já gravado sem o nome: {"rumor": "R0004", "as": "Wyn"} no campo rumors (só marca o nome; não muda o texto)
// Rumor sobre o PC que cita outro nome dele diz a conta (RUMOR_NAME): "as" com o nome do grupo ou com o nome verdadeiro
// (o PC pelo título, "o rei dos Quincy"; gravado sem "as"). Rumor entregue que não move a fama ali: {"rumor": "R0006",
// "fame_settled": "<motivo>"} grava "fame_settled": {day, turn, reason} (rules/social.json#fame.due; o que chega depois deve de novo)
// A fama paga o rumor só na operação que cita o id dele no reason ("R0006 chegou a Ars"), na conta do "as" (fame.due.paid_by).
// O título do grupo na conta do grupo ("o líder dos Quincy" com "as": "Quincy") pede "as_why": "<motivo>" (RUMOR_NAME, gravado
// no rumor); trocar a conta já marcada: {"rumor": "R0003", "as": "<nome, ou o verdadeiro>", "as_why": "<motivo>"}, que fica em
// "as_changed": [{from, to, day, turn, reason}] (fame.names.change)
// Rumor antigo (corria antes da cena: backstory, lenda local) leva "started_day" no passado (turn add rumor --since -N|"-4 anos"|<dia>):
// o alcance conta desde aquele dia e o que o tempo já cobriu chega no mesmo apply; dia no futuro é recusado (SCHEMA).
// "weight": notavel | extraordinario (turn add rumor --peso) divide o prazo por 2 ou 4 e fica gravado; sem ele, comum. O alcance
// soma os povoados do domínio pequeno e os ligados por rota (rules/social.json#rumor_propagation); {"rumor": "R…", "reach":
// "refazer", "weight": "<peso>"} num meta.retcon refaz o alcance com o peso novo.
// Na origem o rumor não "chega": vira conversa do lugar no dia seguinte (mesmo assentamento), e o tick diz "espalhou-se".

// world/prices.json  (SM §24) — item da tabela fica na faixa (alargada pelos modificadores regionais: PRICE_RANGE);
// o mesmo item na mesma região mantém o preço registrado (PRICE_DRIFT). Mudança legítima declara
// "variation": {"kind": "regiao|evento|raridade|negociacao", "note": "…"} (rules/economy.json#price_rules.variation_kinds)
{"practiced": [{"item": "espada_boa", "region": "loc_roa", "price_copper": 1200, "turn": "T000002", "basis": "rules/economy.json#items.espada_boa"},
               {"item": "espada_boa", "region": "loc_roa", "price_copper": 1600, "turn": "T000040", "basis": "último praticado",
                "variation": {"kind": "evento", "note": "ferro racionado pela campanha dos Boreas"}}]}

// venda de pessoa (rules/laws.json#transfer): "subject" (quem é vendido) e "buyer" (personagem ou facção);
// no mesmo turno o selo da ficha passa a ter owner = buyer (SEAL_OWNER). Na ficha: conditions[] =
// {"id": "selo_obediencia", "owner": "<personagem|facção>", "since_turn": "T…"}
{"practiced": [{"item": "escravo_adulto", "region": "loc_basherant", "price_copper": 6000, "turn": "T000012", "basis": "mercado de Basherant",
                "tags": ["escravo"], "subject": "npc_brann", "buyer": "npc_garrick"}]}

// world/locations/<id>.json — local criado ou alterado pela campanha
{"id": "loc_roa_guilda", "canon_ref": null, "name": "Filial da Guilda de Roa", "kind": "edificio", "parent": "loc_roa", "fauna_band": null, "state": "movimentada", "changes": [{"turn": "T000002", "description": "janela quebrada"}]}
// casa de adultos (bordel, casa de prazer): "adult_venue": true vale para o local e os filhos (parent). O NPC novo ali rola a raça
// com o filtro adulta, e a ficha de aparência infantil ou de corpo não adulto que o turno cria, põe ou move para lá é recusada
// (CHILDLIKE_IN_ADULT_VENUE; policies/content.md). O quarto com parent na cidade, não na casa, leva o campo também
{"id": "loc_casa_prazer_ars", "name": "…", "kind": "edificio", "parent": "loc_ars", "adult_venue": true}
// lugar privado (o quarto, o banho, o gabinete): "private_to" é a lista de quem entra como em casa (vazia = só o PC). Os
// outros entram com motivo gravado e batem; sem decisão com motivo no turno, SCENE_PRIVATE (rules/social.json#scene_cast)
{"id": "loc_quarto_ana", "name": "…", "kind": "edificio", "parent": "loc_casa_ana", "private_to": ["npc_bruno"]}
// assentamento com população: "size" ∈ rules/domain.json#population_floor e "population" acima do piso (SM §24-A)
{"id": "loc_vila_nova", "name": "…", "kind": "vila", "parent": "loc_fittoa", "size": "aldeia", "population": 320}
// lugar onde subir de nível não cura (a missão do Job Change, rules/system.json#class.trial no SL): "level_heals": false nele
// ou num pai cala o LEVEL_UP_HEAL do apply
{"id": "loc_missao_classe", "name": "…", "kind": "portal", "parent": "loc_seul", "instant": true, "level_heals": false}

// world/fame.json  (SM §28) — por região, 0–100; epítetos escolhidos pelo MUNDO. Renome que sobe ou reputação que muda
// exige, no mesmo turno, evento na cadeia da região ou rumor nascido/entregue ali (FAME_UNSOURCED; exceção: reason
// sete_potencias:<assento>). Devoção do domínio (sentimento.<região>.devocao) muda no máx. ±10 por turno (DEVOTION_JUMP) e
// só com cena pública ali, lenda que chegou ou o evento da estação (DEVOTION_UNSOURCED). Facção-culto: "venerates": "<personagem>"
// A fama sob outro nome do PC (identidade de guilda, disfarce) fica em "names" e não soma na do nome verdadeiro
// (rules/social.json#fame.names); a mesma origem vale, e o limiar da reação à anomalia vale para cada nome.
// No universo com fame.by_story (Solo Leveling), a região de um país leva "relation": "<como o país vê o PC e por quê>"; o fato
// nacional ou global nascido fora fica devido ali, e a operação diz público:<…> <porquê> no reason (FAME_AUDIENCE).
{"regions": {"loc_roa": {"renome": 12, "reputacao": 60, "epithets": ["o escriba das águas"]}},
 "names": {"Lua": {"regions": {"loc_roa": {"renome": 30, "reputacao": 70, "epithets": ["a do cajado torto"]}}}}}

// world/table_rules.json  (SM §29) — toda regra de mesa com escopo; "lei": {"tema", "status": crime|legal} sobrescreve rules/laws.json no escopo
// (ex.: escravidão abolida no domínio do PC). Onde o tema é crime, o ato exige evento type crime no turno (CRIME_UNRECORDED).
// "nomes_herdados": ["dom:<pc>", "linhagem:<pc>"] = quem carrega traço dessas fontes pode ter técnica com o nome de uma
// Herança do PC (exceção da mesa ao names_are_pc_vocabulary; a Herança em ficha de NPC segue HERITAGE_NOT_PC)
{"rules": [{"id": "TR0001", "text": "escravidão abolida no domínio", "scope": "dominio:dom_vale", "turn": "T000040"}]}

// world/domains/<id>.json  (SM §29–30-C) — ficha de domínio; campos de governo e ciclo da estação em gm/domain.md; mesadas da casa: rules/domain.json#household
// turno de fechamento: "domain_seasons" (escrito por `domain --season --turn`) + "domain_reports": [{"domain", "pasta", "ministro", "relatorio"}] e, por instituição, [{"domain", "instituicao", "dono", "resultado": "produziu|falhou|nada", "relatorio"}] (rules/domain.json#institutions)
// a aprovação muda com reason "alcance:local|regiao|reino" no op (APPROVAL_STEP); a legitimidade sai do trono (#legitimacy)
// o fechamento segue config.world_pace (realista|rapido|instantaneo; rules/calendar.json#world_pace): estação, mês ou semana; os
// campos *_estacao ficam na unidade da estação e o fechamento cobra a fração; projeto e maturação contam fechamentos
// "investimentos": [{id, nome, tipo: comum|inovacao, capital_copper, natureza, margem, pracas}] (rules/domain.json#investment):
// o capital se paga no mesmo turno com reason "investimento:<id>" (INVESTMENT_UNPAID); inovação só do PC reencarnado (INNOVATION_NATIVE),
// praça no domínio, com rota da capital ou com renome do PC (INVESTMENT_REACH); ninguém a replica (INNOVATION_COPIED); rende no fechamento
// creation.posicao: fama e domínio iniciais numa mesa já começada; só world/fame, rumors, domains, political_map, locations,
// knowledge e os títulos do PC (POSITION_SCOPE; rules/origins.json#starting_position)
{"id": "dom_vale", "nome": "…", "escala": "condado", "escala_populacao": "cidade_media", "populacao": 30000, "capital": "loc_…", "prosperidade": "prospero", "tesouro_copper": 0, "renda_estacao": 0, "despesa_estacao": 0, "ministros": [], "sentimento": {}, "mesadas": [{"para": "pc_…", "copper": 400, "decidido": "T… pelo chefe: …"}],
 "trono": {"desde_ano": 449, "direito": "conquista|aclamacao|eleicao|sangue", "milis": "hostil|neutra|uncao", "dinastia": false},
// o direito e o eixo de aval são do universo (rules/domain.json#legitimacy.right e .endorsement): no MT o eixo é "milis", no Naruto
// "aval" (contra|neutro|confirma) e o direito é a rota da XIII-2 (nomeacao|sangue|emergencia|fundacao|ruptura)
 "fontes": [{"nome": "pedágio", "renda_estacao_copper": 0, "regiao": "loc_…"}],
 "instituicoes": [{"id": "inst_…", "nome": "…", "tipo": "arquivo", "dono": "npc_…", "custo_estacao_copper": 0, "ganha": [], "perde": ["npc_…"], "eixos": ["legitimidade"], "regra": "TR…", "maturacao": 2, "estado": "nova", "regioes": ["loc_…"], "fonte": "<nome da fonte>", "fundo": {"saldo_copper": 0, "entrada_estacao_copper": 0, "saidas": [], "garantidor": "tesouro"}}]}
// só no universo que declara a regra (Demiurgus leva D): "suserano": {"id", "verba_estacao_copper"} (a verba entra na
// estação, rules/domain.json#suzerain) e "territorio": [{"id", "camada": "jurisdicao|propriedade|concessao", "encargo":
// {"cargo": "<id>"}}] (concessão sem cargo: TENURE_NO_OFFICE, #tenure). Na facção, "insumos" dá as cinco qualidades
// (engine org; #organization_qualities); na ficha, "bingo": {rank, recompensa_copper, fonte} (rules/social.json#threat_registry);
// na agenda, "canon_queue": <id da fila do cânone> (o evento que o estado tornou impossível vai sem dia, "status": "cancelled",
// o porquê na description, e a fila anda; o queue_event com interval {from: <id da fila>|marco, dias} recebe o dia no tick,
// e requires lista o que precisa ter acontecido) e, no relógio de facção, "generator": <id> (config.canon_regime); o
// relógio cheio sem outro ganha um novo ou "successor": "<por que a facção para>" (o tick cobra até lá)

// world/genealogy.json — a Genealogia da Alma: quem o head nomeou (rules/combat.json#outside_powers.names)
{"head": "pc_…", "named": [{"id": "npc_…", "name": "<o nome dado>", "by": "pc_…", "event": "E…", "bond": "pleno|ar"}],
 "groups": [{"id": "grp_…", "leader": "npc_…", "count": 40, "kind": "lobos", "form": "lobo tempestade", "bond": "pleno", "event": "E…"}]}

// world/encounter.json — só durante combate
{"id": "enc_0001", "active": true, "round": 2, "order": ["pc_rudi", "npc_bandido_1"], "participants": [{"id": "pc_rudi", "side": "pc", "initiative": 17}], "log": []}
```

Locais canônicos não precisam de arquivo na campanha; `parent` liga a
árvore (campanha → cânone). `fauna_band` é `["D", "S"]` ou `{"min": "D", "max": "S"}` (o formato das regras);
malformada, `FAUNA_BAND_FORMAT`; nulo herda do pai
(`rules/fauna.json#bands`).

---

### O que só o universo liga (`engine/opt_in.py`; o Solo Leveling)

Sem a chave nas regras do universo, estes campos são recusados no `validate`:

- `world/locations/<id>.json#time_ratio` (o tempo dentro corre N vezes; o mundo anda minutos ÷ N, `local_clock.minutes`
  guarda o de dentro; `rules/world.json#local_time.kinds`) e `#clock` (o relógio do lugar que o tick enche, com os campos
  de `rules/world.json#clocked_places.required`; `closed: true` para de encher).
- `world/board.json#<tabela>`: `[{id, day, category}]`, o fundo do dia por tabela e semente (`rules/world.json#daily_tables`,
  comando `board`); escrito pelo engine.
- `agent_state/world.json#scheduled[].recurring`: o agendado que volta (`rules/world.json#recurring`); escrito pelo tick.
- `knowledge/_public.json`: o portador público; cada item leva `reach: {band, poster, origin, rank, renome, roll}` da rolagem
  do `reach` (`rules/social.json#public_reach`).
- ficha: `money.<carteira>` (`rules/economy.json#extra_currencies`); `stats.level`, `stats.xp`, `stats.attributes_base`,
  `stats.points.{unspent, extra}` (`rules/progression.json#levels`); `stats.ceiling.{max, why}` (`rules/attributes.json#ceiling`).
- turno: `local_time` (campo do engine) e `rolls[].{crit_from, reroll_of, bet, reach}`.
- turno, no encontro: `rolls[].round` (a rodada do `world/encounter.json` na hora do dado) e `rolls[].reaction` (a defesa ou o
  ataque de oportunidade gastou a reação; a segunda na rodada recusa, `REACTION_SPENT`); o golpe da tropa leva
  `rolls[].troop.{heads, hits, crits, mode}` e `kept_each` (um d20 por cabeça; `rules/combat.json#troops.attack`). A tropa
  que resiste à área grava um registro só, `rolls[].troop.{heads, saves, mode}` com a `dc` (`rules/combat.json#area`).

## `entities/characters/<id>.json` (WORLD STATE)

```json
{
  "id": "pc_rudi",
  "kind": "pc",
  "canon_ref": null,  // o personagem da obra: o nome dele sem canon_ref recusa (CANON_UNLINKED); o turn add mostra o retrato do card (🪞 appearance, age, height) para o profile copiar, e o card sem retrato avisa (CANON_NO_LOOK: pesquisar antes de inventar); o card com lore (patamar, quer, reage ao PC) sai numa linha 🎭 para a ficha e o agent_state copiarem, porque o papel NPC só lê a ficha
  "status": "alive",
  "profile": {
    "name": "Rudi",
    "race": "race_humano",  // povo concreto de rules/races.json (RACE_NOT_CONCRETE); no NPC novo, sem raça ou só o filtro ("nao_humana", "adulta"), o turn add rola pela demografia do lugar (rules/races.json#demography) e a prosa que o apresenta diz a raça (RACE_NOT_NARRATED), salvo a mais comum do lugar; o lugar pode ser criado no mesmo lote, e o appearance pode vir no lote seguinte, depois do 🎲
    "sex": "m",  // m ou f; outro (andrógino, sem sexo) pede "grammatical_gender": "m"|"f", o gênero da prosa (o 🫂 o mostra; SEX_TREATMENT_UNSET)
    "desire": {"attracted_to": ["f"], "taste": "as palavras do jogador", "taste_words": ["extremamente grande"], "draws": ["estrangeiro", "mais novo"]},  // só no PC: rules/social.json#pc_desire (draws: #pc_desire.draws, o with_pc.bate da ficha nova); taste_words na ficha de outro só ao lado da forma e na prosa uma vez por pessoa no trecho (TASTE_WORD_BARE, TASTE_WORD_REPEAT); a ficha de outro nem na prosa (TASTE_WORD)
    "birth": {"year": 433, "season": "inverno", "day": 3},
    "physically_adult": null,
    "origin": "native",
    "appearance": "Magro, cabelo castanho curto, olhos cinza, mãos manchadas de tinta",
    "personality": "Metódico, curioso",
    "voice": "Frases curtas; pergunta antes de afirmar",
    "background": "Filho de escriba de Roa",
    "earth_background": null,
    "wants": "Chegar a Santo d'Água",
    "wound": "A mãe vendida por dívida"
  },
  "stats": {
    "attributes": {"FOR": 10, "AGI": 13, "VIT": 12, "INT": 15, "CON": 15, "CAR": 8},
    "hp": {"current": 13, "max": 13},
    "mana": {"current": 200, "max": 200, "category": "grande"},
    "ac": 11,
    "physical_milestones": 0
  },
  "abilities": {
    "disciplines": {"agua": "avancado", "terra": "intermediario"},
    "silent_casting": [],
    "sword": {"school": null, "rank": null},
    "touki": null,
    "techniques": [{"name": "Lança Dupla", "rank": "intermediario", "effect": "duas lanças no mesmo gesto",
                    "mechanics": {"advantage": {"when": "alvo que só defende de um lado", "counter": "barreira nos dois flancos"}},
                    "source": "treino:agua"}],
    "traits": [{"id": "sorte_discreta", "kind": "blessing", "name": "Sorte Discreta", "last_relevant_turn": null}],  // "passive": true = bênção passiva, fora do UNUSED_TRAIT (origins.json#mandatory_use); o apply grava last_relevant_turn do traço que a narração nomeia (nome, nome antes de "(" ou ":", parênteses, aliases) ou que o turno cita como trait:<id>
    "languages": ["lingua_humana"]
  },
  "training": {"terra": {"hours": 40, "target_rank": "avancado", "tutor": null},
               "agua": {"clock": {"progress": 37, "marcos": 1, "pendentes": 0}}},
  "inventory": {
    "carried": [{"id": "item_cajado", "name": "Cajado de carvalho", "qty": 1, "weight_kg": 2.0, "value_copper": 300, "tags": ["foco"]}],
    "equipped": {"main_hand": "item_cajado"}
  },
  "money": {"copper": 1850},
  "location": "loc_roa_guilda",
  "conditions": [],
  "injuries": [],
  "titles": [],
  "guild": {"rank": "F", "completed": {"F": 3}, "consecutive": 3},
  "faction_ids": []
}
```

- **Dinheiro** (`money`): só do PC e de quem divide a bolsa com ele
  (`economy.json#npc_money`). Onde está é ficção; quando importa (roubo, "pega com o
  Otto"), vira fato com `about` (autor, 2026-10-25 e 2026-11-06).
- **Esboço** (`"stub": true`): NPC citado e nunca visto em cena. Exige só
  `id`, `kind: "npc"`, `status` e `profile.name`; nada de aparência ou
  números inventados (`null` ou ausentes). Não rola, não é alvo e não
  conjura (`STUB_SHEET`); entrar em `scene.present` como esboço é recusado
  (`STUB_IN_SCENE`). Na primeira aparição, o mesmo turno completa a ficha
  com um `set` por campo (`profile`, `stats`, `abilities`, `inventory`,
  `location`) e `stub: false`.
- **Ficha nova da pessoa** (`rules/social.json#npc_sheet`, P-11 de 2026-12-27): `profile.sheet` = `curta` (quem nasce
  numa fala) ou `inteira` (quem fica). Desde a leva 355 a cadeia velha (o 💗 do gosto, o 💞 pelo CAR, o 🌹) não existe: o desejo é o degrau. A curta tem `person.{quem, voz}`,
  `body_scale` e `with_pc.{degrau, bate, pensa}`. A inteira tem `person.{governa, contradicao, ferida, crenca, quer,
  metodo, teme, voz, fio}`, `taste` (o que a atrai, da vida dela), `with_pc` (mais `imagina`, `por_degrau.{curiosa, quer,
  quer_muito}`, `primeira_vez.{onde, conduz, pede, trava, destrava}`, `sozinha`, `esconde`, `como_quer`),
  `intimate_body` e `triggers` (4 a 6 `{id, horizonte: perto|meio|longe, se, entao, ancora?: {kind, ref}, estado}`, ao menos
  metade ancorada, nunca menos de 3 pendentes; `SHEET_TRIGGERS`). `body_scale` (`{seio, quadril, coxas: pequeno|medio|
  grande|muito_grande, cintura: fina|media|larga}`) e `with_pc.degrau` (`nem_nota → nota → curiosa → quer → quer_muito`) saem
  do dado do engine no `turn add`; a marca que o Mestre já escreveu fica, e a canônica (`canon_ref`) não rola. `with_pc.bate`
  lista os traços de `profile.desire.draws` do PC que o gosto dela pega (`SHEET_DRAW_UNKNOWN`). A escada só sobe: o degrau
  novo leva `{turn, para, porque}` em `with_pc.subiu` (`LADDER_NO_WHY`, `LADDER_DOWN`). Falta de campo é `SHEET_FIELD`. O
  íntimo e as marcas do corpo nunca existem em quem não é adulta nem na parente próxima do PC (`SHEET_INTIMATE_NOT_ADULT`).
  A ficha viva: `profile.sheet_day` (o dia em que nasceu, do engine) e `profile.changed` (`[{turn, line}]`, o que mudou nela e
  por quê, um piso). O turno que mexe numa âncora (fio, quest, a pessoa ou o vínculo, o lugar com ela, o item, o dia) leva no
  topo `triggers_checked: [{npc, id, fired}]` (`TRIGGER_UNCHECKED`); `fired: true` pede o gatilho em `estado: disparou` com
  `turn`, a linha em `profile.changed` e um gatilho novo (`TRIGGER_FIRED_NO_CHANGE`). O 🌱 do `turn new` mostra os gatilhos
  de quem está em cena, a promoção da curta e a ficha parada; o tick do dia, o gatilho do dia, a que pensa no PC sozinha (a
  reflexão sobe a escada sem cena) e a revisão; a iniciativa fora de cena ganha o lance `evoluir` (motivo `gatilho:G1`). A
  cena íntima com quem está na curta espera a inteira (`SHEET_SHORT_INTIMATE`). A mesa nova nasce com `config.npc_sheet:
  "nova"` (o `new_campaign` grava): nela a NPC que nasce (create, ou o esboço que se completa) vem na ficha da pessoa
  (`SHEET_REQUIRED`), e o `turn add` mostra o 💗 das marcas e o 💞 do degrau. Sem o campo, a ficha velha nasce sem dado
  nenhum. A marca de pele à vista (pinta, sinal, sarda, mancha de nascença) também sai do dado, em 15% (`profile.skin_mark`,
  o tipo ou `false`; 🔸 no `turn add`): sem ela a ficha nova recusa a marca (`SKIN_MARK_NO_DIE`), e verruga nunca
  (`SKIN_MARK_WART`). A canônica (`canon_ref`) leva só as marcas da obra, as do card (`pessoa.marcas_da_obra`), fora das
  2 marcas e do teto da família (0,15 da mesa); o card traz a voz (`pessoa`) e, na adulta, o corpo (`pessoa.corpo_adulto`),
  que a ficha copia sem dado. A ficha que veio da cadeia velha (`profile.migrated_from`, leva D) guarda o texto dela: o
  degrau saiu do 🌹 velho (segura → curiosa, quer com obsessão → quer muito), o corpo do texto (o que ele não dizia, do dado),
  a marca de pele já escrita vira o `skin_mark`, e a verruga já escrita fica; o temperamento e o fetiche dela seguem como
  texto que o 🫂 mostra ("da ficha velha"), sem dado. O desejo pelo PC é o degrau: quer e quer_muito ganham a linha 💗 do 🫂,
  a `trajectory.procura` ao chegar (`INTEREST_NO_TRAJECTORY`), o `topics` na decisão (`NPC_NO_TOPICS`) e o `DESIRE_UNSHOWN`
  (na 3ª decisão em cena com o PC sem `--motive desejo`; no quer_muito, a obcecada, já na 1ª).
- **Pessoa** (`policies/npc_conduct.md`, "NPC de vínculo"): `profile.unique`
  (o detalhe que só ela tem, a marca com gatilho; aviso `PERSON_INCOMPLETE` com vínculo ≥ 2),
  `profile.topics` (2–3 assuntos concretos que ela puxa sozinha; aviso
  `NPC_NO_TOPICS` quando está em cena com `unique` e sem eles; recusa na decisão em cena com o PC de quem tem vínculo ≥ 2
  ou o degrau quer/quer_muito), `profile.stance` (`{admira, nao_suporta, teme}`, até 3 linhas, cada
  uma uma coisa que alguém faz ou é; a NPC nova com ficha nasce com uma, `STANCE_MISSING`; `rules/social.json#npc_stance`),
  `profile.kin_of_pc` (o parentesco com o PC: `mae`, `irma`, `prima`… da lista `rules/social.json#kinship.close` não rolam
  a escada nem as marcas do corpo, e desejo com o PC recusa `CONTENT_KIN`; `prima_segunda`, `parente_afim` rolam;
  `profile.kin_romance: true` é a liberação do autor, por meta.retcon),
  `profile.desire_line` (na ficha velha: como o desejo aparece nela, concreto; o 🫂 a mostra no lugar do gesto do degrau),
  `profile.flaw` (opcional), `profile.intimate` (como é no íntimo; aviso
  `INTIMATE_UNDEFINED` em cena íntima), `profile.build` (o corpo vestido do
  NPC adulto: compleição e proporção, uma linha, o grau em forma e sem a palavra do gosto; aviso `BUILD_MISSING` na
  primeira aparição), `profile.marks` (2 ou mais detalhes que só essa pessoa tem, de famílias diferentes e nenhuma
  obrigatória; o NPC adulto nasce com elas, `PORTRAIT_MARKS`, e a imagem que domina a mesa avisa, `PORTRAIT_COMMON`;
  `rules/narration.json#portrait.trait_families`), `profile.outfit` (o que
  veste agora: peças, material, cor, comprimento e calçado; gravado no turno em que a roupa muda; o NPC adulto nasce com
  ele, `OUTFIT_MISSING`, e a ficha antiga avisa quando aparece; o `appearance` e o `build` ficam só com o corpo),
  `profile.apparent_age` (número, só na raça com `lifespan_years` diferente do humano: a idade que o corpo mostra, "uns 25"
  na elfa de 120; aviso `APPARENT_AGE_MISSING`; a linha do NPC no `turn new` a mostra), `profile.body` (sob a roupa: pele,
  ventre, pelos; a pele sem marca também é resposta), `profile.chest` (`{shape, size, areolae, nipples}`: o peito pelas quatro
  perguntas, o tamanho e as aréolas pela régua (cm ou mãos) e pela proporção no corpo dela, nunca por objeto (o
  `BODY_MISSING` recusa, também na ficha antiga que aparece num turno fora de meta; `portrait.chest.her_body`); na NPC do filtro do `BODY_MISSING`; `rules/narration.json#portrait.chest`),
  `profile.fixed` (lista curta do que a narração nunca
  contradiz: "sem mãos", "olhos sempre fechados"; também a posição, gravada
  no mesmo turno do fato que a muda (herdeiro, título, cargo, casamento) no
  `fixed` de quem ela toca: "herdeiro da casa: Hans (F0092)"; o `turn new` e o recap a
  mostram numa linha 📌 para quem está em cena e para o patrono), `profile.pc_decides` (lista do que o mundo entregou
  ao PC sobre ela e ele ainda não decidiu: "onde ela fica e se é da casa (K0537)"; gravada no turno em que a decisão é
  entregue, sai com `op remove` no turno em que ele decide; o `turn new` e o recap a mostram numa linha ⏳ com ela em cena). No agent state: `trajectory` (`{procura, evita, oferece}`,
  uma linha cada, ou "não definida"; o texto solto novo é recusado, `TRAJECTORY_SHAPE`, e o antigo avisa; `TRAJECTORY_MISSING`
  com vínculo ≥ 2, e a decisão dele recusa sem ela, `TRAJECTORY_DUE`) e `stance_vs_pc` (`{line, text, turn}`: a última decisão por `nao_suporta`/`teme` contra o PC, gravada
  pelo engine; abre o lance `dramatica` com o PC).
- **Ofício social** (`profile.social_category`, opcional: comum, profissional,
  elite_mortal, santo_mente_treinada…, as linhas de `rules/checks.json#social_dc`):
  o treino que soma à resistência social desta ficha (`--dc vs:<id>`): 10 + mod
  do CAR (contra Persuasão e Intimidação) ou do CON (contra Enganação) +
  `training` da linha (comum +0 … mente treinada +6). Sem categoria, comum; o
  rank de arte não conta (`forms.social_vs_sheet`, decisão do autor de
  2026-10-18). Dos dois lados (2026-10-19): quem age numa perícia social, PC
  ou NPC, soma o mesmo `training` à rolagem, e a vantagem do antecedente soma
  junto. No PC, o DM propõe pela criação e pelo antecedente, e grava num
  turno `meta.config` só com o sim do jogador; sem ele, vale comum. Grava-se uma vez e não muda por cena (sobe por marco); valor fora
  da tabela, `SOCIAL_CATEGORY`.
- **Apelido** (`profile.aliases`, opcional): o nome de casa ou de rua ("Dan"),
  registrado na narração como o nome; facção e local também têm `aliases`
  (o apelido de corte, "os Cervos").
- **País de origem** (`profile.home_country`, no PC, universo com `fame.by_story`): o id do país no mapa, escolha do
  jogador na sessão zero; sem ele, o `turn new` lembra (🌍) de perguntar uma vez.
- **Público próprio** (`profile.public_band`, opcional, NPC de universo com `public_reach`): a faixa de quem tem público
  por outro motivo que o rank (streamer, ídolo, político); vale no lugar da tabela por rank no `engine reach`.
- **Estilo de luta** (`profile.combat_style`, opcional, sobretudo no PC): como
  o personagem luta, nas palavras do jogador (ex.: "mãos nuas, nunca arma; a
  barreira fica ligada e é o aparar dele"). Sai na régua 📏 do `turn new` e
  do `recap`; o menu não o contraria (`policies/narration.md` §4).
- Números de `stats` são do sistema do RPG, nunca afirmação canônica.
- **Derivados** (SM §6, `rules/attributes.json#derived`), conferidos pelo
  engine: `stats.hp.max` = 10 + 2×mod(VIT efetiva) + 2×`physical_milestones`
  (`HP_DERIVED`; o universo pode trocar a conta em `derived.hp_max.calc`: no
  Naruto, FOR + o bônus da categoria da reserva), ou o piso do maior rank da ficha
  (`derived.hp_max.rank_floor`: Santo 160, Rei 300; abaixo dele, aviso
  `PV_BELOW_RANK_FLOOR`); `stats.ac` ≤ 10 + mod(AGI efetiva) + o bônus do
  domínio de `derived.ac.rank_bonus_of`, se o universo o der (Naruto: o taijutsu) + escola + `ac_bonus`
  dos itens equipados + bônus de CA dos traços (`AC_UNSOURCED`, aviso; na
  ficha criada no turno, recusa `AC_DERIVED`); abaixo da conta, `derived.ac.enforced`
  decide: `true` recusa `AC_DERIVED` (Solo Leveling, Naruto), `"new"` recusa só na
  ficha criada no turno e avisa `AC_BELOW` na antiga (MT);
  `stats.mana.category` = maior categoria de `magic.json#mana_categories`
  que cabe no máximo (`MANA_CATEGORY`, aviso). `stats.mana` é o campo do recurso
  em todo universo; o nome que o Mestre lê vem de `universe.json#resource.label`.
  Só no universo que declara a chave (Demiurgus leva B): `stats.mana.control`
  (nível de `rules/magic.json#control`, multiplica o custo) e `stats.mana.stock`
  (`{current, max, day, deposited}`, escrito pelo `engine resource estoque`). **Atributo efetivo** = ficha
  + Touki (FOR/AGI/VIT) + `mechanics` do traço (do catálogo
  `origins.json#traits`, sobrescrito pela ficha) + delta de atributo das
  técnicas — o mesmo valor que `check`/`attack` usam. Atributo efetivo na
  faixa sobre-humana (21+, `attributes.json#casual_feats`) pede 2–3 imagens
  em `stats.casual_feats` (`{"FOR": ["dobra o ferro com a mão", …]}`); o atributo
  de `casual_feats.by_skill` as guarda por perícia (`{"CAR": {"persuasao": […],
  "intimidacao": […], "enganacao": […], "presenca": […]}}`; a lista antiga dá
  `CASUAL_FEATS_BY_SKILL`). O `check` as mostra no feito casual (aviso `CASUAL_FEATS_MISSING`), e
  `stats.casual_feats_band` (`{"CAR": "sobre-humano (herói de era)"}`), a faixa
  em que foram escritas (aviso `CASUAL_FEATS_STALE` quando o atributo passa dela).
  A rolagem do feito casual grava `casual` (`gap`, `actor_band`, `task_band`), `band` (a faixa da distância) e,
  pelo `turn add feito`, `feat`: o ato que a narração traz literal. Disciplinas (inclusive as da Herança) existem em
  `magic.json#disciplines` (`BAD_DISCIPLINE`); Touki ∈ níveis de
  `swordsmanship.json#touki` e exige espada Avançado+ ou traço
  `mechanics.touki_nato` (`BAD_TOUKI`, `TOUKI_RANK`); todo traço tem `id`
  e `name`, e `aliases` opcional (ex.: o nome de um estágio), que conta como nome registrado na narração.
  Traço travado até um marco: `"locked_until": "marco:<menor|medio|maior|supremo>"` (fica fora do
  `UNUSED_TRAIT`); a trava sai com reason `marco:<esse nível ou acima>:<feito>` (`TRAIT_LOCKED`), e o
  poder que ela guarda só entra em `abilities.heritage` nesse turno.
  A maldição escolhida que desliga a barreira sempre ligada declara
  `mechanics.barrier_off_when: ["dormindo", …]` (condições de `combat.json#conditions`): com o portador numa delas,
  o `attack` não barra. Armadura: item com `"ac_bonus": N` em `inventory.equipped`.
  Item com `"mechanics": {"FOR": 3}` soma no atributo efetivo só equipado (`inventory.equipped`); a arma
  com `"rank"` (ao lado de `"weapon"`) soma o dado extra do rank dela no `attack` onde o universo liga
  (`rules/system.json#equipment` do SL). O universo que declara `equipment.slots` (o SL: arma,
  segunda_mao, cabeca, armadura, maos, pes, colar, brincos, anel) só aceita esses slots, cada um com o
  `kind` que cabe nele (o item com `weapon` é `arma`): `SLOT_UNKNOWN`, `SLOT_KIND`, `SLOT_ITEM_MISSING`
  e `SLOT_TWICE`; sem a chave, o nome do slot é livre. A peça de conjunto leva `"set": "<id>"`
  (catálogo em `equipment.sets`, ou `set_name` e `set_effects: [{pieces, mechanics}]` na própria peça):
  vale o maior degrau com N peças diferentes equipadas. Mecânicas de equipamento que o engine lê:
  `physical_damage_reduction_pct` (o `attack` corta o golpe físico do alvo, nunca o feitiço),
  `magic_damage_mult` (o `attack --cast` multiplica o dano) e `damage_mod_of: "<ATR>"` com
  `weapons` (o golpe dessa arma soma o mod do atributo). Título: `titles[]` como `{name, effect, active, mechanics}`;
  só o `active: true` vale (o de `advantage` por `--tecnica "<título>"`), e no SL um por vez
  (`TITLES_ACTIVE`). A habilidade do Sistema do SL é técnica com `level` (1, 2, `"max"`) e, na forma
  final, `evolved_from` (`rules/system.json#skills`). A forjada leva `mold` (o id em `#skills.forge.molds`;
  na forma final, a lista `[o da max, o segundo no Nv.1]`) e `rank` (até o teto S): a `mechanics` é a linha do
  molde nesse `level` e `rank` (`SKILL_MOLD`: o apply recusa a nova ou mudada; o validate avisa a antiga). A da obra não
  tem `mold`: a linha sai de `#skills.canon` pelo `name`. Nível que sobe com a mesma `mechanics` é recusado
  (`SKILL_STEP_EMPTY`), e o `effect` que promete número ausente avisa (`SKILL_PROMISE`). No SL
  o vocabulário soma `extra_damage_rank` (`attack --tecnica`: o dado do rank) e `discipline_rank_bonus {discipline, n}`.
- **Técnica** (`abilities.techniques[]`, `swordsmanship.json#technique_mechanics`):
  `{name, rank, effect, mechanics, source}`. `mechanics` só no vocabulário
  que o engine lê (`TECHNIQUE_MECHANICS`): `advantage {when, counter}`
  (Estilo, declarado com `--tecnica` no `check` e no `attack`),
  `initiative n`, `speed_band n`, `damage_halved_below_pct n` (o dano recebido cai à metade abaixo de n% do PV), `bonus_per_10pct_hp_lost n` (acerto e dano a cada 10% de PV perdido) e deltas de atributo; a técnica do catálogo
  do SM §20 traz a mecânica pelo nome. `source` = `tutor:<id>` |
  `marco:<feito>` | `treino:<arte>` | `recompensa:R####` | `criada:<projeto>` |
  `grimorio:<nome>` (do Grimório, gasta 1 marco da arte da entrada) | `copia:<id>` |
  `sankt_altar:<alvo>` (tomada pelo dom que rouba).
- **Grimório** (`abilities.grimoire[]`, `origins.json#grimoire`; só com traço
  `memorize_on_sight`): `{name, art, rank, from, event, control?}`, uma entrada
  por técnica, feitiço ou forma vista ser usada (`event` com o portador em
  `witnesses`/`actors` e `from` em `actors`; o `@n` do turno vira o `E…`).
  `control: true` marca o controle entendido: com `understood_control_immune`,
  a op que o põe de novo no portador (`reason tecnica:<nome>` ou `source` da
  condição) recusa (`GRIMOIRE_CONTROL_IMMUNE`).
- **Cópia** (`clone_of: <portador>`, `combat.json#outside_powers.clones_on_cut`):
  a ficha do portador, nascida pelo `turn add clone <portador> <parte>` num
  encontro ativo; quando o encontro fecha, `status: "dissolved"` (fora da cena).
- **Item de herança** (`abilities.heritage[]`) pode ter `mechanics` com
  `steals_power` (o Sankt Altar; `combat.json#outside_powers.steals_power`).
  Técnica nova sem mecânica ou sem origem é recusada; a antiga avisa
  (`TECHNIQUE_INCOMPLETE`). Traço, técnica ou poder herdado com
  `mechanics.speed_band` sobe a faixa de deslocamento
  (`attributes.json#speed_by_band`; vale o maior).
- **Relógio de treino** (`training.<arte>.clock`,
  `progression.json#training_clock`): `{progress, marcos, pendentes, hours_at}`, escrito
  só pelo `engine train` (o apply refaz a conta pelos d20 do turno,
  `TRAINING_CLOCK`). Gastar um marco = `inc stats.attributes.X 1` com reason
  `treino:<arte>` ou técnica nova com `source: "treino:<arte>"`, mais
  `inc training.<arte>.clock.pendentes -1` no mesmo turno; sem pendente,
  `TRAINING_SPEND`. `training.<arte>.hours` segue para a promoção de rank.
  A rolagem guarda `training.{art, dc, weekly_mod, from_day}`; a folga
  positiva de cada semana leva o fator de `progression.json#multipliers`
  (`clock_factor`: reencarnado na infância ×2, Crescimento Acelerado ×2,
  juntos ×4), e o apply refaz o fator a partir do `from_day`.
  `hours_at` = horas de treino em cena já viradas semana: com
  `hours − hours_at ≥ 20` o validate avisa `TRAINING_WEEK_DUE`, e cada semana
  rolada consome 20 h (`training_clock.hours_per_week`).
  `training.<arte>.routine` = h/dia da rotina declarada (0 a 3): cada dia
  que fecha num turno soma sozinho, salvo o dia já treinado daquela arte
  (`routine_day`, escrito pelo apply; `training_clock.routine`).
- **Contêiner dimensional:** item com `"container": "<id do traço>"` fica
  num traço do dono que declara `mechanics.dimensional_storage`
  (ex.: `bolso_do_viajante`, SM XI-4) e não conta na carga (`OVERLOADED`).
  Guardar ou tirar = `set inventory.carried[id=…].container`. Contêiner que
  o dono não tem é recusado (`CONTAINER_UNKNOWN`).
- `abilities.heritage[]` (Herança, SM XI-5) = `{name, effect, discipline,
  stage}`; `discipline` tem rank na ficha (`HERITAGE_SCHEMA`); `stage` é o
  estágio DESTRAVADO (`contida|inicial|total`) e só sobe com reason
  `marco:<medio|maior|supremo>:<feito>` do nível de
  `origins.json#heritage.release_stages.*.unlock_milestones`
  (`RELEASE_UNLOCK`). Ficha de NPC nunca tem `heritage` nem a técnica pelo
  nome (`HERITAGE_NOT_PC`); epíteto igual ao nome verdadeiro avisa
  (`HERITAGE_NAME_LEAK`). Poder sem disciplina natural usa
  `discipline: "heranca"` + `anchor: "<id de um traço da ficha>"`: o rank é o
  maior da ficha e o `cast --discipline heranca` cobra pela tabela
  (`origins.json#origins.heritage.anchor`). `assinatura` opcional =
  `{escala, cor, som}` (som na ordem da cena) e, opcionais, `gesto`,
  `antecipacao`, `impacto` e `residuo`, cada um até `max_chars` de
  `origins.json#origins.heritage.signature` (`HERITAGE_SCHEMA`): o
  `turn add` cuja narração cita o `name` exato de um poder de quem está em
  `scene.present` e o `cast` do poder conhecido (`--power`, ou o único da
  disciplina) imprimem `🎨 <poder>: escala · cor · som · gesto · antes: … ·
  impacto: … · depois: …` (`signatures` / `signature` no `--json`).
- Absorção (`origins.json#origins.heritage.absorption`): traço com
  `mechanics.mana_absorb: true`; a mana volta por `inc stats.mana.current`
  com `reason: absorcao:<id do traço>`, e o dia não passa de um descanso
  leve × mana máxima (`ABSORB_CAP`).
- Dom emprestado (`origins.json#origins.heritage.lent_power`): traço do NPC
  com `source: "dom:<id do PC>"` e, no PC, `stats.mana.reserved =
  [{to, trait, amount}]`; a mana atual não passa de máximo − reservado
  (`LENT_POWER`); NPC morto com reserva avisa `LENT_POWER_BACK`. Traço do PC
  com `mechanics.lend_free: true` dispensa a reserva; quem nasce de portador
  ou do PC leva o traço com `source: "sangue:<id do PC>"`, sem reserva (no
  filho do PC é o eco de `descendants`, nunca a Herança).
- `config.starting_power` com piso (`origins.json#mundo_pleno_dials.starting_power_floor`):
  ficha abaixo avisa `POWER_BELOW_DIAL`.
- Escola própria: `abilities.sword = {school, rank, mechanics}` com o
  vocabulário e o teto das escolas do catálogo (`SCHOOL_MECHANICS`;
  `swordsmanship.json#own_school`). Escola do catálogo não leva `mechanics`.
- Arma: item com `"weapon": "<arma>"` em `inventory.carried`, ou traço com
  `mechanics.conjured_weapon`; sem isso, `attack --weapon` recusa
  (`WEAPON_NOT_CARRIED`; desarmado e improvisada sempre valem; espada de treino = improvisada com
  `--nonlethal`). NPC com `abilities.sword` em cena sem arma avisa `NPC_UNARMED`: a ficha nasce com a
  arma que ele leva.
- Traço com `mechanics.parry_with: "<disciplina>"` apara com o rank dela
  (`combat.json#defense.parry_with`). `ac_max` de traço não soma entre
  traços: vale o maior.
- **Traço novo** (criado ou anexado num turno) entra com `mechanics` do vocabulário
  `origins.json#trait_mechanics` (fora dele: `TRAIT_MECHANICS`) ou com `narrative_only: true`
  (`TRAIT_INCOMPLETE`); o antigo só avisa no validate. Poder de outra obra
  (`combat.json#outside_powers`): `grows_when_hurt` (degraus pelo dano levado no encontro, contado
  dos turnos), `revives_at_zero` (a regeneração, não ressurreição: PV 0 → máximo com `renasce:<traço>`; sem `injuries`:
  `MIRACLE_REVIVES`, `MIRACLE_REGROWS`), `wounds_on_touch: "<item>"` (reason `roll:<ids>*3/2`),
  `adapts_to_sources` (`abilities.traits[id=…].adapted[] = {source, turn}`, reason `adapta:<traço>`;
  dano `roll:<ids>/2`), `learns_resistance` (`abilities.traits[id=…].resisted[] = {type, stage, turn}`, stage
  `resistencia|anulacao`, reason `resiste:<traço>`; `RESIST_TYPE`, `RESIST_UNSEEN`, `RESIST_STAGE`; no sono do Festival, pelo efeito e dita pela Voz: `RESIST_UNSAID`),
  `copies_on_touch` (reason `copia:<id>`, `COPY_ABOVE`, `COPY_UNKNOWN`), `copies_on_sight` (a mesma cópia, de quem
  está no knowledge do portador: `COPY_UNSEEN`), `names` (nomeia: `world/genealogy.json`; `NAME_UNWANTED`, `NAME_COST`,
  `NAME_NO_TRAIT`, `GENEALOGY_FORMAT`, `GENEALOGY_ORPHAN`, `GENEALOGY_MISMATCH`, `GENEALOGY_UNSEEN`, `GENEALOGY_BETRAYAL`), `form`
  (`{name, ac?, speed_band?}`, só com a condição `{id: forma, source: forma:<traço>}`; `FORM_NO_TRAIT`), `auto_mode` (o
  assistente no corpo do portador, a dádiva viva também: a condição `{id: automatico, source: automatico:<traço>, goal}`,
  o portador em actors mesmo dormindo; `AUTO_NO_TRAIT`, `AUTO_GOAL`), o traço novo com
  `source analise:<item|ficha>` (do que o portador carrega ou viu, com `copies_on_sight`: `FACTOR_UNSEEN`), `awakens` (o
  Festival: a condição `{id: dormindo, source: festival:<E…>}` com `since_day` e o retrato `before` do engine, por `marco:<maior|supremo>:` ou
  `stats.souls` consumidas; as fases em turnos do sono, e o despertar confere contra o retrato; `mana_factor` no traço do
  despertar; a evolução que o traço declara, `evolves: {into, at: festival|peca|nome, needs?, mechanics?}` (`nome`: no turno
  em que o dono dá nome ao traço, `reason nome:<dono>`, com o `into` em `aliases`: `EVOLVE_ON_NAME`), com a peça
  (`piece` de outro traço) e o aviso ao jogador do que espera (`waits` na condição: `FESTIVAL_PIECE_MISSING`;
  `EVOLVE_ON_PIECE`); `FESTIVAL_DOOR`, `FESTIVAL_EARLY`, `FESTIVAL_INCOMPLETE`,
  `FESTIVAL_GIFT_MISSING`; a ressurreição opcional do morto com `soul_kept_by: <portador>`, reason
  `ressurreicao:festival:<E…>` e as almas pagas: `FESTIVAL_REVIVE`; `stats.souls` só pelas mortes do turno, reason `almas:<E…>`: `SOULS_UNSEEN`), `steals_above` e
  `lends_power` (a Gula: `PREDATION_RESISTED`; source `fornece:<portador>` só na árvore: `LEND_OUTSIDE`, `LEND_UNKNOWN`) e
  `limits[] = {id, means, condition|kills|touch, only?}`: a condição `contido` ou a morte só com reason
  `limite:<quem>:<traço>:<limite>`, e quem age tem o knowledge item com `limit:
  "<portador>:<traço>:<limite>"` (só `witnessed` com event, `told` de quem sabe ou `canon` no portador e
  no PC: `LIMIT_FACT_SOURCE`, `LIMIT_UNKNOWN`, `LIMIT_ONLY`).
- `abilities.traits[].stage` (bênção que cresce): sobe 1 por recompensa
  `bencao_melhoria` com `item` = id do traço, ou 1 por Festival, numa fase do sono ou no despertar (`BLESSING_STAGE`).
- `config.patron.revealed_to = [{id, marco: "<medio|…>:<o que aconteceu>"}]`:
  quem o jogador escolheu deixar ver o patrono (`PATRON_REVEAL`); fora dele,
  evento em que o patrono age com outra testemunha é `PATRON_HIDDEN`.
- `stats.mana.max` só sobe com idade abaixo da maturação
  (`rules/magic.json#maturation_age`) ou com operação cuja `reason` cite um
  traço que o permita (`trait:<id>`).
- `faction_ids` liga o personagem ao conhecimento interno de facções.
- **Morrendo** (`checks.json#death_saves`): `{"id": "morrendo", "since_turn": "T…", "saves": {"successes": 0, "failures": 0}}`;
  todo teste de morte rolado (`--dc death`) atualiza `saves` no mesmo turno
  (`DEATH_SAVE`), e 3 falhas exigem `status: dead` (`DEATH_SAVES`).
- **Patrono** (SM XI-3): o personagem de `config.patron.id` dispensa
  `profile.race` (o Deus Exterior não está em `rules/races.json`); se
  houver, é texto livre e não gera `UNKNOWN_RACE`.
- **Patrono do cânone** (`rules/origins.json#patron.native_allowed`, `#patron.ancestors`):
  `config.patron.canon` = id de cânone da lista (`PATRON_NATIVE`); o antepassado é patrono só
  do PC do mesmo clã: `profile.clan` (chave de `rules/origins.json#clan.clans`) no PC e, no
  antepassado criado, `config.patron.ancestor` = id de uma ficha com `status: dead` e o
  mesmo `profile.clan` (`PATRON_ANCESTOR`).
- **Dádiva viva** (`rules/origins.json#patron.gift`): `config.patron.gift` = id de um
  traço do PC em `config.supreme_gifts` (`PATRON_GIFT`); `config.patron.refusal_words`;
  no traço, `mechanics.gift_limits` = `{id: texto}`; `npc_decisions[].refused` =
  `[{basis, what}]` (`basis`: `limite:<id>`, `barreira:<E…>`, `resposta` ou `brincadeira`; `PATRON_GIFT_REFUSAL`). O
  `config.patron.name` segue o nome do traço quando ele evolui (o apply o troca); a ficha da dádiva com o nome de outro
  estágio recusa (`PATRON_NAME_STALE`). Ela é poder do PC: sem dial de presença, sem
  bênção (`GIFT_BLESSING`) e sem iniciativa no tick.
- **Monstro** (SM §35, §45): bloco `monster` no lugar de `profile.race`
  (que pode ser `null`):
  `"monster": {"guild_rank": "D", "species": "creature_pax_coyote", "attack": 4, "damage": "1d8+2"}`.
  `species` é um id do bestiário (`creature_*`, cujo `guild_rank` precisa
  bater — `MONSTER_RANK`) ou o nome de uma espécie não canônica.
  `stats.hp.max` fica na faixa de `checks.json#threat_dc.<rank>.hp`;
  `stats.ac`, `attack` e `damage` são os de `combat.json#monster_by_rank`
  (`MONSTER_STATS`). Chefe, guardião ou espécime fora do comum declara
  `monster.stats_reason`, e os números ficam a critério do GM com a
  justificativa registrada. `monster.boss: true` marca chefe ou guardião:
  com 2+ ranks abaixo de quem luta, vai em rodadas com menu
  (`ranks.json#scale_resolution.boss_rounds`); pessoa com ficha já conta.
  `monster.area: {"name": "sopro de cinza", "shape": "esfera|cilindro|cubo|cone|linha", "size": 6, "damage": "8d10+8",
  "dc": 22}` dá ao monstro o golpe em área do `engine area` (`damage` e `dc` opcionais: o dano da ficha ou do rank, a CD de
  ameaça do rank); sem ele, `AREA_SOURCE`; forma fora de `combat.json#area.per_target_m` ou tamanho ≤ 0, `SCHEMA`.
- **Tropa** (opt-in do universo, `combat.json#troops`; o SL): a massa invocada numa ficha de monstro com
  `"troop": {"owner": "<dono>", "kind": "semente|sombra|horda", "head_hp": 300, "species": "...", "trait": "<traço>",
  "patente": "<patente>", "reserve": 40, "out": 20, "broken": 3, "extracted": 3}` (`trait` na semente; `patente`,
  `reserve`, `out` e `broken` na sombra: as que foram a campo e as quebradas em luta; `extracted` na horda: as cabeças
  mortas que já passaram pela extração). As cabeças em campo são
  ⌈`stats.hp.current` / `head_hp`⌉; PV 0 = fora de campo (sem `HP_ZERO`); a faixa de PV do rank (`MONSTER_STATS`) vale por
  cabeça (`head_hp`). Nasce e enche pelo `engine tropa chamar`; com a classe das sombras na ficha (ou gravada no turno),
  o chamar converte a semente em sombra (`system.json#shadows.seed_to_army`). A sombra nasce no `engine tropa extrair
  --dono <pc> --alvos <morto>[,<horda>:<n>] [--nomear <morto>=<nome>]`: um registro, 3 tentativas por morto, a escala e
  o prazo desde a morte (`#shadows.extraction.window`; `EXTRACT_ALIVE|DONE|STRONGER|TOO_LATE|HEADS|NO_CLASS`); o morto
  com ficha ganha `shadow_extracted: {by, turn, ok}`, a massa vai à `reserve` da tropa da espécie e da patente, e o
  nomeado ganha ficha `npc_sombra_<id>` com `shadow: {"owner", "patente", "from", "post"?}` (`post`: o lugar da ordem de ficar, gravado pelo apply no `set location` dela; sem ele, ela anda com o dono, `#shadows.away.post`) (a faixa pelo dono de hoje,
  `#shadows.scale`, até o teto do mundo de cada patente em `#shadows.scale.ceiling`; fora dela, `SHADOW_BAND`). Chamar e
  dispensar a sombra não custam (`#shadows.cost`; o cast da nomeada com `--invocado` sai sem custo pelo
  `magic.json#summon_contract.free`); a cabeça destruída fica em `broken` até o `engine tropa refazer --dono <pc> --tropa
  <tropa> [--n <k>]`, que paga `combat.json#troops.shadow.remake_per_head` por cabeça, e a nomeada caída volta pelo
  `refazer --tropa <npc_sombra_…>` pagando o `ranks.json#mana_cost` do rank (`REMAKE_NONE`, `NO_MANA`). A Troca de
  Sombras (`#shadows.exchange`) é o `engine tropa trocar --dono <pc> --tropa <sombra>`: grava o `location` dos dois e o
  `scene.location` (`EXCHANGE_NOT_LEARNED`, `EXCHANGE_NOT_SHADOW`). O **dom** do chefe e da sombra nomeada é técnica com
  `gift: true`, `mold` de `#shadows.gifts.molds`, `when` e `counter`, e a `mechanics` da linha do molde: entra pelo `engine
  tropa dom --turn T` (um JSON por linha, que também grava voz, vontade e a amiga ou rival), o chefe criado sem ele é
  recusado (`BOSS_GIFT`), a sombra guarda os primeiros na extração e `--nivelar` a leva ao nível da Extração do dono
  (`SHADOW_GIFT`, `SHADOW_LIFE`, `SHADOW_LEVEL` no validate). A reserva de massa
  do dono cabe no limite da semente pela faixa do INT (`#shadows.capacity`): o que a extração passa disso sai como
  `unstored` no registro, sem ir à reserva. A força da semente para no teto humano (`attributes.json#ceiling.max`).
  Tropa e sombra do PC com nível têm o teto do dono. O `validate` exige
  dono e `head_hp`, e avisa
  `TROOP_OWNER_DOWN` com o dono caído e a tropa em campo. No encontro, o participante leva `troop_of: <dono>`. A horda que
  um inimigo invoca (`kind: "horda"`, o dono é o invocador) nasce pelo `turn add create`, sem custo, e enche com `inc
  stats.hp.current` de reason `reforco:<invocador>` (`combat.json#troops.horde`).

## `entities/factions/<id>.json`

No Solo Leveling, a facção que o PC lidera pode ter o bloco `company` (a empresa ou guilda dele): `{country, staff: [{npc,
role, level, skill, test, grade, trait, salary_week, since, job, task}], projects: [{id, name, why, country, scale, charity,
returns, rush, filled, spent, crits, status}], hunters: {<rank>: n}, cash, order: {markets, night: {ranks, places, max}}, programs, offers, sponsors, training, kit, cycle: {last}}`. Os campos e as tarefas estão em
`rules/company.json`; `filled`, `spent`, `crits` e `cycle` só andam pelo `engine company <c> <fac> --cycle --turn T`, que
grava no turno `company_cycles: [{company, from, to, rolls, net}]`. O caixa (`cash`), os programas, os convites e os patrocínios só
mudam pelo ciclo e pelas decisões do `engine company` (`--depositar`, `--programa`, `--aceitar`…), que gravam `house_moves`. O trunfo mora em `world/leverage.json`
(`{"leverage": [{id, scale, country, source, gives, since, status}]}`). O dono de
cada empresa, do PC ou rival, mora em `capital` da facção (`{value, listed, country, owners: {<id>: pct}, demands, people, roster}`: `people` é o valor da gente na última conta, `roster` o quadro do rival por rank), as frentes em
`company.fronts` (`{<qual>: {capital, country}}`), a vida pública dela em `public` (`{fame: {loc: {renome, reputacao}}, followers}`; a casa do
PC soma `seen`, `owed` e `place`, o rival soma `cash`; só o ciclo a muda, `rules/company.json#firm`), os seguidores do PC em `world/fame.json#followers`, o
que o trunfo gasto virou em `leverage[].became` (`{kind: lei|licenca|cargo|contrato|favor, text, day}`), e a economia dos países em `world/economy.json` (`{"countries": {loc: {mood, since,
cause}}}`): os três só mudam pelo `engine group`, que grava `group_moves` no turno, e pelo ciclo. O item reforçado leva `plus`, e a
técnica com `item` só vale com a peça no corpo (`rules/system.json#equipment.reinforce`). O portal limpo cujo saque saiu pelo `engine haul`
leva `hauled: true` na ficha do lugar. O governo de cada país que a campanha tocou mora em `world/civic.json` (`{next, turn, countries: {<loc>: {offices: {estado, associacao,
cidade: {cash, approval, teams | shelter, faction | location}}, laws: {<alavanca>: {delta, text, since}}, bill: {id, kind, lever, delta, what, cause, day, vote_day, stances},
tried, ready, seen, last}}, offers}`): o tick do mundo o roda a cada 3 dias, e o PC só fala pelo `engine civic` (`--apoiar`, `--contra`, `--aceitar`, `--recusar`), que grava
`civic_moves` no turno (`rules/civic.json`); a coalizão contra portal S e Jeju, o S dos outros países e o título do PC moram em `world/coalition.json` (`{raids: {<id do agendado>: {label, kind, opened, next, need, status, yes, no, abroad, sent, pc, leaves}}, people: {<char_…>: {last, hurt_until, dead}}, title: {feat, own, yes, no, since}}`), mudam no tick, dia a dia, e o PC só fala pelo `engine coalition` (`coalition_moves` no turno; `rules/coalition.json`); o tipo e o preço do lote não se gravam: saem da semente (`rules/portals.json#kinds`). O marco, o feito que ninguém tinha feito, mora em
`world/fame.json#marks` (`[{id, day, where, what}]`) e só entra pelo `engine fame --marco`, que grava `fame_marks` no turno
(`rules/social.json#fame.marks`).

```json
{
  "id": "fac_corvo_cinzento",
  "canon_ref": null,
  "name": "Bando do Corvo Cinzento",
  "kind": "criminosa",
  "sovereignty": {"kind": "subordinada", "of": "loc_fittoa", "note": "bando fora da lei em território de Fittoa"},
  "agenda": "Controlar a estrada Roa–Ars cobrando pedágio",
  "resources": ["~20 homens", "esconderijo nos Bigodes do Dragão"],
  "members": ["npc_corvo"],
  "clocks": [{"id": "clk_pedagio", "name": "Domínio da estrada", "segments": 6, "filled": 2, "cadence_days": 10, "next_tick_day": 162020, "on_complete": "Bando fecha a estrada"}]
}
```

`heraldry` (opcional, texto livre, não conferido) dá à facção uma cara
reconhecível na narração: `{"animal", "color", "secondary", "blazon",
"motto", "livery", "court_nickname"}` (todos opcionais). Brasão, lema e
libré que a cena descreve saem daqui, nunca da hora (persistir antes de
narrar).

`leader` (opcional): o id de quem manda. A casa que o PC lidera fica fora do
mundo em camadas (`WORLD_LAYERS`): rosto, ferida e relógio dela são do jogador.

`sovereignty.kind` (SM §29, conferido): `vassala` (+ `of`), `mercante_sem_titulo`,
`soberana` (+ `justification`) ou `subordinada` (+ `of`: dentro de que poder opera).

`jurisdiction` (opcional, da soberana): `{"lei_em": ["<local>"], "meios_fora": "…"}`,
onde ela tem lei e o que pode fora dali. Sem ele vale o `canon_ref` que é local
(a coroa) ou o padrão do cânone (`rules/laws.json#jurisdiction.canon`; a Igreja de
Milis só tem lei em Milis); soberana sem nenhum dos três: `FACTION_NO_JURISDICTION`.
Membro (`faction_ids`) na cena fora da lei dela: linha 🏛️ no `turn new`.

## `relationships/<id>.json`

```json
{"from": "npc_lilia", "edges": [{"to": "pc_rudi", "bond": 2, "attitude": "friendly", "romance": false, "wants": "…", "wound": "…", "history": [{"turn": "T000003", "change": 1, "why": "ele a defendeu"}]}]}
```

Vale também entre NPCs (pai e filha, rivais, mestre e aprendiz), do ponto de vista de quem é o arquivo: o NPC que
decide ou nasce citando outro na ficha ou no que quer sem a aresta ganha `NPC_TIE_UNRECORDED`; a aresta alimenta o
contato e a situação dramática da iniciativa e a linha "entre eles" do bloco 🫂 (`rules/social.json#npc_in_scene`).
O laço do NPC hostil ao PC com alguém da vida íntima do PC não se grava sem causa de antes do turno: fora de cena, a
citação sem laço, facção, fio ou evento com os dois ganha `PC_PRIVATE_LIFE_UNCAUSED` no lugar do `NPC_TIE_UNRECORDED`
(`rules/social.json#private_life`).

`bond` 0–5 (`rules/social.json#bond_levels`); só sobe em turno de cena
(nunca com `intent.type` começando por `time.`), ±1 por turno
(`BOND_JUMP`) e com a linha em `history` no mesmo turno (`BOND_UNSOURCED`).
A revisão é por cena (`rules/social.json#bond_review`): o 🫂 mostra o nível, a última revisão e as cenas
desde ela; com `scenes` cenas sem revisão, o turno com ele na cena recusa (`BOND_STALE`) até uma linha em
`history` (change 0 = fica). A última cena sai dos turnos: `last_scene` é legado e nenhum código o lê.
`attitude` (hostile → devoted) é o que ele acha do PC e anda separado do vínculo (`rules/social.json#attitude_review`):
a cena do contato (decisão pela stance, check social do PC contra ele ou reação de fora ao que o PC fez) que fecha pede, no
turno de jogo seguinte, a linha `{"turn", "change", "from", "attitude", "why"}` em `history` (`ATTITUDE_STALE`; o `turn new`
a traz pronta), com o `set` na `attitude`, subindo um degrau por vez e caindo sem limite (`ATTITUDE_MISMATCH`, `ATTITUDE_JUMP`); persuasão vencida contra ele sobe um
degrau (`ATTITUDE_CHECK`). A linha vale também como revisão do vínculo, e a atitude que sobe rola o interesse de novo.
`intimate` (lista `{"turn", "line"}` ou `{"turn", "fica": true}`): o que ela descobriu, passou a pedir ou deixou de gostar com o
PC; o turno que fecha a cena íntima com ele pede a entrada e a linha do vínculo (`INTIMATE_STALE`, sem linha nem fica
`INTIMATE_LINE`; o `turn new` a traz pronta; só cresce, `INTIMATE_REWRITE`), e o 🫂 mostra o `profile.intimate` e as últimas (`rules/social.json#intimate_review`).
`romance: true` e `conjuge` exigem os dois lados adultos (política de
conteúdo). `romance` é interesse romântico dito ou mostrado em cena; desejo
ou uma noite sem promessa não é romance (`rules/social.json#romance`). `pc_terms` (`casual` | `nao`), no laço da NPC
com o PC: o limite que o jogador disse (`rules/social.json#npc_interest.pc_terms`); muda o 💗 do 🫂 e cala o
`DESIRE_UNSHOWN`. Casamento: `"conjuge": {"costume": "<rules/social.json#marriage_and_family.customs>",
"desde_turn": "T…"}` nos DOIS lados (`MARRIAGE_MUTUAL`, `MARRIAGE_CUSTOM`),
com evento
com os dois (`MARRIAGE_UNRECORDED`), reação de cada cônjuge NPC que já está
na casa (`HOUSE_REACTION`), relação registrada entre cada par de cônjuges
(`SPOUSE_PAIR`) e mais de um cônjuge só por costume polígamo
(`POLYGAMY_CUSTOM`). Romance novo de quem é casado sem reação da casa avisa
(`JEALOUSY_UNPLAYED`). Filhos: `profile.parents` com personagens existentes,
adultos no nascimento (`CHILD_PARENTS`).

## `knowledge/<holder>.json`

```json
{
  "holder": "npc_lilia",
  "kind": "entity",
  "items": [
    {"id": "K0003", "belief": "Rudi conjura Água em rank Avançado", "fact": null, "about": ["pc_rudi"], "accurate": true,
     "source": "witnessed", "via": null, "learned": {"day": 162011, "turn": "T000002"}, "confidence": "high", "secret": false, "domain": "world"}
  ]
}
```

Sentido (o Naruto, rules/checks.json#senses): `abilities.traits[]` `{id, kind: "sense", sense: "<faro|byakugan|sharingan|sensor>", name,
passive: true}`; o `sense` fora da lista é recusado (`TRAIT_MECHANICS`). O dōjutsu só vale com `conditions[id=dojutsu_ativo]`
(rules/combat.json#conditions.dojutsu_ativo), e o sensoriamento que tem o dōjutsu por porta também. O Modo Sábio é `conditions[id=modo_sabio]` (rules/combat.json#conditions.modo_sabio): o engine soma os +4 da regra sem `mechanics` na condição; o traço com `mechanics.sage_entry: "instantanea"` entra no modo na hora.

`mask: true` no item (leva 367, o Naruto: rules/checks.json#mask.probe): o que o observador vê através da máscara do PC
(`check --ve-mascara`); `confidence` low é a suspeita, medium a suspeita forte (o crítico ou a segunda), high a certeza (só pela
disputa sensing). A suspeita é o motivo que abre a próxima tentativa; com a certeza, não se rola de novo (`MASK_KNOWN`). A máscara
mesma é a condição `{id: mascara, rank: <degrau de rules/checks.json#mask.ladder>}` na ficha do PC.

`sealed: true` no item (Demiurgus T-074): o portador não conta o assunto; `told` com `via` dele e o mesmo `fact` ou
`about` é recusado (`SEALED_KNOWLEDGE`).

`holder` = id de entidade, `_region_<loc>`, `_faction_<fac>` ou `_group_<nome>` (extras sem ficha que viram ou
ouviram: o primeiro saber leva `"group": {"who", "size", "where"?}`, gravado no arquivo; `know … --group --size
--where`). O que um
NPC sabe = próprio ∪ regiões da cadeia de `parent` da localização dele ∪
facções de `faction_ids`. `source: told` exige `via`: o id de quem contou, ou
`"fora:<quem>"` para quem não tem ficha (ex.: `fora:barão Goldhart`), que não
ganha conhecimento próprio. O `fora:` que conta do PC (o PC no `about`) aponta a origem no estado: `event` (`E…` ou `@n`) público
(`public_summary`), ou o `event` com o `link` (`know … --elo <id>`: quem, ator ou testemunha do evento além do PC, passou
a notícia ao de fora; achado shaka T000091), ou `fact` (fato que não é segredo; `F…` ou `@f<n>` do
turno). Sem ela, `KNOWLEDGE_NO_SOURCE`: o que o PC viveu sozinho ninguém conta (DEV-20261203-SL-39); a criação
(`creation.*`, o passado sem ledger) fica de fora.

Item com `retracted: {"turn", "reason"}` foi anulado por `/retcon`: fica no
arquivo, mas sai do `knows`, do `who-knows` e das decisões de NPC
(`NPC_UNKNOWN_KNOWLEDGE`). Só um turno `meta.retcon` retira, com
`knowledge_changes: [{"holder": "npc_x", "retract": "K0012", "reason": "retcon:<motivo>"}]`
(`RETRACT_RETCON_ONLY`). Quem esquece ou muda de ideia na ficção ganha
item novo; o antigo não se retira. Rumor se retira do mesmo jeito, no campo
`rumors` do turno `meta.retcon`: `[{"retract": "R0010", "reason":
"retcon:<motivo>"}]`. Ele fica em `world/rumors.json` com `retracted`, para
de se espalhar no tick, deixa de ser fonte de fama, e o conhecimento que já
espalhou nas regiões (`via` ele) é retirado junto. Fato errado também:
`facts: [{"retract": "F0062", "reason": "retcon:<motivo>"}]` no `meta.retcon`.
Ele fica em `world/facts.json` com `retracted` e sai da consulta do oráculo.
Arquivo que um turno anulado criou (lugar, ficha) leva `retracted: {"by", "reason"}` por `op set <arquivo> retracted
'{…}'` no `meta.retcon` (fora dele, `RETRACT_RETCON_ONLY`): sai do status, da cena, do pente fino e do `find`, e segue
legível pelo id. Ficha ou cena que fica no lugar anulado recusa (`RETRACTED_IN_USE`: mude `location` ou `scene.location`
no mesmo turno). O relógio volta com `set time.rewind_to '{"turn": "T…", "annuls": ["T…"]}'` (ou só o id): o
`clock_before` do turno anulado, se nenhum evento de turno aplicado depois dele fica de pé fora de `annuls`
(`REWIND_BLOCKED`); só em `meta.retcon` e sem `advance_minutes` (`REWIND_TURN`; DEV-20261204-SL-45).
A resposta do oráculo vira fato no `apply` pelo registro `oracle` do turno; a
que ficou sem fato (`ORACLE_FACT_MISSING`) se grava com `facts: [{"oracle_of": "T…"}]`.

## `agent_state/<npc>.json` e `agent_state/world.json`

```json
{"npc": "npc_lilia", "goals": [{"id": "G1", "text": "Rank D antes do inverno", "priority": 4, "status": "active"}],
 "plan": {"goal": "G1", "steps": [{"text": "3 quests E nesta semana", "status": "pending"}], "current_step": 0},
 "intentions": ["Convidar Rudi para uma party"], "mood": "animada", "next_initiative": {"day": 162012},
 "last_decision": {"turn": "T000003", "decision": "Aceita dividir a quest", "uses_knowledge": ["K0003"]},
 "reflections": [{"day": 162011, "text": "Rudi é mais forte do que aparenta", "from_knowledge": ["K0003"]}]}
```

```json
{"last_tick": {"day": 162011, "minute": 540, "turn": "T000003"}, "turns_since_npc_initiative": 1,
 "scheduled": [{"id": "SCH0001", "day": 162030, "at": "manhã", "description": "Caravana de Ars chega a Roa de manhã", "status": "pending", "event": {"type": "world", "summary": "…", "location": "loc_roa", "importance": 3}}]}
```

O agendado da `ordem` (turn add) leva `order`: `{item, name, qty, to, unit_copper, paid_copper, pressa}`
(`rules/economy.json#orders`). No dia e período ele fecha `done` sozinho, sem cena, e põe o item no `inventory.carried`
de `to` (soma à pilha do mesmo id).

Patrono que é dádiva viva: `sage_told` = `{novo|objeto|pista|hostil|luta|agenda|mana|emocao: [ids]}` (`pista`: `<fio>:R<n>`; `agenda`: o `SCH…` grande de hoje com o PC; `mana`: `<npc>:<turno>`; `emocao`: `<npc>:<linha do stance_vs_pc>`) é do engine, o que ela já disse; o `turn new`
grava no turno `sage_cues` (o 🧠 do que ela diz agora) e o apply recusa a prosa sem a fala dela (`SAGE_SILENT`; turno
`sage_quiet: "<porquê>"` cala; `rules/origins.json#patron.gift.voice`); ela não tem lugar na cena (`SAGE_BODY`) e não
afirma o futuro (`SAGE_FUTURE`). O exame do PC (teste de `voice.analysis.skills`, ou oráculo com `--thread`) sai pela fala
dela (`SAGE_ANALYSIS`), e o sem mentira de rotina, sem o jogador perguntar, é recusado (`SAGE_NO_LIE`; leva 189). Com o 🧠 sai a 🎭, a atuação do estágio em que ela está (o `name` do traço ou um
alias, `rules/origins.json#patron.gift.acting.stages`; TNS-20261113-13): o GM que não vê o vídeo atua por ela, não pelos rótulos.
A fala, o não e o tratamento do estágio vão em todo turno na 🧠 Dádiva viva (leva 170); o tratamento de perto vale com
`mechanics.evolves.near: true` no traço ou as almas na metade do Festival. Avisos: `SAGE_LONG`, `SAGE_ADDRESS`, `SAGE_SURPRISE`.
O `plan` do NPC é objeto (`goal`, `steps`, `current_step`); o prazo dele é um agendado (`turn add schedule`).
O passo atual é o `active` ou o primeiro `pending`; objetivo que a história cumpriu fecha no turno
(`goals[id=G…].status` `done`) e leva o plano junto (o 🫂 e o lance deixam de citá-lo).
`wants_checked` é do engine: o dia em que o GM conferiu o que o NPC quer com a história (`npc … --checked`); sem ele ou
com `rules/social.json#npc_in_scene.review_days` dias, a decisão do NPC recusa (`NPC_WANTS_UNCHECKED`) e o 🫂 o marca 🔎.
`review` (`{day, turn, why}`) é o carimbo do pente fino do mundo (DA-20261117-04): o apply do turno `world.revisao` grava
`day` e `turn` em todo `agent_state/npc_*` que ele toca, e em `world/political_map.json powers[id=…].clock.review` do
relógio tocado. O `why` é do GM: o porquê do que fica (`op set … review.why "…"`). `memory.world_due` conta desde o
carimbo, e sem ele desde o último `world.revisao` que tocou o NPC ou desde o início da sessão. Com pendência, na retomada
e na virada de dia, o `turn new` de jogo mostra a linha 🔎 (aviso, não trava; autor 21/11), salvo em combate ativo ou com
cena íntima aberta.
O lance `avanco` da iniciativa cita o objetivo ativo parado há mais tempo (o último turno em que uma decisão do NPC o
citou em `motive`; desempate: `priority`). Em cena, a linha da iniciativa traz o mesmo avanço. Objetivo de procurar leva
`"seeks": {"what": "…", "where": "<local>"}` (a linha lembra o oráculo e o check da busca; `rules/social.json#npc_initiative.seeks`). Ordem do PC que o NPC aceita é objetivo,
não intenção: a intenção é do momento e a próxima decisão a troca.
`turns_since_theme` é do engine: por tema `present` do config, turnos de cena narrados sem ele; a cada
`rules/narration.json#clean_world.after_scenes` o `apply` lista quem o carrega no estado ("Mundo limpo"); `theme_skips`
conta os `theme_skip` seguidos de cada tema sem ele na prosa (o segundo avisa `THEME_SKIP_REPEAT`). O tema fora do config
vale `present`; um 🌑 por cena (o mais atrasado), e `theme_due` guarda os que esperam a cena seguinte; `theme_face` é o
rodízio das faces; o ecchi tem vaga própria e zera pela flag (`rules/narration.json#clean_world`, recado nº 37).
`reward_deferred` guarda, por feito, o adiamento único da recompensa vencida: `{turn, day, reason}` (do campo `reward_deferred`
do turno; `rules/rewards.json#overdue`).
`fame_draw_last` é do engine: por região (ou `<nome>@<região>`), o dia da última semana em que o tick contou a fama que
atrai gente (a linha da pendência do tick; `rules/social.json#fame.draw`).
`turns_since_offstage_event` é do engine: turnos de cena sem evento longe do PC; a cada
`rules/social.json#npc_initiative.offstage_after_turns` o `apply` nomeia quem age fora de cena ("Mundo fora de cena").
`static_decisions` é do engine: quantas decisões seguidas sem mudar humor, intenção, plano, objetivo ou trajetória
(`NPC_STATIC` a cada `rules/social.json#npc_in_scene.static_after`).
A iniciativa marcada para uma hora leva `"next_initiative": {"day": …, "at": "<período>"}` (`rules/calendar.json#day_periods`):
no próprio dia ela só vence no começo do período, e o turno que anda horas a lista quando o relógio chega lá.
Agendado com `consequence_of` é criado pelo tick para o relógio cheio, não expira e fecha com `fulfills`.
Agendado que o PC conhece leva `"agenda": true` e entra no 📅 do cabeçalho do turno (`turn new`/`turn add`);
sem a marca, é do mundo e só o GM vê. O turno que põe o PC em cena com todos os atores dele antes do prazo avisa uma vez
(`AGENDA_MET`; o engine carimba `met`; o agendado que nasce no próprio turno não conta): `--fulfills`, cancelar ou deixar é do GM. Agendado com hora leva `at`, um período de `rules/calendar.json#day_periods`: vence quando o relógio
chega ao começo dele (sem `at`, na virada do dia; o texto que cita um período sem `at` dá
`SCHEDULED_NO_TIME`). Vencido **hoje** onde o PC está (ficha, ou cena com ele presente, ou um local que os contém abaixo
da povoação: a ala dentro do palácio, nunca a cidade inteira) é cena: o
tick o marca `"status": "due"` com `"reminder": true` e lembra "📅 venceu, com o PC no lugar"; ele fica no
recap até o evento ou a decisão de NPC que joga a cena levar `fulfills: "SCH…"` (`turn add event|npc … --fulfills
SCH…`), que o fecha (`done`, `fulfilled_by`); o mesmo vale para um pendente que um NPC cumpre antes do dia. Se o dia
vira sem a cena, ele acontece sem o PC (`done`, `missed: true`, evento fora de cena; decisão do autor, 2026-10-19).
NPC de `event.actors` com a ficha fora do local do evento (nem dentro dele, nem num local que o contém) também o segura
em `due`: o ledger não grava quem não estava lá; se o dia vira com ele longe, não aconteceu (`missed`, sem evento), e o que ele
queria segue no `agent_state`. Com o **PC** em `event.actors` ele nunca sai fora de cena: longe do PC fica `due` ("o PC é
parte dele") e, o dia virando ou pulando sem a cena, não aconteceu (`missed`, sem evento; achado DON-20261117-03).
O agendado novo com o PC em `event.actors` diz se espera por ele: `"waits_pc": true` (cena com ele, como acima) ou
`false` (o mundo faz sem ele: o anúncio, o lote que fecha, o prazo; sai fora de cena como qualquer agendado e o PC
fica fora dos atores do evento). Sem o campo, `SCHEDULED_PC_ROLE` recusa o novo e avisa o pendente antigo
(`turn add schedule … --waits-pc sim|nao`; DEV-20261203-SL-39).
Condição ("quando Gerard voltar") não é agendado: é intenção do NPC.
Num salto de dias, o agendado que passou vira evento, como sempre (salvo o que espera o PC: `waits_pc` true).
Disputa entre NPCs com prazo leva `"contest": "<caso>"` (`rules/checks.json#contests`) e os dois lados em `event.actors`
(`turn add schedule … --contest <caso> --actors a,b`; senão `CONTEST_SCHEDULE`). Com o PC no lugar no dia, é cena como
qualquer agendado (`check --disputa`). Sem ele, o tick rola a disputa com a ficha dos dois, com semente fixa pelo id
(não vai ao `dice/log.jsonl`: refazer o `apply` não rerrola), grava o vencedor e o 🎲 em `event.contest`
(`case`, `winner`, `line`) e deixa a pendência ao GM: o que muda, o que cada lado sabe e o vetor até o PC
(`rules/social.json#npc_contest`).

## `quests/<id>.json` e `threads.json`

```json
{"id": "quest_lobos_moinho", "title": "Lobos no moinho velho", "type": "guild", "rank": "D", "giver": "npc_hanna",
 "status": "open", "accepted_by": null, "objectives": [{"id": "o1", "text": "Expulsar a matilha", "done": false}],
 "progress": {"segments": 4, "filled": 0}, "deadline_day": 162025, "reward": {"copper": 30, "other": []},
 "on_fail": "O moleiro abandona o moinho", "on_ignore": "Outra party aceita em 5 dias",
 "briefing": "Matilha de 5 lobos no moinho velho, a leste; prova: as orelhas; 4 dias"}
```

Onde o universo traz `rules/guild.json#designated_above` (o Naruto), a quest que quem manda designa
grava `designated_by` (o id de quem designou, nunca o PC): ela não tem o teto de `accept_above`, que
vale só para a missão que o próprio PC pede. O posto é título, nunca a força. A missão conjunta (dois times,
esquadrão misto) é uma quest só: o PC em `accepted_by`, os outros que vão em `party`, e o pagamento é o
líquido do PC (`rules/guild.json#quest_card.joint` do Naruto).

Quest de guilda nasce com `briefing`, o papel inteiro (`rules/guild.json#quest_card`), no turno em que
aparece; sem ele, `QUEST_NO_BRIEFING` (só na criação).

Quest de guilda concluída num turno **sem dado do PC** grava `resolved_by`: a arte da ficha que a
resolve por escala (2+ ranks acima do rank da quest, `rules/ranks.json#scale_resolution`; C e B são
Avançado, então Santo fica só +1 e rola com vantagem), `"dado:T000092,T000093"` (os turnos aplicados em
que o PC ou o grupo da quest rolou o que a decidiu; o grupo é `accepted_by` e a lista opcional `party`),
`"aliados"` (quem fecha rolou neste turno) ou `"sem_resistencia"`.
Sem isso, `QUEST_SCALE` (aviso); se toda arte da ficha fica 2+ acima, a escala dispensa o nome.

`reward.copper` é em **cobres**, na faixa do rank de `rules/economy.json#quest_rewards`
(SM §24: D = 10–50 cobres, C = 1–5 pratas, A = 5–30 Ouros; fora da faixa só com
`reward_reason`, senão `QUEST_REWARD`). O dinheiro de rank baixo vem da venda de
materiais, não da quest. Escolta grava `escort_days`: o teto passa a ser
`economy.json#escort.daily[rank]` × dias, e comida e pousada são do contratante.
Contrato pelo nome grava `hired_by_name` (o id do PC ou um nome de `world/fame.json#names`) e `rank` pelo risco que
o cartão mediria: a faixa ganha o prêmio do renome na região do contratante, com piso no meio da faixa a partir de
renome 20, e o `reward_reason` não abre esse limite (`QUEST_REWARD_NAME`; `rules/economy.json#hired_by_name`).
Quest que revela mais que o cartão é reclassificada: `set` em `rank` com reason
`guilda:<NPC>; <achado>`, e a recompensa segue a faixa nova (`guild.json#reclassification`).
Valor ainda a negociar em cena (reclassificação, contrato aberto): `reward.pending: true`;
a faixa não é cobrada até a quest fechar, e concluir com `pending` é recusado
(`QUEST_REWARD_PENDING`): grave `reward.copper` e `reward.pending: false` no mesmo turno.

```json
{"threads": [{"id": "thread_corvo", "title": "O bando da estrada", "nature": "aventura", "status": "active",
  "hook": "Caravanas chegam com menos carga", "clock": {"segments": 6, "filled": 2, "cadence_days": 10, "next_tick_day": 162020},
  "on_complete": "A estrada fecha", "related": ["fac_corvo_cinzento"]}]}
```

`nature`: `politico | pessoal | economico | aventura | cosmico`. `against_pc` (`true` ou a lista de quem): alguém tentou matar, ferir ou
derrubar o PC; a cena do fio ou com quem atentou declara a opção mais dura do menu (`menu --edge`, `rules/narration.json#menu_edge`).

Fio de **mistério** leva `mystery` (`rules/checks.json#mystery`, `gm/oracle.md` §3-A):

```json
"mystery": {"question": "Quem envenenou o poço do moinho?",
  "truth": {"statement": "O moleiro envenenou o próprio poço para vender a terra", "source": "D000412"},
  "revelations": [{"id": "R1", "text": "O veneno é raiz-de-lobo da horta do moleiro",
                   "paths": ["horta", "boticário", "balde do poço"], "found": "F0120"},
                  {"id": "R2", "text": "O moleiro deve a um comprador de terras", "anywhere": true}],
  "open": [{"q": "A quem o moleiro deve?", "link": "a dívida é o motivo de envenenar a própria terra"}]}
```

`truth.source` aceita, no turno que cria o mistério, `"@f<n>"` (o fato `facts[n]` do turno) ou `"@<n>"`
(o evento `events[n]`): o `apply` troca pelo id que ele dá.
`truth` é só do GM: o Narrador não a lê, e nada dela entra na narração antes de ser revelado. A
revelação achada grava `found` (fato ou turno). O oráculo registra `thread` (qualquer fio ativo) e, no
mistério, `serves` (R<n>/Q<n>); pergunta que toca o quadro sem `--thread` é recusada (`ORACLE_FISHING`;
`fishing` só em turno antigo). O turno que investiga o mistério grava
`intent.thread` com o id do fio: cena do fio sem mudança no quadro é cena morta (`#mystery.dead_scenes`).
Sem `intent.thread`, o fio é inferido: o turno de jogo que põe em cena (presente, decide, age, é alvo, lugar)
alguém só do fio conta como cena dele. As âncoras são o `related` e as pessoas do `about` dos fatos do fio (a
verdade, as revelações achadas e o fato com o id do fio em `about` ou `tags`), menos o PC e o `related` de outro
fio ativo; lugar só pelo `related` (`engine/validate.py#thread_anchors`).
Mistério retirado pelo jogador fica `dormant`, com a verdade guardada. Avisos: `MYSTERY_NO_TRUTH`,
`MYSTERY_BOARD`, `REVELATION_PATHS`, `THREAD_STALE`; recusas do oráculo: `ORACLE_THREAD`,
`ORACLE_SERVES`.

---

## `events/S<nnnn>.json` — LEDGER (append-only)

```json
{"session": "S0001", "events": [
  {"id": "E000003", "turn": "T000002", "day": 162011, "minute": 600, "type": "combat",
   "summary": "Rudi derruba um bandido com Bala de Pedra", "actors": ["pc_rudi", "npc_bandido_1"],
   "location": "loc_estrada_roa", "witnesses": ["npc_lilia", "npc_bandido_2"], "importance": 6,
   "offscreen": false, "faction": null, "hostile_to": null, "cause": null, "creature_rank": null}
]}
```

`type`: `social | combat | encounter | travel | trade | discovery | death |
faction | world | npc_offscreen | training | rest | quest | clock`.
Encontro com monstro acima da faixa da região exige `cause`.
Feito de antes da campanha, só num turno `creation.*`: `"happened"` (a data
narrada, texto, ex. `"K446, inverno"`); `day` continua o do relógio e a crônica
mostra a narrada (`EVENT_HAPPENED` fora da criação).
Testemunhas e atores aprendem o `summary` como `witnessed`. Se o turno dá a
só parte deles uma dedução (`deduced`) ou um segredo que o summary cita
(≥ 25% das palavras da crença), o `apply` avisa
`SUMMARY_MAY_LEAK`: grave `"public_summary"` só com o visível (é ele que as
testemunhas aprendem), ou `"auto_knowledge": false`. No evento `retcon` o
`summary` é da mesa: só o `public_summary` vira saber, e só de quem o lote não
regrava com `know`; sem ele, ninguém aprende (`RETCON_KNOWLEDGE`).
Quem só alguns ouvem (`profile.visible_to`, a dádiva na cabeça do PC): o
summary que o cita, com testemunha fora da lista e fora do selado dentro de
quem ouve, o `apply` recusa sem `public_summary` (`GIFT_VOICE_LEAK`).
Voz do Mundo (só com traço `mechanics.world_voice` em `actors`, ou no
portador dito em `"of"` quando ele não age, como no sono do Festival; senão
`WORLD_VOICE_NONE`; `rules/combat.json#outside_powers.world_voice`):
`"world_voice": {"says": "Confirmado. … adquirido.", "heard_by": [ids], "of"?: id}`; o
`says` vai na prosa como está (`WORLD_VOICE_UNSAID`) e cada `heard_by` aprende
o anúncio (`magic`, com o evento). O `heard_by` aceita também `"mundo"` (todo vivo com ficha) e `"local:<loc>"`
(todo vivo com ficha nesse lugar ou dentro dele). `config.world_voice.reach` = `{rotina|medio|maior|supremo|festival:
portador|local|reino|mundo}` dá o alcance mínimo pelo marco (`reason marco:<tamanho>:…`) ou pelo Festival do turno
(`WORLD_VOICE_REACH`). Traço ou heritage novo do portador sem esse
anúncio no turno: `WORLD_VOICE_MISSING`.
Feito público do PC: `"feat": true` (com testemunhas e importância ≥ 6). Evento
com `public_summary` do PC, importância ≥ 7 e `feat` em branco dá `FEAT_UNMARKED`
(`apply`, `validate`) até a resposta: `true` com `feat_rank`, ou `false` (não foi
feito); o antigo, por `event_amend` num `meta.retcon`. O
eco que o mundo dá ou oferece em reação é outro evento, com `"echo_of"` (id
ou lista de ids) e `"echo_kind"` (`rules/social.json#victory_echo`). Feito
sem eco depois de 7 dias gera `ECHO_MISSING`, e feito só com medo ou cobiça
gera `ECHO_ONLY_NEGATIVE` (avisos no `apply`, `validate` e `recap`).
Feito novo declara `"feat_rank"` (F..S; `FEAT_RANK`). Feito de peso que muda o arco (fundação, coroação, tratado, queda,
fio central) leva `"arc_milestone": "<kind>"` (`rules/progression.json#arc_milestone`; `ARC_MILESTONE`): a crônica marca a
linha, e não é degrau de poder; o feito antigo se marca por `event_amend` num `meta.retcon`. **Recompensa** é outra
conta (`rules/rewards.json`): evento com `"reward_of"` (feito ou lista) e
`"reward": {"category", "rank", "item", "uso_hoje"}` (+ `"attribute"` com o
porquê, se der ponto de atributo). A categoria é do catálogo (o que muda a
ficha), o rank é o do feito ou maior, e o turno da entrega põe a recompensa
na ficha. No turno de cena do feito (fora `meta.`, `creation.`, `world.` e `combat.`), a recompensa vem
(`"reward_of": "@n"`, o feito do mesmo turno) ou ganha data em `agent_state/world.json#scheduled` com
`"reward_of": "@n"` ou o id (`FEAT_REWARD_MISSING`); o `@n` vira o id ao gravar. Entregue em
cena antes da data, o tick fecha o agendamento sem gravar a entrega de novo.
O `event.type` de um agendamento é um tipo de evento válido (`SCHEMA` no
`apply` que o agenda, não no tick do dia marcado). Sem
recompensa nem data marcada depois de 7 dias ou 10 turnos: `REWARD_DUE`
(`validate`, `recap`, `turn new`); o `session review` lista o feito da sessão
ainda no prazo (🎁). Eco não quita recompensa. Feito antigo
que não foi marcado como `feat` (o ledger não se edita) se paga do mesmo
jeito: `reward_of` aceita qualquer evento, e o rank mínimo sai da
importância dele (`rules/rewards.json#rank_by_importance`).

## `turns/T<nnnnnn>.json` — registro do turno

O caminho padrão monta o registro por pedaços (`turn add`, `engine/README.md`); o formato abaixo é o mesmo,
e editá-lo à mão continua valendo. Cada pedaço (`events`, `facts`, `rumors`, `knowledge_changes` e o `item` dele,
`npc_decisions`, `state_changes`) só tem as chaves deste documento (`engine/apply.py#PIECE_KEYS`): outra recusa
(`SCHEMA`, com o nome certo quando há um parecido) e sai com `drop <campo>[n].<chave>`.

```json
{
  "turn": "T000004",
  "session": "S0001",
  "base_revision": 3,
  "status": "proposed",
  "applied": null,
  "clock_before": {"absolute_day": 162011, "minute": 600},
  "player_input": "Eu ataco o bandido mais próximo com Bala de Pedra",
  "intent": {"type": "combat.spell", "actor": "pc_rudi", "targets": ["npc_bandido_1"], "summary": "Bala de Pedra, Iniciante"},
  "relevant": true,
  "consulted": ["universes/mushoku_tensei/rules/combat.json"],
  "rolls": [{"id": "r1", "actor": "pc_rudi", "purpose": "ataque mágico", "formula": "1d20+4", "dice": [15], "kept": 15,
             "source": "engine", "total": 19, "dc": 12, "dc_basis": "CA do bandido", "margin": 7, "degree": "success"},
            {"id": "r2", "actor": "pc_rudi", "purpose": "dano", "formula": "1d8", "dice": [6], "kept": 6, "modifier": 0,
             "source": "engine", "total": 6}],
  // rolagem do check grava também "form" (mundo | pessoa | disputa | regra | mao: quem resistiu, rules/checks.json#forms)
  // e "derived" (false = número à mão ou :N escolhido na faixa social). A disputa grava duas: a de quem resiste
  // (sem dc) e a de quem age, com "dc" = total do outro + 1, "contest" e "margin" contra o total dele.
  "oracle": [],
  "resolution": "Acerta; 1d8 = 6 de dano",
  // oracle (quando há): {"question": "há…?", "likelihood": "improvavel", "chance": 30, "why": "…", "roll": 16,
  //                      "answer": "SIM | SIM, mas | SIM (excepcional) | NÃO, mas | NÃO | NÃO (excepcional)", "log_id": "…"}
  //   a tirada de fama (oracle --fame): "likelihood": "fama", "fame": "<região>|<nome>@<região>", e a chance exata da fama
  //   (rules/social.json#fame.draw); o apply confere a chance contra a fama de agora
  "npc_decisions": [{"npc": "npc_bandido_2", "decision": "Foge para a mata", "uses_knowledge": [], "perceived": ["E000005"]}],
  "state_changes": [
    {"by": "rules", "op": "inc", "file": "entities/characters/npc_bandido_1.json", "path": "stats.hp.current", "value": -6, "reason": "roll:r2"},
    {"by": "rules", "op": "inc", "file": "entities/characters/pc_rudi.json", "path": "stats.mana.current", "value": -5}
  ],
  "knowledge_changes": [{"holder": "npc_lilia", "item": {"belief": "Rudi conjura sem hesitar", "about": ["pc_rudi"], "source": "witnessed", "confidence": "high"}}],
  "facts": [],
  "rumors": [],
  "events": [{"type": "combat", "summary": "Rudi derruba bandido", "actors": ["pc_rudi", "npc_bandido_1"], "location": "loc_estrada_roa", "witnesses": ["npc_lilia", "npc_bandido_2"], "importance": 4}],
  "memory": {"episodic": "Rudi derruba bandido; o outro foge.", "persistent": [], "resolve_persistent": [], "chronicle": null},
  "time": {"advance_minutes": 1},
  "scene": {"situation": "Um bandido caído, outro correndo para a mata", "present": ["pc_rudi", "npc_lilia"]},
  "menu": {"options": ["Perseguir", "Revistar o caído", "Ajudar Lilia", "Voltar a Roa", "Interrogar"], "free": "6. Outra ação (descreva)"},
  "mentions": ["pc_rudi", "npc_bandido_1", "npc_bandido_2", "npc_lilia"],
  "content_flags": [],
  "narrative": "A pedra sai da sua palma…"
}
```

Turno `combat.round` grava a rodada: `round: {"n": 1, "turns": [{"actor": "npc_x", "did": "o que tentou e a reação de
quem recebeu", "rolls": ["r2"], "condition": "controlado"}]}`, um por vivo da ordem do `world/encounter.json`
(sem ele, `TURN_SKIPPED`), e sempre tem `menu` (`ROUND_WITHOUT_MENU`; `rules/combat.json#round_narration`). A luta
simulada (só a pedido, com `skip_requested`) grava `rounds: [{"n": 1, "turns": [...]}, …]`, uma entrada por rodada; a
última leva um por vivo da ordem (`ROUNDS_UNASKED`, `SIMULATED_BOSS`; `rules/combat.json#round_narration.simulated`).

Campos opcionais do turno: `time.rest` (repouso num turno composto cujo
`intent.type` não é `rest.*`, ex. `"full_sleep"`, a chave da regra de
recuperação do universo; com ele o apply lista a recuperação pendente mesmo
sem virar o dia), `config` (mescla em `campaign.json#config` pelo JSON Merge
Patch, RFC 7396: objeto mescla fundo, `null` apaga, lista e valor trocam; aceito só em `creation.*` ou `meta.config`),
`npc_decisions[].uses_knowledge` (ids K…, ou `@k<n>` = o n-ésimo `knowledge_changes` do turno),
`events[].fulfills` / `npc_decisions[].fulfills` (fecha o agendado `SCH…` que a cena jogou),
`npc_decisions[].motive` (o porquê da iniciativa fora de cena, do estado dele: objetivo `G…`, intenção `i1`, `plano`,
evento `E…`, facção dele, NPC ligado; com `uses_knowledge` vazio e sem ele, `NPC_NO_MOTIVE`),
`npc_decisions[].keeps` (por que o NPC não muda depois do `NPC_STATIC`; zera `static_decisions`, senão
`NPC_STATIC_UNEXPLAINED`),
`npc_decisions[].initiative` (zera o contador do mundo vivo) e
`npc_decisions[].agent_state` (mescla no agent state do NPC; `reflections` se acrescenta), `resources` (registros do
`engine resource`: estoque, transferência e preço no corpo, com as ops `reason: resource:<id>`; só no universo com a
regra), `casts`
(registros do `engine cast`: o apply recomputa custo, rank efetivo e dano e
exige o `inc stats.mana.current` com `reason: cast:<id>`; cura e desintoxicação
(`magic.json#healing_table.applies_to`) não têm dano, e o registro leva `healing`, a escala de cura; `forma` é obrigatória
(`CAST_NO_FORM`), `verso` também no canto pleno e no ritual (`CAST_NO_VERSE`), literal na narração
(`VERSE_NOT_NARRATED`), `heritage_power` é o poder herdado usado (na `heranca`, sempre; obrigatório com mais de um,
`HERITAGE_AMBIGUOUS`), `nome` é o nome que o PC diz e `sem_nome` o motivo de não dizer (o cast do PC com voz leva um
dos dois ou o poder, `CAST_NO_NAME`), e o nome vai à boca (`POWER_NAME_UNSAID`, `magic.json#speaking.name_said`), `velocidade` é só registro, e a mista guarda `mixed_check`, o
grau do teste de CON que o apply lê da rolagem `(cast:<id>)` do turno,
`CAST_MIXED_CHECK`), `content_flags`
(`romance` · `intimidade` · `sexual` · `nudez` · `exposicao`, em parte; `romance` com
`intimidade`/`sexual` só com a aresta `romance: true` entre os participantes, `ROMANCE_UNBACKED`; as duas
exigem `profile.body` de quem se expõe — `exposed`, ou todos sem a
lista —, `BODY_UNDESCRIBED`) e `content_participants` (todos os
envolvidos, além de actor/targets — o engine confere idade e corpo adultos).
Turno `intimidade`/`sexual` avança no máximo
`rules/narration.json#scene_altitude.beat_max_minutes` (`BEAT_SKIPPED`);
`skip_requested` (texto não vazio com as palavras do jogador pedindo para pular;
outro tipo ou texto vazio recusa: `SKIP_REQUEST_TEXT`; paráfrase é aceita) libera a cena
inteira num turno. Sem teto (`policies/content.md` §1.1): o ato roda em beats; o pulo é só do jogador.
`theme_skip` (`{"<tema>": "<motivo>"}`): o tema `present` não cabe nesta cena; adia o 🌑 Mundo limpo
`clean_world.skip_rearm` cenas (não zera) e só vale num turno de cena, com alguém no estado que carregue o tema
(`THEME_SKIP_NO_SCENE`; `THEME_SKIP_NO_CARRIER` quando o cânone da região o tem; `rules/narration.json#clean_world`).
`mentions` também registra a aparição de cada NPC com agent state
(`last_appearance_turn`, rotação de elenco; do patrono, `last_blessing_turn`).
Citação só no menu ou nas linhas 🔮/⚙️/🎲 não registra aparição; prosa ou participação em evento continua contando.
A prosa, o fato ou o saber que apresenta alguém pelo ofício ("um curtidor, Otto") com o nome de um NPC
fora de `mentions` e da cena, sem ficha nova com esse nome no turno, ganha `NAME_CLASH`: se é ele, o id
em `mentions`; se é outro, ficha nova (de preferência com outro nome).
`blessing_deferred` (motivo) adia uma vez a bênção devida do patrono de graça
(`rules/origins.json#patron.unasked_offer`; gravado no agent state dele); `reward_deferred` (motivo), uma vez por feito, a
recompensa vencida (`rules/rewards.json#overdue`; gravado em `agent_state/world.json`). O engine
acrescenta ao aplicar: `status`, `applied`, `revision_after`,
`clock_after`, `assigned` (ids gerados), `world_tick` (relatório do
tick, se o dia mudou) e `seal` (sha256 do registro sem o selo; turno
aplicado que muda depois é `TURN_TAMPERED`, e o primeiro turno selado fica
em `campaign.json#sealed_from`). O apply também sela cada arquivo de estado JSON que grava (`state_seal.json` na raiz
da campanha: caminho → sha256 do conteúdo); o `turn new` recusa o que mudou por fora (`STATE_EDITED_OUTSIDE`): a
correção do OOC vai pelo `fix <c> --ooc "<pedido>" <op>` (um `meta.config` aplicado num comando), e a edição do autor
fica com `fix … --adopt <arquivo>` (a lista vai no campo `adopt` do turno). `resealed` (lista de `at`, `reason`,
`seal_was`) é do `turn reseal`, para o registro reconstruído com /retcon.
`amended` (lista de `turn`, `field`, `old`, `new`, `reason`, `seal_was`) é a
errata de um `meta.retcon` (`event_amend` com `turn`): a narração, uma
decisão de NPC ou o resumo de um evento do registro selado trocam um trecho,
e o turno é selado de novo; o menu não muda (a escolha vale pelo número).

### Operações (`state_changes`)

| `op` | Campos | Efeito |
|---|---|---|
| `set` | `path`, `value` | atribui |
| `inc` | `path`, `value` (número) | soma (negativo subtrai) |
| `merge` | `path`, `value` (objeto) | mescla rasa |
| `append` | `path` (lista), `value` | acrescenta |
| `remove` | `path` (lista), `match` (objeto); ou `path` com seletor (`inventory.carried[id=x]`); ou `path` de um campo que não é lista, sem `match` | remove os itens que casam; no campo, tira a chave |
| `create` | `value` (documento) | cria arquivo novo (falha se existir) |

Caminho: `stats.hp.current`, `inventory.carried[id=item_cajado].qty`,
`edges[to=pc_rudi].bond`, `items[0]`. Campos opcionais: `reason`
(ex.: `trait:manancial_sem_fundo`). `reason: roll:<id>` liga um `inc` a uma
rolagem do turno e o valor gravado tem de ser exatamente o rolado
(`roll:r2+r3` soma; `roll:r2/2` divide com arredondamento para baixo —
Touki Pleno, barreira); divergência é `ROLL_REF`. Dano em turno
`combat.*` sem `reason` gera o aviso `DAMAGE_UNSOURCED`. `by`: `gm | rules | world | npc:<id>`
(nunca `narrator`), com permissão em `agents/permissions.json`; arquivo
gerenciado pelo engine é recusado com o nome do campo do turno que o muda
(`campaign.json` → `config`). O ponto de atributo que sobe a máxima de um recurso (o PV pela VIT, o do universo pela
INT) sobe a atual o mesmo tanto no mesmo turno (`inc stats.<recurso>.current <ganho> --reason "ganho:<recurso>.max"`);
sem ele, `POOL_GAIN_MISSING` (`_base/rules/attributes.json#pool_gain`; criação e `/retcon` ficam de fora). O `apply` mostra só os avisos que o turno
criou; o aviso que já estava de pé aparece no `validate` do início e do fim
da sessão.

---

## `memory/`

- `episodic/S<n>.md`: `- T000004 [K450 Primavera 12, 10:01 · loc_estrada_roa] Rudi derruba bandido (E000005)`.
- `persistent.json`:

```json
{"items": [{"id": "M0001", "kind": "promise", "text": "Rudi prometeu ajudar Lilia a chegar ao rank D", "importance": 6, "status": "open",
  "related": ["npc_lilia", "pc_rudi"], "tags": ["rank", "treino"], "events": ["E000004"], "created_turn": "T000003", "resolved_turn": null}]}
```

`kind`: `promise | debt | wound | mystery | decision | consequence | secret | goal`. No turno, o item leva só
`kind`, `text`, `importance`, `status`, `related` (ids), `events` e `tags` (palavras que o `engine find` acha); outra
chave recusa (`SCHEMA`), para nada sumir calado.
O `text` nunca se reescreve; um esclarecimento entra por `memory.amend: [{"id": "M0003", "note": "…"}]` no
turno, e o apply acrescenta `notes: [{"turn", "note"}]`, que o recap mostra embaixo da memória. O mesmo amend
leva `related` e `tags` opcionais, que só se acrescentam aos da memória.
Memória aberta com uma resolvida mais nova do mesmo assunto (5+ palavras de 5+ letras em comum) é superada: o
recap a mostra com a nova embaixo (⚠️), e o turno que resolve a nova avisa (`MEMORY_SUPERSEDED`): resolva ou amende.

- `chronicle.md`: `## K450 — Primavera` → `- dia 12: … (E000005)`.
- `external_scene.json` (só enquanto aberta): a cena íntima jogada em outro agente, `{"with": [ids], "from_turn",
  "clock"}`. `session external <c> --with <ids>` abre; o mundo para (o apply recusa `EXTERNAL_SCOPE`: tick e virada de
  dia, turno `world.`/`time.`/`creation.`, op, decisão, conhecimento e evento de quem está fora, NPC nova, rumor e fato
  fora da cena; `time advance` também; o 🌑 e o 🎬 não contam). `session return <c>` fecha e lista os turnos desde
  `from_turn` e o que cada um mudou, mais o `STATE_EDITED_OUTSIDE`, para o Mestre da mesa revisar e corrigir.
- `sessions/S<n>.md`: seções **Aconteceu**, **Mudou no mundo**, **Fios
  abertos**, **Onde parou**, **Próximos ganchos**.
- `narration_dna.md`: o que é só da mesa (vozes, patrono, trilha, muletas, palavras que o jogador proibiu na fala do PC, fatos, trechos), em prosa; duas seções viram aviso ou recusa no apply: `## Muletas` (PROSE_TIC) e `## Nunca na boca do PC` (PC_WORD_NEVER, na fala sugerida do menu); o estilo de
  toda mesa é `agents/author_profile.json`, que vence a DNA (o recap mostra os dois inteiros;
  `gm/save_and_resume.md`). Os ponteiros dele para regra (arquivo e seção, arquivo e chave) são conferidos pelo
  `validate` (`POINTER_BROKEN`), como os de `campaigns/<c>/gm/*.md`.

### `campaigns/<c>/gm/index.json` (o índice do material da mesa)

Material da mesa que não é estado (pesquisa da obra de origem, conferência de cânone, decisões da sessão zero) fica
em `campaigns/<c>/gm/`. Para o Mestre ler na hora do assunto, cada peça ganha uma entrada no índice, na forma do
`rules/index.json`: `{"situations": [{"when": "<palavras do assunto>", "see": ["gm/<arquivo>.md §N"], "note": "…"}]}`.
O `turn new` mostra 📎 (até 2 entradas) quando a fala do jogador tem um nome próprio do `when` (a frase escrita com
maiúscula, com ou sem espaço: "Qual Kreis" = "Qualkreis") ou 2+ frases ou palavras dele. Com `"card": "<o que vale na
mesa, até 700 caracteres>"`, o 📎 traz o cartão inteiro, e o arquivo do `see` fica para o detalhe; se a fala do turno
anterior já o trouxe, sai só o ponteiro. Com `"delivers": [{"target": "<id>", "path": "abilities.traits", "id": "<item>"}]`, o turno que
toca o assunto na resolução, nas decisões ou nos eventos sem a entrega avisa `TABLE_DUE` com o cartão. O `engine find` procura também no material de `gm/` (índice, seções dos .md
e chaves dos .json, sem os rascunhos), nas fichas, em `world/table_rules.json` e no DNA. O
`validate` confere os ponteiros (`POINTER_BROKEN`) e o cartão (`TABLE_CARD`). O `see` é relativo à pasta da campanha.
Rascunho de turno (peças, narração, script) se chama `gm/.tmp-<nome>`, que o git ignora; com outro nome de rascunho
(`_*`, `T000123_*`, `turnoNN_*`, `*.py`; `engine/lookup.py#SCRATCH`) o apply avisa `GM_SCRATCH`, sem bloquear.

## `dice/`

`pool.txt`: `0001 d4=3 d6=5 d8=2 d10=7 d12=11 d20=14 d100=63` — cada linha
dá um valor de cada dado; `3d6` consome três linhas. `cursor.json`:
`{"next": 1}`. Fonte registrada como `pool#0001`.
