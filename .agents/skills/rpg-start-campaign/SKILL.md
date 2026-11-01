---
name: rpg-start-campaign
description: Cria uma campanha nova do RPG persistente (sessão zero, criação do personagem e primeira cena). Use quando o jogador disser "/novo", "nova campanha", "quero começar um personagem" ou quando não houver campanha em campaigns/ além de _template e da demo.
---

# Começar campanha

Modo JOGO. Protocolo completo: `gm/character_creation.md`.

1. **Criar a pasta da campanha**
   ```bash
   python3 -m engine new <id> --preset mundo_pleno_v7 --pc pc_<nome> --title "<título>"
   ```
   Sem Python: copie `campaigns/_template/` para `campaigns/<id>/` e ajuste
   `campaign.json` (`id`, `title`, `player_character`, `config` do preset).

2. **Criação Express (SM XI-2) — o formato pergunta-a-pergunta é PROIBIDO.**
   - O jogador declara o conceito em 1 mensagem. Se ainda não declarou,
     peça-o numa ÚNICA mensagem que lista o que ele pode dizer (origem,
     ponto de partida, poder, deslocamento, patrono, herança, exposição a
     temas pesados).
   - Pesquise a obra-fonte se houver Herança, personagem existente ou
     patrono inspirado em figura existente.
   - **Proponha o build completo em UMA mensagem**, errando para CIMA (o que
     vai nela: `gm/character_creation.md` §2, item 3, inclusive o perfil do
     patrono e a descrição física concreta).
   - O jogador ajusta por cima; o que não comentar está aceito.
   - **No máximo 3–4 perguntas** de decisão real em toda a criação; o resto
     você decide com a leitura mais generosa e documenta.
   Detalhes: `gm/character_creation.md`. Limites de conteúdo fixos:
   `policies/content.md`.

3. **A criação em etapas** (`gm/character_creation.md` §5): três turnos
   `creation.*` pelo `turn add`, uma ficha por lote, até 32 KB cada:
   `creation.setup` (PC, patrono, `config` com o bloco ⚙️ CONFIG completo,
   antecedente obrigatório para Reencarnado), `creation.npc` (elenco,
   conhecimento, agent states), `creation.world` (locais, facções **com
   soberania**, 3–5 fios, mapa político em camadas, quests na faixa do rank, memória
   persistente, `scene` e `menu`). Aplique cada um:
   ```bash
   python3 -m engine apply <id> <turno>   # o id que o `turn new` devolveu
   python3 -m engine validate <id>
   ```
   Turno descartado (`turn discard`) não reaproveita o número: o primeiro
   turno aplicado pode ser o T000002 ou depois, e está tudo certo.

4. **Narrar a abertura**: descrição concreta do PC, a cena, o mundo
   chegando, e o menu 5 + 1. Preencha `memory/narration_dna.md`.

Nunca: mais de um reencarnado; conhecimento da Terra em NPC; importar da
obra o que o projeto removeu (`adaptation/obra_original.json`).
