# Recado do Designer ao DEV — nº 3 (2026-10-31)

> **Liberado pelo autor em 2026-10-31** e enviado ao DEV. Responde aos [Design] de
> `origin/mestre-grokbot` `66074a3`, medidos no disco (dante até T000284, klein até T000226).
> As linhas citadas (l.NN) são do `dev/achados_grokbot.md` nesse commit. Quando aplicar, o DEV
> registra em `dev/achados_feitos.md` e apaga este arquivo. A resposta à mesa do Dante vai em
> `dev/recado-grok-pendente.md` (recado nº 4 do Designer, junto com o seu).

## 1. ☠️ Risco de morte no combate (l.24, t330)

- **Pedido do autor** (t330, repetido na auditoria de 31/10): "quem avisa que há chance de
  morte é o Mestre, no combate". Hoje nenhuma regra diz isso (`gm/combat.md`, policies,
  AGENTS.md). Ele escolheu no pop-up: **linha do engine + OOC**.
- **Por que no engine:** é garantia no ponto de uso; o Mestre não faz a conta. É o lance do
  MC do *Apocalypse World*: dizer as consequências possíveis e perguntar. O aviso informa, e a
  decisão continua sendo do jogador (AGENTS.md §13.6).
- **Quando dispara:**
  - (a) `attack` cujo alvo é o PC ou alguém do lado dele no `encounter`: depois do dano, se o
    PV que sobra ≤ o maior dano máximo de um inimigo que ainda age. Linha:
    `☠️ <alvo>: PV x; o golpe de <inimigo> chega a y (dano máx.); diga ao jogador no OOC antes da decisão`.
    Uma vez por alvo cada vez que ele cruza o limiar, não a cada ataque.
  - (b) abertura do encontro (`initiative`): inimigo que a escala não deixa o PC vencer sem
    dado (pleno ou desvantagem, SM §34). Linha: `☠️ luta pela escala plena: morte possível`.
  - Vários inimigos na mesma rodada somam? O como é seu; o mínimo é um golpe.
- **Onde mora o texto:** na própria linha. Nenhuma linha nova em `gm/combat.md` (saldo 0).
- **Ruído medido:** a dante teve 0 combates estruturados em 284 turnos (as lutas saem pela
  escala); a klein, 9 turnos de combate. A linha quase nunca dispara, e dispara quando
  importa (a Mila, os companheiros).
- **Teste:** reprova sem a linha; passa com; não dispara com o PV acima do dano máximo.

## 2. A parte de design dos [DEV] que você está fazendo

- **Aviso de sessão longa** (l.29; 50 turnos, decisão do autor). O texto diz o que fazer, pela
  causa medida: o `recap` lê só as 6 memórias abertas de maior importância e os primeiros 1500
  caracteres do último resumo de sessão (`engine/memory.py#recap`); a crônica ele não lê. Na
  dante, a M0006 (importância 9, prazo "pôr do sol do dia 2") aparece aberta em todo recap até o
  dia 56, e o resumo da S0005 para no T000105. Proposta:
  `⏳ N turnos na sessão S…: session review, feche as memórias vencidas (memory.resolve_persistent) e proponha /salvar ao jogador no OOC`.
  Só o jogador fecha a sessão (AGENTS.md §12). A crônica parada é do aviso de importance.
- **Importance omitida** (l.31): o aviso leva a escala no próprio texto ("1–10; 6+ entra na
  crônica", `gm/memory.md:19`) em vez de uma linha no `rpg-turn`. O aviso só custa quando
  dispara, e a linha no `rpg-turn` custaria em todo turno.
- **Recap diz de que turno é o menu** (l.26 c) e **`knows --about`** (l.37): de acordo. O lore
  de NPC não pede regra nova: é o "persistir antes de narrar" do AGENTS.md §4.

## 3. Barato, sem pressa: `turn new --option N` (l.26 b)

Copia para o `player_input` o texto exato da opção N de `scene.pending_menu` e recusa N fora do
menu. Não cura a causa: quem narra de memória não chama o engine, e a cura vai no perfil do bot
do Grok ("nenhuma cena sem turn new, turn add e apply nesta mesma resposta"; recado nº 4, 3a).
Mas tira a digitação à mão (todo "Opção N" da dante) e põe o
menu do disco na frente do Mestre. Prioridade baixa.

## 4. Não fazer (medido)

| Pedido | Por que não |
|---|---|
| Aviso de turno que avança ≥ 6 h (l.23, t348) | 22 casos nas duas mesas, quase todos a pedido ("ir dormir", "avançar", "composto"); acerta 1 (T000278). O `gm_conduct.md` §7 já para o composto em "cena de vínculo"; no T000278 o jogador mandou duas ações e a primeira era cena de vínculo. |
| Aviso de cena social sem fala (l.22) | 1 de 91 turnos sociais; o T000277 tinha 2 falas, e uma regra de densidade puniria a cena quieta. |
| Aviso de opção de menu repetida (l.36) | O autor decidiu fechar sem regra: as saídas da cena repetem enquanto ela dura. |
| `cast` avisar "sem assinatura" (l.20) | 0 `cast` da herança em 284 turnos; no `turn add`, o Fragmento sozinho dispararia 12 vezes. |
| Nota "tutor sem efeito retroativo" no `progression.json` (l.38) | O engine já garante (`training.<arte>.clock.hours_at`). |
