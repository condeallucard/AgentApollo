# Recado nº 18 (liberado pelo autor, 2026-11-02, v4) — o desejo do PC tem campo e fica vivo

> Pedido do autor (02/11), depois do engano do Designer com Gerard e Pernida: "para evitar mais
> constrangimentos, coloque que Dante só se relaciona com mulheres ou mulheres trans caso apareça na
> história, mas acho difícil. E a preferência dele eu pedi para o Mestre anotar e queria que fosse vivo na
> campanha."

## Medida (dante_silbern, T001–T058)

- **A preferência está gravada e morta.** O T055 (meta) gravou `profile.preference` no Dante, com o motivo
  "preferencia_declarada_pelo_jogador": mulheres adultas de seios muito grandes, que ele liga a fertilidade
  e carinho por uma referência cultural japonesa, sem tratar aparência como prova de caráter. O campo não
  está no `docs/state_format.md`, e o engine não o lê em lugar nenhum (0 referências em `engine/`). Nenhum
  recap, `turn new` ou aviso o mostra ao Mestre.
- **A orientação não está gravada.** Não existe campo para ela, em nenhuma mesa. O engano com Gerard e
  Pernida nasceu dessa falta: o Designer leu a regra do romance pelo par, e não pelo PC.
- **O mundo não tem o gosto.** Há 4 mulheres adultas com ficha em 58 turnos (Helga, Lina, Marta, Mira),
  3 humanas e 1 bestial. Nenhuma tem o corpo do gosto: o `build` da Mira, a mais próxima, diz "seios
  médios".
- 0 turno com flag `romance`, `intimidade` ou `sexual`. Ainda não houve nenhum constrangimento, mas também
  não há nada que o impeça.

## Pedido (engine)

1. **`profile.desire` na ficha do PC**, documentado no `state_format.md` e com SCHEMA no validate:
   `{"attracted_to": ["f"], "taste": "<as palavras do jogador>"}`. O `attracted_to` compara com o
   `profile.sex` do NPC. Mulher trans se grava com o `sex` dela ("f"), e por isso "mulheres ou mulheres
   trans" é `["f"]`. Vale para todo PC e toda mesa. Sem o campo, nada muda.
2. **`DESIRE_ORIENTATION` (erro, no ponto de uso):** um turno com flag `romance`, `intimidade` ou `sexual`
   em que o PC e um NPC fora do `attracted_to` são o par é recusado. O NPC continua com vontade própria e
   pode desejar quem quiser, mas a cena não vira romance com o PC.
3. **Vivo no ponto em que o mundo ganha gente, pelo dado do engine e não pelo Mestre** (autor, 02/11:
   "quanto menos o Mestre puder decidir… se for engine, o Mestre não consegue evitar"). Quando o turno cria
   um NPC elegível (`romance_eligible`) de um sexo do `attracted_to`, o próprio engine rola, sem o Mestre
   chamar nem poder pular, se ele tem o corpo do gosto:
   - **a chance depende da raça** (autor, 02/11: "isso serve para as outras, não só bestiais e demônios,
     elfas e anãs também… eles podem ter mais chances do que humana"). Os nomes vêm da tabela que já existe
     (`checks.json#oracle.likelihoods`), num campo de regra, sem número novo:
     `social.json#pc_desire.chance: {"race_humano": "improvavel", "default": "incerto"}`. Humana rola com 30%;
     toda outra raça adulta (elfa, anã, bestial, demônio, mestiça e as demais) rola com 50%. É regra de mundo
     do autor, camada projeto: o cânone não fala de proporção por raça;
   - **raça de aparência infantil não rola** (Halfling e Migurd, `races.json#childlike_appearance`), nem
     nenhum NPC que o `romance_eligible` recusa;
   - o resultado é a resposta inteira do oráculo, com as faixas que ele já tem (`checks.json#oracle`:
     excepcional em chance/5, margem 5; as faixas abaixo foram conferidas no `oracle_answer`). Vai para a ficha
     nova, gravado pelo engine (`profile.desire_match: "<resposta>"`), e para o `dice/log.jsonl`. Valor do
     Mestre diferente do dado é recusado (`DESIRE_ROLL_OVERRIDE`). Cada faixa quer dizer:
     | humana (30%) | outras raças (50%) | resposta | o corpo da ficha nova |
     |---|---|---|---|
     | 1–6 | 1–10 | SIM excepcional | **extraordinário**: o gosto no extremo, seios enormes mesmo para a raça dela, o corpo que a rua inteira nota vestida; na humana, a rara entre as humanas (decisão do autor) |
     | 7–25 | 11–45 | SIM | tem o gosto |
     | 26–30 | 46–50 | SIM, mas | tem, mas algo o encobre na hora: armadura, roupa de trabalho, capa, escuro |
     | 31–35 | 51–55 | NÃO, mas | perto, sem chegar (como o "seios médios" da Mira) |
     | 36–86 | 56–90 | NÃO | o corpo da gente do lugar |
     | 87–100 | 91–100 | NÃO excepcional | longe do gosto |

     **Nenhuma faixa dá interesse pelo Dante.** O que ela sente e quer é decisão dela, pelo papel NPC
     (`rpg-npc-act`), como para qualquer um. O dado decide o corpo, nunca o desejo;
   - com SIM (qualquer faixa), sai a linha: "a ficha tem o gosto do jogador (`profile.desire.taste`), no grau
     da faixa: o `build` e a prosa o descrevem; é gente da cidade, nunca prêmio nem preço". Com NÃO, o corpo
     é o da gente do lugar, sem linha;
   - **o engine não lê o `build`** para saber se o corpo bate: isso seria medir por palavra. O dado fixa o
     fato, e a prosa fica com o Mestre, como todo fato do oráculo;
   - quem já tem ficha não rola de novo: Helga, Lina, Marta e Mira ficam como estão, sem `/retcon`.

   A conta: em 10 mulheres novas, o gosto aparece em média em 3 humanas ou em 5 de outras raças, e nunca em
   todas. Hoje são 0 de 4.

   **O afeto à vista nas outras raças já é cânone e não pede engine.** O SM XI-6 e o
   `canon/races/povos.json#race_bestial` dizem que a raça bestial e vários outros povos têm contato físico
   normalizado: afeto e intimidade como linguagem do dia a dia, sem o pudor de Milis e Asura, e "não é
   convite gratuito". Numa bestial, o carinho aparece no gesto pela cultura dela, com ou sem o gosto.
4. **No recap**, a linha 🔞 ganha "desejo de <PC>: <attracted_to>; gosto: <taste>", uma vez por retomada.

## Recusados

- **Contador do gosto** (avisar após N cenas sem uma adulta do gosto): mede palavra no `build`, e medir por
  palavra induz a enfiar a palavra. Medir à mão depois de 20 turnos.
- **Narrar a atração do Dante**: o desejo dele é do jogador (narration.md §1). O mundo mostra o corpo, e o
  jogador decide o que o Dante sente.
- **Um traço bom (carinhosa, gentil) junto do SIM excepcional** (ideia do autor; ele aceitou seguir sem
  ela): a preferência gravada diz "sem tratar aparência como prova do caráter", e o traço junto do corpo
  confirmaria a crença que a ficha nega. Ela também viraria pacote de prêmio. O jeito dela vem dela, pelo
  papel NPC.

## OOC para a dante (depois da leva)

> OOC: num turno meta, sem /retcon: `profile.desire` no Dante, com `attracted_to: ["f"]` (mulheres, cis ou
> trans, decisão do autor) e `taste` com o texto que está hoje em `profile.preference`; `profile.preference`
> sai. Daqui em diante, o engine rola para cada mulher adulta nova se ela tem o corpo do gosto do Dante
> (30%); o resultado já vem na ficha, e a prosa o descreve.

## Teste

- Uma flag `romance` com o PC e um NPC fora do `attracted_to` reprova; com um NPC dentro, passa; sem
  `profile.desire`, passa.
- Uma NPC adulta nova do sexo do `attracted_to` ganha `desire_match` pelo dado do engine (humana, semente fixa: 1 a
  6 dá "SIM (excepcional)", 31 a 35 dá "NÃO, mas"; elfa, 45 dá "SIM" e 46 dá "SIM, mas"); `desire_match` gravado pelo Mestre contra o dado reprova; Halfling, Migurd ou um NPC de
  outro sexo, ou não elegível, não rola.
