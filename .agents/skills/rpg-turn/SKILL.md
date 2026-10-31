---
name: rpg-turn
description: Executa um turno do RPG persistente para uma ação do jogador — interpretar, consultar, resolver com dados do engine, aplicar mudanças ao estado, registrar memória e só então narrar. Use para toda ação de personagem em modo JOGO.
---

# Turno

Protocolo completo: `gm/turn.md`. Resumo operacional:

1. **Interpretar**: ator, alvo, método, objetivo; relevante? Comando de
   mesa ou fala fora do personagem não geram turno de ficção.
2. **Consultar**: `python3 -m engine status <c>`, fichas envolvidas,
   `knows <c> <npc>`, `find <c> <nome>`, `rules <assunto>`, `canon get <id>` se o cânone importa.
3. **Registro**: `python3 -m engine turn new <c> --input "<texto>"|--option N --type <cat.sub>`.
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
   - treino de semanas: `python3 -m engine train <c> --actor <id> --art <espada|disciplina> --weeks N --turn T… [--tutor <id>]`;
     o marco pendente vira o que o jogador escolher (+1 atributo, `reason: treino:<arte>`, ou técnica com
     `source: "treino:<arte>"`) e `inc training.<arte>.clock.pendentes -1` no mesmo turno
   - feitiço (`rules/magic.json#speaking`): o jogador diz forma, potência e velocidade (SM §14); leia o tamanho do
     efeito na escada (`ranks.json#impact_scale`, `#work_scale`; cura: `magic.json#healing_table`) e passe-o:
     `python3 -m engine cast <c> --caster <id> --discipline <d|a+b> --forma "…" --escala <rank> [--mana N] [--velocidade "…"] [--silent] [--chant …] --turn T…`
     (`--rank` se o jogador nomeia o feitiço do rank). O padrão é encantado e anunciado, mesmo para quem domina
     o silêncio (canto pleno, 1 rodada); `--silent` só se o jogador pedir. O engine escolhe rank e sobrecarga,
     grava a mana e diz na 📐 o tamanho a narrar
   - dano/outros dados: `engine roll <expr> … --turn T…`
   - 2+ ranks acima do alvo: narrativo, sem dado (`engine scale` diz a escala sem rolar); o jogador pediu 3–5
     ações: **turno composto** (`gm_conduct.md` §7)
   - lacuna factual (fato do mundo, nunca "fulano consegue?"): `python3 -m engine oracle <c> --likelihood <…> --question "há…?" --why "…" --turn T…`;
     investigação = oráculo para "existe?" e `check` de quem procura para "acha?" (`gm/dice_and_oracle.md`);
     mistério = fio com verdade e quadro, oráculo com `--thread --serves R<n>|Q<n>`, `intent.thread` na cena;
     2 cenas mortas → a próxima entrega a revelação por outro caminho, com custo (§3-A)
   - NPCs que perceberam: pedaço `npc` com `--uses` (skill `rpg-npc-act`)
   - mundo vivo: se o `recap` ou o `apply` acusarem o contador (`Mundo vivo`), um NPC age no turno
     seguinte (`--initiative`), presente ou de fora, pela `trajectory` dele; iniciativa é
     avançar o próprio plano, não necessariamente procurar o PC (`gm/time_and_world.md`)
5. **Montar** o registro: `python3 -m engine turn add <c>`, um pedaço por linha (`gm/turn.md` §4): `op`,
   `event` (com `--witnesses`), `npc`, `know`, `fact`, `rumor`, `schedule`, `thread`, `menu`, `set` (`intent.*`, `resolution`, `scene.*`,
   `memory.*`, `time.*`, `mentions`, `narrative --from <arquivo>`). Feito público do PC, importância ≥ 6:
   `--extra '{"feat": true, "feat_rank": "B"}'`; eco do mundo: `"echo_of"` + `"echo_kind"`
   (`rules/social.json#victory_echo`); recompensa que muda a ficha: `"reward_of"` + `"reward"`
   (`rules/rewards.json`; 🎁 no `turn new` = devida). Compromisso marcado em cena ("depois do
   desjejum") é `schedule +0|+1 … --at <período> --actors <id> --agenda`. Dormiu num turno composto? `set time.rest full_sleep`
   e a recuperação de PV/mana no mesmo turno. A `narrative` é o texto inteiro que o jogador vê, com 🎲/⚙️
   e o menu 5 + 1.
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
