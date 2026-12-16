# Plano temporário do Solo Leveling (SL-78, SL-79, SL-80 e os portais)

Arquivo temporário: **apagar no fim da última leva** (o autor pediu, 2026-12-16). Dúvida de número ruim ou de física do
mundo: perguntar. O autor avisou que ainda tem mais coisa para debater: anotar em "Para debater".

## Decisões do autor (2026-12-16)
- Ciclo de 3 dias. Crítico na seleção = vantagem própria para sempre. Vale para quem já rolou: Do com o crítico, Lim
  limpo, Min-gyu testa o caixa (CD 12).
- Fama só atrai gente: não cai nem esfria.
- Projeto devolve dinheiro e poder, sempre. Caridade tem reação positiva. Trunfo gravado, com chegada garantida.
- Macro pode fazer o PC perder dinheiro, com causa gravada. **Nunca** mexe em pedra, cristal nem nada de portal.
- O mundo inteiro, nunca só a Coreia. Conectar os sistemas soltos. Detector que ache todos os rasos.
- **Portal diferente um do outro**, dito no app antes do lance. Sem item nenhum: nada do Sistema, nada fora do cânone.
- **Leilão fica como está**, quase sempre pelo mínimo: guilda já tem muito portal e o PC não. Nunca comer o lucro dele.
- **Poucos portais, até em Seul**: aumentar lá e abrir o resto da Coreia e o mundo. O Mestre o prende ao bairro e acha
  que portal longe não dá: distância nunca barra, e a AGI da ficha diz em quanto tempo ele chega. Ele não quer deixar o
  bairro; quer poder pegar o portal longe.
- Cristal e pedra têm de aparecer na página, separados.
- SL-80: a Loja vende melhoria e habilidade nova; reforço de +1 a +10; peça única no topo (a obra não nomeia o item).

## Levas
- [x] **310** (c51da4dc, DEV 45b9dbf) empresa, fama que atrai, crítico com efeito, detector (`dev/raso.py`), SL-78. Código e testes prontos no
  branch; falta documentação, índice e suíte.
- [x] **311 portais** (c51da4dc, DEV 45b9dbf): tipo do portal (comum 40, enxame 15, veio rico 15, bestas pesadas 15, minguado 10, farto 5);
  `engine haul` faz a conta e mostra 🪨 pedras, 💎 cristais, 🦴 material; mais A e B em Seul; Coreia e mundo no `board`,
  com parte já das guildas de lá; minutos de viagem ao lado do lote; velocidade acima de AGI 40 com número; leilão: a
  disputa rara (1 em 16) sai do dado do engine, um lance só, teto de metade do saque, o PC cobre e leva.
- [x] **312 SL-80** (no branch, falta suíte): melhoria a 2 e 3 bi de ouro no S, habilidade nova 2,8 bi, 10× menos por rank abaixo; reforço: cada +
  dá +2, custa 140 mi × o número e uma peça do mesmo rank, nunca falha, efeito próprio no +5 e no +10; peça única de
  10 bi (+40 em dois atributos); o degrau morto do reforco S Nv.2.
- [ ] **313 grupo empresarial**: ficha igual para o PC e os rivais (valor, donos, capital). Compra com prêmio 1 + pct ×
  0,6; 5% dividendo, 20% conselho, 34% veto, 51% controle; IPO até 30%; investidor é NPC com dinheiro, motivo e
  exigência. Frentes (construtora, emissora, energia, equipamento, banco): −2/+1/+3/+5% do capital por ciclo e uma
  alavanca cada.
- [ ] **314 macro, trunfos e rivais**: país em alta, estável, aperto ou crise, só por fato gravado, mexe em ação e
  frente; trunfo de controle volta a cada ciclo; uma jogada por rival a cada 3 dias.

## Antes de entregar cada leva
Ensaio numa cópia da klein (repo DEV, mesa ao vivo, T000238), `dev/raso.py` nela, suíte, `validate`, porte ao DEV.
No fim: o `OOC:` único da klein (equipe retroativa; SCH0041 e SCH0067 passam ao ciclo; a Do assinou no T000238, 100 mi
por mês), achados para `achados_feitos.md`, relógio de Jeju (1/8, 63 dias) e memória.

## Para debater
- O máximo da arte de mana.
