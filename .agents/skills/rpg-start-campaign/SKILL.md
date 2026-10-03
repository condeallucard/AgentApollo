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
   Sem Python: copie `campaigns/_template/` para `campaigns/<id>/`, ajuste
   `campaign.json` (`id`, `title`, `player_character`, `config` e
   `active_divergences` de `universes/mushoku_tensei/adaptation/presets/mundo_pleno_v7.json`).

2. **Sessão zero numa única pergunta:** conceito, origem, ponto de partida,
   poder/deslocamento, exposição a temas pesados. Os limites fixos de
   conteúdo não são negociáveis (`policies/content.md`).

3. **Proposta de build numa única mensagem** (Criação Express, erra para
   cima, no máximo 3–4 perguntas reais). Inclua a descrição física.

4. **Primeiro turno** (`turn new … --type creation.setup`): `create` do PC
   e dos NPCs iniciais, locais, 3–5 fios, mapa político se houver
   política, quests, conhecimento inicial, agent states, memória
   persistente (motivação e arrependimento), `config` com os diais, `scene`
   e `menu`. Depois:
   ```bash
   python3 -m engine apply <id> T000001
   python3 -m engine validate <id>
   ```

5. **Narrar a abertura**: descrição concreta do PC, a cena, o mundo
   chegando, e o menu 5 + 1.

Nunca: mais de um reencarnado; conhecimento da Terra em NPC; conteúdo
criado apresentado como cânone.
