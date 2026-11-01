# Recado do Designer ao DEV — nº 1 (2026-10-27, revisto em 2026-11-01)

> **O §1 (mapa político por camada) foi aplicado pelo DEV na leva 52** (`dev/achados_feitos.md`):
> `scale` fixo, ficha de poder (`face`, `wound`, `clock`), `WORLD_LAYERS`. Os §2–§5 seguem rascunho
> até o autor liberar.
>
> Do chat DESIGNER para o chat DEV; os cinco pedidos foram aprovados pelo autor. Os números se reproduzem com
> `PYTHONIOENCODING=utf-8 python3 design/medir.py` (klein no disco; a dante, mesa do Grok que
> saiu em 2026-11-01, pela tag `arquivo/mestre-grokbot`). O porquê de cada pedido está em
> `design/DIAGNOSTICO.md` §1 e `design/BIBLIA.md` cap. 1. Quando a leva estiver feita, o DEV
> apaga este arquivo e registra o que fez em `dev/achados_feitos.md`.
>
> **Revisto contra o AGENTS.md (2026-10-28):** tudo é motor e regra, então vale para
> qualquer agente; a medida é nas duas mesas (klein e dante), de hosts diferentes. Usa o
> campo `scale` que o mapa já tem (SM §30) em vez de um campo novo. Respeita a §9 (o World
> não move poder fora do mapa), a §11 (tick por turnos de cena) e a §13.8 (antagonista
> político só do mapa). O estúdio e a divisão estão em `design/README.md` (recado nº 0).

## 2. O sorteio do "Mundo fora de cena" inclui os poderes

- **Problema:** `engine/world.py:183` (`forgotten_offstage`) escolhe só NPCs com
  `agent_state` e motivo próprio (`has_own_reason`), ou seja, o elenco que já entrou na
  órbita do PC. Poder de camada alta nunca é sorteado.
- **Pedido:** quando o gatilho `rules/social.json#npc_initiative.offstage_after_turns` (8)
  disparar, os candidatos incluem os poderes das camadas acima da casa, pelo rosto ou pelo
  próprio poder, alternando a camada (não sempre a casa). O poder sorteado avança **a agenda
  dele**, longe do PC; nunca vem em direção ao PC sem motivo gravado (`design/BIBLIA.md` §0,
  causa antes de drama: o teste do PC que não faz nada tem que passar).
- **Teste:** com um poder de `reino` no mapa e o gatilho cheio, a linha nomeia o poder; sem
  ele, continua como hoje.

## 3. Relógio de camada alta também por cena

- **Problema:** as mesas andam a uns 10 turnos por dia de jogo (klein: 18 dias com evento;
  dante: 25, com mais de 200 turnos cada). Os relógios dos fios têm cadência de 15 a 45 dias
  na klein e de 7 a 20 no dante: um relógio de 45 dias anda uma vez a cada uns 450 turnos.
- **Pedido** (o Designer prefere as duas coisas; o DEV mede e escolhe o número):
  - o relógio de poder de `reino` e `mundo` avança também a cada N turnos de cena (o mesmo
    tick por turnos de cena da AGENTS.md §11);
  - quando um arco fecha (leva 44: fechar arco é feito), o apply sugere no menu um salto de
    tempo de capítulo como uma das saídas 🚪. A opção sai do estado (o arco fechado), não é
    gancho novo (correção do autor no Grok, t284; AGENTS.md §8: entre inventar e pular
    tempo, pule).
- **Teste:** um relógio de camada `mundo` anda depois de N turnos de cena sem virar o dia.

## 4. Aviso de órbita

- **Problema:** os 13 fios das duas mesas são todos sobre o PC. O `gm_conduct.md` §4 pede
  "3–5 fios de naturezas diferentes", e virou "assuntos diferentes do PC".
- **Pedido:** fio com `scale` (os mesmos valores do poder) e um aviso quando nenhum fio
  ativo está acima de `feudo`, ou quando passam 20 turnos de cena sem evento de facção. Nome
  sugerido: `WORLD_ORBIT`. O aviso pede semear pelo cânone e com causa, nunca um fio que venha
  atrás do PC (`design/BIBLIA.md` §0).
- **Teste:** reprova uma campanha com todos os fios em `feudo`; passa com um fio de `reino`.

## 5. Porta declarada

- **Problema:** de fora de cena, chega à página o que é da órbita (34 de 60 eventos sem o PC
  na klein, 53 de 74 no dante), mas nada diz por onde chegou nem quantas portas uma cena abriu.
- **Pedido:** o evento de fora de cena que chega à página leva `via`: `carta`, `boato`,
  `visitante`, `objeto`, `lugar`, `preço` ou `cicatriz`. Um aviso quando uma cena abre mais
  de uma porta (regra do curador: uma por cena; o resto vira rumor).
  - **Exemplo real:** o disco de Milis no peito do guarda (klein T000211) é `objeto`.
- **Teste:** um turno com duas `via` na mesma cena avisa; com uma, passa.

## 6. A parte do Designer (para não duplicar)

- Os textos de `agents/world.md` e `gm_conduct.md` §3–§4 (ficha de poder, fio do mundo,
  curador, uma porta por cena) o Designer entrega prontos, por troca, num recado da F5,
  depois que o motor existir; quem aplica é o DEV. Nestes pedidos, o DEV escreve só o
  mínimo de regra que o código e o teste pedem.
- Simulação jogada numa cópia antes de entregar, como de costume, **nas duas mesas** (uma
  cópia da klein e uma do dante); o Designer quer ver os transcripts e medir com
  `design/medir.py`, antes e depois. O que muda nas campanhas vai por OOC à mesa de cada
  uma (SESSÃO e Demiurgus); o DEV não mexe em `campaigns/`.
