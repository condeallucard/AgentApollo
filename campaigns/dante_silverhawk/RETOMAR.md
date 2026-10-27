# RETOMAR — cursor de retomada

> Escrito pelo engine ao encerrar (`session close` / `retomar`). Um cursor por mesa: este é o da campanha `dante_silverhawk`.
> Diz ao próximo agente em que MODO voltar e qual é o próximo passo. Vence a memória da conversa.

- **Modo:** JOGO
- **Campanha:** dante_silverhawk
- **Próximo passo:** Menu do T000211 pendente (Câmara da Coroa em Ars, entardecer do dia 38; lacre verde FECHADO: feito A gravado no evento; Oswin destituído do assento de Wishiru, Eurus pagam a prata aos Silverhawk e a lã aos Goldhart, Ansgar preso no Palácio): a Coroa espera o pedido da casa na primeira hora. Opções: 1 sair da suserania dos Eurus e responder só à Coroa (feudo próprio: Vila Alva, Bosque Cinzento, Estrada do Sul); 2 Porta do Sul de Wishiru (portagem e justiça); 3 voto na Câmara, Edric conde; 4 artefato do Tesouro do Palácio à escolha do Dante; 5 saída: noite nos bulevares de Ars com Edric (pedido fica para a manhã); 6 outra. RECOMPENSA A (rewards.json, poder_politico ou artefato) entregue no turno do pedido, com state_changes na ficha/facção/political_map; prazo 7 dias / 10 turnos. Marcos de treino pendentes: vento 1 e barreira 1 (+1 atributo ou técnica nova, escolha do Daniel; inc training.<arte>.clock.pendentes −1). Iniciativas vencidas para o próximo turno: anciao_velho, clara, leon (fora de cena), ansgar/bastien/castelao/edric em cena. Depois: liberar o Dante para explorar Ars; fio Clara ainda precisa de fecho (a lã paga aos Goldhart encosta nele).
- **Escrito em:** 2026-10-27 16:40 UTC

Modo JOGO → skill `rpg-resume` (`python3 -m engine recap dante_silverhawk`).
Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.
