# Auditoria de peso — o que o Mestre carrega (2026-11-04, leva 73)

> Pedido do autor: "algo me diz que o RPG está pesado demais mesmo modulado";
> no Claude a mesa vai bem, no Codex (GPT-6.1 Sol) o Mestre se perde. Medido no
> `main` em `4f95db97`, nas mesas `dante_silbern` (109 turnos) e `klein_caelwyn` (226).
> Doc do autor e do Dev: o Mestre não lê este arquivo.

## 1. Resposta curta

Sim, está pesado, e o peso não está onde o orçamento olha. As 41 regras em `.md`
somam **180.187 bytes, a 23 do teto** (`tests/test_project.py#RULE_TOTAL`). A poda
de 16/10 levou 189 → 169 KB, e o total voltou a 180 KB em 19 dias, com dois aumentos
de teto. O que mais pesa na conversa do Mestre fica **fora** do orçamento: o `recap`
(21 KB), o caderno da mesa (17 KB), o `engine/README.md` (30 KB, que o `gm/turn.md`
indica para a gramática) e os plugins do host.

O problema maior não é o tamanho. É a **mesma regra escrita várias vezes com
palavras diferentes**. Para o GPT isso custa mais que para o Claude, porque ele segue
cada versão ao pé da letra e gasta raciocínio conciliando as cópias (§2).

## 2. O que a pesquisa diz

| Fonte | O que mostra | O que entra aqui |
|---|---|---|
| IFScale (Jaroslawicz et al., NeurIPS 2025, arXiv 2507.11538) | 20 modelos, de 10 a 500 instruções: o cumprimento cai com a densidade (o melhor fica em ~68% a 500), e o modelo favorece as instruções do começo | cada regra nova tira atenção das outras; o que é inviolável vai primeiro |
| Chroma, *Context Rot* (jul. 2025) | 18 modelos pioram quando a entrada cresce, mesmo em tarefa fácil; texto parecido que distrai piora mais | a mesma regra em 3 arquivos é o distrator que mais confunde |
| Anthropic, *Effective context engineering for AI agents* | "smallest possible set of high-signal tokens"; não empilhar casos de borda; carregar o contexto na hora, por ferramenta | a regra viva sai do engine na hora do turno, não de um `.md` lido no começo |
| Guias da OpenAI (GPT-5/5.x, Codex; via resumos de terceiros) | instrução contraditória ou vaga prejudica mais o GPT-5 que os modelos anteriores; "um AGENTS.md curto e exato vale mais que um longo cheio de regras vagas"; MUST/NEVER só para restrição dura | para o Codex, cortar cópias vale mais que cortar bytes |
| Jang et al. 2022 (arXiv 2209.12711); Rana 2026 (arXiv 2601.08070) | instrução negada é seguida pior que a afirmativa, e a supressão do "não faça X" é fraca justamente onde falha | "nunca X" vira "faça Y" quando existe um Y; o NUNCA fica com os invioláveis |

Não verifiquei nada específico do GPT-6.1 Sol: as recomendações valem para a família
GPT-5.x e o Claude. O limite de 32 KiB do AGENTS.md no Codex (`project_doc_max_bytes`)
vem de guias de terceiros; com 15,6 KB, estamos dentro dele.

## 3. Medições

### 3.1 O que entra antes da primeira narração (retomada da dante)

| O quê | Bytes | Quando | Host |
|---|---|---|---|
| `AGENTS.md` | 15.616 | toda sessão, em qualquer modo | os dois |
| `CLAUDE.md` + índice da memória | 514 + 6.855 | toda sessão | Claude |
| plugins do host (superpowers; ponytail no Claude) | ~7.500 | toda sessão | os dois têm o superpowers ligado |
| `rpg-resume` + `recap dante_silbern` | 1.593 + 21.257 | ao retomar | os dois |
| `gm/caderno.md` da dante + 2 últimas `narrative` | 16.898 + ~10.000 | ao voltar (o próprio caderno manda) | os dois |
| `rpg-turn` + `gm/turn.md` | 5.403 + 5.493 | 1º turno e depois de cada resumo automático | os dois |
| `policies/narration.md` + `agents/narrator.md` | 14.788 + 2.033 | idem | os dois |
| **total** | **~108 KB (~30 mil tokens)** | | |

Depois do resumo automático da conversa, o que foi lido no começo some e só volta o
que o host injeta de novo e o que o engine imprime de novo. O projeto já sabe disso
(o `recap` traz o DNA porque "o resumo da conversa perde o estilo").

### 3.2 Onde está o peso

- **O protocolo do turno existe três vezes:** `AGENTS.md` §6, `rpg-turn` ("resumo
  operacional", 5,4 KB) e `gm/turn.md` (5,5 KB). A skill e o protocolo listam os mesmos
  passos com comandos e redação diferentes, e as duas versões são lidas juntas.
- **"Dado de cabeça" está em 5 lugares** (`AGENTS.md` §8 e §13, `gm/dice.md`, `agents/rules.md`
  duas vezes, `rpg-turn`). As listas de "Nunca" se repetem em `AGENTS.md` §9 (coluna) e
  §13, nas seis seções `## Nunca` de `agents/*.md` e no fim de três skills.
- **Proibição:** 419 ocorrências de nunca/não/jamais/proibido nos 41 arquivos.
  Densidade mais alta em `gm_conduct.md` (4,4/KB), `oracle.md` (4,2), `dice.md` (3,6),
  `patron.md` (3,6), `content.md` (3,5). O `recap` da dante traz 40 linhas com proibição.
- **O engine já cobra a regra:** 261 códigos (189 recusas, 77 avisos), 59 deles citados na
  prosa. Recusa com mensagem que explica a correção não precisa de prosa antes, a não
  ser que aconteça muito (recusa também custa: uma volta a mais).
- **`AGENTS.md` carrega seção de Dev em toda sessão de jogo:** §16 (1,3 KB) e a tabela
  de skills §15 (1,2 KB), que os dois hosts já listam sozinhos pela `description`.
- **`gm/turn.md` §4 aponta a gramática no `engine/README.md`** (29,6 KB fora do orçamento;
  uma célula de tabela do `npc` tem 1,5 KB). O `turn add --help` já tem a gramática
  inteira em 3 KB.
- **`recap` da dante: 21 KB, 12,8 KB deles o DNA da mesa,** que o recap imprime inteiro.
  Só a seção "Trilha" (trilha sonora com links e números de episódio) tem 6 KB. Na
  "Decupagem típica" entraram correções de OOC, e não decupagem.
- **Caderno da dante (16,9 KB) virou diário:** seções "Após T0000xx" empilhadas; o
  "Ao voltar" ainda fala do T000063 (a mesa está no T000109).
- **Atrito na montagem do turno:** o Mestre da dante escreveu `T000090/92/93_prepare.py`,
  que importam `engine.campaign` para gerar os pedaços, e lotes de 5 a 7 KB. É sinal de
  que citar JSON no shell (`op create` com objeto) está difícil. O `--from arq` existe e
  não foi usado.

### 3.3 Fora do projeto: os hosts

O superpowers está ligado no `~/.codex/config.toml` e no `~/.claude/settings.json`. No
Claude, ele injeta ~5 KB a cada sessão em caixa alta ("YOU DO NOT HAVE A CHOICE",
"invoke brainstorming first"), concorrendo com o `AGENTS.md`. No Codex, o ponytail está
desligado (`enabled = false`). Isso é configuração do autor, não regra do projeto. O
projeto continua agnóstico; quem decide ligar ou desligar é o autor.

## 4. Propostas (o autor escolhe; nada muda o sentido de regra)

**N1 — Ponteiros (sem tirar regra; ~4 KB a menos no que entra sempre).**
`AGENTS.md` §16 vai para `docs/architecture.md` (o Dev já lê esse arquivo primeiro); §15
vira uma linha ("skills em `.agents/skills/<nome>/SKILL.md`; a `description` diz
quando"), mantendo os nomes para o teste; §7 fica com os seis comandos do turno (os
outros estão na `rpg-turn`); o `gm/turn.md` aponta o `turn add --help` no lugar do
README. Resultado: `AGENTS.md` de 15,6 para ~11,5 KB nos dois hosts, em toda sessão.

**N2 — Uma fonte por regra (~6 KB a menos no turno, e sem versões que divergem).**
A `rpg-turn` vira o único passo a passo do turno (é a skill que os dois hosts carregam
sob demanda); o `gm/turn.md` fica só com o que não está nela (sem Python, categorias
de `intent.type`, recuperação). Os "Nunca" ficam numa lista só, o `AGENTS.md` §13;
o §9 vira papel → arquivo, e cada `## Nunca` de `agents/*.md` dá lugar a um ponteiro.
Teste novo de frase repetida entre arquivos (o `repeated_sentences` já existe) ligado
a todo o conjunto.

**N3 — Proibição vira instrução (sem mudar o sentido).** "Nunca X" vira "faça Y" sempre
que existe um Y ("dado de cabeça" vira "todo dado sai do `check`/`roll`"). O NUNCA fica
só nos invioláveis: menores e conteúdo (`content.md`), estado pelo engine, dados, saber
do NPC, cânone e o PC decidindo. Começa pelos 5 arquivos mais densos.

**N4 — Teto que olha o lugar certo.** Orçamento do caminho quente separado (o que entra
em toda conversa: `AGENTS.md`, `rpg-turn`, `gm/turn.md`, `narration.md`, `narrator.md`),
com teto menor que o de hoje, e o `engine/README.md` no orçamento. A cada leva, regra
nova substitui ou muda de lugar, como já diz o teste.

**N5 — Campanha (pelo OOC; o Dev não toca em `campaigns/`).** Para o Mestre da dante:
enxugar o DNA (a "Trilha" para 3 a 5 linhas; o que é correção de OOC sai da "Decupagem
típica") e trocar o diário do caderno por um "Ao voltar" único e atual. No engine
(decisão do autor): o `recap` mostra o DNA até um teto por seção, e o resto fica no
arquivo.

**Ganho esperado (N1–N5):** de ~108 KB para ~80 KB antes da primeira narração (−25%;
~75 KB com o superpowers desligado neste projeto), sem perder regra viva, e o turno
passa a ter uma versão só do protocolo. O N3 corta pouco em bytes: o ganho dele está no
cumprimento.

## 5. O que não muda

`policies/content.md` (o tom, a cena íntima de adultos sem teto, e o NUNCA com menores) e
toda decisão do autor gravada em regra. O que muda de lugar continua com ponteiro e
teste. A poda de 16/10 (`git show 1f9db2e:dev/plano_poda.md`) já fez os cortes do tipo
"o engine cobra → uma linha"; esta proposta ataca outra coisa: as cópias, as proibições
e o que está fora do orçamento.

## Fontes

- [How Many Instructions Can LLMs Follow at Once? (arXiv 2507.11538)](https://arxiv.org/abs/2507.11538)
- [Chroma — Context Rot](https://trychroma.com/research/context-rot)
- [Anthropic — Effective context engineering for AI agents](https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents)
- [Prompting GPT-5.5 in Codex CLI (resumo do guia da OpenAI)](https://codex.danielvaughan.com/2026/05/09/prompting-gpt-5-5-in-codex-cli-outcome-first-agents-md-reasoning-effort/)
- [Vellum — GPT-5 prompting guide (resumo)](https://www.vellum.ai/md/blog/gpt-5-prompting-guide)
- [Jang et al. 2022 — Negated prompts (arXiv 2209.12711)](https://arxiv.org/abs/2209.12711v1)
- [Rana 2026 — Semantic Gravity Wells: why negative constraints backfire (arXiv 2601.08070)](https://arxiv.org/html/2601.08070v1)
- [Codex — AGENTS.md e skills, limite de 32 KiB (guia de terceiros)](https://codex.danielvaughan.com/2026/04/12/codex-cli-customisation-stack-unified-system/)
