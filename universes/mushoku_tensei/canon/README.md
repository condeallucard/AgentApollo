# Cânone — Mushoku Tensei

O que **a obra** diz, separado do que o RPG adapta (`../adaptation/`) e do
que cada campanha vive (`campaigns/<id>/`). **Imutável durante o jogo**:
só muda em modo de desenvolvimento, por pesquisa, com fonte.

## Níveis de confiança (obrigatório em todo registro)

| Nível | Significado |
|---|---|
| `canon_confirmed` | conferido em fonte primária (light novel/anime). **Nenhum registro atual tem este nível**: nada foi verificado em fonte primária |
| `secondary` | fonte secundária: wiki de fãs, ou os arquivos de lore do usuário (que se declaram paráfrase da Mushoku Tensei Fandom Wiki) |
| `uncertain` | fontes em conflito, ou afirmação não verificável |
| `rpg_interpretation` | interpretação do sistema para preencher lacuna |
| `rpg_created` | criado para o RPG — **não deveria estar aqui**; vai para `adaptation/` |

## Siglas de fonte

| Sigla | Arquivo |
|---|---|
| `SM §N` | `../source/MUSHOKU_TENSEI_SISTEMA_MESTRE_v7.md`, seção N |
| `L-CRON` | `../source/MUSHOKU_TENSEI_LORE_CRONOLOGIA.md` |
| `L-GEO` | `../source/MUSHOKU_TENSEI_LORE_GEOGRAFIA.md` |
| `L-CULT` | `../source/MUSHOKU_TENSEI_LORE_CULTURA.md` |
| `L-ORG` | `../source/MUSHOKU_TENSEI_LORE_ORGANIZACOES.md` |
| `L-NPC` | `../source/MUSHOKU_TENSEI_LORE_NPCS_MUNDO.md` |
| `FW-7P` | resumo de busca da página "Seven Great Powers" da Mushoku Tensei Fandom Wiki (consultada em 2026-10-03; a página em si estava bloqueada) |

## Formato

Cada arquivo JSON:

```json
{
  "category": "characters",
  "defaults": {"confidence": "secondary"},
  "entries": [
    {
      "id": "char_badigadi",
      "type": "character",
      "name": "Badigadi",
      "aliases": ["Deus Luta"],
      "summary": "…",
      "facts": [{"claim": "…", "source": "L-NPC §1.3", "confidence": "secondary"}],
      "source": ["L-NPC §1.3", "L-CRON Era 5"],
      "confidence": "secondary",
      "relations": [{"to": "char_kishirika", "kind": "noivo", "confidence": "secondary"}],
      "adaptation": ["div_badigadi_ambicao"]
    }
  ]
}
```

- `id` é único em todo o cânone (`python3 -m engine canon lint`).
- `facts[].confidence` herda do registro, que herda de `defaults`.
- `adaptation` aponta divergências aplicadas por esta linha de campanha
  (`../adaptation/divergences.json`). **O texto do cânone nunca é editado
  para refletir a divergência.**
- `invariants.json` é a lista fechada do que uma regra de mesa não pode
  contradizer sem virar divergência declarada. Cite o id (`MT-CAN-NN`) ao
  afirmar que algo "é cânone".
- `index.json` é gerado (`python3 -m engine canon index`): id → arquivo.
- Números de RPG (PV, atributos, mana) **não** moram no cânone.

## Arquivos

```
invariants.json                  invariantes de mundo (MT-CAN-NN)
characters/                      sete_potencias · topo_do_mundo · historicos
races/povos.json                 povos do mundo
world/                           cosmologia · continente_central · continente_milis ·
                                 continente_demonio · outros_continentes (Begaritt, Divino, Ringus)
organizations/organizacoes.json  guilda, Triunvirato, Igreja e ordens, escolas, mercenários,
                                 companhias, Doldia, Facção Moderada, Sete Potências (instituição)
culture/costumes.json            fé vivida, nobreza, casamento, lei da floresta, tabus, escravidão, cotidiano
magic/sistema_magico.json
history/eras.json                Idade dos Deuses → selamento de Laplace (+ eventos posteriores)
timeline/calendario.json
creatures/bestiario.json
items/relevantes.json
index.json                       gerado: id → arquivo
```

Relações entre personagens ficam no campo `relations` de cada registro.
Locais formam uma árvore pelo campo `parent`.
