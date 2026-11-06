# Recado do Designer ao DEV

> O único arquivo de recado (`design/README.md`). Rascunho até o autor liberar.
> Os recados anteriores (nº 0–26) estão no git (`git log -- design/`) e no `dev/achados_feitos.md`.

## Nº 27 — dom de obra com número: o Milagre, Hoffnung, O Progresso (2026-11-06)

> **Liberado pelo autor** (06/11, "Envie pro Dev"). Responde ao achado [DEV][Design] da dante (T000161). A regra é do
> sistema, e a dante é só o exemplo. O autor corrigiu o Designer três vezes nesta conversa, sempre pelo mesmo motivo: o
> Designer pôs limites que nem a obra nem a ficha têm. **Nenhum limite novo entra por prudência.** Os únicos limites
> são os que já estão na ficha aprovada (`gm/conferencia_bleach.md`, leva 56).

### Medido

- `npc_gerard.json#abilities.traits[o_milagre]` só tem `effect` em prosa, sem `mechanics`. O `attack` só lê chaves de
  `mechanics` (`heritage_strike`, `conjured_weapon`, `barrier_off_when`, atributo). No T000161, o Gerard levou 75 de
  dano, e o golpe seguinte dele veio igual: `1d20+18`, com dano `1d8+10` mais `11d8` de rei, mais `6d8` com sobra, 95 no total.
- **+FOR não serve.** +2 de FOR dá +1 no acerto e +1 no dano, cerca de 1,5% do golpe, e o jogador não sente. O
  crescimento tem de ir para os **dados de dano** (o vocabulário já existe: `damage_dice_fraction`) e para o acerto.
- **A causa geral:** uma técnica nova sem `mechanics` é recusada no apply (`TECHNIQUE_INCOMPLETE`, `engine/apply.py:502`).
  Um traço (dom) novo passa sem nada. Na dante, 15 de 22 traços não têm número, e 6 são passivos (Milagre, Progresso e
  4 do Dante). Na klein, 1 é passivo (`auge_eterno`). Hoffnung não está marcado como passivo, mas também é só prosa. A
  transposição do Bleach gravou os efeitos aprovados sem número, porque nada pedia o número.
- **A prosa já tinha furado o §13.1:** o Mestre narrou "os ombros sobem um palmo" sem nada aplicado. O Mestre não tinha o
  que aplicar, então a causa é a ficha, não a condução. Não pede regra de narração.

### A regra (o como é do DEV)

1. **O Milagre: cresce sem teto.** O dano que ele leva na luta (contado no encontro, não pelo PV atual) vira degraus.
   Cada degrau dá mais dados extras de dano e mais acerto. Sugestão para o Dev medir: um degrau a cada 25% do PV máximo,
   com +25% de dados extras e +1 no acerto por degrau. **Sem teto**, porque "quanto mais apanha, maior fica".
   - **O dano nunca o derruba.** Quando o dano levaria o PV a 0, o Milagre o refaz e o PV volta ao máximo. Os degraus
     continuam, porque o dano levado na luta continua contando.
   - **Só duas coisas o tiram da luta:** ser contido (congelado ou preso, nunca por dano) ou o Auswählen do Dante, a
     única fonte que o mata. O que perde (membro, carne) se refaz no clarão, e a ficha não ganha `injuries` por isso.
   - O crescimento acaba quando a luta acaba.
2. **Hoffnung: vale sempre que algo a toca.** Apara, bloqueio, golpe que acerta a espada, o golpe do Gerard aparado pela
   arma ou pelo escudo do outro, mão que a agarra, com qualquer resultado do dado. Quem toca leva o ferimento no próprio
   corpo, **maior** que a força do contato (o dano do golpe que a tocou). O fator acima de 1 é do Dev, e não há dado de
   resistência para isso. Limite da ficha: parada sem ser ferida, ou congelada por inteiro, ela se anula (o molde do
   `barrier_off_when` serve).
3. **O Progresso: permanente.** A fonte que já o feriu uma vez (técnica, arma, feitiço, pessoa) fere menos **sempre**,
   não só naquela luta, e a fonte fica gravada na ficha. Falta número também para a outra metade do traço: ele evolui
   até o nível do que o nervo toca e copia a técnica (o rank e a técnica entram na ficha, com `source`). Limite da ficha:
   os nervos cortados em camadas cortam o controle.
4. **Os limites dependem de conhecimento (autor, 06/11).** O congelamento do Hitsugaya, o corte em camadas do Mayuri e o
   Auswählen não existem em Mushoku Tensei. Quem age contra eles só mira um limite se o **sabe** (`knowledge`, AGENTS
   §13.4) e se tem o meio no rank (por exemplo, um gelo que congela a lâmina inteira). O mundo não produz a contramedida
   por acaso, e o GM não a oferece a um NPC que não a aprendeu. Garantia no ponto de uso: a operação que aplica um limite
   cita o fato que o NPC sabe; sem o fato, o engine recusa.
5. **A garantia que falta (geral).** Um traço novo com `passive: true`, ou com efeito de combate, só entra com
   `mechanics` do vocabulário ou com a confirmação explícita `narrative_only: true`, igual à técnica
   (`TECHNIQUE_INCOMPLETE`). Ela vale só para traço novo. Os existentes migram por OOC: os 6 passivos e Hoffnung na
   dante, e o `auge_eterno` na klein (um traço que não é de combate fica `narrative_only`).
6. **O rank não muda.** A escala usa o rank da ficha (`ranks.json#potency`): o crescimento sobe acerto e dano, não o
   degrau da escala. É a regra geral do projeto, e o autor não pediu exceção.

### O que o Designer pede na entrega

- Teste que reprova e depois passa, com o golem S do T000161: Gerard a 0 PV volta ao máximo com os degraus; Hoffnung
  fere quem a apara e quem ela toca; a fonte do Progresso fica gravada e fere menos na luta seguinte.
- A simulação jogada da rodada (`dev/playtest/leva92/transcript.md`, ou o nome que o Dev usar).
- O OOC para a dante: os números na ficha do Gerard e da Pernida, sem retcon do T000161 (o dano daquela rodada fica).

### Adendo (06/11, resposta do Dev, com o OK do autor)

- **Hoffnung (contestação A do Dev, aceita):** quem toca leva ⌈1,5 × o dano do próprio contato⌉. Quem ataca leva o
  próprio golpe; quem apara ou agarra leva o dano da própria arma, rolado como se atacasse. Vale com qualquer resultado
  do dado, em toda apara do Gerard e em toda apara contra ele. A leitura do Designer (1,5 × o golpe do Gerard) fazia
  aparar valer sempre menos que levar o golpe; a ficha diz "maior que o dano à lâmina" (cap. 668).
- **Traço novo (contestação B do Dev, aceita):** todo traço novo, sem detecção de "combate", entra com `mechanics` de
  uma lista fechada (`TRAIT_MECHANICS`) ou com `narrative_only: true`.
- **Limites:** o `sabe:K####` cita um fato sobre aquele limite, não um fato qualquer sobre o portador.
- **Decisão nova do autor, geral (Herança de outra obra, XI-5):** os poderes de outra obra são espirituais e de fora, e
  este mundo não tem tecnologia nem conhecimento para entendê-los ("o que vem de fora não pode ser entendido aqui. É uma
  vantagem"). Nenhum nativo deduz o mecanismo ou o limite (nem por check, nem pelo oráculo). O fato sobre um limite só se
  adquire vendo aquele limite funcionar ou ouvindo de quem sabe. Por acaso não conta: o limite só vale como alvo
  declarado de quem sabe, com o meio no rank.
