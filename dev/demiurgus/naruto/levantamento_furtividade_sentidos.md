# Levantamento: furtividade como domínio, os dois canais e os sentidos (2026-12-30)

Achado DEV shaka_tenshinkage T000026–T000029. Antes: a passiva de quem procura o corpo era 10 + INT + sensoriamento,
e quem se esconde rolava d20 + VEL sem domínio nenhum. O autor aprovou o caminho 2 ("Aprovo o caminho 2, pode levantar
os ranks e sentidos"), as duas recomendações ("Ótimo") e os três pontos ("Sim aos três, pode implementar"):
o Sharingan do Kakashi só com o olho descoberto; névoa, escuridão e fumaça tiram 5 da vista e não do faro; o Sharingan
aberto tem vantagem contra mãos leves.

Antes, levantamento da leva: `6b1d824:dev/demiurgus/naruto/levantamento_esconder_procurar.md`.

## A regra

| Canal | Quem se esconde | Quem procura (passiva) | Quem procura (ativa) |
|---|---|---|---|
| corpo | d20 + VEL + furtividade (ou o jutsu de ocultação, o maior) | 10 + INT + furtividade + o melhor sentido | percepcao_corpo: d20 + INT + furtividade, sentido = vantagem |
| chakra | d20 + CHAKRA + ninjutsu (suprimir_chakra) | disputa sensing: d20 + INT + sensoriamento | a mesma disputa |

| Sentido | Bônus | Para | Precisa | Vê através |
|---|---|---|---|---|
| vista | 0 (−5 encoberta) | tudo | — | — |
| faro | +5 | furtividade, percepcao_corpo | — (cai com --sem-faro) | névoa |
| byakugan | +5 | furtividade, mãos leves, percepcao_corpo | dojutsu_ativo | camuflagem, cobertura, névoa |
| sharingan | +5 | mãos leves | dojutsu_ativo | camuflagem |
| sensor | 0 | — | — | o sensoriamento sempre sente |

## Medida: quem se esconde contra um jōnin INT 20, furtividade A (passiva 36; com faro 41)

| Quem se esconde (§56) | Corpo | Com faro | Mãos leves, Sharingan aberto |
|---|---|---|---|
| genin VEL 10, furtividade D | 5% | 5% | 0% |
| chūnin VEL 12, C | 5% | 5% | 1% |
| especialista VEL 14, B | 15% | 5% | 2% |
| jōnin VEL 18, A | 45% | 20% | 14% |
| Zabuza VEL 18, S | 55% | 30% | 17% |
| PC VEL 30, S | 95% | 90% | 84% |

Domínio simétrico na régua da §56: grau igual dá 55%; antes, S contra S dava 20%.

## Ensaio na cópia da mesa (scratchpad, não a mesa)

| Teste | Antes | Agora |
|---|---|---|
| Shaka furtividade vs Kakashi (faro + Sharingan coberto) | CD 36 (INT + sensoriamento) | CD 41 (INT + furtividade A + faro) |
| idem, por baixo da terra (--ocultacao doton:cobertura) | — | d20+42 contra 41 |
| suprimir_chakra vs Kakashi, Sharingan coberto | d20+26 | d20+20, o sensoriamento pelo olho fechado soma 0 |

## Ramificações

- A `percepcao` (INT + sensoriamento, NSM §9-4) fica como o autor a definiu: selo falso, Modo Sábio, a certeza da
  máscara. Contra alguém escondido ela recusa (SKILL_CHANNEL) e aponta os dois canais.
- O "+6 em Percepção" do Modo Sábio (magic.json) continua na `percepcao`: o sentido do sábio é chakra. Se o autor
  quiser que valha no corpo, é outra decisão.
- As fichas de antes sem sentido de porta: o sensoriamento sente como sempre (compatível).
- Ranks canônicos de furtividade em `checks.json#senses.canon_ranks`, rpg_interpretation provisória.
