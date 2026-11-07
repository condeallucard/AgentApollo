# RETOMAR — cursor de retomada

> Escrito pelo engine ao encerrar (`session close` / `retomar`). Um cursor por mesa: este é o da campanha `dante_silbern`.
> Diz ao próximo agente em que MODO voltar e qual é o próximo passo. Vence a memória da conversa.

- **Modo:** JOGO
- **Campanha:** dante_silbern
- **Próximo passo:** Sessão S0004 aberta (não fechar). Cena na Taverna do Remo Quebrado, na Ponte Velha de Ars, tarde da noite do dia 21 (~22:11): Dante na soleira, o salão calado; a anã Wanda (ferreira, em cima do barril da queda de braço que acabou de vencer) disse alto que ele é dos do céu; a elfa Lene toca a viela mais baixo junto à lareira; Aden no parapeito da ponte. Menu em aberto do T000198: servir igual (entrar e pedir vinho; pôr o braço no barril diante da anã; responder a Frida pelo Elo sobre a casa da filial; voltar à casa da balança e perguntar ao escriba pela dívida que mudou de dono; outra). Feito nesta conversa: T000197 Dante guarda os 600 ouros da Coroa (1.200.000) reservados ao Vale (fato e memória persistente; dinheiro já estava creditado); T000198 libera os quatro (Gerard e Pernida na cidade procurando quem tem fogo, G3; Rolf dorme na casa da Berta; Frida na guilda), Frida pede a Albrecht uma filial da guilda no Vale do Lichtreich: o mestre regional fica em Ars (oráculo SIM), Albrecht leva o pedido amanhã de manhã a favor (SCH0022), filial precisa de casa com balcão, mestre de filial e pedidos que paguem, responde à guilda e não à casa; Albrecht pergunta se o Vale dá a casa (resposta de Dante pendente). Otto, o curtidor, no pátio da guilda pede o couro das wyverns (iniciativa offscreen feita). Fichas novas: npc_wanda_ana (corpo do gosto SIM excepcional) e npc_lene_elfa; loc_remo_quebrado_ars. Agendados: SCH0020 (madrugada do dia 22, sonho na casa da Berta: Aden dá a bênção Guarda das Almas, S) e SCH0021 (manhã do dia 22: Bruno traz a carta do Foro Silbern, A); na entrega, evento com reward_of e reward e ficha. Fama: o rumor da cura (R0007) chega a Ars no dia 22 e abre a tirada FAME_DRAW do nome Dante (renome 26) no tick; o jogador perguntou por pretendentes. Mundo vivo: iniciativas vencidas de Hans, Marta, Elsa e Ilse esperam tick. Vera: escolher o povo (UNKNOWN_RACE). Pendências antigas: resposta de Marta e Hans à carta; Vale sem regente até Marta aceitar.
- **Escrito em:** 2026-11-07 22:46 UTC

Modo JOGO → skill `rpg-resume` (`python3 -m engine recap dante_silbern`).
Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.
Modo DESIGN → `design/README.md` e `design/MEMORIA.md`.
