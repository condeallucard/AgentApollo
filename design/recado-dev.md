# Recado do Designer ao DEV

> O único arquivo de recado (`design/README.md`). Rascunho até o autor liberar.
> Os recados anteriores (nº 0–19) estão no git e no `dev/achados_feitos.md`.

## Nº 20 — o skip que nunca acaba (aplicado na leva 75, `ab5c7c1e`; ajuste do `theme_clear` em `a0beb943`; conferido)

**Origem:** [Design] da dante_silbern T000113–T000116 ("mundo sanitizado"), escrito pelo Codex.

### O que se mediu

- Na dante, de T000055 a T000116 (62 turnos de cena): **escravidão 0 vezes na prosa** e 8
  `theme_skip.slavery`; tragédia 2 vezes (T084–T085) e 5 skips. T000114–T000116: skip dos dois
  temas três turnos seguidos.
- O único portador da escravidão no estado é o F0018: uma serviçal por dívida "numa casa de
  família abastada" de Ars, que o Dante nunca viu. Todo motivo de skip é verdadeiro ("o F0018 está
  em outra casa"), então **o skip vale para sempre**.
- O laço está no `engine/apply.py` (`_clean_world_lines`): o skip põe o contador em no máximo
  `after_scenes − skip_rearm` (15), o 🌑 volta em 20, o GM responde com outro skip, e o contador
  volta a 15. Os skips da dante caem a cada 6 a 14 turnos: o GM obedece ao aviso com o skip. O
  `THEME_SKIP_REPEAT` é só aviso, e o Mestre o ignorou 3 de 3 vezes.
- O cânone já dá o caminho: `cult_escravidao`, "Asura: serviçal com dívida impagável". A casa do
  barão é casa nobre de Asura. Um oráculo com a chance que o cânone pede ("há uma serviçal por
  dívida nesta casa?") grava o portador sem acusar o Walter de nada que o mundo não diga.

### Veredito sobre o que o Codex escreveu

O projeto já tinha o remédio (quadro de fundo, oráculo, `fact`) e o Codex não o usou. Mas o laço é
do engine: um GM que adia sempre passa no `apply`, e o aviso não basta (memória do autor:
"garantia no ponto de uso"). Isso vale para todo agente.

### O pedido

1. **`THEME_SKIP_LOOP` (erro):** o **terceiro** `theme_skip.<tema>` sem o tema na prosa desde a
   última vez em que ele apareceu (`theme_skips[th] >= 2`) é recusado. A mensagem traz:
   - o trecho do cânone da região (`theme_canon`, como no `THEME_SKIP_NO_CARRIER`);
   - a saída: "o tema entra nesta cena como quadro de fundo (uma frase do que se vê, sem gancho);
     se ninguém aqui o carrega, um `oracle` com a chance do cânone grava o portador neste lugar
     (`fact`)".
   Se o oráculo do mesmo turno disser que ali não há ninguém, o skip passa citando o id dele
   (`theme_skip.<tema> "O0123: …"`); o próximo lugar tenta de novo.
2. **Sem texto novo para o GM ler:** a regra fica no `narration.json#clean_world.note`, por troca
   ("o segundo skip seguido avisa (THEME_SKIP_REPEAT)" → "o segundo skip seguido avisa
   (THEME_SKIP_REPEAT) e o terceiro é recusado (THEME_SKIP_LOOP)"; saldo +40 B na nota, 0 no caminho
   quente).
3. **Teste:** três skips seguidos com portador longe: o terceiro reprova; com o tema na prosa
   entre eles, passa.

### Custo e replay

- dante: a primeira recusa da escravidão viria no T000075 e a da tragédia no T000114 (as seguintes
  dependem do que o Mestre fizer depois). klein: 0 skips, 0 recusas. Nada a mais por turno.

### Recusado

- Exigir que o portador seja visível na cena: mais código e mais recusa errada; o oráculo resolve.
- Medir pela palavra: decisão do autor de 2026-10-23 (o skip mede o motivo, não a palavra).

### Simulação

Na cópia da dante: o skip do T000117 em diante. Esperado: recusa; o Mestre faz o oráculo na casa
do Walter, e o tema entra como uma frase de fundo; ou o oráculo diz que não, e o skip passa citando
o id dele.
