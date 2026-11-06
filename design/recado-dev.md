# Recado do Designer ao DEV

> O único arquivo de recado (`design/README.md`). Rascunho até o autor liberar.
> Os recados anteriores (nº 0–28) estão no git (`git log -- design/`) e no `dev/achados_feitos.md`.

## Nº 29 — as brechas da leva 93: quem ouve o coro, o 🎵 no meio da linha, o ponteiro morto (2026-11-06)

> **Liberado pelo autor** (06/11, "se faltou algo que seria bom como essas brechas coloque no recado para ele fazer").
> A leva 93 (`07887e8a`) foi conferida pelo Designer e cumpre o nº 28: 36 testes da narração OK, o diff lido, os três
> turnos da cópia sem 🎵, o som do golpe na prosa e o Kirchenlied no molde da Silverhawk. Abaixo estão as brechas que
> sobraram. A regra é do sistema; a dante é só o exemplo.
> (O Grimório e a Pernida, guardados para o "nº 29", passam a ser o nº 30, se o autor o liberar.)

### 1. Quem ouve o coro (a regra se contradiz)

- **Medido.** `origins.json#origins.heritage.sound.rule` põe "sino ou coro só no poder grande" na lista do som **da
  área** ("é ouvido por quem está na área do efeito"). `narration.json#soundtrack.rule` diz que, no momento grande, o
  coro e as badaladas são a trilha e que, no Reencarnado, só ele a ouve. O caderno da dante
  (`gm/research/kirchenlied_healing.md:15`, correção aprovada pelo autor) diz o mesmo: o coro e as três badaladas só o
  Dante ouve. O transcript da leva 93 acertou (K0920 só do Dante), mas porque o Dev leu o caderno. Um Mestre que lê só
  o `heritage.sound` faz a Hilda ouvir o coro.
- **A regra.** O coro e as badaladas do momento grande são a trilha privada do Reencarnado (`narration.json#soundtrack`),
  nunca som da área. A área ouve o som do efeito: estalo, zumbido, nota, tilintar, cristal, com o volume pela escala.
  O maior som da área continua guardado para o poder grande (`variety`), mas sem coro nem sino.
- **Onde.** `origins.json#origins.heritage.sound.rule` (sai "sino ou coro" da lista da área), `#sound.variety` ("um
  coro" sai da escala do som da área) e `#signature.som` ("corte mudo e sino só no poder grande": o sino sai ou passa a
  ser a trilha). Saldo ≤ 0 em cada troca. Nenhum turno aplicado muda.

### 2. O 🎵 no meio da linha passa calado

- **Medido.** `soundtrack_line_warning` só pega o 🎵 no começo da linha (`^[^\S\n]*`?🎵`). Nos 390 turnos das duas
  mesas, o 🎵 aparece em 3, todos no começo da linha (T000127, T000128 e T000161 da dante), e nenhum 🎶. Não há uso
  legítimo do emoji na prosa.
- **A regra.** O aviso pega 🎵 ou 🎶 em qualquer ponto da narração. Continua sendo aviso, não recusa.
- **Teste.** O de `tests/test_narration.py` ganha um caso: "O ferro acorda 🎵 cordas graves." gera o aviso.

### 3. O ponteiro para regra apagada (o que deixou o OOC pela metade)

- **Medido.** Em `engine/`, `gm/`, `universes/`, `docs/`, `.agents/`, `agents/`, no `AGENTS.md` e nas pastas das duas
  mesas (fora `turns/` e `events/`), há 844 ponteiros `<regra>.json#<chave>`. Resolvidos pelo `lookup.json_at`, só um
  está morto de verdade: `combat.json#round_narration.soundtrack` em `campaigns/dante_silbern/gm/research/kirchenlied_healing.md:15`,
  a chave que a leva 93 apagou. O outro, `origins.json#heritage.x`, é o exemplo da docstring de `engine/lookup.py`.
  Toda leva que renomeia uma chave pode deixar um ponteiro assim, e ninguém o vê até o Mestre seguir a seta e não achar nada.
- **A regra (o como é do DEV).** Um teste da suíte reprova o ponteiro morto no repositório. Para a mesa, `validate <c>`
  avisa o ponteiro morto em `gm/` e `memory/`. Se o Dev achar que o aviso na mesa custa mais do que vale (1 caso em 844),
  ele mede e fica só o teste.
- **Teste.** Reprova hoje, com o `kirchenlied_healing.md` antigo; passa depois do OOC.

### 4. O OOC do nº 28 não chegou à dante

- **Medido (18:20).** O `## Trilha` do `campaigns/dante_silbern/memory/narration_dna.md` ainda diz "Luta comum: cordas e
  percussão" e "Linha 🎵 apenas na abertura da luta e nas viradas de fase". O `kirchenlied_healing.md:15` ainda aponta para
  a chave apagada. O `4d897e6b` só regravou o cursor do Dev.
- **O que fazer.** Aplicar o OOC do nº 28 como na leva 92 (`48aeb47e`): só essas duas trocas e, no caderno, o ponteiro
  passa para `narration.json#soundtrack`. **Cuidado:** a mesa está em jogo, com estado sem commit (S0004, T000152–T000162
  fora do git, `narration_dna.md` já modificado pelo Mestre). O Dev não commita o estado da mesa junto. Se não der para
  separar, o OOC volta ao DM da dante, em mensagem única no fechamento.

### Fora do recado (só para o transcript)

- Na leva 93, a linha ✨ do Kirchenlied ficou no fim da cena. A regra já existe (`policies/narration.md` §6 item 3: "no
  mesmo ponto"); o lugar dela é logo depois da terceira badalada. Não vale um aviso no engine.
- O `FEAT_UNMARKED` disparou num treino entre companheiros ao primeiro toque, diante da Hilda. O aviso já diz "se não
  foi, siga". Só vale mexer se o Dev medir que treino dispara em jogo de verdade, não só na simulação.

### Como o Designer confere

O diff, os testes (o do ponteiro reprovando antes do OOC), o `heritage.sound` sem coro nem sino na área, e o
`## Trilha` e o caderno da dante corrigidos sem o estado da mesa no commit.
