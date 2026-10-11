# Relatório do piloto da rodada 3: "O Rei que delega" (PARCIAL)

> **Parcial, pausado no T07 de 30** a pedido do autor (2026-10-11), para o `/clear` do chat Dev.
> O episódio continua do T08 (a resposta do jogador já está no fim do [transcript](transcript.md)).
> O relatório final (§7 do [programa](programa.md)), o laudo do auditor (§8) e a lista para o autor
> escolher a ordem (§9) só saem no fim do episódio. Nenhuma regra foi corrigida durante o episódio.

## 1. Onde parou

| | |
|---|---|
| Turnos do jogador | **7/30** (`T000003`–`T000009` da cópia; `T000001`–`T000002` são a montagem) |
| Fase | 1, **Decreta** (T01–T08), ainda dentro da primeira audiência pública (dia 1 da primavera de K450) |
| Estações fechadas | 0/8 |
| Retcons | 0/2 |
| OOCs do jogador | 2 (o que um domínio faz; quanto vale a prata e o tamanho da tropa) |
| Narração (`engine narration`) | 98 % em 8 turnos; a única falha é o falso positivo "Vossa" (ver atrito do T01) |
| `validate` da cópia | ✅, só os avisos `UNUSED_TRAIT` das bênçãos que ainda não entraram em cena |

O que o jogador fez em 7 turnos: ouviu a Inteligência antes do trono e mandou vigiar os Blackboar sem
agir; criou o **arquivo escrito da Inteligência** (data, fonte, confiança 1–5); pôs a Igreja depois do
povo e sentou sem coroa; mudou o **pedágio do Vau** (o desconto do tratado vai com a carga, não com o
casco, com papel em duas vias e prova até o fim da estação); decretou a **medida única** do reino com
padrões de pedra (o alqueire escolhido pela rainha e pelos moleiros); criou o **Livro das Petições** (caso
igual, decisão igual); e fundou a **Caixa da Guarda** (pensão de viúva e de aleijado), que a Fazenda
mostrou ser cara demais. No T08, já recebido, ele corrige a caixa para um cinquentavo dos homens com o
tesouro como garantia.

Ainda não exercitado da fase 1: banco e crédito (`fazenda`), impostos, campanha de atração populacional,
sentimento por audiência fora da capital, imprensa e censo. As fases 2–4 não começaram.

## 2. Custo do protocolo

| Turno | Comandos do engine | Recusas do `apply` |
|---|---|---|
| T01 | 3 | — |
| T02 | 4 | — |
| T03 | 4 | `HP_DERIVED` (erro do GM: PV do NPC novo fora da VIT) |
| T04 | 2 | — |
| T05 | 2 | — |
| T06 | 4 | `NPC_DID_NOT_PERCEIVE` (erro do GM: a viúva fora das testemunhas) |
| T07 | 3 | — |

Média **3,1** comandos por turno, máximo 4. As duas recusas foram erros do GM (o helper `character()` do
driver não deriva o PV da VIT; uma referência `perceived` errada), não do sistema: nenhuma conta como
`BUROCRACIA`.

## 3. Atritos até aqui

**12 atritos** (3 da montagem e da sessão zero, 9 em jogo). Em jogo: **9 em 7 turnos ≈ 12,9 por 10
turnos**. Por código: `SISTEMA_RASO` 7 · `SEM_SISTEMA` 4 · `RECUSA_INDEVIDA` 1. Por gravidade: g2 7 · g1 5 ·
g3 0 (nada travou o jogo).

### Priorizados (proposta do GM; a ordem é do autor)

1. **Instituição sem motor** (`SEM_SISTEMA` g2 ×3: T02 arquivo da Inteligência, T06 Livro das Petições,
   T07 Caixa da Guarda; g1 T05 medida única). O jogador desta persona cria uma instituição por turno, e
   todas viram regra de mesa em texto (`world/table_rules.json`) sem efeito mecânico: não guardam
   conhecimento, não mexem em legitimidade nem em sentimento, não têm custo nem risco calculado, e o
   fechamento da estação não as enxerga. É o sinal mais forte do piloto e casa com o motor genérico de
   **Organização** do §4 do handoff (as 5 qualidades do REIGN, só pelo bench).
2. **Economia do domínio sem granularidade** (`SISTEMA_RASO` g2 ×2 e g1 ×1: T03 renda sem valor por fonte,
   T04 efeito de uma política de pedágio, T06 soldo fora das tabelas). Para responder a uma petição, o GM
   teve de inventar a divisão do pedágio (900 = 300/400/200) e o soldo de guarda; e não há regra para o
   que uma política de comércio muda (frete, receita, prosperidade).
3. **Legitimidade e sentimento sem régua** (`SISTEMA_RASO` g2 ×2: montagem, T03). A legitimidade não tem
   número (os 4 eixos da régua entre tronos são só nomes), e a regra de sentimento só tem o teto da
   devoção: quanto uma decisão pública move a aprovação é decisão de cabeça (+2/+2 no T03).
4. **Fundo e seguro** (`SEM_SISTEMA` g2, T07; sobrepõe o item 1). A Caixa da Guarda virou um campo novo
   `fundos` na ficha do domínio, que o `domain --season` não processa; o GM vai ter de mover o saldo à mão.
5. Menores (g1): quantos domínios cabem no especialista (sessão zero); lealdade de ministro na escala de
   afeto (montagem); "Vossa Majestade" tomado por nome próprio (`NAME_UNREGISTERED`, T01).

### Integridade do piloto (não é atrito dos 6 códigos)

O subagente do jogador **não recebeu** o `CLAUDE.md`, o `AGENTS.md` nem a memória, e não chamou nenhuma
ferramenta. **Recebeu**, sem opção de desligar: o status do git com as últimas mensagens de commit
("jogador cego como subagente", "Yhwach"), o diretório de trabalho (`…\MUSHOKU TENSEI RPG`), o e-mail do
autor e o texto do hook `SubagentStart` do plugin Ponytail ("You are a lazy senior developer"). O
vazamento é de moldura (ele sabe que é um teste e qual é o universo), não de regra. Fica para o auditor.

## 4. O que fica para o fim do episódio

- T08–T30 pelo programa (o autor pediu **ritmo mais rápido**: turno composto, petições em bloco, o menu
  parando só na próxima decisão de peso).
- 8 fechamentos de estação, até 2 retcons.
- Auditor (subagente novo, prompt fixo do §8), relatório final (§7) e lista priorizada (§9).
