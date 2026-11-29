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
