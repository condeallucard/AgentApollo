# gm/ — material do Mestre desta campanha

Tudo que é preso a esta campanha e não é estado do engine mora aqui, nunca em `dev/` (que é do sistema e serve a todas as campanhas).

- `turno_atual.md`: a narração do último turno, para o jogador ler (sobrescrito a cada turno).
- `research/`: pesquisa de referência da mesa (cânone, estética). `quincy_visual.md` alimenta a "Paleta sensorial Quincy" de `memory/narration_dna.md`.
- `criacao/`: a sessão zero (proposta, notas) e o rascunho da abertura (idêntico ao `narrative` do T000001).
- `tools/linhagem.py`: ajudante da Linhagem Quincy (TR0001; `research/auswahlen_linhagem_quincy.md` §4): `registro`,
  `auswahlen` (imprime o lote de rascunho para o `engine turn add`), `check` e `selftest`. Só lê; quem grava é o turno.
  As convenções de ficha que ele lê estão no topo do arquivo.

O engine não lê nem valida esta pasta.

- (O antigo `estilo_mesa.md` foi fundido em `memory/narration_dna.md`, seção "Mesa do Grok Bot", na leva 42; o recap o imprime.)
