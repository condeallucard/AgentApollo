# Achados do Grok Bot, `dante_silverhawk` T000014–T000017 (2026-10-18)

Origem: `origin/mestre-grokbot:dev/achados_grokbot.md` (`72a6a2d`), 5 abertos e o feitiço de nome livre, fechado pelo
autor no próprio Grok. Registro de cada um em `dev/achados_feitos.md`.

## Conferido nos arquivos do Grok

- **T000014, casts:** `desintoxicacao avancado`, canto pleno, custo 40, `damage: "4d8"`, potência ×2,5; `cura avancado`,
  silenciosa, custo 20, `damage: "4d8"`. A diferença de custo não é o canto: o Dante tem o poder herdado "Dou a mim
  mesmo" em `cura` e nenhum em `desintoxicacao`, e o redutor (`coleta_mana_pura`, `heritage_cost_multiplier` 0,5) vale
  para a disciplina de um poder herdado (`origins.json#heritage.cost_reduction`; mantido por disciplina em `46a4921`,
  "como o Klein usa"). Com o PC overpower aceito pelo autor, fica.
- **T000014, tempo:** `time: {advance_minutes: 360, rest: true}`; o `recovery_due` exigia a ficha abaixo do máximo antes e
  depois do turno, e antes estava cheia (4000/4000).
- **T000014, fala:** "(1) … (2) … (3) … (4) Vai dormir" — quatro ações numeradas; oráculo e dois `cast` anexados antes do
  aviso de tamanho.

## Decisões

- Cura sem dano: dado da regra (SM §15 e `other_healing.desintoxicacao`, "mesma escada de gravidade"); sem pergunta.
- Recuperação marcada: o engine não ordena as ações de um turno composto; listar com a marca deixa a decisão com o GM,
  e o caso antigo (ferimento do fim do turno) continua coberto pela mesma marca.
- Turno grande: o autor escolheu "avisar antes, não depois" (pop-up de 2026-10-18), contra um `turn split` (rolagem,
  mana e selo presos ao id do turno) e contra deixar como está.
- Reflexões por append: `gm/memory.md` já mandava "registre uma reflexão"; o merge raso a apagava.
- Gancho de fio: o texto do gancho não liga a fato, então não há checagem automática honesta; o review lista os ganchos
  dos fios tocados, como já lista vínculo e fama ("só lista; o DM decide").
