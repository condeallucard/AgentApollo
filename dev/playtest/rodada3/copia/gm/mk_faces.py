"""Fichas dos três rostos do turno meta do j3 (plano §4.3): a raça fica vazia para o turn add rolar pela demografia."""
import json, sys
from pathlib import Path
sys.path.insert(0, r"C:\Users\Daniel\OneDrive\Documentos\MUSHOKU TENSEI RPG\dev\playtest")
from driver import character  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent / "rpg-playtest-rodada3_rei"
SWORD = {"id": "espada_edgar", "name": "espada de capitão", "weapon": "espada"}

faces = {
    "npc_arnold_blackboar": dict(
        kw=dict(name="Arnold Blackboar", birth=(396, "outono", 12), attrs={"VIT": 11, "INT": 13, "CAR": 14}, hp=10,
                money=40000, location="loc_thalmark", faction_ids=["fac_casas_antigas"]),
        sex="m",
        profile={"appearance": "cinquenta e poucos anos, cabelo grisalho penteado para trás, barba cheia aparada rente; anel com o javali negro no dedo; gibão de lã escura e fina com fio de ouro velho",
                 "build": "alto e pesado, ombros caídos, barriga de quem come bem há trinta anos; mãos lisas, sem calo",
                 "personality": "frio, paciente, ofendido", "voice": "baixa e arrastada, de quem nunca precisou erguer a voz",
                 "background": "cabeça da Casa Blackboar, a primeira das cinco casas antigas; não se ajoelhou na coroação e deixou a cadeira vazia na audiência",
                 "wants": "um conselho de nobres com voto sobre impostos, ou outro rei",
                 "wound": "a primeira casa do vale abaixo de um rei filho de ferreiro",
                 "unique": "gira o anel do javali enquanto escuta",
                 "topics": ["o rei filho de ferreiro", "o conselho de nobres com voto sobre impostos", "a precedência das cinco casas"]}),
    "npc_edgar": dict(
        kw=dict(name="Edgar", birth=(410, "verao", 20), attrs={"FOR": 14, "AGI": 13, "VIT": 13, "INT": 12, "CAR": 13}, hp=12,
                money=6000, location="loc_thalmark", faction_ids=["fac_markien"], sword_rank="intermediario", carried=[SWORD]),
        sex="m",
        profile={"appearance": "uns quarenta anos, cabelo cortado rente, cicatriz de lâmina no dorso da mão esquerda; lã de mercador boa demais para estrada e botas de montaria",
                 "build": "magro e duro, braços de quem segurou escudo a vida inteira",
                 "personality": "afável, conta tudo em prata", "voice": "macia, de vendedor",
                 "background": "capitão de contrato dos Mercenários de Markien; o homem de Markien que foi duas vezes à casa de campo dos Blackboar",
                 "wants": "uma companhia de Markien, paga por Valdren e pelas casas antigas, cruzando o Vau de Kessel",
                 "wound": "a paz de Thalmark deixou metade da companhia dele sem contrato",
                 "unique": "paga a conta de todo mundo à mesa antes de falar de negócio",
                 "topics": ["a guerra que dava pão a Markien", "a prata das casas antigas", "o duelo da Noite da Muralha"]}),
    "npc_lothar": dict(
        kw=dict(name="Lothar de Valdren", birth=(388, "inverno", 3), attrs={"VIT": 10, "INT": 12, "CAR": 13}, hp=10,
                money=20000, location="loc_valdren", faction_ids=["fac_valdren"]),
        sex="m",
        profile={"appearance": "uns sessenta anos, cabelo branco ralo, barba curta; capa remendada de pele de lobo e uma coroa fina de ferro",
                 "build": "baixo e largo, encurvado, mãos de nós grossos",
                 "personality": "teimoso, desconfiado, pobre e orgulhoso", "voice": "seca, cortada por tosse",
                 "background": "rei de Valdren, o pequeno reino pobre da Zona de Conflito que sobrevive entre Markien e Shirone; o Vau de Kessel era de Valdren antes da guerra",
                 "wants": "o Vau de Kessel de volta, por tratado ou pela mão de Markien",
                 "wound": "o Vau perdido na guerra antes da Muralha",
                 "unique": "conta moedas de cobre com o polegar quando pensa",
                 "topics": ["o Vau de Kessel, que era de Valdren", "o equilíbrio entre Markien e Shirone"]}),
}
for cid, f in faces.items():
    s = character(cid, **f["kw"])
    s["profile"].update(f["profile"], sex=f["sex"], race="")
    (ROOT / f"face_{cid}.json").write_bytes(json.dumps(s, ensure_ascii=False, indent=2).encode("utf-8"))
    st = {"npc": cid, "goals": [{"id": "G1", "text": f["profile"]["wants"], "priority": 4, "status": "active"}], "plan": None,
          "intentions": [], "mood": "frio" if cid != "npc_edgar" else "paciente", "next_initiative": None, "last_decision": None,
          "reflections": []}
    (ROOT / f"agent_{cid}.json").write_bytes(json.dumps(st, ensure_ascii=False, indent=2).encode("utf-8"))
print("ok")
