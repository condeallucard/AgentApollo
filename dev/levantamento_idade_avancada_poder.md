# Levantamento: a idade avançada levou junto o poder do DB3 (leva 383)

Achado do DEV shaka_tenshinkage T000070 (etiquetado [DESIGN]; é do Demiurgus: física do universo, não condução).

## A regra que falhou

- `rules/origins.json#mundo_pleno_dials.canon_age_labels.avancada` diz "a idade do DB3 + 2 … com o corpo adulto do
  Shippuden". Fala de idade, corpo e conteúdo; não diz de que era sai o poder.
  - A fonte do dial (o autor, 2026-12-27) também só fala de idade: "se for menor de 18 simplesmente não tem intimidade".
- Ao criar a ficha canônica, o `turn new` mostra 🪞 (retrato), 🎂 (idade) e 🎭 (pessoa), mas nada sobre o piso de
  atributos da era. O Mestre leu "Shippuden" como poder e copiou o DB3 inteiro.
- O projeto do autor já responde (camada 1, `source/world/PERSONAGENS-DATABOOK.md` ①): "a ficha do NPC na campanha NÃO
  fica abaixo da última fotografia anterior à era dela". E ②: "o que fica acima do piso segue sendo decisão do jogador".
- A decisão de 2026-12-26 (leva 331, `world.era_rise`) vai no mesmo sentido: os canônicos "sobem aos poucos até a era".
- Vale para todo universo com `eras[].piso_atributos` (hoje só o Naruto; o SL e o MT não têm eras com piso).

## Os perfis canônicos (ano 0 da obra, piso ×4 do databook)

| canônico | piso da era na data | piso do DB3 (ano 3) | ficha da mesa | disciplinas da ficha |
|---|---|---|---|---|
| Sasuke | DB2, recuado ao ano 0: INT 10 · FOR 12 · AGI 14 · VIT 12 · ESP 6 | INT 14 · FOR 14 · AGI 18 · VIT 14 · ESP 16 | = DB3 nos cinco | katon A, ninjutsu A, raiton B, genjutsu B |
| Sakura | DB1: INT 14 · FOR 4 · AGI 4 · VIT 4 · ESP 12 | INT 16 · FOR 12 · AGI 12 · VIT 10 · ESP 14 | DB3 em 4 de 5 (VIT 12) | iryō B (na obra, só depois da Tsunade) |
| Hinata | DB1: INT 10 · FOR 4 · AGI 8 · VIT 6 · ESP 4 | INT 14 · FOR 6 · AGI 10 · VIT 8 · ESP 10 | DB3 em 3 de 5, ESP 12 | sensoriamento A |
| Kakashi (adulto) | DB2 recuado: INT 20 · FOR 14 · AGI 18 · VIT 12 · ESP 16 | igual | era, +2 em VIT e ESP | — |
| Orochimaru | sem piso antes do DB3 | INT 20 · FOR 14 · AGI 18 · VIT 14 · ESP 20 (LENDA) | — | — |

- Os três jovens com a idade avançada (`table_age` 18) estão no DB3. Os adultos (Kakashi, Hiruzen) estão na era.
  São 3 de 3 do mesmo jeito: é sistêmico, não deslize de uma ficha.
- Na escada da máscara (`rules/checks.json#mask.ladder`), "genin" é C (atributo 10, domínio C). Isso bate com o piso da
  era (AGI 4–14) e fica dois degraus abaixo do Sasuke com DB3 (AGI 18, A = "o jōnin").
- Na Floresta da Morte, o Orochimaru (piso DB3, AGI 18, LENDA) contra o Sasuke da mesa (AGI 18, A) fica a 1 rank
  (estruturado). Com o Sasuke da era (AGI 14), a distância é a da obra na Parte I.

## Proposta

Física (pop-up): a idade avançada muda só a idade e o corpo. O poder segue a era da data, como o projeto já diz em ①.

Mudanças, se o autor aprovar:

- `origins.json`: o label e o `canon_age_rule.avancada` dizem `power: "era"`. O poder é o piso da fotografia da data
  (`world.era_floor` e `era_of`), nunca o do databook da idade.
- `turn new` (genérico, `canon_look_lines`): a ficha canônica criada mostra 📊 com o piso da era na data, a fonte (DB e
  ano) e o lembrete de que a idade da mesa não traz o poder. O que fica acima do piso é do jogador (②).
- Aviso novo `CANON_ERA_AHEAD` no `validate`, genérico: um atributo da ficha canônica (não o PC, sem `canon_era: false`)
  chega ao piso de uma era futura que fica acima do piso da data.
  - Medido na shaka: 3 disparos (Sasuke, Sakura, Hinata), os 3 certos, nenhum no Kakashi, no Hiruzen, no Iruka nem nos sem
    era.
  - Fica como aviso: a amostra é pequena (fluxo §4).
- A mesa: as três fichas voltam ao piso da era por `/retcon` ou `fix` com a mesa parada. As disciplinas também, porque o
  databook as informa mas não converte. Isso fica para o autor e o jogador.

Se o autor escolher "sim, o DB3 inteiro": a escada da máscara precisa de um "genin desta mesa" ≈ A, o `era_rise` fica mudo
para a geração jovem até o ano 3, e a distância para o Orochimaru encolhe para 1 rank. Antes de oferecer isso, é preciso
medir de novo a escada e o `threat_dc` das missões D/C.

OK do autor: 2026-12-31, no pop-up, "Não: poder da era (Recomendado)". A mesa: "Fica para o /retcon (Recomendado)".
