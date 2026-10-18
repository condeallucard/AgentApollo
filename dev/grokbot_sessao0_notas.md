# Notas do GM: Sessão Zero `ulrich_silverhawk` (só para o GM)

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
| CA 21 | `rules/attributes.json#derived.ac`; Deus-Espada `ac: -1` em `rules/swordsmanship.json#schools.deus_espada.mechanics` |
| Iniciativa +9 | `rules/attributes.json#derived.initiative` + `deus_espada.mechanics.initiative: 2` |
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
| Nome | `cult_nomes`: nome + casa no padrão COR+ANIMAL (Silver+hawk); Edric e Mirabel estão nos exemplos de Asura |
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
   - Saída proposta: a Letra entra como **traço** do NPC (`source: "schrift:pc_ulrich"`), nunca `abilities.heritage` nem nome de técnica herdada.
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
- `python3 -m engine new ulrich_silverhawk --preset mundo_pleno_v7 --pc pc_ulrich --title "O Rei que Reparte a Alma"`.
- Mesclar no `config`:
  - `origin: reincarnated_with_patron`, `starting_power: overpower`, `travel: reduzido`, `heritage: on`;
  - `background.soul = {name: "Yhwach", work: "Bleach (mundo paralelo)", kind: "alma", voice: …}`;
  - `patron` completo (`npc_adnyeus`).
- Registro do turno:
  - reason `marco:medio:noite_das_flechas_azuis` para os poderes em `inicial`;
  - feitos casuais;
  - entidades `npc_adnyeus`, `npc_edric_silverhawk`, `npc_mirabel`, os meio-irmãos e o local `Halsten` (com `fauna_band`, `size`, `population`).
