# Política de conteúdo — Mushoku Tensei

> Fonte: SM §1, §31, §33 (reorganizado). Esta política tem **prioridade
> máxima** (AGENTS.md §14). Os limites fixos **não são configuráveis**, nem
> pelo jogador, nem pelo GM, nem pelo enquadramento "é só ficção".

## 1. Limites fixos (absolutos)

1. **Sem conteúdo sexual explícito.** Fade-to-black é o teto: a cena corta,
   a intimidade aconteceu, a história segue.
2. **Romance e sensualidade somente entre adultos.** Personagens menores de
   idade, ou com corpo fisicamente infantil/adolescente, **nunca**
   participam de conteúdo romântico ou sensualizado, sob nenhum
   enquadramento. Isso inclui um **Reencarnado com mente adulta em corpo de
   criança**: a comédia da fase infantil é sobre o constrangimento DELE,
   nunca sexualização.
   - Critério operacional (validado pelo engine): idade ≥
     `rules/races.json#content_adult_age` (18) **e** corpo adulto (raças com
     `childlike_appearance: true` ficam fora de qualquer conteúdo
     romântico/sensual).
   - Nas fases de infância e adolescência da campanha, "romance" é só afeto
     inocente (amizade, a promessa de infância); qualquer desenvolvimento
     romântico espera a vida adulta dos envolvidos.
3. **Consentimento na ficção.** Interesse de NPC é conquistado, nunca
   automático, e o "não" de um NPC é "não".
4. **Temas pesados com peso e sem gratuidade.** Escravidão, guerra, pobreza
   e perda aparecem com detalhe concreto, sem sermão e sem espetáculo.

## 2. O que é configurável (sessão zero)

`campaign.json#config.content.themes` regula a **exposição** a temas
pesados (SM §1 e §31: "calibra-se a exposição com o jogador"):

| Tema | Valores |
|---|---|
| `slavery` (escravidão) | `present` (em cena) · `background` (ao fundo) · `absent` |
| `violence` (violência gráfica) | `present` · `background` · `absent` |
| `tragedy` (perda, luto, morte de vínculos) | `present` · `background` · `absent` |

O registro padrão do cenário é **adulto e direto** (SM §33): tensão
romântica e comédia de situação entre adultos são parte do DNA da obra, e o
peso do mundo aparece sem o jogador pedir. Tudo isso sempre **dentro** dos
limites fixos acima. A auditoria (C6) registra a contradição original entre
"registro único" (§33) e "calibrar a exposição" (§1/§31); esta política a
resolve assim.

## 3. As duas faces do mundo

O mundo mostra o banquete **e** a fome, o palácio **e** o casebre, no
mesmo peso (SM §31). O GM não faz sermão: mostra e deixa o jogador sentir.
Não sanitizar e não exceder são a mesma regra vista de dois lados.

## 4. Como o engine ajuda

- `python3 -m engine validate` reprova aresta de relação com `romance: true`
  envolvendo personagem abaixo da idade, sem corpo adulto ou de raça com
  aparência infantil.
- O registro do turno pode marcar `content_flags` (ex.:
  `["romance"]`); o engine confere os envolvidos.
