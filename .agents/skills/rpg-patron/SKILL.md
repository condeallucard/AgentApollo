---
name: rpg-patron
description: Conduz o Deus Exterior (patrono do Reencarnado) em cena — aparições conforme o dial de presença, bênçãos pedidas, contrapartida, milagres e o custo que eles cobram. Use quando o jogador orar, chamar ou falar com o patrono, quando o recap avisar PATRON_SILENT ou PATRON_STINGY, ou em marcos e quase-morte do PC.
---

# Patrono em cena

Protocolo: `gm/patron.md` (SM XI-3). Dados: `campaign.json#config.patron`.

1. **Leia o perfil**: `python3 -m engine recap <c>` (linha 🌌) e
   `python3 -m engine knows <c> <patron_id>`. A personalidade governa tudo.
2. **Presença** é vinculante (tabela de `gm/patron.md`): nem mudo, nem
   onipresente. A **forma** é a régua 🌌 do `turn new`:
   `presente` tem corpo e lugar na cena e responde de onde está, nunca só
   voz na cabeça (isso é `ativo`); fala por gatilho e não fecha a cena.
3. **Bênção pedida** = cena de vínculo: pequena com naturalidade; grande →
   conceder, negociar (investidor: a agenda dele, em cena) ou "ainda não"
   com razão verdadeira. **Nunca** vira side quest obrigatória.
   **De graça (`graca_livre`), ele oferece sem pedido**, quando quiser, uma
   bênção pequena passageira (evento com `blessing` e ele em `actors`; o
   mínimo em `gm/patron.md`); melhora de poder no marco de arco e em sonho.
   Ele vê tudo o que tem mana à vista dele, nunca mente e não finge
   ignorância (`gm/patron.md`, "O que ele sabe").
4. **Turno**: `intent.type: social.patron`; `npc_decisions` do patrono;
   `mentions` com o id dele (registra a aparição); bênção grande ou de
   marco → `append abilities.traits` do PC com `last_relevant_turn`; milagre do
   investidor → registre o custo no estado dele.
5. **Dádiva viva**: vale a régua 🧠 (`gm/patron.md`).
6. Aplique (`engine apply`) e só então narre.
