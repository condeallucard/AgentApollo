# Ordem delegada (Demiurgus, engine geral)

Leva do princípio de ritmo do Solo Leveling (`dev/demiurgus/solo_leveling/`, autor 29/11), que vale para todo
universo: `turn add ordem` debita, agenda a entrega e grava o contrato num turno; a entrega chega no fluxo,
sem cena nem skip. Mecanismo em `engine/turns.py` (`_order`) e `engine/world.py` (`_fire_scheduled`, `_deliver`);
números em `universes/_base/rules/economy.json#orders`. O nível `instant` só o universo que o liga (inerte no MT).
Registro: `dev/achados_feitos.md`, leva 214.
