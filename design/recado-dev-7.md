# Recado nº 7 ao DEV: dom sem reserva, a sombra autorizada e o Quincy que nasce

> Do Designer (2026-11-02), com as decisões do autor. Enviado ao DEV em 02/11, com o OK do autor.
> Responde ao [Design] "Ligação dos Quincy ao Rei e reserva de mana" (`dev/achados.md`, dante_silbern, T000028).

## Por quê

O Mestre da `dante_silbern` respondeu certo ao que está gravado. O erro é de design, vindo da
sessão zero:

| Peça | Hoje | Problema |
|---|---|---|
| Fragmento | reserva 5 de mana | copiado da mesa antiga; ninguém perguntou ao autor nesta |
| Letra (Schrift) | nada | a mesa antiga reservava pelo rank e tinha a bênção que tirava a reserva; as duas sumiram juntas, e o Mestre fica sem regra |
| Sombra do Gerard e do Pernida | traço próprio, sem custo | o cânone é o Rei autorizar quem usa |
| Filho de Quincy | sem regra | gravado como `dom:pc_dante`, o engine exige reserva (`LENT_POWER`) para um filho |

A reserva também não limita nada: 4000 ÷ 5 dá 800 Quincy. Ela só gera uma linha por pessoa em
`stats.mana.reserved` e tira mana de combate no começo. No cânone, dar não enfraquece o Yhwach:
ele ganha quando o pedaço volta. O que segura o império é o mundo (consentimento, anomalia vista
pela Inquisição, o vínculo que o Auswählen cobra), e isso é causa, não aritmética (BIBLIA §0).

## Decisões do autor (2026-11-02)

1. **Os dons do Dante não reservam mana.** A regra `lent_power` do universo continua valendo
   para os outros Reencarnados. Muda a ficha dele, por uma mecânica genérica.
2. **A sombra é dom autorizado:** o Dante autoriza cada Quincy, revoga quando quer, e eles
   usam sob as ordens dele.
3. **O filho de Quincy nasce Quincy pelo sangue**, como no cânone: Echt com Echt dá Echt; Echt
   com Gemischt dá Gemischt (o Uryū, filho do Ryūken Echt e da Kanae Gemischt); Gemischt com
   qualquer um dá Gemischt; Echt com não Quincy dá Gemischt (só um dos pais é Quincy). Vale
   também para os filhos do próprio Dante, e os poderes aparecem com o crescimento. **Todo Quincy é ligado ao Rei, venha
   de onde vier** (palavras do autor). O Auswählen corre nos dois sentidos: o Rei toma o
   que eles têm e reparte entre si mesmo e os seus. No cânone (Bleach cap. 607–608, contra a
   Divisão Zero), ele toma dos Sternritter julgados dispensáveis e, com isso, revive o
   Schutzstaffel e recupera o próprio poder. Isso já está na ficha ("repassa a quem escolhe",
   "revive o portador", "restaura a mana dele") e não pede regra nova.
4. **A mana máxima fica em 4000.** Sem reserva, o motivo para subir some.

## A. Para o DEV (regra, engine, teste)

**A1 · `rules/origins.json#origins.heritage.lent_power`**: uma exceção genérica e o caso do
sangue. Saldo de texto pequeno; o DEV ajusta a forma.

- `rule`, depois de "a mana máxima do PC fica reservada pelo valor emprestado enquanto o dom
  está fora (LENT_POWER)", entra: "salvo se um traço do PC tem `mechanics.lend_free`: aí o
  dom sai sem reserva".
- Campo novo `blood`: "quem nasce de portador herda o dom pelo sangue: traço com source
  `sangue:<id do PC>`, sem reserva; continua do PC e é retomável como o emprestado".

**A2 · `engine/sm_rules.py`, `_lent_power`**: se algum traço do PC tem
`mechanics.lend_free` verdadeiro, não exigir a reserva para os traços `dom:<PC>`. A reserva
que existir continua sendo checada. `lend_free` entra no vocabulário de `mechanics`, se o
validador tiver lista fechada.

**A3 · Teste** (reprova e passa, citando `lent_power`): NPC com traço `dom:pc` e sem reserva →
`LENT_POWER`; o mesmo com `lend_free` no PC → limpo; traço `sangue:pc` sem reserva → limpo.

## B. Para a mesa (OOC ao Mestre da dante_silbern, depois da leva)

O Mestre aplica por operação, com `by` e a decisão do autor de 2026-11-02 citada. O Designer não
escreve em campanha.

| Onde | Atual | Novo |
|---|---|---|
| `pc_dante`, traço `distribuicao_da_alma` | `mechanics: {"CAR": 4}` | `mechanics: {"CAR": 4, "lend_free": true}` |
| `pc_dante`, herança Fragmento | "(traço linhagem_quincy, source dom:pc_dante; reserva 5 de mana)" | "(traço linhagem_quincy, source dom:pc_dante; sem reserva)" |
| `pc_dante`, herança Schrift | (nada sobre reserva) | acrescentar: "sem reserva" |
| `pc_dante`, herança Schatten | "Os Quincy dele também viajam pela sombra e ficam fora dela quanto quiserem." | "Os Quincy que ele autoriza também viajam pela sombra, sob as ordens dele, e ficam fora dela quanto quiserem; ele revoga quando quer." |
| `npc_gerard` e `npc_pernida`, traço `a_sombra_do_rei` | sem source; "…traço próprio dos Quincy dele, sem custo para o Dante (decisão do autor, 2026-11-01)" | `source: "dom:pc_dante"`; "…autorizada pelo Dante, que revoga quando quer; sem reserva (decisão do autor, 2026-11-02)" |
| `campaigns/dante_silbern/gm/criacao/sessao0.md`, Gravação | "A sombra dos Quincy dele: traço próprio deles, sem reserva de mana do Dante." | "A sombra dos Quincy dele: dom autorizado pelo Dante, revogável; nenhum dom dele reserva mana; filho de Quincy nasce Quincy pelo sangue, ligado ao Rei (autor, 2026-11-02)." |

O OOC também diz ao Mestre: filho de Quincy se grava com o traço `linhagem_quincy` e source
`sangue:pc_dante`. Ele nasce Echt ou Gemischt pela tabela da decisão 3, os poderes aparecem
com o crescimento, e ele é ligado ao Rei como todo Quincy: o Auswählen pode tomar dele ou
repartir com ele, e o Gemischt é o primeiro alvo. A tabela vai também na linha da `sessao0.md`.
Echt e Gemischt são do Bleach e ficam na campanha, não no universo.

## C. Ajuste depois da leva 55 (conferência do Designer)

O `blood` cobre "quem nasce de portador", mas o achado fala dos **filhos do próprio Dante**. O
`descendants` (`origins.json`) diz que a Herança do PC não passa aos filhos e só deixa um eco,
"um dom menor ligado ao do pai". Falta uma frase no `blood`, genérica para todo Reencarnado: o filho do próprio PC
leva o dom (a linhagem) como esse eco, com source `sangue:<id do PC>` e sem reserva, e nunca a
Herança. Teste: filho do PC com `sangue:pc` sem reserva fica limpo (já coberto, se o caso do
teste não exige pai portador; senão, um caso a mais).

## O que não entra

- A bênção da mesa antiga ("I: a primeira Letra sem reserva…"): com `lend_free`, ela não serve para nada.
- Mana acima de Calamidade: decisão 4.
- Limite de número de Letras: o autor não pediu. Quem limita é o Olhar do Rei (só dá Letra a
  quem tem uma dormindo na alma) e o mundo.
