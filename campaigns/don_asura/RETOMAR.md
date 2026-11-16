# RETOMAR — cursor de retomada

> Escrito pelo engine ao encerrar (`session close` / `retomar`). Um cursor por mesa: este é o da campanha `don_asura`.
> Diz ao próximo agente em que MODO voltar e qual é o próximo passo. Vence a memória da conversa.

- **Modo:** JOGO
- **Campanha:** don_asura
- **Próximo passo:** Sessão S0003 aberta. Servir o menu do T000179: fim da manhã do dia 12, no ar acima dos picos do vale do olival em Kikka (loc_vale_kikka). O King Dragon morreu pela Lanza del Relámpago imperial à queima-roupa (feito rank S, E000293; objetivo o1 da quest_king_dragon_sul feito). Do chifre maior sobrou a metade da base, presa ao crânio, numa encosta de neve; a outra metade se perdeu na avalanche. A prova (o2) e o pagamento de 512.000 cobres estão pendentes. A vila da boca do vale viu o segundo sol e teve as janelas quebradas (rumor). Recompensa do feito S devida (🎁): propor no rank ou marcar a data. Mana do Don: 5150/6000. A Lanza del Relámpago (Bleach, Ulquiorra) está na ficha, carregada do Relâmpago Negro do Veldora. Agenda: dia 19 de manhã vence o prazo dado à rainha (SCH0030). Ela leva à Purplebull uma cadeira vazia no conselho para quem votar no herdeiro. A Mira (Cordilheira do Dragão Vermelho) não foi acionada. Achado DEV-20261115-04: o travel ignora o deslocamento do PC; até a correção, mover o PC por op set location mais time.advance_minutes.
- **Escrito em:** 2026-11-16 00:13 UTC

Modo JOGO → skill `rpg-resume` (`python3 -m engine recap don_asura`).
Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.
Modo DESIGN → `design/README.md` e `design/MEMORIA.md`.
