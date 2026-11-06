# Recado do Designer ao DEV

> O único arquivo de recado (`design/README.md`). Rascunho até o autor liberar.
> Os recados anteriores (nº 0–22) estão no git (`git log -- design/`) e no `dev/achados_feitos.md`.

## Nº 23 — chefe em rodadas e os dois [Design] da casa de prazer (2026-11-06)

> **Liberado pelo autor** (pop-up de 06/11) e **enviado ao DEV [33afae] por mensagem**, a pedido do autor ("envia pro
> DEV logo"). O DEV já aplicava o T000150 no checkout (`boss_rounds`, `monster.boss`, `scale --chefe`, BOSS_HINT) quando
> o recado saiu. Falta: conferir o diff da leva dele contra os três ajustes do §1.

### §1 — T000150: chefe ou nomeado em rodadas, regra geral (aceito, com ajustes)

**Medido:** a mantícora (guardiã A do 2º andar) nem tinha ficha e caiu num parágrafo do T000150, um turno que foi da
alvorada à tarde. Nas duas mesas há 0 capangas com ficha entre 67 NPCs (25 na dante, 42 na klein), então "pessoa com ficha
conta como nomeado" não estica luta de capanga hoje.

**O que o diff do DEV já tem e fica:** a linha do `scale` em todo narrativo diz o ritmo (é a garantia no ponto de uso,
porque o Mestre sempre passa pela escala); o `--chefe` cobre o monstro sem ficha; `monster.boss` na ficha.

**Ajustes do Designer:**

a) **Sem armadura de roteiro.** "A abertura não encerra a luta" pode virar o chefe que aguenta um golpe que devia
   matá-lo, e isso é drama sem causa (BIBLIA §0). O que segura a luta na primeira rodada é a tática dele, pela ficha e pelo
   que ele sabe (voa, foge, usa a cria, usa o terreno), nunca aguentar o golpe. O golpe que chega tem o tamanho do rank e
   deixa marca. Da segunda rodada em diante, o menu traz o golpe que fecha a luta, e ela acaba quando o jogador o escolhe.
   - atual (`ranks.json#scale_resolution.boss_rounds`, o trecho): "a abertura não encerra a luta, e ele cai quando a
     escolha do jogador a fecha"
   - novo: "na primeira, é essa tática que o tira do golpe, nunca resistir a ele; da segunda em diante o menu traz o
     golpe que fecha, e a luta acaba quando o jogador o escolhe"
b) **`narration.md` §1, saldo −4 bytes** (o diff do DEV aumenta o bullet em cerca de 70 bytes):
   - atual: o bullet "**Combate no patamar de quem luta roda em beats.** … cabe num parágrafo."
   - novo:
     ```
     - **Combate roda em beats.** Oponente a menos de 2 ranks de quem luta (PC
       ou companheiro) é `rpg-combat`: uma rodada por turno, com menu, e o golpe
       que chega perto tem corpo (onde pegou, o que doeu). Chefe ou nomeado 2+
       abaixo: rodadas com menu, sem dado, com tática dele. Fauna e capanga: um
       parágrafo.
     ```
   - sai: "o que se vê" e a repetição de "2+ ranks abaixo de todos que lutam".
c) **Quem o chefe fere.** O companheiro de rank baixo na mesma luta (Frida, Rolf) pode ser ferido; o "não fere" vale só
   para quem está 2+ acima. O `ranks.json` do DEV já diz isso; a linha do `scale` e a 🔁 do `attack` não podem dizer só "o
   alvo não fere".

### §2 — T000140, casa curada: fica como está (autor)

Exótica = filtro `nao_humana`; casa de um povo só = raça escolhida à mão, com causa e o ⚙️; luxo = preço e serviço, não
corpo. O `desire_match` não muda: uma casa "do gosto do PC" vira prêmio (`social.json#pc_desire.line`). A dona que conhece
o gosto do PC escolhe entre as NPCs que já existem, sem rolar até achar. **Medido:** as 9 NPCs das duas casas da dante
saíram 3 humanas e 6 de outras raças, com 3 SIM. **Recusada também** a demografia por local: o Mestre passaria a escrever
os pesos, e um peso puxado para a raça do gosto do PC vira prêmio por outro caminho. Volta se houver um segundo caso com
causa de mundo (forja anã, bairro bestial). Sem trabalho de engine.

### §3 — T000139, `LOC_GENERIC_NAME`: recusado, revisto e **aceito** (autor, 06/11)

A primeira recusa partiu de uma premissa errada do Designer: supus o padrão "tipo + cidade" sem lista, que acusaria a
Guilda de Ars e o Palácio de Prata. O desenho do DEV só dispara com um tipo de estabelecimento comum (lista no
`narration.json` do universo) e sem palavra própria no nome, depois de tirar a cadeia de locais e as palavras de ligação.
**Medida do DEV:** 53 nomes das duas mesas, 1 aviso (o "Salão da casa de prazer em Ars" do T000084), 0 falso positivo. O
aviso não pesa na leitura de turno e pega o erro na criação do local, antes de o jogador ter de estranhar o nome. Pedidos ao
DEV: o texto sugere o formato (o dono, uma marca da fachada) sem que o Mestre invente o nome por regra; a lista fica no
universo. Lição: medir o desenho de quem propõe antes do veredito, não o que eu imagino dele.

**Marcador do chefe (resposta ao DEV):** fica "pessoa com ficha conta como nomeado". Se aparecer um capanga com ficha, a
saída é um marcador que tira a pessoa da regra, não `monster.boss` para pessoas; hoje são 0 em 67.

**Observação, não achado:** na dante, `loc_quarto_casa_ars` e `loc_quarto_lirio_ars` têm `loc_ars` como pai, e não a
casa; os dois têm `adult_venue` próprio, então nada quebra hoje.

### Registro

Pedido ao DEV: mover os três achados para o `dev/achados_feitos.md` na leva dele (ele estava com o `dev/achados.md`
aberto), com o T000139 e o T000140 fechados sem mudança pelo veredito acima. Se ele responder "move", o Designer move os
dois num commit só desses dois arquivos.
