#!/bin/sh
# Simulação jogada da leva 115 numa cópia da dante (no worktree; a cópia é apagada no fim)
W="$1"; SRC="$2"
cd "$W" || exit 1
rm -rf campaigns/dante_copia
cp -r "$SRC/campaigns/dante_silbern" campaigns/dante_copia
python3 -m engine turn new dante_copia --input "pago e vou ao escriba" --type social.negotiation >/dev/null && echo "turn new ok"
echo "--- 1) o lote do T000215, com a chave errada:"
python3 -m engine turn add dante_copia <<'FIM'
event trade "Dante paga Berta na casa da balança" --witnesses npc_aden --importance 5
set events[0].public "Um moço de branco paga a viúva"
FIM
echo "--- 2) pelo --extra:"
python3 -m engine turn add dante_copia <<'FIM'
event trade "Dante paga Berta na casa da balança" --witnesses npc_aden --importance 5 --extra '{"public": "Um moço de branco paga a viúva"}'
FIM
echo "--- 3) o certo:"
python3 -m engine turn add dante_copia <<'FIM'
event trade "Dante paga Berta na casa da balança" --witnesses npc_aden --importance 5
set events[0].public_summary "Um moço de branco paga a viúva"
FIM
echo "--- 4) fato com source (o hábito da klein):"
python3 -m engine turn add dante_copia <<'FIM'
fact "a casa da rua dos Tanoeiros é do Dante" --about pc_dante
set facts[0].source npc_berta_viuva
FIM
rm -rf campaigns/dante_copia
