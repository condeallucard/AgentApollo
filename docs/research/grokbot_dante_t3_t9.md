# Achados do Grok Bot, `dante_silverhawk` T000003–T000009 (2026-10-18)

Origem: `origin/mestre-grokbot:dev/achados_grokbot.md` (`7fa93f7`), 19 abertos. Decisões do autor pelo pop-up de
2026-10-18. Registro de cada um em `dev/achados_feitos.md`.

## O que mudou o desenho

**Resistência social (T000004, CD 17 do Ivo).** O Grok mostrou que a regra pegava qualquer Santo, de qualquer arte, e
o jogava na linha "mente treinada" (17). O autor: "não faz sentido o cara ter Intimidação alta só porque ele é Santo.
No D&D é comparado", "teria que ser meu Carisma contra o dele". A "Vontade" era perícia de adaptação (lia o CAR); deixou
de ser a resistência social e ficou só como teste de quem age contra medo ou pressão (o antecedente do Dante a usa em
`domain_skills`, e tirá-la travaria a campanha). Ficou: 10 + mod do CAR de quem resiste (CON contra Enganação) + o treino do ofício
(`social_dc.<categoria>.training`: comum +0, profissional +2, elite +4, mente treinada +6, entidade +8, divino +10).
O rank de arte não conta. Isso substitui a natureza fixa de 2026-10-12 (que existia porque o CAR puro dava 11–12 a
conselheiros veteranos: o treino resolve o mesmo problema sem prender ao rank).

- D&D 5e: atitude (amistoso, indiferente, hostil) e a passiva de Sabedoria (Intuição) com proficiência
  ([Roll20, Social Interaction](https://roll20.net/compendium/dnd5e/Rules:Social%20Interaction);
  [Dungeon Mister](https://dungeonmister.com/guides/social-interactions-in-dnd-5e/)).
- PF2e: a CD social é a Vontade ou a Percepção do alvo (atributo + proficiência), e o Request só vale com atitude
  amistosa ([Roll20, Diplomacy](https://roll20.net/compendium/pf2/Rules:Diplomacy%20%28Cha%29)).
- Medido (só leitura): 6 rolagens sociais em 206 turnos da `klein_caelwyn`, nenhuma contra ficha com rank; 24 de 37
  NPCs com ficha sem `social_category` (passam a valer como comum); um valor fora da tabela ("comerciante", Matthias),
  que agora dá `SOCIAL_CATEGORY` no `validate`.

**Tom grosseiro (T000006).** Fica como o Grok decidiu: a perícia segue o verbo, a CD sai da ficha, e o tom vai para a
reação do NPC. Revisto depois da orientação do autor ("veja se não está deixando de melhorar algo só por causa do SM"):
a razão não é o SM, é que o projeto já tem a porta do PF2e (o "não" do NPC dispensa o dado, como o Request que não
existe sem atitude amistosa); uma vantagem por atitude, como a do 5e, contaria o tom duas vezes.

**Fala do PC no menu (T000004, T000006).** A roda de diálogo do Mass Effect é o contraexemplo conhecido: o rótulo
resumia a fala e o personagem dizia outra coisa
([TheGamer](https://www.thegamer.com/mass-effect-dialogue-wheels-are-flawed/);
[Tom Francis](https://www.pentadact.com/?p=423)); BG3 mostra a fala inteira. Regra: opção de fala traz a fala
escrita e vai ao pé da letra; com só a intenção, uma frase mínima, sem compromisso, fato ou emoção não declarados.
Sem aviso do engine: 48 de 815 opções da Klein têm verbo de fala sem a fala, e metade é ação simples ("pedir um suco").

**Memória sem emenda (T000007).** Ledger não se edita; corrige-se acrescentando (evento compensatório,
[Microsoft, Event Sourcing](https://docs.microsoft.com/en-us/azure/architecture/patterns/event-sourcing)).
`memory.amend` acrescenta uma nota com o turno; o recap a mostra embaixo da memória.

**Disputas (achado da revisão "o SM é norte").** O autor pediu para rever onde o SM segurou melhoria. A lista de
disputas exigia seção do SM para caso novo, e o próprio teste usava "queda de braço" como caso recusado. Entraram 4
casos de mesa com fonte (teste oposto do D&D 5e, PHB "Contests"; Quick Contest do GURPS): queda de braço (FOR),
corrida (AGI), debate diante de quem julga (CAR + ofício) e jogo de estratégia (INT). No caso sem arte, a escala é a
faixa do atributo (2+ faixas acima, sem dado), como no `check`.

## O resto

- **Cabeçalho (T000004, T000006):** o engine monta a linha (📍 lugar · 🕰️ dia e período no fim do turno · 📅 até 4
  agendados) no `turn new` e no `turn add`. Achado no caminho: a agenda mostraria agendado secreto do mundo ("outra
  carroça some no Bosque Cinzento"); só entra o que tem `"agenda": true` (o PC sabe).
- **Montador (T000004–T000008):** peças `rumor`, `schedule` (id `SCH` do engine, `+N` dias, `--agenda`) e `thread`;
  `turn add --help` imprime a tabela. O "estado editado à mão" não aconteceu: o fio entrou por `op append` no
  T000004, gravado no turno. O prazo do plano de NPC é um agendado.
- **Nomes:** `aliases` de facção e de local; "Vossa" nos tratamentos; o apelido "Dan" já cabia em `profile.aliases`.
- **Auditoria:** a linha 🎲/⚙️ entre crases deixou de ser prosa (`NO_IDS` do T000006).
- **Traço travado (T000005):** `traits[].locked_until: "marco:<nível>"`; fora do `UNUSED_TRAIT`; destrava com reason
  `marco:<nível ou acima>:<feito>` (`TRAIT_LOCKED`), como o estágio da Herança.
- **Revisão de vínculo (T000009):** "fica" é uma linha em `history` com `change: 0`.
- **Sem código:** a iniciativa do mundo vivo do T000008 (só registro; a regra fechou bem).
