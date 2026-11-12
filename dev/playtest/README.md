# Playtest de desenvolvimento

Para estressar o engine jogando, sem tocar o estado real (AGENTS.md §2, §16):
`driver.py` cria uma **cópia isolada** em `/tmp/rpg-playtest-<nome>` e roda o
CLI do engine lá (`RPG_ROOT`). Ele recusa rodar se `RPG_ROOT` não estiver
definido ou apontar para o repositório.

Ciclo: jogar um fluxo (com personagem high-end, nomes de `canon get
cult_nomes`) → caso que deveria passar e caso que deveria ser recusado
(`attempt`) → falha vira entrada em `dev/achados.md` → correção com teste que
reprova e teste que passa → suíte inteira → commit. Para medir a narração,
escreva narrações reais e rode `E("narration", camp)` + a rubrica de
`gm/narration_review.md`.

Depois de mudar engine ou regras no repo: `refresh_engine()`.

As rodadas, simulações e medições das levas antigas saíram da árvore (12/11, projeto enxuto): estão na tag
`arquivo/playtest` (`git show arquivo/playtest:dev/playtest/<arquivo>`). Medição nova de uma leva sai da árvore no fim
dela (`dev/fluxo-da-leva.md` §11).
