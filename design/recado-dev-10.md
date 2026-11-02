# Recado nº 10 (liberado pelo autor, 2026-11-02) — a luta em rodadas, a vez de cada um, a saída do controle e a trilha

> Responde ao autor sobre o combate da aranha na `dante_silbern` (T000039–T000042): "não teve
> rodada, como é em Baldur's Gate; Gerard atacou duas vezes do nada; não abriu espaço para
> contra-ataques, reações, esquivas". O autor: "falta grave, principalmente os turnos que foram
> pulados para um resumo"; para sair do controle, "é rolado Wisdom ou Constituição, como no D&D";
> e a trilha entra junto, com a pesquisa dos Quincy.
> Decisão do autor: **o Dante ficou fora do combate de fato** (só olhou). Ficar fora é legítimo.

## Medida

Registro dos turnos (`rolls`, `resolution`, `world/encounter.json`):

- **Havia ordem e rodadas no engine:** Pernida 12 → Gerard 11 → aranha 10; 3 rodadas.
- **A aranha perdeu 3 de 3 vezes.** O porquê só existe no `resolution` ("corpo controlado, aranha
  não morde"; "controle mantido pelo efeito do traço, sem novo teste"); a narração nunca o diz. Por
  isso o jogador vê o Gerard atacar três vezes seguidas "do nada".
- **O controle dos Nervos não tem regra:** foi rolado como ataque contra a CA 19 (`dc_basis: CA de
  npc_aranha_labirinto`), sem teste de resistência da aranha, e durou a luta inteira sem novo teste.
  O próprio cânone do traço dá saída ("o controle só acaba quando a parte tomada é arrancada"), que a
  aranha nunca teve vez de tentar. `combat.json#conditions` não tem `controlado` (tem queimando,
  congelando, sangrando, atordoado, exausto, medo, dormindo).
- **Duas rodadas viraram resumo:** T000040 e T000041 com `menu: null` e narrativa de uma linha; as 3
  rodadas foram contadas de uma vez no T000042.
- **Causa da brecha na regra:** `policies/narration.md` §1-A mede o patamar **pelo PC** ("Oponente a
  menos de 2 ranks do PC … Só oponente 2+ ranks abaixo é resolvido por escala e pode caber num
  parágrafo"). Dante é Imperial; a aranha, referência Santo: para o PC ela está 2+ abaixo e "cabe num
  parágrafo". Mas quem lutou foram Gerard e Pernida (Rei), **1 rank** acima dela: luta no patamar
  deles, que pede beats.
- **Sem ataque da aranha, não houve reação:** o engine tem apara, esquiva, contra-ataque, proteger e
  oportunidade (`combat.json#defense`, `#engagement`), e nada disso teve gatilho.
- **O modelo existe e funciona:** na `klein_caelwyn`, T000191–T000194 (Klein contra Rolf), o Rolf age
  nas 4 rodadas, o Infinito apara na prosa, a esquiva do Rolf rola, e cada rodada fecha com menu.
- Contagem das duas mesas (todo combate com iniciativa): rodadas sem menu, dante 2 de 2, klein 0 de 4.

**Referência (BG3, 5e):** controle sempre tem saída. Hold Person: teste de Sabedoria no fim de cada
turno do alvo ([bg3.wiki](https://bg3.wiki/wiki/Hold_Person)). Dominate Person: novo teste toda vez que
o alvo toma dano ([bg3.wiki](https://bg3.wiki/wiki/Dominate_Person)). Reação é um recurso por rodada,
gasto na vez do outro ([bg3.wiki](https://bg3.wiki/wiki/Reactions), [Riposte](https://bg3.wiki/wiki/Riposte)).

**Tradução do D&D (corrigida pelo autor, 2026-11-02: "Con aqui seria Sabedoria"):** a **Sabedoria** do
D&D é a **CON** daqui (Controle: percepção, a mente que se segura; a Intuição já resiste com CON em
`checks.json#forms.social_vs_sheet`), e a **Constituição** do D&D é a **VIT** ("PV, resistência"). O
alias `VONT → CAR` segue só no social; teste de resistência a controle não usa CAR.

## O que mudar

### 1. `rules/combat.json#conditions.controlado` (chave nova)

```json
"controlado": {
  "source": "rpg_adaptation (D&D 5e/BG3: Hold Person no fim do turno, Dominate a cada dano; decisão do autor 2026-11-02, achado dante_silbern T000040–T000042)",
  "enter": "quem controla não rola contra a CA: o alvo resiste com teste de resistência, d20 + mod + bônus do rank (monstro: o da tabela do rank, como monster_by_rank.attack), contra a CD do controlador, 10 + mod do atributo do poder + bônus do rank da disciplina. Atributo do alvo: mente (dominar, encantar, ordenar) CON, a Sabedoria do D&D; corpo (prender, paralisar, mover à força) VIT, a Constituição do D&D. Nunca CAR",
  "effect": "faz só o que o controlador permite; não reage",
  "retry": "novo teste no fim de cada turno dele e a cada vez que toma dano; passou, sai",
  "turn": "a vez dele existe e é narrada: tenta sair, ou usa a saída que o cânone do poder mostra (Nervos: arrancar a parte tomada, pagando o dano dela)",
  "end": "teste passado, saída do cânone, ou o controlador solta, cai ou perde a concentração",
  "words": ["controla", "prende", "domina", "imobiliza", "paralisa"]
}
```

O DEV mede os números numa bancada (como `estilo_bench.py`). Exemplo com a aranha: VIT 20 (+5)
contra Pernida 10 + 10 + 8 = 28. Com o atributo cru, ela nunca sai; com +13 (o ataque de A), sai com
15+ no d20, com a desvantagem da escala Rei contra Santo. São 6 testes em 3 rodadas (3 fins de turno
e 3 danos): a luta ganha vida sem deixar de ser dos Quincy.

### 2. `rules/combat.json#round_narration` (chave nova)

```json
"round_narration": {
  "source": "rpg_adaptation (barra de iniciativa do BG3; decisão do autor 2026-11-02: rodada pulada para resumo é falta grave)",
  "rule": "uma rodada por turno, narrada e com menu; nunca resumo de várias. Abre com `⚔️ Rodada N · A → B → C` (a ordem do encounter.json) e cada um na ordem tem sua batida, o inimigo também: o que tenta, a reação de quem recebe (apara, esquiva, contra, proteger) e, se está controlado, o teste para sair. O PC fora da luta não entra na ordem; o menu da rodada lhe oferece entrar, ordenar ou seguir olhando",
  "soundtrack": "🎵 numa linha à margem, como o 🎲: na abertura da luta e a cada virada de fase (abertura, escalada, decisão; elite_duel.phases), nunca a cada parágrafo. A trilha vem do `## Trilha` do narration_dna da campanha; sem ela, a do universo (narration.json#soundtrack). Trilha é o que o leitor ouve, não o que a cena ouve: o som da cena (estalo, zumbido, cristal) segue na prosa"
}
```

### 3. `rules/narration.json#soundtrack` (chave nova, a trilha padrão do universo)

```json
"soundtrack": {
  "source": "rpg_adaptation (decisão do autor 2026-11-02)",
  "default": "Mushoku Tensei (anime): orquestra de Yoshiaki Fujisawa, cordas e sopros de tom folclórico; percussão grave na luta; silêncio antes do golpe que decide",
  "rule": "a mesa que importa poder de outra obra põe a trilha dela no `## Trilha` do DNA, com fonte"
}
```

### 4. Trocas de texto (saldo ≤ 0 em cada uma)

**a) `universes/mushoku_tensei/policies/narration.md` §1-A, saldo −18 B**: o patamar passa a ser de quem luta.

- atual:
```
- **Combate no patamar do PC roda em beats.** Oponente a menos de 2 ranks
  do PC (ou acima) é `rpg-combat`: uma rodada ou uma ação por turno, menu a
  cada ação, e o golpe que chega perto do PC tem corpo (onde pegou, o que
  doeu, o que ele vê). Só oponente 2+ ranks abaixo é resolvido por escala
  e pode caber num parágrafo.
```
- novo:
```
- **Combate no patamar de quem luta roda em beats.** Oponente a menos de
  2 ranks do PC ou de um companheiro que luta é `rpg-combat`: uma rodada
  por turno, com menu, e o golpe que chega perto tem corpo (onde pegou, o
  que doeu, o que se vê). Só oponente 2+ ranks abaixo de todos que lutam
  cabe num parágrafo.
```
- sai: "ou uma ação" (a rodada é a unidade) e "é resolvido por escala" (o `scale` já diz).

**b) `universes/mushoku_tensei/policies/narration.md` §6.2, saldo −7 B**

- atual: `` (o 🔮, com o d100, antes do trecho que decide): 🎲, ⚖️ e ⚙️ (`gm/dice.md`). ``
- novo: `` (o 🔮 antes do trecho que decide): 🎲, ⚖️, ⚙️ e 🎵 (`gm/dice.md`). ``
- sai: "com o d100" (o engine já imprime o d100 na linha 🔮).

**c) `gm/combat.md` §2, saldo −11 B**: a frase atual convida ao resumo.

- atual: `Um turno do engine pode cobrir uma rodada inteira (várias rolagens e` / `operações) — o que importa é persistir antes de narrar.`
- novo: `Uma rodada por turno, narrada e com menu, nunca resumo de várias; a` / `` forma, com 🎵, em `combat.json#round_narration`. ``

**d) `.agents/skills/rpg-combat/SKILL.md`, saldo −4 B**

- atual: `Ritmo: uma rodada ou ação por turno, menu a cada ação; luta no patamar do PC` / `` nunca vira resumo (`policies/narration.md` §1-A). ``
- novo: `Ritmo: uma rodada por turno, com menu; luta no patamar do PC ou de um` / `` aliado nunca vira resumo (`policies/narration.md` §1-A). ``

### 5. Travas no ponto de uso (recusa no `apply`)

- **`ROUND_WITHOUT_MENU`**: turno `combat.round` com `menu: null` é recusado. A rodada é a unidade e
  sempre devolve a vez ao jogador, mesmo com o PC fora da luta. Reprova: T000040 e T000041. Passa:
  T000191–T000194 da klein.
- **`TURN_SKIPPED`**: o `combat.round` grava `round: {"n", "turns": [{"actor", "did", "rolls"?,
  "condition"?}]}`, e o engine recusa se um participante vivo do `encounter.json#order` fica sem
  entrada. "did" pode ser sem dado ("o Infinito barra"; "presa: tenta arrancar a perna, falha, r4").
  Reprova: a rodada 1 do T000040 sem a aranha. Passa: a mesma com `{"actor": "npc_aranha_labirinto",
  "did": "presa pelos nervos: teste de VIT para sair, falha"}`.
- **`CONTROL_VS_AC`** (aviso, não recusa, porque a forma é do GM): `check` contra `ac:<alvo>` cujo
  `purpose` ou traço tem palavra de controle (`combat.json#conditions.controlado.words`: controla,
  prende, domina, imobiliza, paralisa) lembra que controle é teste de resistência do alvo. Medir o
  disparo nas duas mesas antes de entrar; se acertar menos de 2 em 3, fica fora (o DEV decide).

### 6. OOC à `dante_silbern` (depois da leva)

1. As regras novas de rodada (uma por turno, a ordem à vista, a vez do inimigo, a saída do controle
   por VIT ou CON).
2. O DNA ganha `## Trilha`, pela pesquisa dos Quincy da mesa antiga (tag `arquivo/mestre-grokbot`,
   `campaigns/dante_silverhawk/gm/research/quincy_visual.md` e `quincy_assinaturas.json`):
   - trilha de Bleach, *Thousand-Year Blood War*: Shiro Sagisu, orquestra e coro (London Studio
     Orchestra, Abbey Road; [vgmdb](https://vgmdb.net/album/130777));
   - **coro e sino são trilha de momento sagrado e grande** (Vollständig e Auswählen: no anime,
     sinos de igreja; ep. 369, 382, 385 e 391), nunca de toda flecha;
   - a luta comum leva cordas e percussão; o som da cena segue a paleta que o DNA já tem (estalo,
     zumbido, cristal);
   - copiar o `quincy_assinaturas.json` da tag para `campaigns/dante_silbern/gm/` (antecipação,
     impacto, som, cor e gesto por poder, dos 6 clipes), com a regra dele: o que a campanha mudou
     vale sobre o clipe.
3. Sem retcon: os turnos aplicados ficam. A próxima luta já roda assim.

## Recomendação do Designer

Aplicar tudo. A falta grave do autor (rodada pulada para resumo) fica fechada por duas recusas
(`ROUND_WITHOUT_MENU`, `TURN_SKIPPED`), e a causa no texto fecha pela troca (a). O controle ganha
regra com saída, no molde que o autor pediu (D&D), traduzido para os atributos daqui. A trilha
entra como linha de margem só nas viradas, sem custo por turno fora da luta. As quatro trocas têm
saldo negativo, e o resto é JSON lido sob demanda. Agnóstico: `rules/`, `policies/`, `gm/`, a skill
e o engine.
