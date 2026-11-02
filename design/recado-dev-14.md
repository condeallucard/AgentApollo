# Recado nº 14 (rascunho, 2026-11-02; espera o OK do autor) — a leitura do salão é opção do PC, não bloco do GM

> Achado D2 do laudo do piloto j3 (`design/laudo-j3-T01-T07.md`, tabela e adendo T08–T12), na
> fila desde a leva 63. Gravidade 1.

## Medida (cópia `dev/playtest/rodada3/copia/rei_que_delega`, T01–T15)

- **11 blocos `🏛️ Leitura do salão` narrados em 15 turnos** (todos menos T01, T03, T10 e T15), e
  **0 opção de leitura de facções nos 15 menus**. O PC nunca escolheu ler o salão: o GM leu por ele
  a cada turno, sem dado.
- **3 dos 11 blocos são veredito do narrador** sobre a decisão do PC ou sobre quem discorda dela:
  - T06: "saiu daqui com uma chance, não com uma esmola, e sabe a diferença";
  - T07: "o riso delas é de quem não entendeu ou não quer entender";
  - T12: "o povo ouviu o rei limitar o rei".

  Os outros 8 estão na forma certa: o que cada lado quer ou faz (T02, T04, T05, T08, T09, T11,
  T13, T14).
- **Os boatos que o bloco anuncia estão gravados** (T09, T12 e T14 têm `rumors`). Não é fato
  inventado.
- **A causa é o texto da regra, e o precedente copiou.** O SM diz "Em corte/social, **opções**
  incluem leitura de facções" (`source/…SISTEMA_MESTRE_v7.md`, l. 2968, bloco MENUS). A
  `narration.md` §6.4 encurtou para "incluir leitura de facções" e perdeu o sujeito: o texto pode
  ser lido como um bloco narrado. A `abertura.md` do j3 (l. 25) nasceu com o bloco, e cada turno
  copiou a forma.
- **A forma do SM já está no próprio exemplo do menu** (§6.5, opção 2: "[Intuição · CON] Ler se a
  moça do balcão mente"), com o teste de `checks.json#shared_reading` quando há quem resista.

## Troca (saldo 0 byte)

`universes/mushoku_tensei/policies/narration.md` §6.4.

Atual (l. 188):
```
   ou de corte, incluir leitura de facções. Título que serve a dois na
```

Novo:
```
   ou de corte, uma opção lê as facções. Título que serve a dois na
```

Sai: "incluir leitura de". A frase volta a dizer o que o SM diz. Quem lê o salão é o PC, por
escolha. O resultado vem pela cena (gesto, quem levanta primeiro, quem cochicha, como a prosa da
abertura já faz) ou pelo teste, quando há quem resista.

## Recusados

- **"…, sem veredito do narrador"** (+14 B): os 3 vereditos viviam todos no bloco do GM. Sem o
  bloco, o lugar deles some. Só entra se a medida do T16 em diante mostrar veredito fora do bloco.
- **Aviso no engine** (por exemplo, `🏛️` na narrativa sem opção de leitura no menu): pega o
  emoji, não a causa, e o veredito não se reconhece por padrão de texto.

## Para o Dev (fora da regra)

- No j3, a persona do GM segue o precedente do transcript. Na retomada do T13 em diante
  (`copia/gm/retomada.md`), dizer que o bloco 🏛️ sai e a leitura entra no menu.
- Teste: nenhum. É troca de texto sem aviso (como o recado nº 12). A conferência é a frase exata e
  o tamanho do arquivo igual (14.788 B).

## Medir depois

Do T16 do j3 em diante: blocos 🏛️ (meta 0), opções de leitura em cena de corte (meta ≥ 1 a cada
2–3 turnos de audiência ou conselho) e vereditos do narrador (meta 0).
