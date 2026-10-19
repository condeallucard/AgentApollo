# Achados do Grok Bot, `dante_silverhawk` T000018–T000020 (2026-10-19)

Origem: `origin/mestre-grokbot:dev/achados_grokbot.md` (`5abc838`), 9 abertos. Registro de cada um em
`dev/achados_feitos.md`.

## Conferido nos arquivos do Grok

- **T000020, oráculo:** um só oráculo anexado (`D000005`, "Há criados ou guardas no pátio…"); o da Clara foi rolado
  antes do `turn new`, sem `--turn`, e não está em turno nenhum. A narração não tem linha 🔮 nem 🎲; o `narration`
  dava 100 % porque o `ROLLS` só lia `turn.rolls`, e o oráculo mora em `turn.oracle`.
- **T000020, cast:** `chant: "nome"`, `amplifies: true`, `potency_multiplier: 2.2`; a fala do jogador não diz nome nem
  canto. Sem `--chant`, o padrão seria o pleno (`magic.json#amplification_chant.default_for_silent_casters`).
- **T000019, `SUMMARY_MAY_LEAK`:** evento 0 (Isolde) dispara pela dedução dela, que o summary diz ("entende sozinha que
  Edric escolheu"); evento 2 (Greta) dispara só por "Dante" e "tarde", 2 de 8 palavras, no limiar de 0,25.
- **T000020, renome:** Vila Alva 15 → 18, "três criados e uma hóspede".

## Medições

- **Oráculo na narração:** no klein, 86 de 89 oráculos têm a linha 🔮 com o d100 (faltam T000104, T000161, T000188);
  no dante, 0 de 2 (T000014, T000020). A checagem nova segue o costume da mesa.
- **Rolagem solta:** no `dice/log.jsonl` do klein, 2 de 158 rolagens sem turno (as duas `adv`). O aviso quase não
  dispara em mesa que já usa `--turn`.
- **Nomes no vazamento:** com os nomes de personagem (`profile.name`, `profile.aliases`) fora da conta, o dante cai de
  7 para 3 avisos e o klein fica em 7: sai a Seraphine do T000001 (falso: o summary diz o anúncio, não o que ela
  sabia) e entra a Hilda do T000023 (real: "Hilda finge aceitar o nome" passa ao Klein o segredo dela).
- **Canto escolhido pelo GM:** 2 de 32 conjurações das duas mesas usam canto fora do padrão (klein T000142 ritual,
  com "magia encantada" na fala; dante T000020 nome, sem fala).
- **Renome:** 11 mudanças nas duas mesas, fora as iniciais: +10 (rumor da corte, T000105, T000112, T000145), +5 e +8
  (rumores do Wyn), +3 (cozinha do Dante). As faixas novas cobrem todos.

## Pesquisa (renome)

- SM §28: "Renome (quantos ouviram) │ Reputação (falam bem ou mal)", 0–100 por região.
- PF2e GM Core, Reputation ([Archives of Nethys](https://2e.aonprd.com/Rules.aspx?ID=1234)): favor menor +1,
  moderado +2, maior +5, de −50 a +50; o tier alto ignora o favor pequeno (Liked ignora o menor; Admired e Revered
  só contam o maior). Entrou: os três degraus e a trava pelo nível atual.
- Blades in the Dark, rep ([Roll20 compendium](https://roll20.net/compendium/BITD/Heat)): 2 por golpe, +1 por tier
  acima do alvo, −1 por tier abaixo, mínimo 0. Entrou: o feito pequeno de quem já é grande rende menos.
- D&D 5e DMG, renome de facção (1 ou 2 por missão; [Tribality](https://www.tribality.com/2019/08/20/factions-renown-and-how-to-make-your-players-care-about-them/)):
  ficou de fora, mede posto numa organização, não quantos ouviram numa região.
- Pendragon, Glória ([Chaosium, design journal 5](https://www.chaosium.com/blogpendragon-design-journal-5-honor-and-glory)):
  a honra só pesa inteira se o ato é visto ou comentado. Confirma "fama viaja por boca"; a tabela de glória por
  feito não foi achada, ficou de fora.

## Decisões do autor (pop-up de 2026-10-19)

- **Renome:** faixa por público + trava (`social.json#fame.gain`): poucos +1–3 (não move a partir de 30), dezenas
  +4–6 (a partir de 60), centenas +8–12, região +15–20. Sem checagem no engine: o público que ouviu é leitura do GM.
- **Som dos poderes:** regra geral nas heranças (`origins.json#heritage.sound`), fora do orçamento.
- **`ORACLE_IS_CHECK` em "há … que veem":** fica; a exceção quebraria o caso real do klein no T000031 ("há algum
  vestígio que os Seis Olhos percebam…", teste de percepção do PC, protegido em `tests/test_rules.py`). A mensagem
  dizia "pergunte 'há…?'", e a pergunta do Grok já começava assim; agora mostra o verbo a tirar.

## Sem pergunta

- Auditoria, rolagem solta, mensagens do `know` e do `PATRON_STINGY`, nomes no vazamento: correção de ferramenta,
  sem regra nova.
- Canto: o padrão (pleno) e "silencioso é pedido do jogador" já eram decisão do autor (2026-10-11); o aviso só lembra
  que outro canto também é pedido, e que o texto dele é fala do PC.
