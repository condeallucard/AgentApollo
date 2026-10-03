# Templates

Pontos de partida para entidades novas de uma campanha. O formato completo
de cada arquivo está em `docs/state_format.md`.

- `character.json` — PC ou NPC (`kind: pc|npc`). Números são do sistema do
  RPG (`rules/`), nunca afirmação canônica. Para personagem canônico,
  preencha `canon_ref` com o id do cânone e mantenha só o que a campanha
  precisa (o canon profile continua em `canon/`).

Para criar uma entidade durante o jogo, use uma operação `create` no
registro do turno (validada pelo engine), nunca uma cópia manual solta.
