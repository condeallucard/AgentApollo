# Medição da narração — 2026-10-04

> Primeira aplicação das duas camadas de `gm/narration_review.md`: auditoria
> automática (`engine narration`) e rubrica humana (16 pontos). Amostra: as
> duas narrações da demo (escritas antes) e duas escritas no playtest, numa
> cópia isolada da demo, a partir de rolagens reais.

| Turno | Cena | Registro | Auditoria | Rubrica | O que falhou |
|---|---|---|---|---|---|
| demo T000001 | abertura na guilda | vida | 88 % | 12/16 | **menu 5+1 ausente do texto** (o `recap` serve o menu, mas a narração não o traz); peso do mundo pouco presente |
| demo T000002 | pedido de adiantamento a Hanna | vida | 100 % | 15/16 | 6 parágrafos para cena de vida (dentro da tolerância); duas faces discretas |
| playtest T4 | Lilia entra na quest | vida | 100 % | 13/16 | **1º parágrafo parafraseia o jogador** ("faz a proposta do jeito que pensou") — recapitulação e interioridade do PC que a auditoria não pegou (sobreposição < 70 %) |
| playtest T6 | primeira rodada no celeiro | tensão | 100 % | 13/16 | **traço físico inventado** ("focinho branco") que a ficha não tem; Lilia sem fala em combate (voz da ficha ausente) |

**Média:** auditoria 97 % · rubrica 13,25/16 (83 %).

## Leitura

- A camada automática pega falha estrutural (menu ausente, id vazando,
  rolagem escondida) e é barata: deve rodar em toda sessão.
- As falhas mais frequentes da amostra são **qualitativas**: paráfrase do
  jogador, interioridade do PC e invenção de detalhe fora do registro. Só a
  rubrica as vê — por isso ela entra no `/salvar`.
- Conduta derivada para o GM (vale para qualquer agente): abrir a resposta
  pelo mundo, não pela ação do PC; descrever só o que está na ficha (se a
  cena precisa distinguir dois NPCs iguais, registre a diferença antes de
  narrá-la); dar fala ao NPC presente que tem voz na ficha.

---

# Medição da narração — rodada 2 (2026-10-04)

> Sessão curta jogada numa sandbox (`dev/playtest/driver.py`) com Edric
> Whitestag (Reencarnado, CAR 22, água Rei, Herança "Maré Silenciosa" em
> liberação inicial), barão de Brisa. Quatro narrações escritas a partir do
> estado aplicado e de rolagens reais.

| Turno | Cena | Registro | Auditoria (antes → com `PERSIST_FIRST`) | Rubrica | O que falhou |
|---|---|---|---|---|---|
| T4 | Edric atravessa a feira a pé | vida | 100 % → 86 % | 13/16 | **epíteto antecipado**: a multidão diz "o que segurou o rio" um turno antes do feito existir (fato inventado); presença pública e CAR 22 bem mostrados (a rua para, a mãe ergue o filho) |
| T5 | a represa rompe; Maré Silenciosa | épico | 100 % → 88 % | 13/16 | **NPC descrito antes de existir**: "barqueira alta, de trança loira até a cintura" no texto e no menu, criada só no T6; decupagem completa (estalo, nome, parede parada, "O rio para.", corte de reação, criança na ponte), sem a batida de silêncio no fim |
| T6 | Sigrun conta o que viu | vida | 100 % | 15/16 | primeira aparição com corpo da ficha e voz do Norte; para antes da decisão |
| T7 | conselho e a cantaria (CAR rolado) | vida | 100 % | 14/16 | rolagem e procedência visíveis, desfecho pelo grau; o tesoureiro sem nome é figurante aceitável, mas a vila ainda não tem conselho registrado |

**Média:** auditoria 100 % (cega aos dois erros) → 94 % com a checagem nova ·
rubrica 13,75/16 (86 %).

## Leitura

- Os dois piores erros eram de **ordem**: a prosa adiantou o que o estado só
  registrou depois. Olhando um turno isolado a máquina não tinha como ver;
  olhando a sequência, tem. Daí `PERSIST_FIRST` na auditoria: NPC cuja
  aparência (≥ 3 palavras) aparece antes de a ficha existir, e epíteto dito
  antes de entrar em `world/fame.json` (`test_narration.py`).
- Conduta reforçada: quem aparece em cena com traço físico já é ficha —
  crie o NPC no MESMO turno em que ele é visto pela primeira vez; epíteto e
  rumor nascem depois do feito, nunca antes.
- O que segue só na rubrica: a batida de silêncio do épico, e figurantes que
  falam por instituições ainda sem ficha (o "conselho da vila").
