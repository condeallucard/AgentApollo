
```text
$ engine turn new <c> --input Chamo a Wanda, que está no salão, para a minha mesa --type social.talk
📝 T000218 criado: <scratchpad>\sb\depois\dante\turns\T000218.json
🧭 Cabeçalho (abre a narração; o turn add o refaz com o tempo do turno): 📍 Taverna do Remo Quebrado, na Ponte Velha de Ars · 🕰️ Dia 22 da primavera de K450, manhã · 📅 O arauto da Coroa chega a Freixo e anuncia a cessão do Vale aos Quincy, casa Silbern, o perdão dos atrasados dos moradores e a soltura das nove famílias presas em servidão por essa dívida (dia 43 da primavera, manhã) · Vence o segundo mês do aluguel da casa da viúva Berta: 1552 cobres (dia 48 da primavera, manhã) · Prazo do tratado: os quarenta guardas da Coroa deixam o Vale do Freixo; a guarda passa aos Quincy (dia 21 da verão, manhã)
📏 Régua do PC (piso da prosa; narrar no piso, nunca abaixo):
   FOR 30 (+6 Touki pleno) · AGI 30 (+6 Touki pleno) · VIT 30 (+6 Touki pleno) · INT 30 · CON 30 (+4 todo_poderoso) · CAR 30 (+4 distribuicao_da_alma) → monstro vivo (nível das Sete Potências): a escala de feitos assume; lenda ambulante
   deslocamento: além da escala: narrar como fenômeno (AGI 30, +2 faixa por Passo Hirenkyaku)
   a sério: imperial (barreira, terra, espada) → escala de região: exército nacional varrido, vale remodelado · rei (fogo, vento, agua, cura, golpe_divino, invocacao, desintoxicacao) → escala de cidade: decide um cerco, o distrito some
   estilo de luta (do jogador; o menu respeita): Não carrega arma. A Espada Larga de Reishi nasce na mão quando ele quer. A outra mão fica livre: apara com a palma em Blut Vene, prende, ou aponta o indicador e dispara. Blut Vene sempre ligado, Vislumbre sempre aberto. Some no Hirenkyaku e reaparece às costas. Não tem pressa: espera o inimigo chegar ao futuro onde o golpe já está
   barreira sempre ligada — Blut Vene (barreira imperial): só para o que entra: golpe, agarrão, toque e feitiço do portador saem com ela ligada; abrir ou desligar a barreira nunca é preço, condição nem opção de menu para ele lutar (interpretação generosa, SM §39 erro 32; achado klein_caelwyn T000190–T000192); cobre o aliado que escolher no local: attack --target <aliado> --cupula pc_dante, sem reação
🌌 Régua do patrono Aden, o Rei das Almas (presente): com corpo e lugar na cena (sentado, encostado, de pé num canto), visível só ao PC (patron.visibility), quase sempre fazendo uma coisa pequena e muda, do jeito dele; fala por gatilho, não por turno: o momento toca o domínio, a agenda ou a personalidade dele, o PC fala com ele (também em pensamento; responde de onde está) ou há algo sério em jogo (perigo, decisão grande, marco, bênção pedida ou grande). Fora disso fica calado, e calado ainda é presente. Nunca fecha a cena com tirada: o fecho é do mundo ou da decisão do PC (patron.closing). O sinal de intervenção (um som que some) acompanha a aparição, não a substitui; nunca só voz dentro da cabeça, que é o 'ativo'
🎭 Alma de Yhwach (Bleach): majestade calma; voz grave e baixa; frases curtas, solenes e de duplo sentido; nunca se apressa nem levanta a voz; fala do futuro como de algo já visto; generoso como rei que dá. Livre para divergir do Yhwach do cânone: a voz é dele, as escolhas são do jogador — as falas do PC e as opções do menu saem nessa voz (personalidade, jeito de falar, bordões, relação com o poder), sem etiqueta; a voz guia como o PC diz e faz o que o jogador escolhe, nunca o faz agir sozinho; [Antecedente: <nome>] marca só a fala que só ele diria, dentro do teto de etiquetas; ninguém do mundo reconhece o personagem nem a obra
🎬 Estilo e correções desta mesa: memory/narration_dna.md (o recap o mostra inteiro; releia se a conversa foi resumida)
📌 Fixo de Aden, o Rei das Almas (npc_aden), a narração nunca contradiz: só a mão direita: a manga esquerda vazia · olhos sempre fechados: segue a cena de olhos fechados
📜 Regras de mesa (world/table_rules.json; a narração nunca contradiz, leia a que a cena toca): TR0001 Gerard e Pernida são companheiros de Dante, sem envolvimento romântico com ele. · TR0002 Adesão Quincy por concessão de Dante requer adulto,consentimento e lealdade extrema… · TR0003 Transposição Bleach da campanha
🗣️ pt-BR: você/o senhor, gerúndio (está olhando, ficou ouvindo), úmido; sem vós nem 'estar a + infinitivo': solene não é lusitano
🫂 NPCs em cena (decida pelo que cada um quer e lembra: o K vai em --uses; humor, intenção ou plano novo em --agent-state; a decisão movida por uma linha da stance leva --stance <chave>; agents/npc.md):
   Ilka (npc_ilka_taverna, 30 anos) · agitada, fingindo que não · quer: fazer o moço de branco voltar amanhã · ⏳ sem prazo
      com o PC: quer o PC · admira quem paga a conta sem contar as moedas · não suporta homem que se gaba do que fez · procura servir a mesa dele ela mesma e cobrar menos do que deve, para ele voltar · evita dizer qualquer coisa com o salão olhando · oferece o quarto de cima de graça, se ele pernoitar
      voz: Frases curtas, gritadas por cima do salão
   Saphra (npc_saphra_taverna, 139 anos, aparenta ~28) · com medo, de longe, sem querer mostrar · quer: ficar longe da mão dele até saber o que ele é · ⏳ sem prazo
      com o PC: nota o PC · admira música bem tocada · teme magia que ela não entende
      voz: Fala baixo e escolhe a palavra, com sotaque do norte
   Bruna (npc_bruna_taverna, 25 anos) · animada · quer: tirar mais uma rodada dos barqueiros · ⏳ sem prazo
      com o PC: nota o PC · admira quem não tem medo de água funda · não suporta quem trata bestial como bicho
      voz: Voz rouca, ri alto, chama todo mundo de 'remador'
🏠 Também aqui, fora da cena (Taverna do Remo Quebrado, na Ponte Velha de Ars): gente com vida própria, não fila; quem entra traz o que quer
   Lene (npc_lene_elfa) · sem vida própria: grave o que quer (agent_state) antes de pôr em cena
   Wanda (npc_wanda_ana) · quer: Esperar o do céu voltar para o barril
```

```text
$ engine turn add <c> set scene.present pc_dante,npc_ilka_taverna,npc_saphra_taverna,npc_bruna_taverna,npc_wanda_ana
✅ 1 pedaço(s) no T000218
⏳ pendente (já estava no turno, o retrato da ficha que o dado acabou de rolar, ou o menu que a narração traz): [NARRATIVE_MISSING] turno de jogo sem a narração que o jogador lê: set narrative --from <arquivo> (o texto inteiro, com 🎲/⚙️ e o menu) antes do apply; se o lote do `turn add` foi recusado, monte de novo
🧭 Cabeçalho: 📍 Taverna do Remo Quebrado, na Ponte Velha de Ars · 🕰️ Dia 22 da primavera de K450, manhã · 📅 O arauto da Coroa chega a Freixo e anuncia a cessão do Vale aos Quincy, casa Silbern, o perdão dos atrasados dos moradores e a soltura das nove famílias presas em servidão por essa dívida (dia 43 da primavera, manhã) · Vence o segundo mês do aluguel da casa da viúva Berta: 1552 cobres (dia 48 da primavera, manhã) · Prazo do tratado: os quarenta guardas da Coroa deixam o Vale do Freixo; a guarda passa aos Quincy (dia 21 da verão, manhã)
💞 npc_wanda_ana: interesse pelo PC (CAR 30, provavel 70%, fração 3), d100 99 → NÃO (excepcional) → nem_nota: nem nota: o resto se conquista por cena (bond_rules); na ficha antiga, é o que já existia e não se mostrou: revela-se daqui em diante, sem retcon
🫂 Entram na cena (decida pelo que cada um quer e lembra; o K vai em --uses):
   Wanda (npc_wanda_ana, 45 anos, aparenta ~42) · rindo, com o braço ainda quente · quer: Esperar o do céu voltar para o barril · ⏳ sem prazo
      🔎 confira com a história (knows) antes de decidir, e --checked: conferido nunca: intenções da última decisão (há 1 dia)
      veste: camisa de linho cru de mangas arregaçadas acima do cotovelo; corpete de couro curtido, amarrado na frente; avental de couro de ferreira, chamuscado na barra; calça de lã marrom e botas de bico de ferro
      voz: Grave e rouca, de quem grita por cima de martelo
      lembra: K1536 À tarde do dia 21 a cidade inteira viu um arco de luz acima das nuvens a oeste, sobre o labirinto; no cais dizem que foram os Quincy, os de … · K1542 Dante sai do Remo Quebrado sem pôr o braço no barril; Wanda ri alto e diz ao salão que o barril fica ali e que o do céu volta; Lene segue to…
```
