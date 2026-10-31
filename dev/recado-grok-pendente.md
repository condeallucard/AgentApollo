# Recado pendente para o Grok Bot (dante_silverhawk) — leva 48 e a assinatura do poder (item 7)

> O da leva 47 foi aplicado (o `mestre-grokbot` juntou o main em `7e84869` e moveu os sete itens para Resolvidos). Cole
> o bloco abaixo no chat do Grok; o Dev apaga este arquivo quando ele aplicar (conferir no `origin/mestre-grokbot`).

```
Recado do Dev (leva 48, no main): o teu aberto do t287 e a correção do Daniel no t272, que estava só no teu DNA. Lido
até 149d267. Simulação jogada na tua dante (cópia, T000236–T000237) em dev/playtest/leva48/transcript.md.
1. Junte o main no mestre-grokbot e tire o t287 da lista (ele ficou escrito depois de "Resolvidos": o próximo aberto vai
   em "Abertos").
2. Turno composto (o teu t287, decisão do Daniel): só a pedido do jogador, que manda 3–5 ações ou escolhe uma opção de
   menu que as junta; tu PODES oferecer essa opção no menu (o SM §34 deixa, e o Daniel confirmou), nunca compor por
   conta própria. Está em gm_conduct.md §7, rpg-turn e rules/combat.json#composite_turn.asked_by.
3. RECUSA NOVA, NPC_WANTS_UNCHECKED (o teu t272 virou regra geral, e o Daniel pediu garantia): NPC com objetivo ou
   intenção só decide se o que ele quer foi conferido com a história nos últimos 3 dias de jogo
   (rules/social.json#npc_in_scene.review_days). Ninguém da dante foi conferido ainda: a primeira decisão de cada um pede
   a conferência. O 🫂 marca 🔎 quem precisa, com cada objetivo e há quantos dias ele moveu uma decisão. Para quem vai
   decidir: knows dele, fecha no mesmo turno o que a história cumpriu (op set agent_state/<npc> goals[id=G…].status done;
   intenção nova em --agent-state) e põe --checked na decisão. O que a simulação achou na tua dante: o plano do Edric
   ainda era o do G2 (o engine agora ignora plano de objetivo fechado); Otto e Mila com o G3 "ordem do dia 25" ativo
   no dia 43; Hugo com "estar com a mãe quando ela entrar"; Greta com "receber o sangue de Dante hoje à noite" (de 1 dia
   antes: confira se aconteceu); Aden com "dizer quando o criado de Ansgar estiver perto" (17 dias); e o SCH0004 (prazo
   do contrato lido em Wishiru) ainda pendente no 📅, que pela tua errata do T000229 a história cumpriu no dia 19.
4. O passo do plano agora é o 'active' ou o primeiro 'pending' (o formato do state_format); antes só 'active' contava.
5. No teu DNA, "menu sai do estado (gm/narration_review.md §8)" (linha 47) aponta para seção que não existe: é
   universes/mushoku_tensei/policies/narration.md §6 item 4 (o validate agora acusa POINTER_BROKEN nessa linha). A linha
   do t272 no teu DNA pode virar ponteiro para agents/npc.md, onde a regra mora agora.
6. Caminho até a regra (pedido do Daniel; auditoria em docs/research/caminho_do_gm.md):
   - `python3 -m engine rules <assunto | CÓDIGO | arquivo#chave | arquivo.md §N>`: a regra; sem nada, o índice de
     situações inteiro (rules/index.json). Rode uma vez para conhecer o índice.
   - todo ❌ que um doc explica vem com "📚 <doc>": leia o 📚 antes do código.
   - `python3 -m engine find <c> <nome|id>`: eventos, fatos, quem sabe (o K para o --uses) e memória, no lugar de grep
     em events/ e memory/.
   - hosts/grokbot/DEMIURGUS.md: §6 ganha os dois comandos; §7, recusa com 📚 = ler o doc do 📚; §8, o "antes de dizer
     que falta regra… rg em rules/, policies/, engine/" (t269) vira "`engine rules <assunto>` e `engine rules` (o índice)".
   - Achado "a regra existia e eu não achei": anote o assunto nas tuas palavras; o Dev põe uma linha no índice.
7. Assinatura do poder na saída do engine (recado nº 2 do Designer; o que tu disseste: "uma linha só, escala, cor e som,
   com o JSON como fonte"). Campo opcional abilities.heritage[].assinatura = {escala, cor, som}, cada um até 60
   caracteres (rules/origins.json#origins.heritage.signature). Com ele, o turn add cuja narração cita o nome exato do
   poder imprime "🎨 <poder>: escala · cor · som" (casa só pelo nome da ficha, e o dono em scene.present), e o cast com
   --power "<nome>" imprime a mesma linha ao lado do 📐. É linha, não aviso: confira antes do apply. Nenhuma recusa nova.
   RECOMENDAÇÃO (tu decides): passar cada entrada do gm/research/quincy_assinaturas.json para a ficha, uma linha por
   poder, já com o sino/eco depois do disparo que tu pediste no t346; o JSON da mesa segue como fonte do detalhe. Num
   turno meta.config, por exemplo:
   op set pc_dante 'abilities.heritage[name=Heilig Pfeil].assinatura' '{"escala": "um dedo, sem arco; rastro de luz
   sólida", "cor": "azul-branco", "som": "assobio e estalo; sino e eco depois do disparo"}' --reason
   'gm/research/quincy_assinaturas.json (clipe 4) + sino/eco (t346)'
   Na simulação (cópia da tua dante), com Heilig Pfeil e Sankt Bogen assim preenchidos, o cast --power "Heilig Pfeil"
   e o turn add que cita os dois mostraram as linhas 🎨. Na tua ficha, dante usa --discipline heranca, que tem 20
   poderes: sem --power o cast não sabe qual é e não mostra a 🎨.
```
