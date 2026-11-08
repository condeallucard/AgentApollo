# RETOMAR — cursor de retomada

> Escrito pelo engine ao encerrar (`session close` / `retomar`). Um cursor por mesa: este é o da campanha `dante_silbern`.
> Diz ao próximo agente em que MODO voltar e qual é o próximo passo. Vence a memória da conversa.

- **Modo:** JOGO
- **Campanha:** dante_silbern
- **Próximo passo:** Sessão S0004 aberta (não fechar). Casa da viúva Berta, rua dos Tanoeiros, Ars, fim da manhã do dia 22 da primavera de K450. Menu em aberto do T000210: servir igual (pagar os 140 ouros à vista e ir ao escriba; oferecer 116, o valor pelo aluguel; [Persuasão · CAR] preço de casa cheia; desistir e pagar adiantado até o fim da estação; outra). Berta (npc_berta_viuva, ficha nova) aceita vender a casa por 140 ouros à vista, com recibo no escriba da casa da balança (fato gravado). Feito nesta conversa (T000199–T000210): noite com Hilda no palácio (carta de mana sólida que só abre ao toque dela ou do rei: a cura foi de um cidadão de Ars; Hilda a mostrou ao pai no desjejum, Konrad devolveu e vai dizer no próximo jantar que o curador nasceu na estrada de Ars, sem nome de herdeiro; aresta da Hilda romance false, wants 'uma noite sem promessa'); Erich brindou que a cura é dívida da Coroa; Rudolf mandou perguntar na guilda o que os Quincy vendem (não tem ficha: criá-la, com retrato, na próxima vez que a narração o citar); sonho: Aden deu a Guarda das Almas (bênção nova S); Bruno entregou o Foro Silbern (fac_casa_silbern.privileges); Frida leva a Albrecht que o Lichtreich dá tudo o que a filial precisar e depois avisa Hilda no palácio da partida; Rolf no mercado com as provisões; Gerard e Pernida voltaram sem candidato (oráculo NÃO); Celine mandou bilhete e recebeu a resposta (terra; filial no Lichtreich). Próximo: fechar a casa com Berta, depois a partida para o Vale (Frida arruma tudo até o meio-dia; o arauto leva 22 dias até Freixo). Grete (npc_grete_criada) é a criada de Hilda. 12 iniciativas fora de cena esperam o próximo tick. Achado [DEV] aberto: o turno meta T000207 apagou o menu em aberto (dev/achados.md).
- **Escrito em:** 2026-11-08 03:03 UTC

Modo JOGO → skill `rpg-resume` (`python3 -m engine recap dante_silbern`).
Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.
Modo DESIGN → `design/README.md` e `design/MEMORIA.md`.
