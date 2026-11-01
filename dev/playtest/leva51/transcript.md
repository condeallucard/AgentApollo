# Leva 51: simulação jogada (recado nº 4 do Designer, o canto que se ouve)

Cópia da klein no main (T000226, alvorada do dia 18, solar Caelwyn). Klein domina barreira em silêncio, então o
cast sem `--silent` sai no canto pleno, o padrão (`magic.json#amplification_chant.default_for_silent_casters`).

## 1. Canto pleno sem verso

```
$ engine cast klein_caelwyn --caster pc_klein --discipline barreira --forma "cúpula translúcida sobre o pátio" --rank avancado --turn T000227
❌ [CAST_NO_VERSE] canto pleno sem verso: passe --verso "…", o verso que se ouve; vai ao registro e, literal, à narração (policies/narration.md §4, 'O canto é cena')
```

Recusado antes de rolar: sem mana gasta nem registro.

## 2. Com o verso

```
$ engine cast klein_caelwyn … --verso "Muralha que não se vê, fecha o céu sobre nós" --turn T000227
✨ cúpula translúcida sobre o pátio · barreira avancado · canto de amplificação (pleno) — anuncia; interrompível: CON CD 10 + dano → custo 8 mana (4000→3992) · rank efetivo avancado · dano 4d8
```

`casts[0].verso` = "Muralha que não se vê, fecha o céu sobre nós".

## 3. Narração sem o verso (o caso da klein T000142 e da dante T000284)

```
$ engine turn add klein_caelwyn "set narrative 'Klein ergue a mão aberta e a cúpula fecha o pátio. Os criados olham para cima.'"
❌ [VERSE_NOT_NARRATED] casts[0]: o verso do canto não está na narração: "Muralha que não se vê, fecha o céu sobre nós" (o canto é cena: policies/narration.md §4)
❌ lote recusado; nada gravado no T000227
```

## 4. Narração com o verso (pontuação e travessões em volta não contam)

```
$ engine turn add klein_caelwyn "set narrative 'Klein ergue a mão aberta. — Muralha que não se vê, fecha o céu sobre nós. — A cúpula fecha o pátio. Os criados olham para cima.'"
✅ 1 pedaço(s) no T000227, somados ao que já estava (refazer: turn reset)
   o turno já passa no apply
```

Os avisos que vieram junto (REGISTER, CONSEQUENCE) são da narração curta do teste, não do canto.
