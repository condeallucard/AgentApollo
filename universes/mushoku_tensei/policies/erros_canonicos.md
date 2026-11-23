# Erros canônicos a evitar — SM §39 (1–43), XI-7 (M1–M18) e do projeto (P)

> Checklist de auditoria do GM. Coluna "Garantia": **engine** = o
> `apply`/`validate` recusa ou avisa (código entre parênteses); **protocolo** =
> o arquivo que manda fazer o certo.

| # | ❌ Erro | ✅ Certo | Garantia |
|---|---|---|---|
| 1 | Mana cresce em adulto | trava na maturação (~10–12); treino precoce é a única expansão | engine (`MANA_LOCKED`) |
| 2 | Rank de aventureiro mede poder | mede histórico; Santo recém-registrado é F | `rules/guild.json`; engine (`QUEST_RANK`) |
| 3 | Cura não recupera membros / cura tudo de graça | tabela §15: Santo com ossos, Rei sempre, Divino ressuscita recém-morto; curador Santo+ raro e caro | `rules/magic.json#healing_table` |
| 4 | Mago de alto rank intocável | Touki equaliza; encantamento interrompível | `rules/magic.json#incantation`; `engine cast` |
| 5 | Teleporte como transporte | círculos antigos raros, tabu, imprevisíveis | `canon` MT-CAN-10 |
| 6 | Fama global instantânea | fama a pé, local, distorcida; exceção: monumentos | engine (rumor com atraso por distância); `rules/social.json#fame` |
| 7 | Reencarnado fraco "por equilíbrio" | pacote 5-A deliberadamente forte | `gm/character_creation.md` |
| 8 | Preço/inimigo escala com o PC | anti-inflação + Justiça Absoluta | engine (`price` sem PC; CD por tabela) |
| 9 | Epíteto escolhido pelo PC | o mundo apelida, com distorção | `world/fame.json#epithets` (escrito pelo World) |
| 10 | Romance fora do §33 | registro direto; cena íntima entre adultos em beats, sem teto, nunca pulada sem o jogador pedir (decisão do autor, `content.md` §1.1); NUNCA menores ou corpo infantil | engine (`CONTENT_POLICY`); `policies/content.md` |
| 11 | Santo+ como power-up de arco | anos de treino (×1,5 sem tutor) e feito de demonstração | engine (`PROMOTION_FEAT`, `TUTOR_RANK`) |
| 12 | O mundo espera o PC | sucessões, guerras e mortes acontecem longe | engine (tick: relógios, agendados) |
| 13 | Deus Dragão toda sessão / antagonista fixo | figura solo, raríssima | `policies/gm_conduct.md` §6; `canon` |
| 14 | Bênção sem porém / maldição removível com ouro | todo dom tem custo; maldição sai com Rei+, artefato ou entidade | `rules/origins.json#traits` |
| 15 | Mundo de um lado só | as duas faces no mesmo peso | `policies/content.md` §3 |
| 16 | Mago de rank alto "castando" dezenas de minutos | escala de obra por rank; silencioso sem cast time; precedente é piso | `rules/ranks.json#work_scale` |
| 17 | CD subiu porque a cena é importante | CD social da ficha (CAR + ofício) ou da natureza do extra | engine (`check --dc vs:…`) |
| 18 | Receita tímida por medo de enriquecer | anti-miséria: praça × penetração × tíquete | `engine domain` (alerta); `rules/economy.json` |
| 19 | Casa/facção sem soberania; regra sem escopo | soberania na 1ª aparição; escopo em toda regra | engine (`FACTION_SOVEREIGNTY`, `SCOPE_REQUIRED`) |
| 20 | Mecânica de outro mundo (Voz do Mundo, painel de status, notificações) | gramática do Mundo de Seis Faces; progresso aparece na narrativa | `policies/narration.md`; camada `rpg_interpretation` adaptada |
| 21 | NPC só existe quando mencionado | mundo vivo: iniciativa a cada 2–3 turnos | engine (contador + `recap`); rotação de elenco no `recap` |
| 22 | Política com geografia vaga | mapa político em camadas desde a criação | `gm/governance.md`; engine (`POLITICAL_DISCIPLINE`) |
| 23 | Side quest maior que o arco / linguiça | hierarquia; montagem 2–4 eventos que mudam algo | `policies/gm_conduct.md` §7 |
| 24 | NPC nativo citando conceito da Terra | só o PC reencarnado sabe | engine (`EARTH_KNOWLEDGE`) |
| 25 | Narração evasiva | narração direta no máximo permitido | `policies/content.md` §2 |
| 26 | Governante microgerenciando pasta | delegação em circuito fechado + relatório | `gm/domain.md` |
| 27 | Silencioso torna o canto inútil | Canto de Amplificação | `engine cast --chant` |
| 28 | Poder herdado como sistema paralelo | XI-5: magia deste mundo com identidade estrangeira | `rules/origins.json#origins.heritage`; engine (`HERITAGE_SCHEMA`) |
| 29 | Rolar contra o que não ameaça / inimigo levanta "por drama" | resolução por escala; a decisão do duelo vale | engine (`check --vs`: sucesso automático) |
| 30 | Épico no registro de rotina | registro épico (5–8 parágrafos, testemunhas, silêncio) | `policies/narration.md` §3 |
| 31 | Nativo raciocinando como cientista / aprendendo a Herança | mundo pré-científico; irreplicável | `canon` MT-CAN-20; `rules/origins.json` |
| 32 | Ambiguidade de poder usada como nerf | interpretação generosa | `policies/gm_conduct.md` §8; `policies/narration.md` §4 (opção de menu); régua 📏 do `turn new` (`profile.combat_style`, barreira sempre ligada) |
| 33 | Diais esquecidos na troca de chat | bloco de config em todo save | engine (`campaign.json#config`; `recap` mostra ⚙️ CONFIG) |
| 34 | Continente Demônio só de chifrudos | Raça Demônio = rótulo político, mosaico humanoide | `canon` MT-CAN-18, `race_povos_demonio` |
| 35 | Monstro-spawn / mesma caçada 3x / adaptação como escalada | fauna com ecologia, variedade, adaptação só de comportamento | `rules/fauna.json`; `gm/combat.md` |
| 36 | Bestiais, anões e o mosaico sumidos | regra de elenco | `policies/narration.md` §5 |
| 37 | Nerf silencioso (rank Deus narrado como Rei; atributo 25+ como atleta) | escala de impacto e de atributos | `rules/ranks.json#impact_scale`, `rules/attributes.json` |
| 38 | Fauna fora da faixa para criar desafio ou poupar | a faixa é do LUGAR | engine (`FAUNA_BAND`) |
| 39 | Rua neutra para o governante / beleza 20+ invisível | presença pública | `gm/governance.md` |
| 40 | Governo virou planilha | governo vivo: órgãos com rosto, ritos | `gm/governance.md` |
| 41 | Magia continental narrada como numa sala | impacto pleno: geografia, testemunhas, ecos, marco | `policies/narration.md` §4 |
| 42 | Canto reduzido a "+50 %" | o canto é cena | `policies/narration.md` §4 |
| 43 | Um arco principal empurrando o jogador | 3–5 fios; jogador escolhe; consequência natural | engine (`FEW_THREADS`; relógios de fio) |
| M1 | Os diais diluem o tom | o tom é inegociável; diais mudam só poder e deslocamento | `policies/content.md` |
| M2 | Bênção substitui treino | atalho e teto; rank se conquista | engine (`PROMOTION_FEAT`: Santo+ sobe por feito; o tutor é bônus, `TUTOR_RANK`) |
| M3 | Mais de um Reencarnado | um por campanha | engine (`TOO_MANY_REINCARNATED`) |
| M4 | Deus Exterior resolve tudo / some | intervenção rara; presença vinculante | engine (`PATRON_SILENT`, `PATRON_STINGY`); `gm/patron.md` |
| M5 | Mundo escala contra o PC / proposta de build contida | Justiça Absoluta; a criação erra para cima | `gm/character_creation.md` |
| M6 | Poder militar resolve política | sucessão, nobreza e diplomacia seguem desafios reais | `gm/governance.md` |
| M7 | Contrapartida do patrono vira side quest | trava absoluta | `gm/patron.md` |
| M8 | Criação negociada sem proposta | passo a passo; toda pergunta traz a recomendação | `gm/character_creation.md`; skill `rpg-start-campaign` |
| M9 | Deus Dragão antagonista fixo | raríssimo | `canon` `char_deus_dragao` |
| M10 | Puxar o build para trás | contrato de sessão zero | `policies/gm_conduct.md` §8 |
| M11 | Mundo morto | relógio de iniciativa | engine (contador; tick) |
| M12 | Atravessar o clímax | parar antes da escolha; cena íntima e combate no patamar do PC em beats (`BEAT_SKIPPED`) | `policies/narration.md` §1, §1-A |
| M13 | Sanitizar o registro / coro moral contra matar | registro ativo; morte é parte do gênero | `policies/content.md` §2; `policies/narration.md` §5 |
| M14 | Encolher a escala | régua 24-A, para cima | engine (`POPULATION_FLOOR`) |
| M15 | Relatório em vez de cena | densidade, sem recapitular | `policies/narration.md` §2 |
| M16 | Bênção de papel | uso obrigatório | engine (`UNUSED_TRAIT`) |
| M17 | Retaliação de fora do mapa | disciplina de consequência política | engine (`POLITICAL_DISCIPLINE`) |
| M18 | Slot de bênção como teto | sem limite de slots | `rules/origins.json#traits.origin_blessings` |
| P1 | Instituição com lei fora do território (a Igreja fecha casa em Ars) | fora dali, só os meios dela | engine (🏛️ do `turn new`; `FACTION_NO_JURISDICTION`); `rules/laws.json#jurisdiction` |
| P2 | Libré ou armadura de ordem do cânone inventada | `canon get` da ordem antes de descrever | `canon` (`org_ordem_templo`: azul) |
