# Simulação jogada da leva 49 (cópia da dante_silverhawk do `origin/mestre-grokbot` em `6b72e3d`)

Cópia isolada com o engine novo (`driver.sandbox`); o workspace real não foi tocado.

## 1. Recuperação com mana emprestada (achado T000269–T000271)

`time advance dante_silverhawk --days 1 --kind time.rest`, com o Dante em 3960/4000 e 40 reservados (8 dons × 5):

- engine antigo: `▶ pendente: Recuperação em 1 dia(s): pc_dante mana 3960/4000 — aplicar pelo repouso do período …`
- engine novo: nenhuma linha de Recuperação (o teto dele é 4000 − 40).

## 2. Tutor no relógio (t298)

`turn new … --input "Treino a Mila na espada a manhã inteira, eu corrijo a guarda dela" --type training.art` → T000281.

```
$ engine train dante_silverhawk --actor npc_mila --art espada --weeks 1 --turn T000281 --tutor npc_par
❌ [REF] tutor inexistente: npc_par
$ engine train dante_silverhawk --actor npc_mila --art espada --weeks 1 --turn T000281 --tutor pc_dante
🎲 treino espada: 1d20 = 13 [13], cada semana +7 vs CD 10 → 20
🏋️ Mila treina espada por 1 semana(s) → progresso 20, marcos 1 (+0), pendentes 0
⚙️ AGI 17 → +3 · espada=avancado → +4 · folga ×2 (tutor) (ficha npc_mila; rules/progression.json#training_clock)
$ engine train dante_silverhawk --actor pc_dante --art espada --weeks 1 --turn T000281
🎲 treino espada: 1d20 = 3 [3], cada semana +15 vs CD 10 → 18
🏋️ Dante Silverhawk treina espada por 1 semana(s) → progresso 0, marcos 2 (+1), pendentes 1
⚙️ AGI 25 → +7 · espada=rei → +8 · folga ×2 (crescimento_acelerado) · folga ×1,5 (reencarnado_alma) · folga ×2 (tutor, autodidata) …
```

A Mila (folga 10) ganha 20 com o Dante de tutor; o Dante, sozinho, sai ×6 (folga 8 → 48; 162 + 48 fecha o 2º marco em 200).
Na rodada, o ⚙️ dele dizia "(tutor)" sem tutor: o rótulo passou a dizer "(tutor, autodidata)".
`turn add` com a narração (as duas linhas 🎲 no ponto da cena) e `apply T000281` → `✅ aplicado`: o apply refez as duas
contas pelo dado e pelo tutor do registro, sem `TRAINING_CLOCK`.

## 3. Curva medida (mediana de 4000 rodadas, semanas do relógio até cada marco)

| | Mila +7 | Dante +15 |
|---|---|---|
| sozinho (antes) | 7 / 27 / 60 | 4 / 13 / 29 |
| com tutor (×2) | 4 / 14 / 30 | 2 / 7 / 15 |
