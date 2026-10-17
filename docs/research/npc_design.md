# NPC melhor: pesquisa e o que entrou (2026-10-16)

> Achado `klein_caelwyn` T000181–T000198: a Kira (povo-cão) tinha a marca
> "fareja o ar quando alguém interessante entra", e o `wants` e a
> personalidade também giravam em torno de faro e toque. Em 8 das 9 cenas
> com ela o GM a fez farejar o PC. Regra que saiu daqui:
> `universes/mushoku_tensei/policies/gm_conduct.md` ("Todo NPC com ficha:
> pessoa, não caricatura").

## 1. O que as fontes dizem

| Fonte | O que ensina | Uso aqui |
|---|---|---|
| Flanderização ([Wikipedia](https://en.wikipedia.org/wiki/Flanderization), termo do TV Tropes) | um traço leve cresce a cada aparição até virar a pessoa inteira; é o contrário de desenvolvimento | nome do erro; a marca tem teto de frequência |
| CoMPosT (Cheng, Piccardi, Yang, EMNLP 2023; [arXiv 2310.11501](https://arxiv.org/abs/2310.11501)) | o LLM caricatura a persona simulada, exagerando o traço que a define. Exagera **mais em assunto genérico** e menos em assunto específico; mitigação: persona de vários lados e variação injetada | `profile.topics`: a conversa à toa ganha assunto concreto, e a ficha não pode ser monotemática |
| Persona em LLM ([arXiv 2506.02659](https://arxiv.org/abs/2506.02659)) | a consistência da persona vem da persona, do estereótipo ligado a ela e da persona padrão do modelo; um papel "transborda" para outros traços | a raça é pano de fundo, não o tique (`races.json#individual_variation`) |
| Guias de ficha de personagem para LLM (SillyTavern/Ali:Chat; [guia](https://docs.google.com/document/d/1qvcvZWhp24p14dsMlmj7vN4cM5RTDSj0gLaZSl1PPO8/mobilebasic)) | o modelo repete o padrão que a ficha mostra; quirk escrito como traço fixo volta em toda resposta; ficha só de adjetivos faz o modelo girar em círculos | a marca leva gatilho; a ficha dá material variado (assuntos, ofício) |
| The Alexandrian, [Universal NPC Roleplaying Template](https://thealexandrian.net/wordpress/46250/roleplaying-games/advanced-npc-templates) e [Quick NPC](https://thealexandrian.net/wordpress/50635/roleplaying-games/quick-npc-template) | aparência, roleplaying (2–3 itens bem diferentes entre si), passado, informação-chave; o NPC menor tem um item de cada | "ficha de vários lados": personalidade, desejo, marca e assuntos não repetem a mesma coisa |
| [Síntese de conselhos de NPC](https://rancourt.substack.com/p/synthesizing-good-npc-advice) (Dionne/Shadowdark, Dwiz, McCoy/Mothership, Alexandrian, Dungeon World, Blades) | papo leve a partir de família, ofício, lazer e sonhos (F.O.R.D.); desejo **concreto e material**, com obstáculo e meio; postura emocional clara | `topics` a partir do ofício e da vida; `wants` concreto |
| [NPC 2D/3D](https://drolleries.substack.com/p/prepping-three-dimensional-npcs-with) | primeira aparição: 2–4 traços e um detalhe que reforçam a impressão; profundidade (motivo, segredo, contradição) só quando a mesa se interessa | a marca é a impressão de entrada; o resto aparece com o tempo (a trajetória do NPC de vínculo já faz isso) |
| Dwarf Fortress ([Personality](https://dwarffortresswiki.org/Personality), [Facet](https://dwarffortresswiki.org/index.php/Facet)) | faceta é como a criatura reage a uma situação, não um comportamento constante; só os extremos se reportam; valores e facetas podem se contradizer | a marca tem gatilho e aparece quando ele acontece |
| NARUTO RPG do autor (`dm/MUNDO-VIVO.md` 45-C-4; ficha do Shino) | físico que se enxerga, voz (como fala e como não fala), defeito, o que só ele tem; o tique vem com o **porquê** ("não é pedantismo: aprendeu cedo que ninguém termina de ouvi-lo") | o porquê da marca vale mais que repeti-la |
| Generative Agents (Park et al., 2023; [arXiv 2304.03442](https://arxiv.org/abs/2304.03442)) | comportamento crível sai de memória, reflexão e plano; sem os três, a credibilidade cai | o projeto já tem os três (ledger, reflexões de fim de sessão, `agent_state.plan`/`intentions`); a intenção na cena entra na regra da conversa |

## 2. O que entrou

- `profile.topics` (2–3 assuntos que a pessoa puxa sozinha) e o aviso
  `NPC_NO_TOPICS` para quem está em cena com `unique` e sem eles (o patrono
  tem régua própria e fica de fora).
- "Marca, não bordão": a marca aparece no gatilho, uma vez por cena, nunca
  em beats seguidos nem como assunto (decisão do autor).
- Ficha de vários lados; `wants` concreto; a raça como pano de fundo.
- Rubrica (`gm/narration_review.md` §2.5): o mesmo gesto em beats seguidos
  reprova.
- (Achado T000201–T000202) A marca não vira opção de menu, e o saber da Terra
  por trás de uma marca que nasceu de um gesto do PC é do jogador
  (`origins.json#…earth_teaching.player_brings`). Detector "opção cita a
  marca" medido: 5 de 805 opções, todas falso positivo, e não pega o T201.

## 3. O que ficou de fora, e por quê

- **Detector automático de eco** (a mesma sequência de 4 palavras nos 3
  turnos anteriores): medido na `klein_caelwyn`, ele marcou 73 de 163
  turnos, quase tudo continuidade legítima (lugar, nome, retcon que
  re-narra a cena), e não pegou o "fareja" da Kira, que volta com outras
  palavras. Ruído sem acerto.
- **Mostrar a ficha do NPC no `turn new`:** o que aparece a cada turno vira
  padrão para o modelo; a marca repetida na tela pioraria o bordão.
- **`profile.habits`** (proposta do DM): cabe nos `topics` e no ofício em
  ação; um campo a mais seria outro lugar para o mesmo tique.
