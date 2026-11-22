# Auditoria do Sistema Bruto — Mushoku Tensei RPG

> Fase 1 do projeto. Leitura integral dos 6 arquivos `.md` fornecidos (5.837
> linhas). Objetivo: classificar o material, achar duplicidades, contradições
> e lacunas, e decidir **onde cada coisa vai morar** na arquitetura (código,
> dados de regra, cânone, adaptação do RPG, política do narrador ou guia de
> agente) sem perder a intenção original.
>
> Convenção de referência: `SM §N` = seção N do Sistema Mestre v7.8;
> `L-CRON`, `L-GEO`, `L-CULT`, `L-ORG`, `L-NPC` = arquivos de lore.

---


## 0. Hierarquia de fontes (revisão de 2026-10-03)

Esta auditoria tratou, na primeira versão, a wiki da obra como árbitro
quando o Sistema Mestre divergia dela (item C4). **Isso estava errado.** Os
arquivos `MUSHOKU_TENSEI_*` são o RPG e o mundo do autor, construído em
torno de Mushoku Tensei com mudanças deliberadas. Hierarquia vigente:

1. **Projeto** (os 6 arquivos) — vence sempre. Contradição interna se
   resolve pelas regras deles (patch mais recente, fonte única declarada,
   notas de reconciliação).
2. **Obra original** — soma onde o projeto não fala, sem contradizê-lo.
3. **Outros RPGs / sistema** — lacunas, adaptadas à física do mundo.

Onde esta auditoria fala em "divergência" do projeto em relação à obra,
leia: "fato do mundo do projeto que difere da obra" (registrado em
`adaptation/obra_original.json` para o agente não importar a obra). O
diagnóstico da correção está em `88334ff:dev/fidelidade_fonte.md`.

## 1. Inventário

| Arquivo | Linhas | Papel real | Destino |
|---|---:|---|---|
| `MUSHOKU_TENSEI_SISTEMA_MESTRE_v7.md` | 4.521 | Manual do mestre para RPG **em chat com LLM**: regras, tabelas, diretrizes de narração, protocolo de save, database de mundo | Dividido entre `universes/mushoku_tensei/rules/` (dados mecânicos), `adaptation/` (escolhas do RPG), `policies/` (narração/conteúdo) e prompts de agente |
| `MUSHOKU_TENSEI_LORE_CRONOLOGIA.md` | 224 | Eras históricas, calendário K, divergências de campanha | `canon/` (fatos) + `adaptation/obra_original.json` |
| `MUSHOKU_TENSEI_LORE_GEOGRAFIA.md` | 413 | Continentes, reinos, cidades, rotas | `canon/world/` |
| `MUSHOKU_TENSEI_LORE_CULTURA.md` | 264 | Religião, nobreza, casamento, tabus, escravidão | `canon/culture/` |
| `MUSHOKU_TENSEI_LORE_ORGANIZACOES.md` | 206 | Guilda, Triunvirato, Igreja, escolas, mercenários; agenda e "reação à anomalia" | `canon/organizations/` + agendas iniciais de facção (`adaptation/`) |
| `MUSHOKU_TENSEI_LORE_NPCS_MUNDO.md` | 207 | Sete Potências e topo do mundo; "figura fixa" vs "posto com ocupante sugerido" | `canon/characters/` + `adaptation/` (ocupantes escolhidos) |
| `README.md` | 2 | Placeholder ("AgentApolo") | Reescrito |

**Natureza do material.** O Sistema Mestre não é um livro de regras para
humanos rolarem dados: é um *prompt de sistema* para um LLM agir como mestre
num chat. Por isso mistura quatro coisas diferentes no mesmo texto:

1. **Mecânica determinística** (tabelas de CD, custo de mana, dano, moedas,
   promoção de guilda) → vira **dados + código**.
2. **Invariantes de mundo** ("o preço não sobe porque o PC enriqueceu",
   "mana trava na maturação", "NPC não conhece conceitos da Terra") → viram
   **validações no engine e testes**.
3. **Diretrizes de narração** (registro épico, decupagem anime, densidade,
   "clímax para antes da escolha") → viram **política do Narrador**.
4. **Diretrizes de condução** (mundo vivo, relógios de facção, mundo aberto)
   → viram **comportamento dos agentes World/NPC e do Orchestrator**.

A arquitetura precisa separar essas quatro camadas — o original só não as
separava porque o "engine" era o próprio LLM.

---

## 2. Classificação por domínio

Legenda de status: **IMPL** = já tem números/regra suficiente para código ·
**PARCIAL** = regra existe mas faltam números ou casos · **NARR** = só
diretriz narrativa · **AUS** = ausente.

### 2.1 Regras gerais / filosofia de mesa

| Item | Fonte | Status | Integração |
|---|---|---|---|
| Cinco pilares (vida inteira, esforço, duas faces, relações, consequências permanentes) | SM §1 | NARR | `policies/content.md` e `policies/narration.md`; "consequências permanentes" vira invariante do engine (eventos são imutáveis) |
| Justiça Absoluta: o mundo não escala contra o mérito | SM §35, §24 | IMPL (como invariante) | CD e preço **não recebem** o PC como entrada; teste dedicado |
| Anti-Inflação / Anti-Miséria | SM §24 | IMPL | `engine/economy`: preço = f(item, região, eventos); receita = praça × penetração × tíquete |
| POSTO ≠ NÍVEL | SM §4 | IMPL | Títulos são entidades separadas de ranks; monumento lê `titles`, nunca `stats` |
| Mundo Pleno: só o PC é configurável, o mundo nunca | SM XI | IMPL | `CampaignConfig` (diais) aplica-se só a entidades `is_player` |
| Interpretação generosa | SM XI-1 | NARR | Diretriz do Rules agent para ambiguidades de *contorno* de poder |
| Disciplina de Consequência Política | SM §30 | IMPL | Validador: ação hostil de facção exige facção registrada com agenda no mapa político |
| Escopo de regra de mesa (mundo/reino/domínio) | SM §29 | IMPL | `HouseRule.scope` obrigatório |
| Proibido puxar para trás / uso obrigatório de bênção | SM §6, XI-4 | PARCIAL | Auditoria automática: bênção registra `last_relevant_turn`; o engine sinaliza "nunca usada" |

### 2.2 Personagem e atributos

| Item | Fonte | Status | Integração |
|---|---|---|---|
| 6 atributos (FOR, AGI, VIT, INT, CON, CAR); mod = (v−10)//2 | SM §6 | IMPL | `rules/attributes.json` |
| Geração: point buy 27 (8–15) ou array 15/14/13/12/10/8 | SM §6 | IMPL | Criação de personagem |
| PV = 10 + 2×mod VIT + 2/marco físico + Touki | SM §6 | IMPL | Derivada |
| CA = 10 + mod AGI + armadura + escola; Iniciativa = mod AGI | SM §6 | IMPL | Derivada |
| Escala de atributos (20 teto mortal, 21–25, 26–30, 31+) | SM §6 | IMPL (tabela) | Narrador recebe a faixa para descrever; resolução por escala |
| Impacto cotidiano do atributo (16+ visível) | SM §6 | NARR | Política do Narrador |
| Bônus raciais | SM §3, XI-6 | IMPL | `rules/races.json` (marcado como adaptação do RPG) |
| Origem Nativo / Reencarnado (máx. 1 por campanha) | SM §5 | IMPL | Invariante: no máximo 1 entidade `origin=reincarnated` |
| Pacote do Reencarnado (7 vantagens, antecedente obrigatório) | SM §5-A | PARCIAL | Flags de vantagem; "vantagem em testes" vira `advantage` em perícias do domínio do antecedente |
| Bênçãos, maldições, Miko, olhos mágicos | SM §7, XI-4 | PARCIAL | Catálogo de `traits` com efeitos mecânicos quando definidos; resto é narrativo |
| Descrição física do PC obrigatória | SM §6 | IMPL | Campo obrigatório `appearance` na ficha |
| Fases da vida (0–10, 10–15, adulto) | SM §9–11 | PARCIAL | `age` + fase derivada; conteúdo por fase é diretriz |

### 2.3 Combate

| Item | Fonte | Status | Integração |
|---|---|---|---|
| Iniciativa d20 + AGI | SM §34 | IMPL | `engine/combat` |
| Ações: principal/movimento/bônus/reação | SM §34 | IMPL | Economia de ações |
| Ataque físico d20 + FOR/AGI + bônus de rank vs CA | SM §34 | IMPL | |
| Feitiço d20 + CON + rank vs CA/CD | SM §34 | IMPL | |
| Bônus de rank +1/+2/+4/+6/+8/+10/narrativo | SM §34 | IMPL | `rules/ranks.json` |
| Dano de feitiço 1d8/2d8/4d8/8d8/12d8 | SM §34 | IMPL | |
| **Dano de arma** | — | **AUS** | Adaptação proposta: dado da arma + mod + dados extras por rank de espada (paridade com a tabela de magia) |
| **Ataque/dano de monstro** | SM §35 só traz CD e PV | **AUS** | Adaptação: ataque = CD − 8; dano por rank de guilda (tabela nova, marcada `rpg_adaptation`) |
| Resolução por escala (2+ ranks acima = narrativo) | SM §34 | IMPL | Rules engine pula rolagem e registra vitória automática |
| Interrupção de conjurador: CON CD 10+dano | SM §17, §34 | IMPL | |
| Pressão de mana (testes VONT/CAR) | SM §34 | PARCIAL | VONT não existe (ver §4); usar CAR |
| Duelos de elite em 4 fases; clash margem 5+ | SM §34 | IMPL | Modo de combate especial (fase 2 do roadmap) |
| Batalha em massa: moral 2d6 + liderança | SM §34 | PARCIAL | Teste de moral implementável; camada estratégica é narrativa |
| Barreira: PV = 10 × rank; contramágica | SM §34 | IMPL | |
| Condições (queimando, congelando, sangrando, atordoado, exausto, medo) | SM §34 | PARCIAL | Faltam números de dano contínuo → adaptação (1d6/turno) |
| Morte: PV 0 = morrendo; 3 falhas de VIT = morte | SM §34 | IMPL | Testes de morte; morte é **evento permanente** |
| Ferimento grave deixa marca | SM §34 | PARCIAL | `injuries[]` persistente; tabela de cura por rank (SM §15) define o que remove |

### 2.4 Magia

| Item | Fonte | Status | Integração |
|---|---|---|---|
| 7 ranks por disciplina | SM §15 | IMPL | `skills: {disciplina: rank}` |
| Capacidade de mana (30/80/200/500/1500/4000+) | SM §18 | IMPL | |
| Mana trava na maturação (~10–12 anos) | SM §18, §39 erro 1 | IMPL (invariante) | `mana_max` só sobe com idade < maturação ou por evento de bênção explícito |
| Custo por rank 5/15/40/100/250/600/1500 | SM §18 | IMPL | |
| Sobrecarga ×2/×3/×5/×10 | SM §18 | IMPL | Multiplicador de escala de efeito |
| Esgotamento: 0 mana = desmaio; sono = 100%, descanso leve = 25% em 1 h (a hora: rpg_adaptation) | SM §18 | IMPL | |
| Encantamento / silenciosa / círculos | SM §17 | IMPL | Flag `silent_casting` por disciplina |
| Canto de amplificação (+10%/+50%/×3/+1 rank) | SM §17 | IMPL | |
| Magia mista: Avançado+ nos dois + CON CD 15 | SM §14 | IMPL | |
| Tabela de cura canônica (Santo membro c/ ossos, Rei regenera, Deus ressuscita recém-morto) | SM §15 | IMPL | Determina se `injury`/`death` é reversível |
| Escala de obra por rank (terra) | SM §17 | IMPL (tabela) | Tempo de obras mágicas |
| Database de feitiços | SM §16 | PARCIAL | Catálogo de exemplos; regra explícita: feitiço livre = elemento + rank + 3 decisões |
| Escala de impacto por rank (Avançado=praça … Deus=continental) | SM §35 | IMPL (tabela) | Narrador recebe a escala; World agent gera ecos (fama, preço, refugiados) |

### 2.5 Espada e Touki

| Item | Fonte | Status | Integração |
|---|---|---|---|
| 3 escolas: Deus-Espada (ofensa), Deus-Água (defesa), Deus-Norte (pragmatismo) | SM §19 | PARCIAL | Bônus citados ("+iniciativa, +dano") sem números → adaptação (+2) |
| Touki: Desperto +2 / Refinado +4 / Pleno +6 (+ meio dano de magia de rank inferior) | SM §20 | IMPL | |
| Técnicas nomeadas (Golpe da Luz, Fluxo, Roubo de Ritmo…) | SM §20 | IMPL | Catálogo com usos/combate |

### 2.6 Progressão

| Item | Fonte | Status | Integração |
|---|---|---|---|
| Sem XP: treino narrado + marcos | SM §36 | IMPL | `engine/progression`: horas de treino acumuladas por disciplina + marcos |
| Tempos de referência por rank | SM §36 | IMPL | Iniciante→Interm. meses; →Avançado 1–3 anos; →Santo 3–10; Santo→Rei décadas |
| Tutor acelera, não bloqueia (decisão do autor sobre o SM §36) | SM §36 + `rpg_adaptation` | IMPL (invariante) | Promoção a Santo+ exige `marco:<feito>` (`PROMOTION_FEAT`); tutor citado precisa de rank acima (`TUTOR_RANK`); sem tutor ×1,5 dias, salvo `self_taught` |
| Marcos menor/médio/maior/supremo | SM §36 | IMPL | |
| +1 atributo por marco de treino físico | SM §6, §36 | IMPL | |
| Reencarnado: treino infantil rende em dobro | SM §5-A | IMPL | Multiplicador |
| Bênção "Crescimento acelerado" (tempos pela metade) | SM XI-4 | IMPL | |
| Time skip com protocolo de 7 fluxos | SM §13 | IMPL | `engine/time.advance()` processa todos os fluxos e para em eventos de interrupção |

### 2.7 Inventário e economia

| Item | Fonte | Status | Integração |
|---|---|---|---|
| Moedas (pedra → ouro Asura), câmbio 5–15% | SM §24 | IMPL | `Money` em cobres (inteiro) |
| Custo de vida, preços de equipamento, recompensas por rank | SM §24 | IMPL | `rules/economy.json` |
| Grandes aquisições + manutenção 5–10%/ano | SM §25 | IMPL | |
| Negócios: investimento e renda 2–5%/mês | SM §26 | IMPL | |
| PIB de domínio, faixas per capita | SM §30-B | IMPL | |
| **Inventário (slots, peso, equipar)** | "capacidade de carga" citada em SM §6 | **AUS** | Adaptação: carga = FOR × 7 kg; itens com peso/valor/tags; equipamento por slot |
| Moedas regionais (Shinsa, Nota Real, minério verde) | L-GEO §4, SM §24 | PARCIAL | Moeda por região com câmbio |

### 2.8 Quests e guilda

| Item | Fonte | Status | Integração |
|---|---|---|---|
| Ranks F→S medem histórico, não poder | SM §21 | IMPL | `guild_rank` separado de skills |
| Aceitar até 1 rank acima | SM §21 | IMPL | Validador |
| Promoção por volume (10 F→E; 25 E→D ou 5 E consecutivas; 40 D→C…) | SM §22 | IMPL (até C) | C→B/B→A/A→S dependem de avaliação → evento narrativo |
| Tipos de quest por rank, recompensas | SM §22, §24 | IMPL | Gerador de quadro da guilda |
| Contrato de loot, formações | SM §22 | PARCIAL | Campos na party |
| Masmorras/labirintos por camada | SM §23 | PARCIAL | Estrutura de dungeon com camadas e faixa de fauna |
| Quests gerais (não-guilda) | — | AUS | Modelo genérico de `Quest` com objetivos, estado e consequências |

### 2.9 NPCs e relações

| Item | Fonte | Status | Integração |
|---|---|---|---|
| Ficha de vínculo (nível 0–5, quer, agenda, ferida, última cena) | SM §32 | IMPL | `Relationship` + `NPCAgentState` |
| Vínculo sobe por cena, nunca por skip; regressão com aviso | SM §32 | IMPL (invariante) | Time skip não aumenta `bond_level` |
| Mundo vivo: NPC age a cada 2–3 turnos | SM §38 | IMPL | Orchestrator agenda turnos de NPC Agent |
| Ministros (protocolo de confiança) | SM §30-A | IMPL | `MINISTER_UNINTRODUCED` (cena prévia), uma pessoa por pasta, ministro morto deixa a pasta órfã (`MINISTER_REF`); verba delegada com relatório na estação (`DELEGATION_REPORT`) |
| Reação à anomalia por organização | L-ORG §6, L-NPC | IMPL (tabela) | Política padrão do NPC/Faction agent |
| Vozes de NPC | SM §42-A | PARCIAL | Campo `voice` no perfil |
| Mapa do segredo (quem sabe o quê sobre o PC) | SM §42-A | IMPL | **É exatamente o KNOWLEDGE STATE** |
| Romance com vontade própria | SM §32, §33 | NARR + invariante | NPC agent decide; o engine aplica as regras fixas de conteúdo |

### 2.10 Mundo, facções, tempo e viagem

| Item | Fonte | Status | Integração |
|---|---|---|---|
| Continentes, reinos, cidades, rotas | SM §2, §44; L-GEO | IMPL (dados) | `canon/world` + grafo de locais |
| Tempos de viagem (dias/semanas/meses/~1 ano) | SM §37 | PARCIAL | Grafo com durações em dias por aresta (adaptação onde o cânone é vago) |
| Calendário K (Dragão Blindado), estações | L-CRON | IMPL | `WorldClock` em dias desde K0 |
| Relógios de facção (agenda avança por sessão/skip) | SM §38, L-ORG | IMPL | `Faction.clocks` com segmentos |
| Mundo aberto: 3–5 fios ativos | SM §38 | IMPL | `threads[]` com relógio; Orchestrator garante mínimo |
| Fama por região (renome/reputação 0–100), rumor viaja | SM §28 | IMPL | Rumor = evento de conhecimento com atraso de propagação |
| Faixas de fauna por região | SM §45 | IMPL (invariante) | Encontro aleatório só dentro da faixa; acima = evento com causa |
| Governo: ciclo por estação; aprovação/devoção | SM §30, §30-C | IMPL | Módulo de domínio (roadmap) |
| Mapa político obrigatório | SM §30 | IMPL | `PoliticalMap` no world state |

### 2.11 Memória e persistência

| Item | Fonte | Status | Integração |
|---|---|---|---|
| Save autossuficiente (SAVE_GAME.md) com 15 blocos obrigatórios | SM §42-A | IMPL (conceito) | Save = diretório JSON versionado; os blocos viram seções do estado |
| Bloco ⚙️ CONFIG lido antes de narrar | SM §42 | IMPL | `campaign.json:config`, carregado primeiro |
| Load: confirmar o recuperado antes de narrar | SM §42 | IMPL | Comando `recap` gerado do estado, não de memória do LLM |
| "Conflito save × chat: vale o mais recente" | SM §42 | IMPL | Log de eventos ordenado; o estado é derivado dele |
| Busca em chats antigos (`conversation_search`) | SM §42, §42-A | **artefato de plataforma** | Substituído por memória episódica pesquisável |
| DNA da narração | SM §42-A | PARCIAL | política `policies/narration.md` + estilo registrado na campanha |

### 2.12 Narrativa

Quase tudo de SM §38, §38-A, §33 e as notas de "como narrar" espalhadas
(feitiços vivos, canto é cena, impacto pleno, registro épico, decupagem
anime, densidade, clímax para antes da escolha). Status **NARR** →
`policies/narration.md`, consumido pelo Narrator. Duas regras viram
**invariantes de agência** testáveis:

- O Narrador **não decide** fala/decisão do PC (SM §38-A "clímax para antes
  da escolha"; exceção formal: a *Voz do Canto*, quando o jogador escolheu
  conjurar).
- O Narrador **não altera estado** (princípio do projeto).

### 2.13 Comandos e interface

O original define apenas: "save game", "quick save" (descontinuado), "skip X,
foco Y" (time skip controlado pelo jogador), menus de "5 opções + Outra ação",
"rolagens visíveis no formato padrão" (formato nunca definido) e turno
composto. → Terminal com comandos explícitos (`/save`, `/skip`, `/status`…) e
ações livres; sugestões de ação como menu.

### 2.14 Exemplos

Exemplos úteis para testes e narração: cálculo do banco em Ars (SM §24),
cidade de 30.000 hab. com PIB ~90.000 Ouros (SM §30-B), Bola de Fogo
sobrecarregada (SM §16), Cumulonimbus (SM §16), uso típico da Ministra
(SM §30-A-1). O exemplo do PIB vira teste de unidade.

---

## 3. Duplicidades

| # | Duplicação | Onde | Resolução |
|---|---|---|---|
| D1 | Tabela de população | SM §24-A (fonte "única" pelo patch 7.8) **e** SM §40 (versão antiga: "vila 500-2k, cidade 10-50k, capital regional 50-150k") **e** SM §24 cita "tabela de população, seção 30" | Fonte única = §24-A. §40 e a referência de §24 estavam desatualizadas apesar do patch |
| D2 | Escala de vínculo | SM §32: "Estranho → Conhecido → Amigo/Interesse → Íntimo → Parceiro" (5) **vs** ficha: "0 conhecido → 1 afinidade → 2 confiança → 3 íntimo → 4 declarado → 5 casa/família" (6) | Usa-se a escala numérica 0–5 da ficha; "Estranho" = sem relação registrada |
| D3 | Mundo vivo / iniciativa de NPC | SM §38, §38-A, §39 erro 21, XI-7 M11, §41 (duas vezes) | Uma única regra no Orchestrator (`npc_initiative_every_turns: 2-3`) |
| D4 | Justiça Absoluta / anti-nerf | SM §6, §24, §34, §35, §38, §39 (erros 8, 17, 29, 37), XI-1, XI-7 | Um invariante de engine + uma seção de política do narrador |
| D5 | Geografia | SM §2, SM §44, L-GEO | Canon fica em L-GEO (mais detalhado); SM §2/§44 viram resumos de jogo |
| D6 | Religião Milis e facções | SM §4, §31; L-CULT §1; L-GEO §2.3; L-ORG §3 | Um registro canônico (`canon/organizations/igreja_milis`) |
| D7 | Superd (tragédia, tabu) | SM §3, §43; L-CRON Era 8; L-CULT §5 | Um registro de raça + um evento histórico |
| D8 | Deus Dragão sem missão | SM §4-A, §39 erro 13, XI-3, XI-7 M9, L-NPC 1.2, L-CRON | Um registro de divergência + uma regra de aparição (raridade) |
| D9 | Bloco CONFIG | SM §42 e §42-A | Um schema `CampaignConfig` |
| D10 | Referência rápida | SM §40 inteira repete números das seções 15–37 | Gerada a partir dos JSON de regra (fonte única), não mantida à mão |

---

## 4. Contradições

| # | Contradição | Onde | Proposta |
|---|---|---|---|
| C1 | **Triunvirato**: "Guilda de Magia + Universidade + Guilda Mercenária" | SM §2 vs L-GEO §1.3 e L-ORG §2 ("Guilda dos Magos + Universidade de Ranoa + Oficina de Neris"; Mercenária é braço armado) | Prevalece a lore (mais específica e posterior) |
| C2 | **Posição de Asura**: "ao sul" | SM §44 vs SM §2 e L-GEO §1.2 ("OESTE") | Oeste (maioria das fontes) |
| C3 | **Continente Demônio**: "nordeste" | SM §2 vs L-GEO §0 ("leste"; Divino é "nordeste") e SM §44 ("leste") | Leste |
| C4 | **4º assento das Sete Potências**: SM §4 põe Deus Morte em 4º e a "posição histórica variável" em 7º; L-NPC diz que na obra o 4º é o Deus Demônio Laplace (selado) | SM §4 vs L-NPC §1 | **Revisado (2026-10-03): vale o SM §4.** A própria nota de reconciliação de L-NPC §1 resolve: o nome selado de Laplace é a "posição histórica variável" da lista de mesa. A decisão anterior (seguir a wiki) inverteu a hierarquia de fontes e foi desfeita — ver §0 e `88334ff:dev/fidelidade_fonte.md` |
| C5 | **"Os três últimos são títulos vivos"**, mas a lista põe os disputáveis em 4–6 e a posição variável em 7 | SM §4 (contradição interna) | Disputáveis = Morte, Espada, Norte (pelo nome), qualquer que seja a posição |
| C6 | **Calibragem do tom adulto**: SM §1 ("calibra-se a exposição"), §8 Passo 0 ("níveis de ecchi"), §31 ("calibragem na sessão zero") **vs** SM §33 ("NÃO EXISTE CALIBRAGEM DE NÍVEL") | Interna | Os **limites fixos** de §33 valem sempre e não são configuráveis. A *exposição a temas pesados* (escravidão, violência) é configurável (`content.themes`), como dizem §1/§31. O "registro único" fica como padrão do narrador |
| C7 | **Quick save** obrigatório no bloco CONFIG vs "quick save descontinuado" | SM §42 vs §42-A | Descontinuado: todo save é completo e atômico |
| C8 | **Atributos fantasmas**: testes de **VONT** e **PER** | SM §34 (pressão de mana, duelos, contramágica, alcance) vs SM §6 (só 6 atributos; CON inclui percepção) | PER → CON; VONT → CAR (a própria regra escreve "VONT/CAR"). Registrado como interpretação |
| C9 | **CD de boss**: tabela mostra +2 a +5; referência rápida diz "+3~5" | SM §35 vs §40 | A tabela vale |
| C10 | **Deus Dragão "reviveu o mundo mais de cem vezes"** sem o Hitogami | SM §4-A, L-CRON Era 2 | Fato do projeto: é "história pessoal dele" (SM §4-A). A causa dos ciclos fica em aberto por decisão do autor; não se importa a da obra |
| C11 | **Ocupantes sugeridos e o ano da campanha** | L-NPC, L-CRON | O projeto já resolve: o POSTO é fato de mundo e o ocupante em K440–470 é escolha de mesa (L-NPC, nota de uso; `adaptation/table_choices.json`). Não depende de datas da obra |
| C12 | **Grafia**: Zant/Zanto, Millishion/Milishion | L-GEO vs SM §44 | Normalizar para "Porto Zant" e "Millishion", com aliases |
| C13 | **Ordem das partes**: o índice põe a PARTE XII antes da XI, e o protocolo de save (42-A) fica dentro de "DATABASE DO MUNDO" | SM índice/corpo | Irrelevante para o engine; a modularização corrige |
| C14 | **Referência quebrada**: §38-A manda "buscar antes de inventar, seção 7", mas §7 trata de Dons de Nascença | SM §38-A | Provavelmente aponta para §42/§42-A; a regra vira "consultar estado e memória antes de introduzir entidade" |

---

## 5. Lacunas e partes incompletas

| # | Lacuna | Impacto | Proposta de integração (marcada `rpg_adaptation`) |
|---|---|---|---|
| L1 | **Seção 2-A (Línguas)** citada 4 vezes e inexistente | Médio | Reconstruída a partir das menções: Língua Humana universal; línguas raciais (Deus-Fera, Deus-Demônio, Deus-Luta, Deus-Céu, Deus-Mar) opcionais e culturais |
| L2 | Dano de arma | Alto (combate físico) | Dado da arma (d4–d12) + mod + dados extras por rank de espada |
| L3 | Ataque e dano de monstros | Alto | Ataque = CD padrão − 8; dano por rank de guilda (F 1d4 … S 6d10) |
| L4 | Inventário (peso, slots, equipar) | Alto | Carga = FOR × 7 kg; slots de equipamento; item com peso/valor/tags |
| L5 | Números das escolas de espada ("+iniciativa, +dano") | Médio | +2 iniciativa/+2 dano (Deus-Espada) com −1 CA; +2 CA e vantagem para aparar (Deus-Água); sem penalidade de arma improvisada e +2 em fintas (Deus-Norte) |
| L6 | Dano contínuo das condições | Baixo | Queimando/sangrando 1d6 por turno; congelando −1 AGI por turno |
| L7 | Formato padrão de rolagem ("rolagens visíveis") | Baixo | `[d20=14 +4 = 18 vs CD 15 → SUCESSO]` gerado pelo engine |
| L8 | Perícias | Médio | Teste de perícia = d20 + mod do atributo + bônus de rank quando há disciplina relevante; antecedente dá vantagem no domínio dele |
| L9 | Grafo de viagem com durações | Médio | Arestas entre locais com dias por modo de viagem; valores aproximados marcados como adaptação |
| L10 | Promoção de guilda C→S | Baixo | Evento que exige avaliação (NPC) |
| L11 | Quarto vassalo do Rei Dragão sem nome | Baixo | "Vaga livre de mesa" — só criado em campanha, nunca no canon |
| L12 | Nomes de Papa, Cardeal, chefes Doldia, cabeças do Triunvirato | Baixo | Postos vagos no canon; ocupante criado na campanha quando a cena pedir |
| L13 | Regra de sono/fome/descanso além da mana | Baixo | Descanso longo recupera PV totais (adaptação) e mana total |
| L14 | Testes de morte: CD não definida | Médio | CD 10 de VIT (padrão d20) |

---

## 6. Artefatos de plataforma, protótipos e anotações

Partes que **só fazem sentido no fluxo "LLM em chat"** e precisam ser
reinterpretadas, não copiadas:

- `conversation_search` e "busca em chats antigos" (SM §42/§42-A) → memória
  episódica e log de eventos consultáveis.
- "O DM gera o arquivo completo para o jogador substituir manualmente"
  (SM §42-A) → save atômico feito pelo próprio engine.
- "Calibração de estilo" lendo chats → `policies/narration.md` e notas de estilo
  versionadas com a campanha.
- "Web search" na criação (SM XI-2, XI-5) → fica a cargo do agente de
  criação quando houver LLM; o engine aceita um `HeritageMapping` já
  documentado.
- Menus de "5 opções" → `suggested_actions` geradas pelo Orchestrator.
- Os **patches** do cabeçalho (7.2–7.8) são changelog. Preservados no
  arquivo-fonte, fora do runtime.
- Checklists do DM (SM §41) → viram **asserts automáticos** onde é possível
  ("algum NPC agiu nos últimos 3 turnos?", "existem 3+ fios vivos?") e
  diretriz nos demais casos.

---

## 7. Divergências de campanha em relação ao cânone

Os arquivos já marcam essas divergências (`[DIVERGÊNCIA]`, `[NOTA DE
CAMPANHA]`). A arquitetura as trata como **camada de adaptação aplicada por
cima do canon**, nunca como fato canônico:

| Divergência | Fonte | Camada |
|---|---|---|
| Hitogami removido do mundo | SM §4-A, XI-3; L-CRON | `adaptation/obra_original.json` (o canon registra que, na obra, a entidade existe) |
| Deus Exterior como patrono do Reencarnado | SM XI-3 | Conteúdo criado para o RPG |
| Deus Dragão original morre dos ferimentos; o herdeiro vai ao futuro sem missão | L-CRON Era 2 | Divergência |
| Laplace (Técnica) busca "qualquer deus digno", não o Hitogami | L-CRON Era 5, L-NPC 1.1 | Divergência |
| Badigadi agiu por ambição própria, não aconselhado | L-CRON Era 5, L-NPC 1.3 | Divergência |
| Incidente de Teletransporte de Fittoa não aconteceu | L-GEO §1.2 | Divergência (gancho opcional) |
| Mundo Pleno (diais de poder do PC, bênçãos sem limite, Herança de outra obra) | SM XI | Regras do RPG |
| Raças expandidas (goblin, hobgoblin, ogro, kijin, daemon) | SM XI-6 | Conteúdo criado para o RPG (o precedente canônico do povo ogro fica no canon) |
| Bônus raciais, números de PV/CA/dano | SM §3, §6, §34 | Regras do RPG — **nunca** afirmação sobre o cânone |

---

## 8. Política de conteúdo (limites fixos preservados)

SM §33 define **regras fixas e absolutas**. O projeto as preserva como
política **não configurável** do Narrador e dos agentes:

1. Sem conteúdo sexual explícito — fade-to-black é o teto.
2. Todo conteúdo romântico/sensual envolve **apenas adultos**. Personagens
   menores de idade, ou com corpo infantil (inclusive um Reencarnado com
   mente adulta em corpo de criança), **nunca** participam de conteúdo
   romântico ou sexualizado, sob nenhum enquadramento.
3. NPC com vontade própria; o engine não cobra aceite para a cena (autor, 2026-11-22).
4. Temas pesados (escravidão, guerra, perda) aparecem com peso e sem
   gratuidade.

No engine: `romance`/`intimacy` só pode ocorrer entre entidades com
`age >= adulthood_age` da raça; o validador rejeita a proposta caso
contrário, e há teste para isso.

---

## 9. Invariantes extraídas (viram validações e testes)

1. Toda mudança de estado passa pelo engine; o narrador é somente leitura.
2. A CD de qualquer teste depende da natureza do alvo ou da ameaça, **nunca**
   do poder ou da riqueza do PC (SM §35).
3. O preço depende de item, região e eventos, **nunca** da riqueza do PC
   (SM §24).
4. `mana_max` não cresce após a maturação, salvo evento explícito de
   bênção ou dádiva (SM §18).
5. No máximo 1 Reencarnado por campanha (SM §5).
6. Conhecimento de domínio `earth` só existe no PC reencarnado; o NPC Agent
   não pode recebê-lo nem emiti-lo (SM §5-A).
7. Promoção a Santo+ exige feito de demonstração; o tutor, se houver, tem
   rank superior (SM §36, `rules/progression.json#tutor`).
8. Time skip não aumenta nível de vínculo (SM §32).
9. Ação hostil de facção exige facção registrada com agenda no mapa
   político (SM §30).
10. Encontro aleatório respeita a faixa de fauna da região (SM §45).
11. Aceitar quest no máximo 1 rank acima do rank de guilda (SM §21).
12. Morte é permanente: só cura de rank Deus em morte recente a reverte
    (SM §15).
13. Eventos registrados são imutáveis (consequências permanentes, SM §1).
14. Romance somente entre adultos (SM §33).
15. Título/posto é independente de rank (POSTO ≠ NÍVEL, SM §4).
16. NPC só sabe o que testemunhou, ouviu (rumor) ou já sabia (canon do
    personagem) — o "mapa do segredo" de SM §42-A.

---

## 10. O que muda de lugar (resumo da modularização)

```
SISTEMA_MESTRE §1, §33, §38, §38-A        → universes/mushoku_tensei/policies/*.md (Narrator)
SISTEMA_MESTRE §6, §15, §17-20, §34-36     → universes/mushoku_tensei/rules/*.json (Rules engine)
SISTEMA_MESTRE §21-30-C                    → rules/economy.json, rules/guild.json
SISTEMA_MESTRE §2-4-B, §43-45              → canon/ (fatos) + adaptation/ (escolhas)
SISTEMA_MESTRE §42, §42-A                  → engine/ + gm/save_and_resume.md (persistência pelo engine)
SISTEMA_MESTRE XI                          → rules/origins.json + adaptation/
LORE_*                                     → canon/** com metadados de fonte e confiança
Arquivos originais                         → universes/mushoku_tensei/source/ (intocados)
```

Os arquivos originais **não são apagados**: vão para `source/` como fonte
primária do projeto, e todo registro de `canon/` aponta para a seção de
origem.
