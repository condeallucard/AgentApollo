# Fidelidade aos arquivos do projeto — diagnóstico (2026-10-03)

> **Estado: resolvido** no mesmo dia (commits "Mundo do projeto como
> autoridade…" e seguintes). Cobertura seção a seção: `docs/source_coverage.md`.

> Entrada do `/goal` de correção. Os 6 arquivos em
> `universes/mushoku_tensei/source/` (`MUSHOKU_TENSEI_*`) são o RPG e o
> mundo do autor: meses de trabalho construindo um mundo próprio em torno de
> Mushoku Tensei, com mudanças deliberadas (sem Hitogami, Deus Exterior,
> mais raças que a obra, raças jogáveis também por NPCs, regras próprias).
>
> **Hierarquia de fontes (de cima para baixo; a de cima sempre vence):**
> 1. **Projeto** — os arquivos `MUSHOKU_TENSEI_*`. O que está ali é o mundo,
>    mesmo quando difere da obra. Não é "divergência": é o cânone da mesa.
> 2. **Obra original** (light novel/anime/wiki) — PODE SOMAR onde o projeto
>    não fala e desde que não contradiga nada do projeto. Marcada com a
>    fonte. O que o projeto removeu (Hitogami) ou redefiniu (Deus Dragão sem
>    nome nem missão) não volta pela obra.
> 3. **Outros RPGs / criação do sistema** — mecânica e conteúdo para
>    lacunas, marcados como interpretação/criação e adaptados à física deste
>    mundo (o próprio SM, erro 20, proíbe Voz do Mundo, painel de status,
>    skills de outro cenário).

## Erro de modelo (a causa raiz)

1. A auditoria (`docs/system_audit.md`, item C4 e outros) deixou a obra/wiki
   **vencer** o Sistema Mestre quando divergiam. Usar a obra para somar é
   certo; deixá-la contradizer o projeto é o erro.
2. `canon/` foi montado como "o que a obra diz" com as decisões do projeto
   como "divergências" por cima (`adaptation/divergences.json`, nível
   `rpg_created`). Invertido: o mundo do projeto é a base; a obra é camada 2.
   Hitogami removido, Deus Dragão herdeiro, Deus Exterior, raças expandidas
   (XI-6), Fittoa intacta são **fatos do mundo**.
3. `adaptation/rpg_content/` rotula Deus Exterior e Raças Expandidas como
   "criados pelo RPG". São conteúdo do projeto (SM XI-3, XI-4, XI-6).
4. Contradições **internas** do projeto se resolvem pelas regras dele
   (patch mais recente vence; 24-A é fonte única de população; a nota de
   reconciliação de L-NPC §1 resolve o 4º assento) — não pela obra.
5. Aportes da obra que NÃO contradizem o projeto podem ficar, marcados como
   camada 2 (ex.: "o Deus Técnica cunhou o nome Sete Grandes Potências").

## Contaminação concreta encontrada

| Onde | Problema | Correto (fonte) |
|---|---|---|
| `canon/characters/sete_potencias.json` | ordem da wiki (Laplace Demônio 4º; Morte 5º; Espada 6º; Norte 7º); 15 fatos `FW-7P` | SM §4: 1 Técnica, 2 Dragão, 3 Luta, 4 Morte, 5 Espada, 6 Norte, 7 posição histórica variável (= o nome selado de Laplace, L-NPC §1 nota) |
| idem, `char_deus_dragao` | nome "Orsted"; "missão de derrotar o Hitogami"; "maldição de medo" | SM 4-A / L-NPC §1.2: **sem nome pré-definido** (a mesa nomeia se entrar em cena); sem missão; sem maldição |
| idem | "Badigadi desaparecido (wiki)"; "Técnica desaparecido (wiki)" contradizem L-NPC | Badigadi com corte em Rikaris; Técnica no pico da Montanha do Rugido do Dragão (lenda). Aportes que não contradizem (sobrenome Rybak, "o Técnica cunhou o nome") podem ficar como camada 2 |
| `canon/characters/historicos.json` | `char_hitogami` como entidade do cânone; Deus Dragão original "morto pelo Hitogami" | Hitogami não existe no mundo; o original sucumbiu aos ferimentos e enviou o filho como herdeiro (L-CRON Era 2) |
| `canon/history/eras.json` era_2 | fato "Na obra… Orsted" | versão do projeto apenas |
| `canon/invariants.json` MT-CAN-08 | ordem da wiki; SM §4 marcado "uncertain" | SM §4 |
| `canon/timeline/calendario.json` | fato de "busca web" sem fonte clara | manter só se confirmado como camada 2, com fonte |
| `canon/organizations/organizacoes.json` `org_sete_potencias` | fatos `FW-7P` | manter os que não contradizem o SM, como camada 2 |
| `canon/README.md`, `engine/universe.py` (níveis de confiança), `engine/canon.py` (lint) | a obra é a base; o projeto é "divergência" | níveis por camada: `project` (1) · `obra` (2, só soma) · `rpg_interpretation` / `rpg_created` (3); o lint exige camada e fonte, e acusa fato de camada 2/3 que contradiga um de camada 1 quando marcado como tal |
| `campaigns/demo_roa` | quest D paga 3000 cobres; adiantamento 500; Rudi com 1800 cobres | SM §24: recompensa D = 10–50 cobres; E = 1–5 ferros. Refazer a economia da demo |

## Regras do SM que precisam estar transpostas (conferir uma a uma)

Não basta o cânone: o SM é sobretudo **regra de condução do Mestre**. Conferir
se cada item abaixo está em `rules/*.json` (número), `policies/*.md` /
`gm/*.md` / skills (condução) ou no engine (o que é verificável):

- **Criação (SM §5, 5-A, §8, XI-1, XI-2, XI-4, XI-5, XI-5-A):** Criação
  Express (build completo em 1 mensagem, no máximo 3–4 perguntas, o DM erra
  para cima — o formato pergunta-a-pergunta é PROIBIDO); Passo 0 com os
  diais; Antecedente obrigatório do Reencarnado (domínios, piso mental,
  acelerador físico, perfil especialista/generalista); pacote 5-A inteiro;
  bênçãos sem limite de slots + Regra do Uso Obrigatório + regra do slot de
  Dádiva; Herança de outra obra (estágios de liberação) e os 3 caminhos de
  personagem existente.
- **Patrono / Deus Exterior (XI-3):** desenhado junto com o PC na Criação
  Express; nome, domínio, personalidade, motivo, 3 diais (presença
  VINCULANTE, contrapartida graça livre/investidor com trava anti-side-quest,
  intervenção material); bênçãos pedidas como cena de vínculo; ele é NPC
  do mundo vivo (presença conta na rotação); não conhece o Deus Dragão.
- **Condução (SM §6, §13, §28, §29, §30–30-C, §32, §33, §34, §35, §37, §38,
  38-A, §39, §41, §42–42-A, XI-7):** Impacto Cotidiano dos atributos; Proibido
  Puxar Para Trás; Descrição Física do PC; registro adulto ÚNICO e ativo
  (§33 — limites fixos inalterados); mundo vivo e mundo aberto; registros de
  narração (vida/tensão/épico) e narração estilo anime (decupagem, Voz do
  Canto); o Canto é cena; Impacto Pleno; turno composto; clímax para antes da
  escolha; morte é parte do gênero; problema nasce dos fios; vitória tem eco;
  arco-mestre Canto→Casa→Território→Trono; protocolo de time skip completo;
  governo (ficha de domínio, ministros 30-A, inteligência, fazenda, PIB,
  sentimento popular, presença pública); escopo de regra e soberania de casa
  nova (§29); erros 1–43 e M1–M18 como checklist; bloco ⚙️ CONFIG e blocos
  obrigatórios do save (42-A: mapa do segredo, vozes de NPC, DNA da
  narração, fama por região, promessas).

## O que pode somar (bem-vindo, sempre abaixo do projeto)

- Da **obra**: detalhes de lugares, história, povos, criaturas, organizações
  e personagens que o projeto não cobre — marcados como camada 2.
- De **outros RPGs**: mecânicas para lacunas (ex.: graus de sucesso,
  relógios de facção, oráculo — já usados) e conteúdo de apoio, adaptados à
  gramática do Mundo de Seis Faces (ranks, mana, treino, encantamento).
- Do **autor, daqui em diante**: o mundo continua crescendo; regra nova
  entra no projeto (camada 1) por decisão dele.

## O que fica

Arquitetura (agente de terminal como GM, JSON + engine Python, apply atômico,
camadas, conhecimento por NPC, dados verificáveis, testes) continua válida.
Muda o conteúdo e a hierarquia de fontes, não o motor.
