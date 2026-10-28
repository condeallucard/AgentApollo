"""Réplica dos casos da auditoria (docs/research/caminho_do_gm.md) com o caminho novo, numa cópia isolada.

Para cada caso em que um GM se perdeu: o comando que ele roda agora e o que o engine devolve. Mede a busca por
assunto em dois conjuntos: as perguntas da auditoria (o índice foi escrito a partir delas) e paráfrases com outras
palavras (o teste honesto). Uso: python3 dev/playtest/caminho_do_gm/replay.py [--sandbox <pasta>]
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))

AUDIT = [  # (pergunta como o GM diria, pedaço do ponteiro certo)
    ("poder herdado de outra obra rank", "origins.json#origins.heritage"),
    ("NPC engana o PC enganação intuição", "checks.json#forms.social_vs_sheet"),
    ("duelo entre dois figurantes sem ficha", "checks.json#contests.extras"),
    ("mesada do herdeiro da casa", "domain.json#household"),
    ("treino de rotina todo dia", "progression.json#training_clock.routine"),
    ("viagem mover o PC de lugar", "travel.json"),
    ("rolagem no ponto da história", "narration.md §6"),
    ("menu sai do estado sem gancho novo", "narration.md §6"),
    ("eco do mundo depois do feito", "social.json#victory_echo"),
    ("recompensa devida feito", "rewards.json"),
    ("cura quanto PV feitiço", "magic.json#healing_table"),
    ("crítico 20 natural", "checks.json#degrees"),
    ("patrono visível só ao PC", "origins.json#patron.dials.visibility"),
    ("NPC age sozinho iniciativa", "social.json#npc_initiative"),
    ("preço da espada", "economy.json"),
]
PARAPHRASE = [  # as mesmas situações, com palavras que o índice não usa
    ("o castelão tenta enrolar o herdeiro com uma proposta", "checks.json#forms.social_vs_sheet"),
    ("dois gladiadores lutam na arena e o PC apostou", "checks.json#contests.extras"),
    ("o filho do conde quer dinheiro da família", "domain.json#household"),
    ("a técnica que o personagem já fazia na obra dele", "origins.json#origins.heritage"),
    ("o PC treina toda manhã no pátio", "progression.json#training_clock.routine"),
    ("ir até a capital com os companheiros", "travel.json"),
    ("onde ponho a linha do dado na narração", "narration.md §6"),
    ("como montar as opções do fim do turno", "narration.md §6"),
    ("a cidade fala da vitória do PC", "social.json#victory_echo"),
    ("o que o PC ganha pelo que fez", "rewards.json"),
    ("quanto a magia de cura devolve de vida", "magic.json#healing_table"),
    ("tirou 20 no dado", "checks.json#degrees"),
    ("outra pessoa pode ver o deus do PC", "origins.json#patron.dials.visibility"),
    ("o vilão avança o plano sem o jogador", "social.json#npc_initiative"),
    ("quanto custa um cavalo", "economy.json"),
]
FRESH = [  # escrito antes de ajustar o índice pelas paráfrases e nunca usado para ajustar: o teste que generaliza
    ("a nobre mente para o PC sobre o paradeiro do irmão", "checks.json#forms.social_vs_sheet"),
    ("o PC aposta numa briga entre dois mercenários", "checks.json#contests.extras"),
    ("quanto o pai dá por mês ao filho", "domain.json#household"),
    ("habilidade inata do personagem vinda do anime dele", "origins.json#origins.heritage"),
    ("praticar espada diariamente", "progression.json#training_clock.routine"),
    ("levar a comitiva até o porto", "travel.json"),
    ("em que parte do texto vai a rolagem", "narration.md §6"),
    ("quantas opções no fim e como escrever", "narration.md §6"),
    ("como o povo reage ao duelo vencido", "social.json#victory_echo"),
    ("prêmio pelo monstro abatido", ("rewards.json", "quest_rewards")),
    ("poção ou feitiço para curar ferimento", "magic.json#healing_table"),
    ("acerto crítico no ataque", ("checks.json#degrees", "combat.json#critical")),
    ("a criada percebe o patrono do PC", "origins.json#patron.dials.visibility"),
    ("o NPC faz algo por conta própria entre as cenas", "social.json#npc_initiative"),
    ("valor de uma armadura", "economy.json"),
]


def measure(name, cases):
    from engine import lookup

    ok = 0
    print(f"\n## {name}")
    for q, want in cases:
        res = lookup.search(q)
        ptrs = [p for e in res["index"] for p in e.get("see", [])] + [b["pointer"] for b in res["blocks"]][:5]
        wants = want if isinstance(want, tuple) else (want,)
        pos = next((i + 1 for i, p in enumerate(ptrs) if any(w in p for w in wants)), None)
        ok += pos is not None
        print(f"{'✅' if pos else '❌'} {q!r} → {ptrs[pos - 1] if pos else ptrs[:3]}" + (f" (pos {pos})" if pos else ""))
    print(f"{ok}/{len(cases)}")
    return ok


def run(*args, root):
    env = dict(os.environ, RPG_ROOT=str(root), PYTHONIOENCODING="utf-8")
    out = subprocess.run([sys.executable, "-m", "engine", *args], cwd=REPO, env=env, capture_output=True, text=True, encoding="utf-8")
    print(f"\n$ python3 -m engine {' '.join(args)}\n{(out.stdout + out.stderr).strip()[:1500]}")


def main():
    base = Path(sys.argv[sys.argv.index("--sandbox") + 1]) if "--sandbox" in sys.argv else Path(tempfile.gettempdir())
    root = base / "rpg-playtest-caminho"
    shutil.rmtree(root, ignore_errors=True)
    (root / "campaigns").mkdir(parents=True)
    for d in ("universes", "agents"):
        shutil.copytree(REPO / d, root / d)
    for c in ("_template", "demo_roa"):
        shutil.copytree(REPO / "campaigns" / c, root / "campaigns" / c)
    os.environ["RPG_ROOT"] = str(root)

    a, p, f = measure("perguntas da auditoria", AUDIT), measure("paráfrases", PARAPHRASE), measure("conjunto novo", FRESH)
    print(f"\nbusca por assunto (índice + top 5): auditoria {a}/{len(AUDIT)}, paráfrases {p}/{len(PARAPHRASE)}, "
          f"conjunto novo {f}/{len(FRESH)}")
    if "--so-busca" in sys.argv:
        return

    print("\n## casos da auditoria, com o caminho novo")
    run("rules", "checks#forms.social_vs_sheet", root=root)                 # dante T000210: NPC engana o PC
    run("rules", "poder", "herdado", "de", "outra", "obra", root=root)      # dante T000224
    run("rules", "ORACLE_HAS_FACTS", root=root)                             # klein: 5 leituras do código-fonte
    run("rules", "policies/narration.md", "§6", root=root)                  # dante DNA: o §8 que não existia
    run("canon", "get", "nao_existe", root=root)                            # recusa sem doc: sem 📚
    run("check", "demo_roa", "--actor", "npc_hanna", "--skill", "persuasao", "--domain", "nobreza",
        "--dc", "vs:comum", root=root)                                      # recusa com doc: com 📚
    run("find", "demo_roa", "Gorm", root=root)                              # klein: 320 grep por palavra em turns/
    dna = root / "campaigns/demo_roa/memory/narration_dna.md"
    dna.write_text(dna.read_text(encoding="utf-8") + "\n- Menu sai do estado (`gm/narration_review.md` §8).\n", encoding="utf-8")
    run("validate", "demo_roa", root=root)                                  # o §8 da dante, pego no checkpoint


if __name__ == "__main__":
    main()
