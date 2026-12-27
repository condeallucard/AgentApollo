# Tempo e mundo vivo

## Relógio

- `world/clock.json` no calendário do universo (Mushoku: K + ano, 4
  estações de 90 dias — divisão em estações = adaptação do RPG).
- O tempo **só avança jogando**: cada turno declara `time.advance_minutes`.
  Referência: conversa curta 5–15 min · cena 30–60 · descanso longo 480 ·
  viagem pelos dias de `rules/travel.json` (com o dial de deslocamento do
  PC; o resto do mundo segue o ritmo canônico).
- Fechar a sessão não faz o tempo passar.

## Tick do mundo (automático quando o dia muda)

Qualquer turno que mude o dia roda o tick; para passar tempo sem ação:

```bash
python3 -m engine time advance <c> --days 3 --kind time.travel --note "Viagem até Ars"
```

O engine faz o determinístico e **lista** o que pede decisão:
- ⏰ relógios de facção e 🧵 de fios avançam pela cadência; cheios viram
  evento (`type: clock`) → **decida o que isso muda na ficção**;
- 📅 eventos agendados vencidos disparam (com `at`, só quando o relógio chega ao
  período; vencido hoje onde o PC está espera a cena: jogue-a; com o PC entre os
  atores, nunca sai sem ele: sem a cena, não aconteceu);
- 🗣️ rumores chegam às regiões (viram conhecimento regional);
- ▶ iniciativa vencida de NPCs (dizendo se o NPC está em cena), prazos de
  quest, condições que terminaram, troca de estação e **recuperação**: quem
  (PC e presentes) descansou abaixo do máximo de PV ou mana — aplique o
  repouso do período (`combat.json#hp_recovery`, `magic.json#recovery`).
  O gatilho é o **descanso**, não a virada da data: turno `rest.*` ou
  `time.rest`, um dia inteiro de tick/skip, ou `time.rest` declarado num
  turno composto (`"time": {"advance_minutes": 300, "rest": "full_sleep"}`,
  a chave da regra de recuperação). Dormir da madrugada à manhã do mesmo dia
  recupera; conversar até depois da meia-noite, não. Aplique a recuperação
  no próprio turno do descanso: quem já está no máximo depois dele sai da
  lista.

Para cada pendência: papel World (facções, condições, domínio) ou papel NPC
(`rpg-npc-act`), registrado num turno `world.*` com eventos `offscreen: true`
e testemunhas reais (quem estava lá).

## Mundo vivo (SM §38)

- A cada `config.npc_initiative_every_turns` turnos de cena, um NPC
  estabelecido age por conta própria. O `recap` avisa quando passou, e o
  `apply` também (`▶ pendente: Mundo vivo…`) no turno quieto: nenhum NPC
  além do patrono decidiu nada e não é combate. Cena cheia de NPCs reagindo
  já é mundo vivo; quem toma a iniciativa pode ser alguém presente (puxa o
  assunto, convida, pede para treinar, declara-se) ou alguém de fora
  (avança o próprio plano, longe do PC), pela `trajectory` dele.
- **Quem entra no ciclo de iniciativa.** Quem tem `next_initiative` vence na
  data, qualquer que seja o vínculo. Sem data, vence no próximo tick quem tem
  vínculo ≥ `rules/social.json#cast_rotation.bond_at_least` **ou** um motivo
  ativo em `agent_state` (intenção, objetivo ativo ou plano). Vínculo baixo sem
  motivo (serviço pago, elenco de passagem) fica fora; para pôr alguém no
  ciclo, grave a intenção dele ou a data.
- **Iniciativa não é vir procurar o PC.** É o NPC avançar o próprio plano,
  quase sempre fora de cena e na escala dele: a taberneira espalha a
  história do herói (fama, rumor), a dona da casa recusa vender informação
  a quem vigia o PC. Só procura o PC quem tem motivo ligado a ele (a
  estudiosa que quer ver o achado dele, a irmã com medo de ser deixada).
- **Vínculo é o nível honesto que as cenas construíram** (`bond_rules`):
  serviço pago não sobe, e 0 (conhecido, sem romance) é registro válido.
  Número gravado errado se corrige por `/retcon` (turno `meta.retcon`).
- **A data da próxima iniciativa:** `"initiative": true` na decisão zera o
  contador; sem `next_initiative`, a próxima vai sozinha para o dia do ciclo
  do NPC (perto de hoje + `rules/social.json#npc_initiative.default_interval_days`),
  e o elenco vence em turmas. Grave a data quando o plano dele pedir outra.
- Tamanho da iniciativa ("se o PC ignorar, isto some?"), reação a ação
  pública, 3–5 fios e mapa político primeiro: `policies/gm_conduct.md` §3–§5.

## Time skip (`/skip <período> foco <atividade>`, SM §13)

1. Declare o período e o foco.
2. Avance em passos (semana ou mês): `time advance … --kind time.skip`.
   A cada passo, trate as pendências; o engine para no dia do PC (⏸️).
3. Processe **todos os fluxos**: treino (a rotina da ficha soma só;
   fora dela, `--training quem:arte` no `time advance` e no `travel`; o rank
   só sobe com o feito em cena), relógio de treino (`engine train` do que
   o `TRAINING_WEEK_DUE` lista; o marco é escolha do jogador),
   finanças (renda − custo de vida; mesada no fechamento da estação),
   vínculos (evoluem, mas o nível **não sobe** em skip), família, mundo
   (política, guerras, preços, mortes), fama (rumores).
4. **Interrompa** se surgir: carta que muda tudo, morte próxima, catástrofe,
   oportunidade única, decisão que é do jogador.
5. Volte com uma cena que **mostre** o tempo passado.
6. Salto pedido em cena ("depois do jantar"): a cena pendente vira
   montagem (`--fulfills`) e para no item 4; o PC fica onde estava, sem
   ação nova, até o mundo vir a ele.

O skip acelera o relógio; nunca decide pelo jogador nem pula recompensas.
