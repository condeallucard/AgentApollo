# Diagnóstico de design: onde dói no Demiurgus (mesa `dante_silverhawk`)

Feito pelo Grok Bot, em 2026-10-28 (America/Fortaleza), para o Daniel colar no Claude Code.
Escopo: só leitura. Nada foi commitado, empurrado ou alterado no repositório.

> **Aviso de fontes (leia antes):** o `git pull --ff-only` foi **bloqueado** pela revisão automática de segurança e eu não contornei.
> Li o clone no HEAD local `149d267` (2026-10-28 15:26 -03), que pode estar atrás do `origin/mestre-grokbot`.
> O histórico da conversa com o Demiurgus (4794 mensagens) foi **amostrado** (~30 janelas de ~40 mensagens), não lido inteiro.
> Lista completa no fim ("Fontes acessadas / não acessadas").

Convenções: **[APROFUNDA n]** = aprofunda o item n da lista de 8 do Demiurgus
(numeração minha, ver nota abaixo).
**[NOVO]** = não estava na lista.
Nota: a lista do Demiurgus tinha 8 itens; eu a li assim: (1) ritmo e parada, (2) menu→side quests, (3) arcos que não fecham,
(4) oráculo fabricando drama, (5) extras com agenda/menu, (6) contador de mundo vivo forçando NPC, (7) social em prosa sem voz por NPC,
(8) economia/domínio sem renda, e "erro do GM/retcon por regra não lida + custo de contexto" como o 9º tema transversal.

---

## Resumo executivo: top 5 dores por impacto na cena

1. **Poder do Dante não tem "ficha de presença"** [NOVO]. O poder é só texto livre (`effect`); o schema exige `name/effect/discipline/stage` e nada mais.
   Cor, som, gesto, escala visível, limite e como os NPCs percebem estão espalhados em 4 lugares, e o mais rico (`gm/research/quincy_visual.md`) o GM só abre sob demanda
   e cobre só parte dos 22 poderes herdados. Pior: a regra de mesa diz que a liberação *contida* "tem a aparência da disciplina que o hospeda", ou seja, o Yhwach "literal" sai com cara de magia comum.
   Resultado: a cena do poder é o que o Demiurgus mais retcona (T018, T041/T043, T089–T092, T201, T218–T224).
2. **A auditoria acontece depois do texto, e a regra é lida tarde ou não é lida** [APROFUNDA 9]. 33 dos 235 turnos gravados são `meta.retcon` (14%), 52 turnos de jogo ficaram sem narração gravada (36 seguidos, T113–T150).
   O próprio Demiurgus escreveu no perfil: "não consigo ler arquivos pesados de forma confiável". Daniel (t250u, t288u): "falhando em persistente… não lendo as regras".
3. **Estado velho vira cena errada** [NOVO]: objetivo de NPC já resolvido (T228/T229, Greta e a sucessão), NPC fora da cena falando (T194/T197, Clara), saber de quem não ouviu (K1293, K1539…), dias de viagem errados (T163), fato inventado (T105, T174).
   O motor confere *formato*, mas não confere "este objetivo/saber/presença ainda é verdade?".
4. **Cena social vira prosa resumida e o menu vira decisão binária inflada** [APROFUNDA 7, 2]. T230 teve de ser refeito "com conversa" (errata T231; Daniel t226u e t273 pedindo mais diálogo).
   No último turno (T235), 3 das 5 opções são variações de "vai com Edric ou fica"; a média do menu é 4,7 opções × 78 caracteres.
5. **Ritmo e parada: o GM para onde o motor não manda e anda onde o jogador não pediu** [APROFUNDA 1, 3, 6]. t278u ("não invente arco doido do nada… veja como o mundo é formado no projeto"),
   t287u ("turno composto quem pede sou eu"), t205u ("Mas eu não já mandava as mensagens assim? Oxente, o que aconteceu"). Medição anterior no repo: sequências de 49 e 35 turnos sem fechar arco.

Resposta curta à pergunta do Daniel sobre referência visual: ver a seção "Narração de poderes do Dante (Yhwach)" e "Referência visual dos clipes".

---

## Parte A. Dores, com evidência e proposta

Formato de cada item: **Sintoma** (evidência) → **Causa provável no design** → **Proposta concreta** → **Onde mora o problema** (projeto / Grok Bot / os dois) → **Novo ou aprofunda**.

### D1. Poder sem especificação de presença (cor, som, gesto, limite, percepção)  [NOVO, ver seção B]
- **Sintoma.** Retcons de poder na mesa: T018 (som do poder "só Dante ouve" → todos na área ouvem), T041/T043 (Blut Vene visível ou não no golpe do Hugo; refeito com d20=20),
  T089–T092 (Feuer Bogen mapeado como Qual Kreis em vez de fogo), T201 (Dante "sentido como frio" → astro), T218–T224 (três "técnicas novas" de marco que já eram inatas do Yhwach).
  Daniel t25u pediu a aparência real dos poderes "para não ser toda hora coro e badala de sino"; t116u: "você então não entendeu os poderes Yhwach".
- **Causa.** (a) `HERITAGE_SCHEMA` só exige `name, effect, discipline, stage` (`engine/sm_rules.py`). (b) O mesmo poder aparece em duas fontes: `abilities.techniques[]` (6 "criadas:estilo_do_rei", com `mechanics`)
  e `abilities.heritage[]` (22, só texto), p.ex. "Flecha do Indicador" × "Heilig Pfeil", "Passo Hirenkyaku" × "Hirenkyaku". (c) Visual/som: DNA (3 linhas) + `quincy_visual.md` (6,6 KB, sob demanda, texto de wiki).
  (d) A regra *contida = aparência de magia comum* (`origins.json#heritage.release_stages.contida`) é boa para sigilo, mas sem campo de assinatura o GM não sabe o que mostra em cada estágio.
- **Proposta.** Campo `presenca` por poder herdado (esquema na seção B), validado pelo motor; `narration` passa a injetar só a assinatura do poder que o turno usa (não o arquivo todo); `cast --discipline heranca` imprime a linha de assinatura junto com o ⚙️.
  Aposentar a duplicata `techniques[]` × `heritage[]` (uma fonte só, com `alias`).
- **Onde mora.** Projeto.

### D2. Auditoria depois do texto; regra não lida; custo de contexto  [APROFUNDA 9]
- **Sintoma.** 33/235 turnos `meta.retcon`; 10 turnos com `event_amend`; 52 turnos de jogo sem narração gravada (T113–T150 contíguos, o motor passou a recusar com `NARRATIVE_MISSING`);
  treino mostrado e não gravado no arco do lacre verde (retcons T215–T219 de compensação; o repo fala em ~36 turnos de treino perdidos); t250u e t288u.
  Perfil do bot: "I can't reliably read heavy files… REPLACE, NEVER ACCUMULATE".
- **Causa.** O fluxo atual manda o GM *ler regras → narrar → gravar*. A leitura é opcional e invisível; a checagem (`turn add`) roda depois que o jogador já pode ter visto o texto.
  O mesmo checklist vive em 3 lugares (perfil do bot, `DEMIURGUS.md` §8, seção "Mestre" do DNA) → divergem.
- **Proposta.** Ver seção C: portão determinístico antes do envio + checklist de uma tela; um só dono por regra.
- **Onde mora.** Os dois. Projeto: regra espalhada. Grok Bot: resumo automático da conversa perde estilo e detalhe; leitura de arquivo grande é cara e pulada.

### D3. Estado velho vira erro (objetivo resolvido, presença, saber, fato inventado)  [NOVO]
- **Sintoma.** T228: Greta/Hugo "disputam herança" já resolvida em Wishiru (dia 19) → T229 retcon "corrigir T000228 e os objetivos velhos" (t272u). T194→T197: Clara "na sala de costura" quando estava no pátio.
  T170: K1293 gravado para Greta que não ouviu. T206: retirar K1539, K1214, K1227, K1228 ("seguiram erros já corrigidos"): um erro corrigido continua propagando saber errado.
  T163: "4 dias de estrada" × "o jogador leu poucos dias". T105: Hugo chamado "segundo filho". T174: "academia" do Hugo inventada.
- **Causa.** Objetivo de NPC (G1…) é texto sem `status`; saber derivado não aponta para o evento-fonte; fato fixo (📌) é lembrete, não bloqueio.
- **Proposta.**
  1. `goals[]` do NPC com `status: ativo|cumprido|abandonado` e `resolved_by: <evento/fato>`; aviso `NPC_GOAL_STALE` quando um turno cita objetivo cujo `resolved_by` existe.
  2. Retcon que retira um saber deve **cascatear**: `know … --derived_from <K>`; ao retirar K, o motor lista os derivados (evita o ciclo T170 → T206).
  3. `SCENE_PRESENCE`: quem fala/age precisa estar em `scene.present` ou ter entrada no turno (já existe `SPEAKER`/`SCENE_LOCATION_MISMATCH`; falta cobrir *nomes citados como presentes na narração*).
  4. Fatos fixos (📌) viram `lock`: o `turn add` recusa contradição literal (nome/parentesco/dias de viagem) em vez de só lembrar.
- **Onde mora.** Projeto.

### D4. Cena social em prosa resumida; voz por NPC; "mais conversa"  [APROFUNDA 7]
- **Sintoma.** Errata T231: "a cena saiu em prosa resumida, sem conversa; refeita no bloco de narração do DNA". Daniel t226u: "foi muita prosa, qualquer coisa você dá um corte, como livros dão, como animes em terceira pessoa dão… a nossa narração é uma mistura de livro interativo (RPG)/mangá (anime)". t14u: "ao longo da cena, não uma fala tudo de vez".
  Medida (minha): falas por turno com narração gravada, média 5,8–9,3 por faixa de 60 turnos; sem tendência clara, então não é erosão geral, e sim turnos específicos que o GM comprime (T230 era o treino dos três + chegada de Clara).
- **Causa.** Não há *gatilho* que diga "esta cena exige troca de falas". O DNA diz "cena com gente é diálogo", mas o turno composto e o treino coletivo empurram o GM a resumir. A voz por NPC está em prosa no DNA e na ficha (`voice`), não em amostras curtas citáveis.
- **Proposta.** (a) Campo `cena.tipo` (`ação`, `social`, `montagem`) no turno; `social` exige ≥ N falas de ≥ 2 falantes, auditado por contagem (✓ barato). `montagem` é permitido, mas só se Daniel pediu avançar ou o tempo é de treino, e vem marcada como corte (`— corte —`).
  (b) `voice_samples`: 2 falas curtas reais por NPC principal na ficha, injetadas pelo 🫂 (hoje o bloco 🫂 existe; falta a amostra).
- **Onde mora.** Projeto + estilo do modelo (Grok Bot tende a resumir quando o contexto aperta).

### D5. Menu: decisão binária inflada e ganchos novos  [APROFUNDA 2, 3]
- **Sintoma.** T235: opções 1, 2, 3, 5 são "ir/ficar" com Edric (opção 4 é o treino); média do menu nos 158 turnos com menu = 4,7 opções, 78 caracteres cada.
  Daniel t278u: "não invente arco doido do nada… Mushoku Tensei tem Guilda, tem governança de vila."
- **Causa.** O contrato exige "5+1 opções", então o GM preenche. Menu sai do estado (`narration_review.md` §8), mas "estado" inclui qualquer fio aberto, inclusive os que o próprio GM abriu.
- **Proposta.** Menu *de 3 a 5*, **uma por eixo de decisão** (`eixo: movimento | relação | fio | descanso`); o motor rejeita 2 opções com o mesmo `eixo`+`alvo` (`MENU_REDUNDANT`). Cada opção cita o `thread`/fato que a justifica (o motor rejeita opção sem fonte = `MENU_NO_SOURCE`).
  Isto fecha o item 2 sem proibir o jogador de escrever livre (a opção 6 continua).
- **Onde mora.** Projeto.

### D6. Ritmo e parada; turno composto; "avança até algo relevante"  [APROFUNDA 1, 6]
- **Sintoma.** t287u/t288u (turno composto só quando o Daniel manda 3–5 ações; fluxo "bem arquitetado" não seguido); t278u (avançar até o próximo ponto relevante); o turno composto do T000235 saiu por leitura errada da skill (achado do repo, `dev/achados_grokbot.md`, final do arquivo, ligado ao t287).
  Medição já no repo: `docs/research/grokbot_dante_arco.md` (sequências de 49 e 35 turnos sem fechar arco; decisões 🏠, 🚪, `SKIP_SHORT`, `THREAD_STALE`).
- **Causa.** O critério de parada é prosa ("decisão real de Dante"). Sem lista fechada do que conta como decisão real, o GM (a) para num extra, (b) pula sem pedido.
- **Proposta.** `stop_reason` obrigatório no turno com enum: `decisao_pc` (casa, feudo, poder, gente dele, relação), `risco_vida`, `fim_de_cena_pedido`, `jogador_pediu_avancar`, `tempo_vencido` (relógio de thread). Qualquer outro valor → `STOP_WEAK` (aviso).
  `composite_turn: true` só se `player_input` tem ≥ 3 ações (contagem por verbos/linhas; ou o campo `jogador_pediu_composto`), senão `COMPOSITE_UNASKED`.
- **Onde mora.** Os dois (a skill foi mal lida: Grok Bot; critério de parada: projeto).

### D7. Mecânica no texto: motivo de NPC no ⚙️, dado no fim, "feito casual"  [APROFUNDA 9]
- **Sintoma.** ⚙️ com motivo de NPC apesar da regra "⚙️ só número e regra" (o motivo não deve vazar no texto do jogador): T228 original ("Greta: o que ela mais quer…"), T230 original, T235 ("Edric decide pelo que quer: fechar o casamento com os Goldhart").
  Antes: `ROLLS_AT_END` (T000211), manipulação de NPC sem rolagem (T000210). Daniel t250u: "até a maneira de escrever, tem que ser também os dados de combates, todos os dados".
- **Causa.** O ⚙️ mistura "mecânica" com "decisão do NPC" (o 🫂/📜 pedem declarar a decisão, o jogador lê). Sem canal separado, o motivo cai no texto.
- **Proposta.** Separar no turno: `visivel.mecanica[]` (vai ao jogador) × `gm.npc_decisions[]` (só arquivo). O render para o jogador **só** imprime a primeira. Regex barato (`quer|objetivo|motivo|\(G\d+\)`) como `MECH_LEAKS_MOTIVE` (aviso).
- **Onde mora.** Projeto.

### D8. Economia e domínio sem renda recorrente  [APROFUNDA 8]
- **Sintoma.** t250u: "Dante tá pobre… ele não ganha renda mesmo sendo nobre". Ficha: `money: {copper: 5062}`, sem `income`. `dev/achados.md` ainda tem os 3 itens abertos do piloto j3 (instituição sem motor, economia do domínio sem granularidade, legitimidade sem governante). T000212: nobre sem renda.
- **Causa.** `rules/economy.json` e `domain.json` existem, mas o PC nobre não liga a nenhuma fonte de renda (mesada, tributo de feudo, salário de função). Falta o vínculo per capita (população × produtividade × taxa) e a despesa recorrente (salário de Mila/Otto/Hugo/guardas).
- **Proposta.** `income[]` e `upkeep[]` por entidade/domínio (`fonte`, `periodo`, `valor`, `desde`), e `time advance` liquida uma vez por período (comando `ledger`). O motor emite `INCOME_MISSING` quando um nobre com `fief_id` ou `allowance` não tem linha de renda.
  Parametrizar o per capita em `domain.json` (`yield_per_capita_by_economy`). O GM nunca inventa valores de mesada: lê do `ledger`.
- **Onde mora.** Projeto.

### D9. Extras que ganham agenda; oráculo que fabrica drama  [APROFUNDA 5, 4]
- **Sintoma.** Medições e avisos já no repo (`ORACLE_IS_CHECK/CHOICE/CERTAIN`, `NPC_STATIC`, leva 45, arco inflado); t278u. Eu não re-medi o oráculo turno a turno, então não trago número novo.
- **Causa e proposta (resumo).** Extra com `kind: extra` e `agenda: null` é bloqueado por regra (`EXTRA_AGENDA`); se virar recorrente (3 aparições), o motor pede promover a NPC com ficha e ganho de papel explícito (decisão do Daniel, não do GM). Oráculo só com `trigger: <dúvida da ação do PC>`; sem trigger, `ORACLE_UNTRIGGERED`.
- **Onde mora.** Projeto.

### D10. Instruções espalhadas e crescentes (3 canais) e "recados" pesados  [NOVO]
- **Sintoma.** O checklist por turno vive no perfil do bot, em `DEMIURGUS.md` §8 e na seção "Mestre" do DNA; o perfil já diz "REPLACE, NEVER ACCUMULATE" (t274/t275) por causa disso.
  Cada "Recado do Dev" tem 6–9 pontos longos (t97u, t171u) para um agente que declara não ler arquivo pesado.
- **Proposta.** (a) Um dono por regra: o DNA guarda *estilo*; o motor guarda *bloqueio*; o perfil só aponta para os dois. (b) Recado vira arquivo de patch com checkboxes (`dev/recados/<n>.md`) que o motor verifica (`validate --recado n`) em vez de pedir ao GM para "lembrar".
  (c) Orçamento por arquivo checado no `validate` (`DNA ≤ 7 KB`, `§8 = 1 linha`) para a regra de "substituir, não acumular" ser mecânica.
- **Onde mora.** Os dois.

### D11. Decisões do Daniel que mudam regra no meio da cena  [NOVO, menor]
- **Sintoma.** Várias levas nasceram de decisões pontuais do Daniel (t139u Blut Vene, t116u Schrift×Quincy, t262/t268 herança, TR0001–TR0007), às vezes revertendo turnos já jogados (T018, T182/183, T221–T224).
  Isso é saudável (o Daniel é o autor), mas gera retcons que não são "erro do GM".
- **Proposta.** Distinguir no registro: `retcon.kind: erro_gm | mudanca_de_regra | pedido_do_jogador` (o motor conta separado). Assim o número "33 de 235" fica limpo e o GM não é culpado por mudança de design. Classificação aproximada minha dos 33: ~9 poder/magia/visual; ~6 treino não gravado; ~6 saber/presença; ~4 marco/técnica Yhwach; ~4 fato inventado ou dado errado; ~2 objetivo velho/prosa; o resto são ajustes de regra de mesa. Não todos são erro do GM.
- **Onde mora.** Projeto.

### D12. Resumo automático da conversa apaga estilo e detalhe  [Específico do Grok Bot]
- **Sintoma.** Perfil: "when this chat is auto-summarized, the disk is the only truth"; ordem de retomada de 4 passos; recap atual do motor tem 16,9 KB (medido hoje) e já foi citado como ~27,7 KB em medições anteriores do repo.
- **Proposta.** Mantida do lado do projeto (o que o motor entrega no `retomar` deve ser curto, em ordem: 1 estado agora, 2 regras do turno, 3 vozes, 4 poderes em uso); do lado do Grok Bot, é limite da plataforma, sem remédio do repo. Não resolver por mais texto nas instruções.
- **Onde mora.** Grok Bot (plataforma) + projeto (tamanho do recap).

---

## Parte B. Narração de poderes do Dante (Yhwach)

### B1. O que falha hoje (com evidência)
1. **Aparência.** A paleta é "tudo azul-branco; preto só no Schatten; vermelho só nos olhos do Todo-Poderoso; Blut Vene invisível em repouso" (DNA, "Poder Quincy na cena"). A correção do t27u (Sankt Altar azul) mostra como o jogador, e não a ficha, é quem sustenta o canônico.
   `quincy_visual.md` **diz de si mesmo**: "Sem vídeo: descrições textuais das wikis". Então a resposta honesta à pergunta do Daniel é que **não existe hoje nenhuma referência derivada de clipe** no projeto.
2. **Som.** Duas versões: `origins.json#heritage.sound` ("volume pela escala… variedade por tipo e escala") e o DNA ("um degrau abaixo em treino"; escada de 5 degraus). Duas regras com redações diferentes para o mesmo fato, e o T018 mostra que isso já custou um retcon.
3. **Estágio contido sem assinatura.** `contida` = "aparência da disciplina que o hospeda… quem vê não vê anomalia". Para uma mesa em que o Daniel quer o Yhwach "literal", isso precisa de um *resíduo* mínimo (o que o Dante nota e os outros não notam), senão tudo vira "magia comum".
4. **Escala em pessoas, não em ambiente.** Já registrado (leva 45): efeitos de ambiente inventados ("chão do pátio… vento mudou de lado") para vender poder. A escala deve aparecer na reação dos outros e no custo, não na cenografia.
5. **Técnica nova × inato.** TR0006/TR0007 e t262/t268: o GM vendeu como "técnica nova de marco" o que já é inato do Yhwach; foram necessários 4 turnos de retcon (T221–T224).
6. **Cobertura.** Dos 22 poderes de `abilities.heritage`, ao menos 8 (Coleta de Mana Pura, Schatten, Solidificação, Heizen, Chamas Azuis, Onda Concussiva, Seele Schneider, Dou a mim mesmo) **não aparecem** em `quincy_visual.md` (checagem por nome, a confirmar a olho). Os 6 `techniques[]` do Estilo do Rei duplicam entradas da herança.
7. **Carga.** O Demiurgus lê o DNA (7,2 KB) e, para a assinatura visual, precisa abrir outro arquivo de 6,6 KB; o perfil dele diz que não lê arquivo pesado de forma confiável. Ou seja, o dado certo existe mas não chega no momento do golpe.

### B2. Dados estruturados que faltam: "ficha de poder" por poder herdado
Proposta de campo `presenca` (JSON), validado pelo motor, e injetado em cada `cast`:

```json
{
  "name": "Heilig Pfeil",
  "presenca": {
    "gatilho": "dedo estendido; sem arco; sem nome dito se for 'contida'",
    "custo": "mana (rank da herança × multiplicador do estágio); sem custo físico",
    "escala": { "contida": "...", "inicial": "...", "total": "..." },
    "assinatura_visual": { "cor": "azul-branco", "forma": "...", "tamanho": "...", "residuo": "..." },
    "assinatura_sonora": { "contida": "silêncio", "inicial": "assobio/estalo", "grande": "fragmento de hino" },
    "movimento": { "antecipacao": "...", "impacto": "...", "recuperacao": "..." },
    "limites": ["não liga com Blut Arterie no mesmo membro (exceção da ficha: sim)", "..."],
    "como_npcs_percebem": { "leigo": "...", "mago": "lê mana (Passo Hirenkyaku: counter)", "Quincy": "Wissen/TR0002" },
    "fonte": { "canone": "Bleach cap./ep.", "clipe": "<preencher pelos clipes>", "mesa": "TR000x" }
  }
}
```
Campos mínimos (cheios, não opcionais): `gatilho`, `assinatura_visual.cor/forma`, `assinatura_sonora` por estágio, `limites`, `como_npcs_percebem`, `fonte`. Os de movimento (`antecipacao/impacto/recuperacao`) são o que os clipes mais podem dar.
Regras do motor associadas (deterministas): `POWER_NO_SIGNATURE` se `cast` usar poder sem `presenca`; `POWER_COLOR` se a narração do turno citar cor proibida para o poder (regex simples sobre a paleta); `POWER_SOUND_TIER` se o som declarado excede a escala do estágio.

### B3. Narração: ordem curta para o GM (checklist de uma tela, por poder usado)
1. Nome ditado só se o gatilho pede (senão silêncio, ver `presenca.gatilho`).
2. **Antecipação** (1 frase: o que o corpo/ar faz antes), **impacto** (1 frase: o que o alvo sente), **resíduo** (1 frase: o que fica; não é ambiente inventado).
3. Reação de uma pessoa específica (ver `como_npcs_percebem`), nunca "o ar mudou".
4. Cor e som dentro da escada do estágio. Quem está fora da área não ouve.
5. ⚙️ com o custo e o estágio; o motivo do NPC nunca no ⚙️.

### B4. Referência visual dos clipes

> **Regra geral desta seção:** tudo aqui é referência **visual e sonora** do anime. Se a campanha já mudou um poder (como o Auswählen), vale a versão da campanha para mecânica, custo e conhecimento dos NPCs. O clipe nunca serve para desfazer algo já jogado.

> Fonte: análise visual e de áudio dos dois clipes que o Daniel anexou (Bleach TYBW, 28/10/2026). É **o que aparece no clipe**; trechos incertos estão marcados. Serve de referência de narração, não de canon mecânico.

**Clipe 1. Sankt Bogen (≈20 s)**
- 0:00–0:04: Yhwach cai de cabeça num céu claro, com um arco azul de energia do tamanho do corpo, e dispara **uma** flecha reta para cima, rumo à estratosfera azul-escura.
- 0:05–0:07: acima de uma camada grossa de nuvens, surge um **arco horizontal colossal**, do tamanho de uma cidade ou mais, com **4 flechas gigantes** na corda.
- 0:08–0:11: as flechas descem rasgando o céu. Têm textura de **cristal ou gelo serrilhado, cheio de estrelas e estalos**. Yhwach cai **calmo ao lado de uma delas** e vira um pontinho perto da haste, que é do tamanho de um arranha-céu.
- 0:12–0:15: uma flecha atinge o oponente (um homem careca e barbudo, que olha para cima surpreso) num clarão azul e branco.
- 0:16–0:20: a tela fica branca e aparece um traço preto diagonal com líquido vermelho. Parece transição de cena, não efeito do golpe.
- **Som:** zumbido agudo do arco de mão, **estrondo grave** quando o arco do céu surge, **rugido de queda** das flechas e coro sinfônico "divino". Fala: grunhido e algo como "I shall give myself a voice!" (transcrição incerta), depois o grito "**Sankt Bogen!**".
- **Postura:** feroz ao falar e **impassível na queda**, como quem assiste à própria obra sem esforço.

**Clipe 2. Sankt Zwinger (≈9 s)**
- 0:00–0:01: silhueta de uma mão estendida contra chamas laranja.
- 0:01–0:02: plano de cima. Yhwach está no centro de um **círculo mágico geométrico azul** no chão, de uns 15 a 30 m (estimativa), com a borda cercada por anel de fogo.
- 0:03–0:05: **pilares de energia azul** sobem da borda do círculo.
- 0:06–0:09: os pilares se solidificam numa **paliçada curva de cruzes Quincy gigantes e interligadas**, com vários andares, como a parede de uma catedral. Yhwach fica na base, **de braços abertos**, como um regente.
- **Som:** fogo crepitando, **tilintar vítreo** quando o círculo aparece, **zumbido elétrico agudo e contínuo** enquanto as cruzes se formam e coro operático em crescendo. Fala: "**Kirchenlied…**" e depois "**Sankt Zwinger!**". O título do vídeo diz "Swinger", mas o falado é "Zwinger".

**O que vende o "esmagador" (para a narração copiar)**
1. **Salto de escala:** um gesto humano (uma flecha, abrir os braços) vira um evento de céu ou de arquitetura.
2. **Calma do Yhwach:** nenhum esforço visível. O peso do golpe está no mundo, não no corpo dele.
3. **Ordem contra caos:** o azul geométrico e preciso se impõe ao fogo e ao céu. Ele **dita o espaço**, não só ataca.
4. **Planos de escala:** o personagem pequeno em primeiro plano contra o construto gigante. Na prosa, isso vira comparar com uma referência (torre, nuvem, catedral).
5. **Invocação falada:** nome do golpe dito em voz alta, às vezes com um prelúdio ("Kirchenlied").

| Clipe | Poder/golpe | Tempo | Antecipação | Impacto | Resíduo | Som | Cor | Reação de quem vê | Vira regra? |
|---|---|---|---|---|---|---|---|---|---|
| 1 | Sankt Bogen | 0:00–0:15 | Uma flecha para cima; arco colossal se forma acima das nuvens | 4 flechas do tamanho de arranha-céus descem; clarão azul-branco no alvo | (não mostrado; a tela branqueia) | Zumbido, estrondo grave, rugido de queda, coro divino, grito do nome | Azul-ciano neon, branco, céu azul | Alvo olha para cima surpreso | Sugestão: `presenca.escala` por estágio e "calma do usuário" como assinatura |
| 2 | Sankt Zwinger (Kirchenlied) | 0:00–0:09 | Mão contra o fogo; círculo geométrico azul no chão | Pilares sobem e viram muralha de cruzes Quincy | Estrutura fica de pé (fortaleza ou santuário) | Tilintar vítreo, zumbido elétrico, coro operático, "Kirchenlied… Sankt Zwinger!" | Azul elétrico contra laranja e vermelho | (não visível) | Sugestão: tipo "construto de área" que muda o terreno da cena |

**Lote 2 (4 clipes anexados pelo Daniel, 28/10/2026)**

**Clipe 3. Sankt Altar (≈20 s)**
- 0:00: braço direito estendido com a palma aberta. **Cinco chamas azuis pequenas** flutuam em círculo sobre a palma.
- 0:08: ele ergue a mão para o céu e se forma acima dele um **brasão azul horizontal**, com um círculo central ligado a cinco pontas (pentáculo Quincy), de vários metros.
- 0:10: o brasão se expande e **despeja uma sombra negra** de cima para baixo, engolindo o oponente. Depois se estilhaça em partículas.
- 0:13: a mão e o braço ficam envoltos numa aura de **fogo azul misturado com sombra preta**, e ele **fecha os dedos como quem agarra o poder roubado**.
- 0:20: o oponente aparece preso num **pilar de energia azul e preta** de mais de 5 m.
- **Fala (legenda):** "Then I shall steal your power! Not with something without a name, but with my own power! Sankt Altar! Your 'black' has become my own power…"
- **Som:** zumbido agudo, tilintar de cristal se quebrando, **whoosh grave e trovejante** quando a sombra cai, crepitar de fogo e orquestra de metais sombria.
- **Postura:** arrogante e zombeteiro, com sorriso de canto e **olhos ciano brilhando**. O oponente fica em choque.
- **Para a mesa:** um gesto com uma mão só tira o poder do alvo, a sombra cai **na vertical e não dá para desviar**, e o azul divino se mistura com o preto roubado.

**Clipe 4. Licht Regen do Uryu (≈16 s), referência de flecha Quincy, não do Yhwach**
- O arco nasce como uma **teia geométrica de luz** que depois vira um arco sólido. Ele salta, dispara de cabeça para baixo no ar, e uma **chuva contínua de flechas de luz** gera dezenas de explosões azuis de alguns metros e deixa poças de energia no chão.
- **Som:** corda tensionando, assobios e zaps em alta velocidade, explosões sobrepostas e rock eletrônico.
- **Para a mesa:** serve só para a física da flecha Quincy (rastro de luz sólida, impacto que explode, resíduo brilhante). **Diferença importante, segundo o Daniel:** o Yhwach solta o Heilig Pfeil **pelo dedo, sem arco**. O arco é opcional para ele, então a narração não deve exigir arco.

**Clipe 5. Encantamento e Auswählen (≈1:35)**
- 0:00: ajoelhado, com a mão perto do chão, ele fala.
- 0:17: forma na mão uma **esfera azul com núcleo preto**, e **partículas como cinza caem para cima** em volta dele.
- 0:19: esmaga a esfera. Close no rosto e nos olhos durante um **encantamento longo e litúrgico**.
- 0:33: empurra a palma para a frente e vem um clarão que toma a tela.
- 0:40: no céu, um **anel azul colossal**, do tamanho de uma cidade, com **cinco discos** pairando embaixo.
- 0:49: diz só "**Auswählen.**"
- 0:51: uma **cachoeira de luz** desce do anel.
- 0:53: **pilares de luz** caem do céu em soldados **escolhidos um a um**, num campo distante.
- 1:05: as vítimas entram em pânico enquanto o poder é **puxado para cima**.
- 1:33: um pilar gigante engole a área.
- **Encantamento (legenda):** "Raise them! Silver emblems, ashen meadows, circular path buried in light. Eye of agate, tongue of gold, skull cup, coffin of Adnyeus. The object we raise is your heart." Antes disso, ele diz que mil anos não bastaram para o arrependimento deles.
- **Reação das vítimas:** "What is that light?", "Run!", "My wings…", "Is it taking away our powers…?", "Could it be the power in their souls that is being sucked up?"
- **Som:** coro gótico em crescendo, ronco grave e **zumbido contínuo como cachoeira**.
- **⚠️ CANON DA CAMPANHA PREVALECE (Daniel, 28/10/2026):** no AgentApolo o Auswählen **foi alterado**. Quem virou Quincy na campanha **já sabe** que isso pode acontecer. A descrição do clipe vale **só como referência visual** (anel, pilares de luz, cinza subindo, som). **Não** muda o que os NPCs sabem nem a mecânica já definida na campanha, e o Demiurgus **não deve narrar Quincy da campanha surpresos ou sem entender** o Auswählen. A reação de "não entender a luz" serve apenas para quem **não** é Quincy da campanha. Em qualquer conflito, vale o que está nos arquivos da campanha, não o anime.
- **Para a mesa:** a seleção é **à distância e individual** (ele escolhe quem perde o poder). A luz é bonita, e por isso aterroriza. A cinza sobe ao contrário. **As vítimas não entendem o que está acontecendo**, um ótimo gancho para a percepção dos NPCs.

**Clipe 6. Blut Vene Aufheben contra o Teppusatsu do Ichibei (≈18 s)**
- 0:04–0:06: firme, com os braços levemente erguidos, ele faz brotar do chão uma **cúpula azul de 3 a 4 m** com **padrão de veias**.
- 0:11–0:13: um **dragão de fogo dourado** de 5 a 10 m bate na cúpula. A cúpula **estilhaça como vidro grosso**, mas **anula o fogo**.
- 0:16–0:17: ele atravessa a fumaça num **deslocamento instantâneo** e **agarra o gigante pelo pescoço**.
- **Falas:** "Blut Vene Aufheben!" (Yhwach) e "Secret Hado Number 3: Teppusatsu!" (Ichibei).
- **Som:** chime, som cristalino de manifestação, rugido do dragão, estrondo, vidro quebrando e whoosh do avanço.
- **Para a mesa:** a defesa é **seguida de contra-ataque físico na mesma batida**, o padrão de veia identifica o Blut, e ele **não recua um passo**.

| Clipe | Poder/golpe | Tempo | Antecipação | Impacto | Resíduo | Som | Cor | Reação de quem vê | Vira regra? |
|---|---|---|---|---|---|---|---|---|---|
| 3 | Sankt Altar | 0:00–0:20 | 5 chamas na palma; brasão de 5 pontas no céu | Sombra cai na vertical e engole o alvo; poder roubado | Braço em fogo azul e preto; pilar prende o alvo | Zumbido, cristal quebrando, whoosh trovejante | Ciano e preto | Choque, impotência | Sugestão: roubo de poder tem "assinatura preta" visível no braço depois |
| 4 | Licht Regen (Uryu) | 0:00–0:16 | Arco nasce como teia de luz | Chuva de flechas explosivas | Crateras e poças brilhantes | Corda, zaps, explosões | Ciano, noite | Inimigos sem reação | Sugestão: física da flecha Quincy; **Yhwach dispensa o arco (dedo)** |
| 5 | Encantamento + Auswählen | 0:00–1:35 | Esfera azul com núcleo preto, cinza subindo, encantamento | Pilares de luz em alvos escolhidos | Poder puxado para cima, pilar final | Coro, cachoeira de luz | Azul-espaço e ciano | Pânico, sem entender | Sugestão: só visual. **Mecânica e conhecimento seguem o canon da campanha** (Auswählen alterado; Quincy da campanha já sabem) |
| 6 | Blut Vene Aufheben | 0:04–0:17 | Braços levemente erguidos | Cúpula de veias anula o dragão de fogo | Cúpula estilhaça; avanço instantâneo | Chime, vidro, whoosh | Azul contra dourado | Oponente pego de surpresa | Sugestão: defesa e contra-ataque na mesma batida |

**Padrões que aparecem em vários clipes (candidatos a assinatura fixa do Dante)**
- **Esforço zero:** gesto de uma mão ou braços abertos, rosto calmo ou zombeteiro.
- **Geometria azul** (cruz, pentáculo de 5 pontas, anel com 5 discos) **contra um elemento caótico** (fogo, sombra, céu).
- **O preto dentro do azul** quando há roubo ou absorção de poder.
- **Vertical do céu para baixo:** Bogen, Altar e Auswählen caem de cima.
- **Som diegético recorrente:** zumbido agudo, tilintar ou estilhaço cristalino, whoosh grave. O coro é trilha do anime.
- **Olhos ciano brilhando** nos closes.

> **Atenção de design:** o Daniel já reclamou (t25u) de "toda hora coro e badala de sino". O coro dos clipes é **trilha do anime**, não algo que os NPCs ouvem. Na mesa, o som do poder deve ser o diegético (zumbido, tilintar vítreo, estrondo), e o coro, no máximo, uma metáfora rara.

---

## Parte C. Loop de auditoria pré-envio (Demiurgus só lê, audita e corrige antes de mandar)

### C1. Princípio
O Daniel já decidiu que o Demiurgus deve **auditar antes**, não enviar errado e corrigir depois. O desenho precisa de um **portão** em que nada vai ao jogador antes de passar no motor.
Hoje o `turn add` já roda a auditoria de narração, mas o jogador pode receber o texto antes ou sem ela (T113–T150 sem narração gravada). O portão fecha isso.

### C2. Ordem proposta (do mais barato ao mais caro)
1. **Ler (uma vez, no início do turno):** `python3 -m engine retomar` → uma tela de "estado agora" (cena, presentes, relógio, objetivos ativos, poderes em uso). Sem ler arquivo solto.
2. **Rascunho** da narração em arquivo (`turns/_draft.md`), ainda sem enviar.
3. **Portão determinístico** `python3 -m engine gate dante_silverhawk --draft turns/_draft.md` (novo comando, 100% motor, sem LLM). Falha dura impede o envio; aviso vai para a lista.
4. **Checklist LLM de uma tela** (só *lista*, não reescreve, para não achatar o estilo; ver CriticaLLM/Self-Refine no repo).
5. **Corrigir só o que apareceu**, regrava o rascunho, repete 3 (máx. 2 voltas).
6. **Enviar** e só então `turn apply`. Qualquer erro após o envio vira `retcon.kind` classificado (D11).

### C3. O que vai para o motor (determinístico) e o que fica em arquivo curto
| Item | Motor (bloqueia) | Arquivo curto (lembra) |
|---|---|---|
| Narração gravada antes do envio (`NARRATIVE_MISSING`) | ✔ já existe | — |
| Dados no ponto da cena (`ROLLS_AT_END`, `ROLLS_UNSHOWN`) | ✔ já existe | — |
| Falantes e nomes na cena (`SPEAKER`, `NAME_UNREGISTERED`, `SCENE_LOCATION_MISMATCH`) | ✔ já existe | — |
| Idioma 🗣️ | ✔ já existe | — |
| Treino/rotina gravado (`TRAINING_WEEK_DUE`) | ✔ já existe | — |
| Objetivo de NPC já cumprido (D3) | ✔ novo `NPC_GOAL_STALE` | "confira se a história já resolveu" |
| Saber derivado de saber retirado (D3) | ✔ novo `derived_from` | — |
| Fato fixo 📌 contradito (nomes, parentesco, dias) | ✔ novo `FIXED_FACT_CONTRADICTED` | — |
| Motivo de NPC no ⚙️ (D7) | ✔ novo `MECH_LEAKS_MOTIVE` | "⚙️ só número e regra" |
| Menu: eixos repetidos / sem fonte (D5) | ✔ novo `MENU_REDUNDANT`, `MENU_NO_SOURCE` | "menu sai do estado" |
| Turno composto não pedido (D6) | ✔ novo `COMPOSITE_UNASKED` | — |
| Parada fraca (D6) | ✔ novo `STOP_WEAK` (aviso) | — |
| Poder sem assinatura/cor/som fora da escala (B2) | ✔ novo `POWER_*` | "antecipação, impacto, resíduo" |
| Cena social com poucas falas (D4) | ✔ novo `SOCIAL_THIN` (aviso) | "mais conversa; corte como livro/anime" |
| Tom, voz do NPC, ritmo, não resumir sentimento | ✘ (julgamento) | DNA curto + `voice_samples` |
| Escolha de marco (atributo × melhoria do Fragmento) | ✘ | uma linha do TR0006 |

### C4. Como reduzir a carga do Demiurgus
- **Um arquivo de regras por tela, não por tema.** O `retomar` entrega "estado agora + regras que o turno vai tocar" (poderes em uso, NPCs presentes com `voice_samples`, objetivos ativos, fatos 📌 relevantes); o resto fica atrás de comando (`canon get`).
- **Menos prosa, mais campo.** Cada regra em linha de checklist com código (`D7`, `POWER_COLOR`), em vez de parágrafo no DNA; o código aponta para o arquivo longo só se houver falha.
- **Uma regra, um dono** (D10): estilo no DNA, bloqueio no motor, perfil só aponta.
- **Orçamento mecânico** de arquivos (D10) para a regra "substituir, não acumular" não depender de disciplina.
- **Não pedir ao LLM para fazer o que o motor faz.** Presença, ordem de rolagem, idioma, fatos fixos, treino: tudo no portão. O LLM fica com o que é julgamento (voz, ritmo, escala narrativa).
- **Pré-voo para turno composto** (D6): o jogador pede, o motor valida `composite_turn`; o Demiurgus não decide.
- **Risco a vigiar:** auditoria demais pode "engessar" a cena (CriticaLLM/Self-Refine alertam); por isso o passo 4 *lista* e não reescreve, e `POWER_*`/`SOCIAL_THIN` são **avisos**, não bloqueios.

### C5. Limites do desenho (honestidade)
- Eu não medi custo em tokens do portão; a ideia é substituir leituras de arquivo por uma saída de motor curta, mas isso precisa ser testado.
- O `gate` não existe hoje: todas as regras marcadas "novo" são **propostas**. As marcadas "já existe" estão em `engine/` e em `dev/ooc-pendente.md` (levas 40–47).
- Parte do problema não é design e sim comportamento do modelo na plataforma (ler arquivo pesado, resumir); o portão reduz o dano, não elimina a causa.

---

## Parte D. O que eu NÃO consegui confirmar

- Se o `origin/mestre-grokbot` tem commits depois do `149d267` (o `git pull` foi bloqueado).
- Se os 22 poderes herdados têm cobertura visual completa: fiz só checagem por nome em `quincy_visual.md`.
- O conteúdo dos "dois vídeos" que o Chief está filtrando (o Demiurgus citou isso na última resposta que li): não os vi.
- Qualidade da narração de poder em cada turno: li o texto de uns turnos e os retcons, não os 116 turnos narrados.
- Se existe carga extra por skill/regra de plataforma do Grok Bot fora do repo.

## Fontes acessadas / não acessadas

**Acessadas (somente leitura):** `hosts/grokbot/DEMIURGUS.md`; `dev/achados.md`; `dev/achados_grokbot.md` (quase todo); `dev/ooc-pendente.md`; `docs/research/grokbot_dante_arco.md`, `grokbot_dante_t86_t93.md`;
`campaigns/dante_silverhawk/{memory/narration_dna.md, gm/research/quincy_visual.md, world/table_rules.json, entities/characters/pc_dante.json, RETOMAR.md, turns/T000001–T000235.json}`;
`universes/mushoku_tensei/rules/origins.json` (heritage); `engine/sm_rules.py` (HERITAGE_SCHEMA); saída de `python3 -m engine recap dante_silverhawk` (somente leitura);
histórico da conversa do Demiurgus via ReadTranscript, **amostrado** (≈ 30 janelas de ~40 mensagens, posições ~200 a ~4793; mensagens do Daniel com tag [tNNNu] usadas como evidência, citadas em trechos curtos).

**Não acessadas / limitações:** `git pull` (bloqueado, HEAD `149d267`); histórico completo (4794 mensagens; ~30 janelas lidas, cerca de 1/4); os dois vídeos do Chief; clipes do Daniel (ainda não enviados); `docs/research/grokbot_dante_t111_t146.md` e outros t1xx só lidos de relance; `docs/research/profundidade_*` não lidos neste trabalho; `gm/*.md` do projeto lidos por tamanho, não linha a linha.
