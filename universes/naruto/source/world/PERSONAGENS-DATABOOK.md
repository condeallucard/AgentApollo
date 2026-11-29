# PERSONAGENS — A FOTOGRAFIA DO DATABOOK POR ERA `[23/09/2026]`

> **UMA LINHA POR PESSOA POR DATABOOK.** Os campos saíram das CHARACTER
> FILES do DB1, DB2 e DB4 (partes 1, 2 e mini) traduzidos no
> Narutoversity (`narutoversity.wordpress.com/databooks-and-fanbooks/`).
> Entra o DADO — idade, posto, medida, missões, os oito números, e as
> frases curtas de perfil como o databook as escreve. A prosa fica lá.
>
> ⚠️ **PERSONAGEM MUDA COM A HISTÓRIA (pedido do jogador).** Por isso não
> há "a ficha do Neji": há o Neji de cada era.
>   DB1 · ano 0 ....... a Parte I começando (a geração com 12)
>   DB2 · ano ~1 ...... a Parte I terminando (a geração com 13-14)
>   DB3 · Shippuden ... a Parte II (a geração com 16-17). ⚠️ É A ERA DA
>                       CAMPANHA. [23/09/2026] Lido do scan em ESPANHOL
>                       (Hiden Sha no Sho, ed. Planeta), 72 fichas. Os
>                       campos de texto vêm TRADUZIDOS para o português
>                       (as outras eras ficam no inglês do Narutoversity).
>                       Os oito números saíram do RADAR da página, MEDIDO
>                       por script (raio do vértice contra o disco do
>                       molde) — conferido contra o DB2 em 7 pessoas
>                       que não mudaram (Jiraiya, Tsunade, Gai, Kakashi,
>                       Asuma, Kabuto, Iruka): 56 valores idênticos.
>                       ⚠️ Três eixos ficaram no meio do caminho e foram
>                       pela mediana de três medidas: Naruto vigor 5,
>                       Chōji vigor 3,5, Lee ninjutsu 0,5.
>                       Radar "?" NO LIVRO (não é buraco daqui): Kushina,
>                       Madara, Konan, Zetsu, Danzō, Yugito, Pain,
>                       Suigetsu, Minato.
>   DB4 · fim da série  a guerra; `†` = idade na morte. SEM os oito números.
>
> **COMO O SISTEMA USA — e é a razão do arquivo:**
>   ① PISO DE CANÔNICO. Os números 1–5 viram a escala 1–20 da 32
>     MULTIPLICANDO por 4. INTELIGÊNCIA, FORÇA e VELOCIDADE do databook
>     são atributos da 32; a ficha do NPC na campanha NÃO fica abaixo da
>     última fotografia anterior à era dela. O `check_save` acusa.
>     Ninjutsu, Taijutsu, Genjutsu, Stamina e Selos NÃO viram atributo
>     (a 32 [v3.0] os fez domínio ou os cortou): informam o domínio, sem
>     conversão automática.
>   ② O NÚMERO DE SHIPPUDEN ~~É DA MESA, ACIMA DO PISO~~ AGORA TEM
>     FOTOGRAFIA: o DB3. [23/09/2026] Ele passa a ser o piso de quem tem
>     radar nele; quem não tem continua com o DB2 por baixo, e o que
>     fica acima do piso segue sendo decisão do jogador.
>   ③ PESSOA, NÃO FUNÇÃO (45-C-4 ③). Personalidade, comida, o que não
>     come, palavra favorita, interesses e com quem quer lutar são as
>     particularidades canônicas: o DM as usa em vez de inventar.
>   ④ POSTO É TÍTULO (CAN-29). A coluna posto diz o título NAQUELA era;
>     ela não mede poder e não se converte em número.
>
> ⚠️ ERRO DO SITE, EXCLUÍDO: a entrada do DB4 rotulada "Tsunade (Fifth
> Hokage)" diz nascimento em 10/11, 1,86 m e morte aos 35 — contradiz o
> DB2 (2/8, 1,63 m) e a obra (ela vive). É rótulo trocado na tradução.
>
> **COMO SE CONSULTA:** `grep -i neji world/PERSONAGENS-DATABOOK.md`.
> Nunca carrega em cena inteiro (SISTEMA §4).

```
FORMATO (legível por máquina — não mude a ordem das colunas):
  PESSOA │ nome │ fonte · era │ idade │ vila │ nascimento │ sangue │ altura │
  peso │ posto │ saiu da Academia com │ chūnin com │ missões D C B A S │
  nin/tai/gen/int/for/vel/sta/selos (1–5) │ especialidade │ personalidade │
  comida │ não come │ palavra │ interesses │ quer lutar com

PESSOA │ A (Fourth Raikage) │ DB4 · fim da série │ 47 │ Kumogakure │ June 1 │ A │ 198.2 cm │ 101.1 kg │ Raikage │ — │ — │ — │ — │ — │ Spoilt, impetuous/unruly │ — │ — │ — │ — │ —
PESSOA │ A (Third Raikage) │ DB4 · fim da série │ ?† │ Kumogakure │ August 1 │ O │ 205 cm │ 105.1 kg │ Raikage │ — │ — │ — │ — │ — │ Warmhearted, tough │ — │ — │ — │ — │ —
PESSOA │ Abumi Zaku │ DB1 · ano 0 │ 14 │ Otogakure │ September 14 │ AB │ 157.3 cm │ 49 kg │ — │ — │ — │ D23 C12 B0 A0 S0 │ 3.5/2/2/1/1/2.5/1/1 │ Decapitating Airwaves │ Want to attract attention, loyal │ — │ — │ — │ — │ —
PESSOA │ Aburame Muta │ DB4 · fim da série │ 24 │ Konohagakure │ — │ — │ — │ — │ Special Jounin │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Aburame Shibi │ DB2 · ano ~1 │ 39 │ Konohagakure │ September 7 │ A │ 181.3 cm │ 68.9 kg │ Jounin │ — │ — │ — │ — │ — │ Silent │ — │ — │ Even the soul of an insect has 5 parts. │ — │ —
PESSOA │ Aburame Shino │ DB2 · ano ~1 │ 13 │ Konohagakure │ January 23 │ — │ — │ — │ Genin │ — │ — │ D7 C5 B0 A0 S0 │ 3.5/1.5/2/3.5/1.5/2/2.5/2 │ — │ Strict, secretive, poker faced │ Wildgrass salad, white gourd-melon │ — │ Trump card │ Insect watching (ecology research) │ A strong person
PESSOA │ Aburame Shino │ DB3 · Shippuden │ 16 │ Konohagakure │ 23 de janeiro │ AB │ 175.1 cm │ 56.6 kg │ Chuunin │ 12 │ 14 │ D17 C17 B9 A1 S0 │ 4/1.5/2/4/1.5/3/3/2 │ — │ Rígido, misterioso, cara de pôquer │ Salada silvestre, abóbora-branca │ As de cheiro forte │ Triunfo │ Observar insetos (estudar seus hábitos) │ Oponentes fortes
PESSOA │ Aburame Tatsuma │ DB4 · fim da série │ 21 │ Konohagakure │ — │ — │ — │ — │ Anbu │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Agara │ DB4 · fim da série │ 22 │ — │ — │ — │ — │ — │ Chuunin │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Akamaru │ DB2 · ano ~1 │ 4 │ — │ July 7 │ ? │ 29.1 cm │ 5.3 kg │ — │ — │ — │ — │ — │ — │ [Missing] │ — │ — │ — │ — │ —
PESSOA │ Akamaru │ DB3 · Shippuden │ 7 │ Konohagakure │ 7 de julho │ ? │ 127.2 cm │ 80.5 kg │ — │ — │ — │ — │ — │ — │ Ativo, abnegado │ Ração especial feita pelo Kiba │ — │ — │ Passear com o Kiba │ Kuromaru
PESSOA │ Akimichi Chouji │ DB1 · ano 0 │ 12 │ Konohagakure │ May 1 │ B │ 150.6 cm │ 62 kg │ Genin │ 12 │ — │ D6 C2 B0 A0 S0 │ 3/2/0.5/0.5/3/1/2/1 │ — │ Glutton, easygoing │ Korean barbecue, snack pastries │ Inedible things │ Meat │ Buying (and immediately consuming) sweets │ When out of food, anyone is OK
PESSOA │ Akimichi Chouji │ DB2 · ano ~1 │ 13 │ Konohagakure │ May 1 │ B │ 156.3 cm │ 69.3 kg │ Genin │ 12 │ – │ D8 C3 B0 A1 S0 │ 3.5/2/0.5/1/3.5/1/2.5/1.5 │ — │ Gourmet, optimist │ Roasted ribs, biscuits │ Inedible stuff │ — │ Buying treats │ If food is compensation, anyone is ok!
PESSOA │ Akimichi Chouji │ DB3 · Shippuden │ 16 │ Konohagakure │ 1 de maio │ B │ 172.3 cm │ 87.5 kg │ Chuunin │ 12 │ 14 │ D17 C13 B6 A3 S0 │ 3.5/3/1/2/4.5/2/3.5/1 │ — │ Glutão, despreocupado │ Carne na brasa, petiscos │ Coisas não comestíveis │ Carne │ Comprar petiscos e comê-los na hora │ Qualquer um, desde que pague em comida
PESSOA │ Akimichi Chouza │ DB2 · ano ~1 │ 38 │ Konohagakure │ April 22 │ B │ 183 cm │ 120.1 kg │ Jounin │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Akimichi Doutou │ DB4 · fim da série │ 29† │ Konohagakure │ — │ — │ — │ — │ Jounin │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Akimichi Torifu │ DB4 · fim da série │ 30 │ Konohagakure │ — │ — │ — │ — │ Jounin │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Asura │ DB4 · fim da série │ ? │ — │ June 8 │ — │ — │ — │ — │ — │ — │ — │ — │ — │ Hardworking, cooperative │ — │ — │ — │ — │ —
PESSOA │ Baki │ DB1 · ano 0 │ 30 │ Sunagakure │ July 4 │ A │ 188.2 cm │ 80 kg │ Jounin │ 8 │ 12 │ D116 C210 B251 A106 S11 │ 4/3.5/3.5/3.5/4/4.5/2.5/4 │ Wind Blade │ Loyal and concerned │ Nattô │ Horse Meat │ Stay firm, strong and correct │ Hot spring sand bath │ —
PESSOA │ Baki │ DB3 · Shippuden │ 34 │ Sunagakure │ 4 de julho │ A │ 188.2 cm │ 80.0 kg │ Jounin │ — │ — │ — │ — │ — │ Leal, apreensivo │ Tofu seco │ — │ — │ — │ —
PESSOA │ Biwa Juuzou │ DB4 · fim da série │ 31† │ Kirigakure │ — │ — │ — │ — │ Seven Shinobi Swordsmen │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Chefe-ninja de Kumo (incidente Hyūga) │ DB1 · ano 0 │ 42 │ Kumogakure │ April 2 │ O │ 177 cm │ 70 kg │ Head Ninja │ — │ — │ — │ — │ — │ Confident, authoritarian │ — │ — │ — │ — │ —
PESSOA │ Chiriku │ DB3 · Shippuden │ 31 │ Templo do Fogo │ 1 de julho │ A │ 179.0 cm │ 59.1 kg │ — │ — │ — │ — │ — │ — │ Austero │ — │ — │ — │ — │ Sarutobi Asuma
PESSOA │ Chiyo │ DB3 · Shippuden │ 73 │ Sunagakure │ 15 de outubro │ B │ 149.1 cm │ 39.1 kg │ — │ ? │ ? │ D? C? B? A? S? │ 5/4.5/3.5/5/3.5/4/2/4.5 │ — │ Apressada, divertida │ Legumes, batatas │ Sashimi │ Cão velho │ Fingir-se de morta, fazer-se de boba, pescar │ O Canino Branco da Folha
PESSOA │ Chuukichi │ DB4 · fim da série │ ?† │ Kirigakure │ July 2 │ AB │ 186.0 cm │ 86.5 kg │ Jounin │ — │ — │ — │ — │ — │ Hasty/rash/impatient, extremely cautious nature │ — │ — │ — │ — │ —
PESSOA │ Deidara │ DB3 · Shippuden │ 19 │ Iwagakure │ 5 de maio │ AB │ 166.0 cm │ 50.8 kg │ — │ ? │ ? │ D4 C27 B35 A13 S3 │ 5/3.5/3.5/4.5/3.5/4.5/4/3.5 │ — │ Orgulhoso, belicoso │ Oden explosivo │ Arroz misturado com outros ingredientes │ A arte é uma explosão │ Fabricar explosivos │ Uchiha Itachi
PESSOA │ Demon Brothers │ DB1 · ano 0 │ 25 │ Kirigakure │ June 6 │ B │ 178 cm │ 73.6 kg │ — │ 12 │ 18 │ D71 C196 B45 A1 S0 │ — │ — │ Impatient, violent │ — │ — │ — │ — │ —
PESSOA │ Dodai │ DB4 · fim da série │ 54 │ Kumogakure │ October 23 │ O │ 176.5 cm │ 78.9 kg │ Jounin │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Ebisu │ DB1 · ano 0 │ 28 │ Konohagakure │ March 8 │ A │ 181.4 cm │ 67.5 kg │ Special Jounin │ 10 │ 12 │ D98 C284 B115 A1 S0 │ 4/3.5/3.5/4.5/1/2/2/4.5 │ — │ Arrogant and secret pervert │ Kamaboko, cooked crab │ Any meal with carrots │ Elite │ Raising elite ninjas │ Other personal teachers
PESSOA │ Ebisu │ DB3 · Shippuden │ 32 │ Konohagakure │ 8 de março │ A │ 181.4 cm │ 67.5 kg │ POSTO? │ — │ — │ — │ — │ — │ Seguro de si, pervertido │ — │ — │ — │ Educar a futura elite │ —
PESSOA │ Ebizou │ DB3 · Shippuden │ 72 │ Sunagakure │ 6 de janeiro │ B │ 158.0 cm │ 45.0 kg │ — │ — │ — │ — │ — │ — │ Otimista, apático │ — │ — │ — │ Pescar (em lago) │ —
PESSOA │ Fusou │ DB4 · fim da série │ 28† │ Amegakure │ — │ — │ — │ — │ Full-time housewife │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Fuu │ DB4 · fim da série │ ?† │ Takigakure │ August 8 │ B │ 160.0 cm │ 47.4 kg │ — │ — │ — │ — │ — │ — │ Cheerful, frivolous │ — │ — │ — │ — │ —
PESSOA │ Gaara │ DB2 · ano ~1 │ 13 │ Sunagakure │ February 19 │ AB │ 148.1 cm │ 40.2 kg │ Genin │ 12 │ – │ D? C9 B1 A1 S1 │ 4.5/2/2.5/3.5/2/3/5/4 │ — │ Cold, egotistic │ Gizzards, roasted ribs │ — │ Self love │ Combat │ —
PESSOA │ Gaara │ DB3 · Shippuden │ 16 │ Sunagakure │ 19 de janeiro │ AB │ 166.1 cm │ 50.9 kg │ Kazekage │ 12 │ 14 │ D0 C9 B8 A14 S3 │ 5/2/3.5/4/2.5/3/5/4 │ — │ Sereno, intrépido │ Moela de frango, língua de vitela │ Gelatina de feijão doce, castanhas confeitadas │ Caridade, futuro │ Cultivar cactos │ Qualquer um, se for para proteger a vila
PESSOA │ Gari │ DB4 · fim da série │ ?† │ Iwagakure │ August 8 │ AB │ 173.6 cm │ 55.5 kg │ Jounin │ — │ — │ — │ — │ — │ Difficult/bad-tempered/crusty │ — │ — │ — │ — │ —
PESSOA │ Gekkou Hayate │ DB1 · ano 0 │ 23 │ Konohagakure │ Nov 2 │ AB │ 175 cm │ 58 kg │ Special Jounin │ 12 │ 13 │ D66 C83 B407 A96 S0 │ 4/3/3.5/3.5/2/3/2/3.5 │ Dance of the Crescent Moon │ Individualist, gentle │ — │ — │ — │ — │ —
PESSOA │ Genji │ DB4 · fim da série │ 90 │ Kirigakure │ — │ — │ — │ — │ Chief Elder │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Go-Ikenban (conselho) │ DB1 · ano 0 │ 68 │ Konohagakure │ September 1 │ A │ 153 cm │ 46.3 kg │ — │ — │ — │ — │ — │ — │ Collectivist, modest │ Umeboshi, Iced noodles with mixed [vegetables] │ Yoghurt │ — │ — │ —
PESSOA │ Gonbee │ DB4 · fim da série │ 42 │ Kirigakure │ — │ — │ — │ — │ Jounin │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Hagane Kotetsu │ DB3 · Shippuden │ 28 │ Konohagakure │ 21 de julho │ B │ 167.5 cm │ 52.3 kg │ Chuunin │ — │ — │ — │ — │ — │ Muito curioso │ — │ — │ — │ — │ Kamizuki Izumo
PESSOA │ Haku │ DB1 · ano 0 │ 15 │ Kirigakure │ January 9 │ O │ 155.9 cm │ 43.2 kg │ — │ — │ — │ — │ 3.5/1/1/4/1.5/4/2/4 │ — │ Kind, sincere and dedicated │ — │ — │ — │ — │ —
PESSOA │ Hanzou │ DB3 · Shippuden │ ?† │ Amegakure │ 2 de dezembro │ A │ 177.0 cm │ 58.6 kg │ — │ — │ — │ — │ — │ — │ Seguro de si, cauteloso │ — │ — │ Homem precavido vale por dois │ — │ —
PESSOA │ Haruno Sakura │ DB1 · ano 0 │ 12 │ Konohagakure │ March 28 │ O │ 148.5 cm │ 35.4 kg │ Genin │ 12 │ – │ D7 C1 B0 A0 S0 │ 1.5/1/3/3.5/1/1/1/4 │ No specialty │ Stubborn, well-educated │ Red bean meatball sweet soup │ Spicy food │ A lifetime full of love! │ Riddles, memorization │ Yamanaka Ino
PESSOA │ Haruno Sakura │ DB2 · ano ~1 │ 13 │ Konohagakure │ March 28 │ O │ 150.1 cm │ 35.9 kg │ Genin │ 12 │ – │ D7 C1 B0 A1 S0 │ 2/1/3.5/4/1/1/1.5/4 │ — │ Perfect student, bratty (does things her own way) │ Shaved ice with fruit, green plum pickles │ Spicy food │ Courage │ Quizzes, writing diary │ —
PESSOA │ Haruno Sakura │ DB3 · Shippuden │ 16 │ Konohagakure │ 28 de março │ O │ 161.0 cm │ 45.4 kg │ Chuunin │ 12 │ 14 │ D12 C9 B6 A7 S0 │ 3/3/3.5/4/3/3/2.5/4 │ — │ Estudiosa, voluntariosa │ Anmitsu, umeboshi │ Comida muito apimentada │ Coragem │ Charadas, jogos de memória │ Yamanaka Ino
PESSOA │ Hatake Kakashi │ DB2 · ano ~1 │ 27 │ Konohagakure │ September 15 │ O │ 181cm │ 67.5kg │ Jounin │ — │ — │ D197 C189 B414 A277 S39 │ 5/4.5/4/5/3.5/4.5/3/5 │ — │ Easygoing, laidback and calm │ Boiled mackerel, eggplant │ Fried food, sweets │ — │ — │ Fourth Hokage
PESSOA │ Hatake Kakashi │ DB3 · Shippuden │ 30 │ Konohagakure │ 15 de setembro │ O │ 181.0 cm │ 67.5 kg │ Jounin │ 5 │ 6 │ D197 C190 B414 A298 S42 │ 5/4.5/4/5/3.5/4.5/3/5 │ — │ Despreocupado, sereno │ Sanma grelhado, sopa de missô com berinjela │ Tempurá, doces │ Trabalho em equipe │ Leitura (a coleção Icha Icha) │ O Quarto Hokage
PESSOA │ Heki │ DB4 · fim da série │ 37 │ Kirigakure │ — │ — │ — │ — │ Jounin │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Hidan │ DB3 · Shippuden │ 22 │ Yugakure │ 2 de abril │ B │ 177.1 cm │ 56.8 kg │ — │ ? │ ? │ D? C? B? A? S? │ 3/3/3.5/4/3/3/2.5/4 │ — │ Seguro de si, egoísta │ Costela de porco │ Verduras em geral, pratos vegetarianos │ Massacre │ Pregar o jashinismo │ Pagãos
PESSOA │ Hoozuki Mangetsu │ DB4 · fim da série │ ?† │ Kirigakure │ February 15 │ AB │ 172.0 cm │ 54.7 kg │ Jounin │ — │ — │ — │ — │ — │ Genius │ — │ — │ — │ — │ —
PESSOA │ Hoozuki Suigetsu │ DB3 · Shippuden │ 16 │ Kirigakure │ 18 de fevereiro │ ? │ 177.4 cm │ 57.0 kg │ — │ ? │ ? │ D2 C33 B40 A13 S4 │ — │ — │ Belicoso │ Iogurte, gelatina de beber │ Tiras de lula seca │ O aluno supera o mestre │ Cuidar das espadas favoritas │ Hoshigaki Kisame, os Sete Espadachins
PESSOA │ Hoshigaki Kisame │ DB2 · ano ~1 │ 29 │ Kirigakure │ March 18 │ AB │ 195 cm │ 83.1 kg │ — │ 10 │ ? │ D3 C68 B154 A78 S29 │ — │ — │ Brutal, battle-loving │ — │ — │ Survival of the Fittest │ — │ Anyone
PESSOA │ Hoshigaki Kisame │ DB3 · Shippuden │ 32 │ Kirigakure │ 18 de março │ AB │ 195.0 cm │ 83.1 kg │ — │ 10 │ ? │ D3 C68 B154 A78 S29 │ 4.5/4.5/2.5/3.5/5/4/5/3.5 │ — │ Sanguinário, belicoso │ Lagostim, caranguejo │ Barbatana de tubarão │ Os fortes comem os fracos │ Cuidar da Samehada │ Qualquer um
PESSOA │ Hyuuga Hanabi │ DB1 · ano 0 │ 7 │ Konohagakure │ March 27 │ A │ 132.4 cm │ 28.9 kg │ — │ — │ — │ — │ — │ — │ — │ Bananas, milk │ Mitsuba (Japanese Honeywort) │ — │ Training with her father │ —
PESSOA │ Hyuuga Hiashi │ DB1 · ano 0 │ 41 │ Konohagakure │ January 8 │ B │ 176.5 cm │ 66.4 kg │ — │ — │ — │ — │ 3.5/4.5/2/3/3.5/4/4/5 │ — │ — │ Vegetable tempura │ Cheese, egg dishes │ — │ — │ —
PESSOA │ Hyuuga Hiashi │ DB2 · ano ~1 │ 42 │ Konohagakure │ January 8 │ B │ 176.5cm │ 66.4 kg │ — │ — │ — │ — │ 3.5/5/2/3/3.5/4/4/5 │ — │ Strict, loyal, honest │ — │ — │ Unshakeable and Indomitable │ Go, Calligraphy │ —
PESSOA │ Hyuuga Hinata │ DB1 · ano 0 │ 12 │ Konohagakure │ December 27 │ A │ 147.cm │ 37.9 kg │ Genin │ — │ — │ D5 C3 B0 A0 S0 │ 1.5/2.5/1/2.5/1/2/1.5/2 │ — │ Shy, withdrawn │ Hors d’oeuvres, cinnamon rolls │ Crab, prawn │ — │ Pressed flowers │ —
PESSOA │ Hyuuga Hinata │ DB2 · ano ~1 │ 13 │ Konohagakure │ December 27 │ A │ 148.3 cm │ 38.2 kg │ Genin │ 12 │ – │ D5 C3 B0 A0 S0 │ 1.5/3/1/3/1/2/1.5/2 │ — │ Shy, withdrawn │ Soft bean-jam, cinnamon Rolls │ Crab, prawn │ Self-confidence │ Pressed flowers │ —
PESSOA │ Hyuuga Hinata │ DB3 · Shippuden │ 16 │ Konohagakure │ 27 de dezembro │ A │ 160.0 cm │ 45.0 kg │ Chuunin │ 12 │ 14 │ D10 C14 B8 A1 S0 │ 3/3.5/2.5/3.5/1.5/2.5/2/3 │ — │ Tímida, envergonhada │ Zenzai (sopa de feijão azuki), rolinho de canela │ Caranguejo, camarão │ Autoconfiança │ Flores secas │ Hyuuga Neji
PESSOA │ Hyuuga Hizashi │ DB1 · ano 0 │ 32† │ Konohagakure │ January 8 │ B │ 176.5 cm │ 66.3 kg │ Jounin │ — │ — │ — │ 3.5/4.5/2/3/4/4/4/5 │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Hyuuga Hoheto │ DB4 · fim da série │ 29 │ Konohagakure │ — │ — │ — │ — │ Jounin │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Hyuuga Iroha │ DB4 · fim da série │ 27 │ Konohagakure │ — │ — │ — │ — │ Jounin │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Hyuuga Kou │ DB4 · fim da série │ 20 │ Konohagakure │ — │ — │ — │ — │ Jounin │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Hyuuga Neji │ DB2 · ano ~1 │ 14 │ Konohagakure │ July 3 │ O │ 160.1 cm │ 46.8 kg │ Genin │ 12 │ – │ D22 C12 B0 A1 S0 │ 3.5/4.5/2/3/2.5/4/2.5/3 │ — │ Cook, realistic │ Herring noodles │ Pumpkins │ Progress (take flight) │ Meditation │ —
PESSOA │ Hyuuga Neji │ DB3 · Shippuden │ 17 │ Konohagakure │ 3 de julho │ O │ 172.1 cm │ 54.8 kg │ Jounin │ 12 │ 15 │ D22 C12 B0 A1 S0 │ 4/4.5/2/3/2.5/4.5/3.5/3 │ — │ Frio, realista │ Soba com arenque │ Abóbora │ Progresso │ Meditação │ Uzumaki Naruto
PESSOA │ Hyuuga Tokuma │ DB4 · fim da série │ 25 │ Konohagakure │ — │ — │ — │ — │ Special Jounin │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Indra │ DB4 · fim da série │ ? │ — │ January 4 │ — │ — │ — │ — │ — │ — │ — │ — │ — │ Individualism │ — │ — │ — │ — │ —
PESSOA │ Inuzuka Gaku │ DB4 · fim da série │ 31 │ Konohagakure │ — │ — │ — │ — │ Jounin │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Inuzuka Hana │ DB2 · ano ~1 │ 18 │ Konohagakure │ April 13 │ O │ 170.3 cm │ 52.5 kg │ Chuunin │ — │ — │ — │ — │ — │ Researches greatly, loves her brother and dogs │ Meatballs │ — │ — │ — │ —
PESSOA │ Inuzuka Hana │ DB4 · fim da série │ 21 │ Konohagakure │ — │ — │ — │ — │ Chuunin │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Inuzuka Kiba │ DB1 · ano 0 │ 12 │ Konohagakure │ July 7 │ B │ 151.2 cm │ 43.4 kg │ Genin │ 12 │ — │ D5 C3 B0 A0 S0 │ 1.5/2.5/0.5/1/2.5/3.5/1.5/1.5 │ — │ Enterprising, impatient, wild │ Beef, cartilage │ Soft foods │ Akamaru │ Going for a walk with Akamaru │ Uzumaki Naruto
PESSOA │ Inuzuka Kiba │ DB2 · ano ~1 │ 13 │ Konohagakure │ July 7 │ — │ — │ — │ Genin │ — │ – │ — │ 2.5/2.5/0.5/1.5/3/4/2/1.5 │ — │ Active, quick-tempered, wild │ Beef Jerky, cartilage │ Unchewable food │ Akamaru │ Strolling with Akamaru │ Uzumaki Naruto
PESSOA │ Inuzuka Kiba │ DB3 · Shippuden │ 16 │ Konohagakure │ 7 de julho │ B │ 169.1 cm │ 52.5 kg │ Chuunin │ 12 │ 14 │ D21 C19 B8 A2 S0 │ 3.5/3/2/2/3/4.5/2.5/1.5 │ — │ Ativo, impaciente, selvagem │ Tiras de carne-seca, cartilagem │ Coisas que não dá para morder │ Akamaru │ Passear com o Akamaru │ Uzumaki Naruto
PESSOA │ Inuzuka Tsume │ DB2 · ano ~1 │ 36 │ Konohagakure │ August 12 │ B │ 163 cm │ 51.5 kg │ Special Jounin │ — │ — │ — │ — │ — │ Wild, impatient │ Fried steak │ — │ — │ — │ —
PESSOA │ Inuzuka Tsume │ DB4 · fim da série │ 39 │ Konohagakure │ — │ — │ — │ — │ Special Jounin │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Ise │ DB4 · fim da série │ 34† │ Amegakure │ — │ — │ — │ — │ doctor │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Jiraiya │ DB2 · ano ~1 │ 51 │ Konohagakure │ November 11 │ B │ 191.2 cm │ 87.5 kg │ — │ 6 │ ? │ D58 C345 B684 A614 S138 │ 5/4.5/3/4.5/4.5/4.5/5/4.5 │ — │ Perverted, free │ — │ Kiwi, Gratang │ Free │ Gathering information │ —
PESSOA │ Jiraiya │ DB3 · Shippuden │ 54 │ Konohagakure │ 11 de novembro │ B │ 191.2 cm │ 87.5 kg │ — │ 6 │ ? │ D58 C345 B684 A614 S138 │ 5/4.5/3/4.5/4.5/4.5/5/4.5 │ — │ Pervertido, boêmio │ Alho aromatizado, frango empanado │ Kiwi, gratinados │ Liberdade │ Pesquisar (voyeurismo) │ Uzumaki Naruto
PESSOA │ Jiroubou │ DB2 · ano ~1 │ 14 │ Otogakure │ June 26 │ B │ 181.3 cm │ 97.3 kg │ — │ – │ – │ D20 C15 B8 A2 S1 │ 3/4/1/2.5/5/2/4/2 │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Juugo │ DB3 · Shippuden │ 18 │ — │ 1 de outubro │ AB │ 202.1 cm │ 75.8 kg │ — │ — │ — │ D0 C0 B0 A0 S0 │ — │ — │ Calmo, pusilânime, bruto │ Peixinhos, leite │ Carne de frango │ Viver com simplicidade │ Brincar com pássaros, passear pela floresta │ Ninguém (estado normal); todo mundo (impulso assassino)
PESSOA │ Kakkou │ DB2 · ano ~1 │ 27† │ Iwagakure │ July 5 │ B │ 180.3 cm │ 68.3 kg │ Jounin │ — │ — │ — │ — │ — │ Loves fighting. │ — │ — │ — │ — │ —
PESSOA │ Kakuzu │ DB3 · Shippuden │ 91 │ Takigakure │ 15 de agosto │ A │ 185.0 cm │ 63.2 kg │ — │ ? │ ? │ D? C? B? A? S? │ 5/4/3/4.5/4/4/4.5/3.5 │ — │ Impaciente, escrupuloso │ Espetinho de fígado, foie gras │ Gelatina de feijão doce │ Mais vale prevenir que remediar │ — │ Quem tiver alta recompensa pela cabeça
PESSOA │ Kakuzu │ DB4 · fim da série │ 91† │ Takigakure │ August 15 │ A │ 185.0 cm │ 63.2 kg │ — │ — │ — │ — │ — │ — │ Short tempered, methodical │ — │ — │ — │ — │ —
PESSOA │ Kamizuki Izumo │ DB3 · Shippuden │ 28 │ Konohagakure │ 25 de novembro │ A │ 169.0 cm │ 58.0 kg │ Chuunin │ — │ — │ — │ — │ — │ Asseado │ — │ — │ — │ — │ Hagane Kotetsu
PESSOA │ Kankurou │ DB2 · ano ~1 │ 15 │ Sunagakure │ May 15 │ B │ 167.0 cm │ 61.2 kg │ Genin │ — │ — │ — │ 4/2.5/2/3.5/3/2/3.5/4 │ — │ Strategist │ Hamburger (no bun) │ Spinach │ Good Opportunity, Shouldn’t Miss A Chance │ Collecting Trick Puppets │ Anyone but Gaara
PESSOA │ Kankurou │ DB3 · Shippuden │ 18 │ Sunagakure │ 15 de maio │ B │ 175.0 cm │ 61.2 kg │ Jounin │ 12 │ 16 │ D0 C9 B10 A23 S1 │ 4/3/2/3.5/3.5/2.5/4/4 │ — │ Estrategista │ Hambúrguer │ Espinafre │ Nunca deixe escapar uma boa oportunidade │ Colecionar marionetes karakuri │ Qualquer um menos o Gaara
PESSOA │ Karin │ DB3 · Shippuden │ 16 │ — │ 20 de junho │ AB │ 162.6 cm │ 45.8 kg │ — │ — │ — │ D25 C16 B7 A2 S0 │ — │ — │ Teimosa, obstinada │ Okonomiyaki │ Gyōza cozido │ A determinação de uma mulher atravessa rochas │ Colecionar perfumes │ Hoozuki Suigetsu
PESSOA │ Katou Dan │ DB2 · ano ~1 │ 27† │ Konohagakure │ December 4 │ A │ 180.2 cm │ 87.1 kg │ Jounin │ 10 │ ? │ D72 C84 B223 A168 S22 │ 4.5/3.5/3.5/4.5/3.5/4/4/4 │ — │ Thoughtful, righteous │ — │ — │ Peace │ — │ —
PESSOA │ Kidoumaru │ DB2 · ano ~1 │ 14 │ Otogakure │ December 16 │ A │ 159.2 cm │ 56.2 kg │ — │ – │ – │ D20 C15 B8 A2 S1 │ 4/2.5/1.5/4/2/3/4/4 │ — │ Calculating │ — │ — │ Game Over │ Games │ An enjoyable opponent
PESSOA │ Kie │ DB4 · fim da série │ 18† │ Amegakure │ — │ — │ — │ — │ Akatsuki │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Kimimaro │ DB2 · ano ~1 │ 15 │ Otogakure │ June 15 │ A │ 166.1 cm │ 49.8 kg │ — │ – │ – │ — │ 4/5/3/3.5/3/4.5/4.5/3 │ — │ Composed, earnest │ — │ — │ — │ — │ –
PESSOA │ Kimimaro │ DB4 · fim da série │ 15† │ Otogakure │ June 15 │ A │ 166.1 cm │ 49.8 kg │ — │ — │ — │ — │ — │ — │ Composed, earnest │ — │ — │ — │ — │ —
PESSOA │ Kin Tsuchi │ DB1 · ano 0 │ 14 │ Otogakure │ July 6 │ O │ 150 cm │ 39 kg │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Kinkaku / Ginkaku │ DB4 · fim da série │ 44† │ Kumogakure │ March 7 / April 9 │ AB │ 177.9 cm │ 78.5 kg │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Kitsuchi │ DB4 · fim da série │ 44 │ Iwagakure │ March 22 │ O │ 217 cm │ 120.5 kg │ Jounin │ — │ — │ — │ — │ — │ Careful, brave │ — │ — │ — │ — │ —
PESSOA │ Konan │ DB3 · Shippuden │ ? │ Amegakure │ 20 de fevereiro │ O │ 169.4 cm │ 45.3 kg │ — │ — │ — │ D0 C65 B161 A85 S30 │ — │ — │ Serena, indulgente │ Peixe assado │ Frituras │ Ordem │ Origami, colecionar flores secas │ Todo aquele que desafie deus
PESSOA │ Kosuke │ DB4 · fim da série │ 27† │ Kirigakure │ — │ — │ — │ — │ Anbu │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Kuriarare Kushimaru │ DB4 · fim da série │ 24† │ Kirigakure │ November 18 │ AB │ 213.0 cm │ 79.9 kg │ Jounin │ — │ — │ — │ — │ — │ Cruel │ — │ — │ — │ — │ —
PESSOA │ Kurotsuchi │ DB4 · fim da série │ 18 │ Iwagakure │ June 9 │ O │ 163.6 cm │ 47.5 kg │ Jounin │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Kurozuka │ DB4 · fim da série │ 25† │ — │ — │ — │ — │ — │ Anbu │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Mahiru │ DB2 · ano ~1 │ 24† │ Iwagakure │ June 18 │ AB │ 175.6 cm │ 59.2 kg │ Jounin │ — │ — │ — │ — │ — │ Full of hatred │ — │ — │ — │ — │ —
PESSOA │ Maito Gai │ DB2 · ano ~1 │ 27 │ Konohagakure │ January 1 │ B │ 184 cm │ 76 kg │ Jounin │ 7 │ 11 │ D86 C269 B210 A177 S20 │ 3/5/3/3/5/5/5/2.5 │ — │ Hot-blooded, romantic │ Really hot curry, curry U-dong │ There’s no such thing! │ The flower of our youth │ Repeat running, hitting the mitt(?!) │ Kakashi!
PESSOA │ Maito Gai │ DB3 · Shippuden │ 30 │ Konohagakure │ 1 de janeiro │ B │ 184.0 cm │ 76.0 kg │ Jounin │ 7 │ 11 │ D86 C270 B210 A199 S23 │ 3/5/3/3/5/5/5/2.5 │ — │ Apaixonado, chora fácil │ Curry superapimentado, udon de curry │ Nada de nada! │ Ao ataque, juventude! │ Repetições de saltos laterais, socos em manopla │ Hatake Kakashi!
PESSOA │ Matsu │ DB3 · Shippuden │ 28 │ Konohagakure │ 16 de maio │ B │ 170.0 cm │ 70.0 kg │ — │ — │ — │ — │ — │ — │ Atrapalhado │ — │ — │ Dubidubidubá │ — │ —
PESSOA │ Miru │ DB4 · fim da série │ 19† │ Kirigakure │ — │ — │ — │ — │ Cypher Division │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Mitarashi Anko │ DB1 · ano 0 │ 24 │ Konohagakure │ October 24 │ A │ 167 cm │ 45.8 kg │ Special Jounin │ — │ 12 │ D72 C86 B398 A89 S2 │ 3.5/2.5/4/2/3/3/4/3 │ — │ Playful, chill and daring │ Dango and oshiruko │ Spicy food │ Visit │ Tea │ Orochimaru
PESSOA │ Mitokado Homura │ DB3 · Shippuden │ 72 │ Konohagakure │ 8 de maio │ A │ 166.0 cm │ 55.2 kg │ Conselheiro │ — │ — │ — │ — │ — │ Autoritário, sereno │ — │ — │ — │ — │ —
PESSOA │ Mizuki │ DB1 · ano 0 │ 27 │ Konohagakure │ October 21 │ AB │ 179.4 cm │ 69.4 kg │ Chuunin │ — │ — │ — │ — │ — │ Greedy, devious │ Chirashizushi │ Ramen │ — │ — │ —
PESSOA │ Morino Ibiki │ DB3 · Shippuden │ 31 │ Konohagakure │ 20 de março │ A │ 193.5 cm │ 88.0 kg │ Special Jounin │ — │ — │ — │ — │ — │ Paciente, sádico │ — │ — │ Verdade │ — │ —
PESSOA │ Nagato │ DB3 · Shippuden │ ? │ Amegakure │ 19 de setembro │ A │ ? │ ? │ — │ — │ — │ — │ — │ — │ Inocente, tímido │ Peixe assado, cozidos de panela │ Nenhuma em especial │ Progresso │ Aprender técnicas ninja │ Qualquer um, se for para proteger os amigos
PESSOA │ Namiashi Raidou │ DB3 · Shippuden │ 35 │ Konohagakure │ 28 de agosto │ AB │ 183.0 cm │ 75.0 kg │ Special Jounin │ — │ — │ — │ — │ — │ Rigoroso, escrupuloso │ — │ — │ — │ — │ —
PESSOA │ Namikaze Minato │ DB3 · Shippuden │ ?† │ Konohagakure │ 25 de janeiro │ B │ 179.2 cm │ 66.1 kg │ Hokage │ 10 │ ? │ D122 C147 B216 A323 S39 │ — │ — │ Generoso, afável │ A comida caseira da Kushina │ Nenhuma em especial │ A sombra do fogo ilumina a vila │ Leitura (sobretudo os romances do Jiraiya) │ Jiraiya
PESSOA │ Nara Shikaku │ DB2 · ano ~1 │ 38 │ Konohagakure │ July 15 │ B │ 175.2 cm │ 59.8 kg │ Jounin │ — │ — │ — │ — │ — │ Intelligent, afraid of his wife │ — │ — │ — │ Looking after deers │ —
PESSOA │ Nara Shikaku │ DB3 · Shippuden │ 41 │ Konohagakure │ 15 de julho │ B │ 175.2 cm │ 59.8 kg │ Jounin │ — │ — │ — │ — │ — │ Inteligente, dominado pela esposa │ — │ — │ — │ — │ Nara Shikamaru (no shōgi)
PESSOA │ Nara Shikamaru │ DB2 · ano ~1 │ 13 │ Konohagakure │ September 22 │ AB │ 152.1 cm │ 42.9 kg │ Genin │ 12 │ 12 │ D8 C3 B0 A2 S0 │ 3/1.5/3/5/2/2.5/2/2.5 │ — │ Cool and calm, hates irritations │ Miso flavoured mackerel, pickled kelp │ — │ Live each day peacefully │ — │ Can’t be bothered so no-one
PESSOA │ Nara Shikamaru │ DB3 · Shippuden │ 16 │ Konohagakure │ 22 de setembro │ AB │ 170.0 cm │ 53.4 kg │ Chuunin │ 12 │ 12 │ D8 C3 B9 A19 S0 │ 3.5/2/3/5/2/2.5/3/3 │ — │ Sereno, preguiçoso │ Cavala cozida no missô, alga em vinagre │ Ovo cozido │ Viver um dia de cada vez, com calma │ Cochilar, shōgi │ Ninguém (que saco...)
PESSOA │ Nara Shikamaru │ DB4 · fim da série │ 17 │ Konohagakure │ September 22 │ AB │ 170.0 cm │ 53.4 kg │ Chuunin │ — │ — │ — │ — │ Hiden │ Composed, finds everything troublesome │ — │ — │ — │ — │ —
PESSOA │ Nara Yoshino │ DB2 · ano ~1 │ 36 │ Konohagakure │ February 24 │ A │ 161cm │ 46.2 kg │ Chuunin │ — │ — │ — │ — │ — │ Careful, into details │ — │ — │ — │ — │ —
PESSOA │ Nii Yugito │ DB3 · Shippuden │ 29 │ Kumogakure │ 24 de julho │ A │ 170.2 cm │ 50.8 kg │ Jounin │ ? │ ? │ D190 C185 B356 A260 S34 │ — │ — │ Intrépida, orgulhosa, cuida dos amigos │ Tigela de arroz com peixe cru, leite │ Coisas quentes │ Um gato tem sete vidas │ Tocar shamisen │ Qualquer um que possa prejudicar a vila
PESSOA │ Nishi │ DB3 · Shippuden │ 28 │ Konohagakure │ 11 de agosto │ A │ 180.0 cm │ 65.0 kg │ — │ — │ — │ — │ — │ — │ Direto │ — │ — │ Corte militar │ — │ —
PESSOA │ Nohara Rin │ DB2 · ano ~1 │ ? │ Konohagakure │ November 15 │ A │ ? cm │ ? kg │ Chuunin │ 9 │ 11 │ — │ 3.5/1.5/2.5/4/1/2/2.5/4 │ — │ Gentle, intellectual, devoted │ Strawberries │ Tsukudani (Seaweed/fish boiled down with soy) │ Friendship │ Collecting shells │ —
PESSOA │ Ootsutsuki Hamura │ DB4 · fim da série │ ? │ — │ August 6 │ — │ — │ — │ — │ — │ — │ — │ — │ — │ Strict/Austere │ — │ — │ — │ — │ —
PESSOA │ Orochimaru │ DB1 · ano 0 │ 50 │ — │ October 27 │ B │ 179.4 cm │ 63.9 kg │ — │ 6 │ – │ D16 C132 B521 A491 S108 │ — │ Kinjutsu │ Ambitious, cruel and egocentric │ — │ — │ — │ Making more techniques │ Third Hokage and anyone as strong as him
PESSOA │ Orochimaru │ DB2 · ano ~1 │ 51 │ Otogakure │ October 27 │ B │ 172 cm │ 57.3 kg │ — │ 6 │ – │ D16 C332 B521 A491 S108 │ — │ — │ Ambitious, cruel, egotistic │ — │ — │ — │ Developing new jutsus │ —
PESSOA │ Orochimaru │ DB3 · Shippuden │ 54 │ Otogakure │ 27 de outubro │ B │ 172.0 cm │ 57.3 kg │ — │ 6 │ ? │ D16 C332 B521 A491 S108 │ 5/3.5/5/5/3.5/4.5/3.5/5 │ — │ Ambicioso, cruel, egocêntrico │ Ovo │ Comida fria │ Aniquilação, caos │ Desenvolver técnicas novas │ Qualquer um que tenha técnicas que ele desconhece
PESSOA │ Pain (Tendou) │ DB3 · Shippuden │ ? │ Amegakure │ ? │ ? │ 176.5 cm │ 57.2 kg │ — │ ? │ ? │ D? C? B? A? S? │ — │ — │ Insensível │ Desconhecida │ Desconhecida │ Noite chuvosa e estrelada │ Desconhecido │ Uzumaki Naruto (Kyuubi)
PESSOA │ Rasa (Quarto Kazekage) │ DB2 · ano ~1 │ 40† │ Sunagakure │ March 29 │ A │ 176.5cm │ 64.1 kg │ Kazekage │ — │ — │ — │ — │ — │ Unknown │ — │ — │ — │ — │ —
PESSOA │ Rock Lee │ DB2 · ano ~1 │ 14 │ Konohagakure │ November 27 │ A │ 162.1 cm │ 47.5 kg │ Genin │ 12 │ – │ D22 C12 B0 A0 S0 │ 0.5/4/0.5/1.5/3.5/4/3/1 │ — │ Passionate, training fanatic │ Moderate curry, curry filef │ Nothing! │ — │ Striving │ Uchiha Sasuke, Hyuuga Neji, Gaara, Naruto
PESSOA │ Rock Lee │ DB3 · Shippuden │ 17 │ Konohagakure │ 27 de novembro │ A │ 172.0 cm │ 54.7 kg │ Chuunin │ 12 │ 15 │ D25 C21 B4 A10 S1 │ 0.5/4.5/1/2/4.5/4.5/3.5/1 │ — │ Fervoroso, aplicado │ Arroz com curry (meio apimentado), pilaf de curry │ Nenhuma! │ Esforço, garra, amor │ Esforçar-se │ Uchiha Sasuke, Hyuuga Neji, Gaara, Uzumaki Naruto
PESSOA │ Roushi │ DB4 · fim da série │ ?† │ Iwagakure │ June 4 │ B │ 149.0 cm │ 55.5 kg │ — │ — │ — │ — │ — │ — │ Stubborn, free and wild │ — │ — │ — │ — │ —
PESSOA │ Sai │ DB3 · Shippuden │ 17 │ Konohagakure │ 25 de novembro │ A │ 172.1 cm │ 53.3 kg │ — │ 9 │ 10 │ D? C? B? A? S? │ 4/3.5/3/3.5/3/3.5/3/4 │ — │ Honrado, submisso │ Tofu │ Dango com molho mitarashi │ Companheiro │ Desenho, caligrafia │ Hatake Kakashi
PESSOA │ Sakon/Ukon │ DB2 · ano ~1 │ 14 │ Otogakure │ June 20 │ AB │ 155.1 cm │ 45.0 kg │ — │ – │ – │ D20 C15 B8 A2 S1 │ 5/3/1/3.5/3/3/2/4 │ — │ Confident, short tempered │ — │ — │ Older brother above the younger brother │ — │ Uchiha Sasuke
PESSOA │ Samui │ DB4 · fim da série │ 29 │ Kumogakure │ January 7 │ A │ 168.0 cm │ 52.1 kg │ Jounin │ — │ — │ — │ — │ — │ Quiet, wise │ — │ — │ — │ — │ —
PESSOA │ Sarutobi Asuma │ DB2 · ano ~1 │ 28 │ Konohagakure │ October 18 │ O │ 190.8 cm │ 81.6 kg │ Jounin │ 9 │ 12 │ — │ 4.5/4.5/3.5/4.5/4/4.5/3.5/3.5 │ — │ Easygoing, blunt │ Sausages, yam soba │ Asparagus │ — │ Shougi │ Nara Shikamaru (Shougi)
PESSOA │ Sarutobi Asuma │ DB3 · Shippuden │ 31 │ Konohagakure │ 18 de outubro │ O │ 190.8 cm │ 81.6 kg │ Jounin │ 9 │ 12 │ D111 C193 B217 A178 S20 │ 4.5/4.5/3.5/4.5/4/4.5/3.5/3.5 │ — │ Otimista, brusco │ Salsichas, soba com tororo │ Aspargos │ Eu não disse nada! │ Shōgi │ Nara Shikamaru (no shōgi)
PESSOA │ Sarutobi Biwako │ DB4 · fim da série │ 55† │ Konohagakure │ — │ — │ — │ — │ Jounin │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Sarutobi Hiruzen │ DB1 · ano 0 │ 68 │ Konohagakure │ February 8 │ A │ 163.1 cm │ 50.6 kg │ Hokage │ — │ — │ — │ 5/5/5/5/3/3/3/5 │ — │ Kind, tolerant and caring │ Hijiki, sardine muffin │ Narazuke │ the true meaning │ Talking to young girls │ Older Konohamaru
PESSOA │ Sarutobi Hiruzen │ DB2 · ano ~1 │ 69† │ Konohagakure │ February 8 │ A │ 163.1 cm │ 50.6 kg │ Hokage │ — │ — │ — │ 5/5/5/5/3/3/3/5 │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Sarutobi Hiruzen │ DB3 · Shippuden │ 69† │ Konohagakure │ 8 de fevereiro │ A │ 163.1 cm │ 50.6 kg │ Hokage │ — │ — │ — │ — │ — │ Afável, tolerante, afetuoso │ Alga hijiki, almôndegas de sardinha │ — │ — │ — │ —
PESSOA │ Sarutobi Konohamaru │ DB3 · Shippuden │ 12 │ Konohagakure │ 30 de dezembro │ B │ 141.1 cm │ 36.9 kg │ Genin │ — │ — │ — │ — │ — │ Impaciente, competitivo │ — │ — │ Não há atalho para um futuro Hokage! │ — │ —
PESSOA │ Sasori │ DB3 · Shippuden │ 35 │ Sunagakure │ 8 de novembro │ AB │ 164.1 cm │ 47.3 kg │ — │ 9 │ 10 │ D? C? B? A? S? │ 5/4/4/5/3/4.5/5/4 │ — │ Cauteloso, individualista, apressado │ Não precisa comer │ Não precisa comer │ Beleza eterna │ Reformar sua coleção de marionetes │ Monzaemon, o pai da técnica de marionetes
PESSOA │ Senju Butsuma │ DB4 · fim da série │ ? │ — │ — │ AB │ 180 cm │ 71.3 kg │ — │ — │ — │ — │ — │ — │ Strict, strategist, stubborn │ — │ — │ — │ — │ —
PESSOA │ Senju Hashirama │ DB2 · ano ~1 │ ? │ Konohagakure │ ? │ ? │ 185.1cm │ 74 kg │ Hokage │ — │ — │ — │ — │ — │ Gentle, prudent │ — │ — │ — │ — │ —
PESSOA │ Senju Hashirama │ DB3 · Shippuden │ ?† │ Konohagakure │ 23 de outubro │ ? │ 185.1 cm │ 74.0 kg │ Hokage │ — │ — │ — │ — │ — │ Afável, atencioso │ Mingau de arroz com cogumelos │ Nenhuma em especial │ Terra fértil, pureza de coração │ Cultivar bonsais │ Uchiha Madara
PESSOA │ Senju Hashirama │ DB4 · fim da série │ ?† │ Konohagakure │ October 23 │ B │ 185.1 cm │ 74 kg │ Hokage │ — │ — │ — │ — │ Kekkei Genkai, Summoning, Senjutsu │ Warm, considerate, carefree and easy-going │ — │ — │ — │ — │ —
PESSOA │ Senju Itama │ DB4 · fim da série │ ?† │ — │ — │ — │ — │ — │ Senju Clan Shinobi │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Senju Kawarama │ DB4 · fim da série │ 7† │ — │ — │ — │ — │ — │ Senju Clan Shinobi │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Senju Tobirama │ DB2 · ano ~1 │ ? │ Konohagakure │ ? │ ? │ 182.3cm │ 70.5kg │ Hokage │ — │ — │ — │ — │ — │ Sturdy, zealous │ — │ — │ — │ — │ —
PESSOA │ Senju Tobirama │ DB3 · Shippuden │ ?† │ Konohagakure │ 19 de fevereiro │ ? │ 182.3 cm │ 70.5 kg │ Hokage │ — │ — │ — │ — │ — │ Audaz, apaixonado │ — │ — │ Força espiritual, física e técnica │ — │ —
PESSOA │ Shimura Danzou │ DB3 · Shippuden │ 72 │ Konohagakure │ 6 de janeiro │ AB │ 170.0 cm │ 52.7 kg │ — │ ? │ ? │ D? C? B? A? S? │ — │ — │ Ambicioso, misterioso, pertinaz │ Alga hijiki, chá de arroz integral tostado │ Warabimochi (pasta de arroz com samambaia) │ Inquebrantável │ Ver pinturas, escrever o diário │ Ninguém em especial
PESSOA │ Shin │ DB3 · Shippuden │ ?† │ Konohagakure │ 6 de setembro │ B │ 174.0 cm │ 55.4 kg │ — │ — │ — │ — │ — │ — │ Perseverante, atrapalhado │ — │ — │ — │ Ver os desenhos do Sai │ —
PESSOA │ Shiranui Genma │ DB2 · ano ~1 │ 30 │ Konohagakure │ July 7 │ A │ 181 cm │ 71 kg │ Special Jounin │ 10 │ 13 │ D185 C220 B454 A74 S2 │ 4.5/3/3/3/3/3.5/3/4 │ — │ — │ Pumpkin broth │ Spinach │ Actions speak louder than words │ Travelling │ —
PESSOA │ Shizune │ DB2 · ano ~1 │ 28 │ Konohagakure │ November 18 │ A │ 168 cm │ 49.2 kg │ Jounin │ 9 │ 13 │ — │ 4.5/2/4/4.5/2.5/4/3/5 │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Shizune │ DB3 · Shippuden │ 31 │ Konohagakure │ 18 de novembro │ A │ 168.0 cm │ 49.2 kg │ Jounin │ — │ — │ — │ — │ — │ Preocupada │ — │ — │ — │ Visitar patrimônios culturais │ —
PESSOA │ Taiseki │ DB2 · ano ~1 │ 27† │ Iwagakure │ March 10 │ O │ 189.2 cm │ 87.1kg │ Jounin │ — │ — │ — │ — │ — │ Nosy │ — │ — │ — │ — │ —
PESSOA │ Tayuya │ DB2 · ano ~1 │ 14 │ Otogakure │ February 15 │ A │ 148.2 cm │ 38.2 kg │ — │ – │ – │ D20 C15 B8 A2 S1 │ 3/2/5/3.5/1/3/3/4 │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Temari │ DB2 · ano ~1 │ 16 │ Sunagakure │ August 23 │ O │ 159.3 cm │ 44.9 kg │ Genin │ 12 │ – │ D? C9 B1 A1 S1 │ 4/2.5/1.5/3.5/3.5/2.5/2.5/3 │ — │ Bold, deep thinking │ Sweet roasted chestnuts, kenchin soup │ Squid, octopus │ A wide open landscape │ Plant watching │ Nara Shikamaru
PESSOA │ Temari │ DB3 · Shippuden │ 19 │ Sunagakure │ 23 de agosto │ O │ 165.0 cm │ 47.9 kg │ Jounin │ 12 │ 17 │ D0 C9 B12 A20 S1 │ 4/2.5/1.5/4/3.5/3/3/3 │ — │ Ousada, reflexiva │ Castanha doce amaguri, sopa kenchin │ Lula, polvo │ Panorama amplo │ Observar plantas │ Nara Shikamaru
PESSOA │ Tenten │ DB2 · ano ~1 │ 14 │ Konohagakure │ March 9 │ B │ 155.6 cm │ 43.1 kg │ Genin │ 12 │ – │ D24 C13 A0 │ 2.5/3.5/1.5/2.5/1/3.5/1.5/2 │ — │ Research Enthusiast, Busybody │ Chinese food, Sesame Dango │ Umeboshi (dried plum) │ — │ Fortune telling │ Temari, Sakura
PESSOA │ Tenten │ DB3 · Shippuden │ 17 │ Konohagakure │ 9 de março │ B │ 164.0 cm │ 47.3 kg │ Chuunin │ 12 │ 15 │ D28 C23 B3 A7 S1 │ 3/3.5/1.5/3.5/1.5/3.5/2/2 │ — │ Estudiosa, intrometida │ Nikuman, dango │ Umeboshi │ Acertar no alvo │ Adivinhação │ Temari, Haruno Sakura
PESSOA │ Tenten │ DB4 · fim da série │ 18 │ Konohagakure │ March 9 │ B │ 164 cm │ 47.3 kg │ Chuunin │ — │ — │ — │ — │ — │ Likes to research, likes to take care of others │ — │ — │ — │ — │ —
PESSOA │ Teuchi │ DB3 · Shippuden │ 47 │ Konohagakure │ 10 de agosto │ O │ 170.0 cm │ 64.0 kg │ — │ — │ — │ — │ — │ — │ Obstinado, trabalhador │ — │ — │ Artesão │ — │ —
PESSOA │ Tobi │ DB3 · Shippuden │ ? │ — │ ? │ ? │ 175.0 cm │ 55.9 kg │ — │ ? │ ? │ D? C? B? A? S? │ — │ — │ Alegre (?) │ ? │ ? │ Segredo (?) │ Escoltar o Deidara (?) │ ?
PESSOA │ Toroi │ DB4 · fim da série │ ?† │ Kumogakure │ October 6 │ O │ 183.4 cm │ 74.0 kg │ Jounin │ — │ — │ — │ — │ — │ Careful/cautious/discreet, at one's own pace │ — │ — │ — │ — │ —
PESSOA │ Tsunade │ DB2 · ano ~1 │ 51 │ Konohagakure │ August 2 │ B │ 163.1 cm │ 48.9 kg │ Hokage │ 6 │ ? │ D40 C236 B467 A418 S95 │ 5/5/3.5/5/5/3.5/4/4 │ — │ Brash, gambling addict │ Chicken breast, alcohol │ Raw liver │ Get rich quick! │ Gambling │ Uzumaki Naruto
PESSOA │ Tsunade │ DB3 · Shippuden │ 54 │ Konohagakure │ 2 de agosto │ B │ 163.1 cm │ 48.9 kg │ Hokage │ 6 │ ? │ D40 C236 B467 A418 S95 │ 5/5/3.5/5/5/3.5/4/4 │ — │ Impaciente, jogadora │ Peito de frango, álcool │ Espetinho de fígado │ Dinheiro fácil │ Apostas │ Uzumaki Naruto
PESSOA │ Uchiha Fugaku │ DB4 · fim da série │ 40† │ Konohagakure │ August 16 │ AB │ 175.3 cm │ 63.1 kg │ Jounin │ — │ — │ — │ — │ — │ Strong sense of responsibility │ — │ — │ — │ — │ —
PESSOA │ Uchiha Itachi │ DB2 · ano ~1 │ 18 │ Konohagakure │ June 9 │ AB │ 175.2 cm │ 57.1 kg │ — │ 7 │ 10 │ D53 C152 B134 A0 S1 │ — │ — │ Smart and cold │ — │ — │ — │ — │ —
PESSOA │ Uchiha Itachi │ DB3 · Shippuden │ 21 │ Konohagakure │ 9 de junho │ AB │ 178.0 cm │ 58.0 kg │ — │ 7 │ 10 │ D53 C152 B134 A0 S1 │ 5/4.5/5/5/3.5/5/2.5/5 │ — │ Preocupa-se com o irmão, abnegado │ Onigiri com alga, repolho │ Bife │ Paz │ Visitar lojas de doces │ Uchiha Sasuke
PESSOA │ Uchiha Itachi │ DB4 · fim da série │ 21† │ Konohagakure │ June 9 │ AB │ 178 cm │ 58 kg │ — │ — │ — │ — │ — │ Kekkei Genkai, Summoning │ Feelings/thoughts of younger brother, self-sacrifice. │ Sweet dumplings │ — │ — │ — │ —
PESSOA │ Uchiha Izuna │ DB3 · Shippuden │ ?† │ — │ 10 de fevereiro │ O │ 174.8 cm │ 55.9 kg │ — │ — │ — │ — │ — │ — │ Abnegado, amante da paz │ — │ — │ — │ Treinar com o irmão │ —
PESSOA │ Uchiha Kagami │ DB4 · fim da série │ 45† │ Konohagakure │ — │ — │ — │ — │ Jounin │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Uchiha Madara │ DB3 · Shippuden │ ? │ — │ 24 de dezembro │ ? │ ? │ ? │ — │ — │ — │ — │ — │ — │ Belicoso, ambicioso │ Inarizushi │ Leite │ Vencer é moleza │ Falcoaria │ Os altos comandos de Konoha
PESSOA │ Uchiha Madara │ DB4 · fim da série │ ? │ Konohagakure │ December 24 │ O │ 179.0 cm │ 71.3 kg │ — │ — │ — │ — │ — │ Kekkei Genkai, Summoning │ Belligerent, ambitious │ — │ — │ — │ — │ —
PESSOA │ Uchiha Mikoto │ DB4 · fim da série │ 35† │ Konohagakure │ — │ — │ — │ — │ Jounin │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Uchiha Obito │ DB2 · ano ~1 │ 13 │ Konohagakure │ February 10 │ O │ 154.2 cm │ 44.5 kg │ Chuunin │ 9 │ 11 │ — │ — │ — │ Thinking of his companions, likes to go at his own pace │ — │ — │ Teamwork, Companions │ — │ —
PESSOA │ Uchiha Sasuke │ DB2 · ano ~1 │ 13 │ Konohagakure │ July 23 │ AB │ 153.2 cm │ 43.5 kg │ Genin │ 12 │ – │ D7 C1 B0 A1 S0 │ 3.5/2.5/1.5/2.5/3/3.5/3/3 │ — │ Cool, full of himself │ Tomatoes, tuna rice balls │ Nato, sweet things │ Power │ Lessons, walking │ —
PESSOA │ Uchiha Sasuke │ DB3 · Shippuden │ 16 │ Konohagakure │ 23 de julho │ AB │ 168.0 cm │ 52.2 kg │ — │ 12 │ — │ D7 C1 B2 A6 S0 │ 5/3.5/4/3.5/3.5/4.5/3.5/4 │ — │ Sereno, valente │ Onigiri de bonito seco, tomate │ Nattō, doces │ Poder │ Estudar, passear │ Os altos comandos de Konoha
PESSOA │ Uchiha Sasuke │ DB4 · fim da série │ 17 │ Konohagakure │ July 23 │ AB │ 168 cm │ 52.2 kg │ — │ — │ — │ — │ — │ Kekkei Genkai, Summoning │ Cool, showing-off courage. │ — │ — │ — │ — │ —
PESSOA │ Umino Iruka │ DB2 · ano ~1 │ 23 │ Konohagakure │ April 26 │ O │ 178 cm │ 66.2 kg │ Chuunin │ 11 │ 16 │ D285 C178 B74 A12 S0 │ 3.5/?/2.5/4.5/2.5/2.5/3/4 │ — │ Warm, kind, positive │ Ninja Ramen │ Bibimpap │ Trust │ Hot spring bathing │ —
PESSOA │ Umino Iruka │ DB3 · Shippuden │ 26 │ Konohagakure │ 26 de maio │ O │ 178.0 cm │ 66.2 kg │ Chuunin │ 11 │ 16 │ D288 C183 B90 │ 3.5/3.5/2.5/4.5/2.5/2.5/3/4 │ — │ Generoso, bonachão, positivo │ Ramen do Ichiraku │ Arroz misturado com outros ingredientes │ Confiança │ Banhos termais │ Os antigos alunos
PESSOA │ Utatane Koharu │ DB3 · Shippuden │ 72 │ Konohagakure │ 1 de setembro │ A │ 153.0 cm │ 46.3 kg │ Conselheira │ — │ — │ — │ — │ — │ Coletivista, humilde │ — │ — │ — │ — │ —
PESSOA │ Uzumaki Ashina │ DB4 · fim da série │ 67† │ — │ — │ — │ — │ — │ Head of the Uzumaki Clan │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ —
PESSOA │ Uzumaki Kushina │ DB3 · Shippuden │ ? │ Konohagakure │ 10 de julho │ B │ 165.0 cm │ 47.0 kg │ — │ ? │ ? │ D? C? B? A? S? │ — │ — │ Rebelde, competitiva │ Ramen de caldo de sal │ Coisas amargas │ Nunca desistir │ Conversar, pregar peças pesadas │ Ninguém em especial
PESSOA │ Uzumaki Naruto │ DB2 · ano ~1 │ 13 │ Konohagakure │ October 10 │ B │ 147.5 cm │ 40.6 kg │ Genin │ 12 │ – │ D7 C1 B1 A2 │ 3/2/1/1.5/?/3/4/1 │ — │ Hates losing, tries to draw attention to himself. │ Ichiraku ramen, oshiruko (sweet red-bean soup) │ Raw vegetables. │ — │ Pranks, watering his plants. │ Akatsuki.
PESSOA │ Uzumaki Naruto │ DB3 · Shippuden │ 16 │ Konohagakure │ 10 de outubro │ B │ 166.0 cm │ 50.9 kg │ Genin │ 12 │ — │ D7 C1 B2 A6 S0 │ 4/3.5/2/3/3.5/3.5/5/1.5 │ — │ Competitivo, espalhafatoso │ Ramen do Ichiraku, sopa doce de feijão-vermelho │ Verduras cruas │ Porção dupla de missô e de carne │ Aprontar, regar as plantas │ Akatsuki
PESSOA │ Waraji │ DB1 · ano 0 │ 33 │ — │ April 6 │ O │ 181.4 cm │ 71.1 kg │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ — │ Anyone with blood flowing in their body
PESSOA │ Yahiko │ DB3 · Shippuden │ ?† │ Amegakure │ 20 de fevereiro │ O │ ? │ ? │ — │ — │ — │ — │ — │ — │ Cuida dos amigos, positivo │ — │ — │ — │ Pesca │ —
PESSOA │ Yakushi Kabuto │ DB2 · ano ~1 │ 20 │ Otogakure │ February 29 │ AB │ 176.2 cm │ 65 kg │ — │ 10 │ – │ D163 C28 B0 A0 S0 │ 4.5/3.5/4.5/5/3/3.5/3/5 │ — │ Calculating, cold │ Boiled mackerel, boiled sea bream │ Raw meat │ Endless changes │ — │ —
PESSOA │ Yakushi Kabuto │ DB3 · Shippuden │ 23 │ Otogakure │ 29 de fevereiro │ AB │ 177.0 cm │ 65.0 kg │ — │ 10 │ — │ D163 C28 B0 A0 S0 │ 4.5/3.5/4.5/5/3/3.5/3/5 │ — │ Calculista, desalmado │ Carapau grelhado, pargo grelhado │ Carne crua │ Caleidoscópico │ Cuidar dos bisturis │ Orochimaru, Uzumaki Naruto
PESSOA │ Yamanaka Ino │ DB2 · ano ~1 │ 13 │ Konohagakure │ September 23 │ B │ 151.2 cm │ 38.5 kg │ Genin │ 12 │ – │ D8 C3 B0 A0 S0 │ 3/1.5/1.5/2.5/1.5/2.5/2/2.5 │ — │ Bratty, outgoing │ Cherry tomatoes, pudding │ Sushi │ language pertaining to flowers (flowery language) │ Shopping │ —
PESSOA │ Yamanaka Ino │ DB3 · Shippuden │ 16 │ Konohagakure │ 23 de setembro │ B │ 162.2 cm │ 46.0 kg │ Chuunin │ 12 │ 14 │ D23 C9 B6 A2 S0 │ 3.5/1.5/3/3/2.5/2.5/2.5/2.5 │ — │ Egoísta, alegre │ Tomate-cereja, flan │ Sashimi │ A linguagem das flores │ Fazer compras │ Haruno Sakura
PESSOA │ Yamanaka Inoichi │ DB2 · ano ~1 │ 38 │ Konohagakure │ January 24 │ AB │ 180.4 cm │ 69.1 kg │ Jounin │ — │ — │ — │ — │ — │ A doting father, gentlemanly │ — │ — │ — │ Growing flowers │ —
PESSOA │ Yamashiro Aoba │ DB3 · Shippuden │ 34 │ Konohagakure │ 3 de setembro │ O │ 178.0 cm │ 66.0 kg │ Special Jounin │ — │ — │ — │ — │ — │ CDF, arrogante em casa e tímido em público │ — │ — │ Tudo corre conforme o planejado │ — │ —
PESSOA │ Yamato │ DB3 · Shippuden │ 26 │ Konohagakure │ 10 de agosto │ A │ 178.0 cm │ 58.4 kg │ Jounin │ 6 │ 6 │ D80 C176 B400 A305 S35 │ 4.5/4/3.5/4.5/3.5/4/3.5/3.5 │ — │ Cauteloso, previdente │ Castanhas │ Coisas oleosas │ Precaução nunca é demais │ Ler livros de construção │ Hatake Kakashi
PESSOA │ Yashamaru │ DB2 · ano ~1 │ 27† │ Sunagakure │ May 23 │ AB │ 170.1 cm │ 60.1 kg │ Chuunin │ 11 │ 16 │ D384 C240 B96 A14 S0 │ 3/1.5/2.5/4/3/2.5/2.5/3.5 │ — │ Devoted │ — │ — │ Love │ — │ —
PESSOA │ Yoroi Akado │ DB1 · ano 0 │ 23 │ Otogakure │ February 21 │ O │ 180 cm │ 70 kg │ — │ — │ — │ — │ — │ — │ Highly confident, keeps to himself │ Eel │ — │ — │ — │ —
PESSOA │ Yuuhi Kurenai │ DB3 · Shippuden │ 31 │ Konohagakure │ 11 de junho │ AB │ 169.1 cm │ 54.4 kg │ Jounin │ 9 │ 13 │ D152 C158 B235 A138 S14 │ 4/4/5/4/2/4/2/4.5 │ — │ Varonil, escrupulosa │ Aguardente, vodca, polvo com wasabi │ Confeitaria │ Um mundo cheio de esplendor │ Beber (álcool) no jantar │ Ninguém
PESSOA │ Yuura │ DB3 · Shippuden │ 28 │ Sunagakure │ 31 de outubro │ AB │ 173.0 cm │ 53.4 kg │ Jounin │ — │ — │ — │ — │ — │ Diligente, leal │ Orelha-marinha seca │ — │ — │ — │ —
PESSOA │ Zetsu │ DB3 · Shippuden │ ? │ — │ ? │ B │ 177.0 cm │ ? │ — │ ? │ ? │ D? C? B? A? S? │ — │ — │ Frívolo (uma metade), calculista (a outra) │ Coisas que dê para roer │ Konjac, gelatina │ Só se pode confiar em si mesmo │ Observar ninjas especiais │ Qualquer um que se possa comer
PESSOA │ Zetsu │ DB4 · fim da série │ ? │ — │ — │ B │ 177.0 cm │ — │ — │ — │ — │ — │ — │ — │ One half frivolous, the other half analytical │ — │ — │ — │ — │ —
PESSOA │ Zori │ DB1 · ano 0 │ 28 │ — │ December 1 │ A │ 172 cm │ 63 kg │ — │ — │ — │ — │ — │ — │ Loyal, addicted to gambling │ Syrup, rice with chicken and eggs │ Mussels │ — │ — │ —
```
