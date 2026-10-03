# Cânone — o mundo do projeto

O mundo deste RPG, como o autor o construiu em torno de Mushoku Tensei,
separado do que cada campanha vive (`campaigns/<id>/`). **Imutável durante
o jogo**: só muda em modo de desenvolvimento, com fonte.

## Camadas (obrigatório em todo registro e fato)

A camada de cima sempre vence. `confidence` declara a camada:

| Camada | Significado |
|---|---|
| `project` | Está nos arquivos do autor (`../source/MUSHOKU_TENSEI_*`). É o mundo, mesmo onde difere da obra (sem Hitogami, Deus Exterior, Deus Dragão sem nome, mais povos). Padrão de todos os arquivos. |
| `obra` | Vem da obra original (light novel/anime/wiki). Só SOMA onde o projeto não fala e **nunca** o contradiz. Fonte `OBRA (wiki)` ou `FW-…`. |
| `rpg_interpretation` | Lacuna preenchida pelo sistema ou por outros RPGs, adaptada à física do mundo (ex.: rank de guilda inferido de uma criatura). |
| `rpg_created` | Criação nova do sistema — **não** pertence ao cânone; vai para a campanha. |

`in_world` marca o que, DENTRO do mundo, é lenda ou boato (ex.: o paradeiro
do Deus Técnica) — não confundir com a camada da fonte.

O `canon lint` confere: camada válida, fonte compatível com a camada
(siglas em `../universe.json#source_siglas`) e nenhum texto que reintroduza
o que o projeto removeu ou redefiniu (`../adaptation/obra_original.json`,
`blocked_patterns` — ex.: Hitogami, nome do Deus Dragão).

## Siglas de fonte

| Sigla | Arquivo | Camada |
|---|---|---|
| `SM §N` | `../source/MUSHOKU_TENSEI_SISTEMA_MESTRE_v7.md`, seção N | project |
| `L-CRON` | `../source/MUSHOKU_TENSEI_LORE_CRONOLOGIA.md` | project |
| `L-GEO` | `../source/MUSHOKU_TENSEI_LORE_GEOGRAFIA.md` | project |
| `L-CULT` | `../source/MUSHOKU_TENSEI_LORE_CULTURA.md` | project |
| `L-ORG` | `../source/MUSHOKU_TENSEI_LORE_ORGANIZACOES.md` | project |
| `L-NPC` | `../source/MUSHOKU_TENSEI_LORE_NPCS_MUNDO.md` | project |
| `OBRA (…)`, `FW-…` | obra original / Mushoku Tensei Fandom Wiki | obra |
| `RPG: …`, `PF2e`, `D&D`… | interpretação do sistema / outros RPGs | rpg_interpretation |

Contradição **interna** do projeto se resolve pelas regras dele (patch mais
recente vence; 24-A é fonte única de população; nota de reconciliação de
L-NPC §1 para o 4º assento) e fica registrada no fato.

## Formato

Cada arquivo JSON:

```json
{
  "category": "characters",
  "defaults": {"confidence": "project"},
  "entries": [
    {
      "id": "char_badigadi",
      "type": "character",
      "name": "Badigadi",
      "aliases": ["Deus Luta"],
      "summary": "…",
      "facts": [{"claim": "…", "source": "L-NPC §1.3"}],
      "source": ["L-NPC §1.3", "L-CRON Era 5"],
      "relations": [{"to": "char_kishirika", "kind": "noivo"}],
      "obra_notes": ["obra_badigadi"]
    }
  ]
}
```

- `id` é único em todo o cânone (`python3 -m engine canon lint`).
- `facts[].confidence` herda do registro, que herda de `defaults`.
- `obra_notes` aponta notas de `../adaptation/obra_original.json` (onde a
  obra difere deste mundo — para o agente não importar a obra).
- `seat` (Sete Potências) segue a ordem da pedra do SM §4.
- `invariants.json` é a lista fechada do que uma regra de mesa não pode
  contradizer. Cite o id (`MT-CAN-NN`) ao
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
