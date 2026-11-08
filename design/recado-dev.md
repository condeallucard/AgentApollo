# Recado do Designer ao DEV

> O único arquivo de recado (`design/README.md`). Rascunho até o autor liberar.
> Os recados anteriores (nº 0–34) estão no git (`git log -- design/`) e no `dev/achados_feitos.md`.

## Nº 35 — a NPC que quer o PC e a que não o suporta: interesse pelo Carisma, `stance`, trajetória com forma e `topics` no uso (2026-11-08)

> **Origem:** o recado do DEV DO MESTRE (08/11), com a queixa do autor: "não aparece uma NPC que queira meu personagem
> ou tome atitude, mesmo com Carisma alto, seja por uma noite ou romance; tudo o que eu peço acontece, sem
> personalidade". Os exemplos dele: a Hinata, apaixonada por conta própria; a Sakura, que tem medo da raposa (atrito
> com causa).
>
> **Decidido pelo autor** (08/11, pop-up e conversa):
> - rolam as NPCs novas e as que já existem com vínculo 0–1 e nada gravado sobre o PC;
> - rola só quem é de um sexo do `attracted_to` do PC;
> - a chance vem do Carisma do PC pelas faixas do oráculo, **com a leitura 2** (só o SIM excepcional age), testada em
>   sandbox com CAR 10, 15, 18, 23 e 26 ("Então tá certo").
>
> **Liberado pelo autor** (08/11) para a aba DEV do Designer. Crítica é bem-vinda antes de aplicar: meça e diga.
> Onde o recado diz "o Dev decide", o como é seu. A medida e o sandbox estão em `design/pesquisa/interesse-npc.md`.

### Por quê (medido em 08/11, git HEAD + T000211–T000212)

- **Atitude com o PC:** dante 15 friendly e 11 neutral; klein 14 e 6. **0 cold ou hostile, `romance: true` = 0.**
  Vínculo da dante: 21 de 26 em 0–1, com o Dante de CAR 26.
- **Iniciativa íntima de NPC só em serviço:** a Elsa (T000074) e as três do Jardim Âmbar da klein (T000064–T000067,
  "pela regra da casa, vocês escolhem"). A Hilda abriu a porta (T000198–T000203), mas o motivo gravado é o G1 (a
  sucessão). No T000198 o jogador pede: "deveria ter pessoas reconhecendo Dante, e até pretendentes".
- **O engine não deixa o atrito nascer:** em `engine/world.py`, o lance `dramatica` só entra com aresta `hostile`. Com
  0 hostis, nunca há lance dramático com o PC. O `procura_pc` pede vínculo ≥ 2 (`cast_rotation.bond_at_least`): fica
  fora para 21 de 26 na dante.
- **A atitude não acompanha a história:** o Gerhardt da klein, que mandou matar o neto duas vezes, está `neutral`, com
  vínculo 0.
- **A trajetória com forma já é regra e não pega:** `npc_conduct.md` diz que "a trajetória escrita governa o que ela
  procura, evita e oferece". Na prática, ela vira diário (a da Frida: "Entrou num labirinto A…") ou "não definida".
- **`topics`:** 10 de 38 NPCs (dante) e 8 de 44 (klein); o `NPC_NO_TOPICS` só avisa.

**O sandbox** (cópia da dante, oráculo do engine; 12 adultas com vínculo 0–1, três mundos, e a curva com 100 mil
rolagens por faixa):
- Na leitura do recado do DEV (todo SIM = "quer uma noite"), 29 de 36 querem o Dante e, num mundo, 11 de 12. Com CAR 10,
  em 66% das tavernas com 3 adultas alguém já quer o PC. É harém automático em toda faixa, e o Klein (18) cai igual ao
  Dante (26), porque o oráculo não tem faixa acima de "provável".
- Na leitura 2, a curva sobe sem harém:

| CAR do PC (`scale_bands`) | chance | age | segura | nota | taverna com 3: alguma age | em 40 NPCs: agem / notam |
|---|---|---|---|---|---|---|
| 8–13 (gente comum; medido no 10) | improvável 30 | 6% | 5% | 19% | 16% | 2,4 / 7,5 |
| 14–17 (profissional; no 15) | incerto 50 | 10% | 5% | 35% | 27% | 4,0 / 13,9 |
| 18–20 (teto mortal; Klein 18) | provável 70 | 14% | 5% | 51% | 37% | 5,5 / 20,5 |
| 21–25 (sobre-humano; no 23) | provável 70, fração 4 | 17% | 5% | 48% | 42% | 6,9 / 19,0 |
| 26+ (monstro vivo; Dante 26) | provável 70, fração 3 | 23% | 5% | 42% | 54% | 9,2 / 16,8 |

- O "como" sai da ficha: a Frida se apaixona e nunca diz, e trabalha melhor quando ele olha; a Sena escolhe e espera
  ser notada; a Wanda o desafia para uma aposta cujo prêmio é ele. A Helga tirou aversão, e a ficha dela ("Prática e
  atenta") não dá causa nenhuma: **ficha rasa dá desejo raso**, e 6 das 12 têm personalidade de uma linha. Por isso o
  Passo 1 não entra sem o Passo 2.
- **Defeito do oráculo puro:** o NÃO excepcional cresce com o Carisma baixo (14% no CAR 10). Seria ódio pela aparência,
  sem causa. Ele vira "nem nota", e a aversão vem só da `stance`.

**Anomalia para olhar:** o primeiro lote do sandbox deu d100 = 94 sete vezes em 36 rolagens do `engine oracle` (está
no `dice/log.jsonl` da cópia). Não se repetiu em 66 rolagens seguintes, e o `dice.roll` em processo dá distribuição
normal em 3.600. O Dev decide se vale investigar.

### Passo 1 — o interesse da NPC pelo PC (regra e engine)

1. Em `rules/social.json`, uma chave `npc_interest` ao lado de `pc_desire`, com:
   - **quem rola:** NPC adulta, `romance_eligible` e de um sexo do `attracted_to` do PC (o mesmo filtro do
     `desire_roll`);
   - **quando:** a NPC nova, no `turn add` que a cria (onde o `desire_roll` já roda, `engine/turns.py`); a que já existe,
     uma vez, no primeiro turno em que entra no `scene.present` com o PC, se o vínculo com o PC é 0–1 e não há nada
     gravado sobre ele (aresta sem `wants` sobre o PC, sem `romance`, nunca em `content_participants`). O Dev define o
     "nada gravado" pelo estado e mede quantas fichas rolam em cada mesa;
   - **a chance:** pelo CAR efetivo do PC na `attributes.json#scale_bands` (tabela acima). A fração do "age" no topo
     (4 e 3) é só desta regra, não muda o oráculo;
   - **a leitura:** SIM excepcional = **quer** (apaixonada ou quer a noite; a personalidade decide qual e como); SIM,
     mas = **quer, e algo a segura** (o Mestre grava o quê, pelo estado: dever, lealdade, medo, timidez, outra pessoa);
     SIM = **nota** (colore a conversa, sem lance); NÃO, mas, NÃO e NÃO excepcional = **nem nota**;
   - **as travas de sempre:** "não" é "não"; desejo nunca é preço nem castigo; o consentimento segue na decisão; só
     adultos. **Interesse não é romance:** a aresta `romance` continua sendo o que se diz ou mostra em cena (correção do
     jogador, T000203), e o vínculo sobe por cena (`bond_rules`). O dado é só o "à primeira vista";
   - fonte: projeto (decisão do autor, 08/11); régua: Monsterhearts, "Turn Someone On" (a atração acontece com a
     personagem, e ela não a escolhe).
2. O dado é do engine, gravado no `dice/log` (`kind: "interest"`) e em `profile.pc_interest`; valor do Mestre diferente
   do dado é recusado, como o `DESIRE_ROLL_OVERRIDE`.
3. **Ponto de uso** (sem isso, o campo fica passivo como o `topics`):
   - **quer:** no turno do dado, o apply recusa sem uma intenção da NPC sobre o PC no `agent_state` (o que ela procura
     e como, pela personalidade). O `procura_pc` fica elegível para ela sem o vínculo ≥ 2;
   - **segura:** a intenção diz o que ela evita e o que a segura;
   - **nota:** o 🫂 do `turn new` mostra "nota o PC" ao lado do nome, para a conversa ter a cor.

### Passo 2 — `profile.stance`: o que a pessoa admira, não suporta e teme

1. `profile.stance`: até 3 linhas curtas, uma por chave (`admira`, `nao_suporta`, `teme`), cada uma uma coisa que
   alguém **faz** ou **é** ("quem mente para o pai", "magia que ela não entende", "homem que manda nela"), não um
   traço dela. Pelo menos uma linha na NPC nova com ficha; a NPC antiga recebe aviso quando entra em cena com o PC (a
   migração é gradual, como o `outfit`).
2. O 🫂 do `turn new` mostra a `stance` de quem está em cena com o PC.
3. **O atrito pode nascer:** quando a NPC decide movida por uma linha da `stance` contra o PC, a decisão cita a linha
   (o Dev decide o campo, como o `--motive`) e grava a reação dela (humor e, se pesar, atitude). Com isso, o lance
   `dramatica` fica elegível com o PC mesmo sem aresta `hostile`. O Dev decide o como e mede quantas vezes dispararia.
4. **O Carisma ganha o pedido, não apaga a opinião:** o check social vencido dá o sim, e a `stance` fica como estava.
   Ela diz sim e continua com medo.
5. Troca de texto no `npc_conduct.md` (Ficha de vários lados), com saldo ≤ 0, para a `stance` entrar ao lado de
   `personality`, `wants`, `unique` e `topics`. O Dev escreve a troca.

### Passo 3 — a trajetória com forma

A regra existe; falta o formato que a faça pegar. `agent_state.trajectory` passa a ser
`{procura, evita, oferece}` (cada um uma linha, sobre o PC e a vida dela), com "não definida" ainda válida. O apply
recusa a trajetória nova escrita como texto solto (o diário do passado); a antiga recebe aviso (`TRAJECTORY_MISSING`
já existe e pode carregar isso). Troca no `npc_conduct.md` (Trajetória) com saldo ≤ 0.

### Passo 4 — `topics` no uso

O `NPC_NO_TOPICS` vira recusa só para quem decide em cena com o PC e tem vínculo ≥ 2, `desire_match` SIM ou
`pc_interest` quer ou segura. Os outros seguem com aviso. O Dev mede antes quantos turnos recusaria em cada mesa.

### Passo 5 — sandbox antes e depois (pedido do autor)

Numa cópia da dante e numa da klein (nunca a mesa ao vivo nem o cursor dela), jogue as mesmas cenas antes e depois da
leva e mostre os dois transcripts em `dev/playtest/leva<n>/`:

1. **A taverna:** o PC entra numa taverna com 2–3 adultas de raças diferentes, novas. Rode com o Dante (CAR 26), com o
   Klein (18) e com uma cópia do PC de CAR 15.
2. **O poder temido:** o PC usa um poder que alguém da cena teme (pela `stance`).
3. **O reencontro:** uma NPC de `desire_match` SIM que já conhece o PC o reencontra (a Wanda ou a Frida, na dante).

Recalcule as medidas do "Por quê" depois da leva (atitudes, `romance`, `topics`, iniciativa de NPC fora do serviço).

### Passo 6 — OOC para as mesas (em `dev/ooc-pendente.md`, para o autor colar)

O OOC diz ao Mestre de cada mesa o que mudou (o dado novo, a `stance` no 🫂, a trajetória com forma, o `topics` no
uso) e pede a `stance` das NPCs principais na próxima vez que entrarem em cena. Sem retcon do que já passou. O Dev
escreve o texto; o Designer confere.

### O que não fazer

- Não tirar aversão do dado de interesse; atrito só com causa, pela `stance`.
- Não fazer o interesse virar romance nem subir o vínculo.
- Não criar detector de palavra na prosa (desejo, medo, atrito).
- Não citar host em regra nenhuma.

### Passo 7 — fechar

Ao commitar, registre no `dev/achados_feitos.md` "interesse da NPC pelo PC, `stance`, trajetória com forma e `topics`
no uso, recado nº 35 do Designer", com o commit, as medidas e as divergências. Commit sem `campaigns/`. Mande o
"pronto" ao Designer, que confere o diff, os testes e os transcripts antes de dizer ao autor que está feito.
