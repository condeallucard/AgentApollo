# Recado do Designer ao DEV

> O único arquivo de recado (`design/README.md`). Rascunho até o autor liberar.
> Os recados anteriores (nº 0–23) estão no git (`git log -- design/`) e no `dev/achados_feitos.md`.

## Nº 24 — só o grupo tem saldo (2026-11-06)

> **Rascunho.** A regra foi escolhida pelo autor (pop-up de 06/11, "Só o grupo tem saldo"). **Não enviar ao DEV**
> sem avisar o autor antes: o chat do DEV não está aberto (autor, 06/11).

### Medido

- **dante (153 turnos):** 26 créditos em saldo de NPC e **0 gastos**. Em 4 pagamentos do PC (T097, T141, T143 e T144)
  quem recebeu não foi creditado, então o saldo da Mara (500) e o da Celine (300) já estão errados. O Gerard e a Pernida
  têm 13.633 cada, cerca de 45 meses de vida simples (a diária simples é de 10 cobres). O Rolf e a Frida têm 10.000 cada,
  o soldo de 16 meses de um guarda.
- **klein:** 44 NPCs com saldo, 31 acima de zero, 0 créditos e 2 gastos. Um é a sentença do Gerhardt (22.000, T000172),
  que foi para o tesouro da Casa Caelwyn; o outro é 1 cobre de suco (T000198).
- **O caso em que o saldo pesa** está chegando agora: a casa do grupo. O Rolf tem a intenção "Pagar a própria parte da
  casa do grupo", e o Gerard e a Pernida saíram atrás de casas (o menu do T000150). Quanto cada um põe na casa sai do
  que cada um ganhou, sem inventar.
- **O custo de vida diário não mexe no número:** 11 cobres por dia (refeição e dormitório) contra 13.633. Um engine de
  gasto para todos sairia caro e não mudaria nada.

### A regra (decisão do autor)

1. **Saldo só no PC e em quem divide a bolsa com ele**: quem reparte recompensa e despesa com o PC (hoje, na dante: Gerard,
   Pernida, Rolf e Frida). O NPC entra na bolsa com um `set money` no turno em que passa a dividir, e sai dela da mesma
   forma.
2. **Os outros NPCs não têm o campo.** Quando o PC paga a um deles, só o lado do PC é gravado, como já acontece, com uma
   `reason` que diz a quem foi.
3. **Presente ou paga fora do preço, de 300 cobres ou mais** (um mês de vida simples, a leva do `economy.json#soldo`), vira
   uma decisão do NPC. O que ele faz com o dinheiro vai para o `agent_state` (objetivo ou intenção) e aparece no mundo como
   consequência: a espada nova, a dívida paga, o telhado consertado. É assim que "o NPC gasta" sem um engine de gasto.
   Comércio pelo preço da tabela (a hora no Lírio, o vinho) é só receita da casa, e não há decisão a tomar.
4. **Se um NPC sem saldo consegue pagar algo**, a resposta vem da ficha (ofício, casa, fortuna) contra o `economy.json`.
   Quem chefia uma casa paga do tesouro do domínio (`domain.json#money_trail`, como a sentença do Gerhardt). Se ainda houver
   dúvida, vai ao oráculo, com a probabilidade fixada pela ficha.

### O que o DEV faz (o como é dele)

a) **`economy.json#npc_money`** com os itens 1 a 4 acima, em JSON, mais `weighs_copper: 300`. Fonte: decisão do autor
   (dante_silbern, 2026-11-06).
b) **`validate`:** a ficha de NPC deixa de exigir `money` (`engine/validate.py`, na lista de campos da linha 146). O PC
   continua exigindo.
c) **Garantia no ponto de uso:** um `inc`/`set` em `money.copper` de um NPC que não tem `money` é **recusado** com um código
   (sugestão: `NPC_NO_PURSE`). A mensagem já diz o que fazer: "fora da bolsa do PC: grave só o lado do PC; presente ou paga
   fora do preço de 300 ou mais é decisão dele no agent_state (economy.json#npc_money)". Essa recusa pega o Mestre no exato
   momento em que ele pensa em quem recebeu. Na dante, ele tentou creditar em 6 dos 10 pagamentos do PC a alguém; os 4
   esquecidos eram comércio pelo preço, que não pede decisão. Não precisa de outro aviso.
d) **`docs/state_format.md`, o parágrafo do Dinheiro, saldo −6 bytes:**
   - atual:
     ```
     - **Dinheiro** (`money`): o que a pessoa pode gastar, sem lugar. Onde está (bolsa, arca, com quem
       guarda) é ficção; quando importa (roubo, acesso, "pega com o Otto"), vira fato com `about`
       (decisão do autor, 2026-10-25).
     ```
   - novo:
     ```
     - **Dinheiro** (`money`): só do PC e de quem divide a bolsa com ele
       (`economy.json#npc_money`). Onde está é ficção; quando importa (roubo, "pega com o
       Otto"), vira fato com `about` (autor, 2026-10-25 e 2026-11-06).
     ```
   - sai: "o que a pessoa pode gastar, sem lugar", "bolsa, arca, com quem guarda" e "acesso".
e) **Migração, com o OK do autor junto com este recado:** a migração tira `money` de quem está fora da bolsa por um turno
   `meta.` na própria mesa, sem editar evento. Na dante saem 22 NPCs e ficam Gerard, Pernida, Rolf e Frida. Na klein, o
   ledger não tem nenhuma partilha, então os 44 saem; o tesouro da casa continua no domínio. Na `demo_roa` (4 NPCs), conferir
   quem divide a bolsa com o Rudi. Na `_template`, nada a fazer.
f) **Teste e simulação jogada:** um teste que recusa o crédito fora da bolsa e passa o crédito dentro dela. Na simulação,
   numa cópia da dante: o Dante paga a hora da Vera (comércio, só o lado do PC); dá 500 à Marta (a decisão dela vai ao
   `agent_state`); e o grupo compra a casa (sai do saldo dos quatro).
