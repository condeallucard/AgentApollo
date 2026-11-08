# Leva 116: o corpo sob a roupa e a exposição com flag (recado nº 36, dante T000218)

`simulacao.py` copia a dante ao vivo (e a klein, só para a medida) para `campaigns/*_copia` no worktree, joga e apaga
as cópias. A saída está em `simulacao.txt`. Rodado em 2026-11-08 com a dante no T000220.

1. **Medida.** Dante: 19 adultas do `portrait.applies_to` de sexo `f` (o `attracted_to` do Dante), 18 cobradas pelo
   `BODY_MISSING` (17 sem `body`; a Hilda, com `body` sem aréola). A Frida já passa, porque o T000219 gravou um `body`
   completo. Klein: 21 adultas e 0 cobradas, porque o Klein não tem `profile.desire`.
2. **Replay do T000218.** A prosa aplicada, inteira:
   - sem flag, `EXPOSURE_UNFLAGGED` ("aréolas, mamilos");
   - com `exposicao` + `exposed [npc_frida]` e a ficha de antes do T000219, `BODY_UNDESCRIBED`;
   - com o `body`, as travas novas passam;
   - medida: a prosa usou 27 das 50 palavras do `body` (54%). O piso da `exposicao` é 3; a `nudez` pediria 25.
   - O `PATRON_STINGY` que aparece nas três voltas vem do estado da cópia (o Aden sem bênção há 10 turnos no T000221 da cópia), não do
     T000218 nem desta leva.
3. **A Berta sem `body` entra em cena.** O `turn add`, o `apply` e o `validate` avisam `BODY_MISSING`. No turno
   seguinte, o Mestre grava o corpo sob a roupa, e o aviso cala; o `build` segue vestido.
4. **A cena da chuva.** Sem a flag, `EXPOSURE_UNFLAGGED`; com `exposicao`, passa. A prosa mostra a camisa molhada e a
   parte que aparece, tirada da ficha (14 das 50 palavras do `body`), sem catálogo. Auditoria da narração: 100%.
