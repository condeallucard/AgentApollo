# Levantamento da leva 374 — a vida íntima do PC como munição de vilão sem causa

Achado: shaka_tenshinkage T000041 (desfeito no T000042 por /retcon), o Danzō fora de cena com o relatório da visita da
Hinata ao Shaka e o laço "se ela serve de alavanca". Regra do sistema, não do caso: vale para todo universo
(`universes/_base/rules/social.json#private_life`).

## Onde o sistema falhou
1. `engine/world.py#initiative_move`, lance `dramatica` com o PC: "pelo que ele quer" sem dizer o quê (a aresta `wants`).
2. `engine/apply_npc.py#_check_ties`: o `NPC_TIE_UNRECORDED` mandou gravar o laço do vilão com a íntima do PC.
3. Nada avisava a decisão fora de cena de hostil que puxa a vida íntima do PC; a regra só estava no perfil do autor
   (`causa_antes_de_drama`), que o turno não lembrou naquele ponto.

## Medida (7 mesas, os dois repositórios, ~1550 turnos)
Íntima do PC: romance (aresta de qualquer lado), o quer da escada, vínculo ≥ `cast_rotation.bond_at_least`.
Causa de antes do turno: laço do NPC com ela, a mesma facção, fio com os dois, evento com os dois. Só fora de cena.

| mesa | decisões de NPC hostil ou frio ao PC | citam íntima do PC | sem causa (o aviso) | acerto |
|---|---|---|---|---|
| don_asura (RPG, 299 turnos) | 61 | 11 (Cassandra, Gustav, Dirk → Vivienne, Rei) | 0 (casa Redbat, laço, evento; o Dirk em cena) | — |
| don_asura (Dev, 183) | 28 | 0 | 0 | — |
| klein_orleans (288) | 4 | 0 | 0 | — |
| dante_silbern, giraud_ashton, demo_roa | 0 | 0 | 0 | — |
| shaka_tenshinkage (43) | 1 | 1 (Danzō → Hinata) | 1 | sim (o achado) |
| **total** | **94** | **12** | **1** | **1 de 1, 0 falso** |

## Decisão do autor
2026-12-31, pop-up do Demiurgus: "Sim, como aviso (Recommended)". Recusa só se o aviso se provar certo em mais casos.
