# Leva 61 — o ⏳ checkpoint (recado nº 11 do Designer) numa cópia da dante

Cópia isolada da `dante_silbern` viva (depois do T000047, que o Codex aplicava durante a leva), engine da leva 61,
em `%TEMP%/rpg-playtest-leva61`. O cursor da cópia foi recuado para a aplicação do T000031: 13 turnos de jogo
depois dele (sem os meta T000033, T000036 e T000038; o T000030 foi descartado).

```
$ turn new dante_silbern --input 'Dante pede uma caneca a Lina'
🧭 Cabeçalho (abre a narração; o turn add o refaz com o tempo do turno): 📍 Taverna do Candeeiro · 🕰️ Dia 9 da primavera de K450, meia-noite
⏳ checkpoint: 13 turnos de jogo desde o último cursor da mesa (teto 12, config.checkpoint_turns): no próximo menu fora de luta, /salvar sem fechar a sessão e uma linha OOC sugerindo chat novo

$ retomar --mode jogo --campaign dante_silbern --next 'checkpoint de teste (o /salvar)'
- **Escrito em:** 2026-11-02 22:17 UTC

$ turn new dante_silbern --input 'Dante pede uma caneca a Lina'
🧭 Cabeçalho (abre a narração; o turn add o refaz com o tempo do turno): 📍 Taverna do Candeeiro · 🕰️ Dia 9 da primavera de K450, meia-noite
```

## O teto, medido no histórico da dante (sem os meta)

O recado pedia 15 e mediu contando os meta junto. Pela regra dele (meta não conta), o `turn new` mostraria:

| teto | 1º chat (cursor T000003) | 2º chat (cursor T000026; o autor reclamou no T000046) |
|---|---|---|
| 12 | T000018 e T000019 (o meta entre eles repete a conta), T000024 | T000044 |
| 13 | T000020, T000025 | T000045 |
| 15 | T000022 | nenhum |

O autor escolheu 12 (02/11). Na `klein_caelwyn`, 0 turnos depois do cursor: nenhum aviso.
