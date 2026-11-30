# Solo Leveling — rascunho do autor (camada 1)

> Camada 1 do mundo (o `source/` do projeto): o que o autor decide vence a obra
> (AGENTS §10). Abaixo: o **anime oficial** até onde ele chegou (fim da 2ª
> temporada); o resto da lore pela **manhwa**, a fonte de onde o anime sai,
> marcada `obra` (D7 + P1). Nada aqui é engine nem `universes/` ainda: o
> encaixe espera a sandbox do Naruto provar a separação.
>
> Cada sistema: **o que o autor quer** → crítica → destino provável
> (`universo` / `engine+universo` / `engine` / `opcao_de_mesa`) com o porquê.
> Visão do autor (29/11): a maior parte é **engine do próprio mundo**
> (mecânica que só Solo Leveling liga, inerte no MT).

## Decisões de fundação (autor, 29/11)

| # | pergunta | decisão do autor |
|---|---|---|
| D1 | Época | Era do Jinwoo. A liberdade é o PC fazer o que quiser dentro dela. |
| D2 | PC e o Sistema | Qualquer um: Jogador do Sistema, caçador despertado comum ou pessoa regular. Patrono: por enquanto **só o Sistema** (P6). ⚠️ A razão dada antes ("todo caçador tem o fragmento da Luz") era engano do autor, corrigido em 29/11: na manhwa, os Governantes escolheram **vasos humanos** e lhes deram parte do poder, os caçadores de **Nível Nacional** (Thomas Andre e os outros) e o Go Gun-hee; o caçador comum não. Se o caçador comum tem patrono ficou em aberto (P7). |
| D3 | Jinwoo | Em universo paralelo (presente ou futuro); contato possível quando fizer sentido na história. |
| D4 | Escopo | O mundo inteiro. |
| D5 | Monarcas e Governantes | Como na obra (pela manhwa, P1). |
| D6 | Progressão | As duas: rank público E–S (com o patamar **acima do S: Nível Nacional**) **e** a progressão do Jogador. O rank público pode não bater com o poder real ("fake rank" do Jinwoo; como a fama dupla do Giraud no MT). |
| D7 | Fontes | O anime oficial vence e vai até onde chegou (fim da S2). Depois dele, a manhwa (P1). |
| D8 | Sistema como patrono | À moda do Deus Exterior, com dois modos: **canônico** (investidor, com agenda) e **graça livre** (overpower, sem penalidade, só jogar e ter vantagem). |

## Princípio de ritmo (autor, 29/11) — vale para o mundo inteiro

> O jogador sente o tempo **por turnos, não por dias**. Hoje um dia pode durar
> 20+ turnos e comprar um insumo pode levar 50. No Solo Leveling isso seria
> muito pior. Aqui **decisão de dinheiro e de governança se resolve num turno**:
> o PC diz o sim, o dinheiro vai na assinatura, e o resultado vira um
> **contrato com data** (ex.: "em 10 dias você recebe as chaves"). A espera
> não é jogada; é agenda.

**Crítica:** o autor aponta um defeito do projeto, não só deste mundo, e ele é
real. Os dias de espera não são o problema: o problema é cada passo virar cena.
O engine já tem a peça que resolve: o evento **agendado** do tick
(`rpg-world-tick`) e o `/skip`. A entrega no dia +10 chega quer o PC jogue um
turno, quer trinta. O que falta é a **ordem delegada**: uma operação que debita,
agenda a entrega e devolve o contrato no mesmo turno, sem cena por etapa.
**Destino:** ordem delegada = `engine` geral (autor, 29/11, P4: "engine
geral"). Antes da leva, a contagem nas mesas (29/11, os dois repositórios):

| mesa | turnos | dias de jogo | turnos por dia (mediana / maior) | débitos do PC | turnos até o débito |
|---|---|---|---|---|---|
| don_asura | 297 | 16 | 19 / 35 | 0 | — |
| dante_silbern | 272 | 25 | 5 / 41 | 30 | 1 na maioria; o maior, 5 |
| giraud_ashton (DEV) | 65 | 5 | 11 / 27 | 2 | 1 e 2 |

Leitura: **o dia longo é real** (o Don joga 19 turnos por dia na mediana), e
tudo que tem prazo em dias custa turnos se for jogado dia a dia. **A compra em
si não** chega a 50 turnos nessas mesas: o Dante resolve quase toda em 1 turno
e já delega na narração ("aluguem, ou vejam uma casa para comprar… skip",
T000157; "mandar Pernida e Frida… comprar o pano do palácio", T000265). O que
falta é a delegação virar **uma operação** (debitar, agendar a entrega, gravar
o contrato) e a espera nunca ser jogada dia a dia.

**Autor (29/11, P8):** as duas coisas, mas **sem pular até a entrega**: o skip
movimenta o mundo (relógios, vínculos) e vira tiro no pé. Quer **tempo
reduzido** e a opção de **pagar um pouco a mais pelo instantâneo** (o
instantâneo só no SL).

**Solução do Demiurgus (proposta, espera o OK):**
1. **Entrega no fluxo.** A ordem agenda a entrega no relógio e ela dispara
   sozinha no turno em que o tempo passa da data, jogando o que for: o PC vive a
   vida dele e as chaves chegam. Nenhum skip, nenhum tick extra. O `turn new`
   avisa a entrega pendente (como já avisa a agenda 📅).
2. **Prazo curto pela tabela.** O prazo sai da tabela do universo por porte: no
   SL, compra comum em horas, obra grande em dias, teto de 10 dias.
3. **Urgência paga.** A ordem aceita um nível de pressa que encurta o prazo e
   sobe o preço por fator fixo da tabela (nunca pela conta do PC). O
   **instantâneo** é o último nível e só o SL o liga; no MT ele não existe
   (`inerte_no_mt`).
Engine geral: a ordem, a entrega no fluxo e a pressa como mecanismo. Universo:
os prazos, os fatores e o instantâneo.

## Fatos da obra levantados

Anime (camada 2a):
- Chegou ao fim do arco da Ilha de Jeju (S2, encerrada em março de 2025). Há
  filme em produção e a S3 está prevista para 2027–2028 (relatório da D&C
  Media, não anúncio oficial). Fontes: comicbook.com, gamesradar.com.
- S2 ep. 7 ("O 10º Caçador de Rank S"): a reavaliação do Jinwoo vira notícia
  nacional, com boletim de TV dentro do anime. Fontes: animecorner.me,
  animeoshi.com.
- O Arquiteto não aparece em tela; o Ashborn só é insinuado ("o Senhor", dito
  por Kargalgan); o finale da S2 introduz dois Monarcas. Fonte: sportskeeda.com.

Manhwa (camada 2b, fan wikis; conferir no capítulo quando for ao universo):
- **Dungeon break:** o portal tem 7 dias para ser limpo; depois rompe e os
  monstros saem. Morto o chefe, o portal fica aberto cerca de 1 hora e fecha.
  Fontes: solo-leveling.fandom.com/wiki/Dungeons, sportskeeda.com.
- **Extração de sombra:** 3 tentativas por alvo; não funciona em alvo mais
  forte que o extrator nem em ser de nível Monarca; mana contaminada também
  impede (Baran). Fonte: solo-leveling.fandom.com/wiki/Shadow_Extraction.
  As patentes de sombra (Normal → Elite → Cavaleiro → … → Marechal) estão a
  confirmar.
- **Associação:** certifica, administra portais, investiga crime de caçador;
  tem portais próprios, menores que os das guildas. Fontes: sportskeeda.com,
  deltiasgaming.com.

Portais (pesquisa de 29/11; a wiki Fandom recusou o acesso, conferir no capítulo):
- **Rank e medida:** E a S pela dificuldade dos monstros; a Associação mede o
  portal e o caçador. O portal cresce com o rank (D do tamanho de uma porta; S
  "como um furacão"). Aparecem **sem padrão**, um ou vários de uma vez. Portal
  S = estado de emergência, evacuação se preciso. Fontes: tvtropes.org
  (Literature/SoloLeveling), fictionhorizon.com, animehunch.com.
- **Medidor falho:** a novel tem um aparelho de medida defeituoso que fez a
  Associação cancelar os direitos de todos os portais que ele mediu. Fonte:
  webnovel.com, novel cap. 57.
- **Direitos:** a Associação **vende** os direitos a guildas e grupos privados;
  os portais altos ficam quase todos reservados pelas guildas grandes (novel
  cap. 57). A guilda grande tem vantagens, mas a Associação a **obriga** a
  cuidar de certos portais na emergência, com isenção de imposto. Fontes:
  tvtropes.org; gamerant.com (Guilds); webnovel.com cap. 57. Que caçador só
  entra em portal do próprio rank ou abaixo é só da gamerant.com (a confirmar).
- **Preço (rank C):** o grupo do Yoo Jinho compra direitos de portais C (150
  milhões de won no resumo do cap. 35; 100 milhões cada na novel); o Jinwoo
  revende três à Tigre Branco (Ahn Sangmin) a 300 milhões cada, fechados por
  600 milhões no total, e portais iguais no território da guilda saíam 70
  milhões mais baratos (cap. 37; anime ep. 10). As fontes se contradizem nos
  números. Fontes: solo-leveling.fandom.com (cap. 35, 37, só o resumo da
  busca), daddyjim.com (cap. 37).
- **Ruptura:** 7 dias até o dungeon break; morto o chefe, o portal fecha em
  cerca de 1 hora (a pedra de essência se coleta antes). Fontes: animehunch.com,
  fictionhorizon.com. **Bônus da Associação na ruptura: não achado na obra**
  (é criação do autor, camada 1).
- **Saque:** a pedra de essência sai do monstro morto (a renda principal); o
  cristal de mana se minera na mão (eletricidade não funciona na dungeon), por
  equipe de mineração de rank baixo da guilda. Vende-se no Leilão dos Caçadores
  (online e presencial, preços altos, mercado negro ao lado). Fonte:
  daddyjim.com (Mana Crystals, Korean Hunters Auction). Preço em won: não achado.
- **Portal Vermelho:** parece um portal azul comum (o de Kim Chul parecia B, o
  da Han Song-yi parecia C) e só se revela ao entrar; a entrada se fecha e
  ninguém de fora ajuda, nem um S; sai-se só matando o chefe, morrendo todos ou
  pela ruptura. Corta a mana depois de fechar, então de fora não se mede.
  Tempo: **1 hora fora = 1 dia dentro** (beebom.com; outras fontes dão a
  proporção ao contrário: conferir). Gelo, fome, elfos do gelo, chefe Baruka
  (nível S); 3 de 12 voltaram do grupo do Kim Chul. Anime S2 ep. 1–2. Fontes:
  beebom.com, fictionhorizon.com.
- **Portal Duplo:** uma dungeon escondida dentro de outro portal; a de fora é
  fraca (D), a de dentro muito mais forte (o Templo de Cartenon, S, feito pelo
  Arquiteto). Aparece duas vezes na obra. Fontes: fictionhorizon.com,
  sportskeeda.com, idntimes.com.
- **Mais da obra (2ª rodada, 29/11):** o Vermelho só ocorre em B ou acima
  (monstros B+), disfarçado de rank menor; dentro o tempo corre **mais rápido**
  (cerca de uma semana dentro, poucas horas fora: gamerant.com; 1 h fora = 1
  dia dentro: beebom.com; a proporção exata não está confirmada). Fora, o Ahn
  Sangmin chamou ajuda e o Baek Yoonho veio, mas ninguém entrou (anime S2 ep. 2,
  en.wikipedia.org/wiki/Solo_Leveling_season_2). Raridade: só "variante rara",
  sem número. O Duplo: morto o chefe do primeiro, o portal não fecha e revela a
  segunda dungeon (anime S1 ep. 1); "raríssimo", rumor entre caçadores; o de
  Cartenon foi **montado pelo Arquiteto** para achar o vaso do Ashborn
  (gamerant.com, double dungeon explained). Rupturas na obra: o golem (S1 ep.
  4, caçadores que chegaram não o feriram); Jeju (S anos antes; a 4ª operação
  das Associações da Coreia e do Japão, S2 ep. 8); Kamish (o 1º S, costa oeste
  dos EUA, 8 anos antes: os militares ofereceram **grande recompensa** ao S que
  viesse, 100+ vieram, quase todos morreram, os sobreviventes viraram Nível
  Nacional; cbr.com, cap. 135). A Associação completa grupo com sobreviventes e
  até presos por redução de pena (S1 ep. 8). O Jinho compra os direitos de
  vários portais C e enche a ficha do grupo com caçadores fracos (S1 ep. 10).
- **Frequência e distribuição por rank:** nenhuma fonte dá número.
- **Jeju:** portal S rompido 3 a 4 anos antes da história (formigas, Rei
  Formiga); a ilha foi fechada. Fonte: fictionhorizon.com.

Economia em won (pesquisa de 29/11; novel em tradução de fã, wuxiaworld.eu
cap. 1, 2, 24, 25; a webnovel.com recusou o acesso):
- **Cristal de mana por rank:** E, o menor, "menos de cem mil won" (cap. 1); C,
  "mais de dez milhões" no topo e "vários milhões" o menor (cap. 1 e 24). D, B, A
  e S: **não achado**.
- **Uma raide C inteira:** 49 cristais C avaliados em "pouco mais de 300 milhões"
  brutos; o Jinwoo vende e fica com ~180 milhões (cap. 24–25). É o mesmo porte do
  direito de portal C (100–300 milhões, cap. 35–37): **o direito vale perto do
  saque esperado**.
- **Imposto na venda:** **40%** para quem vende sozinho, **10%** para guilda,
  porque a guilda é obrigada a se mobilizar quando a Associação chama (cap. 25).
- **Diária de caçador fraco:** 2 milhões de won pelo dia de trabalho, em dinheiro,
  pagos pelo grupo do Hwang Dongsuk, empregador privado (cap. 24). O Jinho paga 2
  milhões por raide a cada caçador que só espera do lado de fora (fandom, arco do
  grupo do Jinho, só o resumo da busca).
- **Divisão:** o tesouro da raide se divide **em partes iguais** entre os que
  participam; na dungeon dupla, cada um ficou com o que pegou (cap. 2).
- **Custo de vida:** aluguel de 500 mil por mês (cap. 25); hospital da mãe
  "milhões de won por mês" (cap. 1; outro resumo diz "centenas de milhares":
  conflito); café, menos de 10 mil (cap. 25). A Associação dá ajuda médica ao
  caçador da folha dela, sem número (cap. 1).
- **Equipamento:** espada Kalion ~700 milhões, escudo ~500 milhões (cap. 24);
  espada de caçador D, "milhões" no leilão (fandom, cap. 65 da manhwa); artefato
  bom, "vários bilhões" (novel, só o resumo da busca).
- **Teto visto:** o Jinho oferece um prédio de **30 bilhões** de won pelas
  raides (doublesama.com, fictionhorizon.com; um trecho dá 30 trilhões, erro de
  tradução provável).
- **Proposta de guilda ao S:** as guildas disputam o Jinwoo (anime S2), mas
  **nenhum valor de contrato achado**.

## Sistemas

### S1 · Rede social em tempo real, com alcance pela fama
**O autor:** o que está na rede vira conhecimento público, mas **só até onde o
alcance chega**: o PC rank F que posta algo não faz todo mundo saber. Viralizar
tem **efeito** no mundo, não necessariamente consequência.
**Crítica:** a correção do autor fecha a maior falha (o "público = todos").
Recomendação: o post ganha uma **faixa de alcance** (bairro, cidade, nacional,
global) pela fama de quem posta, pelo rank do fato e pelo dado. O portador
"público" guarda o fato com a faixa, e o `knows` só responde sim para o NPC
dentro dela. Isso respeita AGENTS §13.4 sem escrever conhecimento em milhões de
NPCs. O boato de hoje (`_base/rules/social.json#rumor_propagation`, 1 a 180
dias) o SL sobrescreve por chave para "na hora, dentro da faixa".
**Correção do autor (29/11):** quem tem **vínculo** com quem postou também vê e
pode comentar, fora da faixa, em qualquer rank. E a fama traz **convite de
entrevista**: uma emissora quer entrevistar o PC pela fama dele, e aceitar cria
vínculo entre o PC e a organização. Leitura: o vínculo é a aresta de
`relationships/` (já existe); a emissora é facção, e o convite é decisão dela
pelo que sabe (papel NPC), com a fama como gatilho, nunca cota.
**Destino:** `engine+universo:solo_leveling` (faixa de alcance + portador
público; os canais e números no universo; inerte no MT).

### S2 · TV e imprensa
**O autor:** canais de imprensa; Rank S novo vai para a TV nacional e para a
rede; TV direto ou pelo celular.
**Crítica:** cânone do anime (S2 ep. 7). Mesmo motor do S1: a imprensa pauta
pelo tamanho do fato, não inventa pauta.
**Destino:** `universo:solo_leveling` sobre o S1.

### S3 · Fama integrada (rank público ≠ poder real)
**Crítica:** **já existe**: `world/fame.json#names.<nome>` (fama por nome, o
caso do Giraud). Falta fama de empresa/guilda e fama sem região (a rede é
global).
**Destino:** `engine` existente + dado do universo.

### S4 · Governança de empresas e guildas, investimento e eventos
**O autor:** guilda/empresa entra em portal, vende o que sai, investe (casas,
eventos; ex.: evento de beleza para as mulheres da guilda, com bonificação).
Tem de ser muito mais rápido que no MT: a tecnologia acelera tudo; o dinheiro
vai numa assinatura com o sim do PC; 40 bilhões de won compram a rapidez.
**Crítica:** forte. O `rpg-domain` tem ficha, membros, renda e sentimento, mas
é soberania e fecha por estação. Reaproveitar a ficha com ciclo curto e tipo
empresa/guilda, sem trono nem tratado; cada decisão pela ordem delegada.
**Destino:** `engine+universo:solo_leveling`.

### S5 · Obras e compras complexas: teto de 10 dias (autor: vale para tudo)
**O autor:** tudo, até prédio novo, fica pronto em no máximo 10 dias, e ainda
pode ser muito.
**Crítica:** aceito como física do mundo. Garantias: preço da tabela, nunca da
conta do PC (AGENTS §13.5); prazo escala com o porte até o teto; a espera é
agenda (princípio de ritmo), não turnos.
**Destino:** `universo:solo_leveling` (tabela de prazos e preços).

### S6 · Celular e feed simulado
**O autor:** o feed mostra números (ex.: Rank S novo: 400 mil curtidas, 200 mil
comentários, 100 mil compartilhamentos) e só os **comentários relevantes ao
PC**: o líder da Associação local, caçadores Rank S, a página de uma guilda,
páginas famosas (CNN; no Brasil, a Globo Internacional na TV). Massa anônima
ao fundo. Ser criativo.
**Crítica:** forte, é o "menu do mundo" moderno. Regras para não inventar fato:
o número sai da faixa de alcance do S1 (o exato é apresentação dentro da
faixa); um NPC nomeado só comenta se está na faixa e o comentário segue a
atitude dele por ele (papel NPC); a página de mídia é massa com nome, sem saber
o que o fato não diz.
**Destino:** `universo:solo_leveling` (formato da tela) sobre S1/S7.

### S7 · Portais: direitos, leilão, quem fecha, dungeon break
**O autor:** o celular lista os portais com rank e dono. C, B, A e S: a
Associação leiloa ou vende o direito. D e E: a Associação fecha, com
independentes ou contratados pelo governo (pouco lucro). Dungeon break existe,
e a Associação paga mais quando acontece.
**Crítica:** o coração do mundo. Pressão que nasce da física (7 dias até
romper, manhwa), passa no teste do PC que não faz nada. Relógio do engine; o
leilão cabe no `npc_contest`.
**Destino:** `engine+universo:solo_leveling` (portal como entidade com rank,
dono e relógio; geração, preços e o bônus de ruptura no universo).

**O autor (29/11):** portal **não é trama**: o PC olha o celular quando quer,
vê os portais e vai ou não vai. No graça livre, sem punição, nada puxa. O que
pode puxar é NPC: guilda ou Associação que quer o PC forte num portal (papel
NPC, S15). A trama pelo portal fica para quem joga o modo canônico com punição.
**Demiurgus:** de acordo. O risco que sobra não é drama, é **quem decide o fato**:
a lista tem de existir antes de o PC olhar, então nasce por tabela e dado, com
a verdade escondida (rank real, Vermelho) gravada na criação (AGENTS §8).

**Decididas (autor, 29/11):**
- **Q1:** portais nascem no tick por tabela e dado; o celular os lista a
  qualquer hora.
- **Q2:** só vira entidade (com relógio) o portal em que alguém com ficha mexe;
  o resto é fundo estatístico no feed.
- **Q3:** **dezenas de portais por dia** em Seul.
- **Q4:** direitos C–S por **leilão**; preço com a âncora da obra (portal C ≈
  100–300 milhões de won); o PC autônomo pode comprar.
- **Q5:** sem multa nem cassação. Na ruptura, a Associação e as guildas entram
  em jogo e mandam caçadores; a Associação paga **bônus em dinheiro**.
  (Leitura: a ajuda que o autor lembra do Jinwoo é do Portal Vermelho, S2 ep.
  2, onde ninguém pôde entrar; na ruptura a obra tem a recompensa dos militares
  no Kamish, cbr.com, que é a âncora do bônus.)
- **Q6:** tempo do Vermelho **fiel à obra** (dentro corre mais rápido).
- **Q7:** Vermelho e Duplo **como no cânone** (ver os fatos da obra acima).
- **Q8:** medida errada **tem que ter**.

- **Q5 (guarda, autor 29/11):** o bônus de dungeon break vai a quem conteve a
  ruptura **sem ser o dono** dos direitos do portal rompido.
- **Q7 (autor 29/11):** o Duplo **não** entra na tabela aleatória: é a porta do
  Sistema (o redespertar "como o Jinwoo" do S14, montado pelo Arquiteto) e, fora
  dela, só rumor. O Vermelho: B ou acima, disfarçado, selado, tempo mais rápido.

**Régua de tempo (autor, 29/11; medido):** a campanha real dura **semanas, não
meses**: nada no SL pode depender de um mês, e "1 por ano" é nunca. Medida
(`world/clock.json`, os dois repositórios): dante_silbern dia 24 (23 dias, 274
turnos), don_asura dia 22 (297), giraud_ashton dia 4 (66); a maior que o projeto
guarda é a dante_silverhawk do Grok Bot, dia 56 em 290 turnos (tag
arquivo/mestre-grokbot). Todas as mesas já jogam `world_pace: instantaneo`
(`universes/mushoku_tensei/rules/calendar.json#world_pace`: prazos ÷ 12, domínio
fecha por semana). **O SL nasce com o instantâneo como padrão**, e a régua de
calibrar é **a campanha de 20–30 dias**: o que é "raro" acontece 1 a 3 vezes nela.

**Números provisórios dos portais (Demiurgus, 29/11; esperam o OK):**

| peça | número | numa campanha de 23 dias |
|---|---|---|
| portais em Seul | 20–40 por dia; E 45%, D 30%, C 15%, B 7%, A 3% | ~700; ~20 A, ~50 B |
| portal S (Coreia) | fora da tabela diária: chance 1/7 por dia, local pela população | ~3 |
| Vermelho | 1 em 10 dos portais B+ **em que alguém entra** (de fora não se vê) | ~1 a cada 10 raides B+ do PC; notícia de um a cada poucos dias |
| aparelho falho | chance 1/15 por dia; contamina os portais medidos naquele dia | ~1–2 |
| ruptura de fundo | ~1 a cada 3 dias em Seul, quase toda E–C | ~7 (cada uma com o bônus em jogo) |

Revisão das anotações (régua de semanas): os prazos acima substituem os "1–2 S
por ano" e "um Vermelho por ano"; o S4 fecha o domínio pela semana do
instantâneo, nunca pela estação; o S1 já troca o boato de 1–180 dias pelo "na
hora"; a conferir no encaixe: `social.json#discovery_days` (30) e
`rewards.json#defer_max_days` (30), que no SL valem a campanha inteira.

## Sistemas do RPG antigo (autor, 29/11)

### S8 · Missão diária
**O autor:** dá o que dá no cânone (a caixa de recompensa). A penalidade foi
tirada no RPG antigo; aqui, **no graça livre não há penalidade**. Nunca jogou
campanha com penalidade.
**Crítica:** a missão diária é rotina, não história: passa no teste do PC que
não faz nada. Leitura do Demiurgus a confirmar (P5): penalidade só no modo
canônico, como opção de mesa.
**Destino:** `universo:solo_leveling`; penalidade = `opcao_de_mesa`.

### S9 · Loja do Sistema, ouro e inventário
**O autor:** como no cânone, sai do Sistema: caixas para comprar, ouro do
Sistema, drop de monstro às vezes, habilidades novas e melhoria de habilidade.
Pedra de mana do Sistema vira ouro; o que sai da dungeon se vende por dinheiro
(won) ou contrato.
**Crítica:** duas moedas (ouro do Sistema e won) e duas origens de item. O
risco é a loja virar pescaria: preço e item inventados na hora inflam o PC sem
medida. Recomendação: catálogo da loja por rank, com preço fixo, e o drop pela
tabela do monstro (memória `recompensa-com-impacto`: peso pelo rank do feito).
O inventário já existe no engine. **Autor (29/11): tem que ter**; existia no
RPG antigo e se perdeu.
**Destino:** `engine+universo:solo_leveling` (segunda moeda e catálogo no
universo; inventário existente).

### S10 · Status e classe
**O autor:** os status do cânone; a classe o Sistema gera de acordo com o
personagem, mas dá as escolhas.
**Crítica:** forte e coerente com o "Sistema que lê você". Os status do
Jogador (pontos por nível) convivem com os atributos do engine: risco de dois
números para a mesma coisa. Recomendação: o status do Sistema **é** o
atributo do engine para o Jogador (mesmo número, nome do SL), e o nível dá
pontos para distribuir.
**Autor (29/11):** sim: o atributo do engine é o do personagem e aparece na
interface do Sistema. A diferença é que o Sistema o sobe a níveis absurdos: no
MT, 30+ já é Divindade; no RPG antigo chegou a **300 em cada atributo**,
inclusive Carisma e **Sorte** (a Sorte foi acréscimo do autor).
**Crítica:** a física aguenta sem código novo, mas os números precisam ser do
universo. Hoje `_base/rules/attributes.json` dá modificador
`floor((valor − 10) / 2)`: 300 vira +145 contra CDs feitas para gente de 8 a 30.
A camada base já deixa o universo trocar números e nomes (T-017), e as faixas de
escala (`task_bands`, `scale_bands`) fazem o feito casual sem dado. O SL define
a própria régua (de 10 a 300+) mapeada nas faixas. ⚠️ Os status do Sistema no
anime são Força, Vitalidade, Agilidade, Inteligência e Percepção; **Carisma e
Sorte não são do anime** (P9).
**Autor (29/11, P9):** **Carisma entra** (criado, fora do anime) para o jogo
social: relacionamentos, efeito casual, testes de mentira, persuasão. Sem a
camada de corte do MT (o social de elite e profissional), que não serve ao SL.
**Sorte é opcional, ofertada pelo Mestre** (P10).
**Destino:** `engine+universo:solo_leveling` (nível/pontos só no SL; inerte no
MT, que progride por rank).

### S11 · Exército de sombras e invocação
**O autor:** igual ao cânone, com **a fala que o jogador escolhe** para a
extração. As sombras evoluem de patente (ex.: General → Marechal).
**Crítica:** forte. A fala casa com a memória `pc-diz-o-nome-da-magia`. Cada
sombra nomeada é NPC com ficha e lealdade; a massa é tropa na escala da
memória `multidao-na-escala-da-populacao`. Extração pelo dado com as 3
tentativas e os limites da manhwa. A invocação pode valer em dois mundos
(Naruto tem kuchiyose): primeiro teste para `engine` é a sandbox do Naruto.
**Destino:** `engine+universo:solo_leveling` (servo invocado genérico; regras
de extração e patentes no universo).

### S12 · Fragmento de alma (PC de outra obra)
**O autor:** a melhor campanha: um Jogador do Sistema que era o Alucard
(Hellsing Ultimate), renascido depois de morrer contra o Father Alexander. Na
quest de Job Change para Monarca das Sombras, derrotou o Alexander, que virou
o primeiro General e depois Marechal; no fim, o PC virou o **Rei Vermelho de
todas as Sombras** (referência a Drácula). Manter essas liberdades.
**Crítica:** forte e já tem molde: é a origem **reencarnado** do MT, com as
memórias `poder-de-obra-sem-nerf` (justo do cânone de lá) e
`reencarnado-incopiavel`. O que entra de fora mora na **campanha** (origem e
ficha do PC), nunca no universo: assim não quebra a separação dos mundos. A
quest de Job Change sob medida é o Sistema lendo o PC (S10).
**Destino:** `engine` existente (origem reencarnado) + campanha. **Autor
(29/11): entra.**

### S13 · Dungeon instantânea e chave de portal
**O autor:** existe; o próprio Sistema dá, como no cânone.
**Destino:** `universo:solo_leveling` (item do catálogo S9 + portal S7).

### S14 · Redespertar
**O autor:** o Jogador escolhe começar já com o Sistema (o normal) ou passar
pelo redespertar como o Jinwoo, se quiser. Para caçador comum é canônico: raro,
pode acontecer.
**Crítica:** para o caçador comum, raro = oráculo com probabilidade fixada
antes e o porquê gravado (AGENTS §8), nunca o Mestre escolhendo.
**Destino:** `universo:solo_leveling` (escolha da sessão zero + chance do
oráculo).

### S15 · Contratos de caçador
**O autor:** ofertas de contrato aparecem, sem obrigação; o PC pode montar
guilda ou ser autônomo, e pode **fundar a própria guilda** no fim (canônico:
a Guilda Ahjin do Jinwoo). Regra do autor: sempre o cânone do anime.
**Crítica:** cânone (as guildas disputam o Jinwoo depois do Rank S). A oferta
é decisão do NPC da guilda com o que ela sabe (faixa de alcance do S1), não
cota do Mestre.
**Destino:** `universo:solo_leveling` (papel NPC existente).

## Decididas (autor, 29/11)

- **P4:** ordem delegada no **engine geral**.
- **P5:** penalidade da missão diária = **opção de mesa**, escolhida na sessão
  zero.
- **P6:** patrono por enquanto **só o Sistema**.
- **P7:** caçador comum **sem patrono**.
- **P8:** a ordem numa operação **e** a espera resolvida, sem skip (ver o
  princípio de ritmo); a solução do Demiurgus espera o OK.
- **P9:** Carisma entra (social sem corte); Sorte opcional, ofertada pelo
  Mestre.

- **P10:** Sorte ofertada **dos dois jeitos** (escolha na sessão zero e
  recompensa do Sistema). Mexe em **drop, loot e crítico**. O crítico vale em
  qualquer teste do PC, Carisma inclusive. **Nunca no oráculo**: o fato do
  mundo não dobra para o PC.

### S16 · Sorte (criada, fora do anime)
**Regra-mãe:** a Sorte mexe só no que é **do PC** (a rolagem dele, o que ele
recebe), nunca no fato do mundo (oráculo, encontro, portal que surge, decisão
de NPC).
**Decidido (autor, 29/11):** drop e raridade do loot (caixas do Sistema
inclusive); crítico em todo teste do PC (amplia a faixa do crítico, também nos
de Carisma).
**Propostas do Demiurgus (esperam o OK):**
- **Rerrolar:** N vezes por dia o PC rola de novo um teste dele, pelo engine.
  Fonte: o talento Lucky do D&D 5e (3 pontos de sorte por descanso longo).
- **Resistir a condição:** veneno, maldição, paralisia, medo. Fonte: Shin
  Megami Tensei e Persona, onde a Sorte reduz a chance de sofrer condições.
- **Jogo de azar e aposta:** o lado do PC na disputa. Fonte: Fallout 3 e New
  Vegas (Sorte sobe o ganho no cassino).
- **Fuga:** a chance de escapar de um combate que vai mal. Fonte: Persona.
**Fora (quebraria a simulação):** encontro aleatório e geração de portal
(Fallout 1 e 2 usavam a Sorte para isso; aqui seria fato do mundo), oráculo,
reação de NPC (isso é Carisma).
**Risco:** com Sorte 300, a faixa do crítico sem teto vira crítico em quase
todo dado. A faixa cresce pela régua do universo com um teto (opinião, sem
fonte: crítico em 15–20 no máximo).
**Destino:** `engine+universo:solo_leveling` (o atributo e a faixa de crítico
no universo; a rerrolagem é mecanismo genérico, inerte no MT).
**Autor (29/11):** OK nos quatro usos e no teto do crítico. OK no desenho da
ordem delegada: montar a leva (engine geral, os dois repositórios).

### S17 · Apostas e jogos de azar
**O autor:** não existe no mundo e tem de existir; por enquanto só no SL.
Lugares: casa noturna com garotas de programa (o bordel do MT) com apostas e
jogos, ou bar com apostas e jogos.
**O que já existe:** `checks.json` tem o jogo de estratégia (teste oposto de
INT, a aposta vai a quem vence) e as apostas entre dois NPCs sem o PC agir
(duelo, briga, corrida: o resultado é fato do mundo). Falta o **jogo da casa**
(roleta, dados, cartas contra a banca) e a aposta como operação de dinheiro.
**Crítica:** forte, dá ao dinheiro do caçador um destino com risco e gera vida
noturna sem forçar história. Desenho proposto:
- **jogo da casa:** a vantagem da casa é número fixo da tabela, rolada pelo
  engine; a Sorte do PC entra só no crítico e na rerrolagem dele (S16);
- **jogo de habilidade** (pôquer): teste oposto contra NPC (Carisma no blefe,
  Percepção na leitura), como o jogo de estratégia que já existe;
- **a casa reage:** quem ganha demais é decisão do dono (limite de mesa,
  convite a sair, segurança), papel NPC, como o cassino real faz. É o freio
  contra Sorte 300 virar dinheiro infinito, sem regra que force.
**Destino:** `engine+universo:solo_leveling`. O jogo da casa é genérico (o MT
tem dados de taverna), mas pela regra "só para erro que acontece" nasce inerte
no MT, ligado só no SL (autor: "por enquanto fica no SL").

### S18 · Vida noturna e garotas de programa
**O autor:** no MT, as cortesãs ficam presas aos bordéis. Num mundo
tecnológico elas estão em toda a **vida noturna**: bares, casas noturnas, onde
encaixar. Não em lugar que não encaixa.
**Crítica:** coerente e mais realista para o mundo moderno. Pontos a fixar:
- **onde:** etiqueta de lugar "vida noturna" (bar, casa noturna, karaokê,
  hotel, salão privado); o elenco da cena (`scene_cast`) pode trazê-las só
  ali. Memória `encontros-reais-muitas-racas`: adultas com ação própria e
  retrato rico, nunca fila;
- **a lei do lugar** (D4, o mundo inteiro): fato real a confirmar com fonte, a
  Coreia do Sul pune a prostituição desde 2004 e o mercado vive na vida noturna
  (room salon, karaokê com acompanhantes). Pela memória
  `decisao-aplicada-vale-ja`, a lei do país diz o risco (polícia, chantagem),
  não proíbe a cena. Cada país tem a sua (`laws.json` por país);
- **o celular** (S6): contato por aplicativo ou agência é a forma moderna
  (opinião, sem fonte); o feed não expõe o PC sem fato que o exponha.
**Destino:** `universo:solo_leveling` (lugares, elenco, leis por país); a
política de conteúdo já cobre (só adultas, cena sem teto).
**Autor (29/11):** OK no S17. No S18, **sem proibição de prostituição** no
mundo (decisão do projeto: o anime não trata disso, e a lei real da Coreia fica
fora). Contato por aplicativo, por agência ou direto pelo celular: mais opções.

### S19 · Régua de poder
**Autor (29/11): até 30 para humanos normais.** A graça é o Sistema
**quebrar** a escala: o Jogador passa de 30 e chega a 300, os outros não. A
proposta abaixo (S até 250) fica **recusada**; vale a régua nova:

| índice | faixa | atributo | quem |
|---|---|---|---|
| 0 | não despertado | 8–13 | pessoa regular |
| 1 | Rank E–D | 14–17 | o caçador fraco |
| 2 | Rank C–B | 18–20 | o grosso das guildas |
| 3 | Rank A | 21–25 | a elite oficial |
| 4 | Rank S e Nível Nacional | 26–30 | o teto humano; o Nacional no topo (28–30) |
| 5 | divindade encarnada | 31–40 | Monarcas e Governantes (proposta, P11) |
| 6 | além | 41–500 | **só o Jogador do Sistema** |

**Autor (29/11, reforço):** a régua do MT é a base porque respeita o RPG; em
nenhum mundo alguém passa de 30, e 30+ é divindade encarnada. Números acima e
múltiplos (até 500) são **só do Jogador do Sistema**, que tem de ser
desequilibrado mesmo; nada de equilibrar.
**Leitura do Demiurgus:** vale a pena e é o caminho mais barato: a escala, o
modificador (`floor((v − 10) / 2)`) e a regra do feito casual são os da base,
sem dado novo nem código. O que é só do SL é o Sistema subir o atributo do
Jogador além de 30 (S10). Com 300, o Jogador tem +145 e passa por tudo humano
sem dado (memória `pc-overpower-efeito-colateral`).
**Um cuidado:** Carisma 300 mede **quão bem** o PC convence, nunca apaga o que
o NPC quer (papel NPC, AGENTS §13.6 e §9). Sem isso, Carisma alto vira
controle mental e o mundo para de ter vontade própria.
Perda conhecida: o "S largo" do Chugong cabe só em 26–30.
**Autor (29/11, P11):** Monarcas e Governantes em 31–40.
**Pontos do Jogador (obra):** 5 pontos de status por nível; missão dá 3
(novel cap. 14, webnovel.com; os guias do *Arise* dizem o mesmo da manhwa).

#### Proposta anterior (recusada pelo autor, 29/11)
**Fatos da obra:**
- Ranks E, D, C, B, A, S, fixos no despertar pela mana medida. O caçador
  comum não cresce depois de despertar; o Jinwoo é a exceção, pelo Sistema.
  O Redespertar é a outra (S14). Fontes: fandomwire.com, twinfinite.net.
- **O S é largo:** Chugong disse que a distância entre caçadores S pode ser
  quase a mesma que entre um E e um A. Fonte: comicbook.com.
- O S é raro: um punhado por país, umas centenas no mundo (solo-leveling
  fandom wiki). O Jinwoo é o 10º S da Coreia (anime, S2 ep. 7). O Nível
  Nacional é um patamar não oficial acima do S.
- Status do Jogador: Força, Vitalidade, Agilidade, Inteligência e Percepção,
  mais o Carisma e a Sorte deste projeto. Os guias do jogo *Arise* falam em 5
  pontos por nível; o número da manhwa está a confirmar.

**O que o engine já tem:** cada universo define as próprias 7 faixas de escala
(`scale_bands`, índices 0 a 6) e o próprio modificador. O Naruto já faz isso,
com escala 1–20 e atributo cru. Com 2 ou mais faixas de distância, o feito é
casual, sem dado (`task_bands`, SM §6). Ou seja, a régua do SL é **dado do
universo**, sem código novo.

**Proposta de faixas** (opinião calibrada pelos fatos acima; a medir com
simulação antes de valer):

| índice | faixa | atributo | quem |
|---|---|---|---|
| 0 | não despertado | até 13 | pessoa regular |
| 1 | Rank E–D | 14–30 | o caçador fraco |
| 2 | Rank C–B | 31–60 | o grosso das guildas |
| 3 | Rank A | 61–100 | a elite oficial |
| 4 | Rank S | 101–250 | largo, como Chugong disse |
| 5 | Nível Nacional | 251–500 | Thomas Andre, os vasos dos Governantes; os 300 do RPG antigo caem aqui |
| 6 | além | 501+ | Monarcas, Governantes |

- **Modificador:** `floor(valor / 10)`, de modo que 300 dá +30, nunca +145.
- **CD por rank** (`--dc mundo:<rank>`): a CD da faixa fica perto de 11 mais
  o modificador típico dela, assim quem está na faixa passa em cerca de metade
  das vezes. E 12, D 13, C 15, B 17, A 20, S 28, Nacional 48.
- **Efeito:** o S contra uma tarefa A rola com folga grande; o A contra uma
  tarefa S quase nunca passa; o S contra uma tarefa C–B é casual, sem dado.
- **O rank público e o poder real (D6):** o rank é rótulo da Associação, fixo
  no despertar; o poder é a faixa do atributo. O Jogador sobe de faixa e o
  rank público fica para trás até a reavaliação. É o fake rank, sem regra
  nova: a fama por nome (S3) já separa o que o mundo acha do que é.
**Riscos:** (1) 7 faixas para 8 degraus da obra: E e D, C e B dividem uma
faixa. (2) Sem mesa do SL, os números são palpite até uma simulação
(`bench_escala`, como no MT) medir. (3) Monarca na faixa 6 vira "narrar como
fenômeno": o PC Monarca (o Rei Vermelho) também.
**Destino:** `universo:solo_leveling` (dados), sobre o mecanismo existente.

### S20 · Economia em won (em decisão, 29/11)
**O que calibra:** o leilão dos portais (S7), a loja e o leilão de itens (S9), a
guilda (S4) e o que o PC pobre sente. Fatos da obra em "Economia em won" acima.
**O que o engine já tem:** `_base/rules/economy.json` (regras de preço,
`anti_inflation`, `anti_misery`, dinheiro de NPC, ordens) e o molde do MT
(`unit`, `items`, `quest_rewards`, `acquisitions_gold`, `rent`, `business`,
`soldo`, `income_sources`). O SL é **dado do universo** nesse molde, sem código
novo. ⚠️ O MT conta aluguel por ano e renda e soldo por mês: na régua de 23 dias
isso dispara uma vez ou nunca; no SL a conta é por dia ou semana.

**Curva do cristal (medida contra os dois pontos da obra, E e C):**

| curva | E | D | C | B | A | S | raide C (49 cristais) |
|---|---|---|---|---|---|---|---|
| ×10 por rank | 50 mil | 500 mil | 5 mi | 50 mi | 500 mi | 5 bi | ~245 mi ✓ (obra: ~300 mi) |
| ×10 até C, ×5 depois | 50 mil | 500 mil | 5 mi | 25 mi | 125 mi | 625 mi | ~245 mi ✓ |
| ×5 por rank | 80 mil | 400 mil | 2 mi | — | — | — | ~98 mi ✗ (fora da obra: descartada) |

Acima de C é opinião (a obra não dá número). Na ×10, uma raide A rende ~25 bi
(perto do prédio de 30 bi do Jinho); na suave, ~6 bi.
**Direito do portal:** preço de reserva pela fração do saque esperado (a obra:
direito C 100–300 mi para ~300 mi brutos); a guilda dá lance pelo que espera
ganhar (papel NPC, `npc_contest`).
**Imposto 40% / 10%:** cânone e alavanca sem força: empurra o PC autônomo para a
guilda (S15) sem regra que obrigue.

**Decididas (autor, 29/11):**
- **Portais, mundo quente:** "faça o mundo mais quente e frenético". O Vermelho
  fica em 1 em 10 dos B+ (~7 em Seul por campanha). O S sobe (proposta abaixo).
  Leitura: os ~2–3 S eram só a Coreia, de fundo; o mundo inteiro (D4) e as
  chaves e dungeons do Sistema (S13) já davam mais S ao PC.
- **Cristal:** ×10 por rank (E 50 mil, D 500 mil, C 5 mi, B 50 mi, A 500 mi,
  S 5 bi), `provisional` acima de C.
- **Imposto:** 40% para quem vende sozinho, 10% para guilda, como na obra. **Guarda
  do autor:** a mobilização da guilda não pode virar alavanca do Mestre para o PC
  aceitar o que a Associação quiser (proposta abaixo).
- **Custo de vida:** preços reais de Seul onde a obra cala, marcados como fonte de
  fora; a conta por dia ou semana, nunca por mês.

**Propostas do Demiurgus (esperam o OK):**
- **S quente:** Coreia 1 a cada 2 dias (~11–12 por campanha); fora da Coreia, pela
  população do país. O que a Associação não consegue lotar rompe pelo dado: a
  ruptura S é catástrofe de fundo, consequência do mundo, não punição.
- **Convocação da guilda:** só nasce de evento da tabela (portal S ou ruptura que a
  Associação não fecha), nunca da escolha do Mestre; chega como pedido no celular,
  igual a uma oferta de contrato (S15); recusar não tem multa nem cassação (Q5) e
  não tira o imposto de 10%; o que muda é só o que a Associação, como NPC, acha da
  guilda.

**Decididas (autor, 29/11, 2ª rodada):**
- **Portal S na Coreia:** **1 a cada 5–7 dias, com intervalo sorteado** (para não
  ficar fixo): o próximo S nasce 1d3+4 dias depois do último; o primeiro, em 1d7.
  Numa campanha de 23 dias: **3 a 4 na Coreia**, mais os de fora (pela população
  do país) e as chaves do Sistema. Substitui o "1/7 por dia" e a proposta de 1 a
  cada 2 dias.
- **Convocação:** vale a proposta (só por evento da tabela, pedido no celular,
  recusa livre, os 10% ficam). **E na calamidade tipo Jeju** (cânone: a
  Associação chamou o Jinwoo para a operação de Jeju), a Associação pode tentar
  **recrutar o PC sem guilda** ou **pedir a ajuda dele**: o mesmo pedido, com a
  mesma recusa livre.

**Decididas (autor, 29/11, 3ª rodada):**
- **Autônomo:** como na obra (divisão igual; diária fixa de carregador e minerador,
  2 mi no E, ×10 por rank). **O PC com o Sistema pode ir solo**, como o Jinwoo:
  fica com o saque inteiro (menos os 40% de quem vende sozinho).
- **Leilão:** **lance mínimo de 1/3 do saque esperado.** O teto de 90% sai: era
  regra para a vontade da guilda, e a vontade é do NPC. **A revenda é negociação
  livre** com o NPC comprador, sem teto: ele paga pelo que quer (papel NPC).
  Conferido na obra (cap. 37, anime ep. 10): o Jinwoo pediu 300 mi por portal e
  fechou **três por 600 mi (200 mi cada)**; os portais C iguais saíam **70 mi mais
  baratos** no mercado (~130 mi). A Tigre Branco pagou acima do mercado para
  acertar as contas com um caçador que ela espionava. Com o mínimo de 1/3 (~100 mi
  num C), comprar por 100 e revender por 200 cabe; a 300 cabe se o comprador
  quiser tanto.
- **Contrato de guilda:** a oferta é **do dono da guilda** (NPC), e é criativa:
  parte da fortuna, ações (percentual da guilda), quantia mensal, parte da raide,
  luvas, ou uma mistura. O NPC monta a oferta pelo que quer do PC e pelo que tem.
  **Guarda da régua (Demiurgus):** a quantia mensal se paga por semana, na
  proporção; numa campanha de 23 dias, o pagamento por mês cairia 0 ou 1 vez.

#### Pesquisa de 29/11 para a economia (agentes; a decidir com o autor)
**Ouro do Sistema (novel, wuxiaworld.eu):** sai da dungeon instantânea (cap. 24)
e da **venda de drop na Loja** (três Molares de Cérbero a 150 mil de ouro cada,
saldo 562.362, cap. 29). Saldo de 112 mil é "pouco para algo útil"; o topo da Loja
custa **10 bilhões de ouro** (cap. 24), o meio "milhões e milhões" (cap. 29).
**Nenhum câmbio ouro↔won achado** (caps. 22–31); o cristal vai ao mercado em won.
Preço de poção e chave: não achado (o "100 de ouro" da poção é de jogo de fã).
Missão diária (cap. 10): recuperação total, **3 pontos de status**, 1 caixa
aleatória; a missão de emergência dá 10 pontos (cap. 23). Ouro por abate: não achado.

**Preços reais de Seul** (fonte de fora, 2024–2026; Numbeo é média de usuário;
1 USD ≈ 1.330–1.350 won):
| item | won |
|---|---|
| refeição barata / jantar a dois / café | 12 mil / 90 mil / 5,4 mil |
| chope / táxi (bandeirada + km) / metrô | 5 mil / 4,8 mil + 800 / 1.550 |
| one-room ou officetel, aluguel | 0,7–2 mi por mês, depósito 5–20 mi |
| apartamento 3 quartos, aluguel | 2–4 mi por mês |
| apartamento médio de Seul / Gangnam, compra | 1,64 bi / 1,98 bi (KB, 2026) |
| cobertura Hannam The Hill | 17,5–19 bi (recorde abr/2026) |
| prédio comercial em Gangnam | 16–40 bi (vendas de 2025–2026) |
| Avante / Genesis G80 / Mercedes S / Maybach / Lamborghini Revuelto | 24–32 mi / 60–87 mi / 154 mi / 317–407 mi / 883 mi |
| hotel 5 estrelas / Signiel | ~330 mil / 0,8–1 mi por noite |
| quarto individual de hospital | 210–320 mil por dia (2021) |
| room salon / camarote em balada de Gangnam | 150–500 mil por pessoa, a noite cheia passa de 1 mi / 350 mil–1 mi |
| salário mínimo / médio líquido / Samsung / médico | 2,16 mi por mês / 4,6 mi por mês / 158 mi por ano / 285 mi por ano |
Fontes: numbeo.com, mbiz.heraldcorp.com (KB), asiae.co.kr, koreatimes.co.kr,
koreajoongangdaily.com, koreaherald.com, wageindicator.org, biz.newdaily.co.kr;
vida noturna só de guia de balada (anedótico).
**Leitura:** a obra e o real fecham: a diária de 2 mi do caçador E é ~1 mês de
salário mínimo; o prédio de 30 bi do Jinho fica na faixa real dos prédios de
Gangnam (16–40 bi).

**Mais won na obra (agente, 29/11):** quase nada acima de C. Leilão dos Caçadores:
o lance mínimo "começa em dezenas de milhões" (novel, wuxiaworld.eu cap. 95, um
taxista fala). Ahjin × Cavaleiros (Park Jong-soo): "por uma taxa", sem número; um
review fala em 50/50 do lucro (não confirmado). Hwang Dong-soo nos EUA: pago
"enormemente", sem número. Recompensa de Jeju e preço do Elixir: não achados.

## Facções e elenco até Jeju (pesquisa de 29/11, fontes de fã, conferir no encaixe)
- **Associação:** Go Gunhee, presidente e rank S; Woo Jinchul, rank A, da
  fiscalização. Certifica, mede, monitora portais; a 4ª operação de Jeju com o
  Japão (en.wikipedia.org/wiki/Solo_Leveling_(TV_series); sportskeeda.com).
- **Guildas grandes:** Caçadores (Choi Jong-in, S, mago de fogo; vice Cha Hae-in);
  Tigre Branco (Baek Yoonho, S, forma de fera); Cavaleiros (Park Jong-soo; Kim Chul
  e Baek Minho, A); Fama (Ma Dongwook, S, tanque de lança e escudo); Lim Taegyu
  (S) numa guilda que as fontes chamam de Fiend ou Reapers. ⚠️ **A nomenclatura
  conflita** (beebom.com, oneesports.gg, sportskeeda.com, gamerant.com).
- **S da Coreia:** Jinwoo (o 10º), Baek, Choi, Cha, Lim, Ma, Go Gunhee, Min
  Byung-gyu (curandeiro, morre na 4ª Jeju), Lee Eunseok (morre na 3ª; talvez só da
  novel) (oneesports.gg; en.wikipedia.org; animenewsnetwork.com ep. 25).
- **Japão:** Goto Ryuji (o mais forte do Japão, Draw Sword, morto de um golpe pelo
  Rei Formiga); Sugimoto Reiji, Hoshino Minoru; o presidente Matsumoto queria
  usar Jeju para reivindicar a ilha (en.wikipedia.org).
- **Nível Nacional:** Thomas Andre (EUA, Scavenger), Christopher Reed (EUA), Liu
  Zhigang (China), Siddharth Bachchan (Índia) (beebom.com).
- **Monarcas no fim da S2 (anime):** Sillad (Geada) e Rakan (Presas) passam a
  investigar o Jinwoo. O Arquiteto: não citado no anime (en.wikipedia.org).
- **Retratos com fonte:** Cha Hae-in (olhos cinza, cabelo chanel curto, armadura
  vermelha); Ma Dongwook (corpulento, meia-idade, cabelo preto volumoso, barba por
  fazer); Yoo Jinho (rank D, cabelo raspado cor de creme, olhos cinza). Woo Jinchul,
  Go Gunhee, Sung Jinah, Ahn Sangmin, Lim Taegyu e Hwang Dongsoo: retrato não achado.

**Ouro e drop (autor, 29/11, 4ª rodada):** **sem câmbio, como na obra.** Dois tipos de
drop: o **físico** (cristal de mana, material) se vende por won; o **do Sistema** vai
ao inventário e se vende à Loja por ouro (Molares de Cérbero, cap. 29). **A ponte da
obra:** o item do Sistema, materializado, é objeto do mundo e vai ao mercado em won. A
Knight Killer custou **2,8 milhões de ouro** na Loja e a avaliação do Leilão dos
Caçadores deu **~100 milhões de won**; o Jinwoo pensou em vender para comprar o
equipamento contra fogo do Castelo do Demônio (venda não confirmada); a Orbe da
Avareza ele não vendeu (solo-leveling.fandom.com Chapter_79 e Episode_19, só o
resumo da busca; gamerant.com, "Jinwoo is underutilizing the shop").
**Leitura do Demiurgus:** a ponte é cânone e entra. O risco é o laço infinito (comprar
com ouro, vender por won): o freio é o mercado como NPC (o comprador paga pelo que
quer; muita peça igual baixa o lance; item sem origem chama a atenção da Associação),
nunca uma regra que proíba. Se o Sistema compra cristal físico: não achado na obra.

**Decididas (autor, 29/11, 5ª rodada):**
- **Vermelho por dentro:** **dois relógios, ×24.** O relógio do mundo avança 1 hora
  por dia dentro; dentro, um relógio de cena só para fome, frio e cansaço; nada do
  mundo (agenda, entregas, relógios de facção) dispara pelo de dentro.
- **Monarcas e Governantes:** **como no cânone**, no ritmo da obra: podem levar até
  um ano e são do jogo de topo, para a campanha de 1 mês a 1 ano (exceção do autor à
  régua de 23 dias). O Mestre "não fica sem o que fazer": é a carta na manga dele.
  **Regra do autor (camada 1, vence a obra):** derrotados os Monarcas e os
  Governantes, **os portais e os poderes continuam**. Na manhwa, o Jinwoo usa a Taça
  da Reencarnação, volta o tempo e os portais deixam de existir; aqui isso acabaria
  o RPG, então não acontece.
  **Guarda do Demiurgus (proposta):** "carta na manga" que o Mestre puxa quando quer
  é drama por cota (memórias causa-antes-de-drama, historia-sem-regra-que-force). A
  carta tem de ter data ou relógio fora da mão do Mestre (ver a pergunta).
- **Início:** **o jogador escolhe o marco** na sessão zero: antes do Portal Duplo,
  entre o Duplo e Jeju, ou depois de Jeju (onde o anime para; daí pela manhwa).
- **Loja:** âncora da obra aprovada: a Knight Killer (2,8 mi de ouro ≈ 100 mi de
  won), ×10 por rank como o cristal, provisional.
- **Bônus de ruptura:** **maior que 1/3**, porque a ruptura é urgência para a
  Associação (número na pergunta seguinte).

**Decididas (autor, 29/11, 6ª rodada):**
- **Bônus de ruptura:** **1× o saque esperado** do portal rompido, mais os cristais
  do que o PC mata; sem imposto (é pagamento, não venda). Ruptura C ≈ 390 mi, 2,7×
  a raide solo (~147 mi líquidos). O dono do portal não recebe.
- **Monarcas: fila da obra + sinais.** Os grandes eventos chegam como notícia nas
  datas da obra, contadas do marco da sessão zero (o mecanismo da fila do Naruto,
  `engine/world.py#canon_queue_due`); a obra diz só "vários meses" de Jeju à crise do
  Japão (gamerant.com), então o intervalo entra `provisional`. Antes deles, os
  Monarcas agem como facção que investiga, só com motivo e vetor: 1 a 3 sinais por
  campanha. O Mestre nunca adianta.
- **Sem o Jinwoo, o mundo resolve pelo dado:** o evento da fila que a obra resolveu
  pelo Jinwoo acontece com quem está lá, e o desfecho sai do oráculo com a
  probabilidade fixada antes, pelo poder dos presentes; o PC pode entrar e mudar.

#### Pesquisa de 29/11: patentes das sombras e a fila dos Monarcas (fontes de fã)
**Patentes, da menor à maior:** Normal → Elite → Cavaleiro → Cavaleiro de Elite →
Comandante/General → Marechal → Grão-Marechal. Os nomes do meio variam entre as
fontes ("Commander/General" ou "Marshal/Commander"). Equivalência dita: Normal perto
de caçador C, Elite ≈ B, Cavaleiro ≈ A, Cavaleiro de Elite ≈ A alto a S baixo
(Iron, Tank, Kaisel), General ≈ S (Tusk, Greed, Jima), Marechal acima (Igris, Beru),
Grão-Marechal só um por vez (Bellion). A patente sai do poder do extraído **em
relação ao extrator** na hora da extração e **sobe conforme os dois crescem**; a
partir de Comandante a sombra fala. Fontes: sportskeeda.com (shadow grades, snippet),
sung-jin-woo.in/shadow-army, beebom.com, criticalhits.com.br. ⚠️ Igris aparece como
Cavaleiro de Elite numa fonte e Marechal noutra (promovido ao longo da obra).
**Fila:** Rakan sente o poder do Monarca das Sombras em Jeju **vários dias** depois
de Jeju; os Governantes abrem o portal S de Tóquio **vários meses** depois de Jeju;
na mesma época os Monarcas caçam os Governantes no mundo e matam o Christopher Reed;
depois vêm a guerra dos Monarcas e o Antares (solo-leveling.fandom.com, Japan Crisis
Arc e Monarchs, só os resumos da busca; gamerant.com). **Nenhuma fonte dá dias ou
meses exatos.** A Taça volta o tempo dez anos (sung-jin-woo.in), e aqui não volta
(T-039).

**Decididas (autor, 29/11, 7ª rodada):**
- **Patentes na régua:** Normal e Elite 18–20 (C–B), Cavaleiro 21–23 (A),
  Cavaleiro de Elite 24–26, General 26–28 (S), Marechal 29–30, **Grão-Marechal 31–35**
  (só um por vez): a única sombra acima do teto humano, porque o exército é extensão
  do Jogador. Os Monarcas e os Governantes seguem em 31–40 (P11).
- **Promoção por feito, nunca acima do Jogador:** a sombra sobe uma patente quando
  tem um feito do rank da patente seguinte e o Jogador já está acima dela (recompensa
  por marco; 0 a 2 promoções de General a Marechal numa campanha de 23 dias).
- **Fila sorteada, provisional, contada do fim de Jeju:** sinal do Rakan em 3–6 dias;
  portal S de Tóquio em 60–120; Christopher Reed morto até 10 dias perto de Tóquio;
  guerra dos Monarcas 20–40 depois de Tóquio; Antares 30–60 depois (4 a 7 meses no
  total). Antes de Jeju: a 4ª operação em 15–30 dias do marco "entre o Duplo e Jeju"
  e em 60–90 do marco "antes do Duplo".
