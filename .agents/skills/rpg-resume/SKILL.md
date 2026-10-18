---
name: rpg-resume
description: Retoma uma campanha existente do RPG a partir dos arquivos, sem depender da conversa anterior. Use em "/continuar", "vamos jogar", "continuar a campanha", no início de uma conversa nova em modo JOGO, ou quando o cursor da mesa indicar modo JOGO.
---

# Retomar campanha

1. **Mesa:** `python3 -m engine retomar` lista os cursores (um por mesa):
   a campanha que o jogador disse ou o cursor único; vários e pedido
   ambíguo → pergunte qual. Cursor de DESENVOLVIMENTO → não é esta skill.
   Nenhum e pedido ambíguo → pergunte: cena ou desenvolvimento?
2. **Campanha:** a da mesa, ou liste `campaigns/` (exceto `_template`).
3. **Estado:**
   ```bash
   python3 -m engine recap <c>
   python3 -m engine validate <c>
   ```
   `validate` vermelho → corrija antes de narrar (`gm/save_and_resume.md`).
   Turno `proposed` sobrando → aplique ou descarte.
   Sem Python: leia `campaign.json`, `scene.json`, o último
   `memory/sessions/S*.md`, `memory/persistent.json` (abertos) e as fichas
   dos presentes.
4. **Sessão:** se o jogador declarou nova sessão (ou a anterior está
   fechada): `python3 -m engine session open <c>`. Chat novo ≠ sessão nova.
5. **Confirme em um bloco curto** o que foi recuperado: onde, quando,
   estado do PC, pendências, fios.
6. **Continue:**
   - menu em aberto → um parágrafo de "anteriormente" + o **mesmo** menu;
   - pergunta pendente → refaça a pergunta;
   - senão, continue a cena com o mundo chegando ao PC.

Carregue o resto sob demanda. Nunca peça ao jogador algo que está nos arquivos.
