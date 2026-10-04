# Dados e oráculo

> "Você não rola, você invoca." O número que o modelo "escolhe" já sabe a
> cena que ele quer (narutorpg). Dado vem de fora do modelo, sempre.

## Fontes (em ordem)

1. **Engine** — `python3 -m engine check|roll|oracle`. RNG do sistema; log
   verificável em `dice/log.jsonl`; `--turn T…` anexa ao registro.
2. **Shell** — `tools/roll 1d20+3` (`source: "tools/roll"`, não
   verificável: o engine avisa).
3. **Pool** — sem shell: leia a linha `next` de `dice/cursor.json` em
   `dice/pool.txt`, use o valor do dado pedido, avance o cursor
   (`source: "pool#0042"`; para `3d6` consomem-se 3 linhas a partir da
   indicada). O engine confere os valores contra o pool.

Nunca "role de cabeça", nunca re-role porque não gostou, nunca ajuste um
resultado impresso. Ferramenta fora do ar e sem pool → peça o número ao
jogador (`source: "player"`).

## Teste (check)

```bash
python3 -m engine check <c> --actor pc_rudi --attr CON --rank-of agua --dc threat:C --turn T000012
```

- **Atributo e rank vêm da ficha.** `--rank-of` = disciplina (`agua`,
  `fogo`…) ou `espada`. Touki soma em FOR/AGI/VIT automaticamente.
- **CD de tabela:** `threat:<F..S>[:boss]` · `social:<comum|profissional|elite_mortal|santo_mente_treinada|rei_entidade_menor|divino>[:N]`
  · `ac:<id>` · `passive:<id>:<ATR>`. Número solto (`--dc 15`) aparece
  marcado "⚠️ À MÃO".
- **Resolução por escala:** `--vs <id>` (e `--vs-rank` se o alvo não tem
  ficha com rank). 2+ ranks acima → sucesso automático, sem dado; 1 acima
  → vantagem; abaixo → desvantagem.
- `--adv` / `--dis` para vantagem/desvantagem de situação (antecedente do
  reencarnado, guia de monstros, terreno).
- `--bonus N` para modificador situacional (aparece marcado).

**Mostre ao jogador as duas linhas:**
```
🎲 CON 1d20+6 = [14]+6 = 20 vs CD 15 → SUCESSO (margem +5)
⚙️ CON 15 → mod +2 (ficha pc_rudi) · rank agua=avancado → +4 · CD 15 = ameaça C padrão (rules/checks.json#threat_dc)
```

## Graus de sucesso (`rules/checks.json#degrees`)

margem ≥ +10 → **crítico** · ≥ 0 → **sucesso** · < 0 → **falha** ·
≤ −10 → **falha crítica**; 20 natural sobe um grau, 1 natural desce um.

## Quando NÃO rolar

- Não há resistência real nem custo relevante: sucesso limpo.
- Resolução por escala (2+ ranks acima).
- Tarefa de faixa de atributo inferior (SM §6).
- "A cena é importante" não é motivo para rolar nem para subir a CD.

## Oráculo (lacunas do estado)

Quando a resposta a uma pergunta factual **não está nos arquivos** ("tem
guarda na porta dos fundos?", "o moleiro ainda está vivo?"):

1. Fixe a probabilidade **antes**, pelo que o mundo torna plausível:
   `certo` 90 · `provavel` 70 · `incerto` 50 · `improvavel` 30 ·
   `quase_impossivel` 10.
2. `python3 -m engine oracle <c> --likelihood provavel --question "…" --turn T…`
   (d100 ≤ chance = SIM; extremos = excepcional).
3. A resposta vira **fato** (`facts`, `by: oracle`) e passa a valer para
   sempre. O engine faz isso sozinho quando há `--turn`.

Nunca use o oráculo para decidir o que um NPC **quer** (isso é o papel NPC,
com o conhecimento e os objetivos dele), nem para escalar contra o PC
(Justiça Absoluta).
