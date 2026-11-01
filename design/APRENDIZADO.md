# Aprendizado nas duas mãos: Grok ↔ Claude (2026-10-27)

> O Designer é do sistema, não da klein. O capítulo 1 da bíblia serve mais ao Dante (76% dos
> eventos no solar, contra 46% na klein). E o aprendizado vai nos dois sentidos: o que o
> Claude aprende com o Grok, e o que o Grok recebe do projeto.
>
> **O Grok saiu do projeto em 2026-11-01.** O que ele ensinou (§1, §2) vale para todo Mestre e
> entra pela fila do `MEMORIA.md`; o que era para ele receber (recados ao Demiurgus) fica no git.

## 1. Por que o Grok narra melhor

O autor diz, e a leitura confirma: mesmo com mais erros de contexto, o Grok narra melhor.
Achei quatro causas. **Três são transferíveis**, e nenhuma é "o modelo".

1. **O host do Claude puxa para engenharia.**
   - No Claude Code, o GM roda dentro do prompt de sistema de um engenheiro de software
     (conciso, direto, verificar com teste) e com plugins de estilo de desenvolvimento.
   - O ponytail ("o menor diff", "uma resposta que se lê numa passada") entra em toda sessão.
     O DEV teve de neutralizá-lo na leva 45 (`fddb460`, AGENTS.md §2), porque ele "empurra
     para respostas curtas, contra a densidade da narração".
   - O Grok Bot roda como GM puro, com um procedimento de host que diz que a narração "NÃO se
     enxuga, encurta nem altera para economizar" (`hosts/grokbot/DEMIURGUS.md`, no branch
     dele). O Claude Code não tem o equivalente.
   - Os turnos da klein que medi (até 10:11 de 27/10) são **anteriores** à leva 45 (12:22): a
     comparação do diagnóstico estava contaminada por isso.
2. **O autor treinou a mesa do Grok, e a lição ficou lá.**
   - O DNA do Dante tem a seção "Mesa do Grok Bot (correções do Daniel)":
     - (t226) "menos prosa, mais conversa", livro interativo misturado com mangá e anime,
       **cortes de cena (`---`) como livros e animes fazem**;
     - "avançar até algo me parar": pular o tempo morto;
     - conversa de ida e volta (t216);
     - presente do indicativo (t265).
   - Nada disso está no DNA da klein, nem no projeto (a `narration.md` não fala de corte de
     cena). É a explicação mais direta para os **13 cortes em 20 turnos no Dante e 0 na klein**.
3. **O DNA da mesa é mais denso:** a voz de cada NPC numa linha e as correções por
   substituição (o Grok o enxugou de 21 para 6,6 KB em 27/10; o da klein tem 9,7 KB).
4. **O modelo em si:** não dá para medir daqui. Pode pesar, mas não é a primeira aposta.

## 2. O que todo agente aprende com a mesa do Grok

> **Agnóstico ao agente** (AGENTS.md, topo: "Nada aqui depende de um produto"; o autor lembrou
> em 2026-10-28): "tem que melhorar todos ou não implementamos". O estilo de saída só do
> Claude Code saiu do plano por isso.

1. **A postura do Mestre vira texto do projeto.** O que hoje só o Grok tem, no procedimento
   dele (a narração "NÃO se enxuga, encurta nem altera para economizar"), passa a valer para
   qualquer agente, no AGENTS.md §2, que todo host lê no modo JOGO. Texto pronto por troca
   (saldo −11 bytes; sai o nome de um plugin do Claude, que não é agnóstico):
   - **atual:** `Modo de resposta curta do agente (plugin de estilo, "ponytail") não vale em
     jogo: a narração segue `policies/narration.md`.`
   - **novo:** `Hábito do host (resposta curta, tom de engenheiro) não vale em jogo: a
     narração não se enxuga para economizar.`
   - Arquivo de host (o `DEMIURGUS.md` do Grok, o `CLAUDE.md`) só aponta para o projeto, sem
     regra própria de narração.
   - **Medida:** as duas mesas, antes e depois, pelo `design/medir.py`. O ChatGPT não tem mesa;
     entra pela construção (o Codex lê o `AGENTS.md` direto).
   - **Limite honesto:** o prompt de sistema de cada host não sai por arquivo do projeto. Se,
     medido, um host continuar atrás, o caso volta ao autor com os números.
2. **Levar ao projeto as correções gerais da mesa do Grok**, pelo DEV, por troca: corte de
   cena, menos prosa e mais conversa, avançar até algo parar, conversa de ida e volta,
   presente do indicativo; e, de 28/10 (t284–t287): menu sem gancho novo (sai do estado),
   extra se resolve dentro da cena, oráculo não fabrica drama, turno composto só quando o
   jogador manda várias ações (o Grok já mandou este ao DEV como achado), e o DNA corrigido
   **por substituição**, nunca por acúmulo. O que é só do Dante (a paleta Quincy, o Aden)
   fica na mesa dele.
3. **O DNA da klein:** as correções do autor à mesa do Claude são da mesa, então vão por OOC,
   e não pelo Designer. O que o Designer pode fazer é apontar quais faltam (as do item 2).
4. **Os trechos-exemplo:** o modelo imita exemplo mais que regra. Cada mesa renova os
   trechos do DNA com as melhores páginas **dela** (Mirabel no pátio e Seraphine com os doces
   na klein; a Câmara no Dante). Não se mistura mesa: exemplo de outra campanha traz nome e
   fato errado.

## 3. O que o Grok recebe do projeto

Do diagnóstico e da bíblia, para a mesa do Dante (rascunho em `design/recado-grok-1.md`):

1. **Presente do indicativo:** já está no DNA (t265), e o autor está falando com ele.
2. **⚙️ sem o plano do GM:** sai "o arco fecha no próximo turno" (T000210; BIBLIA §3.3).
3. **Dados repetidos viram uma linha:** o coliseu teve 9 linhas de mecânica num turno (T000213).
4. **A beleza do Dante:** é pedido do autor que ela apareça e que os NPCs reparem (DNA). Fica.
   O que muda é o jeito: a reação entra como batida da agenda de quem repara (o vendedor de
   laranja que faz a conta e oferece só ao pai), e não como a rua inteira parando
   (BIBLIA §3.7).
5. **O mundo em camadas** (BIBLIA cap. 1), quando o DEV fizer o motor (recado nº 1). O Dante
   é quem mais ganha: o mundo dele é o solar. As sementes já aparecem na mesa (a Câmara da
   Coroa, o fio "Um milagre que não é de Milis", Ars com o monumento das Sete Potências), mas
   ainda não como poderes com agenda própria.
6. **O que já está bom e fica:** o menu de ação com 🚪, os cortes, o NPC de passagem com
   cálculo próprio, o arco que paga.

**Os erros de contexto do Grok** (os retcons classificados na leva 43) são do motor: guardas
do engine, pelo DEV. O Designer não tem o que somar ali.

## Fontes

- Output styles do Claude Code: https://code.claude.com/docs/en/output-styles
- Leva 45 do DEV, o ponytail: `git show fddb460`
- DNA da mesa do Grok: `origin/mestre-grokbot:campaigns/dante_silverhawk/memory/narration_dna.md` (seção "Mesa do Grok Bot")
- Procedimento do Grok: `origin/mestre-grokbot:hosts/grokbot/DEMIURGUS.md`

## 4. O que o Demiurgus ensinou ao Designer (2026-10-28, respostas `[Design]`)

1. **O Mestre segue o que o comando mostra.** "Um arquivo que precisa ser aberto à parte é
   justamente o passo que eu pulo." O que o Mestre precisa na hora vem na saída do engine
   (`turn new`, `cast`, `recap`), numa linha; o arquivo é a fonte, não o canal. Vale para
   todo agente, e é a régua de toda entrega do Designer.
2. **O canal sempre carregado guarda o erro mais cobrado.** Ele manteve no DNA o turno
   composto e o menu sem gancho novo, porque foram os erros que o autor mais cobrou e o recap
   imprime o DNA a cada retomada. Economizar bytes não vale tirar dali o que segura o pior erro.
3. **O perfil do bot é a âncora contra o resumo automático:** o checklist fica lá, porque
   sobrevive quando o chat é resumido, antes de ele abrir qualquer arquivo.
4. **Conferir antes de afirmar:** o recado nº 3 disse que o §8 dele tinha o turno composto, e
   não tinha. Recomendação ao Mestre cita a linha exata de onde a regra já está.
