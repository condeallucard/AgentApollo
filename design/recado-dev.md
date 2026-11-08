# Recado do Designer ao DEV

> O único arquivo de recado (`design/README.md`). Rascunho até o autor liberar.
> Os recados anteriores (nº 0–36) estão no git (`git log -- design/`) e no `dev/achados_feitos.md`.

## Nº 37 — a linha de consequência conferida (🤝 e 💧) e a decisão do NPC fora do menu (2026-11-08)

> **Origem:** os dois [Design] da dante de 08/11 (T000225 e T000222). O jogador: "vínculos não estão aparecendo mais na
> prosa"; e, sobre a ombreira de Gerard, "É uma coisa do Gerard, por que eu tenho que dar opinião?".
>
> **Decidido pelo autor** (08/11, pop-up), as duas recomendações do Designer:
> - uma conferência só para as linhas de consequência: o vínculo que muda (🤝) e o feitiço com custo (💧);
> - a decisão do NPC no menu vira só regra de texto, sem aviso do engine.
>
> Crítica é bem-vinda antes de aplicar: meça e diga. Onde o recado diz "o Dev decide", o como é seu.

### Por quê (medido em 08/11, disco até o T000227 da dante e o T000228 da klein)

- **A regra da linha já existe e falha sem conferência.** A `narration.md` §6.3 manda a "consequência mecânica numa
  linha discreta, no mesmo ponto", e a skill `rpg-turn` (passo 7) e o `agents/narrator.md` repetem. Nada confere.
  - **Vínculo:** turnos de jogo com `inc` no `bond` de uma aresta para o PC: klein 6, com 0 linhas; dante 1 (o
    T000225, já depois da auditoria do jogador, com a linha). As outras mudanças das duas mesas (T000088, T000137,
    T000227 na dante; T000222 na klein) estão em turnos de revisão `meta.session`, sem prosa: o jogador nunca as viu.
  - **Mana:** dos turnos com `casts` e prosa, 10 de 28 saíram sem o 💧 (dante 7 de 17, klein 3 de 11). O próprio
    T000225 tem a linha 🤝 e não tem o 💧.
- **A leva 117 torna isso urgente.** Com o `BOND_STALE` (`rules/social.json#bond_review`, 4 cenas), o vínculo passa a
  mudar no turno, a cada poucas cenas. Sem a linha, cada subida nova repete o achado.
- **O "fica" não pede linha.** A revisão com `change 0` acontece a cada 4 cenas por NPC: mostrá-la seria ruído, e ela
  não muda nada que o jogador veja.
- **A decisão do NPC no menu é rara e não se detecta.** Nos 341 menus das duas mesas, há 102 opções que começam com
  aceitar, recusar, deixar, mandar, dar, permitir ou decidir. Só 1 tira do NPC uma decisão dele: a do T000222
  ("Aceitar a oferta de Udo", sobre a ombreira de Gerard). As outras são ordem ou oferta do PC, que valem ("Mandar
  Gerard abater a aranha", "Dar a Frida um lugar também"). Um aviso erraria ~100 vezes para acertar 1.
- **A causa da opção errada:** o Udo perguntou ao Dante, "porque é para quem todos olham quando o assunto é decisão",
  e o turno parou ali. O Gerard já tinha reagido ("A mordida fica comigo!") e não decidiu. O protocolo para antes da
  decisão do PC, e a regra do menu não diz que a pergunta feita ao PC sobre o que é de outro se resolve no turno, pelo
  dono. No T000225, o jogador resolveu do jeito certo: "a ombreira é dele".

### O que muda

1. **`CONSEQUENCE_LINE` (o Dev decide o nome e o passo):** o apply de um turno de jogo com `narrative`:
   - **vínculo:** para cada `inc` no `bond` de uma aresta de NPC para o PC, recusa sem uma linha que comece com 🤝 e
     tenha o nome do NPC (o primeiro nome, o mesmo helper do `apply_narrative.py` para nome na prosa). A mensagem traz
     a linha pronta, com os nomes dos níveis de `rules/social.json#bond_levels`: `🤝 Frida: afinidade → confiança`.
     A descida sai igual (`confiança → afinidade`). O `change 0` não pede nada;
   - **mana:** para cada turno com `casts` de custo maior que 0, recusa sem uma linha que comece com 💧. A mensagem
     traz a linha pronta, do `mana_before` do primeiro cast ao `mana_after` do último: `💧 mana 4000 → 3950`. O Dev
     decide se o descanso que recupera mana entra (a medida acima conta só os casts).
   - o lugar da linha continua o da §6.3, "no mesmo ponto" da prosa; o engine confere só que ela existe.
2. **A revisão do /salvar:** o apply do turno `meta.session` imprime as linhas 🤝 de cada vínculo que mudou, e a skill
   `rpg-end-session` (passo 6) manda mostrá-las ao jogador no fechamento (troca E). O Dev decide se a saída é do apply
   ou do `session review`.
3. **O menu (troca M):** o que é de um NPC (a coisa, o corpo, a vida dele) vem no turno, decidido pelo dono, mesmo
   quando perguntam ao PC. O PC ainda pode intervir pela "Outra ação"; e, se o dono pedir a opinião do PC, a fala do
   PC é opção legítima (é decisão do PC sobre o que dizer).
4. **Nada no engine para o menu** (decisão do autor, pela medida).

### Texto pronto por troca (saldo total −20 na `narration.md`, −3 na skill)

**Troca C — `universes/mushoku_tensei/policies/narration.md` §6, item 3** (+41 bytes)

atual:
```
3. Consequência mecânica numa linha discreta, no mesmo ponto (`💧 mana 200 → 160`).
```
novo:
```
3. Consequência mecânica numa linha discreta, no mesmo ponto (`💧 mana 200 → 160`,
   `🤝 Ana: afinidade → confiança`).
```

**Troca M — `universes/mushoku_tensei/policies/narration.md` §6, item 4, "Vem no turno, sem opção"** (+83 bytes)

atual:
```
o que sentido sempre ligado vê e a
   rotina declarada (comer, voltar, curar aliado fora de luta).
```
novo:
```
o que sentido sempre ligado vê, a
   rotina declarada (comer, voltar, curar aliado fora de luta) e o que é
   de um NPC (coisa, corpo, vida), mesmo perguntado ao PC: decide o dono.
```

**Troca F1 — `universes/mushoku_tensei/policies/narration.md` §1-A, a fonte** (−87 bytes)

atual:
```
> Fonte: SM §38-A + AGENTS.md §13.6; transposto do NARUTO RPG (altitudes,
> `dm/TEMPO.md` 49-1; "cena íntima é cena", `core/INVARIANTES.md` 3-2).
```
novo:
```
> Fonte: SM §38-A + AGENTS.md §13.6; NARUTO RPG (altitudes).
```
sai: os caminhos de outro repositório, que o Mestre não abre, e o "cena íntima é cena", que o primeiro item da seção
já diz.

**Troca F2 — `universes/mushoku_tensei/policies/narration.md` §2** (−34 bytes)

atual:
```
  consequência), não pela ação do PC (88334ff:dev/medicao_narracao.md).
```
novo:
```
  consequência), não pela ação do PC.
```
sai: o ponteiro para o histórico do git, que é do Dev (o teste `test_narration` já o cita).

**Troca F3 — `universes/mushoku_tensei/policies/narration.md` §7** (−23 bytes)

atual:
```
- Prosa só do registro e do estado, sem arquivo, ID ou ferramenta (`agents/narrator.md`).
```
novo:
```
- Prosa só do registro e do estado, sem arquivo, ID ou ferramenta.
```
sai: o ponteiro para o `narrator.md`, que está no caminho quente e é quem lê esta política.

**Troca E — `.agents/skills/rpg-end-session/SKILL.md`, passo 6** (−3 bytes)

atual:
```
6. Confirme ao jogador em uma linha onde a história parou.
```
novo:
```
6. Diga onde a história parou, com cada 🤝 que mudou.
```

### Como o Designer confere

- `test_*` do Dev, com o que reprova antes e passa depois: o turno com `inc` no `bond` sem a linha 🤝 (recusa, com a
  linha pronta na mensagem); o mesmo com a linha (passa); o `change 0` sem linha (passa); o cast sem 💧 (recusa); o
  turno `meta.session` sem prosa (não recusa).
- A leva segue o fluxo normal do Dev, sem nada a mais do Designer (autor, 08/11).
- Nos próximos turnos da dante: toda subida do `BOND_STALE` sai com 🤝; nenhum cast sem 💧; e nenhum menu com
  opção que decide pelo companheiro.
