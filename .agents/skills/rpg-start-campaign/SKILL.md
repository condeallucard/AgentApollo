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

2. **Criação passo a passo, com proposta** (autor, 2026-11-01; SM XI-2).
   - O jogador declara o conceito em uma mensagem; se não declarou, peça-o
     listando o que ele pode dizer (origem, partida, poder, deslocamento,
     patrono, herança, temas pesados).
   - Pesquise a obra-fonte se houver Herança, personagem existente ou
     patrono inspirado em figura existente.
   - **Um passo por mensagem**, cada um com a proposta pronta, errando para
     CIMA: conceito → alma, poder e patrono → berço e ficha → elenco →
     mundo e abertura (`gm/character_creation.md` §2).
   - O que o jogador disse e o cânone direto entram sem pergunta. **Toda
     escolha nova** (lore, mecânica, limite, elenco, lugar) vira pergunta,
     com a sua recomendação primeiro; você decide sozinho só a ficha que
     sai das decisões.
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
