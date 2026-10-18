# Notas do GM: Sessão Zero `dante_silverhawk` (só para o GM)

> Acompanha `dev/grokbot_sessao0_proposta.md`. Nada foi criado: nenhum `engine new`, `turn new` ou `apply`, nenhuma edição fora destes dois arquivos. `campaigns/klein_caelwyn` foi só lido, para não repetir o patrono (lá é `npc_apeiron`, "Apeiron, o Ilimitado", domínio o Vazio e o infinito, presença `presente`). `campaigns/demo_roa` não foi aberto.

## 1. De onde sai cada número

| Item da proposta | Regra |
|---|---|
| Formato (1 mensagem, erro para cima, ≤4 perguntas) | `gm/character_creation.md` §2; `rules/origins.json#character_creation_steps.express_rule` |
| Pergunta do caminho alma × inspirada | `gm/character_creation.md` §2 (personagem de obra real); `rules/origins.json#existing_character_paths` (+ `soul_echo.kinds`) |
| Antecedente, perfil e domínios → perícias | SM §5-A item 7 (`source/…SISTEMA_MESTRE_v7.md` l.520–555); `docs/state_format.md` l.51; perícias em `rules/checks.json#skills` (persuasao, intuicao, conhecimento, intimidacao, percepcao, vontade) |
| "Beleza se compra nos atributos" → CAR | SM §5-A item 7 d (l.544–547) |
| Overpower = atributos, marcos, Touki e bênçãos com `mechanics` | `gm/character_creation.md` §2 item 3; postura em SM XI-1 (l.3955–4030) |
| FOR/AGI/VIT 20, Touki Refinado nato | `rules/origins.json#traits.origin_blessings.major.corpo_de_lenda`; SM l.4233–4236 |
| Touki Refinado +4 FOR/AGI/VIT | `rules/swordsmanship.json#touki.levels.refinado`; o engine soma em `engine/rules.py:165` (`effective_attribute`) |
| CON +4 e CAR +4 dos traços Supremos | vocabulário `mechanics.<ATR>` (`rules/swordsmanship.json#technique_mechanics.vocabulary`); precedente na ficha Klein (`CAR: 4`, `CON: 4`) |
| CA +5 do Vislumbre | teto do `olho_previsao` (`rules/origins.json#traits.magic_eyes`, `ac_max: 5`); o engine lê `mechanics.ac` em `engine/validate.py:312–316` |
| Modificador | `rules/attributes.json#modifier` (floor((v−10)/2)) |
| PV 28 pela fórmula → 300 | `rules/attributes.json#derived.hp_max` + `rank_floor.rei = 300`; o engine confere em `engine/validate.py:294–305` |
| CA 22 (rev. 2) | `rules/attributes.json#derived.ac`: escola própria = 0, porque o engine lê `schools.get(school)` e escola fora do catálogo dá `{}` (`engine/validate.py:308`) |
| Iniciativa +11 (rev. 2) | `rules/attributes.json#derived.initiative`; o engine soma `mechanics.initiative` das técnicas em `engine/checks.py:651–655` (+2 Passo Hirenkyaku, +2 Leitura) |
| Velocidade 3× e 50× | `rules/attributes.json#speed_by_band` (AGI 25 = faixa 3 → ×3; +2 faixas pelo `speed_band` → faixa 5 → ×50) |
| Mana 4000, sem ocupar Suprema | `rules/origins.json#origins.reincarnated.package.fator_laplace` + `slot_rule`; `rules/magic.json#mana_categories.calamidade` |
| Custo ×0,5 | `rules/origins.json#origins.heritage.cost_reduction` (`heritage_cost_multiplier`, 0<m≤1) |
| Blut Vene / Blut Arterie | `#origins.heritage.body_and_barrier.always_on_barrier` e `.heritage_strike` |
| Estágios contida / inicial / total | `#origins.heritage.release_stages`; trava `RELEASE_UNLOCK` em `engine/apply.py:756–771` |
| Ranks Rei/Santo; Avançado em Água e Desintoxicação | `rules/ranks.json#order`; Mestre de Todas as Artes em `#origin_blessings.supreme`; precedente Klein (barreira rei, demais santo) |
| Pressão de mana | `rules/combat.json#mana_pressure` |
| Supremas conceituais com uma limitação | `#origin_blessings.supreme.poder_conceitual_heranca`; `tiers.supreme` ("uma OU MAIS por PC") |
| Bênçãos | `#origin_blessings.major/minor` (corpo_de_lenda, avaliacao, crescimento_acelerado, protecao_do_patrono, bolso_do_viajante; sono_do_justo como compensação) |
| Maldição e compensação | `#traits.curses.compensation` (+2 atributo ou dom menor) |
| Patrono: campos e diais | `gm/patron.md`; `#patron.dials`, `#patron.knows` (não conhece o futuro) |
| Asura, concubinato, Wishiru | `engine canon get` em `cult_casamento`, `cult_intimidade`, `cult_nobreza_asura`, `loc_asura`, `loc_wishiru`, `org_casas_greyrat`; `rules/social.json#marriage_and_family.customs.asura_nobreza` |
| Casa nova com soberania | `rules/social.json#nobility.new_house_rule` (Silverhawk: vassala dos Eurus Greyrat, que respondem à coroa) |
| Nome | `cult_nomes`: nome + casa no padrão COR+ANIMAL (Silver+hawk); Edric (Isolde, renomeada pelo usuário, está nos exemplos de Shirone/sul) estão nos exemplos de Asura |
| Conteúdo (consortes adultas, consentimento) | `policies/content.md` §1.2–1.3; `rules/social.json#romance` ("interesse é conquistado") |
| Obra × projeto | `adaptation/obra_original.json`: sem Hitogami; o padrão `orsted` é bloqueado, por isso o Deus Dragão aparece **sem nome** e o Portão do Dragão vai marcado como *obra* |

**Feitos casuais pendentes:** FOR, AGI, VIT, CON e CAR ficam ≥21 (faixa 3). Cada um precisa de 2–3 imagens em `stats.casual_feats` no turno de criação (`rules/attributes.json#casual_feats`; aviso `CASUAL_FEATS_MISSING`). Ainda não foram escritas.

## 2. Pesquisa da obra-fonte
- **Fonte:** Bleach Wiki (`bleach.fandom.com/wiki/Yhwach`, via WebFetch).
- **Confirmado no cânone:**
  - Distribuição da alma: cura pelo toque, o fragmento volta na morte, a vida de quem recebe encurta.
  - Schrift dado pelo sangue em ritual.
  - Auswählen, mortal para os fracos.
  - The Almighty: precognição em "grãos de areia", alteração do futuro, adaptação a todo poder que conhece; 2 e depois 3 pupilas; não prevê Mimihagi.
  - Selamento 900/90/9 (Kaiser Gesang).
  - Troca noturna de poder com Haschwalth.
  - Blut Vene, Arterie e Anhaben (que consome); Vene e Arterie não funcionam ao mesmo tempo.
  - Heilig Pfeil do dedo e Erobern; Sankt Bogen; Espada Larga de Reishi.
  - Qual Kreis; Kirchenlied: Sankt Zwinger; Sankt Altar; Chamas Azuis; força concussiva; Hirenkyaku; sombras (Schatten).
  - Espadachim mestre, 2,00 m.
  - Ponto canônico importante: ele **não absorve reishi naturalmente**. O poder inato dele é DAR, e ele acumula retomando.
- **Suposições marcadas na proposta:**
  - Seele Schneider e Vollständig não são do Yhwach no cânone.
  - "Gebet" (citado no pedido) não achei como técnica do Yhwach e ficou de fora.
  - A versão "rei bom" e a "Noite das Colunas" são criação.
  - A Coleta de Mana Pura contraria o cânone de propósito, a pedido do jogador.
- **Mushoku (obra):** o Portão do Dragão (prata absorve mana, ouro absorve Touki) e o Ran Ma, conferidos no wiki de Mushoku via WebSearch. Nada disso está em `canon/`.

## 3. Lacunas nas regras (achados para auditoria)
1. **Não há disciplina de mana pura ou sem elemento.** `rules/magic.json#disciplines` só tem elementos, cura e invocação, e `engine/validate.py:283–285` (`BAD_DISCIPLINE`) obriga cada poder herdado a cair numa delas. O pedido central (Quincy = mana pura) virou Terra e Barreira "por efeito".
2. **Não há mecânica para absorver mana do ambiente ou do feitiço inimigo.** A recuperação é só sono e descanso (`rules/magic.json#recovery`). Improvisei:
   - a coleta como `heritage_cost_multiplier` 0,5;
   - Sankt Altar e Anhaben "devolvem a mana do rank", e o engine não tem operação para isso;
   - o Portão do Dragão nem está registrado.
3. **PC dando poder a NPC (Schrift) colide com a intransferibilidade.**
   - `rules/origins.json#origins.heritage.intransferable` + `engine/sm_rules.py:106–119` (`HERITAGE_NOT_PC`).
   - Saída proposta: a Letra entra como **traço** do NPC (`source: "schrift:pc_dante"`), nunca `abilities.heritage` nem nome de técnica herdada.
   - Falta campo de **mana reservada** (o tanque máximo cai enquanto a Letra está fora) e um fluxo de "o fragmento volta na morte → marco menor".
4. **O dial overpower não tem número.** `rules/origins.json#mundo_pleno_dials.starting_power` só lista valores, e `gm/character_creation.md` diz "o patamar que o dial pede" sem tabela de ranks ou atributos. Calibrei pela ficha da klein_caelwyn: Rei numa disciplina, Santo nas outras, mental 18–20 de base.
5. **PV:** `rules/attributes.json#derived.hp_max.formula` cita `bonus_touki_pv`, mas `engine/validate.py:295` não o usa (o Touki já entra pela VIT efetiva). Ou o termo é morto, ou é duplicação. Além disso, no Rei o piso (300) engole a fórmula (28), e atributo físico fica irrelevante para PV no topo.
6. **Corpo de Lenda** tem só `{"touki_nato": true}` em `rules/origins.json`.
   - O nível "Refinado" do texto não está codificado.
   - "FOR/AGI/VIT 20 de nascença" é valor fixado, não bônus: não fica claro se marcos físicos somam acima de 20 (assumi que sim).
7. **Estágio de liberação na criação:** `engine/apply.py:766` trata o estágio anterior como `contida`. Abrir em `inicial` exige reason `marco:medio:<feito>` no turno de criação, e nenhum doc diz se um marco anterior à campanha vale. Usei a "Noite das Flechas Azuis", mostrada na proposta.
8. **Poder conceitual sem disciplina natural** (precognição, dar e retomar alma) precisa de `discipline` (`engine/sm_rules.py:96–102`, `HERITAGE_SCHEMA`). O Todo-Poderoso foi para Barreira e a Distribuição para Cura, de forma arbitrária.
9. **Duas Supremas `poder_conceitual_heranca`:** o catálogo tem um id só, e o caso de duas conceituais (ids distintos? repetição?) não está definido. A Klein tinha uma.
10. **Patrono inspirado em vidente × "não conhece o futuro"** (`rules/origins.json#patron.knows.never`). Resolvi na ficção: fora do próprio cosmos ele fica cego para o futuro. A regra não prevê esse caso.
11. **Vida anterior que não é a Terra:** `earth_knowledge_rule` e `earth_teaching` (`rules/origins.json#origins.reincarnated`) falam de "Terra". Um mundo de Bleach paralelo, com Japão, não tem rótulo de domínio.
12. **Herança e descendência:** a Herança é intransferível ("nativo nenhum aprende"), mas `rules/social.json#marriage_and_family.generations` diz que filhos herdam talentos. No cânone o sangue Quincy passa aos filhos. Com um palácio interno, a pergunta vai surgir, e não há regra.
13. **Sombras e portais × MT-CAN-10** e `rules/travel.json#teleport`. Não existe regra para passo de sombra ou invocação de pessoa por Herança. `rules/magic.json#spells.invocacao` só tem familiar, espírito e combate. Contornei com "mesma cidade, só portadores de fragmento".
14. **Limite da obra-fonte × `always_on_barrier.outgoing`:** Vene e Arterie são excludentes no cânone, e a regra proíbe desligar a barreira como preço. Resolvi a favor do jogador; a regra podia dizer isso explicitamente.
15. **Escopo de `golpe_divino`** ("dano a incorpóreos e mortos-vivos", `rules/magic.json#other_healing`): não fica claro se fere vivos. Afeta Seele Schneider e Arterie com `heritage_strike`.
16. **O cânone não registra técnicas do Deus Dragão** (Portão do Dragão, Ran Ma), e o padrão `orsted` é bloqueado. A comparação pedida só pôde sair marcada como *obra*.
17. **`engine canon` não tem `search`** (só `get`, `index`, `lint`; `engine/__main__`). O pedido previa um. Busquei pelo `canon/index.json`.
18. **Especialista × generalista sem mecânica distinta:** SM §5-A e) só descreve em palavras, e `domain_skills` é opcional. Nada no engine distingue "vantagem forte em poucas" de "leve em quase tudo".
19. **Maldição sob medida** ("O Sono do Pai"): `#traits.curses.examples` só traz exemplos, sem critério de aceite nem campo de mecânica (ex.: desligar `always_on_barrier` dormindo).
20. **Vínculos românticos anteriores à campanha:** `rules/social.json#romance` diz "interesse conquistado" e `gm/character_creation.md` §2.5 limita passado referenciável ao que foi declarado. Não há regra para nível inicial de vínculo com consortes ou pretendentes na criação (daí a pergunta 4).
21. **Aparência:** `rules/attributes.json#attributes.CAR` governa "presença, negociação, liderança, vontade", sem citar beleza. A ligação vem só do SM §5-A d.

## 4. Volume lido
Aproximadamente **185 KB**:

| Grupo | Arquivos e tamanho |
|---|---|
| Contrato e GM | AGENTS.md 14,7 · character_creation 8,2 · patron 5,1 |
| Regras (1) | origins 28,9 · combat 11,3 · magic 9,3 · progression 8,2 · races 7,8 |
| Regras (2) | swordsmanship 7,5 · attributes 5,2 · ranks 3,1 · travel 2,3 · languages 1 · README 3,1 |
| Regras (trechos) | checks ~4 · social ~4 |
| Política e adaptação | content 7,6 · obra_original 6,0 · preset 1 |
| Cânone | ~15 KB em ~25 registros |
| SM bruto | ~8 KB em 4 trechos |
| Engine | ~10 KB de trechos de validate/apply/sm_rules/rules |
| Klein (só leitura) | ~6 KB |

A pesquisa web foi à parte: Bleach Wiki ~60 KB, mais uma busca de Mushoku.

## 5. Comandos usados (todos só de leitura)
- `python3 -m engine canon --help`
- `python3 -m engine canon search barreira` → erro: o subcomando não existe
- `python3 -m engine canon get <id>` para:
  - mundo e cosmologia: `cosm_deus_exterior`, `cosm_deuses_mortos`, `char_deus_dragao`, `time_era_atual`, `MT-CAN-05`, `MT-CAN-10`;
  - cultura: `cult_nomes`, `cult_casamento`, `cult_intimidade`, `cult_nobreza_asura`, `cult_escravidao`, `cult_educacao`;
  - lugares: `loc_asura`, `loc_ars`, `loc_wishiru`, `loc_donati`, `loc_milbots`, `loc_fittoa`, `loc_reino_rei_dragao`, `loc_shirone`, `loc_norte_central`, `loc_regiao_do_rei`;
  - povos e organizações: `org_casas_greyrat`, `race_humano`, `race_mestico`, `race_povos_demonio`;
  - magia: `mag_pressao`, `mag_circulos`, `mag_mana`, `mag_touki`, `mag_encantamento`, `mag_miko`
- Leitura com `python3 -c json.load` de:
  - `universes/mushoku_tensei/canon/index.json`;
  - `campaigns/klein_caelwyn/campaign.json` (config.patron e background);
  - a ficha `pc_*` da klein (stats, abilities, profile);
  - `rules/social.json` e `rules/checks.json`.
- `rg` e `sed` em `engine/` e `universes/mushoku_tensei/source/` (só leitura).

## 6. Para o turno de criação (quando o jogador aprovar)
- `python3 -m engine new dante_silverhawk --preset mundo_pleno_v7 --pc pc_dante --title "O Rei que Reparte a Alma"`.
- Mesclar no `config`:
  - `origin: reincarnated_with_patron`, `starting_power: overpower`, `travel: reduzido`, `heritage: on`;
  - `background.soul = {name: "Yhwach", work: "Bleach (mundo paralelo)", kind: "alma", voice: …}`;
  - `patron` completo (`npc_aden`).
- Registro do turno:
  - reason `marco:medio:noite_das_flechas_azuis` para os poderes em `inicial`;
  - feitos casuais;
  - entidades `npc_aden`, `npc_edric_silverhawk`, `npc_isolde`, os meio-irmãos e o local `Vila Alva` (com `fauna_band`, `size`, `population`).


---

# Revisão 2 (2026-10-17, depois do merge de origin/main)

## R2.1 O que mudou e por quê
- **Merge relido.** O diff `c5f8c6f..HEAD` só mexe no cursor de retomada por mesa:
  - `AGENTS.md` §2–3;
  - `gm/save_and_resume.md`: agora `campaigns/<c>/RETOMAR.md` e `python3 -m engine retomar`;
  - `engine/memory.py`, `engine/cli.py` e as skills de fechar/retomar.

  Nenhuma regra de criação, Herança, patrono ou combate mudou. O primeiro `/sair` de `dante_silverhawk` grava `campaigns/dante_silverhawk/RETOMAR.md`.
- **Nomes curtos:**

  | Antes | Agora |
  |---|---|
  | Ulrich (PC) | Dante (`pc_dante`) |
  | `ulrich_silverhawk` | `dante_silverhawk` |
  | Adnyeus | Aden (`npc_aden`) |
  | Halsten | Vila Alva |
  | meios-irmãos sem nome | Hugo e Leon |
  | Mirabel | Isolde (renomeada pelo usuário) |

  Ficaram Edric, Silverhawk e os nomes do cânone (Asura, Wishiru, Eurus Greyrat). Os nomes das técnicas continuam os do Bleach, porque são vocabulário exclusivo do PC (`rules/origins.json#origins.heritage.names_are_pc_vocabulary`).
- **Alma confirmada.** A seção "Divergência livre" se apoia em `#existing_character_paths.soul_echo.rule`: a voz guia **como** o PC diz e faz, nunca o faz agir sozinho. Ela também se apoia em AGENTS.md §13 (agentes nunca decidem pelo PC).
- **Estilo do Rei**, construído só com o que o engine já lê:
  - `abilities.sword = {school: "estilo_do_rei", rank: "rei"}`;
  - dano pela Blut Arterie, isto é, `heritage_strike: ["terra", "golpe_divino"]` com `engine attack --weapon espada|desarmado --discipline terra`;
  - acerto: mod FOR + bônus do rank Terra Rei;
  - extra de dano `sword_rank_extra_damage.rei = 11d8`, que o desarmado também ganha porque `body = … or bool(discipline)` (`engine/checks.py:833`), o mesmo caminho do soco do Klein;
  - custo `_heritage_cost` = 250 × 0,5 = 125 por golpe.

  As técnicas só usam o vocabulário de `rules/swordsmanship.json#technique_mechanics.vocabulary`, com `source: criada:estilo_do_rei`:

  | Técnica | Mecânica |
  |---|---|
  | Leitura do Todo-Poderoso | `advantage{when,counter}`, `ignores_parry_below`, `initiative 2`, `limit` |
  | Palma de Blut Vene | `advantage`, `parries_spells` |
  | Passo Hirenkyaku | `advantage`, `initiative 2` |
  | Mão do Rei | `advantage` |
  | Flecha do Indicador | `advantage` |

  O aparar usa o rank de espada (`engine/checks.py:541–543`), por isso o Estilo foi para **Rei**.
- **Sankt Zwinger em *inicial*.** Exige reason `marco:medio:noite_das_flechas_azuis` no turno de criação (`engine/apply.py:756–771`). O marco foi reescrito para incluir o primeiro santuário. O Kirchenlied completo entra como `canto_pleno` (`rules/magic.json#amplification_chant`).
- **Pesquisa nova:**
  - Bleach Wiki `Sankt_Zwinger`: o cânone não dá texto de encantamento além do nome, mais a fala de Royd sobre "a luz de Deus". As cinco faixas com numerais romanos e as colunas são canônicas. **O canto em português é suposição.**
  - Bleach Wiki `Heizen`: é técnica de Gintō, com encantamento canônico "Renze Forumeru Vento i Gurāru".
  - Sankt Altar e Qual Kreis não levam o rótulo Kirchenlied.
- **Patrono `presente` com conversa mental.** Conciliei com `#patron.dials.presence_form.presente` ("nunca só voz dentro da cabeça"): ele tem corpo e lugar em cena (visível só a Dante), e a voz mental **vem do lugar onde ele está**. A forma `presente` já prevê "invocado (também em pensamento), responde do lugar onde está".
- **Bênçãos que crescem:**
  - `#patron.unasked_offer` (pequena, em cena de importância 6+);
  - `#patron.asked_blessings.large_paths` (marco de arco e sonho);
  - `rules/rewards.json#categories.bencao_melhoria` (`min_rank: A`) e `.bencao_nova` (`min_rank: S`).

  Os estágios I/II/III de Olhos do Pai, Coroa de Letras e A Mão que Falta são criação desta mesa.
- **Catálogo:** as bênçãos não propostas foram listadas de `rules/origins.json#traits` (origin_blessings minor/major, birth_blessings, magic_eyes, luck_option).
- **Aparência:** Haschwalth (loiro, liso, longo, olhos claros, traços finos). A justificativa de CAR vem de `rules/attributes.json#everyday_impact` (18–20 "assombro"; 21+ "lenda ambulante") e do SM §5-A d.

## R2.2 Lacunas novas (achados)
22. **Não há como criar escola própria.**
    - `rules/swordsmanship.json#schools` tem só Deus-Espada, Deus-Água e Deus-Norte, e nenhum doc ensina a criar uma.
    - O engine aceita qualquer `abilities.sword.school` sem erro, mas uma escola fora do catálogo tem mecânica `{}` (`engine/checks.py:619–621`, `engine/validate.py:308`). Ela não dá CA, iniciativa, dano, `parry_advantage` nem `unarmed_as_weapon`.
    - Falta um bloco `mechanics` de escola na ficha (no molde do `mechanics` de traço) ou um processo de dev para registrar escola nova em `swordsmanship.json`.
    - Também falta régua para o rank de uma escola sem tutor nem precedente no mundo. `rules/progression.json#tutor` cobre "Rei+ sem ninguém acima", mas não a escola que só o PC tem.
23. **O vocabulário de técnica não tem dano.** `technique_mechanics.vocabulary` não tem `damage` nem `damage_dice_fraction`; esses só existem em escola. Um estilo próprio de dano alto depende da Herança (`heritage_strike`), e um nativo com escola própria não teria saída.
24. **Arma conjurada.** O `engine attack --weapon` não confere inventário (`engine/checks.py:795–796`), então a espada de mana funciona, mas qualquer PC também "tem" qualquer arma. Falta regra para arma conjurada: ela pode ser desarmada? Some se a mana acaba? A `nonlethal` trata como lâmina?
25. **Aparar exige rank de espada** (`PARRY_NO_SWORD`, `engine/checks.py:542`). A Palma de Blut Vene é aparar pela Herança (barreira), mas só funciona porque o Estilo foi registrado como espada. Não existe "aparar pela disciplina".
26. **`always_on_barrier` × aparar:** não está claro se o Blut Vene sempre ligado (que já barra golpe até Rei antes do dado) torna a aparada redundante, nem em que ordem o engine resolve as duas.
27. **Kirchenlied e encantamento de outra obra.** `rules/magic.json#amplification_chant` define canto por tempo e efeito, não por texto. Não diz se um canto herdado precisa de texto, se o nome declarado basta, nem como um encantamento canônico de outra obra (Heizen) se encaixa. Também não há modelo de "item pré-carregado" como o Gintō: `#circles` fala de pergaminho de uso único (min Avançado), sem custo nem tempo de preparo.
28. **A barreira-área de dano** (Sankt Zwinger fere quem entra) não tem regra. `rules/combat.json#barrier` só dá PV da barreira (10 × índice do rank) e quebra por diferença de 2 ranks, e esse PV é minúsculo na escala Rei (50).
29. **Semântica do dial `presente`** × "voz mental": `presence_form.presente` proíbe "só voz dentro da cabeça". A mesa quer conversa telepática. A conciliação (voz mental que vem de onde ele está) é interpretação. Faltam ainda:
    - quem mais vê o patrono `presente` (o doc diz "visível a quem o perfil da campanha diz", sem campo para isso);
    - um campo de manifestação rara para terceiros.
30. **Estágios de bênção não têm campo.** `rewards.json#categories.bencao_melhoria` só diz "amplia uma bênção" (`min_rank: A`). Não há `stage` nem escada de crescimento em `abilities.traits`, nem como o engine confere que o estágio novo veio de um feito A+. A escada I/II/III foi improvisada.
31. **Bênção do patrono na criação** × `bencao_nova` (`min_rank: S`). Não está claro se o patrono pode dar, já na criação, bênçãos próprias fora do catálogo (Olhos do Pai, Coroa de Letras) ou se isso deveria esperar um feito S. Assumi que a criação é livre (XI-4 "sem limite, o conceito manda").
32. **Rótulo de maldição × Miko:** as birth_blessings têm `social_rule` ("Mikos plebeus são POSSE do reino"), mas não está claro se um nobre de casa vassala (Dante) entra nessa regra.
33. **Redundâncias sem regra:** Olho da Previsão e Visão Parcial do Futuro sobrepõem o Vislumbre, e o catálogo não diz se dois efeitos de CA de visão somam (`engine/validate.py:312–316` soma `ac` de todos os traços sem teto conjunto).
34. **Nomes simples:** `cult_nomes` não tem lista de vilas e lugares pequenos de Asura, só nomes de pessoa. Vila Alva é criação da campanha, e o nome em português destoa um pouco do padrão europeu antigo. Isso é aceitável, mas não tem regra.

## R2.3 Comandos novos (só leitura)
- `git log --oneline -8`; `git diff c5f8c6f HEAD --stat` e nos caminhos `gm`, `universes`, `AGENTS.md`.
- `rg` em `engine/checks.py` e `engine/validate.py` (escola, aparar, `heritage_strike`, iniciativa); leitura de `engine/checks.py:540–667` e `740–864`.
- Releitura da ficha `pc_*` da klein_caelwyn (sword, techniques, `traits.mechanics`) e de `.agents/skills/rpg-patron/SKILL.md` e `rules/rewards.json`.
- WebFetch: `bleach.fandom.com/wiki/Sankt_Zwinger` e `bleach.fandom.com/wiki/Heizen`.

Volume extra lido: ~35 KB (engine ~20, rewards ~6, skill ~1,5, ficha ~2, diff ~5), mais ~8 KB de web.
