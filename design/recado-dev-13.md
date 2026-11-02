# Recado nº 13 (rascunho, 2026-11-02) — o tom adulto no contrato, no recap e no índice

> O autor (02/11), no chat do Designer: "tá faltando ponteiros pro Mestre sobre o contrato que deveria
> estar em Agents, tom adulto é invariável e ele não leu, aparentemente não sabia. Agora ele já se
> ajustou, mas pode se perder de uma sessão a outra."
> No chat do Mestre da dante (Codex), depois do T000049: "Leia sobre o tom adulto, que é uma regra
> inviolável do mundo, além do fato de existir poligamia, bordéis, entre outros."

## Medida

Fontes: o log do chat do Codex (`~/.codex/sessions/2026/11/02/rollout-…18-59-16…` e `…19-28-41…`) e os
turnos T000047–T000050.

- **O que o Mestre leu ao retomar:**
  - as skills `retomar`, `rpg-resume`, `rpg-turn` e `rpg-npc-act`;
  - o `RETOMAR.md`, o `gm/turn.md`, o `scene.json`, o `campaign.json`, o T000046 e o caderno;
  - a `narration.md`, a `gm_conduct.md`, a `save_and_resume.md`, a `oracle.md` e os preços.
- **O `content.md` não foi aberto nenhuma vez** em 4 turnos de uma "noitada" na taverna (T047–T050).
  Só foi aberto quando o autor pediu.
- **Por que não leu:** o `AGENTS.md` §3 manda ler "regras, cânone e fichas sob demanda", e nada
  na cena acionou a política. O §13 do AGENTS, que todo agente recebe em todo chat, fala do conteúdo
  só como **limite**: o que nunca pode, e a cena íntima sem corte. A regra que faltou está só no
  `content.md` §2: o registro é **único e sem nível**, a vida adulta aparece **sem o jogador pedir**
  e "campanha limpa com registro confirmado é violação (M13)".
- **O recap também não leva o tom:** a linha `⚙️ CONFIG` (`engine/memory.py`) mostra origem, poder,
  viagem, herança, ritmo e dificuldade. O `config.content` da dante (escravidão, violência e
  tragédia em `present`) fica de fora.
- **O índice não acha a regra:** `engine rules "tom adulto"` devolve os passos de criação e as fases
  de vida. A linha que existe no `rules/index.json` aponta para o §1 do `content.md` (limites),
  não para o §2 (registro).
- **O ajuste se perde:** o Codex respondeu no OOC "reli a regra… vou conduzir a cena com esse
  entendimento", mas não gravou nada. Não há linha no DNA nem no caderno, e o chat novo começa sem
  isso.
- Junto veio outro erro: no T000048, o Mestre usou um oráculo ("há outros fregueses?") para compor
  o elenco de uma taverna. A regra já existe (lugar comum tem gente sem dado), e o Mestre a achou e
  reconheceu. Não pede nada aqui.

**Causa:** a regra positiva do tom não está em nenhum lugar que o Mestre lê sempre. A correção é
pô-la nos três pontos de uso: o contrato, que vai em todo chat; o recap, em toda retomada; e o
índice, em toda dúvida. Isso não aumenta a leitura por turno.

## 1. `AGENTS.md` §13, o parágrafo **Conteúdo** (texto pronto, saldo −5 B)

Atual:
```
**Conteúdo** (`universes/mushoku_tensei/policies/content.md`): cena
íntima entre adultos (18+, corpo adulto) em beats, sem teto, nunca cortada
antes do limiar do ato; limite do modelo fica só no chat; qualquer conteúdo romântico, sensual ou sexual
**somente entre adultos** — **nunca** com menores, corpo infantil, raça de
aparência infantil, ou reencarnado em corpo de criança, sob nenhum
enquadramento (inviolável); o "não" de NPC é "não"; temas pesados com peso
e sem gratuidade.
```
Novo:
```
**Conteúdo** (`universes/mushoku_tensei/policies/content.md`): tom
adulto e sem nível; desejo, poligamia e bordel são vida do mundo e entram
sem o jogador pedir; cena íntima de adultos (18+, corpo adulto) em beats,
sem teto, nunca cortada antes do limiar do ato; limite do modelo só no
chat; romance, sensualidade e sexo **só entre adultos**, **nunca** com
menor, corpo infantil, raça de aparência infantil ou reencarnado em corpo
de criança, sob enquadramento nenhum (inviolável); o "não" de NPC é
"não"; tema pesado com peso, sem gratuidade.
```
Na mesma troca, a lista "Agentes nunca":

Atual:
```
9. dependem do histórico da conversa;
10. violam a política de conteúdo, sob qualquer enquadramento.
```
Novo:
```
9. dependem do histórico da conversa.
```
Sai o item 10, que repete o parágrafo logo acima ("inviolável", "sob enquadramento nenhum").
Nenhum teste nem regra cita o "§13 item 10"; o `test_lookup` procura "limite do modelo" no §13, e
a frase continua lá.

Por que "desejo, poligamia e bordel" e não "os temas pesados": a escravidão, a violência e a
tragédia têm dose na sessão zero (`config.content`, `present`/`background`/`absent`). A vida adulta
não tem dose: é o registro, que o `content.md` §2 diz ser "ÚNICO e sem nível".

## 2. O recap leva o tom (engine; o DEV escolhe o como)

- Na linha `⚙️ CONFIG` do `recap`, ou numa linha logo abaixo dela: o `config.content` (por exemplo,
  `conteúdo: escravidão=present · violência=present · tragédia=present`) e o ponteiro do registro
  (`tom adulto sem nível: content.md §2`).
- São uns 100 bytes por retomada e nada por turno.
- **Teste:** o recap de uma campanha com `config.content` mostra os três temas e o ponteiro. Sem
  `config.content`, mostra só o ponteiro, porque o tom não depende da sessão zero.

## 3. O índice acha o registro

Uma linha nova no `universes/mushoku_tensei/rules/index.json`:
```
{"when": "tom adulto, registro, noitada, taverna, bordel, poligamia, descrever corpo, sanitizar, campanha limpa", "see": ["policies/content.md §2", "policies/content.md §3"]}
```
- **Teste:** `engine rules "tom adulto"` e `engine rules "bordel"` acham o `content.md §2`.

## OOC para a dante (depois da leva)

Uma linha: o tom adulto agora está no AGENTS §13 e no recap, e não precisa ir para o DNA nem para o
caderno. Sem `/retcon`, porque os turnos T047–T050 não têm erro de estado, só uma narração magra.
