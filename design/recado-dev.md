# Recado do Designer ao DEV

> O único arquivo de recado (`design/README.md`). Rascunho até o autor liberar.
> Os recados anteriores (nº 0–31) estão no git (`git log -- design/`) e no `dev/achados_feitos.md`.

## Nº 32 — o Grimório da Alma e a regeneração da Pernida (2026-11-07)

> **Decidido pelo autor** (07/11, pop-up):
> - Grimório "pelo catálogo";
> - "combina com o Todo-Poderoso" = "o Vislumbre memoriza, e magias de controle, depois de entendidas, tipo o Preto do
>   Ichibei que muda a pessoa, deixam de afetar";
> - a regeneração da Pernida "igual ao Milagre";
> - as cópias "duram a luta";
> - "só o Auswählen" a mata.
>
> - o Sankt Altar rouba o poder ("Ele rouba o poder, que o Ichibei fica de cabelo branco, porque perdeu o 'Preto'").
>
> **Liberado pelo autor** (07/11) e enviado ao DEV.
> Aplique o que está escrito, na ordem. Onde o recado diz "o Dev decide", o como é seu. No resto, não há escolha a fazer.
> Regra do nº 27: nenhum limite novo entra por prudência, só os que a ficha aprovada e o autor dão.

### Por quê (medido)

**A. O Grimório da Alma nunca funcionou.**

1. Na ficha do Dante (`pc_dante`, traço `grimorio_da_alma`) ele está `narrative_only: true`, com
   `last_relevant_turn: null`: em 183 turnos, nunca foi usado.
2. O catálogo (`rules/origins.json#traits.origin_blessings.major`, SM XI-4) diz "memoriza todo feitiço/técnica que VÊ
   (aprender ainda exige treino — mas nunca falta o manual)". A ficha perdeu a parte do treino e ganhou "combina com o
   Todo-Poderoso", que a sessão zero não decidiu (`gm/criacao/sessao0.md` só lista o Grimório entre as bênçãos).
3. **Por que nunca disparou:**
   - nenhum NPC da dante tem técnica nomeada na ficha. O Rolf é Rei do Deus do Norte (`sword.school: deus_norte`), e o
     catálogo tem as técnicas da escola (`swordsmanship.json#techniques.deus_norte`);
   - em 183 turnos, a narração nomeia uma técnica de outra pessoa uma vez só;
   - o Dante já é Rei ou Imperial em todas as disciplinas. O que ele ainda não tem são as **técnicas nomeadas** de
     escola e de pessoa, e o tutor é o único que as transmite (`progression.json#tutor.tutor_bonus`: "técnicas nomeadas da
     escola (são transmitidas)").

   O Grimório é, mecanicamente, esse manual.
4. **O que o autor somou:**
   - com o Vislumbre (o Todo-Poderoso contido, segundos à frente, sempre aberto), ele memoriza a técnica inteira, mesmo
     rápida, escondida ou interrompida, e até a que ia sair;
   - **efeito de controle, depois de entendido, deixa de afetar**. No cânone, o Ichimonji do Ichibei corta pela metade o
     nome e o poder de Yhwach (cap. 607), e o Auswählen os restaura (cap. 605, p. 14–15; cap. 607, p. 2–3; o caderno
     `campaigns/dante_silbern/gm/research/quincy_canone.md`). Com o Todo-Poderoso, o poder do Ichibei deixa de valer
     contra ele (cap. 610).

   A primeira aplicação pega; depois de entendida, não pega mais. O que já está nele, o Auswählen da ficha já tira
   ("tira de si condição ou corte de poder posto por inimigo").

**B. A Pernida regenera só na prosa.**

1. O traço `o_progresso` (`npc_pernida`) diz "regenera dano pesado" e "dedo cortado cresce como cópia própria". O
   `mechanics` tem só `adapts_to_sources`, `copies_on_touch` e o limite `corte_em_camadas` (contido).
2. Em 183 turnos ela nunca levou dano, então a falta ainda não pesou. Mas a primeira luta séria dela cairia no PV comum.
3. **Cânone** (fontes secundárias):
   - regenera os dedos cortados e se refaz em pouco tempo depois de destruída;
   - o dedo cortado vira uma cópia com todos os poderes dela, que também regenera, com uma pupila só e sem a runa Hagal;
   - morre ao absorver uma regeneração forte demais (a da Nemu), mas a conferência da mesa
     (`gm/conferencia_bleach.md`) deixou esse ponto suspenso.

   Fontes: [TV Tropes, Schutzstaffel](https://tvtropes.org/pmwiki/pmwiki.php/Characters/BleachSchutzstaffel),
   [VS Battles](https://vsbattles.fandom.com/wiki/Pernida_Parnkgjas).
4. **Decisões do autor:**
   - igual ao Milagre: a regra `revives_at_zero` que já existe, sem engine novo para isso;
   - a cópia dura a luta;
   - só o Auswählen do Dante a mata, como o Gerard. O corte em camadas segue só como contenção.

### Passo 1 — regra: o Grimório no catálogo (`universes/mushoku_tensei/rules/origins.json`)

**a)** No catálogo, em `grimorio_da_alma`, acrescente `"mechanics": {"memorize_on_sight": true}`. O `effect` do catálogo
fica igual.

**b)** No vocabulário do `trait_mechanics`, três chaves novas:

```json
"memorize_on_sight": "true: grimório (origins.json#grimoire)",
"memorize_unseen": "true: o grimório guarda também o que foi rápido, escondido, interrompido ou ia sair (origins.json#grimoire.unseen)",
"understood_control_immune": "true: controle já entendido não afeta (origins.json#grimoire.control)"
```

**c)** Uma chave nova `grimoire` no nível de `origins` (o Dev escolhe o lugar exato e o diz no registro):

```json
"grimoire": {"source": "SM XI-4 (Grimório da Alma: 'memoriza todo feitiço/técnica que VÊ; aprender ainda exige treino — mas nunca falta o manual'); recado nº 32 do Designer, decisões do autor de 2026-11-07 (o Vislumbre memoriza; o controle entendido deixa de afetar, como o Todo-Poderoso contra o Ichibei, Bleach cap. 607–610)",
  "record": "o portador de memorize_on_sight que vê uma técnica, um feitiço ou uma forma de escola ser usada (evento com ele em witnesses ou actors e o autor em actors) grava em abilities.grimoire[] {name, art, rank, from, event, control?}, sem dado e no mesmo turno",
  "unseen": "com memorize_unseen, entra também o que passou rápido demais, escondido, interrompido ou que ia sair e não saiu",
  "learn": "memorizar não é saber: a técnica entra em abilities.techniques com source 'grimorio:<name>' só se está no grimoire (GRIMOIRE_UNKNOWN), e sai de um marco de treino da arte dela (conta como o gasto 'treino:<arte>', progression.json#training_clock.spend), sem tutor e no tempo normal; é o manual que o tutor daria (progression.json#tutor.tutor_bonus). Técnica acima do rank do portador naquela arte segue a regra de toda técnica nova",
  "control": "efeito de controle é o que muda a pessoa sem ser dano: controla, prende, sela, encanta, muda o corpo, a mente, o nome ou o poder (no cânone, o Ichimonji corta nome e poder pela metade). A entrada do grimoire ganha control: true. Com understood_control_immune, a primeira aplicação pega; depois de entendida (já no grimoire), a mesma técnica, de quem for, não afeta mais o portador: o turno que a aplica nele é recusado (GRIMOIRE_CONTROL_IMMUNE). O que já estava nele quando entendeu fica até algo o tirar (o Auswählen do Dante tira)",
  "intransferable": "poder de outra obra continua sem réplica no mundo (origins.json#origins.heritage.intransferable): isto é o portador aprendendo o que viu, não o mundo aprendendo o dele"}
```

### Passo 2 — engine do Grimório (o Dev decide o como)

1. **`abilities.grimoire[]`** na ficha:
   - o `append` confere que o portador tem `memorize_on_sight` (`GRIMOIRE_NO_TRAIT`) e que o `event` existe, com o
     portador em `witnesses` ou `actors` e `from` em `actors` (`GRIMOIRE_UNSEEN`);
   - sem `memorize_unseen`, o Mestre só grava o que a cena mostrou inteiro (o engine não tem como saber o que foi rápido;
     o Mestre atesta).
2. **Aprender:**
   - técnica com `source: "grimorio:<name>"` exige a entrada (`GRIMOIRE_UNKNOWN`);
   - a técnica baixa 1 marco pendente da arte, como a de `source: "treino:<arte>"`
     (`TRAINING_SPEND`/`TRAINING_CLOCK`).
3. **Imunidade ao controle entendido:**
   - uma op que aplica condição ou corte de poder no portador de `understood_control_immune` (append em `conditions`,
     inc negativo em atributo ou rank, por uma técnica que está no grimoire dele com `control: true`) recusa com
     `GRIMOIRE_CONTROL_IMMUNE`;
   - a técnica sai do `reason` ou do `source` da op. O Dev escolhe a marca, por exemplo `reason 'tecnica:<name>'`, e a
     documenta;
   - a mensagem diz que a narração mostra o efeito escorregando nele, sem pegar.
4. **Aviso barato no `turn new`:** com o portador em cena, uma linha 📖 lembra que técnica nova usada diante dele entra no
   grimoire no mesmo turno (`rules/origins.json#grimoire`). Só quando o turno anterior teve `check` ou `attack` de
   outra pessoa: medir antes quantas vezes dispararia na dante e registrar.

### Passo 3 — engine e regra da Pernida

1. **Vocabulário** (`trait_mechanics`), uma chave nova:

   ```json
   "clones_on_cut": "true: a parte cortada vira cópia que dura a luta (combat.json#outside_powers.clones_on_cut)"
   ```

2. **`combat.json#outside_powers.clones_on_cut`:**

   ```json
   "clones_on_cut": {"source": "Bleach (Pernida: o dedo cortado vira cópia com todos os poderes, uma pupila só e sem a runa Hagal); recado nº 32 do Designer, decisão do autor 2026-11-07 ('dura a luta')",
     "rule": "o golpe que corta uma parte do portador (reason corte:<parte>, o GM atesta) cria uma cópia: ficha com clone_of: <id do portador>, a mesma ficha de poder (atributos, ranks, traços), PV cheio e a marca da cópia no appearance; entra em cena e no encontro na hora. A parte volta no portador (revives_at_zero: a ficha não ganha injuries). A cópia tem os mesmos traços, inclusive este. Quando o encontro fecha, toda cópia se desfaz: sai da cena e da ficha de quem está presente, com evento (CLONE_DISSOLVED)",
     "canon": "Bleach (Pernida contra Mayuri)"}
   ```

   O Dev decide como a cópia nasce (create a partir da ficha do portador ou ficha leve com `clone_of`) e como se desfaz.
   A cópia segue as regras de NPC do encontro: iniciativa, a vez de cada um, o menu da rodada.
3. **Fora da luta, o corte não faz cópia** (não há encontro para ela durar): a parte só volta.

### Passo 4 — as fichas da dante (OOC, pelo fluxo do DEV)

O Dev escreve o OOC, e o Mestre da mesa aplica num `meta.config`, sem narrativa e com menu null.

- **`pc_dante`, `grimorio_da_alma`:**
  - `effect`: `"memoriza todo feitiço e técnica que vê; aprender ainda exige treino, mas nunca falta o manual. Com o
    Vislumbre, memoriza também o que é rápido, escondido ou ia sair; controle que ele já entendeu não o afeta mais"`;
  - `mechanics`: `{"memorize_on_sight": true, "memorize_unseen": true, "understood_control_immune": true}`;
  - tirar o `narrative_only`;
  - `abilities.grimoire: []`, porque o Grimório nunca registrou nada. O Mestre não inventa entradas do passado. Se o
    jogador disser que o Dante viu algo nomeado antes, aí entra.
- **`npc_pernida`, `o_progresso`:** `mechanics` ganha `"revives_at_zero": true`, `"clones_on_cut": true` e, em `limits`,
  `{"id": "auswahlen", "kills": true, "only": "pc_dante", "means": "o Auswählen do Rei"}` (o mesmo do Gerard). O
  `corte_em_camadas` fica como está. O `effect` fica igual.
- **Rolf:** as técnicas do Deus do Norte do rank dele entram na ficha (`swordsmanship.json#techniques.deus_norte`), para
  haver o que o Grimório veja. Vale também para NPC com escola que lutar diante do Dante: a ficha nasce com as técnicas
  da escola até o rank dela. Se já houver aviso para isso, aponte; se não, o Dev mede quantos NPCs com escola não têm
  técnica nas duas mesas e diz se vale aviso.

### Passo 5 — testes

Cada um reprova no engine de hoje e passa depois. Mostre as duas execuções no registro.

- `append abilities.grimoire` sem o traço: `GRIMOIRE_NO_TRAIT`. Com o traço e sem evento visto: `GRIMOIRE_UNSEEN`. Com
  o evento certo: aplica;
- técnica `source: "grimorio:X"` sem a entrada: `GRIMOIRE_UNKNOWN`. Com a entrada e um marco pendente: aplica e baixa o
  pendente;
- condição de controle por técnica já entendida (`control: true`) no portador imune: `GRIMOIRE_CONTROL_IMMUNE`. A mesma
  técnica antes de entrar no grimoire: aplica;
- Pernida (fixture) com `revives_at_zero`: o golpe que a levaria a 0 a refaz ao máximo (`MIRACLE_REVIVES` sem o
  renasce);
- `corte:dedo` num encontro ativo: a cópia nasce com `clone_of`. Ao fechar o encontro: `CLONE_DISSOLVED` e ela sai;
- o limite `auswahlen` só vale com `pc_dante` agindo (`LIMIT_ONLY`), como o do Gerard (regressão).

Depois, a suíte inteira tem de dar `OK`. Registre o número de testes.

### Passo 6 — o Sankt Altar rouba o poder (ficha do Dante e engine)

**Por quê (medido):**

- Na ficha (`pc_dante`, `abilities.heritage`, "Sankt Altar"), o efeito é só contra-feitiço: "o feitiço ou a técnica de
  rank igual ou menor que o dele morre no ar e a mana vai para ele". Desde a abertura (T000001, T000003), ele nunca foi
  usado.
- **A causa está na gravação da sessão zero** (`gm/criacao/sessao0.md`, "Leituras da gravação"): "a Usurpação saiu (não
  está nas três dádivas) e o Sankt Altar ficou com o efeito contido". Foi uma leitura de quem gravou, não uma decisão do
  autor. O autor (07/11): "Ele rouba o poder, que o Ichibei fica de cabelo branco, porque perdeu o 'Preto'. Achei que já
  estivesse no RPG."
- **Cânone:** o Sankt Altar (Altar da Usurpação) põe cinco orbes de reishi sobre os dedos e forma o Zeichen em volta do
  alvo, que perde os poderes para Yhwach. Contra o Ichibei, ele toma o Preto, e o cabelo do Ichibei fica branco (cap. 608;
  ep. 392, "BLACK"). O princípio é o mesmo dos medalhões que roubam Bankai.

**a) Ficha do Dante** (OOC, no mesmo `meta.config` do Passo 4). O `effect` do Sankt Altar passa a:
`"cinco orbes em pentagrama sobre o alvo (no cânone, o Altar da Usurpação): toma o poder do alvo de rank igual ou menor
que o dele e o faz seu, e o alvo fica sem ele (o Ichibei perde o Preto e fica de cabelo branco); o feitiço ou a técnica no
ar morre, e a mana vai para ele"`.
O limite de rank é o que a ficha já tinha: nenhum limite novo.

**b) Vocabulário e regra** (o Dev escolhe o lugar: a herança tem `mechanics`?):

```json
"steals_power": "true: toma o poder do alvo (combat.json#outside_powers.steals_power)"
```

```json
"steals_power": {"source": "Bleach cap. 608, ep. 392 (Sankt Altar: o Ichibei perde o Preto e o cabelo fica branco); recado nº 32 do Designer, decisão do autor 2026-11-07",
  "rule": "no mesmo turno: o poder sai da ficha do alvo (traço, item de herança, técnica ou o rank de uma disciplina) e entra na do portador com source 'sankt_altar:<alvo>' e o event; o rank do poder tomado é igual ou menor que o do portador (acima: STEAL_ABOVE); tirar de um sem pôr no outro, ou o contrário, recusa (STEAL_HALF). O alvo perde até alguém devolver; o que é do portador pode repassar pelo dom que já tem (a Distribuição da Alma do Dante). A marca da perda vai para o appearance do alvo quando a cena a mostra",
  "canon": "Bleach cap. 608 (Ichibei)"}
```

**c) Teste:** tomar um traço de um alvo de rank menor aplica, e as duas fichas mudam no mesmo turno. Um alvo de rank
maior recusa com `STEAL_ABOVE`. Tirar sem pôr recusa com `STEAL_HALF`.

**d) Simulação** (soma no Passo 7): o Dante usa o Sankt Altar num NPC de teste com um dom próprio. O dom passa à ficha dele,
o NPC fica sem, e a prosa mostra a marca da perda.

### Passo 7 — simulação jogada

Numa cópia da dante, jogue e mostre o transcript:

1. O Rolf treina com o Gerard diante do Dante e usa o Roubo de Ritmo:
   - a entrada no grimoire;
   - semanas de treino até o marco;
   - a técnica entrando com `source: "grimorio:Roubo de Ritmo"`.
2. Um NPC de teste lança um controle (sela ou prende) no Dante:
   - a primeira vez pega e entra no grimoire com `control: true`;
   - a segunda vez é recusada com `GRIMOIRE_CONTROL_IMMUNE`, e a narração mostra o efeito escorregando nele.
3. A Pernida numa luta:
   - leva o golpe que a zeraria e se refaz;
   - um dedo cortado vira cópia, que luta uma rodada e se desfaz quando o encontro fecha.

### Passo 8 — fechar

Ao commitar a leva, registre no `dev/achados_feitos.md` "Grimório da Alma e regeneração da Pernida, recado nº 32 do
Designer", com o commit e as divergências.
