# Rodada 2 do estresse do Mundo Pleno (2026-10-04)

Roteiros jogados pelo `driver.py`, sempre numa cópia isolada em `/tmp/rpg-playtest-<nome>`
(nunca a demo nem o workspace real). Cada um imprime ✅/🔴 por caso e o placar final;
os achados e as correções estão em `dev/achados.md` (Resolvidos de 2026-10-04, rodada 2).

| Roteiro | Frente | Placar depois da correção |
|---|---|---|
| `heranca.py` | Herança contida → inicial → total, custo, esgotamento, fama de anomalia, intransferível | 20/20 |
| `santidade.py` | fama por boca, devoção lenta e pública, culto próprio, título concedido, Igreja reage | 13/13 |
| `banco.py` | Fazenda do Reencarnado: banco, papel-moeda, reservas, monopólio, espionagem, corrida com causa | 16/16 |
| `guerra.py` | guerra de domínio em 3 camadas e campanha de atração populacional | 17/17 |
| `romance.py` | vínculo 0–5 por cena, casamento, poligamia por costume, a casa que reage, filhos | 27/27 |
| `narra.py` | quatro narrações reais medidas com `engine narration` + rubrica (`88334ff:dev/medicao_narracao.md`) | — |

Rodar: `python3 dev/playtest/rodada2/<roteiro>.py` (de qualquer pasta). `base.py` monta o mundo
mínimo da suíte com Edric Whitestag, Reencarnado overpower (nomes: `canon get cult_nomes`).
