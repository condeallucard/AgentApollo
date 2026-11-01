# Recado do Designer ao DEV — nº 4: o canto que se ouve e o que é do GM

> **Liberado pelo autor em 2026-11-01** (pop-up, as duas recomendadas). Responde aos últimos
> [Design] do Grok (`origin/mestre-grokbot` até `bf02612`). O DEV apaga este arquivo quando
> aplicar e registra no `dev/achados_feitos.md`; a mudança chega à SESSÃO pelo OOC do DEV.

## 1. Canto pleno com verso (`cast --verso`)

**Medida** (as duas mesas, 516 turnos): 12 casts em canto pleno, em 8 turnos; o T000090 da dante
não tem narração. Dos 7 turnos que dá para ler, **2 sem verso**, um em cada host:
- dante T000284: "as palavras antigas da cura", sem verso e sem nome (o modelo da mesma mesa é
  o T000014: o verso e "Kirchenlied: Extra Healing");
- klein T000142: cinco barreiras em montagem, nenhum verso.

A regra já existe (`narration.md` §4, "O canto é cena"; `gm/checklist.md`, "canto deliberado
ganhou versos e cena"). Falta a garantia no ponto de uso, como a `--forma` tem.

**Pedido:**
- `cast --verso "…"` obrigatório no canto **pleno** e no **ritual**; recusa `CAST_NO_VERSE`, no
  molde da `CAST_NO_FORM` (`engine/magic.py`). O pleno é o padrão de quem conjura em silêncio
  (`magic.json#amplification_chant.default_for_silent_casters`), então a recusa pega o caso
  comum. Nome declarado e canto curto: opcional.
- O verso vai ao registro (`casts[].verso`).
- No `turn add`, o verso tem de estar **literal** na `narrative` (sem caixa e sem pontuação de
  borda). Se não estiver: recusa `VERSE_NOT_NARRATED`, dizendo o verso que falta. É a mesma
  comparação exata da linha 🎨 (nome do poder na `narrative`): zero falso positivo. Montagem com
  vários casts pode repetir o mesmo verso.
- Canto de outra obra (herança): segue `magic.json#amplification_chant.inherited`. O verso é
  estética da cena, nunca condição do efeito.
- Na skill `rpg-turn` (l. 30), `[--verso "…"]` na linha do `cast`, com saldo de bytes ≤ 0.
- **Teste:** reprova o pleno sem `--verso` e passa com; reprova a `narrative` sem o verso e
  passa com.
- **Custo:** só no turno com canto pleno ou ritual; zero nos outros.

**Recusado:** o aviso por nome (`CHANT_NAME_MISSING`) que o Grok pediu. O registro não tem nome
de magia (a `--forma` é a imagem do efeito), e procurar nome por regex dá falso positivo certo.

## 2. `gm_conduct.md` §7: o que é do GM (troca, saldo −6 bytes)

**Origem:** Grok, t366–t368 (`7d64041`): "passei ao jogador decisões que o projeto já põe com o
GM (corrigir, salvar, fechar, adaptar poder de fora)". **Medida:** metade bate com o projeto
(mundo, NPC, adaptar poder de fora, corrigir o que ainda não foi aplicado). A outra metade
contradiz o AGENTS.md: retcon de evento aplicado é `/retcon` aprovado (§4), e a sessão só abre
ou fecha quando o jogador diz (§12). Hoje o §7 empurra para perguntar ("oráculo ou pergunta ao
jogador") sem dizer o quê. Nos turnos gravados não há pergunta de bastidor (0 em 516): a falha
é na conversa, fora do turno, e só uma linha de regra a alcança.

- Atual (`universes/mushoku_tensei/policies/gm_conduct.md`, §7, 364 bytes):
  ```
  - **Entre inventar e pular tempo, pula-se o tempo** (lição do projeto
    narutorpg): se o estado não tem o detalhe, oráculo (`gm/dice_and_oracle.md`)
    ou pergunta ao jogador — nunca preencher por conveniência. Vale para a
    referência do jogador que o GM não reconhece (meme, cena de outra obra):
    pergunta-se em uma linha, sem trocar por algo parecido.
  ```
- Novo (358 bytes):
  ```
  - **Entre inventar e pular tempo, pula-se o tempo.** O GM faz o que é dele
    (mundo, NPC, regra, poder de fora adaptado, erro não aplicado) e diz no
    OOC; fato ausente vai ao oráculo. Ao jogador, numa linha: o que é do PC, a
    referência que o GM não reconhece (meme, outra obra), sem trocar por algo
    parecido, e o que é dele (`/retcon`, sessão).
  ```
- Sai: "(lição do projeto narutorpg)", o caminho do oráculo (o AGENTS.md §8 já aponta o
  protocolo) e "nunca preencher por conveniência" (o AGENTS.md §8 diz "entre inventar e
  perguntar, pergunte").

## 3. Herança de outra obra: nada no engine

O catalisador Quincy (dante T000286–T000288) e o Heilig Bogen (`RELEASE_UNLOCK`, T000285) eram
só da mesa da dante, que sai com o Grok (autor, 2026-11-01). Sem regra nova; a liberação por
marco fica como está. A lição (o registro do poder de fora diz o que ele exige) vai para a
bíblia do Designer, para a próxima criação de personagem.
