# Achados do Grok Bot (Demiurgo) — GM e auditor fora do Claude Code

> Diário de atritos do lado do GM quando o AgentApolo roda no Grok Bot.
> Constrói em cima de `dev/achados.md` (abertos), `dev/achados_feitos.md`
> (resolvidos) e `dev/playtest/rodada3/` (piloto j3, parado no T07 de 30):
> achado já registrado lá não se repete aqui, só se cita.
> Formato: data · campanha/turno · problema · sugestão (com arquivo).
> Branch: `mestre-grokbot`. Nada aqui é correção aplicada; o autor decide.

## Resolvidos

- 2026-10-17 · `RETOMAR.md` global → resolvido no main (eb29a0a): um cursor por mesa em `campaigns/<id>/RETOMAR.md`.
- 2026-10-17 · sessão zero → resolvidos no main (e45b6e1); decisões e o que ficou de fora em
  `docs/research/grokbot_sessao0.md`:
  - lacunas 1–21 (âncora `heranca` num traço, `mana_absorb` com teto de um descanso leve por dia, dom
    emprestado com `stats.mana.reserved`, piso por dial, `bonus_touki_pv` removido, filhos sem Herança,
    teleporte com contorno, maldição escolhida pode desligar a barreira, vínculo declarado até 4, `canon search`);
  - criação passo a passo (o pedido do jogador libera, em blocos de 2–3 decisões);
  - nome repetido entre campanhas (fechado sem código: as campanhas são mundos separados);
  - críticas a–e: (a) fica para medir (caminho quente real ≈ 41 KB; 176 KB é o total), (b) montador de turno
    na branch `montador-de-turno`, (c) fechado sem código (§16 tem 1,3 KB), (d) pool fica como último recurso,
    (e) teste `test_each_rule_has_one_source`.

## Abertos

- 2026-10-17 · sessão zero (revisão do build) · **13 lacunas novas** (22–34 em `dev/grokbot_sessao0_notas.md`).
  As principais: escola criada fora do catálogo não tem mecânica nenhuma (CA, iniciativa, dano, aparar), e
  nenhum documento diz como criar uma; técnica não pode ter bônus de dano, só escola; `attack` não confere
  inventário (qualquer arma declarada funciona); aparar exige rank de espada; o dial `presente` proíbe
  "só voz na cabeça", mas o jogador quer telepatia; bênção não tem campo de estágio; bônus de CA de
  vários traços somam sem teto. **Suspeita de número:** o golpe pela Blut Arterie sai como 1d8 + 11d8 + 7
  (rank Rei de Terra somado ao dano da arma), um patamar que pode quebrar o combate. Conferir em
  `engine attack` com `heritage_strike` antes do primeiro combate.
  **Decisão do autor (2026-10-18) sobre a 33:** visão não soma. O `ac_max` (bônus de ver o golpe vindo)
  vale o maior entre traços (Olho da Previsão, Visão Parcial do Futuro, Vislumbre); o `ac` comum (escola,
  armadura, outros traços) continua somando, como no 5e para bônus do mesmo tipo. Falta implementar.
  **Decisão do jogador (2026-10-18) sobre a 29 (patrono `presente`):** o Aden é visível só para o PC; aparece a
  outra pessoa apenas quando o jogador pedir. Sugestão: campo `visible_to` no perfil do patrono (padrão: só o PC).
- 2026-10-18 · dante_silverhawk T000001 · **Turno de criação com 106 KB.** O `creation.setup` escrito à mão
  ficou com ~106 KB (a média da `klein_caelwyn` é 10,9 KB). É o caso mais forte para o montador de turno
  (branch `montador-de-turno`) e para um teto de tamanho com aviso. Lacunas da criação (C1–C4 e 1–12)
  em `dev/grokbot_sessao0_notas.md`, seção "Criação da campanha". As principais: o piso do dial overpower
  obrigou a subir Água e Desintoxicação para Santo (diferente da proposta aprovada); não há campo de
  visibilidade do patrono; o combate não lê "dormindo" para desligar a barreira pela maldição; estágios
  I–III de bênçãos e dádivas não são conferidos; `intent.actor` diverge entre o `turn new` e a skill.
- 2026-10-18 · dante_silverhawk T000001 · **Turno aplicado pode ser sobrescrito em silêncio.** Por erro de
  orquestração do lado do Grok Bot, dois agentes montaram a criação ao mesmo tempo; o segundo sobrescreveu
  `turns/T000001.json` já aplicado. O `apply` recusou (status aplicado), então o estado ficou certo, mas o
  registro do turno passou a divergir dele e precisou ser reconstruído (campo `reconstructed`; perdeu-se
  `consulted`, `intent`, `resolution` originais e algumas `npc_decisions`). Sugestões: hash do turno aplicado
  conferido pelo `validate`, ou arquivo somente leitura após o `apply`; e uma trava (`.lock`) por campanha
  em `engine new` e `turn new`. Suspeitos: `engine/apply.py`, `engine/validate.py`.
