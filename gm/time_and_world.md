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
  período; vencido hoje onde o PC está vira lembrete: jogue a cena);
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
  (aparece, manda recado, procura o PC), pela `trajectory` dele.
- **Quem entra no ciclo de iniciativa.** Quem tem `next_initiative` vence na
  data, qualquer que seja o vínculo (é assim que Thomas, Lorenz e Mirabel
  seguem agindo com vínculo 0–1). Sem data, vence no próximo tick quem tem
  vínculo ≥ `rules/social.json#cast_rotation.bond_at_least` **ou** um motivo
  ativo em `agent_state` (intenção, objetivo ativo ou plano). Depois que
  age com `"initiative": true`, a data se grava sozinha. Vínculo baixo sem
  motivo (serviço pago, elenco de passagem) fica fora; para pôr alguém no
  ciclo, grave a intenção dele ou a data.
- **Iniciativa não é vir procurar o PC.** É o NPC avançar o próprio plano,
  quase sempre fora de cena e na escala dele: a taberneira espalha a
  história do herói (fama, rumor), a dona da casa recusa vender informação
  a quem vigia o PC. Só procura o PC quem tem motivo ligado a ele (a
  estudiosa que quer ler o disco de dia, a irmã com medo de ser deixada).
- **Vínculo é o nível honesto que as cenas construíram** (`bond_rules`):
  serviço pago não sobe vínculo, e 0 (conhecido, sem romance) é registro
  válido. Cena íntima sem aresta avisa `BOND_UNRECORDED`. Número gravado
  errado se corrige por `/retcon`, num turno `meta.retcon` só (o limite de
  ±1 por turno não vale para retcon; `meta.ledger` não é retcon).
  Marque `"initiative": true` na decisão para zerar o contador. Sem
  `next_initiative` na decisão, a próxima iniciativa do NPC vai sozinha
  para o dia do ciclo dele, perto de hoje +
  `rules/social.json#npc_initiative.default_interval_days` (se a atual já
  venceu): cada NPC tem a sua fase, e o elenco vence em turmas, não todo
  no mesmo dia. Grave a data quando o plano dele pedir outra.
- Iniciativa tem tamanho: entra na altitude da cena e não abre arco
  sozinha (narutorpg 45-C-2). Teste: "se o PC ignorar, isto some?"
- Toda ação pública relevante do PC gera reação de ao menos uma facção ou
  NPC no turno ou na sessão seguinte.
- Fios: mantenha 3–5 ativos de naturezas diferentes (o `validate` avisa);
  fio ignorado avança e gera **consequência natural**, nunca punição.
- Facção nova ou ameaça política nova entra **primeiro** no mapa político
  (`world/political_map.json`), com relação e agenda; só depois age.

## Time skip (`/skip <período> foco <atividade>`, SM §13)

1. Declare o período e o foco.
2. Avance em passos (semana ou mês): `time advance … --kind time.skip`.
   A cada passo, trate as pendências.
3. Processe **todos os fluxos**: treino (`training.*.hours`, tempos de
   `rules/progression.json`; Santo+ sem tutor leva ×1,5, salvo traço
   `self_taught`; o rank só sobe com o feito em cena), relógio de treino da
   arte em foco (`engine train … --weeks N`: o marco vira +1 atributo ou
   técnica nova, escolha do jogador), finanças (renda − custo de vida), vínculos (evoluem, mas o nível
   **não sobe** em skip), família, mundo (política, guerras, preços,
   mortes), fama (rumores).
4. **Interrompa** se surgir: carta que muda tudo, morte próxima, catástrofe,
   oportunidade única, decisão que é do jogador.
5. Volte com uma cena que **mostre** o tempo passado.

O skip acelera o relógio; nunca decide pelo jogador nem pula recompensas.
