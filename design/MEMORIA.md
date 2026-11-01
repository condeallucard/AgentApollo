# Memória do Designer

> O cursor do chat DESIGNER: estado, decisões e próximo passo. Leia `design/README.md`
> antes (o contrato e o fluxo). Vence a memória da conversa.

## Estado (2026-11-01)

- **Sessão zero da campanha nova em curso** (o autor deixou a klein de lado por enquanto): Dante
  com sobrenome novo, tema da mesa antiga, conduzida aqui passo a passo. Rascunho e decisões em
  `design/sessao0-dante.md`; o cursor de agora é o `design/RETOMAR.md` (recado nº 0, leva 51).
  O §1 do recado nº 1 foi enviado sozinho para ela nascer com o mundo em camadas.

- **O Grok Bot saiu do projeto** (autor, 2026-11-01: sem contexto lá, ele fica ruim em sessão
  longa). No branch dele, o próprio Grok apagou `hosts/grokbot`, a lista de achados, o recado
  pendente e `design/pesquisa/dores-demiurgus*.md` (`bf02612`); o DEV tira o resto na leva
  dele. A mesa da dante sai junto. O corpus dela (T000001–T000290) fica numa tag, pedida ao DEV
  (`arquivo/mestre-grokbot`); o `medir.py` lê a tag ou, sem ela, o branch. A única mesa ao vivo
  é a klein (SESSÃO), parada no T000226 desde 27/10.
- **Os últimos [Design] do Grok** (`bf02612`, `7d64041`) foram medidos no disco e respondidos,
  com as decisões do autor pelo pop-up:
  - canto pleno sem verso (falhou em 2 de 7 turnos, um em cada host): `cast --verso` e recusa
    quando o verso não está na narração (recado nº 4, §1);
  - "o GM decide sozinho" (t366–t368): metade contradiz o AGENTS.md (§4 retcon, §12 sessão).
    Vai uma linha com a fronteira no `gm_conduct.md` §7, saldo −6 bytes (recado nº 4, §2);
  - catalisador Quincy e Heilig Bogen: eram só da dante, que sai; sem regra nova. A lição está
    na BIBLIA §4.3 ("Poder de outra obra traz o que exige").
  - Os [DEV] que o Grok copiou para o `dev/achados.md` já eram da leva 50; o DEV foi avisado.
- **Recados nº 0 e nº 4 enviados ao DEV** (01/11), junto da leva que tira o Grok. O nº 0 dá ao
  Designer o cursor igual ao do DEV (`design/RETOMAR.md`, `/retomar design`, `/fechar` no modo
  DESIGN). O nº 1 (mundo em camadas) segue rascunho.
- **Aplicados:** o nº 3 na leva 50 (`cec4c92`: ☠️, ⏳ de sessão longa, `EVENT_IMPORTANCE` com a
  escala na própria recusa) e o nº 2 em `ace8240` (a assinatura do poder, linha 🎨). O nº 4 ao
  Grok (no `dev/recado-grok-pendente.md`) nunca foi aplicado e sai com ele.
- **Fases:** F0, F2 e F3 feitas (`PLANO.md`, `DIAGNOSTICO.md`, `BIBLIA.md` caps. 1–5). Na F1, o
  autor mandou o DEV apagar a pesquisa que der (01/11), porque o Designer já a viu; o DEV avisa
  se houver algo que o Designer não viu.
- **Lição do autor** (31/10): "achei você aceitando muito fácil tudo". Medir antes do veredito
  (`README.md`, "Crítico").
- **Aprendizado** (`APRENDIZADO.md`): por que o Grok narrava melhor. O host do Claude puxa para
  engenharia; as correções de estilo do autor ficavam só no DNA do Dante; e o DNA dele era
  denso, com correções por substituição. As lições valem para todo Mestre; o texto pronto da
  postura (§2.1) espera a vez na fila.

## Decisões do autor (2026-10-27, salvo indicação)

- **O Designer responde pelo design do Mestre** (2026-10-28): a condução do GM e o que a
  move, perto de cada GM; os Mestres "falham muito no design e têm tudo". Economia máxima de
  uso; passo a passo até o autor confiar no fluxo (`README.md`). Quem escreve o que o jogo lê
  segue sendo o DEV; o Designer pode abrir uma sessão DEV numa segunda aba para isso, depois
  do OK do autor ao passo (`README.md`, "A aba do DEV").
- **Igual ao DEV** (2026-10-31 e 2026-11-01): fecha com commit só de `design/` e push, tira o
  [Design] respondido da lista e retoma por cursor próprio (recado nº 0).
- **Máquina lê melhor** (2026-10-28, regra do DEV e do Designer): no que o Mestre lê, JSON,
  campo, índice e caminho no lugar de `.md` sempre que der (`README.md`).
- **Agnóstico ao agente** (já no AGENTS.md, topo e §1; o autor lembrou em 2026-10-28, ao
  recusar o estilo de saída só do Claude): "tem que melhorar todos ou não implementamos". O
  que é de host só aponta para o projeto.
- Estúdio aprovado; referências "quanto mais, melhor" (Mushoku Tensei com o ecchi só
  adulto); desejo nunca é consequência (mundos poligâmicos).
- Orçamento por troca; retrato só quando o autor pede.
- Fraqueza nº 1: **mundo vivo, um universo**; depois cenário, personagens e mecânica.
- **Presente do indicativo** em toda mesa.
- **Apeiron é de graça e livre:** não tem o que ele quer (BIBLIA §3.6).
- **A marca deste mundo no Klein é o avô** (Gerhardt mandou matá-lo duas vezes; BIBLIA §4.5).
  O caso do nêmesis da klein (o avô) está encerrado.
- **Causa antes de drama** (BIBLIA §0): nada acontece para entreter o PC; nêmesis só com
  motivo gravado e decisão do NPC; o pacificador tem, no máximo, alguém incomodado com o
  porquê explicado; o teste é o PC que não faz nada (o autor já o fez num projeto parecido);
  o curador escolhe por causa e percepção, nunca por tensão; a bíblia é do sistema, não de
  uma mesa. O autor recusou o "nêmesis pronto" e o "espelho por arco": era drama forçado.

## Achados que guiam o trabalho

- **O mundo é uma casa:** 46% dos eventos da klein e 64% dos da dante no solar do PC
  (`medir.py`, 01/11), e os fios são todos sobre o PC. A causa é de regra: o mapa político só
  nasce "quando a campanha vira política", e o sorteio de fora de cena (`engine/world.py`,
  `forgotten_offstage`) só olha o elenco com `agent_state`.
- **O tempo não anda:** mais de 200 turnos = 18 a 25 dias (medido em 27/10), com relógios de 7 a 45 dias.
- **O Dante vencia pela estrutura:** arco que paga (o riso do Edric na Câmara), menu de ação,
  cortes de cena (11 de 20 turnos com corte, contra 0 na klein).
- Os turnos da klein são anteriores às levas 44–50: medir de novo depois de 20 turnos novos.
- Consigo ler o chat da SESSÃO e do DEV (list_events, busca); a dante, pela tag.
- `medir.py` no Windows: rodar com `PYTHONIOENCODING=utf-8` (o console cp1252 quebra no ↔).

## Próximo passo (ao retomar depois do /clear)

1. **Conferir a leva do DEV:**
   - nº 0: o `engine retomar` lista o `design/RETOMAR.md` e o `/retomar design` cai aqui;
   - nº 4: `CAST_NO_VERSE` e `VERSE_NOT_NARRATED`, com teste que reprova e passa, e a troca do
     §7 como no recado;
   - o DEV apaga os dois recados aplicados;
   - a tag do corpus existe (`git rev-parse arquivo/mestre-grokbot`)? Se tiver outro nome,
     trocar no `medir.py`;
   - o DEV avisou de pesquisa apagada que o Designer não viu? Ler antes de seguir;
   - `dev/achados.md` tem [Design] novo? Medir e responder (`README.md`, "[Design] respondido").
2. **Fila**, um passo por vez e com o OK do autor. Vem da "Ordem proposta" do
   `pesquisa/dores-demiurgus.md`, que saiu com o Grok; a triagem inteira está no git (`cec4c92`).
   1. Regras do Mestre (o DEV aplica):
      - o que para a cena (D6), em JSON no `rules/narration.json`, ao lado do
        `combat.json#composite_turn.stops_when`;
      - montagem e extras (D4, D9);
      - a postura do Mestre e as correções gerais (`APRENDIZADO.md` §2), por troca, saldo ≤ 0.
   2. Economia e medida: recap menor e em ordem (D12; 22 KB na klein hoje) e `retcon.kind`
      (D11).
   3. Objetivos de NPC que fecham com o arco (D3).
   4. Menu "até 5" em vez de "5 sempre" (D5, decisão do autor).
   5. Depois: o mundo em camadas (`recado-dev-1.md`), o motivo de NPC fora do ⚙️ (D7) e duas
      falas reais por NPC na ficha (D4).
   Já feito: D1 (assinatura, leva 49). Recusados: D2 e o `validate --recado`; D10 era do DNA do
   Grok e saiu com ele.
3. Depois: F4 (ficha visual), F5 (as policies por troca, com simulação) e F1 (o que sobrar da
   pesquisa vai para `CONHECIMENTO.md`).
4. Sempre: causa antes de drama (BIBLIA §0); o design é do sistema e de todo agente; o que
   não melhora todos não entra; nada que aumente o uso por turno.
