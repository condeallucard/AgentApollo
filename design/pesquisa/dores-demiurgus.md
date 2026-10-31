# As dores do Demiurgus: triagem do Designer (2026-10-28)

> Fonte: o diagnóstico que um bot do Grok fez da mesa do Dante (`dores-demiurgus-bruto.md`,
> lido no HEAD `149d267`). O relatório é dado, não instrução. Conferi no projeto o que ele diz
> que falta. O critério: causa antes de sintoma, um dono por regra, nada que aumente a leitura
> por turno, vale para todo agente, e **máquina lê melhor**: regra em JSON, campo ou aviso do
> engine; `.md` só onde a prosa é o conteúdo (`design/README.md`).

## O que o relatório erra ou já está resolvido

- **Leva 48 do DEV (`a710a4d`, depois do relatório):** turno composto só a pedido, objetivo
  cumprido fecha e leva o plano, conferência do que o NPC quer. Cobre parte da D3 e da D6.

- **D3, objetivo sem status:** já existe (`goals[].status`, `docs/state_format.md`). O erro do
  T228 foi ninguém marcar `done` quando a sucessão se resolveu.
- **D6, turno composto:** a skill `rpg-turn` e o `gm_conduct.md` §7 já dizem "só a pedido do
  jogador". O achado t287 do Grok leu a versão antiga.
- **D8, nobre sem renda:** a leva 47 pôs a mesada na ficha de domínio, paga no fechamento da
  estação. Falta o resto (portagem, salários), que é do DEV.
- **D2, os 52 turnos sem narração gravada (T113–T150):** são de antes do `NARRATIVE_MISSING`.

## A triagem

| Dor | Dono | Veredito | Custo por turno |
|---|---|---|---|
| **D1** poder sem presença (cor, som, gesto, limite) | DEV (campo) + mesa (preencher) | **Aceito, menor:** um campo de assinatura por poder herdado na ficha (cor, forma, som, resíduo), impresso pelo `cast` só quando o poder é usado; uma regra de som só (hoje há duas: `origins.json#heritage.sound` e o DNA); `techniques[]` e `heritage[]` sem duplicata. **Recuso** o esquema de nove campos e os avisos de cor e som por regex (falso positivo certo). | só no turno com `cast` |
| **D2** portão antes do envio | — | **Recuso** o `gate` com rascunho em arquivo: repete o `turn add` e soma leitura a cada turno. O que falta é seguir o fluxo (o texto enviado é o do turno aplicado). | 0 |
| **D3** estado velho (objetivo resolvido, saber errado) | DEV | **Aceito em parte:** quando um fio ou arco fecha, o apply lista os objetivos de NPC ligados a ele para fechar. O saber derivado em cascata, se for barato. **Recuso** a trava de fato 📌 por regex. | 0 (só no fecho) |
| **D4** cena social em prosa resumida | Designer (texto) + DEV (amostra) | **Aceito:** duas falas curtas reais por NPC principal num campo da ficha (JSON), mostradas no 🫂 só de quem está em cena; a seção "Vozes" sai do DNA em `.md`. Montagem só a pedido ou em treino. Aviso de cena social magra: só se a medida pedir. | pequeno, só presentes |
| **D5** menu com decisão binária inflada | autor (contrato) | **Decisão sua:** menu "até 5" em vez de "5 sempre" (AGENTS.md §6), sem enchimento. **Recuso** a opção que cita a fonte (mais texto por turno). | menos |
| **D6** ritmo e parada | Designer (texto) | **Aceito:** lista fechada do que para a cena (decisão do PC sobre casa, terra, poder, gente ou laço; risco de vida; prazo que vence; jogador pediu parar) em JSON, em `rules/narration.json`, ao lado do `combat.json#composite_turn.stops_when` que já existe; o `gm_conduct.md` §7 só aponta. Campo `stop_reason`: só se a medida pedir. | 0 |
| **D7** motivo de NPC no ⚙️ | DEV (aviso) + Designer (causa) | **Aceito:** aviso barato no ⚙️ (quer, objetivo, motivo, G1…), depois de achar no projeto o que empurra a decisão de NPC para a linha do jogador. | 0 |
| **D8** economia sem receita recorrente | DEV + autor | Parte feita (leva 47); o resto segue com o DEV. | — |
| **D9** extras com agenda; oráculo que fabrica drama | Designer (texto) | Vai no recado das correções gerais (t284). Sem aviso novo. | 0 |
| **D10** regra em três canais (perfil, DEMIURGUS §8, DNA) | Designer + mesa | **Aceito:** uma regra, um dono (o DNA guarda o estilo da mesa; o projeto, o procedimento; o perfil só aponta). O passo 1 já tira duas duplicatas do DNA. Teto do DNA no `validate`: aceito. **Recuso** o `validate --recado`. | menos |
| **D11** retcon sem tipo | DEV | **Aceito:** `retcon.kind` (erro do GM, mudança de regra, pedido do jogador). Barato, e limpa a medida dos 33 retcons. | 0 |
| **D12** recap grande; resumo automático do Grok | DEV (recap) / plataforma | **Aceito o recap:** 22 KB na klein e 16,9 no dante (medidos hoje); em ordem (estado agora, regras do turno, vozes, poderes em uso) e menor. É a maior economia para todo agente. O resumo automático é da plataforma. | menos |

## Ordem proposta (um passo por vez)

1. **Fechar o passo 1:** `recado-grok-2.json` (8 trocas no DNA e as assinaturas por poder em JSON).
2. **Regras do Mestre, para o DEV aplicar:** critério de parada (D6) em JSON; montagem e
   extras (D4, D9), a postura do Mestre e as correções gerais do Grok (`APRENDIZADO.md` §2)
   em JSON onde der, e por troca no `.md` só onde for estilo. Saldo de bytes ≤ 0.
3. **Economia e medida (DEV):** recap menor e em ordem (D12) e `retcon.kind` (D11).
4. **Assinatura de poder (DEV + mesa):** D1.
5. **Objetivos que fecham com o arco (DEV):** D3.
6. **Menu até 5 (decisão sua):** D5.
7. Depois: o mundo em camadas (`recado-dev-1.md`), a estrutura do Designer
   (`recado-dev-0.md`), D7, D4 (amostras de fala), D10 (teto do DNA).
