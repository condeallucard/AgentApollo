# Piloto da rodada 3 — "O Rei que delega" · transcript do jogador cego

> Para o autor acompanhar pelo painel. Cada turno traz o que o jogador cego respondeu e o que ele viu em
> seguida (cabeçalho, narração, linhas 🎲/⚙️, menu), igual a um jogador real. Os bastidores (comandos do
> engine, atritos anotados) ficam numa linha em itálico no fim do turno.
>
> - **Programa:** [programa.md](programa.md) (revisado pelo autor em 2026-10-11)
> - **Jogador:** subagente `jogador-cego` ([definição](../../../.claude/agents/jogador-cego.md)): o corpo do arquivo
>   é a persona do §4, palavra por palavra; ele não recebe o `AGENTS.md` (`omitClaudeMd`) e só tem uma
>   ferramenta inerte (com zero ferramentas o Claude Code nem abre o agente). Ele vê só o que o GM manda.
> - **Mundo:** cópia isolada `rpg-playtest-rodada3_rei` no scratchpad do chat Dev, campanha `rei_que_delega`,
>   montada por [mundo.py](mundo.py) a partir de [escolhas.json](escolhas.json) (a ficha da sessão zero).
> - **Atritos:** [atritos.jsonl](atritos.jsonl)

**Placar:** turnos 0/30 · estações fechadas 0/8 · retcons 0/2 · atritos 2 (montagem) · OOCs do jogador 0

---

## Sessão zero (não conta nos 30 turnos)

A moldura do programa fica fixa: rei, reino fundado pela força, três ministros leais, herdeiro de 6 anos.
Dentro dela o jogador escolhe como numa mesa real (Criação Express: o GM propõe a ficha inteira numa
mensagem e faz no máximo quatro perguntas).

### Mestre → jogador · proposta (pronta, **ainda não enviada**)

Bem-vindo à mesa. Você é o único reencarnado deste mundo: nasceu aqui com a memória inteira da vida
anterior. Antes da primeira cena, aqui está o rei que eu proponho. Mude por cima o que quiser; o que você
não comentar fica valendo.

**Vida anterior.** Engenheiro civil e economista de São Paulo. Projetou pontes e redes de saneamento, fez
doutorado em economia do desenvolvimento e assessorou um banco de fomento. Morreu aos 41 anos no
desabamento de uma obra que ele tinha mandado parar. Especialista em dois domínios: **engenharia civil e
saneamento** e **economia e finanças**.

**Quem você é agora.** Benedikt, 28 anos, filho de ferreiro de uma vila do vale que hoje é o seu reino. A
guerra sem fim da Zona de Conflito (o cinturão de reinos pequenos no sul do Continente Central) queimou a
sua vila quando você tinha 15 anos. Você virou mercenário, depois espadachim e mago por conta própria.
Tem 1,93 m, ombros de quem carregou pedra, mãos calejadas, barba castanha aparada rente, olhos
cinza-claros e uma cicatriz no queixo. É pragmático, direto e impaciente com cerimônia.

**O feito.** Em K447, na Noite da Muralha, você ergueu sozinho uma muralha de pedra de nove quilômetros
entre três exércitos que disputavam o vale sem rei. Ao amanhecer, venceu em duelo o capitão de Markien
que tentou passá-la. As vilas o aclamaram, e em K448 você foi coroado. Hoje é o primeiro dia da primavera
de K450.

**Poder (já overpower).**
- **Santo em duas artes:** a espada do estilo Deus-Espada (o golpe mais rápido, ataque total) e a magia
  de terra.
- **Mestre de Todas as Artes** (dádiva suprema): Avançado em todas as outras magias (fogo, água, vento,
  cura, desintoxicação, golpe divino, barreira, invocação), tudo conjurado em silêncio. Você treina sem
  mestre.
- **Corpo Abençoado** (resistência sobre-humana, não adoece, envelhece devagar), **Avaliação** (o olhar lê
  a natureza, a qualidade e a condição de coisas e criaturas), **Mãos Abençoadas** (todo ofício um degrau
  acima do treino) e **Bolso do Viajante** (um inventário dimensional só seu).
- Atributos: FOR 18 · AGI 16 · VIT 18 (22 com o Corpo) · INT 20 · CON 18 · CAR 16. Touki desperto (+2 no
  corpo). PV 160, mana 1.500.

**O reino: Thalmark.** Cerca de 160 mil almas, capital Brennvald. Ninguém discute a sua força; a
legitimidade é outra conversa. As cinco casas antigas o chamam de arrivista e não se ajoelharam na
coroação. O tesouro mal fecha, e há uma dívida com Shirone, o reino aliado ao norte. Markien, o Estado que
vive de vender mercenários, perdeu o mercado com a sua paz.

**A casa.** A rainha Adelheid, filha do moleiro do vale, com quem você se casou em K443, quando ainda era
mercenário. O filho de vocês, Pax, tem 6 anos.

**O conselho:** três pessoas que lhe devem muito e são leais, o que não quer dizer que concordem com tudo.
- **Hilda da Casa da Moeda**, Fazenda: contadora avarenta. Você a tirou de uma escravidão por dívida.
- **Isolde Silverfox**, Inteligência: a primeira a jurar lealdade, antes da coroa. Diz a verdade mesmo
  quando irrita.
- **Kurt Pedrafunda**, Marechal: veterano que desertou de Markien para lutar ao seu lado. Quer guerra cedo.

**Mesa.** Sem deus patrono: você renasceu sem que ninguém explicasse por quê (se quiser um deus que o
escolheu, diga). A narração é em 3ª pessoa, colada no rei. Você vê as rolagens (linhas 🎲 e ⚙️). Para
perguntar como algo funciona, use "OOC:".

**Quatro perguntas** (responda só o que quiser mudar):
1. O nome do rei e do reino: Benedikt, de Thalmark?
2. As duas artes de Santo: espada Deus-Espada e magia de terra? (Outros estilos: Deus-Água, o
   contra-ataque; Deus-Norte, o estilo livre. Outras magias: fogo, água, vento, cura, barreira…)
3. Os domínios da vida anterior: engenharia civil e saneamento, e economia e finanças? Pode trocar ou somar
   um.
4. A mãe do Pax: a rainha Adelheid viva, no paço, ou você é viúvo?

### Jogador

*(aguardando o OK do autor para começar)*

### Depois da sessão zero

O GM grava as respostas em `escolhas.json`, remonta a cópia com o `mundo.py` e serve a primeira cena. A
prévia com a ficha proposta está em [abertura.md](abertura.md): a primeira audiência pública da primavera,
com o tesouro que mal fecha (o gatilho da fase 1).
