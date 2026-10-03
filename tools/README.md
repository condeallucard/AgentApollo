# tools/ — utilitários sem Python

- `roll` — dados em shell POSIX (`/dev/urandom`, amostragem por rejeição).
  Uso: `tools/roll 1d20+3`, `tools/roll 3d6`, `tools/roll d20 adv`.
  É o **fallback** quando não há Python: o padrão é
  `python3 -m engine check|roll`, que lê a ficha e grava um log
  verificável. Uma rolagem feita aqui entra no turno com
  `"source": "tools/roll"` e o engine a marca como não verificável.

Sem shell nenhum, use o pool pré-rolado da campanha
(`campaigns/<id>/dice/pool.txt` + `dice/cursor.json`), conforme
`gm/dice_and_oracle.md`.
