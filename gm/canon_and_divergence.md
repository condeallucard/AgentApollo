# Cânone, adaptação e divergência

## Consultar

```bash
python3 -m engine canon get char_badigadi      # registro + divergências ativas
grep -rn '"id": "loc_roa"' universes/mushoku_tensei/canon
```

Cada registro traz `source` e `confidence`. Ao afirmar algo "do cânone",
cite o registro ou o invariante (`MT-CAN-NN`); com `confidence: uncertain`,
trate como incerto.

## Ordem de autoridade numa cena

1. **Estado da campanha** — a realidade deste save (se diverge do
   cânone, vale a campanha).
2. **Divergências ativas** (`campaign.json#active_divergences`,
   `adaptation/divergences.json`).
3. **Cânone** (`canon/`).
4. **Regras e políticas** para o que o cânone não diz.
5. **Oráculo** para a lacuna factual que sobrar.

## Criar conteúdo

Quando a cena precisa de algo que não existe (NPC, taverna, vila,
monstro de uma espécie local):
- crie **na campanha** (`create` no turno), coerente com o cânone da
  região (elenco, economia, fauna);
- **nunca** escreva em `canon/` durante o jogo, e nunca apresente o criado
  como canônico;
- casa ou facção nova nasce com soberania respondida (SM §29);
- antagonista político novo entra primeiro no mapa político (SM §30).

## Personagem canônico entrando na campanha

`create entities/characters/<id>.json` com `canon_ref` apontando o
registro canônico; números do RPG em `stats` (interpretação do sistema);
conhecimento de background com `source: canon`. Ocupante de posto
disputável em K440–470: veja `adaptation/table_choices.json` e registre a
escolha.

## Divergir

Divergência causada pelo jogo (o PC matou alguém, impediu um evento) é
**legítima**: muda o estado da campanha, nunca o cânone. Não "corrija" a
campanha para voltar ao cânone. Divergência estrutural nova (como "o
Hitogami não existe") só nasce em modo de desenvolvimento, em
`adaptation/`.
