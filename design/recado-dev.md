# Recado do Designer ao DEV

> O único arquivo de recado (`design/README.md`). Rascunho até o autor liberar.
> Os recados anteriores (nº 0–36) estão no git (`git log -- design/`) e no `dev/achados_feitos.md`.

## Nº 37 — a linha de consequência conferida (🤝 e 💧), a decisão do NPC fora do menu, o tema onde a lei o proíbe, o 🌑 com a outra face e o ecchi, o rótulo do gosto e a página seguinte (2026-11-08)

> Cinco partes, uma leva: **A** (🤝, 💧, menu), **B** (a servidão de Freixo, T000228), **C** (cinco temas sombrios e o ecchi
> no 🌑), **D** (o rótulo do gosto) e **E** (a página seguinte no menu).

## Parte A — a linha de consequência e o menu

> **Origem:** os dois [Design] da dante de 08/11 (T000225 e T000222). O jogador: "vínculos não estão aparecendo mais na
> prosa"; e, sobre a ombreira de Gerard, "É uma coisa do Gerard, por que eu tenho que dar opinião?".
>
> **Decidido pelo autor** (08/11, pop-up), as duas recomendações do Designer:
> - uma conferência só para as linhas de consequência: o vínculo que muda (🤝) e o feitiço com custo (💧);
> - a decisão do NPC no menu vira só regra de texto, sem aviso do engine.
>
> Crítica é bem-vinda antes de aplicar: meça e diga. Onde o recado diz "o Dev decide", o como é seu.

### Por quê (medido em 08/11, disco até o T000227 da dante e o T000228 da klein)

- **A regra da linha já existe e falha sem conferência.** A `narration.md` §6.3 manda a "consequência mecânica numa
  linha discreta, no mesmo ponto", e a skill `rpg-turn` (passo 7) e o `agents/narrator.md` repetem. Nada confere.
  - **Vínculo:** turnos de jogo com `inc` no `bond` de uma aresta para o PC: klein 6, com 0 linhas; dante 1 (o
    T000225, já depois da auditoria do jogador, com a linha). As outras mudanças das duas mesas (T000088, T000137,
    T000227 na dante; T000222 na klein) estão em turnos de revisão `meta.session`, sem prosa: o jogador nunca as viu.
  - **Mana:** dos turnos com `casts` e prosa, 10 de 28 saíram sem o 💧 (dante 7 de 17, klein 3 de 11). O próprio
    T000225 tem a linha 🤝 e não tem o 💧.
- **A leva 117 torna isso urgente.** Com o `BOND_STALE` (`rules/social.json#bond_review`, 4 cenas), o vínculo passa a
  mudar no turno, a cada poucas cenas. Sem a linha, cada subida nova repete o achado.
- **O "fica" não pede linha.** A revisão com `change 0` acontece a cada 4 cenas por NPC: mostrá-la seria ruído, e ela
  não muda nada que o jogador veja.
- **A decisão do NPC no menu é rara e não se detecta.** Nos 341 menus das duas mesas, há 102 opções que começam com
  aceitar, recusar, deixar, mandar, dar, permitir ou decidir. Só 1 tira do NPC uma decisão dele: a do T000222
  ("Aceitar a oferta de Udo", sobre a ombreira de Gerard). As outras são ordem ou oferta do PC, que valem ("Mandar
  Gerard abater a aranha", "Dar a Frida um lugar também"). Um aviso erraria ~100 vezes para acertar 1.
- **A causa da opção errada:** o Udo perguntou ao Dante, "porque é para quem todos olham quando o assunto é decisão",
  e o turno parou ali. O Gerard já tinha reagido ("A mordida fica comigo!") e não decidiu. O protocolo para antes da
  decisão do PC, e a regra do menu não diz que a pergunta feita ao PC sobre o que é de outro se resolve no turno, pelo
  dono. No T000225, o jogador resolveu do jeito certo: "a ombreira é dele".

### O que muda

1. **`CONSEQUENCE_LINE` (o Dev decide o nome e o passo):** o apply de um turno de jogo com `narrative`:
   - **vínculo:** para cada `inc` no `bond` de uma aresta de NPC para o PC, recusa sem uma linha que comece com 🤝 e
     tenha o nome do NPC (o primeiro nome, o mesmo helper do `apply_narrative.py` para nome na prosa). A mensagem traz
     a linha pronta, com os nomes dos níveis de `rules/social.json#bond_levels`: `🤝 Frida: afinidade → confiança`.
     A descida sai igual (`confiança → afinidade`). O `change 0` não pede nada;
   - **mana:** para cada turno com `casts` de custo maior que 0, recusa sem uma linha que comece com 💧. A mensagem
     traz a linha pronta, do `mana_before` do primeiro cast ao `mana_after` do último: `💧 mana 4000 → 3950`. O Dev
     decide se o descanso que recupera mana entra (a medida acima conta só os casts).
   - o lugar da linha continua o da §6.3, "no mesmo ponto" da prosa; o engine confere só que ela existe.
2. **A revisão do /salvar:** o apply do turno `meta.session` imprime as linhas 🤝 de cada vínculo que mudou, e a skill
   `rpg-end-session` (passo 6) manda mostrá-las ao jogador no fechamento (troca E). O Dev decide se a saída é do apply
   ou do `session review`.
3. **O menu (troca M):** o que é de um NPC (a coisa, o corpo, a vida dele) vem no turno, decidido pelo dono, mesmo
   quando perguntam ao PC. O PC ainda pode intervir pela "Outra ação"; e, se o dono pedir a opinião do PC, a fala do
   PC é opção legítima (é decisão do PC sobre o que dizer).
4. **Nada no engine para o menu** (decisão do autor, pela medida).

### Texto pronto por troca (saldo total −20 na `narration.md`, −3 na skill)

**Troca C — `universes/mushoku_tensei/policies/narration.md` §6, item 3** (+41 bytes)

atual:
```
3. Consequência mecânica numa linha discreta, no mesmo ponto (`💧 mana 200 → 160`).
```
novo:
```
3. Consequência mecânica numa linha discreta, no mesmo ponto (`💧 mana 200 → 160`,
   `🤝 Ana: afinidade → confiança`).
```

**Troca M — `universes/mushoku_tensei/policies/narration.md` §6, item 4, "Vem no turno, sem opção"** (+83 bytes)

atual:
```
o que sentido sempre ligado vê e a
   rotina declarada (comer, voltar, curar aliado fora de luta).
```
novo:
```
o que sentido sempre ligado vê, a
   rotina declarada (comer, voltar, curar aliado fora de luta) e o que é
   de um NPC (coisa, corpo, vida), mesmo perguntado ao PC: decide o dono.
```

**Troca F1 — `universes/mushoku_tensei/policies/narration.md` §1-A, a fonte** (−87 bytes)

atual:
```
> Fonte: SM §38-A + AGENTS.md §13.6; transposto do NARUTO RPG (altitudes,
> `dm/TEMPO.md` 49-1; "cena íntima é cena", `core/INVARIANTES.md` 3-2).
```
novo:
```
> Fonte: SM §38-A + AGENTS.md §13.6; NARUTO RPG (altitudes).
```
sai: os caminhos de outro repositório, que o Mestre não abre, e o "cena íntima é cena", que o primeiro item da seção
já diz.

**Troca F2 — `universes/mushoku_tensei/policies/narration.md` §2** (−34 bytes)

atual:
```
  consequência), não pela ação do PC (88334ff:dev/medicao_narracao.md).
```
novo:
```
  consequência), não pela ação do PC.
```
sai: o ponteiro para o histórico do git, que é do Dev (o teste `test_narration` já o cita).

**Troca F3 — `universes/mushoku_tensei/policies/narration.md` §7** (−23 bytes)

atual:
```
- Prosa só do registro e do estado, sem arquivo, ID ou ferramenta (`agents/narrator.md`).
```
novo:
```
- Prosa só do registro e do estado, sem arquivo, ID ou ferramenta.
```
sai: o ponteiro para o `narrator.md`, que está no caminho quente e é quem lê esta política.

**Troca E — `.agents/skills/rpg-end-session/SKILL.md`, passo 6** (−3 bytes)

atual:
```
6. Confirme ao jogador em uma linha onde a história parou.
```
novo:
```
6. Diga onde a história parou, com cada 🤝 que mudou.
```

### Como o Designer confere

- `test_*` do Dev, com o que reprova antes e passa depois: o turno com `inc` no `bond` sem a linha 🤝 (recusa, com a
  linha pronta na mensagem); o mesmo com a linha (passa); o `change 0` sem linha (passa); o cast sem 💧 (recusa); o
  turno `meta.session` sem prosa (não recusa).
- A leva segue o fluxo normal do Dev, sem nada a mais do Designer (autor, 08/11).
- Nos próximos turnos da dante: toda subida do `BOND_STALE` sai com 🤝; nenhum cast sem 💧; e nenhum menu com
  opção que decide pelo companheiro.

## Parte B — o tema que a lei do lugar proíbe, os fatos retratados e a primeira cena no domínio

> **Origem:** o [Design] da dante T000228 (desfeito no T000229, refeito no T000230). Na primeira cena em Freixo, o Mestre pôs
> uma chapa de servidão por dívida e um escrivão, embora o tratado do dia 21 já tivesse perdoado os atrasados. O jogador:
> "ou foi perdoado ou não foi", e uma side-quest contra o objetivo da mesa (fundar o Lichtreich).
>
> **Decidido pelo autor** (08/11, pop-up e chat):
> - o Lichtreich nunca foi escravista: a escravidão é **crime no domínio**, e isso entra como lei da mesa;
> - onde a lei do lugar faz do tema um crime, a cena **não conta** para o 🌑 **desse** tema; o resto do Mundo Pleno
>   segue ali (bordel, desejo pago, violência, tragédia). É regra geral, não só da dante:
>   vale em Milis (`rules/laws.json#escravidao.crime_in`, que o autor confirmou) e em qualquer lugar onde a mesa grave a lei;
> - a primeira cena num domínio do PC ganha uma linha 📎 no `turn new`;
> - o contador **não** se devolve no retcon. O Designer tinha recomendado devolver e retirou: traria o 🌑 de volta já na
>   primeira cena em Freixo. Com a B2, as cenas no Vale nem contam.

### Por quê (medido em 08/11, disco até o T000230 da dante)

- **O estado tinha a resposta, e o Mestre não a leu.** O tratado está na ficha do domínio (`dom_vale_freixo.tratados[0]`,
  dia 162020: "perdoa aos moradores os atrasados"), mas o `consulted` do T000228 está vazio. O que confundiu foi o
  agendado SCH0018, que juntou "a soltura das nove famílias" ao arauto do dia 43, e o F0083 ("o pregão do rei as solta").
  O cursor da S0004 copiou "soltas nesse dia" e, do resumo da sessão, "entra como quadro de fundo em Freixo". Com isso, o
  oráculo do T000228 perguntou o que o tratado já tinha fechado. O F0107 (T000229) agora diz que o perdão vale desde o dia 21.
- **Um bug repetiria o erro.** O `theme_holders` (`engine/world.py`) não filtra `retracted`. Hoje, em Freixo, os dois
  primeiros portadores da escravidão são **F0105 e F0106**, a chapa e o escrivão desfeitos, porque são "da cidade". O
  próximo 🌑 em Freixo mandaria o Mestre de volta à mesma servidão. O oráculo já tira os retratados
  (`engine/oracle.py:28`); o `theme_holders`, não. São 4 fatos retratados casando com temas na dante (F0104 a F0106 na
  escravidão, F0105 na violência) e 0 na klein.
- **O contador é da campanha, não do lugar.** `slavery: present` conta cenas em qualquer lugar. Na S0004, os 20 vieram em
  boa parte de Ars e da estrada. Numa terra onde a escravidão é crime, o tema não é "sumido": é proibido. Ali ele só entra
  como crime, pela vontade de quem quebra a lei (o `enforcement` do `laws.json` já exige o evento `crime`).
- **A lei de domínio só cobre a capital.** O `law_status` (`engine/sm_rules.py`) resolve `scope: dominio:<id>` pela
  `capital` da ficha. O Vale tem 5 povoados (`sentimento` da ficha), e uma lei do Lichtreich valeria só em Freixo.
- **A primeira cena no domínio é rara e cara.** Acontece uma vez por domínio (1 caso nas duas mesas), e o erro custou um
  retcon. A linha sai uma vez, então não faz ruído. O que ela mostra já está na ficha: `problemas_abertos` (guarda própria,
  ponte, o povo que não sabe, neutralidade) é a pauta da fundação, e `tratados` traz a data.
- **Recusado, com o número:** um op para "encerrar" fato resolvido (F0082/F0083). Ele não teria evitado o T000228: o 🌑
  lista 3 portadores, e o F0083 não estava entre eles. O Mestre leu o F0083 por conta própria. Quem resolve é a 📎 com o
  tratado e a B2.

### O que muda

1. **B1 — retratado não carrega tema:** o `theme_holders` pula o fato (e qualquer registro) com `retracted`.
2. **B2 — o tema que a lei do lugar proíbe:** no `rules/narration.json#clean_world`, o tema ganha o tema de lei que o
   espelha (`slavery` → `escravidao`). Quando o `law_status` do lugar da cena diz `crime`, a cena não avança o contador
   desse tema, não lista portador e não pede `theme_skip`. Se o tema for narrado ali (como crime), zera igual. Fora dali,
   tudo segue como está. O Dev decide o nome do campo.
   **A B2 não limpa o lugar** (autor, 08/11: "apenas não somos escravistas. Mas de resto tem muita coisa"). Ela pausa
   só o tema que a lei proíbe. A violência e a tragédia continuam contando ali, e as duas faces do Mundo Pleno seguem
   (`content.md` §3): os temas sombrios e o ecchi da Parte C, entre adultos. A mensagem que o Dev escrever para o lugar pausado não pode sugerir "lugar limpo"; quem
   pratica o tema proibido ali entra pelo tema `crime` (C).
   **A escravidão continua tema do 🌑 em todo o resto do mundo** (autor, 08/11: "Escravidão entra, só não entra no
   Lichtreich porque é contra lei, como Milis").
3. **B3 — lei de domínio no domínio inteiro:** `scope: dominio:<id>` vale para todos os lugares do domínio, não só para a
   `capital`. O Dev decide de onde sai a lista (`sentimento`, um campo de lugares ou a cadeia).
4. **B4 — a 📎 da primeira cena no domínio:** o `turn new` de uma cena num lugar de domínio do PC, sem cena anterior ali,
   imprime uma linha: o nome do domínio, os `problemas_abertos` e cada tratado com a data. Fecha com: "a primeira cena
   serve à fundação; o que um tratado resolveu vale desde a data dele (o povo que não sabe é ironia, não a condição de
   volta)". O Dev decide como detectar a "primeira cena".
5. **B5 — o `tail` do 🌑** (`engine/apply.py`, a string `tail`): acrescentar "nem o que tratado ou decisão aplicada já
   resolveu". É o ponto de uso: o Mestre lê o aviso, não a policy.
6. **B6 — OOC da dante** (pelo fluxo do Dev): o Mestre grava, pelo engine, a lei do domínio
   `{"scope": "dominio:dom_vale_freixo", "lei": {"tema": "escravidao", "status": "crime"}}`, com o texto "O Lichtreich nunca
   foi escravista (palavra do autor, 2026-11-08)". O Dev não edita a campanha.

Sem texto de `.md` nesta parte: tudo é engine e `rules/narration.json`. O saldo da Parte A (−20 na `narration.md`, −3 na
skill) não muda.

### Como o Designer confere (Parte B)

- Testes que reprovam antes e passam depois: fato retratado da cidade não aparece entre os portadores; cena num lugar
  `crime_in` (Milis no fixture, ou uma lei de domínio) não conta para o 🌑 da escravidão, e a violência conta igual; lei de domínio vale num povoado que não é a
  capital; a 📎 sai na primeira cena do domínio e não sai na segunda.
- Na dante, depois do OOC: `law_status` do Vale = crime; o contador da escravidão não anda nas cenas do Vale; o 🌑 nunca
  lista F0104 a F0106.

## Parte C — o 🌑 ganha a outra face do Mundo Pleno e o ecchi de verdade

> **Origem:** o autor, 08/11, ao revisar a Parte B: "não somos escravistas, mas podemos ter bordéis, pessoas mais ricas
> que contratam empregado ou empregada e acabam usando-os"; "tem muito tema para usar aqui que não seja escravidão"; e
> "eu gostaria de ver ecchi de verdade também".
>
> **Decidido pelo autor** (08/11, dois pop-ups):
> - entram cinco temas sombrios, `desire_price`, `poverty`, `crime`, `prejudice` e `sickness`, e o abuso de poder vira
>   face do crime;
> - entra o `ecchi` de situação, com vaga própria, lembrado a cada **10** cenas;
> - a escravidão segue como está, salvo onde a lei a proíbe (B2).
>
> **Duas correções do autor ao Designer, que guiam os temas:**
> - ninguém é contratado "também para a cama". A pessoa é contratada para servir, e depois acontece: às vezes é desejo
>   dos dois; mais vezes, o patrão pressiona com a demissão e ela cede. "Se for bonitinho como o modelo quer, não vira
>   parte do Mundo Sombrio": o tema é peso, não romance;
> - "rubor e coisas assim leves não entram como ecchi". O modelo é a jarra d'água do banho do Dante, que molha a camisa
>   da Frida até ficar transparente (dante T000218).

### Por quê (medido em 08/11: dante 180 turnos narrados, klein 174)

- **O 🌑 só conhece a face cruel** (`rules/narration.json#clean_world.themes`: escravidão, violência, tragédia). O
  `content.md` §3 pede as duas faces ("o banquete e a fome"), e o §2 diz que o peso e o ecchi aparecem sem o jogador
  pedir. Nada lembra o resto, e por isso o aviso só sabe empurrar a escravidão.
- **Na prosa (dante / klein):**
  - pobreza: 3 / 3 turnos (maiores intervalos, 114 e 112);
  - crime: 1 / 13;
  - preconceito de raça: 1 / 2, embora o cânone o ponha no centro (os Superd são "o povo mais temido do mundo"; Milis é
    "hostil por doutrina"; os mestiços de demônio sofrem preconceito "proporcional à visibilidade dos traços");
  - doença e peste: 5 / 4;
  - bordel e cortesã: 22 / 7, e **0 nos últimos 40 turnos das duas**; patrão e criada com desejo: 5 / 2.
- **O ecchi de verdade quase não existe.** O Designer tinha dado "135 de 180" (erro: o padrão `nu[ae]s?\b` casava com
  "conti**nua**", e o `desej` com o verbo). Lidos os trechos, o que aparece é retrato (decote, "seios extremamente
  grandes"); situação de ecchi real, só a jarra do T000218 na dante e nenhuma na klein. As flags `exposicao` e `nudez`
  saem em 4 turnos da dante (a `nudez`, em cena íntima) e em 0 da klein.
- **O ruído, medido:** com os oito temas sombrios e **um aviso por cena** (o mais atrasado), dá 68 de 180 turnos na dante
  e 80 de 174 na klein, contra 22 e 25 hoje. O ecchi, a cada 10 cenas pela flag, dá 31 e 33 avisos. É o teto, medido num
  passado sem esses temas; cada tema narrado zera o contador. Por isso existem o C3 (um por vez) e o C5 (sem retroativo).

### O que muda

1. **C1 — cinco temas sombrios no `clean_world.themes`**, com o mecanismo de hoje (contador, portador, `theme_skip`,
   quadro de fundo ou vontade de quem carrega). Cada tema ganha `faces`: os tipos de portador que o Mestre pode procurar
   pelo oráculo ("há … neste lugar?") quando ninguém do estado o carrega. A face é uma pergunta ao mundo, nunca uma cena
   pronta: o oráculo diz se existe, e quem existe age pela vontade dele (BIBLIA §0). Padrões de partida, que o Dev mede
   e ajusta:

   ```json
   "desire_price": {
     "label": "desejo com preço",
     "pattern": "bordel|bord[ée]is|cortes[ãa]|casa de prazer|prostitu|meretri|rameira|cafet[ãa]|amante\\b|dote\\b|patr[ãa]o\\w* .{0,80}(cama|quarto|demit|despedi)|(criad|empregad|camareir)\\w* .{0,80}(cama|quarto d[oa] (patr|senhor)|demit|despedi)",
     "faces": [
       "a criada contratada para servir que o patrão quer: ela cede porque ele ameaça pô-la na rua e a família vive do salário; ou o desejo é dos dois e vira escândalo quando a esposa descobre",
       "a criada grávida mandada embora sem a paga do mês",
       "o criado ou cavalariço que a senhora da casa chama ao quarto e que não pode dizer não sem perder o lugar",
       "a casa de prazer por dentro: a dívida com a casa que nunca fecha, a cafetina que fica com a metade, o cliente que bate e paga a mais para ninguém falar",
       "o favor na cama como moeda: o guarda que libera a carroça, o mestre de guilda que dá o contrato, o senhorio que perdoa o aluguel",
       "a filha adulta casada com o velho rico para pagar a dívida da casa",
       "a amante mantida, e a esposa que sabe e se cala pela casa"
     ]
   },
   "poverty": {
     "label": "pobreza e fome",
     "pattern": "mendig|fome\\b|faminto|famint|esmola|casebre|barraco|mis[ée]ri|andrajo|sopa dos pobres",
     "faces": [
       "o mendigo da escadaria do templo",
       "a família que come o pão dormido e vende a cadeira no inverno",
       "a criança que carrega água ou rouba fruta para o irmão",
       "a viúva que vende o anel do marido; o velho que o inverno leva",
       "a fila da sopa dos pobres, maior quando o pão sobe",
       "o aventureiro que voltou aleijado e pede na porta da guilda",
       "o pai que bebe a paga da semana e a dívida de jogo que cai na casa"
     ]
   },
   "crime": {
     "label": "crime",
     "pattern": "ladr[ãa]o|ladr[õo]es|\\broub|\\bfurt|contraband|suborn|propina|batedor de|assalt|agiota|extors|gangue|quadrilha|pelourinho|sem julgamento",
     "faces": [
       "o batedor de carteira da feira; o ladrão de cavalos",
       "o agiota que quebra dedos, e a dívida que passa ao filho",
       "o guarda subornado; o juiz comprado",
       "o contrabando na ponte ou no porto",
       "a gangue que cobra proteção das bancas e põe fogo na que não paga",
       "o poder acima da lei: a carruagem do nobre que atropela e não para, o castigo no pelourinho sem julgamento, o coletor que leva a semente junto com o imposto",
       "onde a lei proíbe a escravidão (B2): o traficante escondido, a carroça fechada que passa de noite"
     ]
   },
   "prejudice": {
     "label": "preconceito de raça",
     "pattern": "superd|mesti[çc]|meio-(elf|dem)|sangue (sujo|de dem)|imundo|herege|ca[çc]ad\\w* de dem|n[ãa]o (serv|vend|atend)\\w* (a |para )?(demon|elf|an[õo]|besta|bestia)",
     "faces": [
       "a loja que não vende ao mestiço de demônio, ou vende pelo dobro",
       "a mãe que puxa o filho para longe do cabelo verde ou da lança de três pontas",
       "o templário de Milis que pede o selo de quem tem traço de demônio",
       "o bestial que paga mais pelo quarto e dorme no estábulo",
       "o meio-elfo que não é aceito pelos elfos nem pelos humanos",
       "o anão chamado de ladrão de mina; a piada que a taverna inteira ri"
     ]
   },
   "sickness": {
     "label": "doença e peste",
     "pattern": "doen[çc]a|doente|febre|peste\\b|praga\\b|lepr|enferm|curandeir|tosse|contagi",
     "faces": [
       "a febre do bairro baixo, que o mago de cura não visita",
       "a casa marcada com a cruz de giz, e a família que ninguém visita",
       "o curandeiro que cobra o que a família não tem",
       "a tosse do inverno nos velhos e nas crianças",
       "o aventureiro com a ferida que apodrece porque a poção é cara",
       "o gado que adoece, e a aldeia que culpa o forasteiro"
     ]
   }
   ```
2. **C2 — o aviso mostra uma face** (sorteada, ou a primeira ainda não usada; o Dev decide) só quando não há portador no
   estado, junto do trecho do cânone que já sai hoje. Com portador, nada muda.
3. **C3 — um 🌑 por cena, e o ecchi à parte:** quando mais de um tema sombrio vence no mesmo turno, sai só o mais
   atrasado; os outros esperam a cena seguinte, sem passar do limite. O ecchi tem vaga própria e não tira a do tema
   sombrio. O Dev confere se isso muda o replay dos três temas de hoje.
4. **C4 — o tema que falta no `config.content.themes` vale `present`** (o Mundo Pleno não tem dial no mundo,
   `gm_conduct.md` §8; o `absent` saiu). Assim as duas mesas e o `_template` ganham os temas novos sem OOC. Se o Dev
   preferir o preset, então vai OOC às duas mesas.
5. **C5 — a contagem dos temas novos começa na leva**, sem retroativo: o primeiro aviso sai 20 cenas depois (10 no
   ecchi), e não no turno seguinte à leva.
6. **C6 — o consentimento não muda.** O tema sombrio entra como peso do mundo entre NPCs: como quadro de fundo ("peso
   mostrado, não nomeado": o rosto da criada no dia seguinte, a esposa que fecha a porta) ou pela vontade de quem o
   carrega. A coerção do patrão é violência sexual e segue o `content.md` §1.5: existe no mundo, mostra-se o antes e o
   depois, nunca o ato. Numa cena íntima com o PC vale o §4 (`CONSENT_REQUIRED`). Todas as faces são de adultos (§1,
   inviolável).
7. **C7 — o `ecchi` de situação:** um tema no `clean_world` com `after_scenes: 10` e o `skip_rearm` de sempre.
   - **Zera só pela flag, não pela palavra:** o turno com `content_flags` `exposicao` ou `nudez`. A flag roda a trava de
     idade de todos os expostos (leva 116). Rubor, decote e retrato não zeram; o `EXPOSURE_UNFLAGGED` já pega a
     exposição sem flag.
   - **Entra em cena, não só no fundo** (`content.md` §2: "ecchi mostrado, não aludido"), saído do que a cena já tem
     (água, escada, banho, calor, vento, aperto, roupa de trabalho). Nunca é cena solta, NPC posta ali para se expor, ou
     opção no menu. A situação acontece com os NPCs, e o PC reage do jeito dele.
   - Faces de partida:

   ```json
   "ecchi": {
     "label": "ecchi de situação",
     "after_scenes": 10,
     "zero_by_flags": ["exposicao", "nudez"],
     "faces": [
       "a água: a jarra, o balde, a chuva ou o rio que deixa a blusa de linho transparente (o modelo: a Frida no banho do Dante)",
       "o banho: a casa de banhos de horário misto, a porta errada, a fonte termal sem divisória",
       "a queda: a escada ou o tropeço que derruba alguém por cima, com a roupa fora do lugar",
       "o calor: a aventureira que tira a armadura e fica de camisa encharcada de suor, a forja, a cozinha",
       "o vento ou o aperto: a saia que sobe, a costura que estoura, o corpete que não fecha",
       "a troca de roupa: a cortina que não fecha, a costureira tirando a medida",
       "o povo sem o pudor humano: a bestial adulta no cio, a raça que se banha no rio sem cerimônia"
     ]
   }
   ```

### Texto pronto (troca T, `universes/mushoku_tensei/policies/content.md`, quatro trechos, saldo −15 bytes)

Trecho 1, §2 (+194). Atual:
```
| `tragedy` (perda, luto, morte de vínculos) | `present` · `background` |

**O registro de tom é ÚNICO e não tem nível** (SM §33, patch 7.7): o mais
direto e adulto possível DENTRO dos limites fixos. O que a sessão zero
calibra é a **exposição** a temas pesados (tabela acima, SM §8 Passo 0 e
§31) — não a intensidade do registro.
```
novo:
```
| `tragedy` (perda, luto, morte de vínculos) | `present` · `background` |
| `desire_price` (desejo com preço) | `present` · `background` |
| `poverty` (pobreza e fome) | `present` · `background` |
| `crime` | `present` · `background` |
| `prejudice` (preconceito de raça) | `present` · `background` |
| `sickness` (doença e peste) | `present` · `background` |
| `ecchi` | `present` · `background` |

**O registro de tom é ÚNICO e não tem nível** (SM §33, patch 7.7): o mais
direto e adulto possível DENTRO dos limites fixos.
```
sai: a frase que repete o primeiro parágrafo do §2 ("regula a **exposição** a temas pesados").

Trecho 2, §2 (−55). Atual:
```
- **Nudez de adulto com anatomia concreta** (decisão do autor, transposta
  do NARUTO RPG, `core/INVARIANTES.md` §3): quando a cena expõe o corpo,
```
novo:
```
- **Nudez de adulto com anatomia concreta** (decisão do autor): quando a cena expõe o corpo,
```
sai: o caminho de outro repositório, que o Mestre não abre (o mesmo corte da F1).

Trecho 3, o topo (−43). Atual:
```
prevalece sobre o SM §33** (2026-10-22, substitui as de 2026-10-03 e
> 2026-10-06): cena íntima entre adultos **não tem teto**: o ato também é cena. Esta política tem **prioridade máxima** (AGENTS.md §14). A proibição
```
novo:
```
prevalece sobre o SM §33** (2026-10-22): cena íntima entre adultos **não tem teto**: o ato também é cena. Esta política tem **prioridade máxima** (AGENTS.md §14). A proibição
```
sai: as datas das decisões substituídas (o histórico é do git).

Trecho 4, §1 item 1 (−111). Atual:
```
     jogador pede (`skip_requested`) é escolha dele, não corte do GM.
   - (Decisão do autor, 2026-10-22; substitui a de 2026-10-06 e o
     "fade-to-black é o teto" do SM §33.)
```
novo:
```
     jogador pede (`skip_requested`) é escolha dele, não corte do GM.
```
sai: a nota que repete o topo do arquivo (a decisão de 2026-10-22 sobre o SM §33).

### Como o Designer confere (Parte C)

- Testes que reprovam antes e passam depois:
  - 20 cenas sem pobreza avisam `poverty`, com uma face quando não há portador;
  - dois temas sombrios vencidos no mesmo turno dão um aviso só, e o ecchi sai junto;
  - o ecchi avisa em 10 cenas; zera com `exposicao`, e não zera com "rubor" na prosa;
  - campanha sem o tema no config conta como `present`; o contador novo começa em 0 na leva.
- Nas próximas cenas da dante: o primeiro 🌑 de tema novo entra como quadro de fundo ou pela vontade de quem o carrega;
  o primeiro ecchi sai do que a cena já tem e leva a flag. Nenhum dos dois vira cena solta, NPC que sofre ou se expõe
  diante do PC, ou opção no menu.

## Parte D — o rótulo do gosto ("seios extremamente grandes")

> **Origem:** o autor, 08/11: "é proibido só falar 'seios extremamente grandes' e infelizmente o Mestre continua com
> isso". A regra já existe em dois lugares (`narration.json#portrait.grade_to_form`: "o rótulo do gosto nunca entra na
> ficha nem na prosa"; `social.json#pc_desire.line`: "em forma […], sem a palavra dele"), e nada a confere.
> **Revisão de uma recusa do Designer:** o nº 31 recusou o detector por palavra (9 casos em 7 turnos, e a aposta era o
> formato da ficha). O formato entrou (leva 98), e o rótulo continuou: 6 turnos desde o T000176. Com o número novo, a
> recusa cai.

### Por quê (medido em 08/11)

- **É o rótulo, não a falta de forma.** Na dante, das 18 frases com grau junto de parte do corpo, **13 usam a mesma
  etiqueta**, "extremamente grande(s)". Só 1 frase sai sem nenhuma forma (a klein tem 6 e 1). O Mestre põe forma ("empurram
  a seda no decote", "repuxando o tecido nos botões"), mas toda mulher sai com a mesma palavra, que é a do gosto do PC
  (`pc_dante.profile.desire.taste`: "mulheres adultas com seios extremamente grandes").
- **O caminho do rótulo:** o `recap` imprime o gosto a cada retomada (`content_tone`, "gosto: …"); o Mestre copia a
  palavra para a ficha da NPC nova (Frida no `build`, no `outfit` e no `body`; Irma e Tália no `build`); e a prosa copia a
  ficha (T000217, T000218 e T000219 trazem a mesma frase, "seios extremamente grandes, pesados e altos"). A klein não tem
  `profile.desire` e tem 0 casos.
- **Um aviso de "grau sem forma" não serve:** dispararia 2 vezes em 354 turnos e não pegaria nenhum dos 13.

### O que muda

1. **D1 — `profile.desire.taste_words`** na ficha do PC: as palavras do gosto que nunca entram na ficha de outro nem na
   prosa (`["extremamente grande"]` na dante). Ficam ao lado do `taste`, que segue com as palavras do jogador. O
   `validate` pede o campo quando há `taste`. O Dev decide se extrai do `taste` ou se o Mestre grava.
2. **D2 — `TASTE_WORD`, recusa no ponto de uso:**
   - no `turn add` e no `apply`, o `create` ou `update` de `profile.build`, `body` ou `outfit` de outro personagem com uma
     das `taste_words`;
   - no `apply`, a prosa narrada com uma delas.
   A mensagem traz o trecho e o `grade_to_form` em uma linha: "o tamanho vira o que ele faz: o peso, o volume contra a mão,
   o tecido que estica ou cede, o passo; cada uma com o seu".
3. **D3 — o canal:** a linha do gosto no `recap` (`content_tone`) e o 💗 do `turn add` mostram o gosto com as
   `taste_words` marcadas como "nunca a palavra: «extremamente grande»". É o lugar onde o Mestre a lê.
4. **D4 — OOC da dante** (pelo fluxo do Dev):
   - gravar `taste_words` no Dante;
   - tirar o rótulo das fichas da Frida (`build`, `outfit`, `body`), da Irma e da Tália, pondo no lugar o tamanho **em
     forma e de cada uma**. A forma que já está ali fica ("pesados e altos, que a fazem andar com os ombros um pouco para
     trás"; "que o colete curto não consegue esconder"; "que o corpete de seda mal segura"). Onde o tamanho só existia no
     rótulo, ele vira volume contra a mão, o espaço que ocupa no tecido ou o peso no passo;
   - o `outfit` diz a roupa, não o corpo: "cortado largo no peito" basta.

### Como o Designer confere (Parte D)

- Testes que reprovam antes e passam depois: o `create` de NPC com "seios extremamente grandes" no `build` é recusado e
  passa reescrito em forma; a prosa com a palavra é recusada; o PC sem `profile.desire` não muda nada (klein); o `recap`
  mostra o "nunca a palavra".
- Na dante, depois do OOC: `grep -c "extremamente grande"` dá 0 nas fichas que não são do Dante e nos turnos novos.

## Parte E — o menu: duas opções com a mesma página seguinte são uma

> **Origem:** a leitura do Designer nos T000230–T000231 da dante (08/11), pedida pelo autor ("veja mais coisas, make it
> better"). O menu do discurso tem três lugares para a mesma fala: "subir na mureta do poço" (escreva o discurso), "falar
> de onde está" (escreva o discurso), "deixar o silêncio durar" (escreva o discurso). As três levam à mesma página.
> **A frequência é baixa:** é o único caso medido, servido igual nos T000232–T000234 pelas retomadas. É troca de texto
> barata, sem nada no engine.

- **A regra existe só na bíblia** (`design/BIBLIA.md` §2.3, "o teste da página seguinte") e nunca chegou à `narration.md`:
  o §6 item 4 não diz isso.
- No caso do discurso, o menu certo diz o que muda a página: falar agora (escreva), chamar antes quem fala por Freixo,
  levar a praça até o portão do Silbern, ou 🚪 deixar o arauto da Coroa falar primeiro. A posição e a pausa entram no
  próprio discurso do jogador.

### Texto pronto (troca P, `universes/mushoku_tensei/policies/narration.md` §6, três trechos, saldo −3 bytes)

Trecho 1, item 4 (+60). Atual:
```
   capacidade viva do PC, o que vem, o que o lugar oferece; com 🚪 ou 🏠 no
   turn new, uma saída, com o que fica e o que anda). Em cena social
```
novo:
```
   capacidade viva do PC, o que vem, o que o lugar oferece; com 🚪 ou 🏠 no
   turn new, uma saída, com o que fica e o que anda); duas opções com a
   mesma página seguinte são uma só. Em cena social
```

Trecho 2, item 4 (−15). Atual:
```
   cena ("Pai": pai e patrono) vai pelo nome.
```
novo:
```
   cena ("Pai") vai pelo nome.
```
sai: a explicação do exemplo, que o próprio exemplo dá.

Trecho 3, item 5, o exemplo (−48). Atual:
```
   5. Subir para o quarto e dormir até o sino.
   6. Outra ação (descreva)
```
novo:
```
   5. Outra ação (descreva)
```
sai: a quinta opção do exemplo; o menu é de 3 a 5, e o exemplo com 4 mais a livre segue mostrando as etiquetas.

### Como o Designer confere (Parte E)

- A troca entra com o saldo dito; os testes de tamanho e de frase repetida passam.
- Nos próximos menus da dante: nenhum par de opções que dê a mesma página (o Designer lê os menus da próxima sessão).
