# Recado nº 12 (liberado pelo autor, 2026-11-02) — o menu não entrega a invenção da Terra pronta

> Achado D1 do laudo do piloto j3 (`design/laudo-j3-T01-T07.md`), na auditoria conjunta pedida pelo
> autor (`dev/recado-designer-1.md`).

## Medida

- Em 3 das 6 jogadas institucionais do j3 (T06, T07, T08), o núcleo da invenção veio da opção 3 do
  menu anterior, com a etiqueta `[Antecedente: …]`. Os casos são o livro de petições, a caixa da
  guarda paga por um cobre de cada soldo e a garantia do tesouro. A opção 4 do T03 ("companhia com
  cotas") é do mesmo tipo e não foi escolhida.
- **As duas regras não marcam a linha entre si:**
  - a `narration.md` §4 define `[Antecedente]` como "a porta que só esse PC tem", e o exemplo é uma
    porta ("olhar o ferimento como quem já operou");
  - o `rules/origins.json#reincarnated.earth_teaching.player_brings` diz que o saber da Terra é do
    jogador e que o GM não o usa como gancho.
- **Aviso no engine: recusado.** "Invenção pronta" não se reconhece por padrão de texto. A troca é
  só de texto.

## Troca (saldo 0 byte)

`universes/mushoku_tensei/policies/narration.md` §4, na lista das etiquetas.

Atual:
```
   - `[Antecedente: <domínio>]`, `[<raça>]`, `[<casa/título>]` marcam a porta
     que **só esse PC** tem e normalmente **não rolam**. O antecedente nomeia
     um domínio de `config.background.domains` em que a ação cai
     (`MENU_TAG_ANTECEDENT` sem ele);
```
Novo:
```
   - `[Antecedente: <domínio>]`, `[<raça>]`, `[<casa/título>]` marcam a porta
     que **só esse PC** tem (nunca a invenção pronta) e normalmente **não
     rolam**. O antecedente nomeia um domínio de `config.background.domains`
     (`MENU_TAG_ANTECEDENT`);
```
Sai: "em que a ação cai" e "sem ele". O código do aviso já diz que falta o domínio.

**Exemplo para a simulação do Dev** (não entra no texto). No T06 do j3:
- **a opção certa:** "[Antecedente: economia e finanças] Fazer as contas da guarda morta antes de
  responder à viúva": a porta, que leva o PC a pensar o problema;
- **a opção errada:** "um cobre de cada soldo vai para uma caixa da guarda", que é a solução já
  pronta.

## Simulação

No T08–T12 do j3, que o Dev joga agora, nenhuma opção `[Antecedente]` deve trazer a instituição já
desenhada. Eu confiro no transcript.
