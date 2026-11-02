# Relatório do piloto da rodada 3: "O Rei que delega" (PARCIAL)

> **Parcial, pausado no T07 de 30** a pedido do autor (2026-10-11), para o `/clear` do chat Dev.
> O episódio continua do T08 (a resposta do jogador já está no fim do [transcript](transcript.md)).
> O relatório final (§7 do [programa](programa.md)), o laudo do auditor (§8) e a lista para o autor
> escolher a ordem (§9) só saem no fim do episódio. Nenhuma regra foi corrigida durante o episódio.

## 0. Atualização de 2026-11-02: T08–T12, sem trava, auditoria conjunta

**Pausado no T12 de 30** (a resposta do jogador ao T12 está no fim do [transcript](transcript.md), pendente). A trava
do §9 saiu (decisão do autor): o que for g2–g3 se corrige já. A auditoria é conjunta, com o Dev no engine e no
estado e o Designer na condução e na narração (`dev/recado-designer-1.md`).

| | |
|---|---|
| Turnos do jogador | **12/30** (`T000011`–`T000015` da cópia nesta rodada; `T000010` é o turno meta de migração) |
| Fase | ainda a 1 (a audiência acabou no T12; o conselho da tarde é o próximo compromisso, e dele sai o gatilho da fase 2) |
| Atritos | **18** (6 novos: `SEM_SISTEMA` 3, `SISTEMA_RASO` 2, `INCOERÊNCIA` 1); em jogo, 15 em 12 turnos ≈ 12,5 por 10 |
| Custo | T08 3 comandos (1 recusa) · T09 2 · T10 4 (1 recusa) · T11 2 · T12 2: média 2,6. As 2 recusas são erros do GM (`NPC_WANTS_UNCHECKED`, regra nova; `attitude` fora da lista) |
| Narração | 100 % nos turnos medidos (`engine narration`) |

**Auditoria do Dev (engine e estado), T01–T12:**
1. **Saldo da estação divergente** (`INCOERÊNCIA` g2, corrigido): o `domain` somava só a despesa declarada (149 Ouros
   de sobra); o fechamento cobra também juros, tributo, projetos e mesadas (89, o número da Hilda). Agora os dois usam
   `domain.season_charges`, e o relatório mostra a conta aberta.
2. **A cópia de outubro não passava no engine de hoje:** 7 `SCHEMA` de `scale` em texto livre (erro do setup do GM).
   Migrada no turno meta `T000010`. Ficam o `WORLD_LAYERS` (potências sem rosto, ferida e relógio: a fase 3 vai ter
   pouco a mover no tick) e o `POWER_BELOW_DIAL` (o programa fixou "Santo em duas artes"; o piso de hoje do dial
   overpower é Rei). O autor decidiu que ele **fica Santo** e que, se houver combate, testa-se também (`programa.md` §10).
3. **Driver do playtest:** o `fill()` punha um menu fictício até em turno meta, e o recap passava a servir "1. a, 2. b"
   como menu em aberto. Corrigido (`menu=None` explícito fica `None`).
4. **Disciplina de conhecimento de NPC:** o GM tirou da narração, antes de aplicar, três falas que davam a um NPC um
   saber que o estado não dá (cônego e a rainha letrada; Adelheid e "todo mundo sabe que você quer ir"; uma batida na
   porta sem ninguém do lado de fora). O engine não pegaria nenhuma das três: ficam para o Designer.
5. **O jogador novo** recebeu um "anteriormente" do GM no lugar do T01–T06 na íntegra (o texto está no transcript).

**O que o jogador fez:** corrigiu a Caixa da Guarda (1/50, o tesouro como garantidor); criou a lei do custo da guerra
(a Fazenda lê o custo em viúvas antes de qualquer campanha); respondeu ao filho com o "parafuso a mais"; negociou com
Milis (o dízimo fica no reino com conta pública, o príncipe no banco da escola com o povo, a unção só depois da
primeira febre curada); e, a sós com a rainha, criou a mesa da escola. **Em 12 turnos, 9 instituições.** O motor de
instituição é a lacuna que domina o piloto.

## 1. Onde parou (outubro, T07)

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
