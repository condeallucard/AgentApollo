# Achados do Grok, dante_silverhawk T000051–T000067 (2026-10-19)

Origem: `origin/mestre-grokbot` `aa3faf0` e `feaa2ab` (`dev/achados_grokbot.md`). Medido no histórico real da
`klein_caelwyn` (T000001–T000209) e da `dante_silverhawk` (T000001–T000067, `git show origin/mestre-grokbot:…`).
Decisões do autor pelo pop-up de 2026-10-19 (noite).

## 1. Bênção devida do `graca_livre` (T000060)

A regra de 2026-10-19 (`00d222e`: toda cena em que o patrono **age** traz uma pequena) não cobrava o patrono que só
aparece. O Grok reescreveu o achado com a intenção que atribuiu ao autor ("livre para dar quando quiser, mas
dando"), o que contradizia o pop-up; o autor viu os dois lados e escolheu de novo.

- **Medida:** dante, 9 bênçãos em 62 turnos, mas T50→T61 sem nenhuma (Aden presente em todas, sem agir: nada
  devido). Klein, última em T194; 15 turnos depois, presente em vários, nada devido. Excesso: nenhum (no máximo 2
  seguidas), e a pequena não vira estoque desde `63764a6`.
- **Decisão:** sai a obrigação por cena; ele dá quando quiser. **Mínimo:** passado o limiar
  (`silence_warning_turns`: 8 `presente`, 15 `ativo`; o `PATRON_STINGY` do validate), a próxima cena em que ele
  **aparece**, agindo ou só presente, traz uma, ou o `apply` recusa. **Válvula** (condição do autor): adiar UMA vez
  com motivo (`set blessing_deferred "<motivo>"`), gravado em `agent_state/<patrono>.json#blessing_deferred`; não
  zera a contagem, e a aparição seguinte recusa sem válvula. **Passageira** definida na regra (outra condição):
  dura no máximo a cena ou o dia, não vira item, carga nem bônus guardado, não acumula. Sem teto: é a definição que
  impede a volta do excesso da Klein.
- **Engine:** `engine/apply.py#_patron_owes` (aparição = o mesmo critério do `last_appearance_turn`, nome só no menu
  não conta; turno `meta.`/`creation.` fora), mensagem nova do `PATRON_STINGY` em `engine/sm_rules.py`. Ponta a
  ponta numa cópia da klein pelo montador: recusa → válvula aceita → segunda válvula recusada → bênção limpa tudo.
- **No histórico** (klein desde o T129, quando a oferta virou regra): a recusa teria parado klein T130 (nenhuma
  bênção até ali) e T183, e dante T60, justamente os buracos; na klein viva, o próximo turno com Apeiron em cena.
- **Fora:** teto e regra de variedade da proposta do Grok (o autor recusou o teto: contradiz "quando quiser").

Fontes: o mínimo garantido é o *pity timer* dos jogos de recompensa aleatória; a garantia em número fixo de
tentativas é a "hard pity", e o contador é por recompensa, para um evento alheio não zerá-lo (o adiamento também não
zera) ([PityRoll, Fab](https://www.fab.com/listings/be753267-8ca5-4578-ae92-161b61511f89);
[fórum da Blizzard sobre sorte programada](https://us.forums.blizzard.com/en/overwatch/t/programmed-luck-in-games/442820),
com o risco de o jogador só esperar o timer; [Nautilus](https://nautil.us/how-designers-engineer-luck-into-video-games-236363)).
Nos RPGs de mesa, o favor do patrono é prêmio livre do mestre, sem cadência
([Wargamer, Warlock do Daggerheart](https://www.wargamer.com/daggerheart/daggerhearts-new-warlock-class-added-a-fresh-source-of-drama-to-my-campaign);
[Frontline Gaming](https://frontlinegaming.org/2020/09/16/dms-unlock-your-warlocks/)): foi essa liberdade sem piso
que deixou a Klein sem bênção. O jogo junta as duas: livre, com piso.

## 2. `AGENCY` falso dentro de fala e de menu (T000057, T000067)

"— Você pensa como um senhor, meu terceiro." é Edric; "4. … — O que você acha que eu segurei?" é a fala do PC no
menu. A checagem varria o texto inteiro.

- **Saída:** `engine/narration.py`: os padrões rodam só na prosa do narrador, linha a linha (fala entre travessões ou
  aspas e linha de menu fora; o trecho de narração entre duas falas na mesma linha continua valendo).
- **Medida:** 5 turnos acusados nas duas mesas (klein T080, T142, T201; dante T057, T067), todos falsos; depois, 0.
- **Fica de fora:** travessão de aparte no meio da narração ("Você para — e sente…") esconde o trecho seguinte; é o
  mesmo atalho do `NO_RECAP`.

## 3. "Pai" ambíguo no menu (T000057)

Regra geral em `policies/narration.md` §6 item 4: título que serve a dois na cena ("Pai": o de sangue e o patrono)
vai pelo nome. Sem código: um detector precisaria saber quem cada título nomeia.

## 4. Convocação em cena sem registro (T000051)

O agendado já cobre: `schedule +0|+1 … --at <período> --actors <id> --agenda` vence no período, fica devido até
`--fulfills`, aparece no 📅 e o salto pedido sobre ele vira montagem (`gm/time_and_world.md` item 6). Faltava o GM
saber que compromisso dito em cena é agendado: uma linha no `rpg-turn` (decisão do autor: sem gatilho relativo novo).

## 5. Errata de menu de turno selado (T000059)

Decisão do autor: sem comando. O disco vale (AGENTS.md §4: a narrativa é saída, nunca fonte); divergência só de
texto mostrado, sem efeito no estado, não se reconstrói nem se sela de novo, e a escolha do jogador vale pelo número.

## Orçamento

Texto novo pago cortando, em `policies/narration.md`, o "não se pesca com oráculo" (o `ORACLE_FISHING` recusa desde
`00d222e`) e, em `gm/patron.md` e na skill `rpg-patron`, a regra antiga por cena (vive em `origins.json`). Regras:
178 987 de 179 000.
