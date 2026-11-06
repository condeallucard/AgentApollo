# Recado do Designer ao DEV

> O único arquivo de recado (`design/README.md`). Rascunho até o autor liberar.
> Os recados anteriores (nº 0–25) estão no git (`git log -- design/`) e no `dev/achados_feitos.md`.

## Nº 26 — o mundo anda sem o PC empurrar: tempo, elenco, privacidade e fama (2026-11-06)

> **Rascunho.** O autor escolheu as três causas juntas (06/11, "pode fazer os 3 juntos") e somou a privacidade do PC e a
> escala ("imagine quando eu tiver 2000 Quincys"). Responde ao achado [Design] [DEV] da dante (T000159). A regra é do
> sistema; a dante é só o exemplo.

### Medido

- **Tempo.** A dante tem 157 turnos em 19 dias de jogo; do T000108 ao T000159 foram 51 turnos em 3 dias, e só o dia 16
  teve 41. Na klein são 223 turnos em 18 dias. Os relógios da realeza andam a cada 5 dias e estão em 2/6 a 3/6. O próximo
  avanço cai no dia 20, amanhã no jogo. Nesse ritmo, um segmento leva de 40 a 85 turnos: os fios não estão esquecidos,
  o mundo é que não recebe tempo.
- **Companheiros.** Gerard e Pernida estão em 33 das 57 trocas de cena gravadas. Desde o T000108 ficaram fora de cena
  em 7 de 51 turnos, e não têm nenhuma iniciativa fora de cena desde o T000105. Em cena, o recap escreve só "age em cena
  (está presente)", sem o objetivo, e o G3 (recomendar candidatos) nunca aparece. Fora de cena o sorteio já está certo:
  o lance de avanço da Pernida hoje é o G3. O objetivo de prioridade 5 dos dois é "estar com o Dante".
- **Privacidade.** Sem contar o patrono (que só o Dante vê), o Dante fica sozinho em 7 das 57 cenas (12%); na klein,
  6 de 172 (3,5%). O `social.json#cast_rotation.absent_turns_warning` conta **turnos** (10). No ritmo das duas mesas
  (8 a 17 turnos por dia), um companheiro que vai dormir em casa já dispara o aviso, e o aviso puxa o NPC de volta.
- **Fama.** Os Quincy têm renome 21 e reputação 60 em Ars; o Klein tem 60 e 75. O `social.json#fame` só tem a reação
  da Igreja (a partir de 60). Ninguém procura o nome, mas o SM §28 diz que a fama positiva "abre portas/descontos/
  pretendentes".

### Pesquisa (fontes)

- **AD&D, DMG ("Finding the Right People"):** o número de candidatos depende do tamanho da cidade, e especialista é
  raro (1% da população ou menos). **OSE (Retainers):** a reputação muda a resposta de quem se quer contratar.
  **AD&D 2e:** o senhor com fortaleza atrai seguidores sem procurá-los.
- **A câmara privada dos Tudor (Privy Chamber, 1494):** o acesso ao rei era em anéis, com um guarda em cada porta, e
  quem controlava a porta tinha poder. Quanto mais gente forçava a entrada, mais o rei recuava para dentro (Borman,
  *Private Lives of the Tudors*; Historic Royal Palaces, Hampton Court).

### A regra (o como é do DEV)

**A) Dia longo (o tempo).** `narration.json#long_day` fica ao lado do `long_stay`. Com 15 turnos no mesmo dia de jogo
(e de novo a cada 10), o 🚪 do `turn new` pede no menu uma opção de corte que faz o tempo andar: dormir, a semana de
treino, até o próximo compromisso. A opção diz o que vence no mundo enquanto isso, ou seja, o próximo relógio com dia
(na dante, a Sucessão e o Conclave no dia 20). Não é recusa nem empurrão: ficar é escolha do jogador. No replay, o
aviso dispara 6 vezes na dante e 6 na klein; com 12 turnos seriam 10 e 13, e com 20 seriam 6 e 2.

**B) A iniciativa em cena traz o objetivo.** Hoje a linha é "Iniciativa vencida: X age em cena (está presente)". Ela
passa a trazer também o que anda dele: o mesmo lance de avanço que a linha de fora de cena já monta (o objetivo parado
há mais tempo). Assim o NPC age na cena pelo que quer, e não só reage ao PC.
- **Objetivo de procurar** (gente, objeto, lugar): a linha lembra o AGENTS §8. O oráculo diz se existe, com a
  probabilidade fixada pelo tamanho do lugar (`domain.json#population_floor`) e pelo que se procura; o `check` de quem
  procura diz se ele acha. O achado vem concreto: nome, ofício, rank observado e o que a pessoa quer. O consentimento
  nunca vem pronto: a pessoa decide em cena.

**C) Privacidade e escala do elenco.** Um nó novo, `social.json#scene_cast`:
1. **Três anéis.** *Em cena* (`scene.present`): quem age ou fala, sempre nomeado. *Em volta*: uma linha de gente no
   texto, sem ficha ("trinta Quincys treinam no pátio"). *Longe*: a população e o sentimento do domínio, em números
   (`rpg-domain`). Quem está em volta ganha ficha só quando o PC fala com ele ou quando age por motivo próprio.
2. **Estar com o PC não é estar na sala.** O NPC de vínculo tem lugar e ritmo próprios (casa, ofício, treino). Quando
   a cena acaba, ele vai para onde a intenção dele manda, e a iniciativa seguinte dele roda fora de cena.
3. **Lugar privado.** Local com `private: true` (o quarto do PC, o banho, o gabinete): o PC está sozinho por padrão.
   Quem entra precisa de motivo gravado (chamado, agenda ou decisão de iniciativa) e bate na porta; quem abre é o
   jogador. Garantia no ponto de uso: um NPC que entra no `scene.present` de lugar privado sem decisão com `--motive`
   recebe um aviso (sugestão: `SCENE_PRIVATE`).
4. **Em escala de domínio, o acesso é em anéis** (pátio, antessala, gabinete), com guarda na porta. Quem passa é
   decisão política de um NPC (o camareiro, o ministro) e custa favor. Isso já dá história: quem controla a porta do
   rei tem poder.
5. **`cast_rotation` passa a contar dias:** `absent_days` = 3 (o `default_interval_days`) no lugar de
   `absent_turns_warning`, e o aviso se cala se o NPC tem local e intenção gravados, porque aí a razão da ausência já
   está no estado.

**D) A fama atrai gente.** `social.json#fame.draw`:
- **Quando:** no tick, uma vez por semana de jogo, em cada região onde um nome do PC tem renome 20 ou mais.
- **Chance:** o oráculo com probabilidade de renome × 2, no máximo 90 (dante 42% por semana; klein 90%). Esses números
  são o ponto de partida: o DEV mede no replay antes de fixar.
- **Quem vem**, numa lista fixa de 1d6: 1 voluntário ou aprendiz; 2 contratante; 3 desesperado que pede ajuda;
  4 rival curioso ou desafiante; 5 pretendente ou proposta de casa (SM §28 e §29; só adultos); 6 mercador ou
  oportunista. Com reputação abaixo de 50, o 1 e o 2 viram denunciante e cobrador.
- **A pessoa nasce com ficha mínima.** O motivo dela é o rumor que ouviu (cita o `R…`), e ela decide por si. Isso
  segue a regra de causa antes de drama: a fama é a causa, e está gravada. O renome não sobe com a visita.
- **Garantia:** o tick lista a linha (sugestão: `FAME_DRAW`) com a chance já calculada, e o GM rola o oráculo.

**E) Na dante (OOC, com o OK do autor):** o quarto do Dante na casa nova recebe `private: true`. Gerard e Pernida
já têm casas desde o T000150: o lugar e o ritmo deles saem daí. O G1 dos dois ("estar com o Dante") fica como está,
porque é a alma do Rei na mesa, e se cumpre pelo Elo, sem precisar estar na sala.

**F) Teste e simulação jogada, numa cópia da dante:**
- 16 turnos no dia 19 fazem o menu trazer o corte, com a Sucessão no dia 20;
- o Gerard com iniciativa vencida em cena recebe a linha com o objetivo dele;
- o Dante vai ao quarto e fica sozinho; o Gerard só entra por decisão com motivo, e bate;
- um skip de 7 dias faz o tick listar o `FAME_DRAW` em Ars; no SIM, chega uma pessoa com ficha mínima e o rumor citado.

Em texto `.md` que o jogo lê, saldo de bytes ≤ 0 (orçamento por troca). O DEV decide se alguma linha da `rpg-turn` ou
da `rpg-world-tick` precisa mudar; o resto vive em JSON e nos avisos do engine.
