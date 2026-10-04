# Sessão zero — Klein Caelwyn (ficha fechada com o jogador, 2026-10-04)

> Criação feita **passo a passo** a pedido do jogador (não Express). Tudo
> abaixo foi aprovado. É a fonte para o turno `T000001` (`creation.setup`):
> transpor para entidades, config, relações, fios e cena **pelo engine**.
> Nada aqui é estado aplicado ainda.

## Antes do T000001 (perguntar ao jogador, 1 mensagem)

1. ~~Nome da casa~~ **RESOLVIDO:** os nomes Caelwyn e Valdric ficam
   (exceção: marquesados, não grandes casas). A convenção COR + ANIMAL
   (`cult_nomes`) mora no **brasão** de cada casa, e a corte chama as casas
   pelo brasão. Ver "Heráldica" abaixo; no T000001 vai para o campo
   `heraldry` de cada facção.
2. **Cena de abertura** (proposta): a apresentação de maioridade de Klein
   no Palácio de Prata, onde o conselho pretende anunciar um noivado sem
   consultá-lo — entra direto no objetivo do 1º arco.

## Configuração (bloco ⚙️ CONFIG)

- `origin`: reincarnated_with_patron + `heritage`: on (Jujutsu Kaisen — poderes do Gojo; alma PRÓPRIA, personalidade parecida com a dele)
- `starting_power`: overpower · `travel`: drasticamente_reduzido (o Ilimitado o desloca em alta velocidade, como em Shibuya) · `difficulty`: alta · `pace`: acelerado
- `content.themes`: slavery present · violence present · tragedy present (padrão aceito)
- Poligamia: costume nobre polígamo de Asura, **normalizada e sem drama** — várias esposas, cada uma exclusiva dele. O engine exige reação da casa (`HOUSE_REACTION`) e relação entre cônjuges (`SPOUSE_PAIR`): registrar como aprovação / irmãs de escolha, sem trama.
- `background` (antecedente): físico teórico prodígio de **Tóquio**, doutorado aos 21 (espaço-tempo e o conceito de infinito), professor de graduação adorado pelos alunos e detestado pela diretoria; moletom, doces na aula. Morreu aos 28, voltando ao laboratório em chamas para tirar o último aluno. Perfil **especialista**; domínios: física, matemática avançada, método científico, didática. Língua materna: japonês (conhecimento da Terra, exclusivo).

## PC — Klein Caelwyn (`pc_klein`)

- Humano, 18 anos, nascido em Ars (Asura). Herdeiro da Casa Caelwyn.
- **Físico:** 1,90 m, porte do Gojo (esguio-atlético, ombros largos, preguiça elegante); traços do Gojo; cabelo branco liso **longo** até o meio das costas (sede do Fragmento do Vazio: flutua e brilha quando o Infinito absorve golpe pesado; fio cortado vira nada e some; cresce de novo na hora); cílios brancos; pele clara; **Seis Olhos** (íris azul-celeste com brilho próprio) quase sempre sob **faixa preta** ou **óculos de lente escura** (vidraria fina da Região do Rei, sob encomenda) — alívio do excesso de informação e para não parar a rua.
- **Roupa:** muito despojada, estilo Gojo em folga (túnica larga sem brasão, gola aberta, mangas arregaçadas, botas gastas). Briga constante de etiqueta com Gerhardt, Margit e a corte.
- **Personalidade:** parecida com a do Gojo — confiança folgada, humor provocador, a certeza tranquila de ser o mais forte da sala; temperada pela vida de professor.
- **Atributos** (base → efetivo): FOR 14→16 · AGI 18→20 · VIT 14→16 · INT 20 · CON 18→22 · CAR 18→22. (Touki desperto +2 FOR/AGI/VIT; Seis Olhos CON +4; Fragmento do Vazio CAR +4.)
- **Derivados:** PV 20 (10 + 2×3 + 2×2 marcos físicos: treino e as duas tentativas de assassinato) · CA 15 (sem armadura) · iniciativa +5 · `physical_milestones`: 2.
- **Mana:** Calamidade 4000 (Fator Laplace no dial overpower — não ocupa Suprema).
- **Disciplinas:** barreira **rei** · terra **santo** · vento **santo** · cura **santo** · fogo, água, desintoxicação, golpe divino, invocação **avançado**. Conjuração silenciosa em todas.
- **Espada:** estilo Deus-Norte, avançado (corpo a corpo e qualquer arma, fintas, guerra psicológica). Touki: desperto.
- **Idiomas:** Língua Humana (letrado), Língua do Deus-Demônio, Língua do Deus-Fera (tutores da casa); japonês (Terra).
- **Guilda:** registrado com nome falso **"Wyn"**, rank F (disfarce e liberdade longe do conselho).
- **Motivação:** formar uma geração forte o bastante para ficar ao lado dele — uma escola de magia fora do controle das casas antigas, aberta a nobre e plebeu (golpe na velha guarda). **Objetivo do 1º arco:** independência da Casa Caelwyn (dinheiro próprio, nome próprio, direito de recusar noivados).
- **Arrependimento:** o melhor amigo da vida passada (espelho do Geto) seguiu por um caminho escuro e ele não foi atrás — se recusa a deixar alguém que ama se perder sozinho.
- **Traço íntimo:** preferência por seios grandes e fartos; fascínio pelas proporções de outras raças (elfa alta, mulher baixa e voluptuosa). **Só adultas de corpo adulto** — baixa = humana baixa, anã ou raça de corpo adulto; nunca halfling/migurd (`childlike_appearance`), nunca menor (`policies/content.md`). Povos sem tabu: `canon/culture/costumes.json#cult_intimidade` (bestiais Dedoldia/Adoldia, raças expandidas XI-6); povo do Continente Demônio definido assim = criação da campanha.

### Herança (`abilities.heritage`, todos em estágio `contida`)

Nomes escritos em japonês na narração (estilo); dentro do mundo Klein os diz na **Língua Humana** (canto `nome`: +10 %, anuncia). Silencioso só quando o jogador declarar. Os nativos inventam apelidos próprios. O encantamento completo da Púrpura = canto `pleno`.

| Técnica (texto) | Disciplina | Efeito |
|---|---|---|
| Mukagen Jujutsu | — | o Ilimitado (a técnica inteira) |
| Mugen (Infinito) | barreira | o que se aproxima desacelera sem nunca chegar |
| Jutsushiki Junten: Ao (Azul) | terra | atração/gravidade: puxa, esmaga, prende; autopropulsão |
| Jutsushiki Hanten: Aka (Vermelho) | vento | repulsão: arremessa, explode |
| Hanten Jujutsu (Técnica Reversa) | cura | regeneração do próprio corpo pelo rank |
| Kyoshiki: Murasaki (Púrpura Oca) | mista terra+vento | apagamento — técnica da liberação **total** |
| Ryōiki Tenkai: Muryōkūsho | barreira | domínio: informação infinita paralisa — liberação **total** |
| Rikugan (Seis Olhos) | traço da Herança | visão absoluta de mana; `mechanics`: `CON: 4`, `heritage_cost_multiplier: 0.2` |

Os Seis Olhos são parte da alma: arrancados viram vidro morto, a Reversa os refaz; quem tenta roubá-los toca o Vazio e Apeiron reage (defesa de um pedaço dele, não intervenção — não custa silêncio).

### Bênçãos (`abilities.traits`, com `last_relevant_turn`)

- **Fragmento do Vazio** (Dádiva Suprema = `poder_conceitual_heranca`; `mechanics.CAR: 4`): Infinito **sempre ligado** (dormindo/inconsciente, sem custo de manutenção); **conceitual** (barra tudo que precisa atravessar espaço até ele: lâmina, flecha, feitiço, Touki, veneno no ar, toque amaldiçoado, olhar de Olho Mágico; o que ele autoriza passa); **nunca quebra, só custa** (golpe ≤ rank do Infinito = 0 mana; acima = mana do rank do ataque; cai quando a mana acaba). **Limitação negociada:** separa o espaço, não o interior — não barra efeito mental/de alma, o que nasce dentro do corpo, nem o que o envolve por inteiro (círculo de selamento, barreira que o prende).
- **Mestre de Todas as Artes** (Dádiva Suprema).
- **Auge Eterno** (Maior): envelhece até o auge e a aparência congela entre 25 e 27; a idade segue no calendário. O mundo atribui à Técnica Reversa.
- **Bolso do Vazio** (Menor, variante do Bolso do Viajante).
- **Proteção do Patrono** (Maior): 1x/arco anula golpe que mataria; Apeiron silencia por meses.
- Superstição pública em Asura: os olhos dele seriam divinos — é verdade, ninguém sabe.
- Custo de mundo: mana Calamidade aos 18 = atenção rara do Deus Dragão.

## Patrono — Apeiron, o Ilimitado (`npc_apeiron`, `loc_mundo_seis_faces`)

- Nome do grego *ápeiron* (Anaximandro). Domínio: o Vazio, o espaço entre as coisas, o infinito.
- Personalidade: brincalhão, sábio, erudito, provocador — eterno sem ser solene; responde pergunta com pergunta, corrige a gramática de Klein no meio da luta, ri quando Klein o imita.
- `why_this_soul`: ver o que o infinito faz dentro de um mundo finito (o físico que estudou o infinito chamou a atenção dele).
- `presence`: **presente** (só os Seis Olhos o veem — às vezes sentado no ar vazio quando Klein tira a faixa) · `counterpart`: **graca_livre** · `intervention`: sinais pequenos (tudo para por um batimento, um som some, a sombra cai do lado errado); milagre só na morte verdadeira ou no clímax, cobrando dele.
- Não conhece o Deus Dragão nem a política por dentro.

## Família e mundo (criação da campanha, não cânone)

- **Casa Caelwyn:** marquesado vassalo direto da coroa de Asura; assento na corte; feudo pequeno e rico na Região do Rei, meio dia de Ars. Ofício: magos de barreira da corte (proteções do Palácio de Prata). Em declínio (último grande mago há três gerações) até o nascimento de Klein mudar o equilíbrio da corte.
  - Marquês **Aurel Caelwyn** (pai): político cauteloso e cansado; vê no filho a salvação da casa e o teme por isso; amor pouco dito.
  - Lady **Seraphine Caelwyn** (mãe): a única que trata os olhos como olhos de filho; de quem vem a leveza dele.
  - **Gerhardt Caelwyn** (tio-avô): chefe do conselho da casa (espelho dos anciãos do clã Gojo); tradicionalista, controlador; atrito, não vilão.
  - **Liese Caelwyn** (irmã, 12): adora e se irrita com ele em partes iguais (menor: só família).
  - **Margit** (aia de toda a vida): criou-o; amarrou a primeira faixa quando ele tinha 4 anos e chorava por ver demais.
- **Casa Valdric** (rival, espelho do clã Zenin): marquesado militar ligado à escola Deus-Espada; cresceu enquanto os Caelwyn decaíam e perdeu peso no dia em que Klein nasceu. Duas tentativas de assassinato na infância de Klein, nenhuma provada contra eles.
- **Heráldica** (criação da campanha; campo `heraldry` das facções no T000001):
  - **Caelwyn — a Coruja Branca.** Cor da casa: **azul-celeste** (com prata).
    Brasão: campo azul-celeste; coruja branca de frente, asas abertas, dentro
    de um anel de prata que não toca nela (a barreira que guarda o Palácio de
    Prata). Divisa: *"Nada passa."* Libré dos criados e guardas: azul-celeste
    com debrum prata. Na corte, "os Corujas". A túnica de Klein não leva o
    brasão (atrito de etiqueta já registrado); a coincidência entre a cor da
    casa e os olhos dele alimenta a superstição dos "olhos divinos".
  - **Valdric — o Urso Negro.** Cor da casa: **carmesim** (com negro).
    Brasão: campo carmesim; urso negro erguido nas patas de trás, segurando
    uma espada longa de lâmina para cima (a escola Deus-Espada). Divisa:
    *"A lâmina decide."* Libré: negro com faixa carmesim no peito. Na corte,
    "os Ursos".
- Noivados arranjados sondados pelo conselho e pela coroa, nada fechado.
