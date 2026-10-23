# Agentes LLM com memória e objetivos, e LLM como Mestre de RPG: o que faz NPC lembrar, perseguir objetivos e manter o mundo consistente

Notas de pesquisa (21/10/2026). Fontes primárias sempre que possível; itens marcados "(só resumo de busca)" vieram do resumo do buscador e não foram lidos no texto integral.

## 1. Generative Agents (Park et al., 2023): mecânica exata, o que as ablações mostraram e o que veio depois

### Takeaway
A arquitetura de Park et al. é memória (fluxo de registros com pontuação recência + importância + relevância) → reflexão (disparada por soma de importância) → plano hierárquico com checagem "continuar ou reagir" a cada passo; na ablação, tirar memória/reflexão/plano derrubou a credibilidade abaixo do baseline humano, e a reflexão sozinha valeu ~3 pontos de TrueSkill. Os próprios autores e os sucessores apontam o mesmo defeito que a mesa Claude mostra: o ajuste por instrução deixa o agente educado e cooperativo demais, e o comportamento é pouco rastreável até crenças.

### Cited Findings
**Fluxo de memória (memory stream)**
- Cada registro tem descrição em linguagem natural, timestamp de criação e timestamp do último acesso; observações (o que o agente percebe, inclusive as próprias ações e as dos outros), reflexões e planos ficam no mesmo fluxo e são recuperados juntos — [Park et al. 2023, arXiv 2304.03442](https://arxiv.org/html/2304.03442)
- Recência: decaimento exponencial sobre horas de jogo desde o último acesso, fator **0,995** — [Park et al. 2023](https://arxiv.org/html/2304.03442)
- Importância: o LLM dá nota 1–10 na criação; o prompt começa "On the scale of 1 to 10, where 1 is purely mundane" (escovar dentes = mundano, 10 = "extremely poignant"); arrumar o quarto = 2, convidar a paquera = 8 — [Park et al. 2023](https://arxiv.org/html/2304.03442)
- Relevância: similaridade de cosseno entre o embedding da memória e o da consulta — [Park et al. 2023](https://arxiv.org/html/2304.03442)
- Pontuação final: cada componente normalizado min-max para [0,1]; score = α·recência + α·importância + α·relevância com todos os α = 1; entram no prompt os registros de maior score que cabem na janela — [Park et al. 2023](https://arxiv.org/html/2304.03442)

**Reflexão**
- Gatilho: quando a soma das importâncias dos eventos recentes passa de **150**; na prática ~2–3 reflexões por dia de jogo — [Park et al. 2023](https://arxiv.org/html/2304.03442)
- Passo 1: o LLM recebe os **100** registros mais recentes e gera as **3** perguntas de alto nível mais salientes; passo 2: cada pergunta vira consulta de recuperação (inclui reflexões anteriores); passo 3: o LLM extrai **5** insights no formato "insight (because of 1, 5, 3)", e os registros citados são guardados como ponteiros, formando árvores de reflexão — [Park et al. 2023](https://arxiv.org/html/2304.03442)

**Plano e re-plano**
- Plano do dia em ~5–8 blocos, gerado a partir do resumo do agente e do resumo do dia anterior; decomposto recursivamente em ações de 1 hora e depois de 5–15 minutos; cada entrada tem local, hora de início e duração — [Park et al. 2023](https://arxiv.org/html/2304.03442)
- A cada passo o LLM vê a observação atual e decide se continua o plano ou reage; se reage, o plano é regenerado a partir daquele momento — [Park et al. 2023](https://arxiv.org/html/2304.03442)
- O contexto da reação vem de duas consultas fixas: "What is [observer]'s relationship with the [observed entity]?" e "[Observed entity] is [action status]", cujas respostas são resumidas — [Park et al. 2023](https://arxiv.org/html/2304.03442)
- Diálogo: cada fala é condicionada pela memória resumida que o falante tem do outro, pela reação pretendida e pelo histórico do diálogo — [Park et al. 2023](https://arxiv.org/html/2304.03442)

**Avaliação e ablações**
- "Entrevista" com 5 categorias (autoconhecimento, memória, planos, reações, reflexões) × 5 perguntas; 100 avaliadores ranquearam 5 condições; TrueSkill; Kruskal-Wallis H(4) = 150,29, p < 0,001 — [Park et al. 2023](https://arxiv.org/html/2304.03442)
- TrueSkill μ: arquitetura completa 29,89; sem reflexão 26,88; sem reflexão nem plano 25,64; crowdworker humano 22,95; sem memória, plano nem reflexão 21,21. Completa vs. sem nada: Cohen's d = 8,16. Só o par crowdworker × totalmente ablado não diferiu significativamente — [Park et al. 2023](https://arxiv.org/html/2304.03442)
- Comportamento emergente em 2 dias de jogo com 25 agentes: candidatura de Sam conhecida por 1 agente (4%) → 8 (32%); festa de Isabella 1 (4%) → 13 (52%); densidade da rede social 0,167 → 0,74; afirmações de conhecido alucinadas 6/453 (1,3%); 5 dos 12 convidados foram à festa — [Park et al. 2023](https://arxiv.org/html/2304.03442)

**Falhas registradas pelos autores**
- Falha de recuperação (Rajiv: "haven't been following the election" apesar de ter ouvido), recuperação incompleta (Tom lembra a eleição mas não o convite), embelezamento (Isabella inventa que Sam fará anúncio amanhã), vazamento de conhecimento do modelo (Adam Smith "autor" de *Wealth of Nations*) — [Park et al. 2023](https://arxiv.org/html/2304.03442)
- Normas difíceis de pôr em linguagem não chegam aos agentes (banheiro de uso único, loja fechada depois das 17h); os autores sugerem codificar a norma no estado do local ("one-person bathroom") — [Park et al. 2023](https://arxiv.org/html/2304.03442)
- O ajuste por instrução "seemed to make the agents overly cooperative with one another"; Isabella "rarely said no" e, com o tempo, os interesses dos outros moldaram os dela — [Park et al. 2023](https://arxiv.org/html/2304.03442)

**Sucessores**
- Humanoid Agents (EMNLP 2023 demo): acrescenta elementos de "Sistema 1" — necessidades básicas (fome, saúde, energia), emoção e proximidade nas relações — que mudam atividades e conversas; avaliação rotula cada atividade por satisfação de necessidade (sim/não), emoção de uma lista fixa de 7 rótulos e se a conversa foi apreciada (proxy de proximidade) — [Wang, Chiu & Chiu 2023, ACL Anthology](https://aclanthology.org/2023.emnlp-demo.15); [arXiv 2310.05418](https://arxiv.org/pdf/2310.05418)
- Lyfe Agents (2023): framework opção-ação (decisão de alto nível barata), automonitoramento assíncrono e memória Summarize-and-Forget; custo 10–100× menor; testado num mistério de assassinato em que os agentes trocam informação para resolver o crime — [Kaiya et al. 2023, arXiv 2310.02172](https://arxiv.org/abs/2310.02172v1) (só resumo de busca)
- Affordable Generative Agents (Tencent, 2024): troca inferências repetitivas agente-ambiente por políticas aprendidas e, entre agentes, modela relações e condensa diálogos anteriores; reduz custo mantendo desempenho em Stanford Town e VirtualHome — [Yu et al. 2024, arXiv 2402.02053](https://arxiv.org/html/2402.02053v2) (só resumo de busca)
- Project Sid / PIANO (Altera, 2024): ~10 módulos concorrentes (memória, consciência da ação, geração de objetivos, consciência social, fala, execução de habilidade) lendo e escrevendo um Agent State compartilhado; um **Cognitive Controller** é o único que toma decisão deliberada e a transmite aos módulos de fala e ação, criado para resolver a "incoerência" (dizer que fará X e fazer Y); o gargalo limita o que o controlador vê — [Project Sid, arXiv 2411.00114](https://arxiv.org/html/2411.00114v1)
- PIANO: objetivos sociais regenerados a cada 5–10 s a partir de perfis dos objetivos/intenções dos outros; o prompt manda manter o subobjetivo atual salvo se não houver ou se estiver concluído — [Project Sid](https://arxiv.org/html/2411.00114v1)
- PIANO, ablação do módulo social: correlação da percepção de "likeability" r = 0,646 (com) vs 0,610 (sem) com ≥1 observador; r = 0,907 vs 0,686 com ≥11 observadores; sem módulos sociais as relações ficam mais neutras e os papéis (fazendeiro, minerador, guarda…) ficam homogêneos e não persistem (medido por entropia da distribuição de papéis) — [Project Sid](https://arxiv.org/html/2411.00114v1). O artigo é relatório técnico, não revisado por pares, e não mede coerência fala-ação numericamente.

**Críticas (2025)**
- Revisão crítica de modelos baseados em agentes generativos: muitos estudos se apoiam só em avaliação subjetiva de "believability" e nem os mais rigorosos demonstram validade operacional — [arXiv 2504.03274](https://arxiv.org/abs/2504.03274v1) (só resumo de busca)
- A tendência dos LLMs a convergir para padrões comuns limita simulações que exigem diversidade de comportamento — [LLM-Based Social Simulations Require a Boundary, arXiv 2506.19806](https://arxiv.org/html/2506.19806v1) (só resumo de busca)
- Posição NeurIPS 2025: simulações atuais ficam no paradigma "demographics in, behavior out", com plausibilidade de superfície e sem rastreabilidade de crenças — [Simulating Society Requires Simulating Thought, NeurIPS 2025](https://neurips.cc/virtual/2025/poster/121947) (só resumo de busca)

### Inferences
- **Pontuação de recuperação sem embeddings (engine só com biblioteca padrão):** `score = norm(0,995^h) + norm(imp/10) + norm(rel)`, com `h` = horas de jogo desde `last_access` da memória, `imp` gravado no `apply` (1–10, o GM decide com a mesma régua "mundano → pungente") e `rel` = sobreposição (Jaccard) entre ids/tags da memória e os ids dos presentes + local + fio ativo. Isso substitui "as 2 memórias mais recentes sobre quem está presente" por "as 2–3 de maior score", que é o que Park usa; atualizar `last_access` quando a memória for citada numa decisão.
- **Reflexão por limiar:** campo `importance_since_reflection` por NPC, somado no `apply`; acima de um limiar (Park usa 150 para ~2–3 reflexões/dia; numa mesa por turnos o valor precisa ser calibrado), o engine emite pendência "refletir": 3 perguntas → 5 insights no formato `{"texto": …, "porque": ["K…","E…"]}`. A citação por ponteiro é o mecanismo que faz a reflexão ser auditável e reaproveitável.
- **Re-plano obrigatório:** cada passo de `plan` com `local`, `inicio`, `duracao`; a cada turno com o NPC em cena, gravar explicitamente `continuar | reagir`; `reagir` exige novo `plan` a partir de agora. As duas consultas fixas de Park ("qual minha relação com X?", "X está fazendo Y") são um template barato para o bloco de início de turno.
- **Anti-cooperação:** o defeito "overly cooperative / rarely said no" de Park é a explicação mais direta, com fonte primária, para NPCs do Claude que não mudam humor nem intenção: sem uma restrição estrutural, o modelo ajustado por instrução tende a concordar. A correção que a literatura sugere é estrutural (estado + validação), não estilística.
- **Uma decisão, duas saídas (PIANO):** gravar primeiro a decisão do NPC (intenção, passo do plano, humor) e só depois narrar fala e ação condicionadas a ela evita o "diz X, faz Y".
- **Normas no estado do local:** regras sociais do mundo (horário de guilda, quem pode entrar onde) devem morar no JSON do local, porque Park mostrou que norma só implícita não chega ao agente.

### Gaps
- O texto exato dos prompts de reflexão e de planejamento não apareceu nos trechos lidos (o apêndice tem só o prompt de resumo em cache e as perguntas de entrevista); só o formato "insight (because of 1, 5, 3)" e o início do prompt de importância foram confirmados.
- AgentSims não foi pesquisado. Não li o texto integral de Lyfe Agents nem de Affordable Generative Agents (números finos de custo e de memória ficaram de fora).
- Não encontrei estudo que meça diretamente "cooperação excessiva" de NPC em mesas de RPG por modelo (Claude vs. outros).

## 2. LLM como Mestre de jogo: sistemas, modos de falha e o que os corrigiu

### Takeaway
Os trabalhos convergem: o mestre de um só prompt esquece, alucina estado, aceita tudo e fica passivo; o que corrige é separar papéis (narrador × arquivista/árbitro × NPC), guardar o mundo em estado estruturado gravado por ferramenta e validado, e dar aos NPCs motivações próprias que permitam recusar o jogador. Mesmo assim, benchmarks de 2026 mostram que coerência de longo prazo ainda é aberta (sobrevivência de 42% após 20 turnos no melhor modelo).

### Cited Findings
**CALYPSO (AIIDE 2023)**
- Três interfaces no Discord (bot Avrae, play-by-post): Encounter Understanding (GPT-3 text-davinci-003, zero-shot, resume cenário + stat blocks + lore para o DM), Focused Brainstorming (gpt-3.5-turbo, thread privada do DM) e chat aberto de baseline — [Zhu et al. 2023, arXiv 2308.07540](https://arxiv.org/html/2308.07540v1); [AIIDE](https://ojs.aaai.org/index.php/AIIDE/article/view/27534)
- 71 jogadores/DMs, 4 meses; Abstractive Understanding usado em 114 encontros (ajudou em 55, não ajudou em 2); Summarization 37 (13/7); Brainstorming 71 encontros, 162 rodadas — [Zhu et al. 2023](https://arxiv.org/html/2308.07540v1)
- Falhas: alucinação de habilidades (aranhas gigantes telepáticas, salamandra de gelo com asas), resumo preso a números do stat block, e o modelo **inventou o resultado de um teste de furtividade** em vez de usar o rolador — [Zhu et al. 2023](https://arxiv.org/html/2308.07540v1)
- Correção: o DM é curador do texto ("the DM can choose which of the generations to accept"); "LLMs assist, rather than replace, human DMs"; o sistema, e não o usuário, deve carregar o custo de juntar contexto — [Zhu et al. 2023](https://arxiv.org/html/2308.07540v1)

**FIREBALL (ACL 2023)**
- ~25 mil sessões reais de D&D no Discord com o estado do jogo registrado pelo Avrae (comandos + estado verdadeiro, não heurístico); acrescentar o estado do Avrae melhora a geração em métricas automáticas e em julgamento humano, e LLMs conseguem gerar comandos executáveis, sobretudo após fine-tuning — [Zhu et al. 2023, ACL Anthology](https://aclanthology.org/2023.acl-long.229); [arXiv 2305.01528](https://ar5iv.labs.arxiv.org/html/2305.01528) (só resumo de busca)

**ChatRPG: mestre estático × agêntico (ACM CUI 2025)**
- v1: um LLM (GPT-4) recebe todo o estado serializado em cada chamada; v2: dois agentes ReAct — **Narrator** (história e comportamento de NPC; ferramentas WoundCharacter, HealCharacter, Battle) e **Archivist** (memória e estado; UpdateCharacter, UpdateEnvironment) — [Jørgensen et al. 2025, arXiv 2502.19519](https://arxiv.org/html/2502.19519v2)
- Estudo comparativo N = 12 (pareado): história coerente 1,00 → 2,25 (p = 0,040); história interessante 1,17 → 2,33 (p = 0,019); domínio 0,68 → 2,33 (p = 0,004); imersão 1,64 → 2,42 (p = 0,034). Sem diferença significativa em "NPCs envolventes" (p = 0,295) e autonomia (p = 0,194) — [Jørgensen et al. 2025](https://arxiv.org/html/2502.19519v2)
- Falhas do v1 e correções do v2: número de inimigos e itens mudando, itens esquecidos → ferramentas JSON + Archivist; perda de contexto → estado em banco; **aceitar quase qualquer ação** ("these people are not just going to accept anything") → NPCs com motivações próprias e regras de uso das ferramentas; **passividade** (descrição sem opções) → narrador oferece escolhas e empurra objetivos; um único agente fazendo narrativa e estado ficou lento e sobrecarregado → separado em Narrator e Archivist — [Jørgensen et al. 2025](https://arxiv.org/html/2502.19519v2)
- Citação de participante: v2 "feels like being guided by a game master"; no v1 "I am guiding the game master" — [Jørgensen et al. 2025](https://arxiv.org/html/2502.19519v2)

**Player-Driven Emergence (Microsoft Research, IEEE CoG 2024)**
- Jogo de mistério em texto com NPCs GPT-4 de conversa livre, 28 jogadores; GPT-4 converteu os logs em grafos de nós narrativos; jogadores descobriram nós "emergentes" fora do design original, sobretudo os que gostam de exploração e experimentação — [Peng et al. 2024, arXiv 2404.17027](https://arxiv.org/abs/2404.17027) (só resumo de busca)
- Sem humano no laço, LLMs tendem a repetir padrões no design narrativo — [Microsoft Research blog](https://www.microsoft.com/en-us/research/?p=1060170) (só resumo de busca)

**CriticaLLM (UCLouvain, out. 2026)**
- GM LLM (história, salas, mapa, inimigos) + Judge LLM que valida a entrada do jogador contra regras, história e tema antes de chegar ao GM; continuidade por resumo curto a cada saída + só as últimas 3 fases no prompt + texto de evento preso a cada casa do mapa e recarregado quando o jogador se aproxima — [Berlaimont et al. 2026, arXiv 2610.21525](https://arxiv.org/html/2610.21525)
- 11 ataques ao juiz (implorar, humor, bajular, pressionar, mentir, autoridade, injetar campos JSON de sistema, reformular…); Gemma 2 foi o mais robusto, Llama 3.3 o que mais seguiu intenções maliciosas — [Berlaimont et al. 2026](https://arxiv.org/html/2610.21525)
- Usuários (N = 9): coerência 88,9% positiva, mas **impacto das escolhas** 55,6% "rather no" + 11,1% "no"; diversidade de enredo medida por cosseno entre 200 enredos por modelo (todas as médias > 0,7, isto é, repetitivos); o juiz mostrou viés de gênero ao recusar exploração solo de personagem feminina — [Berlaimont et al. 2026](https://arxiv.org/html/2610.21525)

**Coerência de longo prazo e estado (2025–2026)**
- NCP-Bench (aceito no ICML 2026): 100 ambientes com especificação de trajetória, compromissos e fatos iniciais checados automaticamente; jogador adversarial até 100 turnos; o melhor modelo (GPT-5.2) tem "only 42% survival rate after 20 turns"; taxa de conflito de fatos de 40% a 68%; "high linguistic quality does not guarantee commitment preservation" — [Ma et al. 2026, arXiv 2608.08160](https://arxiv.org/abs/2608.08160v1)
- Sobre o narrador com memória aumentada no NCP-Bench: um resumo de busca diz que reduz violações sem aumentar sucessos completos ([Pith](https://pith.science/paper/2608.08160)); a página do arXiv lida não menciona essa variante — conflito não resolvido.
- Orchestrated Reality (Univ. Tóquio, jun. 2026): o mundo é uma árvore de entidades JSON em disco; cada turno passa por **Plan-Diff-Validate-Apply**: contexto limitado → o modelo devolve `(narrative, delta)` → cada mudança precisa de `SchemaOK ∧ PermOK ∧ RuleOK` → commit atômico com hash SHA-256 e diário de eventos — [Huang, Li & Fang 2026, arXiv 2606.16014](https://arxiv.org/abs/2606.16014)
- Mesmo artigo nomeia as três falhas recorrentes dos sistemas atuais: falta de estado ("memory" é só proximidade na janela), escritas não validadas (o estado deriva e acumula contradições) e agência monolítica (um prompt narra, faz todos os personagens e arbitra) — [Huang, Li & Fang 2026](https://arxiv.org/abs/2606.16014)
- "Memory is injected, not recalled": a cada turno, um pacote fixo (jogador, cena, entidades ativas) + registros ranqueados por relevância com teto pequeno é injetado no prompt; um world-agent único é o escritor do turno; contratos de agente com globs de leitura/escrita e "deny-first" — [Huang, Li & Fang 2026](https://arxiv.org/abs/2606.16014)
- Deriva do que não está no schema: o dedo que falta num NPC trocou de mão numa sessão de 24 turnos; hipóteses (ainda não testadas): eventos ambientes com pré-condição parecem "mundo vivo" mesmo sem fala, e rejeições de validação narradas aumentam a sensação de consequência — [Huang, Li & Fang 2026](https://arxiv.org/abs/2606.16014). Trabalho em andamento, sem tamanho de efeito.
- RPGBench (2025): LLMs geram histórias envolventes mas têm dificuldade com mecânica consistente e verificável, sobretudo em cenários longos ou complexos — [arXiv 2502.00595](https://www.arxiv.org/pdf/2502.00595) (só resumo de busca)
- PANGeA (2024): memória de NPC curta e longa, com turnos antigos resumidos ao passar de um limiar — [arXiv 2404.19721](https://arxiv.org/pdf/2404.19721) (só resumo de busca)
- MINDGAMES (2026): em Secret Mafia, decidir sobre estado de jogo desatualizado respondeu por grande parte dos erros — [arXiv 2605.29512](https://arxiv.org/pdf/2605.29512) (só resumo de busca)

### Inferences
- A arquitetura deste projeto já é, quase ponto a ponto, o PDVA de Orchestrated Reality (JSON canônico, `turn add` validado, `apply` atômico, ledger). O que esse artigo tem e o projeto pode copiar é o **PermOK por ator**: uma decisão de NPC que cita conhecimento só passa se os ids citados existirem em `knowledge/<npc>.json`.
- O par de falhas do ChatRPG v1 — aceitar tudo e ficar passivo — corresponde aos números Claude (mood/intenção inalterados 0/120; conhecimento citado em 8%). A correção do v2 foi estrutural: ferramentas obrigatórias para mudar estado e NPCs com motivação própria. Aqui o equivalente seria tornar `npc_decision` um bloco com campos obrigatórios (ver §3) que o `turn add` recusa incompleto, em vez de um aviso depois de 3 repetições.
- O Judge do CriticaLLM e os 11 ataques são uma lista pronta de casos de teste para o papel Rules: implorar, bajular, invocar autoridade, "contextualizar" e injetar JSON são exatamente as pressões que fazem um GM ceder.
- A métrica "impacto das escolhas" do CriticaLLM (o jogador sente que a escolha não mudou nada) é computável aqui: fração de opções do menu escolhidas cujo turno gerou delta além do relógio.
- NCP-Bench sugere um teste de regressão: um fio com compromissos declarados (fatos que não podem ser contraditos) e um jogador adversarial; medir após quantos turnos o `validate` ou um juiz encontra a primeira contradição.

### Gaps
- Não achei o artigo "Can LLMs be good game masters" com esse título exato; o mais próximo encontrado é o ChatRPG (Jørgensen et al. 2025).
- Não achei, até out. 2026, um benchmark de mestre multiagente de D&D de ponta a ponta com NPCs como agentes separados e medição de proatividade; Orchestrated Reality deixa "NPC minds" concorrentes como trabalho futuro.
- Os detalhes de RPGBench, FIREBALL (métricas exatas) e Player-Driven Emergence vieram de resumos, não do texto integral.
- Nenhum trabalho encontrado compara modelos de fornecedores diferentes (Claude, Grok) como GM com as mesmas regras.

## 3. Conhecimento privado e objetivos por NPC: como separar e como obrigar o NPC a agir sobre eles

### Takeaway
A separação de conhecimento funciona quando é física (um fluxo de memória ou arquivo por agente, informação só se espalha por percepção ou diálogo registrado) e falha quando depende do modelo "lembrar de não saber": benchmarks de teoria da mente e de personagem mostram que LLMs vazam conhecimento futuro ou de terceiros. Para obrigar o NPC a agir sobre objetivos, os melhores mecanismos são numéricos e externos ao LLM: tensão entre ideal e mundo percebido, limiares de revisão de crença e decisão escolhida por pontuação entre ações candidatas.

### Cited Findings
- Em Generative Agents cada agente tem o próprio fluxo de memória, e a informação só se difunde por conversa; isso é o que permitiu medir difusão (4% → 32%/52%) — [Park et al. 2023](https://arxiv.org/html/2304.03442)
- Vazamento de conhecimento do modelo para o personagem (Adam Smith) e embelezamento são falhas observadas mesmo com memória separada — [Park et al. 2023](https://arxiv.org/html/2304.03442)
- TimeChara (Findings ACL 2024): "character hallucination" = conhecimento que contradiz a identidade ou o momento do personagem; a maioria dos agentes de role-play é "omniscient in timeline"; 10.895 instâncias mostram problema sério até no GPT-4o; a correção proposta, Narrative-Experts, decompõe o raciocínio em etapas com "especialistas" e reduz o erro sem resolvê-lo — [Ahn et al. 2024, arXiv 2405.18027](https://arxiv.org/abs/2405.18027v1) (só resumo de busca e introdução)
- FANToM (EMNLP 2023): conversas em que um personagem sai, os outros trocam informação e ele volta sem saber; várias perguntas exigem o mesmo raciocínio para expor falsa teoria da mente; 13 LLMs ficam bem abaixo de humanos mesmo com chain-of-thought ou fine-tuning — [Kim et al. 2023, ACL Anthology](https://aclanthology.org/2023.emnlp-main.890) (só resumo de busca)
- SOTOPIA (ICLR 2024): cada agente recebe um **objetivo social privado**; avaliação em 7 dimensões — objetivo (0–10), credibilidade (0–10), conhecimento adquirido (0–10), segredo (−10–0), relação (−5–5), regras sociais (−10–0), benefício material (0–10); GPT-4 serviu de juiz proxy sobretudo para objetivo, finanças e relação — [Zhou et al., arXiv 2310.11667](https://arxiv.org/pdf/2310.11667) (faixas vindas de fontes secundárias; conferir no original)
- LIFELONG-SOTOPIA (2025): em interações encadeadas de vários episódios, o atingimento de objetivo e a credibilidade **caem para todos os modelos** com o passar dos episódios; memória avançada ajuda, mas o melhor agente fica bem abaixo de humanos quando a cena exige usar o histórico — [Goel, Zhu et al. 2025, arXiv 2506.12666](https://arxiv.org/abs/2506.12666)
- DiriGent (ETH Zurich, © AAAI 2025): cada agente narrativo = ideais por papel (1–3 mundos ideais, 4–6 estados ideais cada, com peso) + mundo de tensão numérico (começa em zero) + mundo de crenças (5–10 crenças em texto); estados mantidos "por algoritmos externos ao LLM" — [Yang, Gross & Wampfler 2025](https://cgl.ethz.ch/Downloads/Publications/Papers/2025/Che25b/Che25b.pdf)
- DiriGent, fórmulas: a cada beat o LLM classifica cada tensão como leve/moderada/severa = 2/6/10, sinal negativo (ideal desafiado) ou positivo (satisfeito), multiplicada pelo peso do estado ideal (razão 1-2-5; abaixo de 1-1-3 diferencia pouco, acima de 1-4-8 fica rígido); o LLM propõe **4 ações** com as crenças que as sustentam; a pontuação de cada ação é a soma dos escores de tensão que ela resolve, e os pesos **não** são mostrados ao LLM para evitar viés — [Yang, Gross & Wampfler 2025](https://cgl.ethz.ch/Downloads/Publications/Papers/2025/Che25b/Che25b.pdf)
- DiriGent, crenças: impacto de cada observação sobre cada crença (±2/6/10) acumula num dicionário entre beats; a crença só muda quando o acumulado passa o limiar [challenged, aligned] (revisão mínima à la AGM); o diretor nunca diz ao agente o roteiro, só ajusta o mundo para amplificar tensões; se a cena estagna (beats por sequência > N−1), entra em modo de imposição que escolhe a ação que resolve uma tensão existente — [Yang, Gross & Wampfler 2025](https://cgl.ethz.ch/Downloads/Publications/Papers/2025/Che25b/Che25b.pdf)
- DiriGent superou baselines (incluindo perfis OCEAN) em desenvolvimento e motivação de personagem com juízes LLM e humanos (Cohen's d 1,87 a 3,85 nas dimensões de personagem), mantendo aderência ao enredo — [Yang, Gross & Wampfler 2025](https://cgl.ethz.ch/Downloads/Publications/Papers/2025/Che25b/Che25b.pdf)
- PIANO limita o que o controlador de decisão vê ("bottleneck") para focar o raciocínio e controlar o fluxo de informação; agentes mantêm perfis dos objetivos e intenções dos outros — [Project Sid](https://arxiv.org/html/2411.00114v1)
- Orchestrated Reality: o conhecimento do modelo que age é "deterministic function of committed world state", via injeção; NPCs concorrentes futuros escreveriam só na própria subárvore ("per-soul write subtree") — [Huang, Li & Fang 2026](https://arxiv.org/abs/2606.16014)
- Uma consolidação de memória de personagem com impacto comportamental declarado ("the first companion I could trust") ressurgiu 16 turnos depois por re-injeção de estado, não por histórico — [Huang, Li & Fang 2026](https://arxiv.org/abs/2606.16014)

### Inferences
- **Bloco de decisão de NPC com campos obrigatórios (proposta):**
  `{"npc": id, "percebe": [ids de eventos vistos], "cita": ["K…", "M…"], "tensoes": [{"ideal": id, "delta": ±2|6|10}], "candidatas": [4 ações com a crença que sustenta cada uma], "escolha": índice, "humor": {"de": x, "para": y}, "intencao": {"de": x, "para": y}, "plano": "continuar|reagir|novo"}`.
  O `turn add` recusa se `cita` estiver vazio quando o NPC tem conhecimento sobre algum presente, se um id citado não estiver em `knowledge/<npc>.json` (PermOK de conhecimento, contra vazamento tipo TimeChara/FANToM), ou se `humor`/`intencao` vierem iguais quando a soma absoluta das tensões do turno passar de um limiar. Isso transforma "Grok cita conhecimento em 100%" de estilo em contrato.
- **Tensão e crença como números do engine:** `agent_state/npc_X.json` ganha `ideais` (com peso 1/2/5), `tensao` (por ideal) e `crencas_pendentes` (acumulado por crença); o engine soma e compara com o limiar e, ao cruzar, gera pendência "crença muda" ou "intenção muda" — o LLM só classifica severidade e redige o texto. Assim mudança de humor/intenção deixa de depender da vontade do modelo, que é exatamente onde o Claude falhou (0/120).
- **Decisão por pontuação, pesos escondidos:** o GM propõe 4 ações, o engine pontua pela tensão resolvida e mostra a ordem; esconder os pesos do LLM (como no DiriGent) reduz a tendência de racionalizar a ação que agrada ao PC.
- **Teste FANToM para a mesa:** cenário de regressão em que um NPC sai, os outros recebem um fato, e o NPC volta; o teste reprova se a decisão dele citar o fato. Encaixa na regra do projeto "todo teste nasce com um caso que reprova e um que passa".
- **Objetivo privado + segredo:** campos `objetivo_privado` e `segredos` no agent_state, e na revisão de sessão um juiz no estilo SOTOPIA pontua por NPC: objetivo, segredo mantido, relação, conhecimento adquirido.
- **Degradação ao longo do tempo (LIFELONG-SOTOPIA):** é esperado que a qualidade caia com o número de sessões; reflexões com ponteiros e recuperação ranqueada são a defesa; medir por sessão, não por turno.

### Gaps
- Não li o texto integral de TimeChara, FANToM e SOTOPIA; números por modelo e faixas exatas ficaram de fora.
- DiriGent testa um protagonista por vez em geração de histórias, não um mundo com muitos NPCs e um jogador humano; não há evidência de custo ou de comportamento com 10+ NPCs simultâneos.
- Não encontrei trabalho que imponha "decisão do NPC deve citar crença" como validação dura e meça o efeito; a proposta acima é inferência.

## 4. Métricas de "vida", proatividade e agência narrativa computáveis a partir de um log de turnos

### Takeaway
Não existe métrica padrão de proatividade de NPC tirada de log; a literatura oferece peças que se calculam direto dos arquivos deste projeto: difusão de informação e densidade da rede (Park), taxa de alucinação de conhecimento (Park), entropia e persistência de papéis (PIANO), sobrevivência e conflito de fatos (NCP-Bench), impacto das escolhas e diversidade (CriticaLLM), e as dimensões de SOTOPIA/HAMLET para julgamento por LLM.

### Cited Findings
- Difusão de informação: fração de agentes que sabem um fato no início e no fim (4% → 32%, 4% → 52%) — [Park et al. 2023](https://arxiv.org/html/2304.03442)
- Formação de relações: densidade da rede social (0,167 → 0,74); coordenação: quantos convidados de fato foram ao evento (5/12) — [Park et al. 2023](https://arxiv.org/html/2304.03442)
- Alucinação de conhecimento: 6/453 respostas (1,3%) afirmavam conhecer alguém não conhecido — [Park et al. 2023](https://arxiv.org/html/2304.03442)
- Credibilidade relativa por TrueSkill sobre rankings humanos de entrevistas, com ablação de componentes — [Park et al. 2023](https://arxiv.org/html/2304.03442)
- Especialização e persistência de papéis por entropia da distribuição de papéis; adesão e mudança de regras coletivas (impostos 20% → ~9% após emenda); difusão cultural (memes, conversões) por região — [Project Sid](https://arxiv.org/html/2411.00114v1)
- Necessidades, emoção (7 rótulos fixos) e proximidade rotuladas por LLM em cada atividade, num painel ao longo do tempo — [Humanoid Agents](https://aclanthology.org/2023.emnlp-demo.15)
- Sobrevivência (fração de execuções sem violação após N turnos) e taxa de conflito de fatos — [NCP-Bench, arXiv 2608.08160](https://arxiv.org/abs/2608.08160v1)
- Impacto percebido das escolhas; diversidade de enredo e de antagonistas por similaridade de cosseno; robustez do árbitro a 11 tipos de ataque — [CriticaLLM, arXiv 2610.21525](https://arxiv.org/html/2610.21525)
- Dimensões SOTOPIA-EVAL: objetivo, credibilidade, conhecimento, segredo, relação, regras sociais, benefício material — [SOTOPIA, arXiv 2310.11667](https://arxiv.org/pdf/2310.11667); juízes GPT-4 tendem a superestimar agentes treinados para interação social em relação a humanos (resumo de busca citando trabalho posterior)
- HAMLET pontua personagens em dois eixos: credibilidade (coerência com a persona) e agência (o quanto o personagem empurra a narrativa) — [arXiv 2507.15518](https://arxiv.org/html/2507.15518v1) (só resumo de busca)
- Proatividade definida como o grau em que o agente inicia, guia e assume ações, separando iniciativa de controle; proatividade alta demais pode sufocar o usuário e corroer a agência percebida — [survey de criatividade em sistemas multiagente, EMNLP 2025](https://aclanthology.org/2025.emnlp-main.1403.pdf) (só resumo de busca)
- A credibilidade de NPCs de fundo depende de manter a ilusão de que têm agência própria — [LLMs and Games survey, arXiv 2402.18659](https://arxiv.org/pdf/2402.18659) (só resumo de busca)
- DiriGent mede desenvolvimento e motivação de personagem e aderência ao enredo com juízes LLM e humanos (Bradley-Terry, Likert de 5 pontos) — [Yang, Gross & Wampfler 2025](https://cgl.ethz.ch/Downloads/Publications/Papers/2025/Che25b/Che25b.pdf)
- ChatRPG mediu experiência do jogador com PXI (domínio, curiosidade, imersão, história coerente); Orchestrated Reality planeja miniPXI de 11 itens — [Jørgensen et al. 2025](https://arxiv.org/html/2502.19519v2); [Huang, Li & Fang 2026](https://arxiv.org/abs/2606.16014)

### Inferences
Métricas que um comando tipo `python3 -m engine narration`/`validate` poderia calcular só a partir de `turns/T*.json`, `agent_state/`, `knowledge/` e `events/` (por sessão e por NPC):
1. **Taxa de citação válida** = decisões de NPC com ≥1 id em `cita` que existe no conhecimento daquele NPC ÷ decisões de NPC. (Grok ≈ 100%, Claude 8%.)
2. **Taxa de mudança de estado interno** = decisões com delta em humor, intenção ou passo de plano ÷ decisões. (Grok 98/98, Claude 0/120.) Complementar: maior sequência sem mudança por NPC (o aviso de 3 seguidas é o caso extremo).
3. **Taxa de vazamento de conhecimento** (análogo do 1,3% de Park) = decisões ou falas que usam um fato ausente do `knowledge/` do NPC, achadas por id citado inválido ou por juiz.
4. **Iniciativa fora de cena** = eventos com `by` = NPC sem o PC presente ÷ dia de jogo; e **taxa de consequência** = quantas dessas iniciativas depois aparecem em cena ou no conhecimento do PC.
5. **Difusão** = para fatos marcados como notícia, fração de holders que os sabem após N dias (a curva de Park).
6. **Densidade e movimento da rede** = arestas de relação ÷ possíveis, e soma de |Δ relação| por sessão.
7. **Progresso de plano** = passos de plano concluídos, abandonados ou re-planejados por NPC por sessão (re-plano é sinal de reação, plano congelado é sinal de passividade).
8. **Taxa de "não"** = decisões de NPC que recusam, contrariam ou negociam um pedido do PC ÷ pedidos do PC a NPCs; serve de detector do viés cooperativo de Park e do "aceita tudo" do ChatRPG v1. Sem alvo fixo: comparar entre mesas.
9. **Impacto das escolhas** (CriticaLLM) = opções do menu escolhidas cujo turno gerou delta além do relógio ÷ opções escolhidas.
10. **Repetição** = similaridade (Jaccard de n-gramas, só biblioteca padrão) entre falas consecutivas do mesmo NPC e entre menus consecutivos.
11. **Sobrevivência de compromissos** (NCP-Bench) = turnos até a primeira contradição de um fato marcado como compromisso do fio.
12. **Juiz por cena (amostral)**: credibilidade e agência (HAMLET) e objetivo/segredo/relação (SOTOPIA) por NPC, 0–10, com a ressalva de que juízes LLM superestimam.

As métricas 1, 2, 4, 6, 7 e 9 são determinísticas e reproduzem a comparação Grok × Claude; a 8 precisa só de um rótulo `tipo_resposta` (aceita/recusa/negocia/ignora) no bloco de decisão.

### Gaps
- Nenhuma fonte define limiar "bom" para essas taxas em RPG; os números de Park e PIANO são de simulações sem jogador, não de mesas.
- Não encontrei estudo que valide métricas de log contra a experiência do jogador (por exemplo, correlação entre taxa de citação e imersão); Orchestrated Reality diz que nas escalas testadas a variância do juiz dominou e não reporta efeito.
- HAMLET, a survey de proatividade (EMNLP 2025) e o estudo de coerência de NPC (arXiv 2512.07388) foram vistos só por resumo de busca.
