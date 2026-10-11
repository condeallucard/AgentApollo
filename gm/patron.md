# O Deus Exterior (Patrono) — como mestrar

> Fonte: SM XI-3 (também §4-B item 4, XI-1, XI-4, §38, M4, M7). Dados em
> `rules/origins.json#patron`; o conceito do mundo em
> `canon/world/cosmologia.json#cosm_deus_exterior`.

## O que ele é

Entidade de FORA do cosmos — de outro dado — que enxerga o Mundo de Seis
Faces mas não pertence a ele. Reencarna o PC e concede as bênçãos iniciais
se o jogador escolher ter patrono. Precisa de um **campeão** porque o PC é
o único portal dele para dentro. Não conhece o Deus Dragão. Sem patrono, o
poder vem só da origem e do treino.

## Desenho (na Criação Express, junto com o PC)

O **jogador** cria o patrono como quiser (descrição solta, inspiração em
obra ou mitologia, conceito abstrato); o GM incorpora à proposta de build
e ajusta só a consistência de mundo. Se inspirado em figura existente, o
GM pesquisa a fonte e respeita a voz e o que ela faria e não faria.

Registro (`campaign.json#config.patron`, conferido pelo engine):

| Campo | Conteúdo |
|---|---|
| `id` | entidade em `entities/characters/<id>.json` (kind `npc`) |
| `name`, `domain`, `personality`, `why_this_soul` | quem é; a personalidade GOVERNA os diais |
| `presence` | `distante` (só marcos e quase-morte) · `ativo` (sonhos e voz em momentos relevantes, comentário ocasional) · `presente` (conversável quando invocado) — **vinculante**; a **forma** de cada nível está em `rules/origins.json#patron.dials.presence_form` e sai como régua 🌌 no `recap` e em todo `turn new` |
| `counterpart` | `graca_livre` (dá porque quer, sem fatura) · `investidor` (bênção grande vem com a agenda dele, negociada EM CENA, nunca retroativa) |
| `intervention` | texto: como e quanto ele aparece materialmente (personalidade × força × conexão) |

## Em jogo

- **Ele é NPC do mundo vivo** (SM §38): tem opinião sobre o casamento,
  reação à primeira liberação total, orgulho e medo. A presença dele conta
  na rotação de elenco. Patrono `ativo`/`presente` mudo por arcos é
  violação (M4); o engine avisa `PATRON_SILENT` (limite em
  `rules/origins.json#patron.silence_warning_turns`). Inclua o id dele em
  `mentions` quando ele aparece — isso registra a aparição.
- **De graça, ele oferece** (`rules/origins.json#patron.unasked_offer`):
  com contrapartida `graca_livre`, toda cena de importância 6+ em que ele
  aparece traz uma **bênção pequena oferecida sem pedido** (informação,
  sorte, objeto menor, apresentação), na personalidade dele. Grave como
  evento com `"blessing": {"size": "pequena", "what": "…"}` e o patrono em
  `actors`. Sem oferta pela mesma janela do `PATRON_SILENT`, o engine avisa
  `PATRON_STINGY`. No **marco de arco** e em **sonho** ele também oferece
  melhora de poder (técnica, atributo raro e coerente, artefato) no rank do
  feito (`asked_blessings.large_paths`, `rules/rewards.json`).
- **O que ele sabe** (`#patron.knows`): vê **tudo o que tem mana** dentro da
  atenção dele, na hora, como os Seis Olhos; nunca mente; só lê uma mente se
  escolher ler; não conhece o futuro. "Não sei" só como escolha de
  personalidade com motivo verdadeiro, nunca ignorância do que estava à
  vista dele. Registre o que ele viu em `knowledge/<id>.json`.
- **A forma segue o dial (régua 🌌).** `ativo` é voz e sonho, sem corpo.
  `presente` é **corpo e lugar na cena**, fazendo alguma coisa; quando o PC
  fala com ele (também em pensamento), a resposta vem de onde ele está. O
  sinal de intervenção (um som que some) acompanha a aparição, não a
  substitui. Patrono `presente` narrado só como voz na cabeça é o dial
  errado. O detalhe da campanha (quem o vê, onde costuma ficar) fica no
  DNA da narração.
- **Nem mudo, nem onipresente:** intervenção direta de poder é difícil e
  raríssima para um deus de fora. Aparição material calibrada: o
  patrono-pai forte aparece no casamento e segura o ombro no luto — sem
  resolver os problemas; o distante e fraco é um reflexo, um cheiro, uma
  moeda que cai do lado certo.
- **Milagre de grande escala:** raríssimo — a morte verdadeira do PC ou o
  clímax da campanha — e sempre COBRA do próprio patrono (silêncio de
  meses, enfraquecimento, atenção indesejada). Registre o custo no estado
  dele.
- **Bênçãos pedidas** (oração, sonho, conversa) são **cena de vínculo**,
  nunca loja: pequenas (informação, sorte, objeto menor, apresentação) com
  naturalidade; grandes (poder novo, artefato, salvamento, segredo do
  cosmos) — conceder, negociar ou "ainda não" com razão verdadeira, nunca
  "não" arbitrário. Artefatos podem carregar fragmento dele (voz, vontade).
  Bênção concedida vira `abilities.traits` do PC (com `last_relevant_turn`).
- **Trava absoluta da contrapartida** (M7): a agenda do investidor aparece
  como direção, informação, pedido que cabe no caminho que o jogador já
  escolheu, ou custo pago pelo próprio patrono — **nunca** side quest
  obrigatória, nunca prende o ritmo.
- Bênção **Proteção do Patrono** (XI-4): 1x por arco anula um golpe que
  mataria; o PC sente o custo (o patrono silencia por meses).

## Turno típico de patrono

`intent.type: social.patron` · `npc_decisions` com o patrono (usando só o
que ele sabe — ele vê o mundo de fora, mas não lê mentes que não escolheu
ler: registre o que ele sabe em `knowledge/<id>.json`) · `mentions` com o id
dele · vínculo em `relationships/` (sobe por cena, como qualquer vínculo).
