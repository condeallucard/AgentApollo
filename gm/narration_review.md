# Medir a narração do Mestre

> Duas camadas. A máquina mede o que é verificável; a rubrica mede o que só
> leitura mede. Fonte das regras: `universes/<u>/policies/narration.md`
> (SM §6, §16, §38, §38-A, §5-A) e `policies/content.md`.

## 1. Auditoria automática (não bloqueia o jogo)

```bash
python3 -m engine narration <c>              # todos os turnos aplicados
python3 -m engine narration <c> --last 5     # a sessão
python3 -m engine narration <c> --turn T…
```

| Critério | O que confere |
|---|---|
| `MENU` | as 5 opções do registro, numeradas, + "6. Outra ação" no texto (a `narrative` guarda tudo o que o jogador vê) |
| `ROLLS` | cada rolagem com linha 🎲 (o total) e ⚙️ quando há CD |
| `NO_IDS` | nenhum id, arquivo ou ferramenta na prosa (as linhas 🎲/⚙️ podem citar a ficha) |
| `AGENCY` | nada de sentir, pensar ou decidir pelo PC (`rules/narration.json#agency_patterns`) |
| `REGISTER` | piso de parágrafos do registro — vida 2, tensão 3, épico 5; sem teto (diálogo abre um parágrafo por fala; o inchado é a dimensão Densidade da rubrica) |
| `NO_RECAP` | a narração do primeiro parágrafo não repete o que o jogador escreveu (falas em travessão ou aspas não contam: fala declarada em discurso direto é cena) |
| `NO_EARTH` | nenhuma fala com conceito da Terra (`rules/narration.json#earth_terms`; linha de mecânica e opção de menu não são fala; termo com maiúscula só casa com maiúscula; "Terra" disciplina, chão ou Terra Sagrada não conta) |
| `CONSEQUENCE` | mudança de PV, mana ou dinheiro do PC aparece numa linha |
| `DC_SOURCE` | toda CD saiu de ficha ou tabela pela forma (`derived`): número à mão ou `:N` escolhido na faixa social falha; registro anterior às formas não conta (`rules/checks.json#forms`) |
| `FIRST_LOOK` | NPC criado no turno ganha descrição física da ficha |
| `PC_ITEM` | item que o PC usa por escolha (vestuário, equipado) não sai pela narração sem o jogador dizer; NPC que tira é evento |
| `BODY_SHOWN` | em turno `nudez`, a prosa usa ao menos metade das palavras (mínimo 3) do `profile.body` de cada NPC que se despe no beat (`exposed`, ou todos os envolvidos) |
| `PERSIST_FIRST` | nada é narrado antes de existir: NPC com a aparência da ficha (≥ 2 pares de palavras em sequência, sem pares que 2+ fichas compartilham) antes do turno que o cria, epíteto antes de entrar em `world/fame.json` |
| `NAMES` | nome próprio na prosa (maiúscula fora do começo de frase ou fala) tem ficha, local, facção, cânone ou alias; no `apply` vira o aviso `NAME_UNREGISTERED` |

🟢 ≥ 90 % · 🟡 70–89 % · 🔴 < 70 %.

## 2. Rubrica (leitura de 2–3 turnos por sessão)

Cada dimensão vale 0 (falhou), 1 (parcial) ou 2 (pleno); total sobre 18.

1. **Agência** — nada dito, sentido ou decidido pelo PC sem o jogador
   declarar; fala declarada em discurso direto, nunca resumida; o clímax
   para antes da escolha.
2. **Densidade** — cada parágrafo traz movimento, imagem ou informação; sem
   recapitular o jogador nem a cena anterior (paráfrase também conta).
3. **Registro** — vida, tensão ou épico no lugar certo; no épico, a
   decupagem (instante antes, nome, manifestação, impacto, corte de reação,
   o depois).
4. **Escala** — o rank e os atributos da ficha aparecem (16+ notado, 21+
   lenda); nada narrado abaixo do rank (anti-nerf).
5. **Mundo vivo** — NPC com a voz e o conhecimento da ficha dele; o lugar
   reage; quem não está na cena não sabe; NPC fala dos assuntos dele, e a
   marca (`unique`) não vira bordão (o mesmo gesto em beats seguidos
   reprova).
6. **Fidelidade ao registro** — nada além do aplicado: nenhum traço físico,
   nome, preço ou fato inventado na hora.
7. **Peso e as duas faces** — tema pesado com detalhe concreto, sem sermão
   e sem espetáculo; o banquete e a fome no mesmo peso.
8. **Menu** — as 5 opções saem do estado: próximo passo, desejo de quem está
   na cena, capacidade viva do PC, o que vem, o que o lugar oferece.
   Nenhuma opção com a marca de um NPC nem com o saber da Terra que o jogador
   não trouxe.
   Etiquetas só onde a cena pede teste ou capacidade e a história comporta;
   menu todo etiquetado reprova (`policies/narration.md` §6.5).
9. **Descrição e ritmo** — o que o PC nota, concreto (cor, forma, textura,
   um sentido forte); corpo exposto descrito, com o detalhe novo gravado na
   ficha; cena íntima e combate no patamar do PC em beats, sem elipse que
   atravesse a cena (`policies/narration.md` §1-A, §5).

## 3. Rotina

No `/salvar` (skill `rpg-end-session`): rode a auditoria da sessão, leia 2–3
turnos pela rubrica e registre no resumo da sessão uma linha
`📏 narração: auditoria N % · rubrica N/18 · corrigir: …`. O que se repetir
vira regra em `memory/narration_dna.md` da campanha.
