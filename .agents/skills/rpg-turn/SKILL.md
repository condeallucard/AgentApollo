---
name: rpg-turn
description: Executa um turno do RPG persistente para uma ação do jogador — interpretar, consultar, resolver com dados do engine, aplicar mudanças ao estado, registrar memória e só então narrar. Use para toda ação de personagem em modo JOGO.
---

# Turno

O passo a passo do turno (resumo no `AGENTS.md` §6; sem Python, a montagem
e as categorias: `gm/turn.md`). Papéis: `agents/gm_orchestrator.md`
coordena; `rules`, `npc`, `world` e `narrator` fazem as partes deles. No
primeiro turno da conversa, antes, a skill `rpg-resume`: menu em aberto se
serve igual, depois de um parágrafo de "anteriormente".

1. **Interpretar**: ator, alvo, método, objetivo. Comando de mesa (`/ficha`,
   `/skip`…) → `docs/player_guide.md`; consulta não gera turno. OOC
   (`/ooc`, `OOC:` ou inequívoco) → responda sem agir; correção muda só o
   que cita, via `fix` (sem caminho: `ooc`). Ambiguidade que muda a consequência → uma pergunta só; senão, a
   leitura menos presunçosa da intenção declarada. Relevante (`AGENTS.md` §6)?
   Ação de cor → turno mínimo: `relevant: false`, só cena e menu.
2. **Consultar** (só o necessário): `python3 -m engine status <c>`, as fichas
   envolvidas (`entities/characters/<id>.json`), `knows <c> <npc>`,
   `find <c> <nome|id|palavra>` (estado, fichas, regras de mesa, pesquisa de gm/ e DNA: antes de dizer que algo
   não existe), `rules <assunto|CÓDIGO|o ponteiro da recusa>`, `canon get <id>` se o cânone importa; o 📎 do
   `turn new` traz o cartão da mesa, que vence a obra.
3. **Registro**: `python3 -m engine turn new <c> --input "<texto>"|--option N --type <cat.sub>`.
4. **Resolver**:
   - há resistência de verdade? Se não, sucesso limpo, sem dado. Se há, o teste:
     `python3 -m engine check <c> --actor <id> --skill <perícia> [--domain <antecedente>] [--rank-of <disc>] --dc <spec> [--vs <alvo>] --turn T…`
     (perícia de `rules/checks.json#skills` dá o atributo; antecedente só por `--domain`; técnica com Estilo
     por `--tecnica`, quando a condição dela vale; ou `--attr` cru)
   - **quem resiste?** a CD se deriva, não se escolhe: ninguém → `--dc mundo:<rank>`; alguém → `--dc vs:<id|categoria>`
     (a passiva dele; extra = linha do SM §35; grupo = a maior); os dois fazendo o mesmo → `--disputa <caso> --vs <id>`.
     A CD mede quem resiste, não quem olha (`DC_WRONG_FORM`; `gm/dice.md`, "Quem resiste?")
   - régua 📏 do `turn new`: a prosa narra no piso dela (casual pelo atributo efetivo, a sério pelo rank da arte)
   - 📐 do `check`/`attack`: o sucesso entrega a faixa da folga (raspando, limpo, com sobra, escala), nem mais nem
     menos; feito casual (sem dado) narra pelas imagens ✨ da ficha, e a 🎨 dá escala, cor e som do poder herdado (`gm/dice.md`)
   - treino de semanas: `python3 -m engine train <c> --actor <id> --art <espada|disciplina> --weeks N --turn T… [--tutor <id>]`;
     o marco pendente vira o que o jogador escolher (+1 atributo, `reason: treino:<arte>`, ou técnica com
     `source: "treino:<arte>"`) e `inc training.<arte>.clock.pendentes -1` no mesmo turno
   - feitiço (`rules/magic.json#speaking`): o jogador diz forma, potência e velocidade (SM §14); leia o tamanho do
     efeito na escada (`ranks.json#impact_scale`, `#work_scale`; cura: `magic.json#healing_table`) e passe-o:
     `python3 -m engine cast <c> --caster <id> --discipline <d|a+b> --forma "…" --escala <rank> [--mana N] [--velocidade "…"] [--silent] [--chant …] [--verso "…"] --nome "…" --turn T…`
     (`--rank` se o jogador nomeia o feitiço do rank). O padrão é o canto pleno anunciado, mesmo para quem domina
     o silêncio; `--silent` só se o jogador pedir. O engine escolhe rank e sobrecarga,
     grava a mana e diz na 📐 o tamanho a narrar
   - dano/outros dados: `engine roll <expr> … --turn T…`
   - 2+ ranks acima do alvo: narrativo, sem dado (`engine scale` diz a escala sem rolar; chefe ou nomeado: em rodadas); o jogador pediu 3–5
     ações: **turno composto** (`gm_conduct.md` §7)
   - lacuna factual (fato do mundo; "fulano consegue?" é `check`), decidida pelo oráculo e não pelo mais dramático: `python3 -m engine oracle <c> --likelihood <…> --question "há…?" --why "…" --turn T…`;
     investigação = oráculo para "existe?" e `check` de quem procura para "acha?" (`gm/oracle.md`);
     mistério = fio com verdade e quadro, oráculo com `--thread --serves R<n>|Q<n>`, `intent.thread` na cena;
     2 cenas mortas → a próxima entrega a revelação por outro caminho, com custo (§3-A)
   - NPCs que perceberam: pedaço `npc` com `--uses` (skill `rpg-npc-act`); figurante sem ficha que decide com
     consequência (aceita, recusa, mente, cobra) ganha ficha no mesmo turno
   - mundo vivo: se o `recap` ou o `apply` acusarem o contador (`Mundo vivo`), um NPC age no turno
     seguinte (`--initiative`), presente ou de fora, pela `trajectory` dele; iniciativa é
     avançar o próprio plano, não necessariamente procurar o PC (`gm/time_and_world.md`)
5. **Montar** o registro: `python3 -m engine turn add <c>`, um pedaço por linha (gramática:
   `python3 -m engine turn add --help`; exemplo: `gm/turn.md`): `op`,
   `event` (com `--witnesses`), `npc`, `know`, `fact`, `rumor`, `schedule`, `thread`, `menu`, `set` (`intent.*`, `resolution`, `scene.*`,
   `memory.*`, `time.*`, `mentions`, `narrative --from <arquivo>`). Valor JSON grande vai por arquivo (`op … --from <arq>.json`).
   Feito público do PC, importância ≥ 6:
   `--extra '{"feat": true, "feat_rank": "B"}'`; eco do mundo: `"echo_of"` + `"echo_kind"`
   (`rules/social.json#victory_echo`); recompensa que muda a ficha: `"reward_of"` + `"reward"`
   (`rules/rewards.json`; 🎁 no `turn new` = devida). Compromisso marcado em cena ("depois do
   desjejum") é `schedule +0|+1 … --at <período> --actors <id> --agenda`. Dormiu num turno composto? `set time.rest full_sleep`
   e a recuperação de PV/mana no mesmo turno. A `narrative` é tudo o que o jogador vê, com 🎲/⚙️
   e o menu 3-5 + 1.
6. **Aplicar**: `python3 -m engine apply <c> T…`. Recusado → não aplica; dado fica no log, sem rerrolar.
   Leia os erros (📚 aponta a regra), corrija e reaplique, ou `turn discard <c> T…`; narre só o aplicado.
7. **Narrar** (`agents/narrator.md`, `policies/narration.md`): só o aplicado;
   o 🎯 (perfil do autor) e depois o 🎬 (DNA), o perfil vence;
   registro certo (vida · tensão · épico com decupagem); linhas 🎲 e ⚙️;
   consequência mecânica numa linha discreta; atributo 16+ aparece no
   cotidiano; feito NO rank da ficha; parar antes da decisão, fala ou
   sentimento do PC; menu 3-5 + 1 sem desmentir o gravado.
8. Pendências `▶` do tick que o `apply` listar: no turno seguinte ou num turno `world.tick` (skill `rpg-world-tick`).
