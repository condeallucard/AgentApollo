@AGENTS.md

# CLAUDE.md

Este projeto é **agnóstico ao agente**. A única fonte de instruções é o
`AGENTS.md` (importado acima); este arquivo só redireciona para ele.

- Skills: a fonte única fica em `.agents/skills/`. `.claude/skills` é um link
  simbólico para essa pasta, para que o Claude Code as descubra. Crie ou
  edite skills sempre em `.agents/skills/`, nunca numa cópia separada.
- Não acrescente regras aqui. Toda regra nova vai para o `AGENTS.md` ou para
  os documentos que ele referencia.
