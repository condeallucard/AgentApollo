# RETOMAR — cursor de retomada

> Escrito pelo engine ao encerrar (`session close` / `retomar`). Um cursor por mesa: este é o da campanha `dante_silbern`.
> Diz ao próximo agente em que MODO voltar e qual é o próximo passo. Vence a memória da conversa.

- **Modo:** JOGO
- **Campanha:** dante_silbern
- **Próximo passo:** Sessão S0004 aberta (não fechar). Cena no salão de entrada do Palácio de Prata, noite do dia 21 (21:01): as cinco cabeças entregues ao camareiro Bruno, contrato da Coroa pago (1.200.000; seiscentos ouros na tampa do cofre, ninguém pegou ainda), Hilda presente, Frida, Gerard, Pernida e Rolf com Dante. Menu em aberto do T000193: servir igual (pegar o ouro e voltar à casa da Berta; repartir o pagamento da Coroa; mostrar a cúpula nova da Blut Vene; [Antecedente: governo e corte] perguntar a Hilda o que a corte diz do arco e do Vale; outra). Feito nesta conversa: T000191 venda das carcaças e fama corrigida com o jogador (Dante 26/60 'o que curou o rei', Quincy 54/60 'os do arco'); T000192 meta das levas 103/104; T000193 Blut Vene estágio 2 (E000297+E000357) e venda repartida em quatro; T000194 meta da leva 105 (golpe contra aliado coberto: attack --target <aliado> --cupula pc_dante); T000195 gancho do Wandenreich; T000196 recompensas escolhidas pelo jogador e marcadas: SCH0020 (madrugada do dia 22, sonho na casa da Berta: Aden dá a bênção nova Guarda das Almas, S, pelo gigante e pelas wyverns) e SCH0021 (manhã do dia 22: Bruno traz a carta do Foro Silbern, poder político A, pela cura do rei). Na entrega, grave o evento com reward_of e reward e ponha na ficha (traço novo com mechanics do vocabulário ou narrative_only; o foro em world/domains ou na ficha). Mundo vivo: iniciativas vencidas de Hans, Marta, Elsa, Ilse e Otto curtidor esperam tick. Vera: escolher o povo (UNKNOWN_RACE). Pendências antigas: resposta de Marta e Hans à carta; Vale sem regente até Marta aceitar.
- **Escrito em:** 2026-11-07 21:56 UTC

Modo JOGO → skill `rpg-resume` (`python3 -m engine recap dante_silbern`).
Modo DESENVOLVIMENTO → `docs/architecture.md` e `dev/achados.md`.
Modo DESIGN → `design/README.md` e `design/MEMORIA.md`.
