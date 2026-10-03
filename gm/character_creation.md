# Sessão zero e criação de personagem

> Fonte: SM §8, §5-A, XI-1, XI-2 (`universes/mushoku_tensei/rules/origins.json`).
> Estilo: **Criação Express** — o GM propõe o build completo em UMA
> mensagem, erra para cima, no máximo 3–4 perguntas reais.

## 1. Campanha

```bash
python3 -m engine new <id> --preset mundo_pleno_v7 --pc pc_<nome> --title "<título>"
```

## 2. Sessão zero (uma mensagem do jogador → uma proposta do GM)

Pergunte em bloco único (o jogador responde o que quiser; o resto o GM
decide com a leitura generosa):
- conceito livre (quem é, o que quer construir);
- origem: nativo · reencarnado com Deus Exterior · reencarnado sem patrono
  · herança de outra obra;
- ponto de partida: nascimento · adolescência · vida adulta;
- poder inicial e deslocamento (diais do Mundo Pleno);
- exposição a temas pesados (escravidão, violência, tragédia) —
  os limites fixos de conteúdo não são negociáveis.

## 3. Proposta de build (uma mensagem)

Origem e início · antecedente (se reencarnado: profissão, perfil,
domínios) · raça e região · família e classe · atributos (point buy 27 ou
array + bônus racial) · caminho e ranks iniciais · mana · bênçãos/dádivas
(com contornos e leitura generosa) · patrono (se houver: nome, domínio,
personalidade, três diais) · descrição física concreta · motivação e
arrependimento. O que o jogador não comentar está aceito.

## 4. Primeiro turno (registra tudo antes de narrar)

`turn new … --type creation.setup` com:
- `create` do PC (`entities/characters/<pc>.json`, template em
  `universes/<u>/templates/character.json`) — **descrição física
  obrigatória**;
- campo `config` do turno com os diais escolhidos (origem, antecedente,
  poder, deslocamento, patrono, bênçãos, temas): o engine os mescla em
  `campaign.json#config`. Só é aceito em turnos `creation.*` ou
  `meta.config` (mudança de dial pedida pelo jogador no meio da campanha);
- NPCs iniciais (família, tutor, rival), locais criados, 3–5 fios de
  naturezas diferentes, mapa político da região se houver política, quests
  locais, conhecimento inicial (o que o PC e os NPCs sabem), agent state
  dos NPCs (objetivos e próxima iniciativa), memória persistente
  (motivação, arrependimento);
- `scene` + `menu` da primeira cena; `narrative` com a descrição do PC.

`python3 -m engine apply <c> T000001` e narre a abertura.

## Regras que o engine confere

Máximo de 1 reencarnado por campanha · conhecimento da Terra só no
reencarnado · descrição física obrigatória · ranks e raças válidos ·
romance só entre adultos · mana máxima travada após a maturação (exceto
traço registrado, ex.: `manancial_sem_fundo`).
