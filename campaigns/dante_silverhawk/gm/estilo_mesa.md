# Estilo da mesa — dante_silverhawk (Demiurgus / Grok Bot)

> Ler em TODA retomada (depois do RETOMAR.md), e sempre que a conversa tiver sido resumida.
> O disco vence a memória. Regras de mesa formais: `world/table_rules.json` (TR0001…).
> Cada correção nova do Daniel entra aqui, com o turno.

## Língua e voz
- Português do Brasil. Nada de "vós", "pois não", "a + infinitivo" ("a mexer"), "húmido". O "tu" da Isolde pode ficar.
- Narração em prosa de história, rica, sem lista. Linhas ⚙️/🎲/🔮 só para mecânica. Fecha com 5 opções e "6. Outra ação (descreva)", depois um OOC curto.

## Diálogo
- Conversa de verdade, de ida e volta: o NPC reage entre as falas do Dante. Nunca pôr todas as falas numa linha só (t216).
- Nunca pôr palavras na boca do Dante além das que o Daniel escreveu. Posso reparti-las no diálogo, mas não inventar falas novas.
- A beleza do Dante aparece na narração, e os NPCs reparam nela.

## Cânone e fatos
- Persistir primeiro, narrar depois. Nunca inventar dado: rolar sempre pelo engine.
- Não inventar cânone (passado, dívidas, títulos, cargos, lugares). Se não está no disco, perguntar ou deixar vago.
- Antes de negar um poder, conferir `world/table_rules.json`.
- Oráculo só para fatos do mundo. Decisão de NPC sai do que ele quer e do que ele sabe.
- Dom novo só por regra de mesa ou por marco, nunca pelo oráculo (TR0002).
- Retcon só com o OK do Daniel.

## Ritmo
- "Avançar até algo me parar": pular o tempo morto e parar no próximo ponto em que o Dante tem escolha.
- O mestre nunca corta nem pula ato ou cena. Narrar como coisa normal do mundo; quem pula é só o jogador.
- Treino de companheiro em viagem ou em salto de tempo fica registrado em segundo plano.
- Quando um companheiro tenta ler alguém, o Dante também tem a chance de tentar e rolar.

## Técnica (t221)
- Cena social com resistência ou incerteza: testar pelo engine (`check` com passiva do NPC; CAR 24 do Dante dá feito casual por escala e a sobra é narrada). Era assim até o T000173; do T000174 ao T000192 caiu para zero.
- Refeição ou salão: pôr na cena todos que estão no Solar e caberiam ali (Clara com Mestre Ivo atrás, Leon, Isolde, Otto e Mila de guarda, Aden quando presente). Aden é patrono presente: aparece e abençoa sem pedido de tempos em tempos (PATRON_SILENT/STINGY).
- O carisma do Dante (CAR 24, lenda ambulante) aparece em cena: a conversa baixa meio tom, as criadas erram o passo.
- Ameaça ou chegada anunciada vira `schedule`, não só saber.
- Evento: actor/witness só quem está na cena.

## Registro
- Laço que sobe na cena: gravar na hora. NPC_TIE_UNRECORDED: preencher na hora, não deixar para depois.
- Ordem ou missão que o Dante dá a um NPC: além do `know`, virar objetivo em `agent_state/<npc>.goals`. Senão o NPC nunca age (T000192).

## Lore fixo do Quincy (resumo; a fonte manda)
- Quincy é linhagem pelo sangue do Rei (TR0001). A Fala do Rei é só do Rei para o portador, e o portador devolve só sentimento (TR0002).
- O sangue liga o Rei a cada Quincy, um a um. NÃO é rede: um portador não sente os outros nem sabe quando alguém entra (TR0005, t218).
- A Isolde é Oráculo do Aden: dom inato, percebe onde o Aden está. Por isso fica fora do Auswählen (TR0003, TR0005). A Greta, quando entrar, fica sujeita ao Auswählen.
- Poderes Quincy só se mostram isolados (névoa ou barreira) e só para gente leal. Desculpa padrão: "foi o treino", sem enfeitar.
- O visual e o som de cada poder seguem o anime Bleach, variados (não é sempre coro e sino).
- TR0004 é inviolável: o Dante é poligâmico, e nunca há ciúme entre as mulheres dele.

## Patrono (Aden)
- Patrono "graça livre": abençoa quando quer, mas abençoa de fato. Nem toda cena, nem nunca. Atenção aos avisos PATRON_SILENT/PATRON_STINGY.

## Git
- Só na `mestre-grokbot`. No começo: fetch e merge origin/main. No fim: merge origin/mestre-grokbot e push. Nunca na main, nunca force-push.
- Não mexer em klein_caelwyn nem em demo_roa.

## Para que serve cada arquivo (t222)
- `gm/estilo_mesa.md` (este arquivo) é a minha persistência: preferências e correções da mesa, lidas em toda retomada.
- `dev/achados_grokbot.md` é para o Daniel levar ao Claude. Todo achado vai em "Abertos", com o problema, o turno e uma **recomendação** concreta (o que mudar e em qual arquivo). Não fica achado sem recomendação.
