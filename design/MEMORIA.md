# Memória do Designer

> O cursor do chat DESIGNER: estado, decisões e próximo passo. Leia `design/README.md`
> antes (o contrato e o fluxo). Vence a memória da conversa.

## Estado (2026-11-08)

- **08/11, noite (2):** o [Design] da dante/T000228 (servidão em Freixo depois do perdão do tratado; retcon T000229,
  refeito no T000230) foi medido e decidido com o autor. Virou a **Parte B do recado nº 37**, ainda não enviado. Achados
  da medida:
  - o tratado estava na ficha do domínio, e o `consulted` do T000228 está vazio; o SCH0018 e o F0083 ligavam a soltura ao
    arauto do dia 43;
  - o `theme_holders` não filtra `retracted`: F0105 e F0106 são hoje os dois primeiros portadores em Freixo;
  - a lei de domínio só cobre a capital.
  Decidido: o Lichtreich nunca foi escravista (lei do domínio, por OOC); onde a lei do lugar faz do tema um crime (Milis
  pelo `laws.json`, confirmado pelo autor, ou lei da mesa), a cena não conta para o 🌑 desse tema, como regra geral, e o
  resto do Mundo Pleno segue ali (autor: "apenas não somos escravistas"; bordel, desejo pago, empregada(o) contratada
  também para o desejo, violência, tragédia); a 📎 da
  primeira cena no domínio. **Lição:** eu recomendei devolver o contador no retcon sem medir o efeito na mesa (traria o
  🌑 já na primeira cena em Freixo). O autor recusou: "tomar decisões que mexe na campanha assim, sem conversar comigo é
  complicado". Recomendação que muda a mesa diz que muda, com o efeito medido.
- **08/11, noite:** os dois [Design] da dante de 08/11 (a linha 🤝 do T000225 e o menu do T000222, que pôs no Dante a
  decisão da ombreira do Gerard) foram medidos e decididos com o autor; viraram o **recado nº 37**, em rascunho em
  `design/recado-dev.md`. Os dois [DEV] irmãos já saíram na leva 117 (`61080326`: `BOND_STALE` a cada 4 cenas, o
  nível no 🫂 e o `TRAJECTORY_DUE`). Achados da medida:
  - a regra da linha já existia (`narration.md` §6.3), e nada a conferia: a klein teve 6 subidas no turno e 0 linhas;
    o 💧 falta em 10 de 28 turnos com cast;
  - as outras subidas das duas mesas estão em turnos `meta.session`, sem prosa, e o jogador nunca as viu;
  - no menu, 1 opção errada em 102 de aceitar/deixar/mandar (341 menus); a causa foi o Udo perguntar ao chefe e o
    turno parar sem o Gerard decidir.
- **08/11, tarde:** o recado nº 36 foi aplicado na leva 116 e conferido (ver o Próximo passo). O [Design] da dante/T000218 (sem aréolas nem mamilos nas fichas) foi medido e decidido com o
  autor, que escolheu as três recomendações: `profile.body` com o slot do peito; a NPC do `attracted_to` nasce com ele;
  e a flag `exposicao`. Isso virou o **recado nº 36** (rascunho em `design/recado-dev.md`). Achados da medida:
  - o Mestre gravou o corpo da Frida no `build`, o campo errado;
  - a `narration.md` §5 manda o corpo sob a roupa para o `appearance`;
  - o turno da blusa molhada não tinha flag, e por isso a trava de idade não rodou.
- **08/11:** o recado nº 35 (a NPC que quer o PC e a que não o suporta) foi aplicado na leva 114 (`2e2e252f`, ajuste
  `aac8a4eb`) e conferido. O pedido veio do DEV DO MESTRE, com a queixa do autor. Foi feito por uma aba DEV do
  Designer, em worktree, já arquivada. A medida e o sandbox ficam em `design/pesquisa/interesse-npc.md`. O item 1
  da fila foi medido sem ganho e arquivado. A troca do AGENTS.md §2 foi **recusada pelo autor** ("não rola") e sai da
  fila. O desejo do Klein (`profile.desire`) fica para depois (autor).
- **07/11:** o OOC dos nº 33 e 34 entrou na dante (T000192): o Dante tem o outfit do Yhwach, e 13 de 39 fichas têm
  outfit; os menus do T000191 ao T000211 têm 3 ou 4 opções. Nenhum cast de herança depois do T000189.
- **07/11:** os dois [Design] da dante de 07/11 foram medidos e decididos com o autor. O "marco de arco" vai "sem Herança".
  O retrato fica como proposto ("tem que narrar como está: peso, roupa cedendo, como se move"). Os dois viram o
  **recado nº 31**, aplicado na leva 98 e conferido; o nº 32 (Grimório, Pernida e Sankt Altar) foi enviado ao DEV.
- **06/11, noite:** o recado nº 30 foi aplicado na leva 95 e conferido.
- **06/11, fim do dia:** a leva 94 (recado nº 29) foi conferida, com 752 testes OK rodados pelo Designer, o diff igual ao recado e o validate da dante sem `POINTER_BROKEN`. O [Design] T000169 da dante (menu repartido e dias lentos) foi medido e respondido com o autor: vai no recado nº 30, ainda não enviado.
- **06/11:** recados nº 24 (dinheiro de NPC) e nº 25 (casas e aluguel) aplicados na leva 90 e conferidos; o nº 23 foi aplicado e conferido. Antes: os três [Design] abertos foram respondidos com o autor (recado nº 23). O DEV já estava aplicando o T000150
  quando o Designer chegou, e o veredito foi por mensagem. O eco (Konrad), a recompensa A do mundo e a fama do nº 22 ainda
  não foram medidos na dante.

- **A dante voltou para cá** (autor, 05/11): a sessão de jogo roda neste host; o Codex saiu. O Dev pode mexer na campanha pelo recado nº 22.

- **Campanha nova "O Império Invisível"** (`dante_silbern`): a sessão zero foi decidida aqui com
  o autor, passo a passo, gravada num chat de jogo próprio (T000001–T000003, `f0f05a2`) e
  conferida pelo Designer contra o rascunho, que agora mora só em
  `campaigns/dante_silbern/gm/criacao/sessao0.md`. A abertura está narrada, com o menu em aberto.
  O chat de jogo da sessão zero foi arquivado; o Mestre da mesa passa a ser o Codex CLI (autor,
  01/11). A klein fica de lado por enquanto.
- **A mesa da dante saiu do projeto** (autor, 2026-11-01). O corpus dela (T000001–T000290)
  fica na tag `arquivo/mestre-grokbot`, que o `medir.py` lê. A regra nova do autor: nenhuma
  correção mora em perfil de host, e nenhum texto cita host como origem; `design/` foi limpo
  disso (o APRENDIZADO agora fala de mesas).
- **Aplicados pelo DEV:** nº 2 (`ace8240`, a assinatura do poder), nº 3 (leva 50: ☠️, ⏳ de
  sessão longa, `EVENT_IMPORTANCE`), nº 0 (leva 51: o modo DESIGN e o cursor
  `design/RETOMAR.md`), nº 4 (leva 51: `cast --verso` e a linha do que é do GM no
  `gm_conduct.md` §7), §1 do nº 1 (leva 52: o mapa político por camada, `WORLD_LAYERS`) e nº 5
  (leva 52: o patrono de graça livre não paga pelo milagre). Os §2–§5 do nº 1 seguem rascunho.
- **Os últimos [Design] da mesa da dante** foram medidos e respondidos (canto sem verso, o que é
  do GM, catalisador Quincy, Heilig Bogen); a lição do catalisador está na BIBLIA §4.3.
- **Fases:** F0, F2 e F3 feitas (`BIBLIA.md` caps. 1–5; o plano e o diagnóstico saíram da árvore em 05/11: `git show 486a7876:design/PLANO.md` e `…:design/DIAGNOSTICO.md`). A F1
  parte do git: o DEV tirou `docs/research/` da árvore na leva 51 (leitura: `git show
  cec4c92:docs/research/<arquivo>`). Ainda não lido pelo Designer: `caminho_do_gm.md` (28/10,
  leva 48: 14 de 17 casos de "a regra existia" eram de caminho; virou o `engine rules`).
- **Lições do autor:** "achei você aceitando muito fácil tudo" (31/10: medir antes do
  veredito); e na sessão zero (01/11): nada inventado, toda escolha nova vira pergunta, sempre
  com a recomendação do Designer; a campanha é overpower ao máximo.
- **Aprendizado** (`APRENDIZADO.md`): por que a mesa da dante narrava melhor (o host da klein
  puxa para engenharia; as correções de estilo ficavam só no DNA da dante; o DNA dela era
  denso, com correções por substituição). O texto pronto da postura (§2.1) espera na fila.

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
  recusar um estilo de saída só de um host): "tem que melhorar todos ou não implementamos". O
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

> Os recados nº 0–19 estão aplicados e conferidos; o registro de cada um fica no git (`git log -- design/`)
> e no `dev/achados_feitos.md`. Desde 05/11 há **um só** arquivo de recado, `design/recado-dev.md` (autor).

00000000000000000. **Recado nº 37 (08/11): em rascunho, ainda não enviado.** Parte A: a linha de consequência conferida
   (🤝 e 💧) e a decisão do NPC fora do menu. Parte B (servidão de Freixo, T000228): B1 retratado não carrega tema; B2 o
   tema que a lei do lugar proíbe não conta; B3 a lei de domínio no domínio inteiro; B4 a 📎 da primeira cena no domínio;
   B5 o `tail` do 🌑; B6 o OOC da lei do Lichtreich. Decisões do autor na Parte A (pop-up):
   - uma conferência só no apply para o 🤝 (o `inc` no `bond`) e o 💧 do cast, com a linha pronta na mensagem; o
     "fica" não pede linha;
   - as 🤝 da revisão do /salvar aparecem no fechamento (troca E na `rpg-end-session`);
   - o menu fica só com a regra de texto (troca M), sem aviso do engine.

   As trocas da `narration.md` têm saldo −20, cortando ponteiros mortos: os caminhos do NARUTO RPG, o `88334ff` e o
   `narrator.md`.
   **Falta:**
   - o autor dar o clear no chat DEV, e então liberar o envio (autor, 08/11: "me avise que antes eu vou dar clear
     nele");
   - conferir a leva: o diff, os testes que o recado pede, e se a dante sai com 🤝 em toda subida do `BOND_STALE`;
     na Parte B, `law_status` do Vale = crime depois do OOC, o contador parado nas cenas do Vale e nenhum F0104–F0106
     no 🌑.

   **Lição:** a regra escrita sem conferência falha em cerca de 1 de 3 turnos, até na linha mais simples. Antes de
   escrever regra nova, procure a que já existe e o ponto de uso que falta.
0000000000000000. **Recado nº 36 (08/11): aplicado na leva 116 (`9eaea9a9`, cursor `bc130413`) e conferido.** O diff bate
   com o recado:
   - o slot `sob_a_roupa` e o `body_says` (`aréol`, `mamil`);
   - o `BODY_MISSING`: recusa na criação e aviso na ficha antiga; sem `profile.desire` no PC, nada;
   - a flag `exposicao`: trava de idade, `BODY_UNDESCRIBED` de quem se expõe e só o piso de 3 palavras;
   - o `EXPOSURE_UNFLAGGED`, com a lista estreita em `scene_altitude.exposure_words`;
   - as trocas N, S1 e S2 como escritas, e o J com −14 bytes.

   Ajuste do DEV, aceito: quem está em `exposed` passa pela trava de idade mesmo sem ser alvo (o T000218 tinha
   `targets []`). Testes rodados pelo Designer no `main`: narration 44, fidelity 55, npc_interest 10, relationships 12 e
   project 25, todos OK. O validate da dante dá 0 `BODY_MISSING`: a Frida, a única em cena no filtro, já ganhou o
   `body` no T000219. A aba fez replay e simulação (`dev/playtest/leva116/`) antes de a correção de escopo chegar.
   **Falta:**
   - conferir se o SESSÃO aplicou o OOC da leva 116. O Designer o mandou em 08/11, a pedido do autor: tirar as aréolas
     do `build` da Frida e pôr as da Hilda. A aba DEV foi arquivada;
   - medir nos próximos turnos da dante quantas adultas ganham o `body` completo, e se a `exposicao` aparece sem
     catálogo.

   **Lição:** antes de culpar a falta de regra, procure o campo que já existe; o que faltava era o slot e o ponto de uso.
   **Lição (autor):** o Designer não acrescenta replay nem simulação ao fluxo normal do Dev (custo de uso).
000000000000000. **Recado nº 35 (08/11): fechado.** Decisões do autor:
   - rolam as NPCs novas e as antigas com vínculo 0–1 e nada gravado sobre o PC;
   - rola só NPC de um sexo do `attracted_to` do PC;
   - a chance vem do CAR pelas faixas do oráculo, na leitura 2 (só o SIM excepcional age; SIM nota; a aversão só da
     `stance`).

   O autor pediu o teste com CAR 10–26, não só no Dante: "se fizer na régua do meu personagem com o máximo de carisma,
   é óbvio que vira harém". A leitura do DEV dava harém em toda faixa (CAR 10: 66% das tavernas).
   **Crítica do DEV aceita:**
   - o ponto de uso é a `trajectory.procura`/`evita`;
   - CAR < 8 = quase_impossivel;
   - o `linked_npcs` excluía o PC, e o `dramatica` com ele nunca existiu;
   - a klein não rola (sem `profile.desire`).

   **Ajuste pedido pelo Designer:** a `stance_vs_pc` não tinha fim; agora expira em 30 dias e cai com a linha ou com
   o `admira`. Testes OK (`test_npc_interest` 10). Os transcripts de `dev/playtest/leva114/` foram lidos: a taverneira
   que quer o Dante cobra menos e não o olha com o salão vendo; a elfa que teme a magia recua e vigia a mão dele.
   **Falta:**
   - o autor colar o OOC da dante (`dev/ooc-pendente.md`, leva 114). O T000213 já gravou a stance da Berta e da Pernida;
   - medir nos próximos turnos da dante: a linha 💞 sai? a que "quer" ganha `trajectory.procura` e vai atrás dele? o
     `--stance` aparece?;
   - o OOC da klein espera o desejo do Klein.

   **Lição:** régua de sandbox se mede em toda a faixa do atributo, não no PC do teste.
   **Aberto do relatório antigo:** o recap cresceu (klein 23,8 KB, dante 17,5 KB) e não há `retcon.kind` (D11, D12).

00000000000000. **Recado nº 34 (em rascunho, 07/11):** o Sankt Bogen do T000189 da dante e o que a Silverhawk deu.
   O autor apontou o nome não dito, o coro só para o Dante, a pesquisa dos clipes não usada e a roupa dos Quincy (a estrela de
   prata). **Medido:**
   - o jogador escreveu "SANKT BOGEN", e o verso do `cast` saiu sem o nome; ele ficou só no 💧;
   - a regra da Voz do Canto existia, e nada a confere;
   - o coro privado veio da minha regra do nº 28, que generalizou a Cura (erro do Designer);
   - `gm/quincy_assinaturas.json` está fora do `gm/index.json`, e o esquema da assinatura perdeu o `gesto` ("grita o
     nome");
   - a Silbern nunca registrou o uniforme (T000065), e o Dante ainda veste "filho de taverneiro" na ficha.

   **Decidido:** "Poder grande: todos ouvem" (o critério é a `assinatura.som` com sino, coro ou badalada); os três itens
   "Sim, escreva"; a roupa entra pelo OOC, com o `outfit` do nº 33.
   **Roupa corrigida pelo cânone (07/11):** o autor viu que "a maioria não usa a estrela" e que o Grokbot descreveu o Yhwach.
   Lido no Bleach Wiki (pelo navegador; o fetch dava 402):
   - o uniforme comum tem a cruz só nos botões e no quepe;
   - o manto com capuz e a cruz nas costas é dos Sternritter;
   - o Yhwach tem a cruz no meio do casaco e o manto preto-bordô, sem broche.

   Decidido: o manto "Só com posto", o Dante "Assim, pelo Yhwach", Gerard e Pernida com o visual do anime. **Liberado e
   enviado ao DEV [759f47].** **Crítica do DEV aceita (07/11):**
   - o critério virou o canto `nome` (×1,10 sem o nome na boca) ou o gesto com "nome";
   - a medida real é 3 de 4 usos, e não 3 de 8;
   - `--power` obrigatório só na `heranca`;
   - o DNA da dante troca o "só Dante ouve";
   - a área grande vira rumor e fama.

   Acordo no topo do recado. **Aplicado na leva 103 (`23a7fa95`, `2754d5a6`) e conferido (07/11):**
   - o diff das regras bate com o recado e com o acordo (`magic.json#speaking`, `soundtrack`, `heritage.sound`, `signature` com
     `gesto` opcional);
   - na simulação, o `HERITAGE_AMBIGUOUS` sai sem `--power`, e a 🎨 mostra o gesto;
   - o `POWER_NAME_UNSAID` recusa o Sankt Bogen e o Qual Kreis sem o nome, e passa com "— Sankt Bogen!", com 6 testemunhas;
   - a Cura fica com o coro privado, e o Schatten passa;
   - o `test_heritage` passa (rodado pelo Designer).

   Replay: 2 recusas na dante (T000186, T000189), 0 na klein. **Erro meu:** o T000191 tem "— Solidificação." no disco, e eu
   o tinha dado como falta. O OOC (7 itens) está em `dev/ooc-pendente.md`, para o autor colar. **Atenção:** a dante joga
   ao vivo, e o próximo cast na herança já pede `--power`. **Nº 34 fechado.** **Lição:** contei texto livre (o input do jogador) quando o
   engine já tinha o dado estruturado (o canto `nome`).
   **Lição:** resumo de obra feito por outro Mestre também se confere no cânone antes de virar regra; o "broche" era invenção
   em cima do Yhwach.
   **Teste da imagem da Frida (nº 33), do autor (07/11): passou.** A imagem acertou:
   - a idade (fim dos 20);
   - a silhueta forte;
   - a túnica branca com o cinto sob o peito, a calça branca e as botas altas;
   - as facas e as sardas;
   - o peito, que a prosa não nomeou.

   Ela pôs as facas na coxa porque a prosa diz "batem na coxa". O talho da orelha não aparece (falha da ferramenta).
0000000000000. **Recado nº 33 (em rascunho, na conversa com o autor; 07/11):** três itens novos no `narration.json#portrait`:
   - idade aparente;
   - silhueta concreta: músculo e gordura, e a cintura comparada a ombros e quadris, sem metáfora como única forma;
   - a roupa inteira, com o comprimento e o calçado.

   Origem: o teste da IA de imagem com o retrato da Frida da leva 98. Acertou cabelo, orelhas, pele, sobrancelhas, sardas,
   o peito repuxando a camisa, o casaco aberto e as facas. Errou a idade (saiu com uns 45; a descrição não a diz) e o tipo
   de corpo (saiu pesada em vez de musculosa e seca: "coxas de estrada" é metáfora). Inventou o casaco longo e as botas.
   A orelha assimétrica e as sardas carimbadas são falha da ferramenta. O autor testa primeiro no ChatGPT a descrição
   ajustada (26 anos, pelo `birth` 423); depois o nº 33 se escreve.
   **Condição do autor (07/11):** "tem que sair bom e legível para humano no turno; não adianta virar mecânico, como a trilha
   ('cordas e metálicos')". O nº 33 separa duas coisas:
   - a lista é da ficha e do prompt, e não da prosa;
   - a prosa mostra pelo olhar do PC, preso ao gesto, um ou dois traços por frase, e nunca em sequência de catálogo ("A pele
     é… O rosto é… As orelhas…").

   O teste certo é colar o parágrafo do turno, como está, na IA de imagem. **Autocrítica:** a Frida ajustada que mandei tinha
   a segunda metade em catálogo, e o autor tem razão.
   **Teste no ChatGPT (07/11):** as duas imagens (prompt em lista, em inglês; prosa natural) acertaram a idade (25 a 30), a
   silhueta seca (até forte demais, de academia: pedir "forte de trabalho"), a jaqueta curta, as facas e as botas. A prosa deu
   ainda a cena da escada. As duas erraram a orelha com o talho (falha da ferramenta).
   **Achado novo:** a Frida veste o branco dos Quincy desde o T000176 (T000181: "a túnica branca"), e a ficha ainda diz o casaco
   de couro. Medido: 0 fichas da dante com `profile.outfit`; 19 têm a roupa misturada no appearance ou no build.
   **O autor disse "Sim, escreva" ao rascunho do nº 33** (07/11). O conteúdo combinado, para escrever em `design/recado-dev.md`
   no lugar do nº 32, que já foi conferido:
   1. `narration.json#portrait.slots` ganha:
      - `idade`: aparente, em número ou faixa, pelo `birth` quando houver;
      - `silhueta`: músculo e gordura, e a cintura comparada a ombros e quadris; "forte de trabalho" não é "de academia";
        metáfora só ao lado da forma;
      - `roupa`: o que veste agora, peça, material, comprimento e calçado, em `profile.outfit`.
   2. `profile.outfit` separado do corpo: atualizado no turno em que a roupa muda (o uniforme Quincy da Frida); aviso
      `OUTFIT_MISSING` como o `BUILD_MISSING` (o DEV mede antes); a migração das 19 fichas é gradual, pelo aviso.
   3. Chave `prose` no portrait: a lista é da ficha e do prompt; a prosa mostra pelo olhar do PC, preso ao gesto, um ou dois
      traços por frase; corpo inteiro só quando a cena para nele; nunca "o X é…, o Y é…".
   4. O `test` passa a ser: o parágrafo do turno, colado como está numa IA de imagem, gera a pessoa.
   5. Troca na `narration.md` §5 (Ofício) com saldo ≤ 0: "preso ao gesto, nunca em lista" e "metáfora só junto da forma".
   6. OOC da dante: o `outfit` da Frida (o branco dos Quincy, pelo que o T000176 e o T000181 narraram; o sobretudo, só se o
      jogador ou a cena disserem).
   7. Simulação: a Frida de branco, narrada pela regra; o autor passa o parágrafo na IA.

   Mostrar o rascunho ao autor antes de enviar.
   **Rascunho escrito em `design/recado-dev.md` (07/11)**, no lugar do nº 32. Medido de novo: na dante, 22 de 34 fichas
   têm a roupa no `appearance` ou no `build`, 0 têm `outfit` e 0 adultos têm marcas (o OOC das levas 97–98 ainda não
   entrou); a Frida nunca teve idade narrada. A troca da `narration.md` §5 tem saldo 0 (179 → 179), e o que sai já está
   no `grade_to_form` e no `reappearance`. **Duas mudanças do Designer sobre o combinado, para o autor decidir:**
   - a silhueta entra no slot `corpo` (o `profile.build`), e não num slot separado;
   - o NPC novo sem `outfit` é recusado no `create` (como o `PORTRAIT_MARKS`); a ficha antiga só recebe aviso.

   **Liberado pelo autor com as duas mudanças** (07/11: "Pode liberar, talvez o Dev dê uma crítica, vocês podem
   conversar… Mande pra ele") e **enviado ao DEV [759f47]**, com convite à crítica antes de aplicar. **Crítica do DEV
   respondida (07/11):** aceitos A (`apparent_age` só para raça longeva; a conta pelo lifespan contradizia a Ithriel), B
   (a linha do NPC mostra "veste:" e a idade aparente; o Designer ajustou para sair também na troca de local, porque os
   companheiros não "entram"; medido: 13 trocas em 58 turnos, ~70 bytes por turno) e C ("a roupa vem só do outfit").
   Nada diverge para o autor. O acordo está no topo do recado. **Aplicado na leva 101 (`29403847`) e conferido (07/11):**
   - o diff bate com o recado e com o acordo;
   - o `test_narration` deu 40 OK (rodado pelo Designer);
   - no transcript `dev/playtest/leva101/`: a Elna é recusada sem outfit e avisa sem apparent_age; a Frida tem a ficha limpa e o parágrafo
     é legível.

   Aceitos: quem passou do tempo de vida da raça também pede `apparent_age` (Gerard e Pernida com 1000000 anos); o recap
   sem o "veste:".
   **Ajuste pedido ao DEV:** na troca de local saía o bloco inteiro dos presentes (3.118 bytes, só 296 eram o "veste:"),
   uns 700 bytes por turno contra os 70 do acordo. Pedido: quem não é novo sai só com o nome e o "veste:". A Vera
   (`race_povos_demonio`, fora do races.json) foi perguntada ao DEV.
   **Ajuste feito (`2359b8ff`) e conferido:** quem só muda de lugar sai com o nome, a idade e o "veste:"; a volta à guilda
   caiu de 3.065 para 1.594 bytes (~120 bytes por NPC presente na troca); `test_narration` OK. A Vera já avisa
   `UNKNOWN_RACE`, e o OOC pede o povo dela. **Nº 33 fechado.**
   **Falta:**
   - o autor passar na IA de imagem o parágrafo da Frida do transcript (o peito não é nomeado: ver se o grau passa);
   - o [DEV] do `scene.present`: **decidido pelo autor** (07/11, "Avisar só nos casos mais claros. Concordo com o Dev")
     e passado ao DEV: o aviso pega só ator e decisão fora do present, sem a testemunha, e se mede de novo antes de entrar
     (a Frida do T000176–T000180 e o Konrad saem; o Elo do T000181 não dispara). **Aplicado na leva 102 (`0f0cf4d7`) e
     conferido (07/11).**
     - **Divergência do DEV, aceita pela medida:** o critério passou do papel para o lugar. Conta quem é ator ou testemunha de um
       evento do lugar da cena e está fora do present; a decisão não conta. Os motivos: a Frida do T000177–T000180 era só
       testemunha, e a decisão, que não tem lugar, disparava o Elo.
     - O DEV estendeu o `EVENT_OUTSIDE_SCENE`, que já existia, aos turnos de vários eventos.
     - Replay: dante 9 de 144 turnos de cena; klein 24 de 161.
     - Conferi três da klein na prosa (T000174, T000014, T000036): todas as pessoas estão em corpo.
     - Os testes `test_narration` e `test_turn_builder` passam (rodados pelo Designer).
     - O critério que eu pus foi atendido.
     **Lição:** o lugar separa o corpo da citação melhor que o papel; decisão sem lugar não serve de sinal. **Lição:** meu ponto de uso parava no gravar; o DEV viu que
   ninguém lia na hora de narrar.
000000000000. **Recado nº 32** (o Grimório da Alma e a regeneração da Pernida): medido e decidido pelo autor (07/11, pop-up):
   - Grimório "pelo catálogo", mais "o Vislumbre memoriza, e magias de controle, depois de entendidas (o Preto do Ichibei),
     deixam de afetar";
   - Pernida "igual ao Milagre" (`revives_at_zero`), cópias que "duram a luta", e "só o Auswählen" a mata.

   Escrito em `design/recado-dev.md`. O autor confirmou o Sankt Altar (07/11: "Ele rouba o poder, que o Ichibei fica de cabelo
   branco, porque perdeu o 'Preto'"), que entrou como Passo 6 com `steals_power`; a causa medida foi a leitura da gravação da
   sessão zero ("a Usurpação saiu"). **Liberado e enviado ao DEV** (07/11). Medido: o Grimório está `narrative_only` e nunca foi usado
   em 183 turnos; nenhum NPC da dante tem técnica nomeada na ficha (o Rolf é Rei do Deus do Norte e não tem nenhuma); a
   Pernida nunca levou dano. **Aplicado na leva 100 (`1738531d`) e conferido (07/11):**
   - o diff das regras bate com o recado;
   - rodei `test_grimoire` (8), `test_outside_powers` (16), `test_heritage` e `test_combat`: tudo OK;
   - o transcript `dev/playtest/leva100/` mostra as quatro partes: o Roubo de Ritmo do Rolf entra no grimório e sai pelo
     marco; a Corrente de Selo pega na primeira vez e escorrega na segunda; a Pernida vai de 300 a 0 a 300, e a cópia nasce
     do dedo, luta e se desfaz; o Sankt Altar recusa só tirar (`STEAL_HALF`), depois toma o dom, e o cabelo do selador fica
     branco.

   Aceitos o "como" do DEV e os achados dele:
   - `copia` e `sankt_altar` nas origens de técnica: a cópia do nº 27 era recusada sem ninguém ver;
   - `SCHOOL_NO_TECHNIQUES`: 7 de 9 NPCs com escola não têm técnica;
   - o 📖 dispara em 4 de 182 turnos na dante.

   O OOC está em `dev/ooc-pendente.md`, para o autor.
   **Leva 98 (nº 31) conferida (07/11):**
   - o diff das regras e das três trocas bate com o recado;
   - 84 testes OK nos três arquivos tocados (narração, recompensa, herança);
   - o `engine rules "marco de arco"` acha a situação;
   - o transcript `dev/playtest/leva98/` tem a linha 🏛️ do E000357, o PORTRAIT_MARKS da Frida, o build dela em forma e o
     🎁 com a via do Aden.

   O retrato da Frida está bom: o peso, a roupa que cede, o movimento, a pele, o rosto e duas marcas. Ele vai ao autor para
   o teste da IA de imagem. As 4 divergências do DEV foram aceitas; a principal é minha: o recado dizia `memory.amend`, e o
   certo é `event_amend` num `meta.retcon`. O OOC está em `dev/ooc-pendente.md`, para o autor.
00000000000. **Recado nº 31** (o marco de arco e o retrato que se desenha; os dois [Design] da dante de 07/11): medido, decidido
   pelo autor (07/11, "O Recomendado sem Herança"; o retrato "Sim, assim fica bom") e escrito em `design/recado-dev.md`.
   **Liberado pelo autor** (07/11, "Liberado, envie") e **enviado ao DEV [8abdbb]** por mensagem. **Falta:** conferir o "pronto" do DEV (diff, testes e o parágrafo da Frida para o autor passar na IA de imagem). A medida que sustenta o recado:
   - o "marco de arco" aparece em 3 arquivos do patrono e nenhum o define;
   - o tratado do Vale (E000357) já é feito A de importância 9 e se perde entre 12 linhas da crônica do dia 21;
   - "extremamente grande(s)" aparece 9 vezes em 7 turnos, a palavra do gosto copiada da ficha;
   - de 15 fichas de mulher, 5 dizem a pele, e só a Hilda tem pele, rosto e duas marcas.

   O recado pede:
   - `progression.json#arc_milestone` fora dos degraus, com o patrono de graça livre como via da recompensa devida;
   - `narration.json#portrait`, com os pedaços, o grau em forma e a reaparição;
   - `profile.marks` com 2 ou mais itens: o `turn add` recusa no create, e quem já tem ficha recebe aviso;
   - três trocas de texto (saldos −2, −3, −4);
   - simulação da Frida, com o critério de aceite do jogador (uma IA de imagem recria a pessoa).

   **Recusados:** o aviso de cópia do build (só 7 reaparições copiadas em 145 turnos) e o detector por palavra.
   **Lição:** os dois casos eram de "a regra existia". Num, o termo não tinha definição; no outro, o formato da ficha
   empurrava a cópia. Todo veredito começa por "a regra existe? por que não funcionou?". O teste que o jogador propõe
   vira o critério de aceite e entra na medida. O Grimório e a Pernida passam a ser o nº 32: **não decididos** e não feitos pelo DEV (conferido em 07/11: o Grimório segue `narrative_only`, e o "regenera dano pesado" do Progresso da Pernida segue sem número no `mechanics`).
0000000000. **Recado nº 30** (menu de 3 a 5 e o ritmo `acelerado_total`; [Design] da dante no T000169): medido e decidido pelo
   autor (06/11, pop-up: "De 3 a 5" e "Regra + 🚪 mais cedo"); escrito em `design/recado-dev.md`; **liberado pelo autor** (06/11,
   "Liberado, pode enviar pro DEV") e enviado ao DEV por mensagem. **Aplicado na leva 95 (`f7ba659a`) e conferido (06/11):** o diff
   bate com o recado (trocas da `narration.md`, `menu_size`, `pace`, `MENU_SIZE`, `free_line` única no montador, apply, recap
   e auditoria), `tests/test_menu_pace.py` (5), 757 testes OK rodados pelo Designer, o validate das duas mesas sem `POINTER_BROKEN` nem
   `MENU_SHAPE` e o transcript `dev/playtest/leva95/` lido: a volta, a cura, o jantar e a resposta do Rolf no turno; o menu
   com 3 opções, todas sobre a taça. Aceitas as duas divergências do DEV: o replay com o filtro do engine dá 12 com 8/8 e 5
   com 15/10 (o meu dizia 10 e 4); o preset `mundo_pleno_v7` põe `acelerado_total` em toda campanha nova, como o SM ("padrão"),
   e o teste do dia longo do nº 26 passou a fixar `acelerado`. **Falta:** medir na dante, nos próximos turnos, o 🚪 em 8 e os
   menus sem pedaço. Medido: o engine exige 5 opções (`MENU_SHAPE`, `MENU`); na dante, 30 opções
   de perguntar a quem está em cena em 128 menus (klein 13 em 175); a mesma correção 4 vezes no DNA (T022, T036, T046, T169);
   o `pace` é um dial morto (só o recap o imprime; SM: "skips do jogador + zero side quest"); 🚪 em 8/8 dispara 10 vezes na
   dante, contra 4 em 15/10. Duas trocas na `narration.md` (saldo −3), as chaves `menu_size` e `pace` no `narration.json`, o
   engine (`MENU_SIZE`, a livre no número N+1), 15 textos que fixam o 5, a simulação do T000169 e o OOC das duas mesas.
   **Recusado no próprio recado:** aviso por regex de "opção de perguntar" (parte é escolha legítima) e o "zero side quest"
   (o autor não decidiu). **Lição:** correção que se repete no DNA de uma mesa é sinal de regra geral que a empurra; olhar o
   que o engine obriga antes. O Grimório e a Pernida passam a ser o nº 31.
000000000. **Recado nº 29** (aplicado na leva 94, `08e513c6`, e **conferido** em 06/11: as cinco trocas, as duas linhas do engine, os 2 testes,
   752 testes OK, dante sem `POINTER_BROKEN`, OOC na dante, commit sem `campaigns/`) (as brechas da leva 93): liberado pelo autor (06/11, "se faltou algo que seria bom como essas
   brechas coloque no recado para ele fazer"); **não enviado**: o autor abre o DEV. Quatro itens: (1) o `heritage.sound`
   põe coro e sino no som da área e contradiz a trilha privada do `narration.json#soundtrack` e do caderno do Kirchenlied;
   (2) o aviso só pega o 🎵 no começo da linha; (3) ponteiro morto para regra: 844 ponteiros, 1 morto, o da chave que a
   leva 93 apagou; teste na suíte e aviso no `validate`; (4) o OOC do nº 28 não chegou à dante, e a mesa está em jogo
   com estado sem commit. **Lição:** ao renomear chave, o recado pede a busca dos ponteiros, inclusive nas mesas.
   O Grimório e a Pernida passam a ser o nº 30. **Reescrito para o Codex** (autor: "o Codex tende a ser mais
   literal"): passos numerados com o texto exato antes/depois, o patch testado numa worktree (os 2 testes novos
   reprovam e passam), comandos de conferência, o que não fazer e o commit sem `campaigns/`. O item 3 encolheu: o
   `POINTER_BROKEN` já existia e só lia `gm/*.md`; a correção é `glob` → `rglob`.
00000000. **Recado nº 28** (a trilha sai da margem). **Aplicado na leva 93 (`07887e8a`) e conferido (06/11):** 36 testes
   da narração OK rodados pelo Designer, o diff e `dev/playtest/leva93/transcript.md` lidos; sem 🎵, som do golpe na
   prosa, Kirchenlied com as badaladas presas à cura e o coro só para o Dante. As brechas viraram o nº 29. Texto original:: o autor achou a linha 🎵 do T000161 ("Cordas graves e percussão: o
   ferro acorda") ridícula e pediu as badaladas e o cântico da Silverhawk (T000014) ou só os sons da cena. **Erro do
   Designer:** o recado nº 10 pôs a trilha numa linha à margem "como o 🎲"; sem espaço para prosa, ela vira rótulo de
   instrumento mais slogan (3 em 373 turnos, todas na dante). Livro e mangá não tocam música. **Regra:** acaba a linha
   🎵; a cena comum leva só o som da cena em prosa (`heritage.sound`); o momento sagrado e grande leva coro e badaladas
   dentro da prosa, presos ao que acontece; aviso no apply contra a linha 🎵. Liberado pelo autor (06/11, "Sim, escreva
   para o Dev. Quando eu abrir ele, ele aplica"); **não enviado**: o autor abre o DEV e ele aplica pelo `recado-dev.md`.
   **Lição:** coisa estética não vai em linha de procedência; a música só existe narrada como acontecimento. O antigo
   "nº 28" (Grimório, Pernida) vira o nº 29, se o autor o liberar.
0000000. **Recado nº 27** (dom de obra com número; achado da dante no T000161): medido e liberado pelo autor (06/11,
   "Envie pro Dev"). O Milagre cresce sem teto, volta ao máximo no 0 PV e só o Auswählen do Dante o mata; Hoffnung vale
   sempre que algo a toca; O Progresso é permanente; os limites só valem para quem os sabe (não existem em MT); traço
   novo passivo entra com `mechanics` ou `narrative_only`. **Lição do autor:** o Designer pôs três furos para o Gerard
   perder (o 0 PV derrubado, Hoffnung só na apara, teto e "nesta luta"); nenhum limite novo entra por prudência, só os
   da ficha aprovada. **Aplicado na leva 92 (`646c9f19`) e conferido (06/11):** 750 testes OK rodados pelo Designer, o
   diff das regras (`combat.json#outside_powers`, `origins.json#trait_mechanics`) e o transcript lidos, sem nerf achado.
   O autor tirou o campo novo da Herança: o SM XI-5 já cobre ("jamais replicam"). **Falta:** o OOC da dante e da klein
   chegar às mesas; medir a primeira luta da dante com os números. Fora do recado, sem número: o "regenera dano pesado"
   da Pernida e o Grimório da Alma do Dante (`narrative_only`, nunca usado em jogo: `last_relevant_turn` nulo).
000000. **Recado nº 26** (tempo, elenco, privacidade e fama; achado da dante no T000159): medido, liberado pelo autor
   (06/11, "pode mandar pro Dev"), commit `4b182321` e **enviado ao DEV [33afae]**. As três causas medidas: 51 turnos em
   3 dias; os companheiros sempre em cena, com o `cast_rotation` contando turnos; nenhuma regra faz a fama atrair gente.
   O autor somou a privacidade e a escala (2000 Quincys): três anéis de cena e o acesso em anéis (Privy Chamber).
   O DEV respondeu com 7 pontos; o veredito do Designer foi enviado com o OK do autor. Os pontos:
   - erro do Designer: a casa da Berta é do grupo; o quarto do Dante fica privado (`private_to`) e cada um ganha um quarto;
   - `goals[].seeks`; o dia longo dentro do `long_stay.same_day`;
   - os anéis de acesso adiados até haver domínio: **direção para a rpg-domain** quando a dante fundar o Lichtreich;
   - fama: o Designer pediu a janela de notícia (o sorteio só roda com rumor entregue há 30 dias ou menos), e o DEV mede
     essa versão contra a curva baixa dele;
   - item 8, do autor ("60 por ano seria pouco?"): o volume vem da busca dos companheiros, do chamado do PC pelo tamanho
     da cidade (AD&D DMG) e, com domínio, do `population_attraction`.
   **Aplicado na leva 91 (`0083f2d8`) e conferido (06/11):** 739 testes OK rodados pelo Designer, o diff das regras e o
   transcript lidos (`dev/playtest/leva91/transcript.md`). O autor escolheu a janela + curva ×2 e "centenas" = 1000. O
   oráculo não tem faixa de 90, então a klein cai em provável (70): aceito. O chamado na guilda dá 50 respostas por semana para
   pedido incomum (o volume do recrutamento). O Gerard mostra o G4 antes do G3, pela regra (objetivo mais parado). O achado
   saiu da lista (o DEV o fechou). **Falta:** o OOC da dante (quartos, `seeks`) chegar à mesa; medir nos próximos turnos da
   dante o 🚪 do dia longo, a busca da Pernida e a primeira tirada de FAME_DRAW.
00000. **Recados nº 24 e 25:** aplicados na leva 90 (`46c63279`, `56cbb8a8`, `07c85c23`, `da13b04b`) e **conferidos** (06/11),
   com 727 testes OK rodados pelo Designer e a simulação lida (Vera recusada, Marta com a decisão, a casa saindo da bolsa
   dos cinco). Os três pontos que o DEV acrescentou estão aceitos: a mesada fora da bolsa sai do tesouro; entrar na bolsa
   pede `reason` começando com `bolsa:`; a `demo_roa` migrou os 4. O veredito foi ao DEV [33afae] com o OK do autor;
   a fonte do `rent` virou as páginas do Goucher (`2ae822c3`) e a klein migrou (T000227–T000228, 44 NPCs). A pesquisa saiu
   da árvore (`git show 3efda3b5:design/pesquisa/casas-e-aluguel.md`). A dante migrou no T000155 (`7f4c74a0`): conferido,
   só Gerard, Pernida, Rolf e Frida têm saldo. **Fechado.**
   **Nunca mandar mensagem ao DEV sem avisar o autor antes** (06/11).
0000. **Recado nº 23:** aplicado na leva 89 (`620a59ea`) e **conferido** (06/11): os três achados estão no topo do
   `dev/achados_feitos.md`, há `boss_rounds` no `ranks.json` e `place_names` no `narration.json`. Falta medir na dante a
   primeira luta de chefe em rodadas.
000a. **Casas e aluguel** (pesquisa no git, `3efda3b5:design/pesquisa/casas-e-aluguel.md`, 06/11): pesquisado com fontes. A "casa urbana simples"
   do SM (30–80 ouros) bate com a casa de mercador da história. Faltam os degraus de baixo (casebre, casa de fileira, casa
   de artesão) e uma regra de aluguel (8% ao ano; 12% nas casas pequenas). Os 7% do Mestre no T000154 ficam como estão.
   Virou o **recado nº 25**, aplicado na leva 90 (veja acima).
000. **Recado nº 22** (`design/recado-dev.md`): **aplicado nas levas 82–86 e na campanha (`5e60ab4c`, T135–T137) e conferido
   (05/11).** O duelo é feito A da casa; rumores R0003/R0004 chegam a Ars no dia 16; eco e recompensa do mundo vencem no dia
   162022. **Ao retomar:** medir na dante se o Mestre (agora o Claude, neste app) entrega o eco (a resposta do Konrad) e a
   recompensa A do mundo no prazo, e se a fama sobe na entrega dos rumores. Depois: a raridade por rank (pesquisa) e a fila.
00. **Recado nº 21** (`design/recado-dev.md`): **aplicado na leva 79 (`d71625aa`) e conferido** (faixas NÃO e NÃO, mas com o
   texto do Dev, escolhido pelo autor; §B no `checks.json#oracle.margin_meaning`; §C na rpg-turn, passo 1; simulação: grande,
   pequeno e médio em 3 NÃO). O OOC de 05/11 chegou à dante no T000121 (hook do `thread_wandenreich` refeito, D000061
   completado), sem cópia para o DNA. Falta: o OOC da leva 79 (o retcon do `profile.build` da Hilda, `meta.retcon`), colado pelo autor em 05/11; às 14:55
   ainda sem T000122 e a ficha com "seios de volume médio". Ao retomar: conferir no turno seguinte que a Hilda tem seios grandes na ficha e o menu segue igual.
0. **Recado nº 20** (`design/recado-dev.md`, 05/11): **aplicado na leva 75 (`ab5c7c1e`) e conferido** (suíte do
   tema OK; replay da dante: 8 recusas em 15 skips; simulação: recusa → oráculo SIM → frase de fundo). Aceito o
   acréscimo do Dev: o oráculo NÃO, citado no skip, libera aquele lugar. **Ajuste do `theme_clear` (expira ao
   mudar de lugar) aplicado (`a0beb943`) e conferido**; o risco do SCH0005 foi medido pelo Dev (0 chegadas em 32 agendados).
   **T000117 lido (05/11): bom.** Teve a recusa; o Walter abriu a aposta na Hilda e as três correntes da sucessão entraram no mapa
   antes de serem citadas; o oráculo SIM deu a serviçal por dívida como frase de fundo; o menu tem o Lichtreich. Os rascunhos
   do T000118 já foram para o TEMP. Sobrou uma `gm/revisao_designer_t117.md` (o OOC copiado em .md, no índice), e o OOC de
   05/11 pede que saia. Antes: (a serviçal por dívida na casa do Walter, oráculo SIM; a sucessão no mapa) e
   o OOC de limpeza da `gm/` (rascunhos fora da pasta; `reparacao_t116.md` fora do índice). Os dois [DEV] do Codex foram aplicados (`49352b33`). O [Design] T113–116 saiu do
   `dev/achados.md` (`f2a5a771`).
   **Veredito do Designer sobre o [Design] do Codex (05/11):**
   - economia: a autocrítica do Codex erra. O trio ser A não sobe o preço (AGENTS §13.5; o
     `economy.json#escort.hired_by_name` paga pela fama na região, e a dos Quincy em Ars é renome 13). Os
     3.000 do levantamento estão na faixa B do serviço. Buraco real: o `hired_by_name` não tem número. O Dev propôs ao autor
     (05/11) a opção A (prêmio pelo renome, até 0/25/50/100/200%, sem prêmio com reputação abaixo de 50). O Designer opinou
     A + piso no meio da faixa com renome 20 ou mais + a diária + o rank do contrato privado pelo critério do cartão. O
     acesso (quem chama) fica no nº 22. **Aplicado na leva 76 (`fdc04fd7`) e conferido**, com os três ajustes. Para o nº 22 (porta declarada):
     a baronia do Walter está fora da cadeia de Ars (renome 0 lá), e o rumor do feito ainda não chegou à baronia.
   - rumo da campanha: a queixa do autor é justa, mas a causa não é o preço. O `thread_wandenreich` é
     `pessoal`, sem relógio, e nenhum ator do mundo tem interesse gravado no Lichtreich; a aposta do
     Walter na sucessão (gancho do `thread_tributo`) nunca chegou ao Dante. É a "porta declarada" do
     recado nº 1 §5 (fila, item 3.5): o candidato a nº 22, com o OK do autor;
   - mundo sanitizado: medido e real (o nº 20);
   - "limites reais": é o limite do modelo, que fica no chat (AGENTS §13). Nada a fazer no projeto.
   **Os dois [DEV] do Codex (05/11), para o DEV:** o `travel` para um local criado no mesmo lote é bug real
   (`engine/turns.py` `_travel` lê `c.location` do estado anterior). O SCH0005 não é bug: o `schedule` é por
   data, e "depois que o Gerard voltar" é uma intenção de NPC (`agent_state`), que o Codex já tinha. No
   máximo, um aviso barato quando um ator do agendado está noutro local na hora do disparo (medir antes).
1. **Medir na dante** (o Mestre voltou a ser o Codex, GPT-6.1 Sol, em 04/11):
   - T000118–T000119 conferidos (05/11): Casa Imperial Silbern, soberana, `fac_casa_silbern`; Lichtreich = o império;
     Silbern = 銀架城, castelo da Lichtreich e depois do Wandenreich (a sessao0 dizia "cidade de prata": impreciso, do
     Designer). Falhas: o hook do `thread_wandenreich` perdeu a autorização de recrutar adultos sem arte avançada (reescrita
     literal), e o `WORLD_LAYERS` pede relógio à casa do PC. OOC v3 ao autor. **[DEV] aplicado na leva 77 (`5e2ffa89`) e conferido** (o Dev isentou a ficha inteira, não só o relógio: a
     ferida da casa do PC também decidiria por ele; aceito; dante sem `WORLD_LAYERS`). Leva 78 (`a18aeabf`, meta fora do
     `scene.recent`) conferida. Em T000120 o OOC v3 ainda não chegou (hook e sessao0 iguais); a limpeza da `gm/` chegou. Era: o
     `world_layer_gaps` isenta o poder cujo líder é o PC (relógio "se ninguém impedir" na casa do PC tira a agência, §13.6);
   - o OOC de 05/11, v2 (entregue ao autor): a reparação do Codex (`gm/reparacao_t116.md`, retcon das duas
     ofertas) foi recusada, porque a recusa do jogador já desfaz as ofertas sem retcon; o jogador recusa e faz a opção 4
     do T000116 (a ascensão da casa). A resposta do Walter sai da agenda dele no `political_map.json`, e a facção da
     sucessão entra no mapa antes de ter rosto (o mapa tem 3 poderes; a rpg-domain pede 4–8). A fundação do Lichtreich
     vai pela `rpg-domain`, com a soberania escolhida pelo jogador; até o nº 20, nada de terceiro skip. Os achados novos:
     a distância T083 × T115 fica sem retcon (vale o local gravado); o E000220 fica como está, e o relato da Frida
     acontece quando o Gerard voltar (pela intenção dela); a "prevenção" do Codex já está no nº 20, e o resto é
     prosa que o engine não mede. Medir nos próximos 10 turnos;
   - o OOC da Vera (`race_meio_daemon`, CON 12) e o `adult_venue` da casa e do quarto, se o autor colou;
   - o desejo (nº 18): as primeiras adultas novas rolam o 💗? A brecha: ficha sem `sex`/`birth` não rola;
   - o ⏳ checkpoint (nº 11) e o recap da regra de mesa (nº 15–16).
2. **j3:** o T13 e o T14 já estão prontos (`eef6d394`, `d0605446`; o autor pausou o jogador cego), e há dois [DEV] novos no
   `dev/achados.md`. Auditar do T13 em diante quando o DEV mandar o "pronto" (blocos 🏛️ = 0, opção de leitura em
   corte, veredito = 0; nº 14).
3. **Fila**, um passo por vez e com o OK do autor (a triagem antiga está no git, `cec4c92:design/pesquisa/dores-demiurgus.md`):
   1. ~~Regras do Mestre (D6, D4, D9, postura)~~: medido em 08/11, sem ganho (0 queixas de parada ou avanço errado
      depois do nº 30; a montagem e o "causa, não drama" já são regra); a troca do AGENTS.md §2 foi recusada pelo
      autor. Arquivado.
   2. Economia e medida: recap menor e em ordem (D12; 23,8 KB na klein e 17,5 KB na dante em 08/11) e `retcon.kind` (D11).
   3. Objetivos de NPC que fecham com o arco (D3).
   4. Menu "até 5" em vez de "5 sempre" (D5, decisão do autor).
   5. Depois: os §2–§5 do recado nº 1 (no git: `git log --all -- design/recado-dev-1.md`; o sorteio fora de cena inclui os poderes, relógio de
      camada alta por cena, aviso de órbita, porta declarada), o motivo de NPC fora do ⚙️ (D7)
      e duas falas reais por NPC na ficha (D4).
   Já feito: D1 (assinatura, leva 49) e o §1 do nº 1 (leva 52). Recusados: D2 e o
   `validate --recado`; D10 era do DNA da dante e saiu com a mesa.
4. Depois: F4 (ficha visual), F5 (as policies por troca, com simulação) e F1 (o que vale da
   pesquisa, pelo git, vai para `CONHECIMENTO.md`; começar pelo `caminho_do_gm.md`).
5. Sempre: causa antes de drama (BIBLIA §0); o design é do sistema e de todo agente; o que
   não melhora todos não entra; nada que aumente o uso por turno.
