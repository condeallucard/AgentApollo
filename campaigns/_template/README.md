# Esqueleto de campanha

Não jogue nesta pasta. Crie uma campanha com:

```bash
python3 -m engine new <id> --preset mundo_pleno_v7 --title "Título"
```

O primeiro turno da campanha nova cria o personagem do jogador (skill
`rpg-start-campaign`). O PC padrão referenciado aqui (`pc_jogador`) é só um
marcador: o `campaign.json` da campanha nova aponta para o id que a criação
definir.
