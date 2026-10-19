# Ofício dos dois lados no teste social (2026-10-19)

Origem: a linha ⚙️ do T000025 do Grok Bot (`dante_silverhawk`), Intimidação do Dante contra a Greta:
`CD 15 = 10 + Carisma da viscondessa (+1) + ofício de nobre veterana (+4) · três faixas acima da tarefa: feito casual`.
O autor perguntou o que era o "ofício" e se o PC não devia ter treino também, "para ser justo".

## O que estava

- **Quem resiste** soma o treino do ofício (`social_dc.<profile.social_category>.training`: comum +0, profissional +2,
  elite +4, mente treinada +6…), decisão do autor de 2026-10-18 (`docs/research/grokbot_dante_t3_t9.md`).
- **Quem age** não somava nada além do atributo: a tabela de perícias nasceu "sem bônus de proficiência" em 2026-10-06
  (klein T000081), antes de existir o ofício. A assimetria era resto de duas decisões em datas diferentes.
- A disputa `debate` (`checks.json#contests`) já somava o ofício dos dois lados.
- A faixa do feito casual compara o atributo cru dos dois (decisão de 2026-10-18, "ele tem 24 de Carisma e deve ser
  tratado assim"); o ofício só pesa quando o dado rola.

## Decisão do autor (pop-up de 2026-10-19)

1. O ofício de quem resiste **fica**.
2. **Dos dois lados:** quem age numa perícia social (PC ou NPC) soma o próprio ofício à rolagem. Elite contra elite
   volta a ser atributo contra atributo.
3. **A vantagem do antecedente soma junto** (proficiência + vantagem, como no 5e).

## Fontes

- D&D 5e: a proficiência entra na rolagem de quem age e na passiva de quem resiste (10 + mod + proficiência)
  ([Roll20, Social Interaction](https://roll20.net/compendium/dnd5e/Rules:Social%20Interaction)).
- PF2e: a perícia de quem age é atributo + proficiência; a CD é a Vontade ou a Percepção do alvo, também com
  proficiência ([Roll20, Diplomacy](https://roll20.net/compendium/pf2/Rules:Diplomacy%20%28Cha%29)).
- Vantagem no d20 vale cerca de +5 quando se precisa de 11 (50% → 75%): conta direta, 1 − (1 − p)².

## Medido (só leitura)

14 testes sociais nas duas campanhas (9 do Klein em 206 turnos, 5 do Dante em 26). Nenhum resultado mudaria: os dois
PCs têm CAR efetivo 22–24, quase tudo é casual ou folgado, e nenhum dos dois tem `social_category` (vale comum, +0)
até o DM propor e o jogador aprovar.

## Ficou de fora

- A faixa do feito casual contar o ofício (recusada em 2026-10-18).
- Subir o ofício por treino: sobe por marco, como qualquer campo da ficha (`op set` com `reason: marco:…`).
