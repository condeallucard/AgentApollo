"""A seção 'T13 · pausado aqui' vira o T13 jogado (T000017), com a narração e os bastidores; placar 13/30."""
import re
from pathlib import Path
TR = Path(r"C:\Users\Daniel\OneDrive\Documentos\MUSHOKU TENSEI RPG\dev\playtest\rodada3\transcript.md")
GM = Path(__file__).resolve().parent
t = TR.read_text(encoding="utf-8")
head = "## T13 · pausado aqui (2026-11-02, fim da rodada de 5 turnos pedida pelo autor)"
assert head in t
t = t.replace(head, "## T13 · `T000017`")
t = t.replace("### Jogador (resposta ao T12, **ainda não processada pelo GM**)", "### Jogador")
narr = (GM / "narr" / "T017.md").read_text(encoding="utf-8").strip()
bast = ("*Bastidores: `turn new` · `turn add` · `apply` ✅ (3 comandos). Sem dado: conversa de casal sem oposição. Adelheid "
        "decide pelo que sabe do Livro (K0068, caso igual, decisão igual) e da resposta a Milis (K0122, o acordo só vale "
        "depois da carta): aceita presidir, escrever algarismo e alqueire e sentar à mesa do conselho, e pede a mesa no Livro "
        "antes da carta. A mesa ainda não é instituição: como ela entra é decisão do rei (o menu). O `profile.build` da "
        "Adelheid entrou (`BUILD_MISSING`), e a prosa o usa uma vez. O cabeçalho saiu do 📅 do engine e perdeu a eleição "
        "das chaves e a revisão do pedágio, que os cabeçalhos antigos punham à mão e o estado nunca agendou como compromisso; "
        "o T14 as agenda. Jogador: um `jogador-cego` novo, com o histórico do que ele viu e disse (sessão zero, "
        "anteriormente, T07–T12 e as respostas), sem bastidores. Sem atrito novo.*")
pause = "\n*Bastidores (2026-11-05): turno meta"
i = t.index(pause)
t = t[:i] + "\n### Mestre → jogador\n\n" + narr + "\n\n" + bast + "\n" + t[i:]
t = re.sub(r"\*\*Placar:\*\* turnos 12/30", "**Placar:** turnos 13/30", t, count=1)
TR.write_bytes(t.encode("utf-8"))
print("ok")
