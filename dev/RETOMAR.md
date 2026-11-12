# RETOMAR — cursor de retomada

> Escrito pelo engine ao encerrar (`session close` / `retomar`). Um cursor por mesa: este é o do desenvolvimento.
> Diz ao próximo agente em que MODO voltar e qual é o próximo passo. Vence a memória da conversa.

- **Modo:** DESENVOLVIMENTO
- **Campanha:** —
- **Próximo passo:** Plano Tensura concluído (levas 138–143b, no main; o Don migrado no T000050; o despertar é feito com a Voz e a fama). Mesas paradas e com tudo aplicado (don até T000050, dante até T000269, S0007 aberta); mesa parada não recebe OOC: o Dev aplica pelo fix. PRÓXIMO (pedido do autor, 12/11): a auditoria do Codex (commit e0868f5d: dev/achados.md série AM-20261111-01 a 10 e dev/playtest/auditoria_mestre_2026_11_11/: README, rubrica, preparar_piloto.py, reproduzir.py, evidencias.json, laudo_independente.md, transcript e registro). Fluxo: (1) o Claude revê TUDO o que o Codex fez, perfeccionista: cada achado é real? vale resolver? como? (o bloco 'Revisão do Dev' no topo da série é o ponto de partida, não o veredito final: medir antes de concordar, procurar solução melhor ou mais barata, discordar do autor quando for o caso); (2) decide com o autor por pop-up em português, achado a achado; (3) reescreve cada achado aprovado em dev/achados.md numa forma que o Codex aplique (ele é muito literal: escopo fechado, arquivos e funções, o teste que reprova e passa, a regra agnóstica, o que NÃO fazer, entrega numa branch sem merge nem push); (4) o Codex aplica (o autor tem mais uso lá); (5) o Claude revisa tudo o que o Codex aplicou, diz o que ficou bom e ruim, ajusta e junta com ff-only. O que for melhor o Claude resolver (AM-01 é o candidato: desenho difícil), ele diz ao autor. Ponto aberto também para decidir: grau de equipamento não tem escala (o Festival só o põe na prosa; candidato a SISTEMA_RASO do AM-06). Pendências: pente fino do Mestre e «NPC fala direto» com o autor; próximo recado do Designer nº 41.
- **Escrito em:** 2026-11-12 15:41 UTC

Modo JOGO → skill `rpg-resume` (`python3 -m engine recap <id>`).
Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.
Modo DESIGN → `design/README.md` e `design/MEMORIA.md`.
