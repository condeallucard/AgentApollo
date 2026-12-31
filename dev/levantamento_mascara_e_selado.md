# Levantamento: a máscara do rascunho e o nome do selado no resumo (leva 382)

Achados do DEV shaka_tenshinkage:

- T000065-67: a máscara do Shaka subiu de C para B no rascunho, e o `attack --turn` rolou na C, tanto pelo
  `op set conditions[id=mascara].rank B` quanto pelo `remove` + `append`.
  - A regra que falhou: `checks._who` só via a máscara posta (`masked_in`) ou tirada (`unmasked_in`) no turno, nunca a trocada.
  - No par remove+append, somava a nova à lista e lia a primeira.
- T000068: o resumo "o Shaka deixou a raiva da Kurama vazar" virou saber do Sasuke, que não sabe da Kurama.

Mudança:

- `rules.staged_abilities` virou `rules.staged_sheet`: aplica pelo `ops.apply_op`, em ordem, os ops do turno no `abilities.*` e na
  máscara (`conditions[id=mascara]…`, o append e o remove dela).
  - `masked_in` e `unmasked_in` saem.
  - O check, o attack, o cast e a tropa leem o degrau do turno.
- Recusa nova SEALED_NAME_LEAK no apply (no molde do GIFT_VOICE_LEAK): o summary cita pelo nome ou apelido um personagem com a
  condição `selado`, e há presente que não sabe dele.
  - Sabem dele: o portador, o próprio selado e quem tem saber vigente ou do turno com ele no `about` ou o nome no texto.
  - Pede `public_summary`.

| caso | antes | depois |
|---|---|---|
| shaka cópia, máscara B gravada, `set rank A` no turno: check furtividade e attack | AGI 14 (B) | AGI 18 (A), no check e no attack |
| teste: máscara C, `set rank B` e `remove`+`append B`: check, attack e cast B | modificador 10 (C) | 14; CA 28; cast B passa |
| shaka cópia, "a raiva da Kurama" com o Sasuke ator | vira saber do Sasuke | SEALED_NAME_LEAK; com `--public`, campanha válida |
| eventos já gravados que citam um selado (shaka 7, don_asura 4) | — | 2 seriam recusados: E000072 (Sasuke, e o Kakashi, que sabe "da Raposa", não "Kurama") e E000033 (Hinata) |

O K0112 da Hinata ("a Kurama debochou de dentro dele") segue na mesa, para o /retcon dela se o jogador quiser. A mesa não foi tocada.

OK do autor: 2026-12-31, no pop-up, "Sim, os dois (Recomendado)".
