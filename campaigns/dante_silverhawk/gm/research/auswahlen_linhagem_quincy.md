# Auswählen e Linhagem Quincy: pesquisa de cânone, lacunas na ficha e proposta de regra de mesa

> Grok Bot, 2026-10-23, a pedido do Daniel ("o Auswählen faz mais coisas: deixa o Schutzstaffel renascer e deixa
> extremamente mais forte, inclusive o próprio Yhwach"). **Nada aqui foi aplicado.** É pesquisa e proposta: a ficha
> (`entities/characters/pc_dante.json`) e o estado da campanha não foram tocados. **Só vale para esta campanha
> (`dante_silverhawk`). É regra de mesa, não regra do sistema.**
>
> Fontes: Bleach Wiki (fandom), que cita capítulo e página do mangá e episódio do anime. Lido via WebFetch e pela
> API do wiki: [Auswählen](https://bleach.fandom.com/wiki/Ausw%C3%A4hlen), [Yhwach](https://bleach.fandom.com/wiki/Yhwach),
> [Soul Distribution Power](https://bleach.fandom.com/wiki/Soul_Distribution_Power), [Quincy](https://bleach.fandom.com/wiki/Quincy),
> [Schrift](https://bleach.fandom.com/wiki/Schrift), [Schutzstaffel](https://bleach.fandom.com/wiki/Schutzstaffel),
> [Sternritter](https://bleach.fandom.com/wiki/Sternritter), [Masaki Kurosaki](https://bleach.fandom.com/wiki/Masaki_Kurosaki),
> [Blut](https://bleach.fandom.com/wiki/Blut), [Hirenkyaku](https://bleach.fandom.com/wiki/Hirenkyaku),
> [Heilig Pfeil](https://bleach.fandom.com/wiki/Heilig_Pfeil), [Ransōtengai](https://bleach.fandom.com/wiki/Rans%C5%8Dtengai),
> [Quincy: Vollständig](https://bleach.fandom.com/wiki/Quincy:_Vollst%C3%A4ndig), [Quincy: Letzt Stil](https://bleach.fandom.com/wiki/Quincy:_Letzt_Stil).
> Não li o mangá direto: cito o capítulo e a página que o wiki dá. "Cap." = mangá; "ep." = anime TYBW;
> "KO" = Klub Outside (perguntas e respostas do Kubo, fora do mangá). Ponto que não consegui confirmar vai como **incerto**.
> Títulos de capítulo só onde o wiki os traz (cap. 604 "BLACK", cap. 499 "MARCH OF THE STARCROSS", cap. 125
> "BEGINNING OF THE DEATH OF TOMORROW"); nos outros vai só o número.

---

## 0. Decisões do Daniel (back-and-forth com o Demiurgus)

### Rodada 1 · 2026-10-23
- **Linhagem, não raça; regra de mesa só desta campanha.** Se precisar de engine, o código fica em `campaigns/dante_silverhawk/` e só serve aqui (o Daniel aciona o Claude).
- **Quem recebe o sangue direto do Dante vira Quincy Echt** (corrige §3.1 e §3.3: o portador de fragmento é Echt, não "sem classe"; filhos de Echt × Echt = Echt; Echt × não-Quincy = Gemischt).
- **Alvos do Auswählen:** primeiro os impuros, mestiços e descendentes (Gemischt e linhagem herdada), justamente por não carregarem o sangue puro. Confirma L5 e reordena §3.6 A.
- **"Fraco" é uma régua do Demiurgus:** os mais fracos *da linhagem*, não "2 ranks abaixo do Dante". A régua proposta está em "Pendente do Daniel" abaixo.
- **Quanto mais forte o tomado, mais forte o Dante fica** ao retomar (refina L3 e §3.6 C: o ganho escala com o rank de quem é tomado).
- **L9: canto canônico**, com uma troca só: "o caixão de Adnyeus" vira **"o caixão dos inimigos de Aden"**, para fazer sentido à mesa.
- **L12 fora** (vida encurtada): nem o mangá mostra isso no fragmento que cura. Pergunta 3 = não.
- **L13 entra** (Prata da Quietude), mas é conhecimento de outro mundo: pela regra do mundo, nenhum nativo sabe disso; usar sem descobrir em cena é metaconhecimento. Observação do Demiurgus: no cânone a prata nasce no coração de quem morre no Auswählen (cap. 682, p. 5), então o primeiro Auswählen *cria* a prata neste mundo e alguém pode achá-la num corpo. Esse é o único caminho de descoberta em ficção.
- **L14 sim** (o Olhar do Rei vê que Letra dorme na alma).
- **L15 sim** (o estágio inicial da Letra é o Vollständig).

### Rodada 2 · 2026-10-23
- **Alvos:** impuros, mestiços e descendentes são os alvos *primários*; o Auswählen pode escalar depois para os demais portadores.
- **Régua de "fraco" aprovada:** entre os alvos, quem está abaixo de Avançado morre; de Avançado para cima, sobrevive esgotado e perde a linhagem; jovem e Santo+ fica com parte (KO #689); velho morre sempre (cap. 604).
- **Ganho do Dante aprovado:** tomado de Avançado = marco menor; de Santo = médio; de Rei+ = maior (`progression.json#milestones`); vários de uma vez somam por degrau.
- **L13, alcance:** no cânone, a ponta de prata veio de extração cirúrgica em cadáver (Ryūken, cap. 682). Num mundo medieval sem esse saber, a prata existe nos mortos do Auswählen, mas é **praticamente inalcançável**: ninguém sabe que ela está lá nem como tirar e refinar. Fica como fraqueza canônica adormecida, que só pode virar ameaça por uma descoberta construída em cena (ex.: curandeiro de rank alto que abre um corpo e estuda o que achou), nunca por conveniência do mestre.

### Rodada 3 · 2026-10-23
- **L1:** acontece naturalmente (redistribuir faz parte do Auswählen; sem regra extra além da §3.6 B).
- **L2, L4, L6, L7 aprovados** como na tabela da §2.
- **Reviver mais amplo** (Daniel): no cânone, a Schutzstaffel caiu antes, em outras lutas, e foi revivida depois, na luta de Yhwach contra Ichibē; "mesma cena" era só entre aspas. A §3.6 B perde o limite "morto na mesma cena". Pendente: o limite novo (rodada 4).

### Rodada 4 · 2026-10-24
- **Reviver (limite aprovado):** revive portador cujo corpo ou restos estejam na área do Auswählen, sem prazo; o fragmento que tinha voltado ao Dante retorna com ele, e a reserva de mana volta; corpo destruído ou perdido não volta (no cânone todos os revividos tinham o corpo ali).
- **L10 aprovado:** o Auswählen (H3) passa a `stage: inicial`.
- **L11 aprovado:** entrada nova "Fragmento" (dar pelo sangue, cura ao entrar, faz Echt), separada da Letra.
- **L16 aprovado:** a sombra (viagem pela sombra) é dada a quem recebeu o sangue do Dante e aos soldados dele, como o Wandenreich no anime (leitura do Daniel, "se não me engano": conferir a fonte antes de aplicar).
- **L17:** o Dante **não** regula o Blut dos outros. O Echt nasce com Blut; quem recebe o sangue (Sternritter/Schutzstaffel) já o tem; o mestiço (Gemischt) o aprende treinando. Fica como capacidade deles, treinada.
- Pergunta 5 respondida por tabela: a taça da Letra é sangue direto, então dá a linhagem (Echt) junto.
- Pergunta 7 = L10.

### Rodada 5 · 2026-10-24
- **Q2:** o fragmento reserva mana (5 por fragmento, custo de Iniciante); a mana do Dante pode passar de 4000 com o crescimento.
- **Q4:** o fragmento não aumenta a mana máxima de quem recebe (`magic.json#maturation_rule`); a força vem da absorção do ambiente.
- **Q8:** Ransōtengai em **Vento**.
- **Q9:** o mundo de fora fala o que sabe; o Dante dá os nomes em alemão aos seus (exceção de mesa ao `names_are_pc_vocabulary`, para manter a temática).
- **Q11:** a subida de estágio da Letra pela redistribuição dura até o fim do arco, isto é, até o Dante começar uma redistribuição de novo.
- **Q12:** sim, pedir ao Claude o ajudante local (§4), só em `campaigns/dante_silverhawk/gm/tools/`; o Daniel o aciona em paralelo.
- **L16 conferência:** a sombra dada a outros tem fonte (KO #937, §2); "soldados do Wandenreich usam a sombra" é leitura do Daniel, não confirmada pela página Silbern/Schatten Bereich do wiki (que só fala da dimensão). Aplica-se como decisão de mesa.
- **Q10 (onde registrar), decisão do Demiurgus:** `world/table_rules.json` se o engine aceitar o escopo de mundo; senão `world/facts.json`.

### Pendente
- Turno meta que corrige a ficha (H3, T1, Fragmento, Schatten) e registra a regra de mesa.
- **Feito (2026-10-24): turno meta.review T000110** aplicado pelo engine: H3 em `inicial` com o cânone inteiro e o canto da mesa, T1, Schrift (Vollständig = inicial), Olhar do Rei (L14), Schatten (L16), entrada nova Fragmento (L11), Prata da Quietude adormecida (L13) e a regra de mesa `TR0001` Linhagem Quincy em `world/table_rules.json` (`scope: mundo`).
- **Régua de "fraco" (proposta do Demiurgus):** entre os alvos de uma vez, morre quem está no rank mais baixo presente *da linhagem*, ou abaixo de Avançado (Iniciante/Intermediário); quem está em Avançado ou acima sobrevive esgotado e sem a linhagem; jovem e forte (Santo+) fica com parte (KO #689). Velho morre sempre (cânone, cap. 604).
- **Ganho do Dante pelo tomado (proposta):** Letra/linhagem tomada de Avançado = marco menor; de Santo = marco médio; de Rei ou acima = marco maior (`progression.json#milestones`); vários de uma vez somam por degrau.
- L1, L2, L4, L6, L7, L10, L11, L16, L17 e as perguntas 2, 4, 5, 7–12 da §5.

## 1. Cânone com fontes

### 1.1 Origem: a alma repartida (Soul Distribution Power)
- **Nasceu sem sentidos e dava pedaços da alma pelo toque.** Quem tocava o bebê Yhwach recebia um fragmento da alma
  dele, e esse fragmento **curava as feridas que a alma da pessoa não curava sozinha** (físicas, mentais, espirituais).
  Cap. 565, p. 2–6 (ep. 380). [Yhwach](https://bleach.fandom.com/wiki/Yhwach) (História; Poderes › Soul Distribution Power).
- **O fragmento grava o que a pessoa é e volta na morte.** Enquanto a ferida sarava, o conhecimento, as habilidades e o
  talento da pessoa ficavam gravados no fragmento; **na morte do portador o fragmento voltava a Yhwach** com tudo isso.
  Cap. 565, p. 2–6.
- **Vida encurtada (cânone, no caso do bebê):** "quem foi curado assim teve a vida drasticamente reduzida"; morriam em
  anos, meses ou dias. Cap. 565 (o wiki dá p. 2–6 para o trecho). Observação: isso é dito da distribuição pelo toque,
  na infância; Sternritter com Schrift viveram séculos (Lille foi o primeiro a receber Schrift: cap. 646, p. 14, corrigido de "último" para "primeiro" no cap. 656 da edição japonesa).
  Se o encurtamento vale para todo fragmento é **incerto**.
- **Ele fica mais forte e vive mais a cada pedaço que volta.** "Cada vez que recupera um pedaço da alma, Yhwach fica mais
  forte e vive mais." Cap. 565, p. 15. Se parar de absorver, volta ao estado original, sem sentidos (cap. 565, p. 8).
- **Ele não absorve reishi de nascença**: é o Quincy raro que dá em vez de tomar; acumula poder dando, deixando crescer e
  retomando. Cap. 633, p. 9–11; cap. 632, p. 2. [Soul Distribution Power](https://bleach.fandom.com/wiki/Soul_Distribution_Power).
- **Retomada à força:** ele pode retomar à força os fragmentos que deu ("Soul Absorption"). Cap. 565, p. 3.
- **Infusão de reiatsu** (menor): por um objeto carregado com o reiatsu dele, passa reiatsu a um Quincy, e o sangue Quincy
  obriga a pessoa a atacar o Rei das Almas por perto; aparece como veias de Blut Vene. Cap. 614, p. 15; cap. 615, p. 6–7.

### 1.2 "Pai de todos os Quincy" e a linhagem
- **Isshin:** Yhwach começou os Quincy e "o sangue dele corre em todo Quincy". Cap. 537, p. 7–10 (ep. 378). Haschwalth
  repete que ele está ligado a todos os Quincy (cap. 565, p. 9).
- **Contraponto do próprio cânone (incerto se "todo poder Quincy vem dele"):** os Quincy dizem que já havia Quincy antes de
  Yhwach, inclusive um, a cada poucas décadas, que não conseguia absorver reishi (cap. 632, p. 2; cap. 633, p. 9–11),. Gerard e Pernida são o coração e o braço esquerdo do Rei das Almas (cap. 656, p. 3–4).
  O wiki chama Yhwach de "*alegado* pai de todos os Quincy". [Quincy](https://bleach.fandom.com/wiki/Quincy) (Origins).
- **Linhagem pelo sangue, Echt × Gemischt:** descendente só de Quincy = **Echt** ("puro-sangue"); o resto = **Gemischt**
  ("mestiço"). As famílias faziam casamentos arranjados para manter a pureza. Cap. 531, p. 8–9; cap. 530, p. 11–12 (ep. 377).
- **O poder passa aos filhos:** Ichigo é Quincy pela mãe, Masaki (cap. 514, p. 6–7); os poderes Quincy dele se manifestam
  como o "Zangetsu".
- **Blut depende do sangue:** o Echt tem Blut naturalmente; o Gemischt precisa aprender pelo treino. Cap. 537, p. 4.
  [Blut](https://bleach.fandom.com/wiki/Blut).
- **Yhwach regula a força do Blut do Wandenreich inteiro** e pode mudá-la. Cap. 492, p. 16.

### 1.3 Auswählen (聖別, "Consagração")
Fonte principal: [Auswählen](https://bleach.fandom.com/wiki/Ausw%C3%A4hlen).
- **O que é:** extensão da distribuição da alma. Yhwach toma à força o poder de outros Quincy, os que ele julga
  "impuros", inclusive os de sangue misto, e **faz o poder deles ser dele**. Cap. 537, p. 7–8 (ep. 378).
- **Toma o reiryoku e também os poderes próprios, como o Schrift.** Ep. 413 (dado do anime).
- **É redistribuição (力の再分配):** "Absorve a energia dos Quincy julgados desnecessários e a manda para os que precisam.
  Os tomados perecem; os que recebem **renascem com força ainda maior que antes**." Haschwalth, cap. 604 "BLACK", p. 9–10 (ep. 391).
- **Revive mortos:** Yhwach pode usar o Auswählen para **reviver Quincy caídos** roubando o poder **e a vida** de outros
  Quincy. Cap. 603, p. 14–17 (ep. 391).
- **O 2.º Auswählen (Palácio do Rei):** todos os Sternritter que ficaram no Seireitei foram declarados não essenciais e
  sacrificados, para **reviver e fortalecer o Schutzstaffel** na luta contra a Guarda Real. Cap. 603, p. 12–17; cap. 604,
  p. 1–9. [Schutzstaffel](https://bleach.fandom.com/wiki/Schutzstaffel). Exemplo concreto: Lille Barro, revivido, teve
  uma forma mais fraca do Vollständig ativada sozinha e passou a usar **o poder verdadeiro do X-Axis** (cap. 604, p. 9–10).
  Askin foi promovido ao Schutzstaffel e **por isso poupado** (cap. 599, p. 9–10).
- **Fortalece o próprio Yhwach:**
  - 1.º Auswählen, 9 anos antes da guerra: foi como ele **recuperou os poderes** ao fim do selo. Cap. 537, p. 7–8.
  - Contra Ichibē, com o poder, a força e o nome cortados pela metade: o Auswählen os **restaurou**. Uma esfera densa de
    reishi na palma vira um anel em volta do Palácio do Rei e solta colunas como veias até o Seireitei. Ep. 391; no
    mangá, a restauração pelas fitas de reishi com letras está no cap. 607, p. 2–3, e a voz recuperada no cap. 605, p. 14–15.
  - 3.º Auswählen: depois de absorver o poder de Ichigo, usou-o no Gerard e no Haschwalth, "não precisava mais de
    nenhum deles". Cap. 680, p. 13–16. (No anime, ep. 412, o alvo é só Haschwalth, cujo Schrift bastava para quebrar o
    Bankai verdadeiro de Ichigo: **diferença mangá × anime**.)
  - **Quanto** fortalece não tem número no cânone: o texto diz "força ainda maior que antes" (cap. 604) e "mais forte e
    vive mais" a cada pedaço (cap. 565, p. 15). Qualquer número é escolha de mesa.
- **Quem morre e quem sobrevive:**
  - Os **mais velhos e mais fracos primeiro**; na maioria morrem na hora (ep. 406; KO #689).
  - A luz chega a **arrancar a carne**, deixando só os ossos (cap. 604, p. 9; cap. 680, p. 14–15).
  - Quem tem mais reiryoku sobrevive sem o poder: **Masaki** e os Sternritter (cap. 604, p. 1–3). Masaki perdeu os poderes
    e por isso morreu para o Grand Fisher ao proteger Ichigo (cap. 537, p. 9–10). **Kanae Katagiri** morreu (cap. 537).
  - Bazz-B e as Bambies, jovens e fortes, ficaram com **a maior parte** do poder (KO #689; ep. 406).
  - **Uryū** foi o único Gemischt que sobreviveu e manteve o poder inteiro, por um poder escondido (Antithesis).
    Cap. 544, p. 3–4; cap. 603, p. 15; KO #575.
  - Quem é alvo e **foge da luz perde mesmo assim** o poder (cap. 603, p. 14–17) e o Vollständig (cap. 630, p. 14).
- **Prata da Quietude (静止の銀):** forma um coágulo no coração das vítimas; é o que mata quem não teve a carne
  arrancada (cap. 682, p. 5). **Se essa prata toca o sangue de Yhwach, ele perde todos os poderes por um momento**
  (cap. 684, p. 11). *Fraqueza canônica:* fica marcada aqui por honestidade, e a decisão de usá-la é do Daniel (pergunta 6).
- **Não é bloqueado por barreira de matéria espiritual:** transfere energia pura, não reishi físico; a Gaiola da Vida
  de Hikifune não impede (cap. 604, p. 9–10).
- **Pega quem nunca recebeu nada dele:** pedaços do Rei das Almas (Gerard, Mimihagi), ep. 413.
- **Canto** (ep. 391): "Ergam o brasão de prata, o prado cinzento, o caminho circular escondido na luz, o globo ocular de
  ágata, a língua dourada, a taça do crânio, o caixão de Adnyeus. O que se ergue é o teu coração." **Versão da mesa (Daniel):** "…a taça do crânio, o caixão dos inimigos de Aden. O que se ergue é o teu coração." Pode sair sem canto
  (ep. 412); o efeito disso nas capacidades é **desconhecido** no cânone.
- **Ciclo 900 / 90 / 9 / 9 dias (Kaiser Gesang):** "Em 900 anos recupera o pulso; em 90, o intelecto; em 9 anos, o poder
  (absorvendo o poder de todo Quincy impuro); em 9 dias, o mundo." Cap. 546, p. 16–17 (ep. 380); a absorção dos impuros
  nos 9 anos é o 1.º Auswählen. Se abrisse os olhos antes dos 9 anos, podia **roubar sem querer o poder dos próprios
  Sternritter leais** (cap. 610, p. 2).
- **Som e cor (anime):** as colunas tocam como sinos de igreja (ep. 391); o anel fica preto depois do Rei das Almas (ep. 413).
  Já está em `gm/research/quincy_visual.md`.

### 1.4 Schrift
Fonte: [Schrift](https://bleach.fandom.com/wiki/Schrift); [Yhwach](https://bleach.fandom.com/wiki/Yhwach).
- **Ritual do Entalhe (刻印の儀式):** o Quincy promovido a Sternritter **bebe uma taça do sangue de Yhwach**, e Yhwach
  entalha na alma dele **a inicial do poder** que quer dar. É aplicação avançada da distribuição da alma: dá a alma "mais
  fundo e com mais força". Cap. 543, p. 16; cap. 565, p. 11–12; ep. 380.
- **O que dá além do Quincy de base:** um poder único por letra (The Explode, The Heat, The X-Axis, The Balance…), sobre a
  base Quincy que o portador já tinha.
- **Vollständig potencializa o Schrift** e abre técnicas novas (cap. 556, p. 7–9; cap. 563, p. 13–15).
- **O poder volta a Yhwach se o Sternritter morre.** [Schrift](https://bleach.fandom.com/wiki/Schrift) (Overview).
- **O Auswählen também toma o Schrift** (ep. 413; cap. 680, p. 13–16).
- **Yhwach vê de antemão qual letra a alma vai receber** e escolhe quem empoderar pelo poder e pelas letras vagas (KO #281).
- **Letra falsa:** Gerard e Pernida receberam letras só em reconhecimento de poderes inatos, sem Schrift de verdade
  (cap. 656, p. 3–4).
- **Sombra (Schatten):** não é técnica Quincy, e sim poder exclusivo de Yhwach **que ele dá a outros** (KO #937).
- **Primeiro portador:** Lille Barro (cap. 646, p. 14; "último" virou "primeiro" no cap. 656 da edição japonesa); o poder dele cresceu a ponto de mudar o corpo (KO #952).

### 1.5 Schutzstaffel (guarda pessoal)
Fonte: [Schutzstaffel](https://bleach.fandom.com/wiki/Schutzstaffel).
- Guarda de elite de Yhwach. Os 3 mais fortes (depois 5) dos Sternritter: Lille "X" (líder), Gerard "M", Pernida "C",
  Askin "D" (promovido), Uryū "A". Cap. 599, p. 5–10; Uryū entra no cap. 630, p. 6–7. Haschwalth está acima deles, mas não lhes dá ordens.
- Já existia 1.000 anos antes, no Lichtreich (Seydlitz, Huburt, Algora, Nikita; ep. 406), antes dos Sternritter.
- São os **receptores** do 2.º Auswählen (revividos e fortalecidos; cap. 603–604) e depois também **descartáveis**
  (Gerard no 3.º; cap. 680). Uryū foi poupado por ser imune.

### 1.6 Poderes Quincy de base
- **Absorção e manipulação de reishi:** o Quincy junta o reishi do ambiente com o próprio reiryoku e o firma em arma;
  "luta com um poder de fora". É mais fácil onde o reishi é denso. Para um Quincy forte, reishi e reiryoku dão no mesmo.
  Cap. 49, p. 3; cap. 547, p. 11. [Quincy](https://bleach.fandom.com/wiki/Quincy).
- **Corpo e percepção:** são mais fortes e resistentes que humanos comuns e percebem reiatsu e espíritos de longe
  ([Quincy](https://bleach.fandom.com/wiki/Quincy), Powers & Abilities; capítulo exato **não conferido**).
- **Heilig Pfeil / Heilig Bogen:** arco e flechas de reishi; o limite é o fôlego e a absorção. Os modernos fazem outras
  armas há uns 200 anos. As de Yhwach abrem crateras e vaporizaram Yamamoto (cap. 510–511). Cap. 490, p. 7; cap. 491, p. 6–7.
- **Hirenkyaku:** anda sobre um fluxo de reishi sob os pés, em alta velocidade; paira e voa. Equivale ao Shunpo.
  Souls, p. 258; cap. 122, p. 10–11.
- **Blut** (cap. 499 "MARCH OF THE STARCROSS", p. 8–9): o reishi corre nos vasos sanguíneos. Vene = defesa, Arterie =
  ataque; **não ligam ao mesmo tempo** (sistemas separados). Echt nasce com ele, Gemischt treina (cap. 537, p. 4).
- **Ransōtengai:** fios de reiryoku movem o corpo como marionete, apesar de paralisia, membro quebrado ou exaustão.
  Foi criado para os velhos lutarem; é raro (Uryū, Quilge). Cap. 124, p. 4–5; KO #544.
- **Quincy: Vollständig:** forma final moderna dos Sternritter. Usa a Leiden Hant (ou outro catalisador), faz o pilar de luz
  com o Zeichen, as asas e o halo, liga e desliga várias vezes. A Sklaverei absorve reishi em massa. Potencializa o Schrift.
  Cap. 490, p. 10–12; cap. 491, p. 7–8; cap. 584–587; ep. 387.
- **Quincy: Letzt Stil:** forma antiga, com a Luva Sanrei; dá poder imenso por pouco tempo e depois **sela os poderes**
  Quincy. Obsoleta há uns 200 anos. Cap. 125 "BEGINNING OF THE DEATH OF TOMORROW", p. 1–5; cap. 491, p. 7–8.

---

## 2. Lacunas na ficha (`campaigns/dante_silverhawk/entities/characters/pc_dante.json`)

Texto atual citado de: **T1** = `abilities.traits[id=distribuicao_da_alma].effect/limitation`; **H2** =
`abilities.heritage[2]` (Schrift); **H3** = `abilities.heritage[3]` (Auswählen); **H4** = `abilities.heritage[4]` (Schatten);
**U** = `abilities.traits[id=usurpacao]`. As sugestões só **acrescentam o que o cânone tem**: nenhuma fraqueza inventada.

| # | Cânone (fonte) | Ficha hoje | Correção sugerida |
|---|---|---|---|
| L1 | O Auswählen **redistribui**: o poder tomado vai para quem ele escolhe, que **renasce mais forte** (cap. 604, p. 9–10) | H3: "retoma à força… mata os fracos e exaure os fortes"; T1: "Auswählen retoma à força: mata os fracos e exaure os fortes" | Acrescentar a H3 e a T1: "o que retoma, ele guarda ou repassa a quem escolhe, que se ergue mais forte" (mecânica em §3.6) |
| L2 | **Revive** Quincy caídos com a vida e o poder de outros; foi assim que o Schutzstaffel voltou contra a Guarda Real (cap. 603, p. 12–17; cap. 604) | ausente | Acrescentar a H3: "pode erguer um portador seu caído na cena com o que tomou dos outros" |
| L3 | **Fortalece o próprio Yhwach**: devolveu os poderes dele (cap. 537), restaurou poder e nome cortados ao meio (cap. 607; ep. 391); cada pedaço que volta o deixa mais forte e com vida mais longa (cap. 565, p. 15) | ausente (T1 só diz que o fragmento volta na morte) | Acrescentar a T1 e H3: "o que volta para ele restaura mana, corpo e o que lhe foi tirado, e o faz crescer" (mecânica em §3.6) |
| L4 | Toma também os **poderes únicos** (Schrift), não só reiryoku (ep. 413; cap. 680) | H3: "Letra ou fragmento… com ou sem Schrift" | Coberto. Só deixar claro que a Letra tomada **volta a ser dele** e a reserva de mana sai |
| L5 | Os alvos são os **impuros, mestiços e descendentes** (Masaki, Kanae), que nunca beberam o sangue dele (cap. 537) | H3: "o que ele deu… de quem o carrega"; T1.limitation: "só age sobre quem carrega um fragmento dele" | Incluir "e quem herdou a Linhagem dele pelo sangue" (§3.3); para isso a linhagem herdada precisa existir na regra de mesa |
| L6 | **Fugir da luz não salva**: quem é alvo perde o poder e o Vollständig mesmo assim (cap. 603, p. 14–17; cap. 630, p. 14) | ausente | Acrescentar a H3: "a coluna não precisa acertar: o alvo escolhido perde o que carrega" |
| L7 | **Passa por barreira**: é energia pura (cap. 604, p. 9–10) | ausente | Acrescentar a H3: "nenhuma barreira detém" |
| L8 | Velhos e fracos primeiro; **jovens e fortes ficam com a maior parte** (KO #689; ep. 406). Os fracos morrem com a carne arrancada ou pela Prata da Quietude (cap. 604, p. 9; cap. 682, p. 5) | H3: "mata os fracos (e os velhos) e exaure os fortes" | Bate. Falta o número de quem é "fraco" (§3.6) |
| L9 | **Canto canônico** (ep. 391), dispensável (ep. 412) | ausente | Acrescentar o canto em H3, no mesmo formato do Sankt Zwinger (§3.6) |
| L10 | É efeito que só a obra tem e **declara a natureza** (colunas de luz e sinos) | H3 `stage: contida` | `rules/origins.json#origins.heritage.release_stages.contida.effect`: efeito que só a obra-fonte tem "é inicial, com a fama". Como `release_enforcement` lê o estágio da ficha como o **destravado** e H3 está em `contida`, hoje `--release inicial` daria RELEASE_LOCKED. Sugestão: H3 passa a `stage: inicial`, como outros poderes da ficha já estão (Blut Vene, Heilig Pfeil, Sankt Zwinger); se isso pede marco médio novo ou não, é a pergunta 7. Cada uso visto gera fama |
| L11 | **Fragmento sem Schrift** cura o que a alma não cura sozinha e grava o que o portador aprende (cap. 565, p. 2–6) | T1 só fala da Letra. O fragmento sem Letra aparece só em H3 ("com ou sem Schrift"), sem mecânica de dar, curar ou reservar | Nova entrada "Fragmento" em T1 e a Linhagem Quincy (§3.1–3.2) |
| L12 | **Vida encurtada** de quem foi curado pelo fragmento (cap. 565): canônico no caso do bebê | ausente | Não pôr sem o Daniel decidir (pergunta 3): é limite canônico, mas o próprio cânone não o aplica aos Sternritter |
| L13 | **Prata da Quietude** no sangue de Yhwach = perde os poderes por um momento (cap. 684, p. 11) | ausente | Fraqueza **canônica**: só entra se o Daniel quiser (pergunta 6). Não invento outra |
| L14 | Yhwach **vê qual letra** a pessoa receberia (KO #281) | T4 (Olhar do Rei): "vê o que falta a cada alma" | Opcional: acrescentar a T4 ou H2 "vê que Letra dorme na alma de quem pode recebê-la" (fonte: Klub Outside, não o mangá) |
| L15 | **Vollständig potencializa o Schrift** (cap. 556; cap. 563) | H2/T1: a Letra sobe por estágio (Avançado contida, Santo inicial, Rei total), sem nome | Proposta: o estágio *inicial* da Letra é o Vollständig do portador (§3.4) |
| L16 | **Sombra é dada a outros** (KO #937) | H4: leva e traz pela sombra quem tem Letra | Bate (ele age sobre o portador). Dar sombra ao portador fica como opção futura, sem pressa |
| L17 | Ele **regula o Blut** do exército inteiro (cap. 492, p. 16) | ausente | Opcional (§3.2 item 5) |
| L18 | "Todo poder Quincy vem dele" é **contestado** no cânone (cap. 632–633) | `profile.earth_background` não afirma isso | Nada a corrigir. Neste mundo não há Quincy antes de Dante, então aqui todo Quincy vem dele por construção (escolha da campanha) |
| L19 | Juramento de não tomar dos seus sem consentimento | `profile.wound`; fato F0013 | **É personagem, não limite de regra.** O Auswählen continua inteiro na ficha; o juramento é escolha do Dante em cena |

Coerência já certa (não mexer): o Sankt Altar e a Usurpação contra inimigos ≠ o Auswählen sobre os seus (F0012/F0013, U);
o fragmento volta na morte (T1); o Schrift só em adulto que consente, bebendo o sangue (T1; cap. 565, p. 11–12); a mana
reservada da Letra (T1; `stats.mana.reserved`).

---

## 3. Proposta de regra de mesa "Linhagem Quincy" (só esta campanha)

**Natureza:** é **linhagem**, não raça (decisão do Daniel). Não entra em `rules/races.json`, nem em `rules/`, `engine/`
ou `universes/`. Quando aprovada, é registrada **só nesta campanha**, como regra de mesa (sugestão: `world/table_rules.json`
com `scope: "mundo"`, o escopo que o `engine/sm_rules.py::_table_rules` aceita, ou só como fato em `world/facts.json`; ver
pergunta 10). Etiquetas: **[cânone]** = fonte da §1; **[sistema]** = caminho de regra; **[mesa]** = escolha de design minha,
para o Daniel aprovar.

### 3.1 Como alguém vira Quincy
1. **Fragmento dado pelo Dante** [cânone: cap. 565, p. 2–6; mesa: a forma]. Um adulto que consente recebe um fragmento da
   alma dele pelo sangue (uma gota; a taça inteira é a Letra, §3.4). [mesa: adulto e consentimento seguem o
   `distribuicao_da_alma.limitation` para o Schrift, estendido ao fragmento a pedido do Daniel.]
   - **Ao entrar, o fragmento cura** a ferida que a alma da pessoa não curava sozinha [cânone: cap. 565]. Mecânica: uma
     Cura do rank-âncora do Dante (o maior da ficha, hoje Rei: `rules/origins.json#origins.heritage.anchor`), pela tabela
     `rules/magic.json#healing_table`, sobre uma ferida ou condição do receptor; custo de mana pela tabela
     `ranks.json#mana_cost` com o redutor da Herança [sistema].
   - No NPC, vira um **traço** `linhagem_quincy` com `source: "dom:pc_dante"` [sistema:
     `rules/origins.json#origins.heritage.lent_power`; o engine já confere em `engine/sm_rules.py::_lent_power`]; nunca
     `abilities.heritage` (HERITAGE_NOT_PC).
   - **Reserva de mana** do fragmento: `stats.mana.reserved` do Dante [sistema: `lent_power`]. Valor [mesa]: o custo de
     Iniciante (5, `ranks.json#mana_cost.iniciante`) por fragmento. É simbólico em 4.000, mas pesa em escala (cem
     portadores = 500). Ver pergunta 2; a Coroa de Letras fala de "Letras", então não isenta fragmento (pergunta 2b).
   - **Na morte do portador, o fragmento volta com o que ele aprendeu** [cânone: cap. 565; ficha T1]. A reserva sai
     (LENT_POWER_BACK). O que volta [mesa]: o que o portador aprendeu em técnica e feitiço entra no Grimório da Alma
     (`traits[id=grimorio_da_alma]`: "memoriza todo feitiço e técnica que vê"). Muitos fragmentos voltando juntos = marco
     do Dante (§3.6 C).
2. **Por sangue, nascendo** [cânone: cap. 531, p. 8–9; cap. 514; cap. 537]: ver §3.3.
3. **Não se aprende** [sistema: `origins.heritage.intransferable`]: quem não tem fragmento nem sangue não vira Quincy por estudo.

### 3.2 O que a Linhagem dá (traço `linhagem_quincy`, no vocabulário do sistema)
1. **Coleta de reishi** [cânone: cap. 49, p. 3; cap. 547, p. 11] → `mechanics.mana_absorb: true` [sistema:
   `rules/origins.json#origins.heritage.absorption`]. Quando a barreira para um feitiço que mira só ele, recupera a mana do
   rank; com uma hora de concentração, puxa do ambiente; teto do dia = um descanso leve (`magic.json#recovery.light_rest`,
   ABSORB_CAP). **Sem** o `heritage_cost_multiplier` 0,5: isso é do Dante (Coleta de Mana Pura) [mesa].
2. **As técnicas Quincy de base são magia deste mundo, pela disciplina onde a ficha do Dante já as hospeda** [sistema:
   `origins.heritage.protocol`, "mapear por efeito"; a hospedagem vem de `pc_dante.json#abilities.heritage`]:
   arco e flecha de reishi (Heilig Pfeil/Bogen) → **Terra**; Blut Vene → **Barreira**; Blut Arterie → **Terra**;
   Hirenkyaku → **Vento** (`speed_band` como na ficha); Ransōtengai → **Vento** [mesa: movimento por fios; ver pergunta 8].
   O portador usa com **o rank dele na disciplina** (`ranks.json#order`) e sobe pelo treino normal
   (`progression.json#milestones`, "técnica nova" = marco menor). **Teto sem Letra = Avançado** [mesa: igual ao teto da
   Letra contida em T1, para a Letra continuar sendo o degrau acima].
   Nomes: `origins.heritage.names_are_pc_vocabulary` diz que os nomes da obra são vocabulário exclusivo do PC. Proposta:
   o portador aprende os nomes **do Dante** (ensinados por ele), e o mundo de fora usa apelidos (pergunta 9).
3. **Blut pelo sangue** [cânone: cap. 537, p. 4]: o **Echt** nasce com Blut Vene (técnica de Barreira já conhecida);
   o **Gemischt** e o portador de fragmento a aprendem como "técnica nova" (marco menor). Vene e Arterie não ligam juntas
   [cânone: cap. 499, p. 8–9]. **Não** dá `always_on_barrier` [mesa: isso é do traço do Dante, opt-in da ficha,
   `origins.heritage.body_and_barrier`].
4. **Percepção espiritual** [cânone: página Quincy, Powers & Abilities]: sente uso de mana e criaturas por perto. Narrativo, sem número
   [mesa]; no conflito vira vantagem em teste de percepção de mana, se o Daniel quiser.
5. **Ligação ao Rei** [cânone: cap. 492, p. 16; cap. 565, p. 9]: o Dante sabe quem carrega a linhagem dele à vista
   (Olhar do Rei, T4), e as bênçãos que já falam de "portador de Letra" (A Mão que Falta II, Olhos do Pai III, Schatten)
   **continuam só para a Letra** [mesa: não amplio bênção sem feito, `rewards.json#categories.bencao_melhoria`].
6. **Não dá** [mesa, para não inflar]: Touki (`swordsmanship.json#touki` exige combate real), tanque de mana
   (`magic.json#maturation_rule`: "adulto nunca ganha tanque", salvo dádiva registrada; ver pergunta 4), atributos e
   Vollständig (§3.4).

### 3.3 Herança aos filhos (Echt × Gemischt)
- **Filhos do próprio Dante** [sistema: `rules/origins.json#origins.heritage.descendants`]: a Herança não passa, mas "um
  filho pode nascer com uma afinidade ou um dom menor ligado ao do pai (eco)". **A Linhagem Quincy é esse eco** (traço
  `linhagem_quincy`, `source: "linhagem:pc_dante"`, sem reserva de mana). Isso cabe na regra do sistema, sem exceção.
  Filho do Dante com uma portadora = **Echt**; com quem não é Quincy = **Gemischt** [cânone: cap. 531, p. 8–9; mesa: o Dante conta como Quincy].
- **Filhos de portadores** [cânone: o sangue passa, cap. 514, cap. 537; mesa: exceção de mesa]: `lent_power.not` diz que
  "quem o recebe não o passa adiante". **A regra de mesa abre essa exceção só aqui:** o filho de portador nasce com
  `linhagem_quincy` (`source: "linhagem:pc_dante"`, sem reserva). Pai e mãe Quincy = **Echt**; um só = **Gemischt**.
- O filho herda **a linhagem, nunca a Letra** [cânone: o Schrift é dado no ritual, cap. 565, p. 11–12; e volta na morte].
- Linhagem herdada **não volta** ao Dante na morte do portador [mesa; o cânone **não diz** que o poder de um Quincy
  comum volta a Yhwach ao morrer: **incerto**]. Só o Auswählen a toma (§3.6).
- Social [sistema: `rules/social.json#marriage_and_family.generations`]: Echt × Gemischt pode virar pressão de casamento
  arranjado entre casas, como no cânone (cap. 530, p. 11–12). Gancho, não regra.

### 3.4 Schrift sobre a Linhagem (o degrau de Sternritter)
- **Pré-requisito** [mesa, espelhando o cânone, onde todo Sternritter já era Quincy]: a Letra é dada a quem já tem a
  Linhagem; ou o ritual da taça dá as duas de uma vez (pergunta 5).
- **Forma** [cânone: cap. 565, p. 11–12]: adulto que consente bebe o sangue; o Dante entalha uma inicial = um **poder
  único** (traço `source: "dom:pc_dante"`, mechanics do vocabulário das técnicas, `swordsmanship.json#technique_mechanics`),
  com o rank pelo estágio da ficha: **Avançado na contida, Santo na inicial, Rei na total** [ficha T1].
- **Mana reservada** pelo rank da Letra (`ranks.json#mana_cost`: 40 / 100 / 250) [ficha T1; sistema `lent_power`];
  Coroa de Letras I–III muda isso como está escrito [ficha T9].
- **Vollständig = Letra em *inicial*** [mesa; cânone: o Vollständig potencializa o Schrift, cap. 556, cap. 563]: o portador
  ganha pilar, asas e halo quando a Letra dele está em Santo; o som de sino fica para isso (paleta do `narration_dna`).
- **Ver a letra antes** [cânone: KO #281]: o Olhar do Rei mostra que Letra dormiria naquela alma.
- **A Letra volta** na morte [cânone: página Schrift] ou pelo Auswählen [cânone: ep. 413; cap. 680].

### 3.5 Schutzstaffel
- **Designação** [cânone: cap. 599, p. 5–10]: até **5** portadores de Letra marcados pelo Dante como guarda pessoal
  [cânone: 3, depois 5]. Mecânica [mesa]: ficam **fora dos alvos** do Auswählen por padrão (como Askin, cap. 599) e são
  **receptores preferenciais** da redistribuição (§3.6 B).
- Ser do Schutzstaffel **não protege** se o Dante decidir tomar deles também [cânone: Gerard, cap. 680]. É escolha dele.

### 3.6 Auswählen sobre a Linhagem (o que falta na ficha, em mecânica)
Uso: poder herdado, `--discipline heranca` (âncora `distribuicao_da_alma`), **estágio inicial no mínimo** (L10: hoje H3 está em contida, o que trava o `--release inicial`), com custo
pela tabela [sistema: `origins.heritage.anchor`, `release_stages`]; o canto canônico (§1.3) pode valer como **canto pleno**
(`magic.json#amplification_chant`, como o Sankt Zwinger da ficha) [mesa]; sem canto também funciona [cânone: ep. 412].

**A. Tomar** [cânone: cap. 537; cap. 603–604; KO #689]
- **Alvos:** quem o Dante escolhe entre os que carregam fragmento, Letra ou Linhagem herdada **dele**, na área. Área
  [mesa]: pela escala do rank (`ranks.json#impact_scale`); no cânone foi do Palácio do Rei ao Seireitei inteiro.
- **Não precisa acertar** [cânone: cap. 603, p. 17; cap. 630, p. 14]; **barreira não detém** [cânone: cap. 604, p. 9–10].
- **Quem morre** [mesa sobre o cânone "velhos e fracos primeiro"]: o alvo cujo maior rank está **2+ ranks abaixo** do
  rank-âncora do Dante, ou que é velho (narrativo: `progression.json#life_phases` não tem fase de velhice), **morre** (a luz arranca a carne ou
  fica a Prata da Quietude no coração). A diferença de 2 ranks é a mesma que o sistema já usa como esmagadora
  (`ranks.json#scale_resolution.narrative_if_rank_diff_at_least` = 2).
- **Quem sobrevive** [mesa]: o alvo a 1 rank ou no mesmo rank perde o traço da Linhagem e a Letra, fica com mana 0 e com
  `esgotamento_severo` (a condição que o sistema já tem, `release_stages.total.exhaustion_condition`). **Jovem e forte**
  (jovem, no mesmo rank do Dante ou acima) **fica com parte**: perde a Letra, mantém a Linhagem [cânone: KO #689].
- **Imune** [cânone: Uryū, Antithesis]: só se uma Letra ou um poder **declarado** der isso. Não existe por padrão (pergunta 6b).

**B. Redistribuir para os seus** [cânone: cap. 603, p. 14–17; cap. 604, p. 9–10]
- **Reviver:** um portador de Letra **morto na mesma cena** se ergue com PV e mana cheios [mesa: "na cena", porque o
  cânone revive dentro da mesma batalha].
- **Fortalecer:** a Letra do receptor **sobe um estágio** (contida → inicial → total), como Lille ganhou o Vollständig e o
  poder verdadeiro do X-Axis. O teto de rank segue a ficha (Rei na total) [ficha T1; mesa: a subida dura até o fim do arco
  ou até o próximo Auswählen; pergunta 11]. Mana da subida: a do que foi tomado (sem reserva extra para o Dante enquanto durar).
- Quantos recebem [mesa]: um receptor por alvo que morreu ou perdeu a Letra; o Schutzstaffel primeiro.

**C. Fortalecer o próprio Dante** [cânone: cap. 537; cap. 565, p. 15; cap. 607; ep. 391]
- **Restaurar:** recupera a mana atual (até o máximo menos as reservas que restam) e **tira de si** condição, maldição
  temporária ou corte de poder que um inimigo pôs (o "nome cortado ao meio" de Ichibē) [cânone: cap. 607, p. 2–3].
- **Libera as reservas** das Letras e dos fragmentos tomados (`stats.mana.reserved`) [sistema: `lent_power`].
- **Guardar o tomado:** as Letras tomadas viram dele. Proposta [mesa]: entram como técnica do Grimório da Alma,
  usáveis pelo rank do Dante. O cânone diz que ele "faz o poder deles ser dele" (cap. 537, p. 7–8).
- **Crescer:** um Auswählen grande (muitos portadores, ou Letras de Santo para cima) **conta como marco** do Dante
  [mesa sobre o cânone "fica mais forte e vive mais", cap. 565, p. 15]: médio ou maior pelo tamanho
  (`progression.json#milestones`; `origins.heritage.release_stages.*.unlock_milestones`). É a porta canônica para destravar
  estágio e Usurpação. "Vive mais": no sistema, só narrativo (o Rosto sem Idade já cobre a aparência).

**D. Personagem, não regra** [ficha `profile.wound`; F0013]: o juramento de não tomar dos seus sem consentimento é do
Dante. A regra não o impede; usar contra o juramento pesa em vínculo e história, não em número.

---

## 4. Pedido de engine ao Claude (só esta campanha)

**Juízo:** o engine do sistema **não precisa mudar**. O que já existe cobre o essencial:
- dom emprestado com mana reservada (`origins.heritage.lent_power` + `engine/sm_rules.py::_lent_power`: LENT_POWER,
  LENT_POWER_BACK);
- poder ancorado e estágios (`origins.heritage.anchor`, `release_stages`, `engine cast --discipline heranca --release`);
- absorção com teto (`origins.heritage.absorption`, `mana_absorb`, ABSORB_CAP);
- regra de mesa com escopo (`world/table_rules.json`, `_table_rules`).

O que falta é **conveniência e conferência locais**, porque um Auswählen mexe em muitas fichas num turno só e o montador
(`engine turn add`) faria isso à mão, pedaço por pedaço. **Pedido ao Claude (opcional, só depois de o Daniel aprovar a §3):**
um ajudante **dentro da pasta da campanha**, que só esta campanha usa, sem import nem gancho no `engine/` e sem
regra nova em `rules/` ou `universes/`:
1. `campaigns/dante_silverhawk/gm/tools/linhagem.py registro`: lista quem carrega fragmento, Letra ou linhagem herdada
   (`source` `dom:pc_dante` / `linhagem:pc_dante`), com o tipo Echt/Gemischt, o rank, a fase de vida e a reserva.
   **Só leitura.**
2. `… auswahlen --alvos … --receptores …`: calcula, pela §3.6, quem morre, quem sobrevive, quem fica com parte, as
   reservas que saem, a mana restaurada e as subidas de estágio, e **imprime um lote de rascunho** para o GM passar ao
   `engine turn add`. **Nunca grava estado sozinho**: o turno continua passando pelo engine e pelas conferências de sempre.
3. `… check`: conferência local, que avisa e nunca bloqueia: filho de portador sem `linhagem_quincy`; Echt/Gemischt
   incoerente com os pais (`relationships/`); traço `linhagem:pc_dante` com reserva (não devia ter); Letra sem a
   linhagem por baixo (se a pergunta 5 for "pré-requisito").

Se o Daniel preferir sem código: tudo da §3 roda com o engine atual, à mão, e o custo é só tempo de montagem.

---

## 5. Perguntas para o Daniel
1. **Aprovar as correções L1–L11 na ficha** (texto de H3, T1 e a entrada nova "Fragmento")? Quem aplica é o Claude ou eu,
   num turno de retcon, depois do sim.
2. **Reserva do fragmento sem Letra:** 5 de mana por fragmento (Iniciante), zero, ou outro valor? 2b: a Coroa de Letras
   isenta fragmento também, ou só Letra (como está escrito)?
3. **Vida encurtada** (cânone do bebê Yhwach, cap. 565): vale para o fragmento que cura? Sugestão: **não**, porque o cânone
   não a aplica aos Sternritter; mas é canônica, então a decisão é sua.
4. **Tanque de mana:** o fragmento sobe a categoria de mana de quem recebe (`magic.json#mana_categories`, como "dádiva
   registrada" da `maturation_rule`) ou não? Sugestão: não; quem cresce é o rank.
5. **A Letra exige a Linhagem antes**, ou a taça de sangue dá as duas?
6. **Prata da Quietude** (cap. 684: a prata no sangue de Yhwach tira os poderes dele por um momento): entra na campanha?
   É a única fraqueza canônica do Auswählen; eu não ponho sem o seu sim. 6b: imunidade estilo Uryū existe neste mundo?
7. **O estágio do Auswählen:** H3 sobe para *inicial* na ficha (o efeito declara a natureza, `release_stages.contida.effect`)?
   Conta como já destravado, como os outros poderes em inicial, ou pede um marco médio próprio?
8. **Ransōtengai** em Vento (movimento) ou em Cura (o corpo que não obedece)? Ou fica de fora?
9. **Nomes:** portadores ensinados pelo Dante usam os nomes alemães (exceção ao `names_are_pc_vocabulary`), ou só apelidos?
10. **Onde registrar a regra de mesa:** `world/table_rules.json` (`scope: "mundo"`) ou só como fato (`world/facts.json`)?
11. **Subida de estágio pela redistribuição:** dura a cena, o arco, ou até o próximo Auswählen?
12. **Ajudante local de engine** (§4): quer que o Claude o faça, ou roda à mão?
