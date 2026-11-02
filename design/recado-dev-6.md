# Recado nº 6 ao DEV: o que o Mestre sabe só no Claude, e os ponteiros de narração

> Rascunho do Designer (2026-11-01). Não enviado: as decisões do autor (A5, A6) saíram em 01/11; espera o texto
> pronto e o OK do autor para enviar. O texto pronto por troca (atual/novo, saldo ≤ 0) sai depois das decisões.

## Por quê

Desde 01/11 a mesa da `dante_silbern` tem o Codex CLI como Mestre. As 36 notas da memória
automática do Claude ficam fora do projeto, e o Codex não as lê. Das 36, 16 são de fluxo do
DEV e do Designer; as outras 20 mudam o que o Mestre faz em cena. Cada uma foi procurada
nas policies, em `gm/`, nas skills, nas `rules/` e nos DNAs das mesas.

## A. O que o Mestre faz e só o Claude sabe (6)

| # | Preferência do autor | Onde está hoje | Destino proposto |
|---|---|---|---|
| A1 | **Presente do indicativo** em toda mesa (2026-10-27: o pretérito é evasão) | só nos DNAs (klein, dante) | `narration.md`, uma linha na pessoa narrativa |
| A2 | **O limite do modelo se diz no chat**, na hora, e nunca vira texto de arquivo (cursor, DNA, resumo, memória) (2026-10-06) | em lugar nenhum | `content.md`, uma linha. Mais urgente com dois modelos na mesma pasta |
| A3 | **Causa antes de drama:** nada acontece para entreter o PC; nêmesis só com motivo gravado e decisão do NPC (2026-10-27) | `design/BIBLIA.md` §0 (o Mestre não lê) e o erro 29 (só combate) | `gm_conduct.md` §3, uma linha |
| A4 | **Encontro de verdade:** gente fazendo as próprias coisas, não uma fila de apresentação (klein T000177) | `narration.md` só tem o elenco por raça | `narration.md`, junto do "Elenco real" |
| A5 | **Nomes curtos e simples**, no estilo MT ou medieval (Paul, Hans, Walter) (klein T000160) | só no DNA da klein | `narration.md` (autor, 01/11: toda mesa) |
| A6 | **Sessão zero: toda escolha nova vira pergunta, com a recomendação** (2026-11-01) | a skill `rpg-start-campaign` diz o contrário: "no máximo 3–4 perguntas; o resto você decide" | a skill e `gm/character_creation.md` (autor, 01/11: toda sessão zero; a proposta completa segue pronta) |

Ficou de fora: a leitura completa dos Seis Olhos, a faixa e os óculos e o Klein lutando sem
arma. São da klein e já estão nos arquivos dela. A leitura completa já vale para o patrono
(`origins.json`, "nada aparece depois"); estender a regra a todo sentido sobrenatural do PC
fica para quando outra mesa precisar dela.

**Já no projeto (9):**
- o cabeçalho 📍 e a fala do PC em discurso direto (`narration.md`);
- os comandos sem barra (AGENTS §12);
- as etiquetas do menu (§6.5) e a opção sem fato inventado (§6);
- a investigação com quadro (`oracle.md` §3-A);
- o desejo sem preço e a poligamia (`gm_conduct.md` §0, `npc_conduct.md` §2);
- o mundo cruel e a intimidade sem teto (`content.md`, `ACT_CUT_EARLY`);
- o PC overpower sem nerf (erros 32 e 37);
- a recompensa com impacto (`rewards.json`);
- a bênção passageira (engine).

## B. Os ponteiros de narração (pedido do autor: facilitar para qualquer Mestre)

`engine rules <assunto>` lê o `rules/index.json`: 44 situações, todas de regra e engine.
Medido em 01/11 com as palavras que o Mestre usaria:

| Pergunta | Acha a regra certa? |
|---|---|
| oráculo, menu | sim (📇) |
| cabeçalho, tempo verbal, fala do pc, nomes, encontro, sessão zero | **não**: a busca por palavra cai em oráculo, domínio ou combate |

Proposta: até 8 situações novas no `index.json`, só ponteiros, como o arquivo pede, para o
que o Mestre procura sobre forma e condução:
- forma do turno: cabeçalho, pessoa e tempo verbal, fala do PC, tamanho (`narration.md` §§);
- quem está em cena: elenco vivo, raças, nomes, retrato na primeira aparição;
- criação e sessão zero (`gm/character_creation.md`, a skill);
- conteúdo: limite do modelo, intimidade, mundo cruel (`content.md`);
- mundo vivo e causa (`gm_conduct.md` §3–§4).

Custo: zero por turno (o índice nunca se carrega no turno; o comando o lê). O teste é o mesmo
da leva 48: as 6 perguntas que hoje erram passam a cair no 📇 certo.

## Ordem

1. ~~O autor decide A5 e A6~~ (feito em 01/11: as duas valem para toda mesa).
2. O Designer escreve o texto pronto de A1–A6 por troca e as linhas do índice.
3. O DEV aplica numa leva só, avisando o Mestre (Codex) pelo OOC.
