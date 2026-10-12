# Plano: a CD sai de quem resiste (achado klein_caelwyn T000146)

> Proposta do Dev (2026-10-12), antes de implementar. O autor aprova as decisões do §6 e só então
> o código entra. Fluxo de sempre: bench antes, teste que reprova e passa, réplica numa cópia.

## 1. O furo

O `check` aceita qualquer CD bem formada. O GM escolhe a tabela (`threat:`, `social:`,
`passive:<id>`, número cru) e **nada liga a CD a quem está do outro lado**. A tabela de ameaça
(SM §35: quão difícil é *enfrentar* um monstro de rank de guilda) virou a régua de "coisa difícil"
para tudo, e ela é a mais alta: B = 18, quando o SM põe o guarda comum em 8–10 e o teto mortal
em 16.

O SM já tem a regra; o que falta é o sistema obrigar:
- §35: *"PESSOAS: rank de arte delas define os números"* e a tabela fixa *"CD social e de mortais
  comuns"* pela **natureza** do NPC (comum 8–10, profissional 12–14, elite 14–16 teto,
  Santo+/mente treinada 16–18, Rei 18–20, divino 20+).
- §35: *"a cena é importante NUNCA sobe CD"*; Justiça Absoluta: o número nunca segue o PC.

### Medido na `klein_caelwyn` (T000001–T000146)

30 rolagens com CD em 146 turnos (o resto foi por escala, sem dado):

| Fonte da CD | Vezes | Comentário |
|---|---|---|
| ameaça (`threat:`) | 10 | 7 contra o mundo (abóbada, disco, relevo: certo); **3 contra pessoas** |
| social (`social:`) | 8 | certo |
| passiva de ficha (`passive:`) | 7 | certo |
| CA (`ac:`) | 4 | combate |
| à mão | 1 | T000125 (já corrigido pela passiva de quem escondeu) |

Os 3 contra pessoas, todos para cima:

| Turno | Ação | CD usada | CD pela natureza (SM §35) |
|---|---|---|---|
| T000063 | Klein passa a tarde na rua sem ser notado pelos dois do Urso | 12 (ameaça D) | 9–13 |
| T000112 | Thomas segue sem ser visto um homem da cidade baixa | 12 (ameaça D) | 9 |
| T000146 | Klein tira dois do porão sem ser visto pelos desertores e pela maga | 18 (ameaça B) | 13 |

Com Klein (AGI 20) nada virou; numa ficha comum (+0 a +2), 18 passa 15–25% e 13 passa 40–50%.
O defeito é de **direção única**: a escolha livre só erra para cima, porque a tabela de ameaça
se prende ao bando ("desertores B"), não a quem olha.

## 2. Referências

- **Naruto RPG do autor, §57 "A forma não é escolha, ela se deriva"** (`rules/TESTES.md`): três
  formas, ① contra o mundo (tabela de CD), ② contra alguém (defesa derivada `10 + eixo`),
  ③ disputa declarada (lista fechada). A trava cabe numa frase: *"se há alguém do outro lado, a
  tabela de CD não se usa"*, e o `roll.py --acao` **recusa** a forma errada. §56 dá número ao
  oponente sem ficha por faixa; §33-C: *"a trava não é teto, é fonte"*.
- **Pathfinder 2e:** Sneak e Hide comparam a Furtividade com a *Perception DC* de cada criatura;
  Lie e Create a Diversion, com a *Perception DC*; Demoralize, com a *Will DC*. A CD de uma
  criatura é `10 + modificador`. Social sem ficha: "use a Will DC se conhecida; se não,
  improvise um nível" (Archives of Nethys: Sneak, Lie, Demoralize).
- **D&D 5e:** passiva = *"10 + all modifiers that normally apply to the check"*; esconder-se
  compara a Furtividade com a Percepção passiva de quem procura; *group check*: "se ao menos
  metade do grupo passa, o grupo passa" (Basic Rules, Using Ability Scores).

O que se pega: a forma derivada da ficção (Naruto §57, PF2e) e a passiva `10 + mod` (já temos).
O que **não** se pega: a escada de nível do PF2e (o SM não tem nível; a escala é por rank) e o
teste oposto social acima da elite do Naruto (o SM mantém a tabela fixa até o divino).

## 3. O desenho: "quem resiste?"

Antes do dado, uma pergunta com uma resposta só, na ficção: **tem alguém do outro lado?**

| Forma | Quando | CD | Spec |
|---|---|---|---|
| ① **Mundo** | ninguém resiste: decifrar, escalar, segurar a abóbada, fechadura, rio, pista sem autor | tabela de ameaça pelo rank do obstáculo (SM §35) | `mundo:<rank>` (= `threat:` de hoje) |
| ② **Pessoa** | alguém resiste sem fazer a mesma coisa: vigiar, ouvir uma mentira, aguentar a intimidação, guardar o bolso | **passiva de quem resiste**: `10 + mod(atributo de resistência)` + rank da arte quando a perícia a admite | `vs:<id>` (com ficha) · `vs:<categoria>` (extra sem ficha) · grupo `vs:a,b,comum` |
| ③ **Disputa** | os dois fazem a mesma coisa, um contra o outro | teste oposto, d20 contra d20 | `--oposto <id>`, só na lista fechada do SM (leitura do duelo PER/INT, clash de técnicas, contramagia CON, aparar/contra) |

- **Quem resiste com quê** vira dado da tabela de perícias (`checks.json#skills.*.resists_with`):
  Furtividade e Mãos Leves → Percepção; Enganação → Intuição; Intimidação → Vontade; Persuasão →
  a tabela social da natureza (SM §35, como hoje); achar o que alguém escondeu → a passiva de quem
  escondeu (já existe).
- **Extra sem ficha** = uma linha da tabela fixa do SM §35, pela natureza (comum, profissional,
  elite mortal) ou pelo rank da arte (Santo+, Rei). Nenhum número novo. A categoria se grava no
  extra na primeira aparição (esboço ou nota da cena) e não muda depois.
- **Grupo de vigias:** uma rolagem contra a maior passiva do grupo; o ⚙️ mostra cada uma.
- A escala (2+ ranks, SM §34) continua vindo antes de tudo: dispensa o dado.

### A trava (o que o engine faz)

1. Perícia de pessoa (`against: pessoa` na tabela) com `mundo:`/`threat:` ou número cru →
   **recusa** `DC_WRONG_FORM`, com a spec certa na mensagem.
2. `--attr` sem perícia com `mundo:` → o ⚙️ imprime *"contra o mundo: ninguém resiste"*. A
   afirmação fica à vista do jogador, que a confere com a cena (o atalho do T000063 deixa de ser
   invisível).
3. Todo registro de rolagem grava `form` (mundo, pessoa, disputa, regra) e `derived` (a CD saiu de
   ficha ou tabela, sem escolha). Número cru vira `derived: false` e conta na métrica.
4. `validate` no fim da sessão: lista as rolagens `derived: false` da sessão (a auditoria que o
   jogador fez de cabeça no T000146).

O ⚙️ passa a dizer a forma:
`⚙️ Furtividade → AGI 20 → +5 · contra: vigias (comum, Percepção passiva 9) e maga (profissional 13) → CD 13 (SM §35)`

## 4. O jogador cego trazendo este tipo de furo

O furo só apareceu porque o jogador conhece o sistema. Para o piloto achar sozinho:
- **Métrica automática** (não depende de quem joga): rolagens `derived: false` por 10 turnos,
  por forma. Entra no relatório do piloto ao lado dos atritos.
- **Auditor (programa §8):** item novo: "toda CD tem forma e fonte coerentes com a ficção (quem
  resiste?)". Ele lê os 🎲/⚙️ do transcript.
- **Persona:** traço de jogador real: quando um teste parece difícil demais para o que a cena
  mostra, pergunta "por que 18 para passar por três bêbados?". Ele vê a ficção e o número; é a
  pergunta que o autor fez.
- **Código de atrito novo: `NUMERO_SEM_FONTE`**, para quando o GM precisou escolher um número que
  nenhuma ficha ou tabela dava.

Tudo isso vale do próximo episódio em diante: o `programa.md` não muda durante o j3, e a cópia
pausada tem o próprio engine.

## 5. Fases

| Fase | O quê | Prova |
|---|---|---|
| F0 | **Bench antes do código** (`dev/playtest/cd_bench.py`): as 30 rolagens reais pela forma nova, CD antes × depois, e os critérios do SM ✅/🔴 (CD não segue o PC; pessoas pela natureza ou pela arte; mortal no teto 16; 2+ ranks sem dado) | relatório para o autor |
| F1 | Dados: `resists_with` e `against` nas perícias; passiva de extra por categoria (a tabela do SM §35, um número por linha) | `canon lint`, suíte |
| F2 | Engine: `vs:` (ficha, categoria, grupo), `mundo:` como nome de `threat:`, recusa `DC_WRONG_FORM`, `form`/`derived` no registro, ⚙️ com a forma | teste que reprova no código antigo e passa no novo, por forma |
| F3 | Disputa ③: `--oposto <id>` para a lista fechada do SM | idem |
| F4 | Protocolo: `gm/dice_and_oracle.md` (a pergunta "quem resiste?" e a tabela de formas), skill `rpg-turn`, `agents/rules.md` | — |
| F5 | Réplica numa cópia da `klein_caelwyn` (os 30 casos) + `validate` das duas campanhas; OOC para o DM | réplica 30/30 |
| F6 | Jogador cego: métrica, item do auditor, traço da persona, `NUMERO_SEM_FONTE` (próximo episódio) | — |

Mudança grande de regra: vai numa branch em worktree e entra no `main` só depois da réplica
(o SESSÃO joga no `main` ao vivo).

## 5-A. Feito (2026-10-12, branch `cd-derivada`)

- F1–F4 e F5: formas `mundo:` / `vs:` / `--disputa`, `DC_WRONG_FORM`, `form` e `derived` no registro,
  `DC_SOURCE` na auditoria (`engine narration`), protocolo em `gm/dice_and_oracle.md` ("Quem resiste?"),
  `agents/rules.md`, skill `rpg-turn`. Réplica `dev/playtest/cd_replay.py`: 26 CDs reais, 9 mudam, a forma
  velha é recusada em 4, critérios do SM 5/5.
- **O que a réplica ensinou e mudou o desenho:** perícia **social** contra ficha não pode usar a passiva
  do atributo. Gerhardt, Odília e Bertram dariam 11–12 pelo CAR, quando o SM §35 põe conselheiro veterano
  em 14–16 ("usa a NATUREZA do NPC"). Então o social lê `profile.social_category` (gravada uma vez) ou o rank
  pela linha do SM (Santo+ 16–18, Rei 18–20); o físico (Furtividade, Atletismo…) lê a ficha.
- **A escolha livre errava nos dois sentidos:** Gerhardt é mago de Barreira Santo; o DM usou elite (15), e
  a linha "Praticante Santo+ / mente treinada" do SM dá 17.
- **F6 (jogador cego) fica para o próximo episódio:** a métrica já é automática (`DC_SOURCE`); o item do
  auditor, o traço da persona e o código `NUMERO_SEM_FONTE` entram no `programa.md` da próxima rodada
  (o j3 não muda no meio).

## 6. Decisões do autor (2026-10-12, todas as recomendadas)

1. **Número do extra sem ficha:** o meio da faixa do SM (comum 9, profissional 13, elite 15,
   Santo/mente 17, Rei 19), fixo. É o padrão que `social:<cat>` já usa; o `:N` escolhido na faixa
   continua aceito, mas sai `derived: false` (conta na métrica).
2. **Grupo de vigias:** uma rolagem contra a maior passiva do grupo; o ⚙️ mostra cada uma.
3. **Forma errada:** recusa (`DC_WRONG_FORM`).
4. **Disputa ③:** agora, só a lista fechada do SM.
5. **Gerhardt e Lorenz (Santo) no social: 17, sem compensação** (2026-10-12). E a orientação do autor que
   vale para o projeto inteiro: **o SM é norte, não verdade total.** Ele nasceu quando o jogo era só
   narração no Project do Claude; quando a engine diz outra coisa, vale a engine, e o sistema evolui. As
   "linhas do SM" desta leva ficam porque medem bem, não porque o SM manda.
