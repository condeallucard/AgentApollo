---
name: rpg-turn
description: Executa um turno do RPG persistente para uma ação do jogador — interpretar, consultar, resolver com dados do engine, aplicar mudanças ao estado, registrar memória e só então narrar. Use para toda ação de personagem em modo JOGO.
---

# Turno

Protocolo completo: `gm/turn.md`. Resumo operacional:

1. **Interpretar**: ator, alvo, método, objetivo; relevante? Comando de
   mesa ou fala fora do personagem não geram turno de ficção.
2. **Consultar**: `python3 -m engine status <c>`, fichas envolvidas,
   `knows <c> <npc>`, regras do assunto, `canon get <id>` se o cânone importa.
3. **Registro**: `python3 -m engine turn new <c> --input "<texto>" --type <categoria.sub>`.
4. **Resolver**:
   - teste: `python3 -m engine check <c> --actor <id> --skill <perícia> [--domain <antecedente>] [--rank-of <disc>] --dc <spec> [--vs <alvo>] --turn T…`
     (perícia de `rules/checks.json#skills` dá o atributo; antecedente só por `--domain`; técnica com Estilo
     por `--tecnica`, quando a condição dela vale; ou `--attr` cru)
   - **quem resiste?** a CD se deriva, não se escolhe: ninguém → `--dc mundo:<rank>`; alguém → `--dc vs:<id|categoria>`
     (a passiva dele; extra = linha do SM §35; grupo = a maior); os dois fazendo o mesmo → `--disputa <caso> --vs <id>`.
     A ameaça nunca mede quem olha (`DC_WRONG_FORM`; `gm/dice_and_oracle.md`, "Quem resiste?")
   - régua 📏 do `turn new`: a prosa narra no piso dela (casual pelo atributo efetivo, a sério pelo rank da arte)
   - 📐 do `check`/`attack`: o sucesso entrega a faixa da folga (raspando, limpo, com sobra, escala), nem mais nem
     menos; feito casual (sem dado) narra pelas imagens ✨ da ficha (`gm/dice_and_oracle.md`)
   - treino de semanas: `python3 -m engine train <c> --actor <id> --art <espada|disciplina> --weeks N --turn T…`;
     marco pendente vira +1 atributo (reason `treino:<arte>`) ou técnica com `source: "treino:<arte>"`, e
     `inc training.<arte>.clock.pendentes -1` no mesmo turno
   - feitiço (falar a magia, `rules/magic.json#speaking`): o jogador diz forma, potência e velocidade (SM §14).
     Leia o tamanho do efeito na escada (`ranks.json#impact_scale`, `#work_scale`; cura: `magic.json#healing_table`)
     e passe-o como `--escala`; o engine escolhe rank e sobrecarga:
     `python3 -m engine cast <c> --caster <id> --discipline <d|a+b> --forma "…" --escala <rank> [--mana N] [--velocidade "…"] [--silent] [--chant …] --turn T…`
     (`--rank` no lugar de `--escala` quando o jogador nomeia o feitiço do rank). O padrão é encantado e anunciado
     (quem domina em silêncio faz o canto pleno, 1 rodada); `--silent` só se o jogador pedir. Mista (`agua+vento`):
     o `cast --turn` rola o CON CD 15 sozinho. Grava o gasto de mana; a linha 📐 diz o tamanho a narrar
   - dano/outros dados: `python3 -m engine roll <expr> --campaign <c> --turn T…`
   - 2+ ranks acima do alvo: narrativo, sem dado (`engine scale` diz a escala sem rolar; a tentativa
     com ficha, `check --vs`, também sai sem dado); PC muito
     acima das tarefas: **turno composto** (3–5 ações, para em decisão real)
   - lacuna factual (fato do mundo, nunca "fulano consegue?"): `python3 -m engine oracle <c> --likelihood <…> --question "há…?" --why "…" --turn T…`;
     investigação = oráculo para "existe?" e `check` de quem procura para "acha?" (`gm/dice_and_oracle.md`);
     mistério = fio com verdade e quadro, oráculo com `--thread --serves R<n>|Q<n>`, `intent.thread` na cena;
     2 cenas mortas → a próxima entrega a revelação por outro caminho, com custo (§3-A)
   - NPCs que perceberam: decisões com `uses_knowledge`/`perceived` (skill `rpg-npc-act`)
   - mundo vivo: se o `recap` ou o `apply` acusarem o contador (`Mundo vivo`), um NPC age no turno
     seguinte (`"initiative": true`), presente ou de fora, pela `trajectory` dele; iniciativa é
     avançar o próprio plano, não necessariamente procurar o PC (`gm/time_and_world.md`)
5. **Preencher** o registro: `intent`, `resolution`, `state_changes` (com
   `by`), `npc_decisions`, `knowledge_changes`, `facts`, `rumors`,
   `events` (com `witnesses`; feito público do PC com importância ≥ 6 leva
   `"feat": true` e `"feat_rank"`, e o que o mundo der ou oferecer depois em
   reação leva `"echo_of"` + `"echo_kind"`, `rules/social.json#victory_echo`;
   a recompensa do feito, que muda a ficha, leva `"reward_of"` + `"reward"`,
   `rules/rewards.json`; 🎁 no `turn new` = recompensa devida),
   `memory`, `time` (dormiu num turno composto? `"rest": "full_sleep"`
   e a recuperação de PV/mana no mesmo turno), `scene`, `menu`,
   `mentions`, `narrative` (escrita a partir da resolução; o texto inteiro
   que o jogador vê, com 🎲/⚙️ e o menu 5 + 1).
6. **Aplicar**: `python3 -m engine apply <c> T…`. Recusado → nada gravado;
   corrija e aplique de novo, ou `turn discard`. Sem Python: checklist de
   `gm/state_changes.md` e `applied: manual`.
7. **Narrar** (`agents/narrator.md`, `policies/narration.md`): só o aplicado;
   registro certo (vida · tensão · épico com decupagem); linhas 🎲 e ⚙️;
   atributo 16+ aparece no cotidiano; feito NO rank da ficha; parar antes da
   decisão do PC; menu 5 + "6. Outra ação (descreva)".
8. Trate as pendências `▶` do tick, se houver (skill `rpg-world-tick`).

Nunca: dado de cabeça; CD ou preço pelo poder/riqueza do PC; NPC usando o
que não sabe; narrar o que não foi aplicado.
