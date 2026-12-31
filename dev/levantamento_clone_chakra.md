# Levantamento da leva 375 — o chakra do clone que volta ao desfazer

Achado [DEV] shaka_tenshinkage T000025–T000043: o Kage Bunshin desfeito só na prosa (T000035) ficou na ficha até o retcon
do T000043, e a sobra do chakra (6987) não voltou. Regra do sistema: toda condição que guarda parte de um recurso
(`rules/combat.json#conditions.<id>.share`) devolve a sobra ao desfazer, e toda condição com `ends_on` avisa o desfazer
só narrado (CONDITION_NARRATED_END), em qualquer universo; o Naruto é o primeiro a declarar (`conditions.clones`).

## Fontes
| fonte | o que diz |
|---|---|
| projeto do autor, NSM NINJUTSU.md (Kage Bunshin, B) | divide o chakra igualmente; memória e experiência voltam ao desfazer |
| projeto do autor, CANONE.md CAN-06 | devolve o que viveu; a fadiga volta junto (nada sobre o chakra) |
| obra, Naruto cap. 433 p. 6-8 (Narutopedia, Shadow Clone Technique) | "the clone's experiences and remaining chakra are transferred back to the user"; de longe não é instantâneo |
| regra daqui antes | dispel: memória e treino; end: op remove à mão; nada do chakra |

## Medida (7 mesas, os dois repositórios)
| o que | casos | o detector |
|---|---|---|
| condição com parte de recurso | 1 (shaka, clones do T000025) | — |
| desfazer na ação ou na prosa (fora do menu) | 1 (shaka T000035) | 1 de 1, 0 falso em todas as mesas |
| a sobra que devia voltar | 6987 (T000035; o sono do T000041 encheu a reserva) | a conta: chakra_each × desfeitos, até o teto |

## Decisão do autor
2026-12-31, pop-up do Demiurgus: "Sim, os três (Recommended)": a regra do Naruto, a volta pelo apply e o aviso.
