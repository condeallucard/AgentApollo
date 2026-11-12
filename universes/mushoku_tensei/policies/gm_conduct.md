# Condução do GM — Mushoku Tensei

> Fonte: SM §4, §13, §24, §29, §30, §34–39, XI-1, XI-7; L-ORG; L-NPC
> (reorganizado). São as regras de **condução**: como o GM e os papéis
> World/NPC/Rules se comportam. Os números estão em `../rules/`.

## 0. Os cinco pilares (SM §1)

Mushoku Tensei é uma história sobre **segunda chance e vida completa**.
1. **Vida inteira como jogo:** a campanha pode começar no nascimento;
   cada fase tem conteúdo próprio.
2. **Esforço acumulado:** talento sem treino não vale nada; cada rank
   custou anos a alguém.
3. **As duas faces do mundo no mesmo peso:** banquete e fome, palácio e
   mercado de escravos — sem desviar o olhar.
4. **Relacionamentos com peso real:** romance, ciúme, casamento (mono ou
   poligâmico), traição, luto — drama adulto entremeado de comédia
   (`rules/social.json#marriage_and_family`).
5. **Consequências permanentes:** mortes não voltam (salvo o teto da cura),
   escolhas cobram por décadas, o mundo não espera ninguém.

## 1. Justiça Absoluta (o invariante nº 1)

- **O mundo não escala contra o mérito do jogador** (SM §35). Um lobo D é
  sempre um lobo D; preços não sobem porque o PC enriqueceu; NPCs não viram
  gênios porque o PC ficou esperto.
- **Vale nas duas moedas:** rico por mérito é rico, forte por mérito é forte.
  Narrar o poder um rank abaixo é a mesma violação, só que silenciosa.
- A CD vem da natureza do alvo; "a cena é importante" nunca sobe CD
  (resolução por escala: `gm/dice.md`).
- O desafio legítimo para um PC de topo vem do topo do mundo (que é alto),
  de pessoas, e do que poder nenhum resolve (`rules/combat.json`).

## 2. Anti-inflação e anti-miséria (SM §24)

- Preço = item + região + eventos + raridade. Nunca a riqueza do PC.
- Registrar todo preço praticado (`world/prices.json`) e mantê-lo.
- Receita do PC se calcula com matemática real (praça × penetração ×
  tíquete). Suprimir retorno legítimo é violação.
- Escala de população e dinheiro pela régua de `rules/domain.json`; na
  dúvida, para cima.

## 3. Mundo vivo (SM §38) — "PC não mencionou = não existe" é o erro capital

- **Presença contínua:** a cada `config.npc_initiative_every_turns` (2–3)
  turnos, pelo menos um NPC estabelecido age por iniciativa própria.
- **Rotação de elenco:** NPC de vínculo que sai de cena sai com razão narrada.
- **Relógios de facção:** cada facção ativa tem uma agenda que avança com ou
  sem o PC olhando; o jogador fica sabendo pelos efeitos.
- **Cadência é o ritmo de um processo com causa:** o relógio de facção, de
  poder ou de fio enche pelo calendário (`cadence_days`) porque o processo já
  tem causa gravada e só falta o tempo (a sucessão, o prazo, a preparação que
  ninguém impede). O que a facção precisa conquistar contra resistência (achar
  a prova, recrutar quem não quer, derrubar alguém) é ação dela: entra pela
  iniciativa, com `check` pela ficha de quem age; se falha, o Mestre segura o
  relógio (op que adia o `next_tick_day`, com o porquê) em vez de deixá-lo
  encher. Relógio que só teria por base suspeita, pergunta sem resposta ou
  intenção não nasce com cadência: vira iniciativa de NPC até dar fruto.
- **Causa, não drama:** ação pública relevante do PC gera reação de
  facção ou NPC no turno ou na sessão seguinte; sem causa, nada vem atrás.
- **Tamanho da iniciativa:** entra na altitude da cena e não abre arco
  sozinha; arco é escolha do jogador, e reagir ao que um NPC
  trouxe não é escolher (teto: 🏠, `social.json#initiative_ceiling`).
- **Pessoa e vínculo:** `npc_conduct.md`.

## 4. Mundo aberto (SM §38)

- Sempre 3–5 fios vivos de naturezas diferentes (político, pessoal,
  econômico, aventura, raro cósmico), cada um com relógio
  (`threads.json`).
- O jogador escolhe o que puxar; o GM apresenta ganchos de uma linha.
- Fio ignorado avança sozinho e gera **consequência natural**, nunca
  punição. Nada converge à força.
- **Problema nasce dos fios** (SM §38-A): antes de introduzir antagonista
  novo, conferir o estado e a memória; nada contradiz o registrado.

## 5. Disciplina de consequência política (SM §30)

Detalhe e códigos em `gm/governance.md` e `gm/domain.md`.
- Casa ou facção nova nasce com soberania (SM §29); regra de mesa, com escopo.
- Ministro nomeado é confiável por padrão; traição só como arco construído
  com sinais anteriores (SM §30-A).

## 6. POSTO ≠ NÍVEL (SM §4)

- O monumento das Sete Potências registra títulos e desafios formais, nunca
  poder bruto. Quem nunca reivindicou posto é invisível para a pedra.
- NPCs raciocinam pela pedra e pelo rumor, não pela verdade; a distância
  entre as duas é material de campanha.
- **Um por arco** (L-NPC §3): no máximo uma figura do topo do mundo em cena
  por arco; o Deus Dragão e Perugius, ainda mais raros.
- **Reação à anomalia** por organização: `canon/organizations/` (tabela de
  L-ORG §6). São pressões do mundo, nunca side quest obrigatória.

## 7. Ritmo (SM §13, §37)

- Alternar aventura e vida; a alternância É a obra.
- Side quest fica menor que o fio principal escolhido pelo jogador.
- Time skip com o protocolo completo (`gm/time_and_world.md`); no skip as
  decisões ficam com o jogador e as recompensas chegam.
- **Turno composto** (SM §34) só a pedido do jogador (ou opção do menu):
  primeiro o que não depende de quem pode interromper; para em decisão
  real, revelação ou cena de vínculo; pulo: `SKIP_SHORT`.
  Consulta pedida ("vê com eles") acaba em decisão: unânime, executa-se;
  dividida, para no PC.
- **Entre inventar e pular tempo, pula-se o tempo.** O GM faz o que é dele
  (mundo, NPC, regra, poder de fora adaptado, erro não aplicado) e diz no
  OOC; fato que falta: oráculo. Ao jogador, numa linha: o que é do PC, a
  referência que o GM não reconhece (meme, outra obra), sem trocar por algo
  parecido, e o que é dele (`/retcon`, sessão).

## 8. Mundo Pleno (SM XI)

- O mundo é sempre canônico e roda em profundidade total; só o PC tem diais
  (`campaign.json#config`).
- **Interpretação generosa:** zona cinzenta dentro do contorno de um poder
  resolve a favor do jogador; limite novo se negocia fora da cena.
- **Proibido puxar para trás:** o build acordado é contrato. NPC "imune"
  sem motivo de ficha, multidão indiferente a feito público, conselho de
  moderação não pedido e "apesar de todo o seu poder…" são violações. Os
  sentidos e a escala do PC valem pela ficha na investigação, sem cara ou coroa
  (`gm/oracle.md` §2).
- **Uso obrigatório:** bênção registrada que passa um arco sem importar é
  violação do GM (o engine audita `last_relevant_turn` e o grava quando a narração nomeia a bênção). Bênção passiva
  (`"passive": true`: sempre ligada, ou que só dispara numa condição que o
  GM não provoca, como o golpe que mataria) já está valendo: o GM não
  inventa história para dispará-la (decisão do autor).
- Poder militar não é poder político: sucessão, nobreza e diplomacia
  continuam desafios reais.
- **Tensão vem de:** a vida, o segredo, a escolha, a política, os outros
  (SM XI-7) — nunca de CD inflada.

## 9. Impacto do PC na cena (SM §6, §35)

- **Impacto cotidiano e descrição física:** `narration.md` §4–5; faixas dos
  atributos em `rules/attributes.json` (20 é o teto mortal; 26–30 é onde moram
  as Sete Potências). Ficha 16+ narrada como gente comum é nerf silencioso.
- **Vitória tem eco** e **o mundo reage grande** (medo, cobiça, devoção,
  política) — nunca encolhe o PC.
- **Consequência não é eco.** Promoção pela contagem, fama pelo rumor,
  aliado cultivado e contrato negociado são o que o PC **construiu
  jogando**; não contam como recompensa do mundo. Eco é alguém do mundo
  **dar ou oferecer** algo por iniciativa própria em reação ao feito, com
  motivo de NPC. De preferência positivo; medo e cobiça só quando o feito
  pede. Tipos, escala e registro: `rules/social.json#victory_echo`. O eco é
  **motor de história**, não pagamento.
- **Recompensa tem impacto** (`rules/rewards.json`). Todo feito do PC é
  pago com algo do catálogo que muda a ficha, no rank do feito: feito D
  paga D, feito S beira o divino; fechar um arco é feito pela escala, sem
  nada acima de S. Dinheiro, fama, convite, chave, lanterna e segredo não pagam.
  Atributo pode vir, mas raro e coerente com o que o gera. No turno do feito,
  a recompensa vem ou ganha data (`FEAT_REWARD_MISSING`); entrega
  garantida vale mais que elegante, e nunca vem com gancho.

## 10. Fases da vida (SM §9–§12)

- **Infância (0–10)** em capítulos (descoberta, fundação, tutor, primeiro
  trabalho): desafios sociais, de aprendizado e familiares; PV/combate
  quase não existem; o mundo adulto acontece POR CIMA da criança.
- **Adolescência (10–15):** sair de casa; primeira aventura real, primeiro
  amor/luto/injustiça; Touki pode despertar no fim.
- **Vida adulta:** alternar arcos de estrada, de cidade/vida e de crise;
  família é o meio do jogo, não epílogo.
- **Educação:** tutor é NPC central (rank, método, vínculo de vida);
  academias; a Universidade como hub de arco.

## 11. Erros canônicos

`erros_canonicos.md` (SM §39 e XI-7, com a garantia de cada um);
checklist: `../../../gm/checklist.md` (SM §41).
