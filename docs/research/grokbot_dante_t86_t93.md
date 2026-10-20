# Achados do Grok, dante_silverhawk T000086–T000096 (2026-10-20)

Origem: `origin/mestre-grokbot` `abbee11`, `53bfb83` e `52042e2` (`dev/achados_grokbot.md`). Decisões do autor pelo pop-up de
2026-10-20 (todas pela recomendação). Medido no histórico real da `klein_caelwyn` (T000001–T000209) e da
`dante_silverhawk` (`git show origin/mestre-grokbot:…`).

## 1. Sobrecarga × escala (T000090)

O fogo santo da ficha, com sobrecarga ×2 e canto pleno (vale ×3), dá ×6 e o `cast` dizia "rank efetivo rei", com custo
e dano de rei; o `scale` usava o rank da ficha (santo). Nenhuma regra dizia qual vale quando as duas se encontram.

- **Decisão (meio-termo):** a escala usa o rank da ficha. O rank efetivo vale em custo, dano e potência, e só no choque
  de potência pura (feitiço contra barreira, aura, muro, armadura) sobe um degrau da escala, no máximo até vantagem,
  nunca até narrado. Efeito próprio de rank mais alto exige o rank na ficha.
- **Engine:** `scale --potencia <rank efetivo>` (`engine/checks.py#run_scale`); a linha ⚖️ diz "rank da ficha"; o ⚙️
  do `cast` diz que a escala é da ficha e dá o comando quando o efetivo difere. Regra em
  `ranks.json#scale_resolution.potency` e `magic.json#overcharge.effective_rank_scope`.
- **Fora:** o rank efetivo inteiro na escala (opção 1 do Grok): quem tem mana de sobra passaria a "narrado" contra tudo
  um rank abaixo.

Fonte do cânone (trazida pelo Grok; não conferida aqui): o Canhão de Pedra é Terra intermediária e o de Rudeus fura o
Touki de Orsted e de Badigadi; o título do mago vem do feitiço mais alto que ele lança
([Magic Spells](https://mushokutensei.fandom.com/wiki/Magic_Spells); [Magic](https://mushokutensei.fandom.com/wiki/Magic)).
Potência não é domínio.

## 2. Poder nomeado pelo jogador virou Herança (T000089, retcon T000090–T000091)

"Feuer Bogen" (fogo, em alemão) foi mapeado por efeito no Qual Kreis da Herança (terra); o jogador queria o fogo da ficha.

- **Regra** (`origins.json#heritage.protocol`): mapear por efeito é para traduzir a obra na criação; no lance, o
  elemento ou a escola declarada, também em outra língua, vence; nome que não bate com a ficha ou cabe em duas
  disciplinas vira pergunta numa linha antes de aplicar. A entrada da ficha leva o efeito canônico com a fonte
  (decisão do autor: no protocolo, sem campo novo).
- **Engine:** o ✨ do `cast` com liberação diz o poder herdado ("liberação contida de Qual Kreis").
- **Redutor de custo** (decisão do autor): vale na disciplina inteira que hospeda o poder herdado, como o engine já
  fazia; "feitiços da Herança" num traço se lê assim. Não muda nada na Klein (Seis Olhos ×0,2).

## 3. Contida vista por testemunhas (T000089)

Decisão do autor: a contida tem a aparência da disciplina que hospeda o poder (o que um mago comum faria) e quem vê não
vê anomalia; efeito que só a obra-fonte tem declara a natureza e é inicial, com a fama que já existe
(`origins.json#heritage.release_stages.contida`). Sem código.

## 4. A auditoria reprovava a linha ⚖️ (T000088)

`engine/narration.py` passa a tratar ⚖️ como linha de mecânica (procedência mostrada de propósito), como 🎲 e ⚙️; e
`policies/narration.md` §6 item 2 diz que ela vai na narração.

## 5. `THREAD_STALE` com o quadro cheio (T000086)

Com todas as revelações achadas, o aviso pedia "a próxima revelação", que não existe. Agora pede avanço numa pergunta
aberta ou um passo concreto rumo à verdade, com custo, e lembra que o quadro abaixo do máximo pode ganhar revelação nova
ligada a uma pergunta (`engine/validate.py`).

## 6. `mundo:C` dava vantagem numa tarefa sem oponente (T000092)

A letra da CD virava rank de oponente e a escala dava vantagem: a letra decidia o dado duas vezes.

- **Medida:** 3 checks nas duas mesas (klein T055 e T189, dante T092), todos com vantagem, nenhum com desvantagem.
- **Decisão:** no `mundo:`/`threat:` sem oponente, a letra só dá o piso narrativo (2+ ranks acima); sem vantagem nem
  desvantagem de 1 rank. Com `--vs` ou `--vs-rank` há oponente, e a escala é a de sempre
  (`ranks.json#scale_resolution.world_tasks`; `engine/checks.py`). Sem compensação à Klein (2 checks em 209 turnos).
- **Fora:** a régua própria de mira e alcance (CD por distância).

## 7. Extras sem ficha não guardavam conhecimento (T000092)

Decisão do autor: portador de grupo `_group_<nome>`, ao lado de `_region_` e `_faction_`, sem ficha. O primeiro saber
leva `"group": {"who", "size", "where"?}`, gravado no arquivo de conhecimento; grupo sem isso não existe (`REF`). No
montador: `know _group_<nome> "…" --source witnessed --group "<quem>" --size N --where <loc>`
(`engine/knowledge.py#group_ok`).

## 8. Manter feitiço contínuo (T000092–T000093)

Decisão do autor (`magic.json#sustain`): manter é grátis enquanto o efeito dura; lançar um segundo com o primeiro de pé
pede CON CD 10 (falha: o primeiro cai); dano em quem mantém pede CON 10 + dano, como o canto (falha: cai, sem devolver
mana). Poder passivo da ficha, sempre ligado (o Infinito da Klein), não é efeito mantido. O "continuous" do
`work_scale` é o tempo de erguer a obra. Sem código: o GM rola com o `check`. Régua: a interrupção do canto
(`magic.json#incantation`) e a concentração do 5e (um efeito por vez e teste de CON ao sofrer dano, no SRD 5.1), da qual
ficou de fora o "um por vez": aqui o segundo efeito pede teste, não derruba o primeiro.

## 9. Mesma CD social, margens diferentes com e sem ficha (T000093/T000096, `52042e2`)

Intimidação de Dante contra o mesmo mago: sem ficha, `vs:profissional` dava CD 13 e faixa profissional (2 acima, "com
sobra"); com ficha (CAR 13 + ofício profissional), CD 13 e faixa do CAR cru, gente comum (3 acima, "escala"). Ganhar ficha
deixava o NPC mais fácil de quebrar.

- **Correção (sem decisão nova: iguala a ficha à categoria, que já é a regra):** o ofício (`profile.social_category`)
  também sobe a faixa da tarefa, como na categoria (`engine/checks.py#_vs_dc`; `attributes.json#task_bands.social`).
- **Medida:** 8 testes sociais contra ficha com ofício nas duas mesas; 6 teriam outra faixa, todos na dante (Edric
  T012/T013, Greta T025, Ivo T052, Leon T060, o mago T096), todos feitos casuais; na klein, nenhum.

## 10. Ficha criada no turno não valia no teste do mesmo turno (T000094/T000095, `52042e2`)

O `check` já lê a ficha criada no turno proposto quando recebe `--turn T…` (`engine/checks.py#_who`); o GM rolou sem
`--turn` e descartou o turno. A recusa agora diz isso ("ficha criada no turno proposto vale com --turn T…").

## Orçamento

Só a linha ⚖️ entrou em texto de regra; paga encurtando o exemplo do "Pai" (`narration.md` §6 item 4). O resto vive nos
JSON de regra. Regras: 178 985 de 179 000.
