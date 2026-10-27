# RETOMAR — cursor de retomada

> Escrito pelo engine ao encerrar (`session close` / `retomar`). Um cursor por mesa: este é o da campanha `dante_silverhawk`.
> Diz ao próximo agente em que MODO voltar e qual é o próximo passo. Vence a memória da conversa.

- **Modo:** JOGO
- **Campanha:** dante_silverhawk
- **Próximo passo:** Menu do T000210 pendente (gabinete do castelão Oswin em Wishiru, entardecer do dia 26; Ansgar deixou escapar que não põe cera sem o castelão; Oswin ofereceu a cabeça de Ansgar e a estrada guardada como favor e perguntou ao herdeiro se não é justo; Edric deixou a resposta com Dante): 1 aceitar a cabeça de Ansgar e cobrar prata, estrada e assento na Casa de Contas; 2 coleira: guardar carta e Ansgar vivos, Eurus pagam sem a Coroa saber; 3 levar tudo à Coroa e acusar o castelão; 4 cobrar em público, nome do mercador e lã paga aos Goldhart; 5 saída: noite na taverna da Porta do Sul com Edric, resposta de manhã; 6 outra. O PRÓXIMO TURNO FECHA o lacre verde: feito do fechamento com feat_rank pela escala (castelão/região B; Coroa A), recompensa por rewards.json, status do fio para resolved; sem fio novo. Corrigir a ficha do Dante para loc_wishiru_cidade (op set entities/characters/pc_dante.json location). Depois: liberar o Dante para explorar.
- **Escrito em:** 2026-10-27 16:04 UTC

Modo JOGO → skill `rpg-resume` (`python3 -m engine recap dante_silverhawk`).
Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.
