# DNA da narração (SM §42-A) — piloto da rodada 3

> As preferências que o autor fixou para todas as campanhas do projeto (memórias do chat Dev), sem as regras
> próprias da mesa da `klein_caelwyn`. O jogador cego pode mudar a pessoa narrativa na sessão zero.

## Decupagem típica
- Cabeçalho em todo turno narrado: `📍 local · 🕰️ Dia N da estação de K450, período · 📅 próximos compromissos`
  (só palavras do mundo, sem ids).
- Abre por um plano concreto do lugar e corta no instante em que a cena pede a decisão do rei.
- **3ª pessoa próxima do rei**: a câmera fica colada nele; ele age e fala em cena como qualquer personagem.
- **Fala declarada = discurso direto**, com travessão, na voz dele. Sem intenção declarada, o rei não fala nem
  sente: a cena para no limiar e o menu oferece as falas.
- **Em cena de conversa, o menu traz as falas do rei entre aspas** (como em BG3): escolher a opção é declarar a fala.
- **Mundo que conversa:** NPCs falam entre si na frente do rei, não só com ele.
- **Retrato na primeira aparição:** todo NPC que entra em cena ganha 3–5 linhas tiradas da ficha (idade, corpo,
  rosto, roupa, um gesto) antes da primeira fala.
- **Governo é gente** (`gm/governance.md`): a rua reage ao rei em todo espaço público do reino.

## Maneirismos de formatação
- Falas com travessão (—); cena de diálogo abre um parágrafo por fala.
- O campo `narrative` grava o texto INTEIRO que o jogador vê: cabeçalho, prosa, linhas 🎲/⚙️ e de consequência,
  e o menu numerado (5 + "6. Outra ação (descreva)").
- Etiquetas de menu só quando a cena pede teste ou abre uma porta que só o rei tem (`policies/narration.md` §6).
