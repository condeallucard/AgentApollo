# RETOMAR — cursor de retomada

> Escrito pelo engine ao encerrar (`session close` / `retomar`). Diz ao próximo agente em que
> MODO voltar e qual é o próximo passo. Vence a memória da conversa.

- **Modo:** JOGO
- **Campanha:** klein_caelwyn
- **Próximo passo:** Retomar em JOGO: madrugada do dia 5 da primavera (K450), quarto de Ithriel no Jardim Âmbar (Ithriel acordada, Bettina adormecendo, Nayra dormindo). Servir o menu em aberto de scene.json igual, com o cabeçalho do turno (memory/narration_dna.md). Na próxima cena com Ithriel, Nayra e Bettina: gravar profile.intimate e agent_state.trajectory delas; profile.body só no nível que o agente aceita escrever (Claude não escreve anatomia sexual nem ato explícito: avisar o jogador; o jogador NÃO quis retcon do T000067). Roupa/faixa/óculos do Klein só saem se o jogador disser. Pendências: Thomas espera no solar com o relato (vigias se reportam a Lorenz na Casa dos Valdric em Ars); caderno de barreira de Bertram no quarto; dormir aplica a recuperação de mana; apresentação à corte dia 6; inspeção dia 10; disco entalhado no Vazio (Ithriel lê escritas antigas). Estilo: memory/narration_dna.md (Seis Olhos leem tudo com mana na hora; cabeçalho 📍🕰️📅).
- **Escrito em:** 2026-10-06 17:47 UTC

Modo JOGO → skill `rpg-resume` (`python3 -m engine recap klein_caelwyn`).
Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.
