# Achados do Grok Bot na sessão zero (2026-10-17)

Fonte: `origin/mestre-grokbot:dev/achados_grokbot.md` e `campaigns/dante_silverhawk/gm/criacao/sessao0_notas.md` (no branch dele; antes em `dev/grokbot_sessao0_notas.md`)
(commits `c5f8c6f`, `2c588fb`). O Grok Bot montou a proposta de um build overpower com Herança
conceitual (a alma de Yhwach, de Bleach) e listou 21 lacunas de regra, mais três achados e cinco
críticas estruturais. Cada afirmação foi conferida no código antes de virar decisão. Todas
estavam certas, menos a medida de "176 KB por turno": esse número é o total das regras, e o
caminho quente tem cerca de 41 KB.

## Pesquisa

| Tema | Fonte | O que entrou |
|---|---|---|
| Arquivo compartilhado entre mesas | towncrier: [episódio 202 do Test & Code](https://testandcode.com/episodes/202-using-towncrier-to-keep-a-changelog/transcript), [PyInstaller](https://pyinstaller.org/en/stable/development/changelog-entries.html) | um arquivo por escritor: cursor por mesa, achados do Grok no arquivo dele |
| `merge=union` | [Wikimedia T201514](https://phabricator.wikimedia.org/T201514), [git docs (espelho)](https://code.p1k3.com/gitea/brennen/neveragaindottech.github.io/compare/master...set-merge-union-on-index) | **descartado**: linha apagada volta, a ordem embaralha, e o `achados.md` apaga o que foi resolvido |
| Absorver magia | [Rod of Absorption, D&D 5e](https://dnd5e.wikidot.com/wondrous-items:rod-of-absorption) | só feitiço que mira apenas o portador e com teto; aqui o teto é por dia e vem da regra (um descanso leve) |
| Número para o dial de poder | [Power Level, M&M](https://www.ageofravensgames.com/blog/rpgs-i-like-mutants-and-masterminds-2e-part-one) | um número só limita ataque e defesa; aqui vira **piso** (a proposta erra para cima) |
| Dar poder a outro | "Affects Others", M&M ([discussão](https://forums.giantitp.com/archive/index.php/t-551605.html)) | o poder continua de quem empresta: o NPC não aprende, e "nativo nenhum aprende" continua valendo |

## Decisões do autor (pop-up, 2026-10-17)

| Item | Decisão | Onde |
|---|---|---|
| Poder sem disciplina natural (1, 8) | âncora num traço; rank = o maior da ficha | `origins.json#origins.heritage.anchor`, `R.discipline_rank` |
| Absorver mana (2) | mecânica da Herança com teto | `#heritage.absorption`, `ABSORB_CAP` |
| Dar poder a NPC (3) | dom emprestado, mana reservada | `#heritage.lent_power`, `LENT_POWER`, `LENT_POWER_BACK` |
| Dial sem número (4) | piso por dial, calibrado no Klein | `#mundo_pleno_dials.starting_power_floor`, `POWER_BELOW_DIAL` |
| PV no topo (5) | fica (máximo entre fórmula e piso); o termo morto `bonus_touki_pv` saiu | `attributes.json#derived.hp_max` |
| Filhos (12) | não herdam a Herança; podem nascer com eco | `#heritage.descendants`, `social.json#…generations` |
| Teleporte e sombras (13) | pode, com contorno e custo; o uso visto vira fama | `#heritage.teleport`, `travel.json#teleport` |
| Barreira × limite da obra; maldição (14, 19) | a regra vence a obra; a maldição escolhida pelo jogador pode desligar a barreira | `always_on_barrier.source_limits`, `traits.curses.custom` |
| Criação passo a passo | o pedido do jogador libera, em blocos de 2–3 decisões | `gm/character_creation.md` |
| Vínculo de antes da campanha (20) | o declarado entra, com teto 4 | `social.json#romance` |
| Especialista × generalista (18) | fica em palavras | — |
| Nomes | exemplo é estilo, não lista | `policies/narration.md`, `cult_nomes` |
| (a) regras pesadas | fica por ora; medir depois de algumas sessões com a poda | — |
| (b) turno à mão | montador de turno numa sessão própria | branch `montador-de-turno` |
| (d) pool de dados | fica como último recurso (o Grok roda Python) | AGENTS §8 |
| (e) fonte única | teste de frase repetida | `test_each_rule_has_one_source` |

Corrigido sem decisão, porque a regra já dizia o que fazer: CAR inclui aparência (SM §5-A d);
"Terra" vira "vida anterior"; golpe divino só fere incorpóreo e morto-vivo; Corpo de Lenda dá 20
de base, e os marcos somam; Herança já em `inicial` na criação, pelo feito da proposta; `canon
search`. Fechado sem código: o padrão `orsted` bloqueado e o Deus Dragão sem nome (decisão do
projeto, `adaptation/obra_original.json`); o patrono vidente continua sem conhecer o futuro
(`origins.json#patron.knows`); (c) separar o AGENTS, porque a parte de Dev é a §16, com 1,3 KB.

## Bench da absorção

O teto do dia é `recovery.light_rest` × mana máxima (0,25).

| Ficha | Teto/dia | Feitiço santo (100) | rei (250) | imperial (600) |
|---|---|---|---|---|
| topo, 4000, barreira rei | 1000 | barreira de graça, +100 (10/dia) | de graça, +250 (4/dia) | paga 600, absorve 600: 0 (1,7/dia) |
| mínimo Laplace, 500, barreira santo | 125 | de graça, +100 (1,2/dia) | paga 250, absorve 250: 0 (0,5/dia) | 0 (0,2/dia) |

O ganho máximo é o de um descanso leve por dia. Contra feitiço acima do rank, a barreira sai de
graça até o teto. Nada fica infinito.

## Medições

- Caminho quente: 41,2 KB depois da poda (`git show 1f9db2e:dev/plano_poda.md`). O total das
  regras é 176 KB.
- Turno da `klein_caelwyn`: 205 turnos, média de 10,9 KB, dos quais 2,3 KB são narrativa.
- Pool de dados: 0 de 158 rolagens. Todas vieram do engine.
- Frases repetidas entre arquivos de regra: 2 com 12 palavras ou mais. Uma é um comando, que é
  ponteiro e não regra; a outra era a citação do cânone, que agora vive só no AGENTS §10.

## Ficou de fora

- Disciplina "pura" nova: o autor preferiu a âncora, que cobre também precognição, alma e sombra.
- PV como piso + fórmula: mudaria a ficha do Klein no meio da S0008, por um ganho de ~6%.
- `gm/turno_rapido.md`: repetiria regras, que é justamente a crítica (e).
- Checar nome entre campanhas: as campanhas são mundos separados.

## Segunda leva: lacunas 22–34 (`e0321cb`, revisão do build)

Conferi cada afirmação no código e todas batiam. A "suspeita de número" não é bug. O golpe de rank Rei
com espada dá 1d8 + 11d8 + mod, igual aos 12d8 de um feitiço Rei (`ranks.json#spell_damage`); é a
paridade da nota de `combat.json#sword_rank_extra_damage`, e contra o piso de PV de 300 são uns 5 golpes.

| Item | Decisão do autor | Onde |
|---|---|---|
| Escola própria (22, 23) | escola na ficha com o teto do catálogo; técnica sem dano | `swordsmanship.json#own_school`, `SCHOOL_MECHANICS` |
| Arma conjurada (24) | a arma está no inventário ou é conjurada por traço | `combat.json#weapon_carried`, `WEAPON_NOT_CARRIED` |
| Aparar pela Herança (25) | traço `parry_with` usa o rank da disciplina | `combat.json#defense.parry_with` |
| PV da barreira e área que fere (28) | PV = 2 golpes médios do mesmo rank; área = barreira + dano a quem cruza | `combat.json#barrier.scale` |
| Canto herdado e item carregado (27) | o texto é estética; a carga paga mana e tempo do canto pleno | `magic.json#amplification_chant.inherited`, `#circles.charged_item` |
| Patrono visível (29) | **só o PC vê**; mostrar é marco a pedido do jogador | `origins.json#patron.visibility`, `PATRON_HIDDEN`, `PATRON_REVEAL` |
| Estágio de bênção (30) | campo `stage`, sobe só com a recompensa | `rewards.json#…bencao_melhoria.stage`, `BLESSING_STAGE` |
| CA de visão (33) | `ac_max` não soma entre traços, vale o maior | `attributes.json#derived.ac.traits` |
| Miko nobre (32) | não é posse, mas é cobiçado | `origins.json#traits.birth_blessings.social_rule` |
| Nomes de lugar (34) | deixa livre | — |

Fechados sem decisão: bênção do patrono na criação é livre e o rank mínimo vale em jogo (31: já era
`no_slot_limit`); a ordem barreira × aparar já está definida, porque a barreira para antes do dado e o
aparar vem depois do acerto (26).

**Fontes:** bônus do mesmo tipo vale o maior, o bônus tipado do Pathfinder 2e
([Archives of Nethys](https://2e.aonprd.com/Rules.aspx?ID=2279), [RPGBOT](https://rpgbot.net/p2/how-to-play/math));
o 5e faz o mesmo só com efeitos de mesmo nome, DMG p. 252
([discussão](https://www.enworld.org/threads/combining-magical-effects.491333/)), por isso o modelo é o do PF2e.

**Medições:**
- Arma no inventário: na `klein_caelwyn`, 9 turnos com ataque, todos desarmados. A checagem nova não
  barraria nenhum. Nos testes, 24 fixtures atacavam com espada sem tê-la e ganharam a arma (`support.ARMS`).
- Patrono como ator na Klein: 15 eventos, só 1 com outra testemunha (Margit, T000089). A checagem roda
  só no `apply`, então os turnos antigos ficam como estão.
- PV da barreira, SM × novo: Avançado 30 → 36, Santo 40 → 72, Rei 50 → 108, contra golpes médios de
  18, 36 e 54. Com o SM, a barreira de mesmo rank segurava 1,7, 1,1 e 0,9 golpe; agora segura 2 em todo
  rank.
- Escola própria: o teto é por número, então ela pode juntar o melhor das três escolas (CA +2,
  iniciativa +2, dano +2). É generoso de propósito (a proposta erra para cima) e fica de olho no jogo.
