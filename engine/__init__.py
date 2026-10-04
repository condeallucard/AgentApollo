"""Engine genérico do RPG persistente.

O engine guarda a verdade do jogo: valida, aplica, rola, calcula e avança
relógios. Ele não interpreta intenção, não decide motivo de NPC e não narra —
isso é trabalho do agente de terminal que atua como Game Master.

Somente biblioteca padrão. Uso: ``python3 -m engine <comando> ...``.
"""

__version__ = "1.0.0"
SCHEMA_VERSION = 1
