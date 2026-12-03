# Cânone e camadas de fonte

> O mundo deste RPG é o do **projeto**: os arquivos do autor em
> `universes/mushoku_tensei/source/` (`MUSHOKU_TENSEI_*`). A obra original
> é inspiração que pode somar — nunca autoridade sobre o projeto.

## Consultar

```bash
python3 -m engine canon search badigadi       # acha o id por palavra (sem acento nem caixa)
python3 -m engine canon get char_badigadi      # registro + notas "obra ≠ este mundo"
```

Cada registro traz `source` e a **camada** (`confidence`): `project`
(arquivos do autor), `obra` (soma, nunca contradiz), `rpg_interpretation`
(lacuna); o que se afirma cita o registro (AGENTS §10).
`in_world: lenda` = boato dentro do mundo.

## Ordem de autoridade numa cena

1. **Estado da campanha** — o que aconteceu neste save (se o PC matou um
   canônico, ele está morto aqui).
2. **Projeto** — `canon/` camada `project` e as regras (`rules/`,
   `policies/`, Sistema Mestre).
3. **Obra original** — só onde o projeto não fala e sem contradizê-lo.
   Antes de usar qualquer coisa que você "lembra da obra", confira
   `adaptation/obra_original.json`: o que está lá **não existe** neste mundo
   (não existem: Hitogami; nome, missão e maldição do Deus Dragão; família do
   protagonista; a ordem da pedra da obra; a devastação de Fittoa).
4. **Outros RPGs / interpretação** — mecânica e textura para lacunas,
   adaptadas à gramática do Mundo de Seis Faces (ranks, mana, treino,
   encantamento). Nunca painel de status, Voz do Mundo nem skill de outro
   cenário (SM §39 erro 20).
5. **Oráculo** para a lacuna factual que sobrar.

## Criar conteúdo em jogo

Quando a cena precisa de algo que não existe (NPC, taverna, vila,
monstro de uma espécie local):
- crie **na campanha** (`create` no turno), coerente com a região
  (elenco do SM §43, economia do §24, faixa de fauna do §45);
- **nunca** escreva em `canon/` durante o jogo;
- casa ou facção nova nasce com soberania respondida (SM §29: vassala de
  quem, mercante sem título, ou soberana com justificativa);
- antagonista político novo entra primeiro no mapa político (SM §30).

## Personagem do topo entrando na campanha

`create entities/characters/<id>.json` com `canon_ref` apontando o
registro; números do RPG em `stats`; conhecimento de background com
`source: canon`. Postos disputáveis (Morte, Espada, Norte, Deusa-Água):
o ocupante é escolha de mesa prevista pelo projeto
(`adaptation/table_choices.json`) — registre a escolha no mapa político.
O Deus Dragão não tem nome até a mesa nomeá-lo.

Quem faz o papel é o da obra (o 📎 do `turn new`); nomeado criado só
onde ela não tem quem faça.

## A campanha diverge; o mundo do projeto não

O que o jogo causa (morte, tratado, evento impedido) muda o estado da
campanha, é legítimo e não se "corrige". Fato ou regra nova **do mundo**
só entra no projeto por decisão do autor, em modo de desenvolvimento.
