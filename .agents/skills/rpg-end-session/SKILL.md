---
name: rpg-end-session
description: Salva e encerra a sessão do RPG (checkpoint, reflexões de NPC, resumo da sessão, cursor da campanha em campaigns/<c>/RETOMAR.md). Use em "/salvar", "/sair", "vou fechar", troca de chat, ⏳ checkpoint ou fim de jogo.
---

# Salvar / encerrar sessão

Protocolo completo: `gm/save_and_resume.md`.

## `/salvar`
```bash
python3 -m engine validate <c>
python3 -m engine narration <c> --last <turnos da sessão>   # medir a narração (gm/narration_review.md)
python3 -m engine retomar --mode jogo --campaign <c> --next "<onde parou>"   # cursor e a revisão do /sair, passo 2: resolva antes do commit
```
O git só guarda o que é commitado: feche com o commit **de campanha**:
```bash
git add -A campaigns/<c> && git commit -m "campanha <c>: até T<n>"
```

## `/sair`
1. Aplique ou descarte turnos `proposed`.
2. Reflexões de NPC com vínculo ou papel na sessão (`gm/memory.md`), e no
   mesmo turno a **revisão de vínculo e fama**: `python3 -m engine session
   review <c>` lista o NPC com cena e vínculo parado e o feito ou rumor do PC
   sem mudança de fama. Para cada um, decida: o vínculo sobe ±1, fica ou
   desce, com a linha em `history` (fica = change 0); o renome e a
   reputação da região mudam (com feito ali ou rumor que chegou) ou ficam.
   O engine só lista; o lado do PC nos vínculos é do jogador. 🎁 = feito
   sem recompensa: proponha-a no rank ou marque a data.
3. Escreva `campaigns/<c>/memory/sessions/S<n>.md` com as seções
   **Aconteceu**, **Mudou no mundo**, **Fios abertos**, **Onde parou**,
   **Próximos ganchos** — e a linha `📏 narração: auditoria N % · rubrica
   N/18 · corrigir: …` (`engine narration` + rubrica de
   `gm/narration_review.md` sobre 2–3 turnos).
4. Feche:
   ```bash
   python3 -m engine session close <c> --next "<próximo passo>"
   ```
   Isso grava o cursor desta mesa, `campaigns/<c>/RETOMAR.md`.
   Sem Python: marque `session.open: false` em `campaign.json` e escreva
   `campaigns/<c>/RETOMAR.md` à mão no mesmo formato.
5. Commit de campanha (o mesmo do `/salvar`).
6. Confirme ao jogador em uma linha onde a história parou.

Se a sessão de trabalho foi de DESENVOLVIMENTO:
`python3 -m engine retomar --mode dev --next "<próximo passo>"` (grava `dev/RETOMAR.md`).
