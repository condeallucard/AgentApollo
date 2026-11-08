# Leva 109 — o Mestre acha o que a mesa tem (simulação numa cópia da dante, T000210–T000212)

## 1. engine find Vollständig (antes: "nada no ledger, nos fatos, no conhecimento nem na memória")
```
🔎 Vollständig (nenhum id: só palavra)
🗂️ fichas: 2
   pc_dante · abilities.heritage.2.effect · …a contida; o estágio inicial da Letra (Santo) é o Vollständig do portador (pilar, asas e halo); Rei na total; sem reserva
   pc_dante · abilities.heritage.2.canon · …(a taça de sangue e a inicial); cap. 556 e 563 (o Vollständig)
📜 regras de mesa (world/table_rules.json; vencem a obra): 1
   TR0003 · …o por abates. Por confirmação do autor nesta mesa,Vollständig pressupõe Schrift e a concessão ritual adicional de Yhwach com mais sangue; não é conced…
📎 material da mesa (campaigns/<c>/gm/; leia a seção antes de dizer que não existe): 6
   world/table_rules.json, gm/yhwach_partilha.md, gm/research/quincy_canone.md §1 · Schrift, Letra, Sternritter, Vollständig, Zeichen, taça de sangue, Schutzstaffel, Leiden Hant, Sklaverei · Schrift é concessão à parte do Fragmento (T…
   gm/research/quincy_canone.md §1.3 · Vollständig ativada sozinha e passou a usar **o poder verdadeiro do X-Axis** (cap. 604, p. 9–10). Askin foi promovido ao Schutzstaffel e **por isso…
   gm/research/quincy_canone.md §1.4 · Vollständig potencializa o Schrift** e abre técnicas novas (cap. 556, p. 7–9; cap. 563, p. 13–15). - **O poder volta a Yhwach se o Sternritter morre.*…
   gm/research/quincy_canone.md §1.6 · Vollständig:** forma final moderna dos Sternritter. Usa a Leiden Hant (ou outro catalisador), faz o pilar de luz com o Zeichen, as asas e o halo, li…
   gm/yhwach_partilha.md "O que vale nesta campanha" · Vollständig, totalRei. Não confundir o poder singular com dar uma técnica idêntica a todos. - Auswählen: efeitos e progressão já escritos na ficha. O…
   gm/yhwach_partilha.md "Correção canônica e referência de ingresso — T000111–T000112" · Vollständig não são sinônimos. A pesquisa não confirmou muitos portadores deVollständig semSchrift; Letra não explicada não é Letra ausente. Depois da…
🎬 DNA da mesa (memory/narration_dna.md): 2
   …10–T000112: respeitar sigilo prévio e separar linhagem, Schrift e Vollständig conforme as decisões da mesa em `world/table_rules.json`; não inventar nomes de Schrifts canônicas.
   …0777). A fonte serve só ao momento sagrado e grande (Kirchenlied, Vollständig, Auswählen; sinos de igreja nos episódios 369, 382, 385 e 391): coro e badaladas dentro da prosa, presos ao que acontece:…
```

## 2. turn new com Qualkreis (antes: sem 📎)
```
📎 Da mesa (vence a obra; campaigns/<c>/gm/index.json): O cast --power traz a 🎨 da ficha (escala, cor, som); o gm/quincy_assinaturas.json tem o clipe de cada poder: antecipação, impacto, resíduo, som, cor e gesto. O que a campanha mudou (mecânica, custo, saber dos NPCs) vale sobre o clipe, e o clipe nunca desfaz o que já foi jogado. Som (DNA): quando a assinatura traz sino, coro ou badalada (Sankt Bogen, Auswählen, Sankt Zwinger), a área ouve; na Cura só Dante ouve. Nunca em toda flecha.
   fonte, para o detalhe: campaigns/dante_silbern/gm/quincy_assinaturas.json
```

## 3. turn new com Pernida sozinha (antes: sem 📎)
```
📎 Da mesa (vence a obra; campaigns/<c>/gm/index.json): Pernida (voz; T000114): frases curtas e curiosidade, com vontade e nome próprios; afirma, discorda, quer saber o método e o que a experiência mudou; não é mascote ingênuo e já conversa (sem regredir à fala rudimentar da obra). Poderes na ficha (Os Nervos, O Progresso; T000036): nervos que controlam ou deformam corpos e matéria, aprendem e evoluem pelo contato, regeneram e geram corpos de fragmentos e correm por flechas. Não usar a morte pela regeneração de Nemu: as fontes conflitam. Companheiro de Dante, sem romance (TR0001); rank Rei, forma humanoide.
   fonte, para o detalhe: campaigns/dante_silbern/gm/research/gerard_pernida_vozes.md, campaigns/dante_silbern/gm/conferencia_bleach.md, campaigns/dante_silbern/gm/criacao/sessao0.md
```

## 4. o radical comum não acende mais o Auswählen
```
0
```

## 5. recusa com ponteiro de regra traz o como
```
❌ [DC_WRONG_FORM] Persuasão sempre tem alguém do outro lado: a CD é a passiva de quem resiste, --dc vs:<id> (ficha) ou vs:<categoria> (comum, profissional, elite_mortal, santo_mente_treinada, rei_entidade_menor, divino); grupo: vs:a,b,comum (a maior). A ameaça mede monstro, não quem olha (SM §35; rules/checks.json#forms; achado klein_caelwyn T000146)
   📚 rules/checks.json#forms: antes do dado, quem resiste? Ninguém: mundo (--dc mundo:<rank>, a tabela de ameaça pelo rank do obstáculo). Alguém: pessoa (--dc vs:<id|categoria>[,…], a passiva de quem resiste; categoria = linha de social_dc no meio da faixa; grupo = a maior passiva). Os dois fazendo a mesma coisa: disputa (--disputa <caso> --vs <id… (inteiro: engine rules rules/checks.json#forms)
```

## 6. pedaço com flag errada diz para onde ir
```
❌ [BAD_PIECE] linha 1 (know npc_rolf 'Dante partiu' --source told --type told): unrecognized arguments: --type told (know aceita --about --confidence --event --fact --false --group --label --limit --secret --size --source --via --where; --type → o como soube é o --source (witnessed, told, rumor…); quem contou vai em --via <id>); nada gravado
```
