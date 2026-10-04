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
   - **Proponha o build completo em UMA mensagem**, errando para CIMA:
     origem e início, antecedente (Reencarnado), raça e região, família,
     atributos, caminho e ranks, mana, Herança mapeada, Dádiva recomendada
     + alternativas, bênçãos, contornos com leitura generosa, **perfil do
     patrono** (nome, domínio, personalidade, motivo, 3 diais —
     `gm/patron.md`), descrição física concreta, motivação e arrependimento.
   - O jogador ajusta por cima; o que não comentar está aceito.
   - **No máximo 3–4 perguntas** de decisão real em toda a criação; o resto
     você decide com a leitura mais generosa e documenta.
   Detalhes: `gm/character_creation.md`. Limites de conteúdo fixos:
   `policies/content.md`.

3. **Primeiro turno** (`turn new … --type creation.setup`, `intent.actor:
   null`): `create` do PC e do patrono (se houver), NPCs iniciais, locais,
   facções **com soberania**, 3–5 fios, mapa político, quests (recompensa na
   faixa do rank), conhecimento, agent states, memória persistente; campo
   `config` com o bloco ⚙️ CONFIG completo (antecedente obrigatório para
   Reencarnado); `scene` e `menu`. Depois:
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
