import json,shlex
from pathlib import Path
from engine.campaign import Campaign
from engine import turns
c=Campaign.open('dante_silbern'); base=Path('campaigns/dante_silbern/gm'); lines=[]
def p(x): lines.append(x)
def j(x): return shlex.quote(json.dumps(x,ensure_ascii=False))
for qid,title,value,brief in [
('quest_solo_carga_13','Recuperar carga de carroça caída no canal',386,'Quadro do dia13, C: retirar a carga de uma carroça caída no canal junto aos armazéns de Ars, sem perder os caixotes lacrados, e levar à conferência da guilda. Croqui do ponto fornecido. Prova: caixotes com marcas e lacres do pedido, mais relato. Recompensa386 cobres, rolada na faixa C100–500 no T000093. Prazo: fim do dia14. Nenhuma escolta contratada.'),
('quest_solo_raizes_13','Coleta de raízes medicinais fora dos muros',415,'Quadro do dia13, C: coletar raízes medicinais na margem fora dos muros de Ars, comparando cada peça com amostra e instrução ilustrada fornecidas com o pedido; entregar10raízes íntegras sem terra solta. Local marcado no croqui, fauna natural E–D. Prova: dez unidades conferidas contra a amostra e relato do local. Recompensa415 cobres, rolada na faixa C100–500 no T000093. Prazo: fim do dia14.')]:
    p('op create quests/'+qid+' '+j({'id':qid,'title':title,'type':'guild','rank':'C','giver':'npc_albrecht_guilda','status':'open','briefing':brief,'objectives':[{'id':'o1','text':title,'done':False},{'id':'o2','text':'Entregar bens pedidos e relato para conferência','done':False}],'reward':{'copper':value,'other':[],'paid':False},'deadline_day':162013,'on_ignore':'Pedido disponível a outros aventureiros','on_fail':'Sem entrega completa não recebe pagamento'}))
    for path,value2 in [('status','completed'),('accepted_by','pc_dante'),('party',['pc_dante']),('objectives[0].done',True),('objectives[1].done',True),('reward.paid',True),('resolved_by','sem_resistencia: atributos efetivos30, tarefa profissional sem oposição; ameaça máxima Avançada2+ranks abaixo de espadaImperial')]:
        p('op set quests/'+qid+' '+path+' '+j(value2))
p('op inc pc_dante money.copper 801 --reason "2contratos C solo do dia13: carga386, raízes415"')
p('op inc pc_dante money.copper -19 --reason "Dia13 almoço e jantar a8, dormitório noite13 a3; economy.items"')
p('op inc pc_dante guild.completed.C 2'); p('op inc pc_dante guild.consecutive 2')
p('set time.advance_minutes 1380'); p('set time.rest full_sleep')
p('set skip_requested "Trabalho solo por até2dias, interrompido por algo relevante; chegada da resposta do barão encerra após42h"')
p('npc npc_albrecht_guilda "Registra os dois cartões do dia13 para Dante sozinho, confere a carga e as raízes contra marcas e amostra e paga386+415. Na manhã14 recebe a resposta de Walter destinada à transmissão pela guilda, deixa o texto inteiro à vista de Dante, Gerard e Pernida e aguarda a decisão de Dante; não aceita o encontro por ele." --uses K0542 --checked --agent-state '+j({'mood':'satisfeito com quatro serviços concluídos e atento à resposta do barão','intentions':['Transmitir a Dante qualquer resposta que decidir enviar ao Barão Walter'],'next_initiative':{'day':162016}}))
p('event quest "No dia13 Dante aceita sozinho dois cartões C: carga do canal386 e raízes medicinais415. Ergue e retira os caixotes da carroça caída sem romper lacres, e coleta10raízes comparando com amostra e instrução fornecida. Entrega os bens e relatos, Albrecht confere e paga801. Sem oposição real, ferimentos, magia adicional ou venda de saque." --actors pc_dante,npc_albrecht_guilda --witnesses npc_aden --importance 4')
p('event rest "Dante paga almoço e jantar do dia13 a8 cada e dormitório da noite13 a3, total19; dorme sono completo e está na guilda às6 do dia14, sem ferimentos e com mana cheia. Nenhuma refeição do dia14 foi comprada ainda." --actors pc_dante --witnesses npc_aden --importance 2')
letter='Aos Quincy, por intermédio da Guilda de Aventureiros de Ars. Desejo tratar de proteção e reconhecimento nas estradas de minhas terras. Qualquer serviço será acertado separadamente, com escopo e pagamento registrados pela guilda; esta conversa não exige juramento nem vínculo com minha casa. Proponho recebê-los em minha residência na baronia no dia16 da primavera, após o meio-dia. Se a ocasião não servir, indiquem outra por esta filial. Não há compromisso até que respondam. Barão Walter.'
p('op append pc_dante inventory.carried '+j({'id':'carta_resposta_walter_14','name':'Resposta de Walter: objetivos e convite para dia16 após meio-dia','qty':1,'weight_kg':0,'value_copper':0,'text':letter}))
p('event social '+j('Na manhã14 chega à guilda a resposta de Walter, encerrando o skip autorizado antes de48h. Albrecht transmite o texto completo aos Quincy e deixa a carta com Dante: '+letter+' Nenhuma aceitação, viagem ou serviço contratado.')+' --actors npc_albrecht_guilda,pc_dante --witnesses npc_gerard,npc_pernida,npc_aden --importance 4 --fulfills SCH0001')
p('npc npc_gerard "Ao chegar a resposta ao rei, deixa o pátio e se põe junto dele para ouvir. Aguarda a escolha de Dante, sem aceitar convite em nome do rei ou tratar os trabalhos solo como ganhos do grupo." --uses K0538,K0546 --checked --agent-state '+j({'mood':'atento ao convite de Walter','trajectory':'Interrompe a observação dos combatentes para estar ao lado do rei quando a correspondência chega'}))
p('npc npc_pernida "Ao chegar a resposta, aproxima-se de Dante para ouvir o objetivo do barão. Considera que a estrada tem lugares novos para conhecer, mas espera a decisão do rei sem marcar compromisso." --uses K0539,K0547 --checked --agent-state '+j({'mood':'curioso pelas estradas e locais da baronia','trajectory':'Depois de observar conservação de material, acompanha a oportunidade de conhecer outros lugares se o rei decidir ir'}))
p('op set agent_state/npc_helga_guilda intentions '+j(['Conferir arquivo de comprovantes da filial e organizar pagamentos encerrados']))
p('npc npc_helga_guilda "Por rotina de recepcionista, organiza e arquiva os comprovantes dos serviços solo de Dante ao longo do dia13, deixando os números disponíveis a Albrecht e aos Quincy quando pedirem conferência; não paga de novo nem reabre a compra do lote." --uses K0360 --initiative --motive i1 --checked --agent-state '+j({'mood':'concentrada no arquivo','next_initiative':{'day':162016},'trajectory':'Mantém os pagamentos da filial rastreáveis, distinguindo o lote coletivo dos serviços solo'}))
p('event social "Na retaguarda do balcão durante os trabalhos do dia13, Helga organiza os comprovantes dos pagamentos solo e os deixa no arquivo da filial para consulta. Albrecht conhece a localização, sem novo pagamento." --actors npc_helga_guilda --witnesses npc_albrecht_guilda --offscreen --importance 2')
p('op set agent_state/npc_mira_candeeiro goals[0].status done')
p('op append agent_state/npc_mira_candeeiro goals '+j({'id':'G2','text':'Procurar próximo trabalho de acompanhamento de carga após a entrega concluída em Ars','priority':2,'status':'active'}))
p('npc npc_mira_candeeiro "Reconhece que a conversa desejada terminou no encontro anterior e fecha esse objetivo. No dia13 prepara um recado de disponibilidade para novo acompanhamento de carga e o deixa no Candeeiro, sem obter contrato ainda. O recado pode chegar aos Quincy por Lina numa visita futura, sem chamá-los agora." --uses K0376 --initiative --motive G2 --checked --agent-state '+j({'mood':'à procura do próximo trabalho','intentions':['Procurar quem precisa de acompanhamento de carga em Ars'],'trajectory':'Concluída a entrega e a conversa, procura o próximo frete pela rede de viajantes do Candeeiro','next_initiative':{'day':162016},'recado':'Disponível para acompanhar outra carga; sem contrato firmado'}))
p('event social "No dia13 Mira deixa no Candeeiro um recado de disponibilidade para acompanhar outra carga. Lina vê o recado, que poderá mostrar aos Quincy se vierem perguntar; não há novo contrato nem recado dirigido a Dante." --actors npc_mira_candeeiro --witnesses npc_lina_candeeiro --offscreen --importance 2')
p('set scene.situation '+j('Guilda de Ars, dia14às6. Skip solo interrompido após42h pela resposta de Walter. Quatro contratos C concluídos: esgoto473, lobo263, carga386, raízes415, bruto1537; despesas46; líquido1491, saldo11915. PV300, mana4000. Gerard e Pernida não participaram nem receberam parte. Carta com Dante propõe conversa na residência da baronia dia16 após meio-dia sobre proteção e reconhecimento, contratos separados via guilda, sem juramento ou vínculo; nada aceito. Albrecht, Gerard, Pernida e Aden presentes.'))
p('set resolution '+j('Segunda etapa de23h encerra o skip total de42h, dentro do máximo2dias. Dois serviços solo locais no dia13 e repouso; chegada agendada SCH0001 é a interrupção relevante. Texto integral da proposta entregue e conhecido pelas testemunhas, sem decisão de Dante. Não abre novo contrato antes da resposta do jogador.'))
p('set mentions npc_aden')
p('menu "Aceitar a conversa na baronia no dia16, sem aceitar serviços por antecipação." "Pedir a Walter descrição dos serviços e valores antes de marcar a visita." "Propor que Walter venha conversar com os Quincy na guilda de Ars." "Ouvir Gerard e Pernida antes de responder ao convite." "Guardar a carta e consultar os próximos contratos disponíveis."')
narr='''📍 Guilda de Aventureiros de Ars · 🕰️ Dia14 da primavera de K450, manhã

Albrecht separa os cartões das escoltas e deixa diante de Dante os dois que permitem partir e voltar sozinho: o esgoto e o lobo da estrada norte.

— Estes serviços, farei sozinho.

Gerard inclina a cabeça.

— Como ordenar, meu rei.

Pernida afasta o embrulho branco para que o mapa caiba na mesa. Albrecht registra apenas o nome de Dante em cada aceite.

O trabalho começa naquela tarde. Na galeria, o brilho da espada de reishi corre pela água escura; os roedores monstruosos caem sem que a lâmina abra um corte na alvenaria. Para a estrada, a sombra de Dante se alonga sob suas botas.

— À sombra que me acompanha, uno a sombra que me espera. Abre o caminho.

Schatten o leva ao trecho indicado no cartão. O lobo não consegue alcançar o casaco branco. Com a prova recolhida, o mesmo canto abre o caminho de volta à guilda.

🎲 Cartões C do dia12, faixa100–500: esgoto1d401+99=374+99=473; lobo1d401+99=164+99=263 cobres.
⚙️ Espada Imperial: esses serviços estão2+ranks abaixo. Sem teste de combate. Dois Schatten: −100mana, recuperados no sono completo.

No dia13, Dante troca a caça por outros dois serviços. No canal junto aos armazéns, a carga que precisaria de vários braços sai da carroça com os caixotes lacrados. Na margem fora dos muros, a coleta segue a amostra e as instruções do cartão; as dez raízes voltam inteiras para conferência. Albrecht só abre a bolsa de pagamento depois de comparar cada entrega com o pedido.

🎲 Cartões C do dia13, mesma faixa: carga1d401+99=287+99=386; raízes1d401+99=316+99=415 cobres.

Entre uma saída e outra, Gerard observa os combatentes do pátio; Pernida acompanha a secagem que Otto mostrou. Os dois permanecem disponíveis ao rei. Nenhum deles participa desses quatro contratos ou toma parte nos pagamentos.

Na pausa da primeira noite, Aden se senta junto ao leito, olhos fechados e manga esquerda vazia. Vira a mão direita; um calor breve alcança as mãos do filho e se desfaz sem palavra. Depois vêm o sono e outra manhã de trabalho.

⚙️42horas de skip ·4contratos C solo ·ganho1.537cobres ·despesas46(duas noites e cinco refeições) ·lucro1.491.
💰10.424 →11.915cobres ·PV300/300 ·mana4.000/4.000.

🔮 Correspondência, fora da percepção de Dante durante o trajeto: a carta chega a Walter no dia13? Provável70%, d100=9 →SIM(excepcional). Recebida na primeira entrega; a resposta segue por portador montado.

Na manhã do dia14, Albrecht segura uma folha ao lado do registro antes de Dante pegar outro cartão.

— Silbern. Chegou a resposta.

Gerard deixa o que fazia e se aproxima do rei. Pernida vem pelo outro lado da mesa. Albrecht dispõe o texto inteiro à vista dos três e deixa a carta com Dante.

> Aos Quincy, por intermédio da Guilda de Aventureiros de Ars.
>
> Desejo tratar de proteção e reconhecimento nas estradas de minhas terras. Qualquer serviço será acertado separadamente, com escopo e pagamento registrados pela guilda; esta conversa não exige juramento nem vínculo com minha casa.
>
> Proponho recebê-los em minha residência na baronia no dia16 da primavera, após o meio-dia. Se a ocasião não servir, indiquem outra por esta filial. Não há compromisso até que respondam.
>
> Barão Walter.

Albrecht mantém a pena fora do tinteiro, sem escrever aceitação. Gerard termina de ouvir com o queixo erguido; Pernida olha do nome do barão para Dante. Os próximos cartões permanecem sobre a madeira, ao lado da carta.

1. Aceitar a conversa na baronia no dia16, sem aceitar serviços por antecipação.
2. Pedir a Walter descrição dos serviços e valores antes de marcar a visita.
3. Propor que Walter venha conversar com os Quincy na guilda de Ars.
4. Ouvir Gerard e Pernida antes de responder ao convite.
5. Guardar a carta e consultar os próximos contratos disponíveis.
6. Outra ação (descreva)
'''
(base/'T000093_narrative.md').write_text(narr,encoding='utf-8'); p('set narrative --from campaigns/dante_silbern/gm/T000093_narrative.md')
print(turns.add_pieces(c,lines))

