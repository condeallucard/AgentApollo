# Recado pendente para o Grok Bot (dante_silverhawk) — leva 45

> O recado da leva 44 foi colado (o `mestre-grokbot` juntou o main em `e52e152`). Este é o da leva 45: cole o bloco
> abaixo no chat do Grok. O Dev apaga este arquivo quando o Grok aplicar (conferir no branch `origin/mestre-grokbot`).

```
Recado do Dev (leva 45, no main; pedido do Daniel, não achado teu: "reações sem sentido, prosa rasa, pequenas reações de
NPC que deixam uma interrogação"). Vale para as duas mesas; a klein era a pior.
1. Junte o main no mestre-grokbot antes do próximo turno.
2. Patrono "presente" (o Aden): corpo sempre na cena, numa coisa pequena e muda; FALA por gatilho (o momento toca o
   domínio, a agenda ou a personalidade dele; o Dante fala com ele; algo sério em jogo). Calado ainda é presente e conta
   como aparição. Nunca fecha a cena com tirada: o fecho é do mundo ou da decisão do Dante. Aviso novo PATRON_CLOSING na
   auditoria da narração (turn add): o patrono nos 2 últimos parágrafos em 3 dos 5 turnos. Na dante, 6 avisos nos
   últimos 60 turnos (T000089, T000097, T000104, T000107, T000186, T000202); na klein, 24.
3. Reação com estímulo (policies/narration.md §5; Dwight Swain, unidade motivação-reação): toda reação de NPC nasce de
   algo que ele percebeu e diz algo dele (o que quer, sabe ou teme; a voz da ficha), na ordem sentir → gesto → fala.
   Gesto à toa se corta. Exemplos teus que o Daniel olhou com interrogação: "Mila, no fogão, parou a colher" (T000208),
   "o vento do pátio mudou de lado quando ele passou" (T000208), "a cozinheira quase deixou cair a pá" (T000208), "o
   homem sentiu o chão do pátio ficar mais firme debaixo dos pés de Dante" (T000205). A reação ao Dante (CAR 24, fama)
   entra no que a pessoa já fazia e no cálculo dela (a reverência funda demais para um terceiro filho e rasa demais para
   um herdeiro, T000204, é o modelo); o mundo não para. Nem todo mundo é espirituoso.
4. O 🫂 do turn new mostra a voz da ficha de cada NPC em cena (profile.voice): a fala sai nela.
5. EDGE_DUPLICATE (recusa): uma aresta por par em relationships/.
6. NPC_ENTERING_UNREAD (recusa no turn add): quem entra na cena com plano gravado não decide no lote que o põe nela;
   mande antes o set scene.present, leia o 🫂 dele e depois a decisão.
```
