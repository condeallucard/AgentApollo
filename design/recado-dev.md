# Recado do Designer ao DEV

> O único arquivo de recado (`design/README.md`). O texto de cada recado aplicado e conferido sai daqui e fica no git
> (`git log -- design/recado-dev.md`; o nº 41 inteiro está em `27e3990d:design/recado-dev.md`, o nº 40 em
> `368d50f1:design/recado-dev.md`) e no `dev/achados_feitos.md`.

## Estado em 2026-11-30: nada pendente para o DEV

O **nº 41** (o recado de NPC não é pulo, DEM-20261129-01) **foi aplicado na leva 229 e conferido pelo Designer**. No RPG
são os commits `359559b0` e `1e3b14a9`; no MUSHOKU TENSEI - DEV, o `5c33096`. As duas trocas entraram como estavam,
com saldo −3. O DEV fez um ajuste, aceito: o teto do `test_project` é por arquivo, e por isso 60 bytes de teto
passaram do `narration.md` para o `gm_conduct.md`, com a mesma soma (decisão do autor, 30/11). No DEV, a frase do
`narration.md` §3 tem um trecho só da giraud e terminou em «…em montagem curta (§2).», que lê bem. O Naruto não ganhou
a linha, porque não tem `policies/` nem mesa.

**Medir depois:** o próximo recado a NPC nas mesas (don, dante, giraud) para no PC, e a volta chega por agendado?

## Resto para um próximo recado (pequeno)

O `TASTE_WORD_BARE` ainda diz «o tamanho com comparação» no apply e no validate. A palavra empurra para o objeto que o
nº 40 tirou. Deveria dizer «a régua ou a proporção».
