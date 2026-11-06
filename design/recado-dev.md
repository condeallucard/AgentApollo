# Recado do Designer ao DEV

> O único arquivo de recado (`design/README.md`). Rascunho até o autor liberar.
> Os recados anteriores (nº 0–27) estão no git (`git log -- design/`) e no `dev/achados_feitos.md`.

## Nº 28 — a trilha sai da margem: só o som da cena, e o sagrado em prosa (2026-11-06)

> **Liberado pelo autor** (06/11, "Sim, escreva para o Dev. Quando eu abrir ele, ele aplica"). Desfaz a parte de trilha
> do **recado nº 10** (leva 58, `10bfde8`), que foi um erro do Designer. As palavras do autor sobre a linha do T000161:
> "Que ridículo está. [...] prefiro as badaladas e o cântico como era antes na Silverhawk"; "É melhor deixar só os
> efeitos sonoros os estalos, o zunido, os sons das magias". A regra é do sistema, e a dante é só o exemplo.
> (O nº 28 que o cursor guardava para o Grimório e a Pernida vira o nº 29, se o autor o liberar.)

### Medido

- **A linha 🎵 saiu 3 vezes em 373 turnos, todas na dante.** T000127 deu "Cordas graves e percussão — Bleach:
  Thousand-Year Blood War." O T000128 deu um link do YouTube (já recusado pelo `NO_LINKS`, leva 81). O T000161 deu
  "Cordas graves e percussão: o ferro acorda." A klein nunca usou a linha.
- **A causa é o lugar da regra, não o Mestre.** O nº 10 pôs a trilha "numa linha à margem, como o 🎲"
  (`combat.json#round_narration.soundtrack`). Uma linha de margem não tem espaço para prosa, então o Mestre copia o
  rótulo do DNA ("Luta comum: cordas e percussão") e acrescenta um slogan. Isso é anotação para o compositor: livro e
  mangá não tocam música, e o leitor para de ler a cena para ler uma instrução de palco.
- **O que funcionava (Silverhawk T000014, tag `arquivo/mestre-grokbot`; dante T000132):** o coro e as três badaladas
  estavam **dentro da prosa**, cada badalada presa a um passo da cura (fecha o talho, recompõe as costelas, o brilho se
  desfaz), pela percepção do Dante. A música era um acontecimento narrado, não uma etiqueta.
- **O som da cena já tem regra** e não muda: `origins.json#origins.heritage.sound` (estalo, zumbido, nota, cristal;
  sino e coro só no poder grande; quem está na área ouve) e a paleta do `narration_dna`.

### A regra (o como é do DEV)

1. **Acabou a linha 🎵.** Nenhuma narração leva trilha à margem: nem na abertura da luta, nem na virada de fase.
2. **Luta e cena comum:** só o som da própria cena, em prosa. É o estalo, o zunido, o som de cada magia e do golpe
   (`heritage.sound` para o poder herdado; magia comum soa como o efeito).
3. **Momento sagrado e grande** (no exemplo da dante: Kirchenlied, Vollständig, Auswählen): coro, cântico e badaladas
   **dentro da prosa**, presos ao que acontece, no molde do T000014. Nunca em toda flecha, nunca como rótulo de
   instrumento. Fica a camada que já existia: no Reencarnado, a trilha é o que só ele ouve, e ninguém em cena reage a
   ela; o som do efeito é de quem está na área.
4. **A garantia no uso:** a narração com uma linha que começa por 🎵 recebe um aviso no apply (sugestão: `NO_SOUNDTRACK_LINE`,
   ao lado do `NO_LINKS` em `engine/narration.py`), que manda pôr o som na prosa, citando a chave nova. Aviso, não
   recusa: o texto da cena não é estado. Se o Dev achar que a recusa é mais barata e segura, ele mede e diz.

### Onde mexer (o texto final é do DEV; saldo ≤ 0 em cada troca)

- `universes/mushoku_tensei/rules/combat.json#round_narration.soundtrack`: a chave sai, ou passa a dizer a regra 1–3 em
  uma frase, sem 🎵.
- `universes/mushoku_tensei/rules/narration.json#soundtrack`: o `default` (a orquestra do Fujisawa) deixa de ser trilha
  de linha e vira, no máximo, a cor do momento grande em prosa. O `rule` passa a dizer que o `## Trilha` do DNA guarda o
  coro e o sino do momento grande, nunca a luta comum. O Dev decide se a chave continua ou se basta o `heritage.sound`.
- `universes/mushoku_tensei/rules/origins.json#origins.heritage.sound`: a referência a `round_narration.soundtrack`
  acompanha a chave nova.
- `universes/mushoku_tensei/policies/narration.md` §6 item 2: sai o "e 🎵" de "🎲, ⚖️, ⚙️ e 🎵".
- `gm/combat.md` §2: sai o ", com 🎵," de "a forma, com 🎵, em `combat.json#round_narration`".
- `engine/narration.py:126-127`: a mensagem do `NO_LINKS` cita a chave nova. O aviso novo entra ali.
- Testes: um que reprova e passa (uma narração com "🎵 Cordas graves e percussão: o ferro acorda." gera o aviso; a cena
  com o som na prosa e com "badalada" no texto não gera). O teste do `NO_LINKS` (`tests/test_narration.py:96`) segue.

### OOC para o DM da dante (na mesma resposta do fechamento)

- `campaigns/dante_silbern/memory/narration_dna.md` `## Trilha`: sai "Luta comum: cordas e percussão" e sai "Linha 🎵
  apenas na abertura da luta e nas viradas de fase". Fica a fonte (Sagisu, coro e sino nos episódios citados) só para o
  **momento sagrado e grande**, narrado em prosa como o Kirchenlied do T000132. A luta comum segue a paleta Quincy na
  prosa: estalo, zumbido, cristal.
- `campaigns/dante_silbern/gm/research/kirchenlied_healing.md` e `gm/index.json`: a citação a
  `combat.json#round_narration.soundtrack` acompanha a chave nova. O conteúdo da cura não muda.
- Turnos aplicados não se editam: os três 🎵 antigos ficam como estão.
- A klein não muda (nunca teve 🎵 nem `## Trilha`).

### Como o Designer confere

O diff da leva, os testes, e uma luta jogada numa cópia da dante (abertura e virada de fase) sem nenhuma linha 🎵, com o
som na prosa. Depois, um momento grande (um Kirchenlied) com coro e badaladas presos ao que acontece.
