# Interesse da NPC pelo PC — medida e sandbox (08/11)

Origem: recado do DEV DO MESTRE (08/11), queixa do autor ("não aparece uma NPC que queira meu
personagem ou tome atitude"). Decisões do autor (pop-up, 08/11): rola quem tem vínculo 0–1 e nada
gravado sobre o PC; só NPC do sexo do `attracted_to` do PC; faixas do oráculo, **testadas antes em
sandbox**.

## Medida no disco (git HEAD + T000211–212)

- Atitude com o PC: dante 15 friendly, 11 neutral; klein 14 friendly, 6 neutral. 0 cold/hostile. `romance: true` = 0.
- Vínculo da dante: 21 de 26 em 0–1. CAR do Dante 26 (faixa 21+, "lenda ambulante"); do Klein 18.
- Iniciativa íntima de NPC: só em serviço (Elsa, T000074; as três do Jardim Âmbar da klein, T000064–67, "pela regra da
  casa, vocês escolhem"). A Hilda abriu a porta (T000198–203), mas com motivo G1 (a sucessão): desejo dela sem causa
  própria gravada. No T000198 o jogador reclama: "deveria ter pessoas reconhecendo Dante, e até pretendentes".
- O Gerhardt da klein (mandou matar o neto duas vezes) está `neutral`, vínculo 0: a atitude não se mantém.
- `world.py`: o lance `dramatica` só nasce com aresta `hostile`; com 0 hostis, nunca há lance dramático com o PC.
  O `procura_pc` pede vínculo ≥ 2: fora para 21 de 26 na dante.
- P3 já é regra (`npc_conduct.md`: "a trajetória escrita governa o que ela procura, evita e oferece"); falha de uso.

## Sandbox (cópia da dante, oráculo do engine, `provavel` 70%)

12 adultas com vínculo 0–1 e nada gravado sobre o Dante, três mundos. (Um primeiro lote deu d100 = 94 sete vezes em
36; não se repetiu em 66 rolagens seguintes; descartado e anotado para o DEV.)

| | Frida | Elsa | Grete | Helga | Ilse | Lene | Lina | Mara | Mira | Nina | Sena | Wanda |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M1 | S | S | S | S | S | S | S | S | S | S | N | S |
| M2 | **S!** | S | S | S | S | S | S | N | S | **S!** | N | **S!** |
| M3 | S | **S!** | S | **N!** | S | S | S | S | N | **S!** | **S!** | **S!** |

S = SIM, S! = SIM excepcional, N = NÃO, N! = NÃO excepcional.

**Leitura 1 (o mapa do recado: SIM = "quer uma noite"):** 29 de 36 querem o Dante; no M1, 11 de 12. É o harém
automático: a criada discreta da Hilda, a viúva, a cortesã que escolhe e a moça da guilda, todas com o mesmo
querer. Estranho e não humanizado. O CAR também não diferencia: Klein (18) e Dante (26) caem os dois em `provavel`.

**Leitura 2 (proposta do Designer):** SIM excepcional = quer e age (apaixonada ou quer a noite); SIM, mas = quer, e
algo a segura; SIM = nota (cor da conversa, sem lance); NÃO, mas = quase nota; NÃO = nem nota; NÃO excepcional =
não o suporta (atrito, e pede causa: `stance`). Com 70%: ~14% agem, ~5% seguram, ~6% aversão.
Resultado: M1 0 de 12 agem; M2 3; M3 4, mais 1 aversão. Média 2,3 de 12. Numa taverna com 3 adultas, quase
sempre uma nota de verdade e às vezes uma vem até ele.

O COMO, pela ficha (M2 e M3):
- **Frida** (prática, orgulhosa; ferida: ser tratada como incapaz): apaixonada e nunca diz; recusa ajuda na frente
  dele e trabalha melhor quando ele olha. A ficha sustenta.
- **Sena** (quieta, observadora, paciente; "escolhe bem"): não vem; escolhe, e espera que ele note. Sustenta.
- **Nina** (provocadora, preguiçosa de manhã): provoca, e o convite vem como brincadeira. Sustenta.
- **Wanda** (barulhenta, competitiva, ri alto quando perde): desafia para uma aposta cujo prêmio é ele. Sustenta.
- **Elsa** (escolhe os próprios atendimentos): escolhe o Dante e diz isso; muda o serviço. Sustenta.
- **Helga** (NÃO excepcional; ficha: "Prática e atenta"): nada na ficha dá causa para não suportar o Dante. Sem
  `stance`, o Mestre inventaria o porquê (contra "causa antes de drama"). **Ficha rasa dá desejo raso:** 6 das 12
  têm personalidade de uma linha.

Conclusão: o dado funciona com a leitura 2, e a profundidade vem da ficha, não do dado. O P1 sem o P2 (stance) e
sem ficha mínima entrega gente que quer o PC do mesmo jeito.

## A curva do Carisma (autor, 08/11: "e se fosse o Klein com 18, um personagem com 15?")

A faixa sai de `attributes.json#scale_bands` e vira a chance do oráculo; o que muda no topo é só a fatia do "age"
(`exceptional_fraction` 5 → 4 → 3). Mesma fórmula do `oracle_answer`, d100 do engine, 100 mil rolagens por linha.

| CAR (faixa) | chance | age | segura | nota | taverna com 3: alguma age | em 40 NPCs: agem / notam | campanha sem ninguém que aja |
|---|---|---|---|---|---|---|---|
| 10 (gente comum) | 30 | 6% | 5% | 19% | 16% | 2,4 / 7,5 | 8% |
| 15 (profissional) | 50 | 10% | 5% | 35% | 27% | 4,0 / 13,9 | 2% |
| 18 (teto mortal: Klein) | 70 | 14% | 5% | 51% | 37% | 5,5 / 20,5 | 0% |
| 23 (sobre-humano) | 70, frac 4 | 17% | 5% | 48% | 42% | 6,9 / 19,0 | 0% |
| 26 (monstro vivo: Dante) | 70, frac 3 | 23% | 5% | 42% | 54% | 9,2 / 16,8 | 0% |

- CAR baixo não é "ninguém quer": com CAR 10, uma em cada 17 vem até ele, e 1 em 5 nota; o resto se conquista
  por cena (`social.json#bond_rules`), sem dado novo. O dado é só o "à primeira vista".
- Na leitura 1 o Klein (18) também viraria harém (70% querem); na leitura 2, 1 em 7.
- **Defeito achado:** a aversão (NÃO excepcional) cresce com o Carisma baixo (14% no CAR 10). Isso é ódio por
  aparência, sem causa. Ajuste: o NÃO excepcional vira "nem nota"; o atrito nasce só da `stance` (P2), que tem causa.
