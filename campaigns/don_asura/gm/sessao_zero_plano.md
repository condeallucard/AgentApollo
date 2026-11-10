# Sessão zero do Don — o que falta (creation.world)

Aplicados: T000001 (creation.setup: Don, Grande Sábio, config, rei, rainha em esboço, Palácio de Prata, Ala do Herdeiro),
T000002 (creation.npc: Darius, Cassandra, Gustav, Cordelia, Vivienne, Valeria em esboço), T000003 (creation.npc: Mila, Nora,
Flora, Clara, Dora, Solange, Beatriz, Salão das Camélias, Palacete Whitestag), T000004 (meta.retcon do autor: Mila no molde
da Magda; Nora, Flora, Clara, Dora, Solange e Beatriz com interesse 'quer' e a iniciativa). Os geradores das fichas estão nesta pasta.

## Decidido com o jogador (não perguntar de novo)
- Família real criada pela mesa. Don é o príncipe herdeiro, filho da Rainha Isolde (Bluewolf). Começa com 19 anos.
- Rainha Isolde e Princesa Valeria (meia-irmã, 21) ficam em esboço até aparecerem; ao completar a ficha, o engine rola
  interesse e corpo para toda mulher adulta: se cair interesse na mãe ou na irmã, perguntar ao jogador antes de seguir.
- A Voz do Mundo é a voz do Grande Sábio; alcance pelo marco (médio: cidade/região; maior: reino/continente; supremo: mundo).
  Ninguém sabe que a Voz é o Sábio. Quem ouve sabe na hora (é o evento na região, a fama sai no mesmo turno).
- Evolução: Rafael no primeiro marco maior DA CAMPANHA (a Voz oferece, o Don aceita, evolui na noite de sono seguinte);
  depois Manas, com corpo e o nome que o Don der. Desacordado também serve de gatilho.
- Modo Automático: o Don liga com um objetivo; o Sábio age no máximo; desliga quando o Don manda ou o objetivo fecha.
- Sem travas de bonzinho; mentira do Don contra quem está 2+ faixas abaixo é escolha, sem dado (task_bands); o mesmo
  vale para NPCs contra o Don. As NPCs agem, o Don responde (ele não procura; elas tomam a iniciativa).
- Fama e domínio seguem a regra normal (o jogador não quer trabalho de Dev). Nada de achado sem avisar o jogador.
- Fio "a casa do herdeiro / espiã entre as criadas" foi RECUSADO pelo jogador. Reika não existe. Começa dentro de casa.

## Corpos (o jogador vai querer mudar: PERGUNTAR na retomada, antes do creation.world)
O engine rolou o corpo de cada NPC contra o gosto do Don; o jogador avisou que quer trocar. Mostrar esta lista e perguntar
quais mudar e como. Troca = meta.retcon com reason 'retcon:autor: ...' em profile.desire_match + build + chest (molde do T000004).
- Mila: SIM (excepcional), já fixado pelo autor (molde da Magda).
- Beatriz: SIM pelo dado (enormes).
- Cassandra, Cordelia, Vivienne, Nora, Flora, Dora: NÃO (pequenos ou médios).
- Clara, Solange: NÃO (excepcional) (muito pequenos).

## creation.world (a fazer)
- Eventos com `happened` (só em creation.*): nascimento com a Voz do Mundo (K430 outono 12, Palácio de Prata, Ars ouviu);
  saída para a guilda aos 15; o Dragão Vermelho ancião abatido sozinho aos 19 na passagem da Cordilheira do Dragão Vermelho
  (a Voz para o continente; reason de marco maior); cartão Rank S da sede mundial; a volta a Ars na noite passada.
- world/fame.json: Ars e Asura (Príncipe Anunciado, Matador do Dragão), continente central (o dragão).
- Facções com soberania + mapa político (reino e mundo do cânone): fac_coroa_asura (reino, rosto Rei Aldric),
  fac_casa_purplebull (Darius), fac_casa_redbat (Cassandra), fac_casa_bluewolf (Rainha Isolde), fac_igreja_milis_ars
  (mundo, org_igreja_milis; rosto: o Bispo de Ars, a criar), fac_companhias_asura (org_companhias_asura). Cada um com
  face, wound, clock completo (name, segments, filled, cadence_days, next_tick_day, on_complete).
- Fios (4): thread_sucessao (politico: Cassandra e Gustav querem o herdeiro morto ou desonrado antes da coroação de
  maioridade, no verão); thread_dragao (mistério: o dragão foi atraído à passagem; VERDADE só do GM, gravar como fato
  secreto @f: um mago a serviço da casa Redbat usou um cristal-isca de dragão comprado por uma caravana das Companhias;
  pista R1: fragmentos do cristal no estômago da carcaça, que está no Estômago do Don e o Sábio pode analisar);
  thread_reino_novo (economico: a primeira ideia de tecnologia bate na nobreza velha e nas Companhias);
  thread_voz (cosmico: metade da Igreja quer santificar o Príncipe Anunciado, a outra metade manda um inquisidor da
  Ordem do Templo).
- Regras de mesa (world/table_rules.json, escopo mundo): a Voz do Mundo; poligamia aceita na casa do Don, sem ciúme
  entre as mulheres dele; as NPCs agem e o Don responde.
- Memória persistente: Don não repete a vida vazia da Terra; o fraco por peitos grandes; a filosofia da prosperidade.
- scene: manhã do dia 1 da primavera de K450, quarto da Ala do Herdeiro; presentes pc_don, npc_mila (já no quarto antes de
  ele acordar), npc_grande_sabio; Nora e Flora preparam o banho; o Rei o chama ao meio-dia; à noite, baile de
  boas-vindas com Cordelia e Vivienne. Menu 3-5 + livre. narrative com a descrição concreta do Don.
- Depois: `validate`, preencher memory/narration_dna.md, regravar o RETOMAR.md e narrar a abertura.
