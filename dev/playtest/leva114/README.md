# Leva 114: sandbox antes e depois (recado nº 35 do Designer)

Cópias das mesas do disco em 08/11 (dante até T000212, klein até T000228), nunca a mesa ao vivo. Engine de antes:
`689c46eb` (git archive); engine de depois: esta leva. `gm.py` roda o engine e anota; `lances.py` lista os lances de
iniciativa que o estado sustenta. As narrações e as decisões de NPC são do Dev como Mestre; o que muda entre antes e
depois é o que o engine pôs na frente dele (💞, a linha "com o PC" do 🫂, a recusa sem trajetória).

| Transcript | O que mostra |
|---|---|
| `setup_*` | as cópias: Dante de CAR efetivo 15 (ficha 11 + traço 4) e Klein com `profile.desire` só no sandbox e CAR efetivo 18 (ficha 14 + traço 4) |
| `taverna_dante_*` | CAR efetivo 30 (faixa 26+, fração 3): Ilka **quer** (d100 5), Saphra e Bruna **notam**; o apply pede `trajectory.procura` da Ilka; a cena seguinte traz no 🫂 "com o PC: quer o PC · … · procura …" |
| `taverna_dante15_*` | CAR efetivo 15 (incerto 50): Bruna **nota**, as outras nem notam |
| `taverna_klein18_*` | CAR efetivo 18 (provável 70): Ilka **nota**; antes, a klein real trava o apply por dívidas próprias (recompensa e fama), quitadas com motivo "sandbox" |
| `poder_dante_*` | Dante acende a lareira com fogo silencioso; Saphra (`stance.teme`: magia que ela não entende) decide `--stance teme` com humor novo: antes, lances `avanco · nada` e o `dramatica` com o PC sai 0 em 100 dias; depois, `avanco · dramatica · nada`, 36 em 100 |
| `reencontro_dante_*` | Wanda (`desire_match` SIM excepcional, ficha antiga sem nada gravado sobre o Dante) entra na cena: depois, rola uma vez, d100 99 → nem nota, com a linha "revela-se daqui em diante, sem retcon"; a leitura 2 não dá aversão |

Medidas depois da leva (cópias, mesmo disco): atitudes com o PC, `romance` e `topics` não mudam por código (o dado não
mexe em aresta nem vínculo); mudam no uso: dante 10 fichas antigas rolam quando voltarem à cena com o Dante, klein 0
(sem `profile.desire`); `NPC_NO_TOPICS` recusa dante 4 fichas e klein 9 até ganharem os assuntos; `STANCE_MISSING` avisa
dante 3 e klein 1 na cena de hoje; `TRAJECTORY_MISSING` (texto solto) dante 5 e klein 12. Iniciativa íntima fora do
serviço: no sandbox, a Ilka (quer) entra no ciclo de iniciativa com `procura_pc` sem vínculo.
