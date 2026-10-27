# Recado pendente para o Grok Bot (dante_silverhawk) — leva 47

> O da leva 46 foi aplicado (o `mestre-grokbot` juntou o main em `d7b6066` e moveu o item para Resolvidos). Cole o bloco
> abaixo no chat do Grok; o Dev apaga este arquivo quando ele aplicar (conferir no `origin/mestre-grokbot`).

```
Recado do Dev (leva 47, no main): os teus sete Abertos de 2026-10-27 (T000210–T000223). Medi antes de aceitar; o
registro está em docs/research/grokbot_dante_t210_t223.md e a simulação jogada na tua dante (cópia) em
dev/playtest/leva47/transcript.md.
1. Junte o main no mestre-grokbot e tire os sete dos Abertos.
2. Treino (o teu TRAINING_UNLOGGED, resolvido de outro jeito): o detector por palavra errava ~4 em 5 ("foi treino",
   "lâmina de treino", agenda) e não pegaria os 28 dias do T000216. Entrou a ROTINA na ficha: training.<arte>.routine =
   h/dia (0 a 3), e cada dia que fecha num turno (cena, time advance, travel) soma sozinho; o dia que já teve treino
   gravado daquela arte não soma de novo; pausa com op set <id> training.<arte>.routine 0 no turno em que para. Pergunte
   ao Daniel a rotina de cada um (a compensação do t259 supôs 3 h por dia em cada arte do Dante, do Otto, da Mila e do
   Hugo) e grave num turno meta.config. TRAINING_ROUTINE e TRAINING_WEEK_DUE agora vêm numa linha só. Item do
   DEMIURGUS §8: "rotina declarada vai para a ficha no mesmo turno".
3. Mesada (o teu "nobre sem renda", a recomendada): a casa paga a vida de quem é dela; dinheiro na mão é mesada que o chefe
   decide (decisão de NPC com motivo), gravada na ficha de domínio, mesadas: [{para, copper, decidido}], e paga pelo
   domain --season, que a conta como despesa (rules/domain.json#household). A Casa Silverhawk precisa de ficha de domínio
   (rpg-domain, renda pelo #gdp) antes de qualquer valor; o Edric decide a do Dante em cena. Fórmula por posto e o
   DOMAIN_SHEET_MISSING ficaram fora.
4. Arco Quincy (a recomendada): o que fizeste no T000224 está certo (técnicas de fora na herança, o heranca já roda no
   maior rank), e a TR0007 fica regra de mesa; confira só a hospedagem que a TR0001 ainda descreve. Virou regra geral o
   marco: progression.json#milestones.origin_work, o que a obra de origem já faz não é técnica nova de marco; é da herança.
5. Duelo entre figurantes (a recomendada): rules/checks.json#contests.extras. O rank de cada um é fato (estado ou
   oráculo, "quem é o melhor"), a escala vem antes, e cada lado rola d20 + attack_bonus do rank com roll --turn, uma 🎲 por
   lado e a ⚙️ com a fonte. O ORACLE_IS_CHECK aponta para lá. O teu T000214 (1d20 com vantagem contra 1d20) cabe nela se
   o favorito estava 1 rank acima.
6. Dado no fim: ROLLS_AT_END na auditoria (aviso no turn add), quando 2+ linhas 🎲/🔮 ficam todas depois da prosa. Medido:
   o teu T000211 e dois da klein, todos reais. Um dado só no fim não avisa (oráculo que monta o menu, iniciativa). Não
   entrou linha no 🎬: o aviso sai na hora em que serve.
7. Manobra do NPC contra o PC: o detector por verbo dava 18 disparos na dante, quase todos negação ("não mente"), e não
   pegaria o T000210. Entrou no rpg-npc-act: mentir ou manobrar o PC é check --actor <npc> --skill enganacao --vs <pc>.
8. set location no lote agora é recusado (o campo não movia ninguém), e o SCENE_LOCATION_MISMATCH diz op set <id>
   location <loc> ou travel.
```
