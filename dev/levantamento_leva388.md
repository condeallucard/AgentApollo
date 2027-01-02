# Levantamento da leva 388 (Demiurgus, 2027-01-02)

Achados [DEV] da shaka_tenshinkage T000090, T000091 e T000098 (dev/achados.md da branch da mesa). Medido nas mesas das
duas árvores: as do RPG e as da branch claude/confident-clarke-u4jtt0 do DEV (dante, demo, don, giraud, klein, shaka).

## 1. «💰 a → b» na prosa (T000090)

| mesa | turno | prosa | o turno grava | resultado |
|---|---|---|---|---|
| dante_silbern | T000093 | 10.424 → 11.915 | +801 −19 (11.206) | POOL_NARRATED (erro do Mestre) |
| dante_silbern | T000141–T000154 (6 turnos) | o par de cada um | um inc cada; o T000152 por arquivo (Dante −20.000, Rolf e Frida +10.000) | passa |
| don_asura | T000183, T000184 | 2.400.000 → 2.912.000 → 3.912.000 | +512.000, +1.000.000 | passa |
| shaka_tenshinkage | T000081 | 52.000 → 51.640 | −360 | passa |
| shaka_tenshinkage | T000090 | 70.772 → 100.772 | +30.000 e o skip_block +221.668 (322.440) | POOL_NARRATED (erro do Mestre) |

12 turnos com o par, 2 divergentes, os dois erros e nenhum falso positivo. A regra é a do PV (leva 386), por arquivo e com os inc
em qualquer ordem. O pagamento do tick conta como um inc do PC. A prosa que conta o dinheiro do PC chega ao que ele tem
no fim do turno.

## 2. Intenção de matar sem o teste de quem está em cena (T000098)

| mesa | turnos com `check --intencao` | quem ficou sem o teste, 2+ níveis abaixo |
|---|---|---|
| shaka_tenshinkage | 1 (T000098, Zabuza A) | npc_sakura (C, 2 abaixo) |
| as outras cinco | 0 | — |

O KI_UNROLLED é aviso (o autor, 2027-01-02: 'Aviso (Recommended)'), porque o engine não sabe quem é aliado de quem emite
nem quem está fora do alcance. A régua da leva 370 (gap 2, far_gap 3) não muda: o `ki_gap` é a mesma conta, tirada do
`killing_intent_gate`.

## 3. `told` por `fora:` com `--event` (T000091)

| mesa | itens | com o PC no about | evento com public_summary | recusados agora |
|---|---|---|---|---|
| don_asura | 1 | 0 | 0 | 0 |
| giraud_ashton | 4 | 1 (K0162) | 0 | 1 (K0162) |
| shaka_tenshinkage | 5 | 3 (K0441, K0038, K0039) | 2 (K0038, K0039) | 1 (K0441) |

10 itens, 2 que agora pedem o elo (`know … --elo <id>`) ou um fato público. Decisão do autor, 2027-01-02: 'Recusa, pede
o elo (Recommended)'. Os itens já aplicados não mudam.

## 4. Iniciativa fora de cena do selado (T000098)

| mesa | selado | dentro de | lance antes | lance agora |
|---|---|---|---|---|
| shaka_tenshinkage | npc_kurama | pc_shaka | 'situação dramática com Uchiha Sasuke' | por_dentro (fala com o portador, pressiona o selo) ou nada |
| don_asura (DEV) | npc_veldora | pc_don | o sorteio comum | por_dentro ou nada |
