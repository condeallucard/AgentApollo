# Sessão zero e criação de personagem — passo a passo

> Fonte: SM §5, §5-A, §6, §7, §8, XI-1, XI-2, XI-4, XI-5, XI-5-A
> (números e listas em `universes/mushoku_tensei/rules/origins.json`).
> A criação anda **um passo por mensagem** (autor, 2026-11-01, sobre o
> SM XI-2), cada passo com a proposta pronta, que **erra para cima** (M5).
> Toda escolha nova vira pergunta com a recomendação do GM primeiro;
> pergunta solta, sem proposta, é o erro M8.

## 1. Campanha

```bash
python3 -m engine new <id> --preset mundo_pleno_v7 --pc pc_<nome> --title "<título>"
```

O MUNDO não tem diais (SM XI-1): política, economia, distância e tom rodam
sempre em profundidade total. Só o **personagem** tem diais.

## 2. O fluxo (SM XI-2)

1. **O jogador declara o conceito em 1 mensagem** (livre: "quero um
   reencarnado com poderes de [obra/estilo], personalidade X, que vai
   construir Y"). Se ele ainda não disse nada, abra com **uma** mensagem
   convidando o conceito, com o que ele PODE dizer em
   `origins.json#mundo_pleno_dials` e `content.md` §2.
2. **Pesquisa**: se houver Herança de outra obra (XI-5), personagem
   existente (XI-5-A) ou patrono inspirado em figura existente (XI-3), o
   GM pesquisa a obra-fonte ANTES de propor (habilidades, custos, limites,
   estágios, filosofia, voz). Sem acesso à web, use o que o jogador disser
   e marque o que é suposição.
3. **O GM propõe O BUILD COMPLETO, passo a passo** (ordem em
   `origins.json#character_creation_steps.rule`):
   - origem e início (nascimento · adolescência · vida adulta);
   - **antecedente** da vida anterior, se Reencarnado (SM §5-A item 7):
     profissão/treino, perfil **especialista** ou **generalista**, domínios
     de vantagem em 1 linha, como viveu e como morreu;
   - raça e região (idiomas, cultura, como o mundo o trata) e contexto
     social (família, classe, ofício dos pais, SM §8) e o ofício
     social (`profile.social_category`);
   - atributos (point buy 27 ou array 15/14/13/12/10/8 + bônus racial) —
     ou o patamar que o dial de poder pede (até "já overpower"; piso em
     `origins.json#mundo_pleno_dials.starting_power_floor`); PV e CA
     **saem** deles (no MT, PV = 10 + 2×mod(VIT efetiva) + 2×marcos físicos; outro universo diz a sua em `rules/attributes.json#derived`; CA =
     10 + mod(AGI efetiva) + escola + armadura) — overpower se escreve com
     atributos, marcos, Touki e bênçãos com `mechanics`, nunca com número
     solto (o engine confere);
   - caminho (mago · espadachim com escola · híbrido · não-combatente) e
     ranks iniciais; capacidade de mana (Fator Laplace do Reencarnado:
     mínimo Enorme 500 ao chegar à vida adulta);
   - **Herança mapeada por disciplina** (XI-5), com estágio inicial;
   - **Dádiva Suprema recomendada** com 1 linha de porquê + alternativas em
     1 linha cada; bênçãos sugeridas (XI-4) — sem limite de slots;
   - dons e maldições de nascença (SM §7), se o conceito pedir (maldição na
     criação = +2 atributo ou um dom menor);
   - **contornos** dos poderes conceituais, já com a leitura generosa
     (os únicos pontos que PRECISAM de acordo);
   - **desejo** (`profile.desire`: `social.json#pc_desire`, `#npc_temperament.pc_likes`);
   - **como o PC luta**, nas palavras do jogador (arma ou mãos nuas, como
     apara, o que fica sempre ligado), em `profile.combat_style`: a régua
     do turno o repete e o menu não o contraria;
   - **perfil do patrono esboçado** (se houver): nome, domínio,
     personalidade, motivo de ter escolhido esta alma, três diais
     (`gm/patron.md`);
   - **descrição física concreta** do PC (SM §6: obrigatória);
   - motivação e arrependimento (o que quer; o que se recusa a repetir);
   - **posição no mundo**: fama e domínio (`origins.json#starting_position`).
4. **O jogador ajusta por cima.** O que não comentar está aceito.
5. O GM decide sozinho só a **ficha** que sai das decisões (números pelas
   fórmulas, contornos, retrato no molde dito). Lore, mecânica, limite,
   elenco e lugar novos são perguntas, com a recomendação dele.
   **Passado com fato referenciável** — missões já feitas, quem sabe de um
   segredo, dívidas, inimigos — só entra na criação se o jogador
   declarou ou viu na proposta; senão vira gancho em aberto.

**Regra de ouro:** na proposta, o GM erra para CIMA. Propor contido e
esperar o jogador reclamar é o anti-padrão que este fluxo existe para matar.

**Personagem de obra real** (SM XI-5-A): a primeira pergunta é o
caminho — 1) Herança de alma, 2) Recriação nativa (a essência, nascida
aqui), 3) Híbrido (nativo + bênção que emula um traço). Depois, a
proposta explica a equivalência mecânica. No caminho 1 a alma **é** a
do personagem, com outro nome e outro corpo: o antecedente é a vida dele
(`previous_life` e domínios), e `config.background.soul = {name, work,
voice, kind: "alma"}` põe a voz dele em todo turno (régua 🎭;
`rules/origins.json#existing_character_paths.soul_echo`). Alma própria com
a personalidade de um personagem (outra vida anterior) declara `kind:
"inspirada"`. Diga na proposta, com essas palavras, qual das duas é.

## 3. O pacote do Reencarnado (SM §5-A) — deliberadamente forte

Máximo **1 por campanha** (o engine confere). Começa no nascimento por
padrão. Vantagens: mente adulta (treino infantil rende em dobro) · Fator
Laplace (mana explosiva na infância) · conjuração silenciosa nativa · duplo
caminho (principal Avançado + secundária Intermediário na vida adulta) ·
conhecimento de outro mundo (exclusivo, irreplicável; nenhum NPC cita
conceito da Terra) · visão de jogo · **antecedente obrigatório**. Custos:
a bagagem cobra aparições; zero conhecimento nativo no início; atenção rara
do Deus Dragão se o poder crescer muito. O ecchi da fase infantil é comédia
sobre ELE — nunca sexualização de crianças (`policies/content.md`).

O **antecedente é lente permanente**: o GM o traz à narração sem ser pedido
(o ex-agente repara na saída de serviço da taberna). Antecedente esquecido
por arcos é violação igual a patrono mudo.

## 4. Bênçãos de origem (SM XI-4)

Sem limite de slots — o conceito manda. Tiers: Menor (conveniência forte) ·
Maior (vantagem definidora) · Dádiva Suprema (quebra deliberada de uma regra
do mundo, uma ou mais por PC). O d6 de sorte da alma é **opção**, nunca teto.
**Regra do slot:** para Reencarnados, dádiva que é só capacidade de mana é
redundante com o Fator Laplace e não ocupa Suprema.
**Uso obrigatório** (`policies/gm_conduct.md` §8): registre cada bênção em
`abilities.traits` com `last_relevant_turn`; a passiva leva `"passive": true`
(a do catálogo já vem marcada). Bênção fraca demais é renegociada para cima
na hora.

## 5. A criação em etapas (registra tudo antes de narrar)

Três turnos `creation.*` (`intent.actor: null`), cada um montado pelo `turn add`
(`gm/turn.md`, montagem), uma ficha por lote (`op create <id> --from <id>.json`), até
32 KB (`TURN_LARGE`) e aplicado: a sessão zero pode parar entre eles.

1. **`creation.setup`**: o PC (template `universes/<u>/templates/character.json`;
   descrição física obrigatória; `abilities.silent_casting` do treino precoce,
   `traits`, `heritage` se XI-5); o campo **`config`** com o BLOCO DE CONFIG
   (SM §42: `origin`, `background` `{previous_life, profile, domains}` —
   obrigatório para Reencarnado —, `starting_power`, `travel`, `patron`
   completo ou `null`, `supreme_gifts`, `blessings`, `heritage`, `pace`,
   `difficulty`, `content.themes`); o **patrono** (`kind: npc`,
   `location: loc_mundo_seis_faces`, números no molde da `npc_apeiron`,
   com `relationships/` e `agent_state/`). Herança já em `inicial`: o feito
   que a abriu entra como evento com `happened` (a data narrada) e reason
   `marco:medio:<feito>`; com testemunha, grava `world/fame.json`.
2. **`creation.npc`**: família, tutor, rival, conhecimento e agent states;
   quem contou sem ficha é `via: "fora:<quem>"`; vínculo de antes, só o
   declarado (`rules/social.json#romance`).
3. **`creation.world`**: locais (`fauna_band`; `size` + `population` acima do
   piso do SM §24-A), facções com **soberania** (SM §29), 3–5 fios de naturezas
   diferentes (verdade do mistério: `truth.source: "@f<n>"`), mapa político em camadas,
   quests (recompensa na faixa, SM §24), memória persistente; `scene`, `menu`
   e `narrative` com a descrição concreta do PC.

`python3 -m engine apply <c> <turno>` em cada uma; `validate` no fim.
Depois, preencha `memory/narration_dna.md` (SM §42-A) e narre a abertura.
