# Recado nº 17 (rascunho, 2026-11-02; espera o OK do autor) — com quem carregue o tema, ignorar o 🌑 ainda compra 20 cenas

> Saiu da medida da dante depois da leva 64 (recado nº 13), pedida pelo autor ("o jogo andou, dá uma olhada").

## Medida (dante_silbern, T055–T058)

- **O OOC da leva 64 chegou em parte.** O T055 (meta) gravou o `build` de 9 NPCs e **um** carregador, o fato
  F0018 (em Ars, uma serviçal adulta presa por dívida impagável numa casa abastada). A tragédia ficou sem
  ninguém. O `validate` sai sem `BUILD_MISSING`. O T058 aplicou o OOC de Gerard e Pernida.
- **Duas cenas narradas depois (T056, T057), no Candeeiro, e nenhuma com o tema.** O recap de agora diz:
  escravidão em 22 cenas sem (em Ars: F0018), tragédia em 22 cenas sem (ninguém gravado em Ars).
- **Nenhum aviso 🌑 nas duas cenas.** A sessão do Codex depois da leva tem 0 "Mundo limpo". A última vez
  que ele apareceu foi antes da leva, ainda com o texto antigo.
- **A causa está em `engine/apply.py#_clean_world_lines`.** Depois do limite, o aviso volta a cada
  `skip_rearm` (5) cenas **só quando ninguém carrega o tema** (`not theme_holders`). Com o F0018 gravado, o
  próximo aviso da escravidão é na cena 40. Gravar o carregador desligou o lembrete, e o tema não entrou.
  O Mestre não narrou e não deu skip: só deixou passar. É a mesma brecha que a leva 64 fechou para "ninguém
  no estado" ("ignorá-lo dava mais 20 cenas"), aberta de novo para quem já tem o carregador.
- A tragédia avisa na cena 25 (daqui a 3), pedindo o rosto. Esse lado funciona.

## Pedido (engine)

- Depois do limite, o aviso volta a cada `skip_rearm` cenas **com ou sem quem carregue o tema**, até ele
  ser narrado (zera) ou ganhar um `theme_skip` com motivo (adia 5). Na prática, é tirar o
  `and not theme_holders(c, rx, near)` da condição.
- **O custo, medido pelo Dev na leva 64:** 21 avisos na klein contra 7. Isso dá 1 aviso a cada 10 turnos
  numa mesa de mais de 200, e cada um é verdadeiro: o tema estava fora da prosa havia mais de 20 cenas,
  com quem o carregasse na cidade. O Dev descartou por volume. **O Designer recomenda aceitar:** o autor
  pediu o tema ("tem que ter o tema"), e silêncio com o tema ausente é o achatamento que leva a pedir skip.
- Teste: tema com carregador, sem narrar e sem skip, avisa na cena 20 e de novo na 25; narrado, zera; com
  skip, adia.

## Recusado

- **Recusar o turno** (erro em vez de aviso) depois de N cenas: forçaria o tema na cena errada. O aviso
  com o quadro de fundo basta, se ele voltar.
