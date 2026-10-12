# Plano: defesa e Estilo (2026-10-12)

> Achado em `dev/achados.md` (Abertos, "Defesa e Estilo rasos"). Bench: `dev/playtest/estilo_bench.py`.
> Pedido do autor: o Estilo vale também para quem defende; não copiar o Naruto RPG sem olhar outros RPGs;
> se aparar não bastar, apontar o que falta de defesa (sistema raso).

## 1. Diagnóstico (medido)

| O quê | Situação | Efeito |
|---|---|---|
| Estilo (`--tecnica`) | só de quem rola, ou seja, de quem ataca | quem defende não declara nada |
| Deus-Água `parry_advantage`, `counter_on_parry` | nenhum código lê | a escola é só +2 de CA |
| Deus-Norte `feint_disarm_bonus`, `improvised_weapon_penalty` | nenhum código lê; não existe disputa de finta nem de desarme, nem penalidade de arma improvisada | a escola não tem mecânica em duelo |
| `--disputa aparar` | existe, mas não se liga ao `attack`; quem apara rola sempre normal | a reação do SM §34 não acontece |
| Espelho d'Água, Quebra de Feitiço | a condição é de defesa | nunca podem ser declaradas |
| Roubo de Ritmo, Xeque Sujo, Golpe da Luz | o texto promete o que o engine não faz (vantagem dupla, 1×/combate, ignorar a CA de escola, ignorar reação) | — |
| Klein | 4 ataques na campanha, nenhum com Estilo; Corte Celeste é declarável | o Estilo existe e não aparece |

Duelos entre Santos iguais (AGI 18, armadura +1, PV 160, espada 8d8+4), hoje: quem ataca acerta 85% no
Deus-Espada, 80% no Deus-Norte e 70% no Deus-Água. **O Deus-Água já vence 65–67% dos duelos**, porque o
"+dano" do Deus-Espada é +2 num golpe de ~40 (5%) e as armas do Deus-Norte não existem.

## 2. O que o SM já desenha

- §34: "Reação (aparar, contra de escola)"; "APARAR/CONTRA: reação, teste oposto; Deus-Água com vantagem".
- §19: Deus-Água "+CA, aparar com vantagem, contra-ataque em sucesso"; Deus-Espada "+iniciativa, +dano;
  penalidade defensiva"; Deus-Norte "sem penalidade de arma improvisada, +fintas/desarmes/sujeira".
- §20: Golpe da Luz "ignora reação de alvo de rank inferior, 1x/combate por nível acima de Avançado";
  Fluxo "o atacante erra para onde o defensor quis, sucesso pleno: inimigo exposto"; Espelho d'Água "contra
  múltiplos"; Quebra de Feitiço "projéteis mágicos de rank igual/inferior podem ser defendidos com lâmina";
  Roubo de Ritmo "o oponente reage ao golpe que não veio, próximo ataque com vantagem dupla"; Xeque Sujo
  "1x/combate, ignora a CA de escola do alvo".

Ou seja: a defesa do SM é **ativa** (aparar com teste oposto), e não um número parado.

## 3. Outros RPGs

| Sistema | Como defende | O que serve aqui |
|---|---|---|
| D&D 5e | CA parada + reações: Defensive Duelist (+bônus na CA), manobras Parry e Riposte, estilo Protection (desvantagem a quem ataca o aliado), ação Dodge (desvantagem em tudo contra você). Elven Accuracy: 3d20 | Protection é a regra do Naruto; 3d20 é a "vantagem dupla" do Roubo de Ritmo |
| Pathfinder 2e | CA + reações: Parry (+1 de circunstância), Dueling Parry (+2); o Riposte só sai quando o golpe inimigo **falha criticamente** ([Dueling Riposte](https://2e.aonprd.com/Feats.aspx?ID=4811)) | o contra-ataque raro, preso ao grau |
| GURPS 4e | defesa ativa a cada golpe (Parry, Dodge, Block); **crítico tira a defesa ativa**; finta = disputa rápida cuja margem baixa a defesa seguinte; Riposte troca defesa por abertura; All-Out Defense ([resumos](https://publish.obsidian.md/dangerousthing/Three+Minutes+to+GURPS+Combat), [finta](https://gamingballistic.com/2016/06/16/alternate-feints-vs-setup-attacks/)) | é o modelo do SM §34; finta vence quem apara |
| Mythras | ataque contra aparar, teste oposto; a diferença de graus dá efeitos especiais (desarmar, expor, derrubar) ([discussão](https://basicroleplaying.org/topic/9345-using-legendmythras-combat-maneuvers-with-brp/)) | Fluxo "sucesso pleno: inimigo exposto" é um efeito por grau |
| Savage Worlds | Aparar parado; ação Defend (+4); Counterattack (golpe grátis em quem errou) | defesa total como escolha do turno |
| Naruto RPG (autor) | Estilo de quem defende = desvantagem de quem ataca (TESTES §32-5) | é o Protection do 5e; o bench reprova (abaixo) |

## 4. Bench (`dev/playtest/estilo_bench.py`)

Critérios: S2 (§19) o Deus-Água é o mais difícil de acertar; S3 (§19) o Deus-Espada dá mais dano e é o mais
fácil de acertar; S4 (§34) o Rei vence o Santo Deus-Água no um contra um em ≥ 90%; S5 (§34 "mesmo rank:
combate pleno") nenhum duelo entre iguais passa de 70/30. **O corte de 70/30 é leitura minha.**

| Desenho | Acerto de um igual (Espada · Água · Norte) | Água vence Espada · Norte | Norte vence Espada | S5 |
|---|---|---|---|---|
| D0 hoje | 85 · 70 · 80% | 67 · 65% | 51% | ✅ 67% |
| D1 Naruto / 5e Protection | 85 · 49 · 80% | 91 · 90% | 52% | 🔴 92% |
| D3a aparar do SM, contra em toda aparada | 47 · 31 · 46% | 86 · 86% | 51% | 🔴 87% |
| D3b contra com folga ≥ 5 | 47 · 31 · 46% | 80 · 82% | 51% | 🔴 82% |
| D3c contra com folga ≥ 10 (PF2) | 47 · 31 · 46% | 74 · 75% | 51% | 🔴 76% |
| D3b+ (com velocidade do Espada e finta do Norte) | 47 · 31 · 46% | 63 · 54% | **71%** | 🔴 71% |
| D3c+ (idem) | 47 · 31 · 46% | 58 · 47% | **71%** | 🔴 71% |

S2, S3 e S4 passam em todos. Leitura:
- A regra do Naruto e qualquer aparar **sozinho** tornam o Deus-Água imbatível entre iguais.
- O aparar só fica de pé com as respostas que o próprio SM dá às outras escolas: a velocidade do Golpe da
  Luz (aparar contra o Deus-Espada nunca com vantagem) e a finta do Deus-Norte (vence a disputa e o alvo não
  apara o próximo golpe).
- Sobra um desequilíbrio: o Deus-Norte vence o Deus-Espada em 71%. O "+dano" fixo de +2 não escala com o
  rank. Próximo passo do bench: o +dano escalando (dado extra por rank ou parte do dado do rank).

## 5. Proposta

1. **Aparar ligado ao golpe** (`attack --apara`): depois do acerto, quem tem rank de espada rola d20 + mod
   (FOR/AGI) + rank; total ≥ o do golpe = aparado. 20 natural não se apara (GURPS). Uma reação por rodada
   (o GM controla; Espelho d'Água tira o limite contra vários). A escala vale: 1 rank acima → vantagem de um
   lado e desvantagem do outro; 2+ ranks já é narrativo.
2. **Estilo de quem defende** (`--tecnica-alvo`): técnica do alvo com a condição valendo → **vantagem no
   aparar**, e não desvantagem de quem ataca. Destrava Espelho d'Água e Quebra de Feitiço (esta no `check
   --dc ac:`, que é como o feitiço ataca, `gm/combat.md` §2).
3. **Escolas vivas:**
   - Deus-Água: vantagem no aparar; contra-ataque quando a aparada passa da folga escolhida (decisão do autor).
   - Deus-Espada: aparar contra ele nunca tem vantagem; +dano escalando (a medir).
   - Deus-Norte: disputas `finta` e `desarme` (§19 as nomeia) com +2 da escola; finta vencida = o alvo não
     apara o próximo golpe. Arma improvisada: quem não é Deus-Norte perde o bônus de rank (como a
     proficiência no 5e).
4. **Técnicas fiéis ao texto:** Golpe da Luz (rank inferior não apara), Xeque Sujo (tira a CA de escola do
   alvo), Roubo de Ritmo (vantagem dupla = 3d20, o maior; Elven Accuracy). O "1x/combate" fica com o GM, na
   linha ⚙️.
5. **Trava:** um teste exige que toda chave de mecânica de escola e de técnica tenha leitor no engine.
6. **Visibilidade:** `attack` e `initiative` listam os Estilos da ficha com a condição; o menu etiqueta a
   opção (`[Corte Celeste · Estilo]`).

## 6. Defesa rasa além do aparar (para o autor escolher)

1. **Proteger / interpor-se** (5e Protection e Interception; o Deus-Água é "a escola dos guarda-costas reais"):
   reação de aparar por um aliado ao alcance, ou tomar o golpe no lugar dele.
2. **Defesa total** (ação Dodge do 5e, All-Out Defense do GURPS, Defend do Savage Worlds): abre mão do ataque
   e apara todos os golpes da rodada com vantagem.
3. **Esquiva** para quem não tem espada (GURPS Dodge): reação de AGI sem rank, contra golpe físico. O mago hoje
   só tem CA e barreira.
4. **Recuar e ataque de oportunidade**: o SM diz que "o espadachim atravessa a magia e chega no mago";
   hoje a distância é só narrada.
5. **Muitos contra um** sai sozinho da reação única por rodada (o SM: "só ameaça com números").
6. **Escudo** (bloquear): não há escudo nas tabelas. Prioridade baixa.

## 7. Decisões do autor (2026-10-12)

- Defesa: **o aparar do SM** (teste oposto ligado ao golpe), com o Estilo de quem defende dando vantagem nele.
- Contra-ataque do Deus-Água: **só com folga ≥ 10** na aparada (PF2).
- Entram nesta leva: **proteger aliado, defesa total, esquiva sem espada (só contra golpe físico), recuar e
  ataque de oportunidade**.
- Treino em cena: **20 h = 1 semana** do relógio.
- Medido depois das decisões: o "+dano" do Deus-Espada passa a +2 e mais **25% dos dados do rank** (Santo: +2d8).
  Com a velocidade do Espada e a finta do Norte, todos os duelos entre iguais ficam entre 41 e 61% (S2–S5 ✅;
  `estilo_bench.py D3c+25%`). A 50% também passa (pior 61%), mas é mudança maior; fica a menor.
- A esquiva não vale contra feitiço, e só a Quebra de Feitiço apara magia (o autor lembrou que quebrar feitiço é
  raro no mundo). Contra magia seguem barreira, contramagia (Santo+) e Touki Pleno.

## 8. O que entrou (2026-10-12)

`rules/combat.json#defense` e `#engagement`, `checks.json#contests.{finta, desarme}` (o `aparar` saiu da lista: é a reação
do golpe), `swordsmanship.json#schools` e o catálogo de técnicas; `engine/checks.py` (`_defend`, `_check_engagement`,
`_kit`), `engine/dice.py` (`adv3`), `engine/validate.py` (`ENGAGEMENT`, vocabulário novo); `tests/test_defense.py` (18 testes,
todos reprovam no código anterior). Réplica: `validate` válido nas duas campanhas; os 4 ataques reais da `klein_caelwyn`
(T000017, T000018, T000029, T000056) dão o mesmo resultado (erro, 20 natural, escala, crítico contra monstro).

Fica para depois: a reação gasta não é contada pelo engine (o GM controla, a linha ⏳ avisa); o "1x/combate" das técnicas
também é do GM; a esquiva contra feitiço ficou de fora por decisão do autor.
