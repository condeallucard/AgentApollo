import json,shlex
from pathlib import Path
from engine.campaign import Campaign
from engine import turns
c=Campaign.open('dante_silbern')
base=Path('campaigns/dante_silbern/gm')
lines=[]
def piece(s): lines.append(s)
def op_create(target,data): piece('op create '+target+' '+shlex.quote(json.dumps(data,ensure_ascii=False)))
for qid,title,value,brief in [
('quest_solo_esgoto_12','Limpeza de infestação na galeria de esgoto',473,'Contrato C anunciado no quadro do dia12: eliminar a infestação de roedores monstruosos menores na galeria de esgoto indicada no croqui, sem danificar a alvenaria; fauna E–D, alimentada por detritos. Prova: caudas identificáveis e relato da galeria limpa. Pagamento 473 cobres, D000046/rolagem do T000092 na faixa C 100–500. Entregar até fim do dia13.'),
('quest_solo_lobo_12','Abate do lobo da estrada norte',263,'Contrato C anunciado no quadro do dia12: abater o lobo D que ronda o trecho indicado no mapa da estrada norte e ataca animais de carga. Prova: cabeça e relato do local. Pagamento 263 cobres, rolagem do T000092 na faixa C 100–500. Entregar até fim do dia13.')]:
    q={'id':qid,'title':title,'type':'guild','rank':'C','giver':'npc_albrecht_guilda','status':'open','briefing':brief,'objectives':[{'id':'o1','text':brief.split('Prova:')[0],'done':False},{'id':'o2','text':'Entregar prova e relato à guilda','done':False}],'reward':{'copper':value,'paid':False,'other':[]},'deadline_day':162012,'on_ignore':'Disponível a outros aventureiros','on_fail':'Sem prova e conclusão não há pagamento'}
    op_create('quests/'+qid,q)
    piece('op set quests/'+qid+' status completed')
    piece('op set quests/'+qid+' accepted_by pc_dante')
    piece('op set quests/'+qid+' party '+shlex.quote('["pc_dante"]'))
    piece('op set quests/'+qid+' objectives[0].done true')
    piece('op set quests/'+qid+' objectives[1].done true')
    piece('op set quests/'+qid+' reward.paid true')
    piece('op set quests/'+qid+' resolved_by "escala: espada Imperial contra ameaça máxima Avançada, diferença 2+; sem dado"')
piece('op inc pc_dante money.copper 736 --reason "2 contratos C solo: esgoto473 e lobo263, provas entregues"')
piece('op inc pc_dante money.copper -27 --reason "3 refeições a8 e uma noite de dormitório a3, economy.items"')
piece('op inc pc_dante guild.completed.C 2')
piece('op inc pc_dante guild.consecutive 2')
piece('op set pc_dante stats.mana.current 4000 --reason "Sono completo após dois Schatten, custo total100 já registrado pelos casts"')
piece('set time.advance_minutes 1140')
piece('set time.rest full_sleep')
piece('set skip_requested "Dante faz missões disponíveis sozinho, em skip até algo relevante ou no máximo2dias"')
piece('set menu null')
piece('set scene.situation "Manhã do dia13, guilda: Dante concluiu sozinho os contratos C de esgoto e lobo, recebeu736, gastou27 em3refeições e uma noite, dormiu e recuperou100mana. Companheiros não participaram nem receberam parte. Resposta do barão está em trânsito e chega dia14às6, ainda desconhecido para Dante."')
piece('know npc_barao_walter "Na primeira entrega do dia13 recebe a carta de Dante, que pede objetivos, natureza dos serviços, local e ocasião antes de aceitar uma conversa; não houve aceitação de encontro nem vínculo de serviço." --source told --via pc_dante --about pc_dante --label resposta_dante')
piece('npc npc_barao_walter "Após receber a carta no início do dia13, esclarece por escrito que deseja tratar de proteção e reconhecimento das estradas de suas terras, por contratos separados acertados com a guilda. Convida os três para a residência na baronia no dia16 após meio-dia, admite outra data e não exige juramento nem vínculo. Manda a resposta por portador montado, com entrega na guilda no dia14às6." --uses K0392,@resposta_dante --checked --agent-state '+shlex.quote(json.dumps({'mood':'interessado em negociar serviços com os Quincy','next_initiative':{'day':162016},'intentions':['Aguardar a aceitação ou contraproposta dos Quincy ao encontro proposto para dia16']},ensure_ascii=False)))
piece('npc npc_albrecht_guilda "Explica e registra os cartões de esgoto e lobo para Dante sozinho; confere provas e relatórios, paga736 cobres e mantém a correspondência dos Quincy guardada. Não recebe ainda a resposta do barão." --uses K0531 --checked --agent-state '+shlex.quote(json.dumps({'mood':'satisfeito com os dois serviços concluídos','trajectory':'Mantém Dante trabalhando com cartões locais e acompanha seus pagamentos solo enquanto guarda a correspondência'},ensure_ascii=False)))
piece('npc npc_gerard "Aceita que o rei faça os serviços sozinho, sem segui-lo nem reclamar parte de ganhos que não ajudou a obter; aproveita o intervalo para observar treino no pátio, ainda sem candidato Avançado identificado. Volta à guilda para estar disponível a Dante." --uses K0506,K0390 --checked --agent-state '+shlex.quote(json.dumps({'mood':'orgulhoso do rei, pouco interessado em roedores e lobos','trajectory':'Aguarda o chamado do rei e usa o intervalo para observar combatentes, sem entrar nas missões solo','next_initiative':{'day':162015}},ensure_ascii=False)))
piece('npc npc_pernida "Aceita ficar fora das missões solo; passa parte da tarde observando a secagem com Otto e volta à guilda com o traje preservado. Não vende material nem ganha graduação. Continua disponível ao rei." --uses K0534,K0391 --checked --agent-state '+shlex.quote(json.dumps({'mood':'ocupado em aprender a conservação das placas','trajectory':'Observa o mesmo material em momentos diferentes da secagem e compara o que Otto mostrou, sem adquirir graduação','next_initiative':{'day':162015}},ensure_ascii=False)))
piece('event social "Dante comunica que fará sozinho os serviços disponíveis para ganhar dinheiro. Gerard e Pernida aceitam a decisão do rei; não acompanham nem cobram parte. Albrecht entrega os cartões completos e registra o aceite solo." --actors pc_dante,npc_albrecht_guilda,npc_gerard,npc_pernida --witnesses npc_aden --importance 3')
piece('event quest "Na tarde do dia12 Dante sozinho elimina roedores monstruosos E–D na galeria de esgoto sem destruir a estrutura e abate o lobo D da estrada norte. A espada de reishi nasce em sua mão; por escala Imperial ambos os serviços são narrativos. Usa Schatten de ida e volta para a estrada, entrega provas e relatórios, recebe473+263=736. Nenhum dano ou saque vendido à parte." --actors pc_dante,npc_albrecht_guilda --witnesses npc_aden --importance 4')
piece('event rest "Dante paga3refeições de8 e uma noite de dormitório de3, total27, durante o salto até manhã13. Dorme sono completo, recupera os100mana dos dois Schatten e permanece sem ferimentos." --actors pc_dante --witnesses npc_aden --importance 2')
piece('event social "Gerard observa treino no pátio enquanto Pernida volta a observar a secagem com o curtidor; retornam à guilda no intervalo, sem participar das missões ou receber pagamentos de Dante." --actors npc_gerard,npc_pernida --witnesses pc_dante --importance 2')
piece('event social "Na primeira entrega do dia13 Walter recebe a resposta de Dante e manda esclarecimento por escrito: deseja proteção e reconhecimento das estradas de suas terras, por contratos separados via guilda, sem exigir juramento ou vínculo; propõe receber os três na residência da baronia no dia16 após meio-dia, admitindo outra data. Resposta segue por portador montado à guilda, entrega dia14às6. O recebimento matinal e despacho célere concretizam o SIM excepcional do oráculo; nada disso é conhecimento de Dante ainda." --actors npc_barao_walter --offscreen --importance 3')
piece('schedule 162013 "Entrega na guilda da resposta escrita do Barão Walter aos Quincy: objetivos, condições da conversa e convite para dia16 após meio-dia; sem compromisso aceito por Dante" --at manhã --type social --location loc_guilda_ars --actors npc_albrecht_guilda --importance 4')
piece('event social "Durante a pausa de Dante na noite12, Aden sentado junto ao leito e de olhos fechados vira a mão direita; oferece calor breve e passageiro nas mãos do filho sem palavra, custo ou bônus. Manga esquerda vazia no colo." --actors npc_aden --witnesses pc_dante --importance 2 --extra '+shlex.quote(json.dumps({'blessing':{'size':'pequena','what':'calor passageiro nas mãos do filho, conforto sem bônus numérico ou custo'}},ensure_ascii=False)))
piece('npc npc_aden "Oferece conforto passageiro sem pedido na pausa do filho, preservando a escolha dele de trabalhar sozinho e sem intervir nos pagamentos nem no correio." --uses K0529 --checked --agent-state '+shlex.quote(json.dumps({'mood':'sereno, acompanha o trabalho e repouso do filho','trajectory':'Acompanha a escolha de Dante de trabalhar por si e oferece conforto de pai nas pausas'},ensure_ascii=False)))
piece('set resolution "Primeira etapa do skip autorizado: dois cartões C já existentes, cumpridos solo por escala; ganho736, custos27 e sono completo. Avança19h até manhã13. Carta entregue ao barão na primeira entrega de13 pelo SIM excepcional; resposta enviada, chegada agendada para14às6. Nenhuma decisão pendente do PC até aqui; o salto continua em outro turno."')
narr='''📍 Guilda de Aventureiros de Ars · 🕰️ Dia 13 da primavera de K450, manhã

— Estes serviços, farei sozinho — diz Dante.

Gerard inclina a cabeça.

— Como ordenar, meu rei.

Pernida recolhe o embrulho do colo, deixando livre o espaço para Albrecht abrir os dois cartões. O mestre da filial entrega o croqui da galeria de esgoto e o mapa do trecho norte: infestação de roedores menores, depois o lobo que ronda os animais de carga. Provas e relatos devem voltar àquele balcão.

🎲 Pagamento do esgoto, faixa C 100–500: 1d401+99 = 374+99 = 473 cobres.
🎲 Pagamento do lobo, mesma faixa: 1d401+99 = 164+99 = 263 cobres.
⚙️ Espada Imperial contra tarefas de patamar máximo Avançado: diferença de 2+ ranks; resolução narrativa, sem teste de combate.

Na galeria, o brilho da espada de reishi alcança a água antes de iluminar os roedores. O espaço estreito limita o arco da lâmina, não a mão que a conduz. Dante termina o trabalho sem abrir um corte na alvenaria. As provas seguem com o relato de onde ficava a infestação.

Para a estrada, a própria sombra se alonga sob suas botas.

— À sombra que me acompanha, uno a sombra que me espera. Abre o caminho.

O chão escuro o recebe e o devolve no trecho indicado no mapa. O lobo cai antes que o salto alcance o casaco branco. Com a prova recolhida, o mesmo canto abre o caminho de volta. A luz da guilda encontra Dante já do outro lado.

⚙️ Dois usos de Schatten: −100 mana; Coleta de Mana Pura reduz cada custo de100 para50. Pagamentos solo: +736 cobres.

Albrecht confere as provas, compara cada relato com o cartão e conta o dinheiro de Dante separado dos registros do grupo. Gerard não estende a mão para esse pagamento. Na tarde que sobra, observa o treino do pátio; Pernida volta a acompanhar a secagem das placas e regressa com as mãos limpas e o traje guardado.

A noite passa no dormitório. Aden se senta junto ao leito, olhos fechados e manga esquerda vazia. Vira a mão direita; um calor breve alcança as mãos do filho e se desfaz sem palavra.

⚙️ Três refeições e uma noite: −27 cobres. Saldo11.133. Sono completo: PV300/300, mana4.000/4.000.

🔮 Fora da percepção de Dante — a carta chega ao barão durante o dia13? Provável70%, d100=9 → SIM (excepcional).
⚙️ Recebida na primeira entrega; Walter manda resposta por portador montado. O trajeto de volta ainda está em curso e não é conhecimento de Dante.

Na manhã do dia13, os primeiros papéis novos começam a ocupar o quadro. Albrecht ainda não tem carta para entregar. Dante continua o período de trabalho autorizado.
'''
# 10424 +736 -27 =11133
(base/'T000092_narrative.md').write_text(narr,encoding='utf-8')
piece('set narrative --from campaigns/dante_silbern/gm/T000092_narrative.md')
print(turns.add_pieces(c,lines))


