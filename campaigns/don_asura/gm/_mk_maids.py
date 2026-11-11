# -*- coding: utf-8 -*-
import json, subprocess
from pathlib import Path

root = Path("campaigns/don_asura/gm")

def sheet(i, name, birth, appearance, build, body, chest, outfit, personality, voice, background, wants, wound, topics, stance, unique, marks):
    return {
        "id": i,
        "kind": "npc",
        "canon_ref": None,
        "status": "alive",
        "profile": {
            "name": name,
            "race": "race_humano",
            "sex": "f",
            "birth": birth,
            "physically_adult": True,
            "origin": "native",
            "appearance": appearance,
            "marks": marks,
            "outfit": outfit,
            "personality": personality,
            "voice": voice,
            "background": background,
            "wants": wants,
            "wound": wound,
            "topics": topics,
            "stance": stance,
            "unique": unique,
            "social_category": "comum",
            "build": build,
            "body": body,
            "chest": chest,
        },
        "stats": {
            "attributes": {"FOR": 10, "AGI": 11, "VIT": 11, "INT": 10, "CON": 11, "CAR": 12},
            "hp": {"current": 10, "max": 10},
            "mana": {"current": 25, "max": 25, "category": "pequena"},
            "ac": 10,
            "physical_milestones": 0,
        },
        "abilities": {
            "disciplines": {},
            "silent_casting": [],
            "sword": {"school": None, "rank": None},
            "touki": None,
            "techniques": [],
            "traits": [],
            "languages": ["lingua_humana"],
        },
        "training": {},
        "inventory": {"carried": [], "equipped": {}},
        "location": "loc_palacio_de_prata",
        "conditions": [],
        "injuries": [],
        "titles": [],
        "guild": {"rank": None, "completed": {}, "consecutive": 0},
        "faction_ids": [],
    }

maids = [
    sheet(
        "npc_edda", "Edda",
        {"year": 426, "season": "verao", "day": 11},
        "Vinte e quatro anos, rosto redondo de bochecha cheia, olhos castanhos grandes, boca que abre antes de ela pensar; cabelo preto liso, preso num nó baixo que já soltou uma mecha",
        "1,61 m, corpo baixo e macio, ombros estreitos, cintura marcada, quadril largo para a altura; seios altos e juntos, de tamanho comum, que o corpete cobre sem luta",
        "Pele morena clara, quente, sem marca no colo; ventre macio; pelos pretos, curtos",
        {
            "shape": "altos e juntos, redondos, voltados para a frente",
            "size": "comuns para o corpo baixo dela: cada um cabe numa mão aberta, sem sobrar peso no corpete",
            "areolae": "médias, uns 3 cm, castanho-rosadas, um tom acima da pele morena clara",
            "nipples": "curtos, uns 0,6 cm, castanho-rosados como as aréolas; bico pequeno e macio em repouso; quando o frio do corredor pega, a aréola franze pouco e o bico endurece, marcando o linho; sensíveis ao frio, e ela cruza os braços quando percebe",
        },
        "vestido de lã azul-desbotada de criada da coroa, corpete fechado, avental de linho, touca torta",
        "Fala primeiro e se arrepende no meio da frase; o serviço ela faz bem, o silêncio de criada ela não segura",
        "Fina e rápida, sobe no fim da frase quando está com medo de ter falado",
        "Criada da rouparia do palácio há quatro anos; carrega lençol de manhã e ouve mais do que deve na copa",
        "Não ser mandada de volta para a copa por ter falado com um príncipe",
        "A mãe lavadeira morreu no inverno passado e ela ainda conta as moedas da semana em voz baixa",
        ["os lençóis da ala do rei", "a copa e o que se ouve lá", "o preço do pão na cidade baixa"],
        {"admira": "quem fala com criada como se fala com gente", "teme": "ser posta para fora do palácio"},
        "Conta as moedas da semana em voz baixa quando acha que ninguém ouve",
        ["uma mecha preta sempre solta na têmpora esquerda", "os dedos manchados de sabão de cinza"],
    ),
    sheet(
        "npc_hilda", "Hilda",
        {"year": 404, "season": "inverno", "day": 3},
        "Quarenta e seis anos, rosto comprido e seco, olhos cinza pequenos, boca fina que quase não abre; cabelo castanho com fio branco largo na têmpora, preso tão forte que puxa a pele",
        "1,66 m, corpo seco de quem carrega peso desde menina, ombros duros, cintura sem curva, quadril estreito; seios pequenos e baixos, achatados pelo corpete apertado",
        "Pele clara cansada, veia azul no pescoço, mãos ásperas; ventre firme de trabalho; pelos castanhos ralos",
        {
            "shape": "pequenos e baixos, achatados contra o peito pelo corpete",
            "size": "pequenos para o tronco: cada um menor que a palma dela, sem peso quando ela se curva",
            "areolae": "pequenas, uns 2,5 cm, rosa-apagado, quase da cor da pele clara",
            "nipples": "curtos, uns 0,5 cm, rosa-apagados; bico fino e mole; no frio do corredor a aréola quase não franze e o bico só endurece um pouco; pouco sensíveis, e ela não nota até a lã roçar",
        },
        "vestido de lã cinza de criada antiga, corpete apertado até o pescoço, avental branco amarrado duas vezes, mangas arregaçadas",
        "Segura as mais novas pelo avental antes que a boca passe da reverência; vinte anos de palácio ensinaram o preço de uma frase",
        "Baixa e seca, sem pressa, como quem corrige uma dobra",
        "Criada da rouparia há vinte anos; viu príncipes nascerem e saírem, e continua dobrando o mesmo linho",
        "Aposentar com as duas mãos inteiras e uma cama que não seja do palácio",
        "Um filho que foi soldado e não escreve há três anos",
        ["o linho e a dobra certa", "as regras de quem pode falar com a família real", "o filho soldado"],
        {"admira": "quem cumpre a hora e não inventa moda", "teme": "uma palavra que custe o pão de outra"},
        "Amarra o avental duas vezes, a segunda mais forte que a primeira",
        ["fio branco largo na têmpora direita", "um calo velho no polegar de tanto puxar lençol"],
    ),
    sheet(
        "npc_nessa", "Nessa",
        {"year": 422, "season": "primavera", "day": 19},
        "Vinte e oito anos, rosto oval, olhos verdes-escuros, boca larga que segura o sorriso no canto; cabelo castanho-avermelhado solto num rabo baixo, pescoço longo e já corado",
        "1,70 m, corpo cheio sem ser alto, ombros redondos, cintura funda, quadril largo; seios cheios e pesados, que o corpete aberto não achata e vão para a frente quando ela se curva",
        "Pele clara com sardas miúdas no colo, quente; ventre macio; pelos castanho-avermelhados, macios",
        {
            "shape": "cheios e pesados, redondos na base, que se separam um pouco quando ela se curva",
            "size": "cheios para o corpete de criada: cada um passa da mão aberta e puxa o linho para a frente no meio da reverência",
            "areolae": "largas, uns 5 cm, rosa-amarronzadas, um tom mais escuras que a pele clara do colo",
            "nipples": "médios, uns 1 cm, rosa-amarronzados como as aréolas; bico largo e macio em repouso; quando o decote abre no frio, a aréola franze e o bico endurece, marcando a borda do linho; sensíveis ao ar e ao olhar, e a cor do pescoço sobe junto",
        },
        "vestido de lã verde-musgo de criada, corpete com o primeiro botão aberto, avental frouxo, sem touca",
        "Gosta de ser olhada e finge que o botão aberto foi acidente; no serviço é lenta de propósito quando o olhar vale a pena",
        "Macia e arrastada, como quem tem tempo",
        "Criada da rouparia há seis anos; veio de uma vila do rio e aprendeu depressa o que um decote faz num corredor de homens",
        "Ser vista por alguém que não desvie, nem que seja um minuto no corredor",
        "Um noivo na vila que ela deixou sem se despedir",
        ["o botão que abre sozinho", "os homens do corredor", "a vila do rio"],
        {"admira": "quem olha e não pede desculpa", "teme": "voltar para a vila e para o noivo"},
        "O primeiro botão do corpete está sempre aberto, e ela só fecha quando entra gente de fora da copa",
        ["sardas miúdas no colo", "um brinco de latão só na orelha esquerda"],
    ),
]

for s in maids:
    p = root / f"_{s['id']}.json"
    p.write_text(json.dumps(s, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    line = f'op create {s["id"]} --from {p.as_posix()}'
    r = subprocess.run(["python", "-m", "engine", "turn", "add", "don_asura"], input=line + "\n", text=True, encoding="utf-8")
    print("---", s["id"], r.returncode)
