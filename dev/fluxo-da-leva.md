# Fluxo da leva de desenvolvimento

Referência autoritativa do fluxo. O recado da leva define o escopo e as exceções de entrega.

## Postura (pedido do autor, 2026-11-11)

- **Otimizar para o Mestre:** o engine cobre a enorme maioria (decisão, conta, lembrete e recusa na saída
  do comando); regra em prosa só onde o engine não alcança. Toda proposta diz quanto tira do Mestre.
- **Proativo, crítico, perfeccionista:** no começo e no fim de cada leva, liste ao autor o que está parado
  (`dev/session-handoff.md` §1, abertos antigos de
  `dev/achados.md`), cada item com a recomendação (fazer, mudar de estratégia ou encerrar). O autor não
  precisa ir atrás.
- Quando houver um caminho melhor ou mais barato para o mesmo resultado, diga antes de executar o pedido,
  com custo e ganho medidos.

1. Leia `dev/RETOMAR.md` (vence os outros documentos) e a seção Abertos de `dev/achados.md`.
   Todo achado tem etiqueta: [DEV] é do Dev; [Design] é do Designer. O Dev não resolve [Design].
2. Ache a causa antes de corrigir. Todo conserto leva um teste que reprova no código antigo e passa no
   novo; confira isso de fato, restaurando o arquivo antigo temporariamente.
   Sistema novo ou mexido: confira o `dev/mapa.json` (quem conversa com quem, o que falta ligar e o que o autor recusou).
   Achado de sistema (fama, dinheiro, empresa, poder): rode `python dev/raso.py <pasta da campanha>` antes de
   propor e outra vez depois do ensaio. Ele aponta o número que só sobe, o que ninguém lê, o dinheiro parado, a regra
   nunca usada, o relógio que não enche e o teste que não mudou nada. É suspeita: abra o assunto inteiro.
2-A. **A trava das regras** (autor, 2026-12-30): `rules/*.json` de qualquer universo e a conta da resolução
   (`engine/rules.py`, `checks.py`, `combat.py`) só mudam com o levantamento (perfis canônicos de cada degrau, nunca a
   ficha da mesa, numa tabela) mostrado ao autor e o OK dele, os dois registrados em `dev/trava_regras.json#aprovados`.
   Sem isso, `tests/test_project.py#RuleGateTest` reprova. Levante e mostre ANTES de editar.
3. Regra nova é agnóstica: deriva do parâmetro da regra, nunca de id de campanha, nome de NPC ou número
   que só serve a uma mesa. Exceção de uma mesa vira dado dessa mesa, nunca `if`.
4. Antes de transformar um aviso em recusa, meça no histórico real das campanhas quantas vezes ele
   dispara e quantas acerta. Aviso que dispara à toa é ruído e piora o jogo.
5. Recusa nova no apply tem de aparecer já no turno em branco do `turn new`; senão o `turn add` recusa
   o primeiro lote.
6. Worktree desde a primeira edição. Para juntar: rebase no main (ele anda com os commits das mesas
   e do Designer) e depois `git merge --ff-only`.
7. Enquanto trabalha, rode só os arquivos de teste afetados. A suíte inteira
   (`python3 -m unittest discover -s tests`, cerca de 874 testes, 5 a 6 min) roda uma vez por leva, no fim,
   antes do commit. Só repita se ela falhar.
8. `python3 -m engine validate <c>` nas campanhas é consulta. `check`, `roll` e `oracle` gravam no
   `dice/log.jsonl`: teste pelo CLI só numa cópia da campanha, nunca na real.
9. Mudança que altera o que o Mestre faz em cena se joga numa cópia da campanha
   (`turn new` → `turn add` → `apply`, com narração) antes de entregar. Correção pequena coberta por
   teste unitário não precisa.
10. Os arquivos são LF: antes do commit, confira que nenhum arquivo tocado virou CRLF.
11. O achado resolvido sai de `dev/achados.md` e vai para o topo de `dev/achados_feitos.md`, com o commit.
    O registro ali é curto (o que mudou, o teste, o commit); o texto inteiro do achado fica no git.
    Teste novo vai no arquivo do assunto (`test_agent_limits`, `test_fidelity`…), nunca num arquivo da leva.
    Plano, relatório ou medição de uma leva sai da árvore no fim dela: fica no git, citado por `<hash>:<caminho>`.
12. Commit só de arquivos de dev, nunca `campaigns/`.
    No fim da leva, faça push normal para o origin sem perguntar ao autor; force nunca.
    **A leva só está entregue quando está no `origin/main`** (autor, 2027-01-01, pela terceira vez: 'Eu pedi pra ele
    levar pro main'): o Mestre joga do main, e leva que ficou só na branch de trabalho não existe para ele. Depois do
    push da branch: `git fetch origin main`, rebase se o main andou, `git push origin HEAD:main` (fast-forward, force
    nunca) e confira com `git log -1 origin/main` que o commit do cursor da leva está lá. Se o push no main for
    recusado, diga isso ao autor na hora, em destaque, com o erro: nunca feche a leva calado.
13. No fim da leva, se a mudança mexe na campanha: com a mesa parada, o Dev aplica pelo `fix` (conferindo
    turno proposto antes) e não deixa nada fora, nem OOC: a próxima sessão começa com tudo aplicado, e o
    engine (recusa, `--help`, 📎) diz ao Mestre o que mudou (decisão do autor, 2026-11-12). Com a mesa ao
    vivo, um único bloco `OOC: ...` na resposta que fecha a leva; regra que pode travar o jogo vai no topo.
14. Feche dizendo se o autor pode encerrar a conversa (commit feito, **a leva no `origin/main`**, cursor do Dev
    gravado, nenhum processo em segundo plano vivo) ou o que ainda falta.
