# RETOMAR — cursor de retomada

> Escrito pelo engine ao encerrar (`session close` / `retomar`). Um cursor por mesa: este é o da campanha `dante_silverhawk`.
> Diz ao próximo agente em que MODO voltar e qual é o próximo passo. Vence a memória da conversa.

- **Modo:** JOGO
- **Campanha:** dante_silverhawk
- **Próximo passo:** T000213 aplicado: cartas da casa enviadas (chegam no dia 45, SCH0023); Bastien escrivão do feudo; no coliseu de Ars, Dante leu a arena (ninguém passa de avançado) e o primeiro duelo (oráculo: o favorito é o melhor); banca paga 2:1 no desafiante e 1:2 no favorito; Dante tem 35 pratas. Menu: 1 apostar 20 no favorito; 2 apostar 35 no favorito; 3 ler os duelos seguintes; 4 perguntar ao arauto pela bolsa da arena; 5 🚪 bulevares; 6 outra. Ao resolver a aposta: o duelo rola pelo engine (favorito 1 rank acima ou mesmo rank com vantagem) e o dinheiro muda em money.copper. Pendentes: marcos de treino vento e barreira; iniciativas fora de cena (anciao_velho, clara, leon); fio da Clara. Achados novos: ROLLS_AT_END e nobre sem renda.
- **Escrito em:** 2026-10-27 17:18 UTC

Modo JOGO → skill `rpg-resume` (`python3 -m engine recap dante_silverhawk`).
Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.
