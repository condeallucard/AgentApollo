# OOC pendente para o chat SESSÃO

> Escrito pelo chat Dev em 2026-10-11. O autor segura este OOC enquanto o Dev muda coisas: se entrar
> mudança nova, junte-a aqui. Depois que o SESSÃO aplicar (o `validate` da `klein_caelwyn` sem
> `PV_BELOW_RANK_FLOOR`, `CASUAL_FEATS_MISSING` nem `TECHNIQUE_INCOMPLETE`), apague este arquivo.

```
OOC: Mudanças de sistema do Dev (2026-10-10 e 11), num OOC só. Faça um turno de ajuste meta (meta.ledger, sem narrativa, menu null) e depois sirva o menu em aberto igual.

O QUE MUDOU NA MESA (a skill rpg-turn e o gm/dice_and_oracle.md já estão atualizados):
1. Folga 📐: todo sucesso de check/attack traz a faixa (raspando 0–4, limpo, com sobra 10–19, escala 20+). Narre essa faixa, nem mais nem menos. Com 2+ ranks ou 2+ faixas de atributo acima, não há dado: a distância escolhe o tamanho.
2. Feito casual ✨: atributo efetivo 21+ narra pelas imagens da ficha (stats.casual_feats).
3. Crítico só no 20 natural; falha crítica só no 1 natural (margem −10 sem o 1 é falha comum). No golpe, "com sobra" soma metade dos dados; "escala" e o 20 dobram.
4. Piso de PV por rank: Santo 160, Rei 300.
5. Deslocamento pela faixa de AGI; mechanics.speed_band sobe a faixa.
6. Treino: engine train --weeks N (um d20 por semana; o marco vira +1 atributo ou técnica).
7. Técnica com mecânica: --tecnica "<nome>" no check/attack dá a vantagem do Estilo quando a condição vale; toda técnica tem source.
8. FALAR A MAGIA: o cast exige --forma "<a imagem>". Leia o tamanho do efeito na escada (ranks.json#impact_scale, #work_scale; cura: magic.json#healing_table) e passe --escala <rank>: o engine escolhe rank e sobrecarga e mostra a linha 📐 do tamanho a narrar. Se o jogador disser quanta mana põe, --mana N. Velocidade: --velocidade (só registro). O PADRÃO AGORA É ENCANTADO E ANUNCIADO: sem --silent, o Klein faz o canto pleno (anuncia, 1 rodada, interrompível, conta como ×3). Silencioso só quando o jogador pedir. Mista (--discipline agua+vento) rola CON CD 15 sozinha no cast --turn; se falhar, não sai e custa metade da mana. Efeito Deus só de conjurador Deus.

AJUSTE DE FICHA (turno meta):
- pc_klein: stats.hp.max 300 e stats.hp.current 300 (reason rules/attributes.json#derived.hp_max.rank_floor, piso Rei).
- npc_gerhardt e npc_lorenz: stats.hp.max 160 e stats.hp.current 160 (piso Santo).
- Corte Celeste (abilities.techniques[0]): source "tutor:npc_lorenz".
- Feito casual do Klein (CAR 22 e CON 22 efetivos): proponha ao jogador 2–3 imagens de cada (o que ele faz sem esforço nesse nível) e grave em stats.casual_feats.CAR e .CON só depois do sim dele.
- Ao (abilities.heritage[2]): pergunte ao jogador o speed_band, 1 = deslocamento 3× (≈21 m/s) ou 2 = 10× (≈70 m/s), e grave em mechanics.speed_band.
- Confira com engine validate klein_caelwyn: somem PV_BELOW_RANK_FLOOR, CASUAL_FEATS_MISSING e TECHNIQUE_INCOMPLETE.

Depois, sirva o menu em aberto igual.
```
