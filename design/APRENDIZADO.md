# Aprendizado entre as mesas: dante e klein (2026-10-27, revisto em 2026-11-01)

> O Designer é do sistema, não de uma mesa. O que uma mesa ensina vale para todo Mestre e entra
> pelo projeto, nunca por arquivo de host (autor, 2026-11-01: "até citação de origem é errado";
> nenhuma correção mora em perfil de host). A mesa da dante saiu do projeto em 2026-11-01; o
> corpus dela fica na tag `arquivo/mestre-grokbot`, e o que ia para ela (recados) fica no git.

## 1. Por que a mesa da dante narrava melhor

O autor dizia, e a leitura confirmou: mesmo com mais erros de contexto, a mesa da dante narrava
melhor. Achei quatro causas. **Três são transferíveis**, e nenhuma é "o modelo".

1. **O host da klein puxa para engenharia.**
   - O GM da klein roda dentro de instruções de engenheiro (conciso, direto, verificar com
     teste) e com plugin de estilo de desenvolvimento em toda sessão.
   - O DEV o neutralizou na leva 45 (`fddb460`, AGENTS.md §2), porque ele "empurra para
     respostas curtas, contra a densidade da narração".
   - A mesa da dante tinha, escrito, que a narração "não se enxuga, encurta nem altera para
     economizar". O projeto não tinha o equivalente.
   - Os turnos da klein medidos (até 10:11 de 27/10) são **anteriores** à leva 45 (12:22): a
     comparação do diagnóstico estava contaminada por isso.
2. **O autor treinou a mesa da dante, e a lição ficou lá.**
   - O DNA da dante tinha as correções do autor:
     - (t226) "menos prosa, mais conversa", livro interativo misturado com mangá e anime,
       **cortes de cena (`---`) como livros e animes fazem**;
     - "avançar até algo me parar": pular o tempo morto;
     - conversa de ida e volta (t216);
     - presente do indicativo (t265).
   - Nada disso estava no DNA da klein, nem no projeto (a `narration.md` não falava de corte
     de cena). É a explicação mais direta para os **13 cortes em 20 turnos na dante e 0 na
     klein**.
3. **O DNA da mesa era mais denso:** a voz de cada NPC numa linha e as correções por
   substituição (de 21 para 6,6 KB em 27/10; o da klein tem 9,7 KB).
4. **O modelo em si:** não dá para medir daqui. Pode pesar, mas não é a primeira aposta.

## 2. O que todo Mestre aprende com a mesa da dante

> **Agnóstico ao agente** (AGENTS.md, topo: "Nada aqui depende de um produto"; o autor lembrou
> em 2026-10-28): "tem que melhorar todos ou não implementamos".

1. **A postura do Mestre vira texto do projeto.** A narração "não se enxuga, encurta nem
   altera para economizar" passa a valer para qualquer agente, no AGENTS.md §2, que todo host
   lê no modo JOGO. Texto pronto por troca (saldo −11 bytes; sai o nome de um plugin de host):
   - **atual:** `Modo de resposta curta do agente (plugin de estilo, "ponytail") não vale em
     jogo: a narração segue `policies/narration.md`.`
   - **novo:** `Hábito do host (resposta curta, tom de engenheiro) não vale em jogo: a
     narração não se enxuga para economizar.`
   - Arquivo de host só aponta para o projeto, sem regra própria de narração.
   - **Medida:** as mesas, antes e depois, pelo `design/medir.py`. Host sem mesa entra pela
     construção: todo host lê o `AGENTS.md`.
   - **Limite honesto:** as instruções de sistema de cada host não saem por arquivo do
     projeto. Se, medido, uma mesa continuar atrás, o caso volta ao autor com os números.
2. **Levar ao projeto as correções gerais da mesa da dante**, pelo DEV, por troca: corte de
   cena, menos prosa e mais conversa, avançar até algo parar, conversa de ida e volta,
   presente do indicativo; e, de 28/10 (t284–t287): menu sem gancho novo (sai do estado),
   extra se resolve dentro da cena, oráculo não fabrica drama, turno composto só quando o
   jogador manda várias ações, e o DNA corrigido **por substituição**, nunca por acúmulo. O
   que era só da dante (a paleta Quincy, o Aden) fica na mesa.
3. **O DNA da klein:** as correções do autor à mesa da klein são da mesa, então vão por OOC, e
   não pelo Designer. O que o Designer pode fazer é apontar quais faltam (as do item 2).
4. **Os trechos-exemplo:** o modelo imita exemplo mais que regra. Cada mesa renova os
   trechos do DNA com as melhores páginas **dela** (Mirabel no pátio e Seraphine com os doces
   na klein; a Câmara na dante). Não se mistura mesa: exemplo de outra campanha traz nome e
   fato errado.

**Os erros de contexto da mesa da dante** (os retcons classificados na leva 43) eram do motor:
guardas do engine, pelo DEV. O Designer não tem o que somar ali.

## 3. O que o GM da dante ensinou ao Designer (2026-10-28, respostas `[Design]`)

1. **O Mestre segue o que o comando mostra.** "Um arquivo que precisa ser aberto à parte é
   justamente o passo que eu pulo." O que o Mestre precisa na hora vem na saída do engine
   (`turn new`, `cast`, `recap`), numa linha; o arquivo é a fonte, não o canal. Vale para
   todo agente, e é a régua de toda entrega do Designer.
2. **O canal sempre carregado guarda o erro mais cobrado.** O DNA manteve o turno composto e o
   menu sem gancho novo, porque foram os erros que o autor mais cobrou e o recap imprime o DNA
   a cada retomada. Economizar bytes não vale tirar dali o que segura o pior erro.
3. **Nenhuma correção mora em perfil de host** (autor, 2026-11-01). A mesa da dante guardava
   um checklist no perfil do bot para sobreviver ao resumo do chat: esse foi o erro. O que
   sobrevive ao resumo, para qualquer agente, é o que o engine imprime no `recap` e no
   `turn new`.
4. **Conferir antes de afirmar:** o recado nº 3 disse que o procedimento da mesa tinha o turno
   composto, e não tinha. Recomendação ao Mestre cita a linha exata de onde a regra já está.

## 4. O que a dante ensinou de T000113 a T000132 (2026-11-05, Mestre do Codex)

1. **Citar o trecho inteiro que decide.** A pesquisa do Kirchenlied citou metade da linha 36 do
   DNA da Silverhawk e virou coro para a cena toda. Quando a fonte e a nota da própria mesa
   discordam da conclusão, a conclusão cai.
2. **O NPC decide vontade, o Rules decide o corpo e o aço.** "Hoffnung não foi danificada" saiu
   da decisão do Gerard, sem dado e contra a ficha. O que acontece à lâmina se resolve antes da
   decisão do NPC.
3. **Medir antes de aceitar o mea-culpa do Mestre.** Pela segunda vez a autocrítica errou a
   causa: na economia (o preço não subia pelo rank) e no checkpoint (o ⏳ nunca disparou: 12
   turnos, teto 12). Aviso que chega depois do dano não guarda nada.
4. **O Designer confere o `status` do turno antes de prescrever.** O OOC mandou "descartar o
   T000130", que já estava aplicado; o Mestre fez certo o retcon compensatório (T000131).
5. **Quem chega por uma via diz em cena por que veio.** Um Rei do Norte respondeu ao desafio
   pedido à escola Deusa-Água sem explicação, e o jogador teve de perguntar (BIBLIA §0).

## Fontes

- Leva 45 do DEV, o ponytail: `git show fddb460`
- DNA da mesa da dante: `git show arquivo/mestre-grokbot:campaigns/dante_silverhawk/memory/narration_dna.md`
