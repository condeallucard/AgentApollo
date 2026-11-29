# JUTSU — A TABELA DO DATABOOK `[23/09/2026]`

> **A FONTE ÚNICA DE RANK, CLASSE E USUÁRIO DE TÉCNICA CANÔNICA.** Os
> campos saíram dos JUTSU FILES dos databooks oficiais traduzidos no
> Narutoversity — DB1, DB2 e DB4, que existem em texto
> (`https://narutoversity.wordpress.com/databooks-and-fanbooks/`). O DB3
> (Shippuden) entrou em 23/09/2026 lido do scan em ESPANHOL: 114
> técnicas, fonte `DB3`. Rank, classe e usuários vêm do cabeçalho da
> página; efeito e alcance, dos selos AT·DEF·AP e CA·MA·LA acesos; o
> romaji, da aba lateral. "Ermitaña" = SENJUTSU · "Barrera de sangre" =
> KEKKEI GENKAI · "Oculta" = HIDEN · "Sellado" = fuuinjutsu. O nome em
> inglês é o de uso corrente (o livro espanhol não o traz). Kamui já
> estava (DB4) e não se duplicou.
> ⚠️ ERRO DO LIVRO, CONTORNADO: na p. 300 o título impresso repete
> "Sello de absorción de técnicas"; a aba e o texto são o Mokuton dos
> dez pilares (Hokage Shiki Jijun Jutsu), e entrou por eles.
>
> ⚠️ **ENTRA O DADO, NÃO O TEXTO.** Nome, rank, classe, tipo, efeito,
> alcance e usuários — campo, não prosa. A descrição traduzida é obra de
> terceiros e fica lá. A NOTA DE MESA de cada técnica (como narrar, o
> custo, a regra especial) continua nas seções 15 (ninjutsu), 19
> (taijutsu) e 22 (genjutsu), e o `test_regras` prova que o rank de lá é
> o desta tabela: duas listas, UMA verdade.
>
> ⚠️ **KEKKEI GENKAI · HIDEN · KEKKEI MŌRA · SENJUTSU NA COLUNA DO RANK
> NÃO É BURACO: É O RANK DELES** (regra do jogador, 14). A força é de quem
> usa — o Mokuton do Hashirama não é o do Yamato. A CD sai do EIXO de
> quem usa (33-C) e o custo, da escala do uso (14). `—` = técnica comum
> que o databook não ranqueou (a areia do Gaara, as da Katsuyu).
>
> ⚠️ **GRAFIA:** o DB1 escreve "Shinchuu Zanshu" (心中斬首); a tabela usa
> "Shinjuu", a do corpus, para a busca casar.
>
> **COMO SE USA.** Nunca carrega em cena (SISTEMA §4): consulta-se uma
> linha, `grep -i suijinheki world/JUTSU-DATABOOK.md`, ou deixa o dado
> achar: `python engine/roll.py Chakra --pc <slug> --cd-de jutsu:Suijinheki`.
>
> **CARREGA QUANDO:** nunca inteiro. **CANÔNICO:** ⬛, pela fonte.

```
FORMATO (legível por máquina — não mude a ordem das colunas):
JUTSU │ romaji │ nome em inglês │ rank │ classe │ tipo │ efeito │ alcance │ usuários │ fonte

JUTSU │ Aian Kurou │ Iron Claw │ — │ taijutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Akahigi: Hyakki no Souen │ Red Secret Technique: Performance of a Hundred Puppets │ S │ ninjutsu │ — │ ofensivo/defensivo │ todos │ Sasori │ DB3
JUTSU │ Akurobatto │ Acrobat │ A │ taijutsu │ — │ ofensivo │ curto │ Killer B │ DB4
JUTSU │ Amaterasu │ Amaterasu │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ ofensivo │ curto │ Uchiha Itachi │ DB2
JUTSU │ Asakujaku │ Morning Peacock │ A │ taijutsu │ — │ ofensivo │ curto │ Maito Gai │ DB3
JUTSU │ Baika no Jutsu │ Multi-Size Technique │ HIDEN │ ninjutsu │ hiden │ suplementar │ — │ Akimichi Chouji │ DB1
JUTSU │ Bakuton: Jiraiken │ Explosion Release: Landmine Fist │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ — │ — │ — │ DB4 mini
JUTSU │ Banshou Ten’in │ Banshou Ten’in │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ suplementar │ curto a médio │ Nagato │ DB4
JUTSU │ Bijuu Hachimaki │ Tailed Beast Eight Twists │ — │ ninjutsu │ — │ ofensivo │ todos │ Killer Bee │ DB4
JUTSU │ Bijuudama │ Tailed Beast Ball │ S │ ninjutsu │ — │ ofensivo │ todos │ Uzumaki Naruto, Killer Bee et al. │ DB4
JUTSU │ Bouchou Gudoudama │ Expansive Truth-Seeking Ball │ KEKKEI MŌRA │ ninjutsu │ kekkei mōra │ ofensivo │ todos │ Ootsutsuki Kaguya │ DB4
JUTSU │ Bubun Baika no Jutsu │ Partial Multi-Size Technique │ HIDEN │ ninjutsu │ hiden │ suplementar │ — │ Akimichi Chouji │ DB2
JUTSU │ Bunshin Daibakuha │ Clone Great Explosion │ A │ ninjutsu │ — │ ofensivo │ curto │ Uchiha Itachi │ DB2
JUTSU │ Bunshin no Jutsu │ Clone Technique │ E │ ninjutsu │ — │ suplementar │ — │ Uzumaki Naruto, Haruno Sakura, et al │ DB1
JUTSU │ Bunshin Tai Atari │ Clone Body Blow │ A │ taijutsu │ — │ ofensivo │ curto a médio │ Uzumaki Naruto │ DB2
JUTSU │ Byakugan │ White Eye │ KEKKEI GENKAI │ — │ kekkei genkai │ suplementar │ todos │ Hyuuga Neji, Hyuuga Hinata │ DB1
JUTSU │ C0 │ C0 │ HIDEN │ ninjutsu │ hiden │ ofensivo │ todos │ Deidara │ DB3
JUTSU │ Chibaku Tensei / Six Paths Chibaku Tensei │ Chibaku Tensei / Six Paths Chibaku Tensei │ KEKKEI GENKAI │ ninjutsu/fuinjutsu │ kekkei genkai │ ofensivo/suplementar │ curto a médio │ Nagato/ Naruto, Sasuke, Hagoromo, Hamura │ DB4
JUTSU │ Chidori │ One Thousand Birds │ A │ ninjutsu │ — │ ofensivo │ curto │ Uchiha Sasuke │ DB1
JUTSU │ Chidori Eisou │ Chidori Sharp Spear │ A │ ninjutsu │ — │ ofensivo │ curto a médio │ Uchiha Sasuke │ DB3
JUTSU │ Chidori Nagashi │ Chidori Current │ A │ ninjutsu │ — │ ofensivo │ curto │ Uchiha Sasuke │ DB3
JUTSU │ Chidori Senbon │ Chidori Senbon │ A │ ninjutsu │ — │ ofensivo │ curto a médio │ Uchiha Sasuke │ DB3
JUTSU │ Chikatsu Saisei no Jutsu │ Healing Resuscitation Regeneration Technique │ A │ ninjutsu │ — │ suplementar │ curto │ Medical Team │ DB2
JUTSU │ Chou Baika no Jutsu │ Super Multi-Size Technique │ HIDEN │ ninjutsu │ hiden │ suplementar │ — │ Akimichi Chouji │ DB2
JUTSU │ Chou Chouji Moudo │ Butterfly Chouji Mode │ HIDEN │ ninjutsu │ hiden │ suplementar │ — │ Akimichi Chouji │ DB4
JUTSU │ Chou Harite │ Super Open Hand Slap │ B │ taijutsu │ — │ ofensivo │ curto a médio │ Akimichi Chouji │ DB3
JUTSU │ Chou Oodama Rasengan │ Super Big Ball Rasengan │ SENJUTSU │ ninjutsu │ senjutsu │ ofensivo │ curto │ Jiraiya │ DB3
JUTSU │ Choudan Bakugeki │ Butterfly Bullet Bombing │ B │ taijutsu │ — │ ofensivo │ curto │ Akimichi Chouji │ DB2
JUTSU │ Choujuu Giga │ Super Beast Imitating Drawing │ B │ ninjutsu │ — │ ofensivo/suplementar │ todos │ Sai │ DB3
JUTSU │ Choushin Giga │ Super God Imitating Drawing │ B │ ninjutsu │ — │ ofensivo │ curto a médio │ Sai │ DB4
JUTSU │ Combi Henge │ Combination Transformation │ B │ ninjutsu │ — │ suplementar │ — │ Uzumaki Naruto, Gamabunta │ DB2
JUTSU │ Daikamaitachi no Jutsu │ Great Sickle Weasel Technique │ B │ ninjutsu │ — │ ofensivo/defensivo │ todos │ Temari │ DB2
JUTSU │ Dainamikku Entorii │ Dynamic Entry │ D │ taijutsu │ — │ ofensivo │ curto │ Might Guy │ DB2
JUTSU │ Dainamikku Maakingu │ Dynamic Marking │ — │ taijutsu │ — │ suplementar │ curto a médio │ Akamaru │ DB2
JUTSU │ Daisan no Me │ Third Eye │ — │ ninjutsu │ — │ suplementar │ — │ Gaara │ DB1
JUTSU │ Dead Bone Pulse │ Shikotsumyaku │ KEKKEI GENKAI │ — │ kekkei genkai │ suplementar │ — │ Kimimaro │ DB2
JUTSU │ Dokugiri │ Poison Mist │ B │ ninjutsu │ — │ ofensivo │ curto a médio │ Shizune │ DB2
JUTSU │ Doton Kekkai: Dorou Doumu │ Earth Release Barrier: Earth Prison Dome of Magnificent Nothingness │ B │ ninjutsu │ — │ ofensivo/suplementar │ curto a médio │ Jiroubou │ DB2
JUTSU │ Doton: Dochuu Eigyou no Jutsu │ Earth Release: Underground Projection Fish Technique │ C │ ninjutsu │ — │ suplementar │ — │ Kagari, Oboro, etc… │ DB1
JUTSU │ Doton: Dochuu Senkou │ Earth Release: Underground Submarine Voyage │ C │ ninjutsu │ — │ ofensivo/suplementar │ curto a médio │ Hoshigaki Kisame │ DB3
JUTSU │ Doton: Domu │ Earth Release: Earth Spear │ B │ ninjutsu │ — │ suplementar │ — │ Kakuzu │ DB3
JUTSU │ Doton: Doryou Dango │ Earth Release: Earth Mausoleum Dumpling │ B │ ninjutsu │ — │ ofensivo │ curto a médio │ Jiroubou │ DB2
JUTSU │ Doton: Doryuu Heki │ Earth Release: Earth Style Wall │ B │ ninjutsu │ — │ defensivo │ curto │ Third Hokage │ DB2
JUTSU │ Doton: Doryuu Katsu │ Earth Release: Earth Flow Divide │ B │ ninjutsu │ — │ ofensivo/suplementar │ todos │ Yamato │ DB3
JUTSU │ Doton: Doryuujouheki │ Earth Release: Earth Flow Rampart │ B │ ninjutsu │ — │ defensivo │ curto a médio │ Yamato │ DB3
JUTSU │ Doton: Iwayado Kuzushi │ Earth Release: Rock Lodging Destruction │ B │ ninjutsu │ — │ ofensivo │ todos │ Kakkou │ DB2
JUTSU │ Doton: Kajuugan no Jutsu │ Earth Release: Added-Weight Rock Technique │ B │ ninjutsu │ — │ ofensivo/suplementar │ curto │ Onoki │ DB4
JUTSU │ Doton: Keijuugan no Jutsu │ Earth Release: Light-Weight Rock Technique │ B │ ninjutsu │ — │ ofensivo/suplementar │ curto │ Onoki │ DB4
JUTSU │ Doton: Mogura Gakure no Jutsu │ Earth Release: Hiding Like a Mole Technique │ C │ ninjutsu │ — │ suplementar │ — │ Deidara, Tobi │ DB3
JUTSU │ Doton: Otoshibuta │ Earth Release: Dropping Lid │ — │ ninjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Doton: Shinjuu Zanshu no Jutsu │ Earth Release: Double Suicide Decapitation Technique │ D │ ninjutsu │ — │ suplementar │ curto │ Hatake Kakashi │ DB1
JUTSU │ Doton: Yomi Numa │ Earth Release: Swamp of the Underworld │ A │ ninjutsu │ — │ ofensivo │ todos │ Jiraiya │ DB2
JUTSU │ Enton: Kagutsuchi │ Blaze Release: Kagutsuchi │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ ofensivo/defensivo │ curto a médio │ Sasuke Uchiha │ DB4
JUTSU │ Erubou │ Elbow │ — │ taijutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Fushi Tensei │ Living Corpse Reincarnation │ S │ ninjutsu │ — │ suplementar │ — │ Orochimaru │ DB2
JUTSU │ Fuuin Jutsu: Genryuu Kyuu Fuujin │ Sealing Technique: Phantom Dragons Nine Consuming Seals │ S │ ninjutsu │ fuuinjutsu │ suplementar │ — │ Pain │ DB3
JUTSU │ Fuuin Jutsu: Shishi Heikou │ Sealing Technique: Lion Closed Roar │ A │ ninjutsu │ fuuinjutsu │ suplementar │ curto │ Chiyo │ DB3
JUTSU │ Fuuin Tebbeki │ Sealed Iron Wall │ B │ ninjutsu │ fuuinjutsu │ defensivo │ — │ Chiriku │ DB3
JUTSU │ Fuuinjutsu: Okutopasu Hourudo │ Sealing Technique: Octopus Hold │ B │ ninjutsu/fuinjutsu │ — │ suplementar │ curto a médio │ Killer B │ DB4
JUTSU │ Fuuja Houin │ Evil Sealing Method │ A │ fuinjutsu │ — │ suplementar │ curto │ Hatake Kakashi │ DB1
JUTSU │ Fuujutsu Kyuuin │ Sealing Technique Absorption │ — │ ninjutsu │ fuuinjutsu │ defensivo │ curto │ Pain │ DB3
JUTSU │ Fuuka Houin │ Fire Sealing Method │ B │ fuinjutsu │ — │ suplementar │ curto │ Jiraiya │ DB2
JUTSU │ Fuukoku Houin │ Dark Sealing Method │ B │ fuinjutsu │ — │ suplementar │ curto │ Sakon │ DB2
JUTSU │ Fuuton: Atsugai │ Wind Release: Pressure Damage │ B │ ninjutsu │ — │ ofensivo │ todos │ Kakuzu │ DB3
JUTSU │ Fuuton: Daitoppa │ Wind Release: Great Breakthrough │ C │ ninjutsu │ — │ ofensivo │ curto a médio │ Orochimaru │ DB1
JUTSU │ Fuuton: Kakeami / Fuuton: Oukakeami │ Wind Release: Cast Net / Wind Release: Great Cast Net │ — │ ninjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Fuuton: Kazekiri no Jutsu │ Wind Release: Wind Cutter Technique │ — │ ninjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Fuuton: Kiryuu Ranbu │ Wind Release: Air Current Wild Dance │ — │ ninjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Fuuton: Mugen Sajin Daitoppa │ Wind Release: Infinite Sand Cloud – Great Breakthrough │ — │ ninjutsu │ — │ ofensivo/defensivo │ todos │ Gaara │ DB2
JUTSU │ Fuuton: Rasen Shuriken │ Wind Release: Rasenshuriken │ S │ ninjutsu │ — │ ofensivo │ curto │ Uzumaki Naruto │ DB3
JUTSU │ Fuuton: Renkuudan │ Wind Release: Drilling Air Bullet │ — │ ninjutsu │ — │ ofensivo │ todos │ Shukaku │ DB2
JUTSU │ Fuuton: Reppuushou │ Wind Release: Gale Palm │ C │ ninjutsu │ — │ ofensivo/suplementar │ curto a médio │ Nagato │ DB3
JUTSU │ Fuuton: Sasandan │ Wind Release: Sand Buckshot │ — │ ninjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Fuuton: Shinkuugyoku / Fuuton: Shinkuu Taigyoku │ Wind Release: Vacuum Sphere / Wind Release: Vacuum Great Sphere │ B │ ninjutsu │ — │ ofensivo │ todos │ Shimura Danzou │ DB4
JUTSU │ Fuuton: Shinkuuha / Fuuton: Shinkuu Renpa │ Wind Release: Vacuum Wave / Wind Release: Vacuum Serial Wave │ B │ ninjutsu │ — │ ofensivo │ todos │ Shimura Danzou │ DB4
JUTSU │ Gama Gakure no Jutsu │ Toad Hiding Technique │ C │ ninjutsu │ — │ suplementar │ curto │ Jiraiya │ DB3
JUTSU │ Gamadaira Kageayatsuri no Jutsu │ Gamadaira Shadow Manipulation Technique │ B │ ninjutsu │ — │ suplementar │ curto │ Jiraiya │ DB3
JUTSU │ Gamadosuzan │ Toad Sword Beheading │ — │ taijutsu │ — │ ofensivo │ médio a longo │ Gamabunta │ DB2
JUTSU │ Gamayudan │ Toad Oil Bullet │ C │ ninjutsu │ — │ ofensivo/suplementar │ curto a médio │ Jiraiya │ DB3
JUTSU │ Garouga │ Fang Wolf Fang │ B │ taijutsu │ — │ ofensivo │ médio a longo │ Inuzuka Kiba │ DB2
JUTSU │ Gatenga │ Fang Rotating Fang │ HIDEN │ taijutsu │ hiden │ — │ — │ — │ DB4 mini
JUTSU │ Gedou – Rinnei Tensei no Jutsu │ Outer Path – Samsara of Heavenly Life Technique │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ suplementar │ — │ Uchiha Obito, Nagato │ DB4
JUTSU │ Geki – Konoha Kongouriki Senpuu │ Violent – Leaf Adamantine-Strength Whirlwind │ — │ taijutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Genjutsu: Sharingan │ Genjutsu: Sharingan │ KEKKEI GENKAI │ genjutsu │ kekkei genkai │ — │ — │ — │ DB4 mini
JUTSU │ Gentoushin no Jutsu │ Phantom Body Technique │ — │ ninjutsu │ — │ suplementar │ todos │ Pain │ DB3
JUTSU │ Girochin Doroppu │ Guillotine Drop │ — │ taijutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Gofuu Kekkai │ Five-Seal Barrier │ C │ ninjutsu │ — │ suplementar │ todos │ Pain │ DB3
JUTSU │ Gogyou Fuuin │ Five Elements Seal │ A │ fuinjutsu │ — │ suplementar │ curto │ Orochimaru │ DB1
JUTSU │ Gogyou Kaiin │ Five Elements Unseal │ A │ fuinjutsu │ — │ suplementar │ curto │ Jiraiya │ DB1
JUTSU │ Gojou Kibakufuda │ Mutually Multiplying Explosive Tags │ A │ ninjutsu │ — │ ofensivo │ curto │ Senju Tobirama │ DB4
JUTSU │ Gokusa Maisou │ Prison Sand Burial │ — │ ninjutsu │ — │ ofensivo │ curto a médio │ Gaara │ DB2
JUTSU │ Gudoudama │ Truth-Seeking Ball │ — │ ninjutsu │ — │ ofensivo/defensivo/suplementar │ todos │ Uzumaki Naruto, Uchiha Obito, Uchiha Madara │ DB4
JUTSU │ Gufuu Suika no Jutsu │ Tornado Water Vortex Technique │ B │ ninjutsu │ — │ ofensivo/defensivo │ curto a médio │ Uzumaki Naruto, Yamato │ DB3
JUTSU │ Gyaku Kuchiyose no Jutsu │ Reversing Summoning Technique │ — │ ninjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Haaremu no Jutsu │ Harem Technique │ A │ ninjutsu │ — │ suplementar │ — │ Uzumaki Naruto │ DB1
JUTSU │ Hachimon Tonkou no Jin │ Eight Gates Released Formation │ A │ taijutsu │ — │ suplementar │ — │ Might Guy, Might Duy │ DB4
JUTSU │ Hakke Kuuhekishou │ Eight Trigrams Vacuum Wall Palm │ KEKKEI GENKAI │ taijutsu │ kekkei genkai │ — │ — │ — │ DB4 mini
JUTSU │ Hakke Kuushou │ Eight Trigrams Vacuum Palm │ KEKKEI GENKAI │ taijutsu │ kekkei genkai │ ofensivo │ curto a médio │ Hyuuga Neji │ DB3
JUTSU │ Hakke no Fuuin Shiki │ Eight Trigrams Sealing Style │ — │ fuinjutsu │ — │ suplementar │ curto │ Fourth Hokage │ DB1
JUTSU │ Hakke Rokujuuyon Shou │ Eight Trigrams Sixty-Four Palms │ KEKKEI GENKAI │ taijutsu │ kekkei genkai │ ofensivo │ curto │ Hyuuga Neji │ DB1
JUTSU │ Hakkeshou Kaiten │ Eight Trigrams Palms Revolving Heaven │ KEKKEI GENKAI │ taijutsu │ kekkei genkai │ defensivo │ curto │ Hyuuga Neji │ DB1
JUTSU │ Hari Jizou │ Needle Jizou │ B │ ninjutsu │ — │ ofensivo/defensivo │ curto │ Jiraiya │ DB2
JUTSU │ Heddo Batto │ Headbutt │ — │ taijutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Henge no Jutsu │ Transformation Technique │ E │ ninjutsu │ — │ suplementar │ — │ Uzumaki Naruto, Iruka, et al │ DB1
JUTSU │ Henge: Kongounyoi │ Transformation: Adamantine Staff │ — │ ninjutsu │ — │ suplementar │ — │ Monkey King Enma │ DB2
JUTSU │ Hiden: Rinpungakure no Jutsu │ Secret: Hiding in Scale Powder Technique │ HIDEN │ ninjutsu │ hiden │ — │ — │ — │ DB4 mini
JUTSU │ Hien │ Flying Swallow │ B │ taijutsu │ — │ ofensivo │ curto │ Sarutobi Asuma │ DB2
JUTSU │ Hijutsu: Mushidama │ Secret Technique: Insect Sphere │ HIDEN │ ninjutsu │ hiden │ ofensivo │ todos │ Aburame Shino │ DB3
JUTSU │ Hiraijin no Jutsu │ Flying Thunder Formation Technique │ — │ ninjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Hiraishin Goshun Mawashi no Jutsu │ Flying Thunder God Mutually Instantaneous Revolving Technique │ A │ ninjutsu │ — │ suplementar │ todos │ Senju Tobirama and Namikaze Minato │ DB4
JUTSU │ Hiraishin no Jutsu │ Flying Thunder God Technique │ S │ ninjutsu │ — │ suplementar │ todos │ Fourth Hokage │ DB2
JUTSU │ Hiraishin — Ni no Dan │ Flying Thunder God — Second Step │ A │ ninjutsu │ — │ ofensivo │ curto │ Namikaze Minato │ DB4
JUTSU │ Hiraishingiri │ Flying Thunder God Slash │ B │ taijutsu │ — │ ofensivo │ curto a médio │ Senju Tobirama │ DB4
JUTSU │ Hirudora │ Daytime Tiger │ A │ taijutsu │ — │ ofensivo │ curto a médio │ Might Guy │ DB4
JUTSU │ Hiruma │ Leech Gap │ — │ taijutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Hokage Shiki Jijun Jutsu: Kakuan Nitten Suishu │ Hokage-Style Sixty-Year Technique: Sacred Strike │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ suplementar │ curto │ Yamato, Senju Hashirama │ DB3
JUTSU │ Hyouton: Hyougan Doumu │ Ice Release: Ice Rock Dome of Magnificent Nothingness │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ — │ — │ — │ DB4 mini
JUTSU │ Infuuin: Kai │ Yin Seal: Release │ S │ fuinjutsu │ — │ suplementar │ — │ Tsunade │ DB2
JUTSU │ In’yu Shoumetsu │ Yin Healing Wound Destruction │ A │ ninjutsu │ — │ suplementar │ — │ Yakushi Kabuto │ DB2
JUTSU │ Isou: Susano’o │ Majestic Attire: Susanoo │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ suplementar │ curto │ Uchiha Madara, Uchiha Sasuke │ DB4
JUTSU │ Isshi Toujin │ String Light Formation │ — │ ninjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Iwa Bunshin no Jutsu │ Rock Clone Technique │ — │ ninjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Izanagi │ Izanagi │ KEKKEI GENKAI │ genjutsu │ kekkei genkai │ defensivo │ curto a médio │ Uchiha Obito, Shimura Danzou │ DB4
JUTSU │ Izanami │ Izanami │ KEKKEI GENKAI │ genjutsu │ kekkei genkai │ suplementar │ curto │ Uchiha Itachi │ DB4
JUTSU │ Jagei Jubaku │ Striking Shadow Snake Curse │ C │ ninjutsu │ — │ ofensivo/suplementar │ curto │ Uchiha Sasuke │ DB3
JUTSU │ Jibaku Bunshin │ Self-Destructing Clone │ HIDEN │ ninjutsu │ hiden │ ofensivo/suplementar │ todos │ Deidara │ DB3
JUTSU │ Jigokudo │ Naraka Path │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ ofensivo/suplementar │ curto │ Nagato │ DB4
JUTSU │ Jigokuzuki │ Hell Stab │ B │ taijutsu │ — │ ofensivo │ curto │ A (Third) │ DB4
JUTSU │ Jigou Jubaku no In │ Self Cursing Seal │ — │ ninjutsu/fuinjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Jinjuu Combi-Henge: Soutourou │ Human Beast Combination Transformation: Double-Headed Wolf │ B │ ninjutsu │ — │ suplementar │ — │ Inuzuka Kiba, Akamaru │ DB2
JUTSU │ Jinjuu Kongou Henge — Santourou │ Human Beast Mixture Transformation – Three-Headed Wolf │ HIDEN │ ninjutsu │ hiden │ suplementar │ curto a médio │ Inuzuka Kiba │ DB4
JUTSU │ Jiongu │ Earth Grudge Fear │ HIDEN │ ninjutsu │ hiden │ suplementar │ — │ Kakuzu │ DB3
JUTSU │ Jiton: Jakuhou no Soujin │ Magnet Release: Conserving Bee Twin Blades │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ — │ — │ — │ DB4 mini
JUTSU │ Jouro Senbon │ Senbon Shower │ C │ ninjutsu │ — │ ofensivo │ médio │ Shigure │ DB1
JUTSU │ Juinjutsu │ Cursed Seal Technique │ A │ — │ juinjutsu │ suplementar │ curto │ — │ DB1
JUTSU │ Jujutsu: Shiji Hyouketsu │ Curse Technique: Death-Controlling Possessed Blood │ HIDEN │ ninjutsu │ hiden │ ofensivo │ todos │ Hidan │ DB3
JUTSU │ Juuho Soushiken │ Gentle Step Twin Lion Fists │ KEKKEI GENKAI │ taijutsu │ kekkei genkai │ ofensivo/defensivo/suplementar │ curto │ Hyuuga Hinata │ DB4
JUTSU │ Juujin Bunshin │ Beast Human Clone │ D │ ninjutsu │ — │ suplementar │ — │ Inuzuka Kiba │ DB1
JUTSU │ Juukenhou Ichigekishin │ Gentle Fist Art One Blow Body │ HIDEN │ taijutsu │ hiden │ — │ — │ — │ DB4 mini
JUTSU │ Kaeru Kaeru no Jutsu │ Toad Transformation Technique │ C │ ninjutsu │ — │ suplementar │ curto │ Jiraiya │ DB3
JUTSU │ Kage Bunshin no Jutsu │ Shadow Clone Technique │ B │ ninjutsu │ — │ suplementar │ — │ Uzumaki Naruto, Hatake Kakashi, et al │ DB1
JUTSU │ Kage Buyou │ Shadow of the Dancing Leaf │ C │ ninjutsu │ — │ suplementar │ curto │ Rock Lee, Uchiha Sasuke │ DB1
JUTSU │ Kage Kubi Shibari no Jutsu │ Shadow Neck-Binding Technique │ HIDEN │ ninjutsu │ hiden │ ofensivo │ curto a médio │ Nara Shikamaru, Nara Shikaku │ DB2
JUTSU │ Kage Mane no Jutsu │ Shadow Imitation Technique │ HIDEN │ ninjutsu │ hiden │ suplementar │ curto a médio │ Nara Shikamaru │ DB1
JUTSU │ Kage Shuriken no Jutsu │ Shadow Shuriken Technique │ D │ ninjutsu │ — │ ofensivo │ médio a longo │ Uchiha Sasuke │ DB1
JUTSU │ Kagemane Kage Shibari no Jutsu │ Shadow Imitation Shadow Bind Technique │ HIDEN │ ninjutsu │ hiden │ — │ — │ — │ DB4 mini
JUTSU │ Kagemane Shuriken no Jutsu │ Shadow Imitation Shuriken Technique │ HIDEN │ ninjutsu │ hiden │ suplementar │ curto a médio │ Nara Shikamaru │ DB3
JUTSU │ Kagenade │ Shadow Stroke │ — │ taijutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Kagenui no Jutsu │ Shadow-Sewing Technique │ HIDEN │ ninjutsu │ hiden │ ofensivo/suplementar │ curto a médio │ Nara Shikamaru │ DB3
JUTSU │ Kagerou │ Mayfly │ — │ ninjutsu │ — │ suplementar │ todos │ Zetsu │ DB3
JUTSU │ Kageyose no Jutsu │ Shadow Gathering Technique │ HIDEN │ ninjutsu │ hiden │ suplementar │ curto a médio │ Nara Shikamaru │ DB3
JUTSU │ Kagezukami no Jutsu │ Shadow Clutch Technique │ A │ ninjutsu │ hiden │ suplementar │ curto a médio │ Nara Shikamaru │ DB4
JUTSU │ Kagura Shingan │ Mind's Eye of the Kagura │ HIDEN │ ninjutsu │ hiden │ suplementar │ todos │ Karin │ DB3
JUTSU │ Kaibi Houin │ Tail Releasing Method │ — │ ninjutsu/fuinjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Kaija Houin │ Evil Releasing Method │ — │ ninjutsu/fuinjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Kaiwan no Hiya │ Blazing Arm Cannon │ — │ ninjutsu │ — │ ofensivo │ todos │ Pain │ DB3
JUTSU │ Kakazan │ Flower-Fruit Mountain │ — │ taijutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Kakuremino no Jutsu │ Cloak of Invisibility Technique │ E │ ninjutsu │ — │ suplementar │ — │ Konohamaru, et al │ DB1
JUTSU │ Kamaitachi no Jutsu │ Sickle Weasel Technique │ C │ ninjutsu │ — │ ofensivo │ curto a médio │ Temari │ DB1
JUTSU │ Kami Shuriken │ Paper Shuriken │ D │ ninjutsu │ — │ ofensivo │ todos │ Konan │ DB3
JUTSU │ Kamui │ Kamui │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ ofensivo/defensivo │ todos │ Uchiha Obito, Hatake Kakashi │ DB4
JUTSU │ Kamui Raikiri │ Kamui Lightning Cutter │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ — │ — │ — │ DB4 mini
JUTSU │ Kamui Shuriken │ Kamui Shuriken │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ ofensivo │ todos │ Kakashi Hatake │ DB4
JUTSU │ Kanashibari no Jutsu │ Temporary Paralysis Technique │ D │ ninjutsu │ — │ suplementar │ curto a médio │ Orochimaru, ANBU, etc… │ DB1
JUTSU │ Kanchi Denden │ Sensing Transmission │ HIDEN │ ninjutsu │ hiden │ suplementar │ curto │ Yamanaka Ino │ DB4
JUTSU │ Kanchi Kekkai │ Sensing Barrier │ — │ ninjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Kanchi Suikyuu │ Sensing Water Sphere │ — │ ninjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Kanzentai – Susano’o │ Complete Body – Susano’o │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ ofensivo/defensivo │ todos │ Uchiha Madara │ DB4
JUTSU │ Karamatsu no Mai │ Dance of the Larch │ KEKKEI GENKAI │ taijutsu │ kekkei genkai │ ofensivo/defensivo │ curto │ Kimimaro │ DB2
JUTSU │ Karasu Bunshin no Jutsu │ Crow Clone Technique │ C │ ninjutsu │ — │ suplementar │ — │ Uchiha Itachi │ DB3
JUTSU │ Kasumi Juusha no Jutsu │ Mist Servant Technique │ D │ genjutsu │ — │ suplementar │ — │ Mubi │ DB1
JUTSU │ Katon: Bakufuu Ranbu │ Fire Release: Blast Wave Wild Dance │ B │ ninjutsu │ kekkei genkai │ — │ curto a médio │ Uchiha Obito │ DB4
JUTSU │ Katon: Daiendan │ Fire Release: Big Flame Bullet │ B │ ninjutsu │ senjutsu │ ofensivo │ curto a médio │ Jiraiya │ DB3
JUTSU │ Katon: Endan │ Fire Release: Flame Bullet │ C │ ninjutsu │ — │ ofensivo │ curto a médio │ Jiraiya │ DB3
JUTSU │ Katon: Gamayu Endan │ Fire Release: Toad Oil Flame Bullet │ B │ ninjutsu │ — │ ofensivo │ todos │ Jiraiya, Gamabunta │ DB2
JUTSU │ Katon: Gouen no Jutsu │ Fire Release: Great Flame Technique │ — │ ninjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Katon: Goukakyuu no Jutsu │ Fire Release: Great Fireball Technique │ C │ ninjutsu │ — │ ofensivo │ curto │ Uchiha Sasuke │ DB1
JUTSU │ Katon: Gouryuuka no Jutsu │ Fire Release: Great Dragon Fire Technique │ C │ ninjutsu │ — │ ofensivo/suplementar │ todos │ Uchiha Sasuke │ DB3
JUTSU │ Katon: Haisekishou │ Fire Release: Burning Ash │ B │ ninjutsu │ — │ ofensivo │ curto a médio │ Sarutobi Asuma │ DB3
JUTSU │ Katon: Housenka no Jutsu │ Fire Release: Phoenix Sage Fire Technique │ C │ ninjutsu │ — │ ofensivo │ curto │ Uchiha Sasuke │ DB1
JUTSU │ Katon: Karyuu Endan │ Fire Release: Fire Dragon Flaming Bullet │ B │ ninjutsu │ — │ ofensivo │ curto a médio │ Third Hokage │ DB2
JUTSU │ Katon: Ryuuka no Jutsu │ Fire Release: Dragon Fire Jutsu │ C │ ninjutsu │ — │ ofensivo │ médio │ Uchiha Sasuke │ DB1
JUTSU │ Katon: Zukokku │ Fire Release: Head Hazard │ B │ ninjutsu │ — │ ofensivo │ todos │ Kakuzu │ DB3
JUTSU │ Katsuyu Daibunretsu │ Slug Great Division │ — │ ninjutsu │ — │ suplementar │ — │ Katsuyu │ DB2
JUTSU │ Kawarimi no Jutsu │ Body Replacement Technique │ E │ ninjutsu │ — │ suplementar │ — │ Hatake Kakashi, Uzumaki Naruto, et al. │ DB1
JUTSU │ Kaze no Yaiba │ Blade of Wind │ A │ ninjutsu │ — │ ofensivo │ curto a médio │ Baki │ DB1
JUTSU │ Keiyaku Fuuin │ Contract Seal │ — │ ninjutsu/fuinjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Kekkai Houjin │ Barrier Method Formation │ B │ ninjutsu │ — │ ofensivo │ — │ Sound Four │ DB2
JUTSU │ Kekkai: Gama Hyourou │ Barrier: Toad Gourd Prison │ B │ ninjutsu │ — │ suplementar │ — │ Jiraiya │ DB3
JUTSU │ Kekkai: Tengai Houjin │ Barrier: Canopy Method Formation │ B │ ninjutsu │ — │ suplementar │ curto a médio │ Jiraiya │ DB3
JUTSU │ Kekkaifu: Gansoukou │ Barrier Talisman: Armoured Eye │ — │ ninjutsu/fuinjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Kibakunendo │ Explosive Clay │ HIDEN │ ninjutsu │ hiden │ ofensivo/defensivo/suplementar │ todos │ Deidara │ DB3
JUTSU │ Kidaichuu — Mushikui │ Parasitic Giant Insect — Bug Bite │ HIDEN │ ninjutsu │ hiden │ ofensivo │ curto │ Aburame Shino │ DB4
JUTSU │ Kikaichuu no Jutsu │ Parasitic Destruction Insect Technique │ HIDEN │ ninjutsu │ hiden │ ofensivo/defensivo/suplementar │ curto a longo │ Aburame Shino │ DB1
JUTSU │ Kikoujunbi │ Mechanical Light Shield │ B │ ninjutsu │ — │ defensivo │ curto │ Chiyo │ DB3
JUTSU │ Kirigakure no Jutsu │ Hiding in Mist Technique │ D │ ninjutsu │ — │ suplementar │ — │ Momochi Zabuza │ DB1
JUTSU │ Kirin │ Kirin │ S │ ninjutsu │ — │ ofensivo │ longo │ Uchiha Sasuke │ DB3
JUTSU │ Kisei Kikai no Jutsu │ Parasite Demon Demolition Technique │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ ofensivo │ curto │ Ukon │ DB2
JUTSU │ Kishou Tensei │ Self-Sacrificing Reanimation │ S │ ninjutsu │ — │ suplementar │ curto │ Chiyo │ DB3
JUTSU │ Kokuangyou no Jutsu │ Bringer-of-Darkness Technique │ A │ genjutsu │ — │ suplementar │ médio a longo │ First Hokage │ DB2
JUTSU │ Kongou Rouheki │ Adamantine Prison Wall │ — │ ninjutsu │ — │ defensivo/suplementar │ curto │ Enma, Third Hokage │ DB2
JUTSU │ Konoha Daisenpuu │ Leaf Great Whirlwind │ C │ taijutsu │ — │ ofensivo │ curto │ Rock Lee │ DB2
JUTSU │ Konoha Gouriki Senpuu │ Leaf Strong Whirlwind │ B │ taijutsu │ — │ ofensivo │ curto │ Might Guy │ DB2
JUTSU │ Konoha Kaiganshou │ Leaf Rock-Destroying Rise │ — │ taijutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Konoha Reppuu │ Leaf Gale │ D │ taijutsu │ — │ ofensivo │ curto │ Rock Lee │ DB1
JUTSU │ Konoha Senpuu │ Leaf Whirlwind │ D │ taijutsu │ — │ ofensivo │ curto │ Rock Lee │ DB1
JUTSU │ Konoha Shoufuu │ Leaf Rising Wind │ C │ taijutsu │ — │ ofensivo │ curto │ Rock Lee │ DB3
JUTSU │ Konoha Tsumuji Senpuu │ Leaf Coiling Whirlwind │ — │ taijutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Kotoamatsukami │ Kotoamatsukami │ KEKKEI GENKAI │ genjutsu │ kekkei genkai │ suplementar │ todos │ Uchiha Shisui, Shimura Danzou │ DB4
JUTSU │ Kuchiyose no Jutsu │ Summoning Technique │ C │ ninjutsu │ — │ ofensivo/defensivo/suplementar │ — │ Uzumaki Naruto, Hatake Kakashi, et al │ DB1
JUTSU │ Kuchiyose: Doton: Tsuiga no Jutsu │ Summoning: Earth Release: Tracking Fang Technique │ B │ ninjutsu │ — │ ofensivo │ todos │ Hatake Kakashi │ DB1
JUTSU │ Kuchiyose: Edo Tensei │ Summoning: Impure World Reincarnation │ S │ ninjutsu │ — │ suplementar │ — │ Orochimaru │ DB1
JUTSU │ Kuchiyose: Gamaguchi Shibari │ Summoning: Toad Mouth Bind │ A │ ninjutsu │ — │ ofensivo │ curto a longo │ Jiraiya │ DB2
JUTSU │ Kuchiyose: Gamamise no Jutsu │ Summoning: Toad Shop Technique │ B │ taijutsu │ — │ ofensivo │ todos │ Jiraiya │ DB3
JUTSU │ Kuchiyose: Gedou Mazou │ Summoning: Demonic Statue of the Outer Path │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ ofensivo/suplementar │ — │ Uchiha Obito, Uchiha Madara, Nagato │ DB4
JUTSU │ Kuchiyose: Kirikiri Mai │ Summoning: Quick Beheading Dance │ B │ ninjutsu │ — │ ofensivo │ todos │ Temari │ DB2
JUTSU │ Kuchiyose: Raikou Kenka │ Summoning: Lightning Flash Sword Flower │ B │ ninjutsu │ — │ suplementar │ curto │ Uchiha Sasuke │ DB3
JUTSU │ Kuchiyose: Rashoumon │ Summoning: Rashoumon │ B │ ninjutsu │ — │ defensivo │ — │ Sakon, Ukon │ DB2
JUTSU │ Kuchiyose: Sanjuu Rashoumon │ Summoning: Triple Rashoumon │ A │ ninjutsu │ — │ defensivo │ — │ Orochimaru │ DB3
JUTSU │ Kuchiyose: Yatai Kuzushi no Jutsu │ Summoning: Food Cart Destroyer Technique │ B │ ninjutsu │ — │ ofensivo │ todos │ Jiraiya │ DB2
JUTSU │ Kumo Nenkin │ Spider Sticky Gold │ HIDEN │ ninjutsu │ hiden │ suplementar │ — │ Kidoumaru │ DB2
JUTSU │ Kumo Senkyu: Suzaku │ Spider War Bow: Terrible Split │ HIDEN │ ninjutsu │ hiden │ ofensivo │ longo │ Kidoumaru │ DB2
JUTSU │ Kumo Souka │ Spider Web Flower │ HIDEN │ ninjutsu │ hiden │ suplementar │ curto a médio │ Kidoumaru │ DB2
JUTSU │ Kumo Soukei │ Spider Web Area │ HIDEN │ ninjutsu │ hiden │ suplementar │ todos │ Kidoumaru │ DB2
JUTSU │ Kumosoukai │ Spider Web Unrolling │ HIDEN │ ninjutsu │ hiden │ suplementar │ curto a médio │ Kidoumaru │ DB2
JUTSU │ Kurohigi Kiki Ippatsu │ Black Secret Technique Machine One Shot │ B │ ninjutsu │ — │ ofensivo │ curto │ Kankurou │ DB2
JUTSU │ Kurohigi: Sanshouuo │ Black Secret Technique: Salamander │ — │ ninjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Kusanagi no Tsurugi: Chidori Katana │ Kusanagi Sword: Chidori Sharp Spear │ B │ ninjutsu │ — │ suplementar │ curto │ Uchiha Sasuke │ DB3
JUTSU │ Kusanagi no Tsurugi: Kuu no Tachi │ Sword of Kusanagi: Longsword of the Sky │ B │ ninjutsu │ — │ ofensivo │ curto a médio │ Orochimaru │ DB2
JUTSU │ Kuusahouheki │ Air Sand Barrier Wall │ — │ ninjutsu │ — │ defensivo │ todos │ Gaara │ DB3
JUTSU │ Kyoumeisen │ Resonating Echo Drill │ C │ ninjutsu │ — │ ofensivo │ curto │ Kinuta Dosu │ DB1
JUTSU │ Kyoumen Shuuja no Jutsu │ Mirror-Faced Attacker Technique │ A │ ninjutsu │ — │ ofensivo │ curto │ Pain │ DB3
JUTSU │ Limbo: Rengoku │ Limbo: Border Jail │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ ofensivo/defensivo/suplementar │ curto │ Uchiha Madara │ DB4
JUTSU │ Magen: Gamarinshou │ Demonic Illusion: Toad Confrontation Chant │ SENJUTSU │ genjutsu │ senjutsu │ ofensivo/suplementar │ todos │ Shima, Fukasaku │ DB3
JUTSU │ Magen: Jubaku Satsu │ Demonic Illusion: Tree Binding Death │ B │ genjutsu │ — │ suplementar │ curto │ Yuuhi Kurenai │ DB2
JUTSU │ Magen: Kasegui no Jutsu │ Demonic Illusion: Shackling Stakes Technique │ KEKKEI GENKAI │ genjutsu │ kekkei genkai │ suplementar │ curto │ Uchiha Itachi, Uchiha Sasuke │ DB3
JUTSU │ Magen: Kokoni Arazu no Jutsu │ Demonic Illusion: False Surroundings Technique │ C │ genjutsu │ — │ suplementar │ todos │ Hagane Kotetsu │ DB1
JUTSU │ Magen: Kyou Tenchi-ten │ Demonic Illusion: Mirror Heaven and Earth Change │ KEKKEI GENKAI │ genjutsu │ kekkei genkai │ suplementar │ curto │ Uchiha Itachi │ DB2
JUTSU │ Magen: Narakumi no Jutsu │ Demonic Illusion: Hell Viewing Technique │ D │ genjutsu │ — │ suplementar │ curto │ Hatake Kakashi │ DB1
JUTSU │ Makyou Hyoushou │ Demonic Mirroring Ice Crystals │ KEKKEI GENKAI │ — │ kekkei genkai │ ofensivo │ curto a médio │ Haku │ DB1
JUTSU │ Makyou no Ran │ Revolt of the Demon World │ B │ ninjutsu │ — │ ofensivo │ curto a médio │ Tayuya │ DB2
JUTSU │ Mandara no Jin │ Formation of Ten Thousand Snakes │ B │ ninjutsu │ — │ ofensivo/defensivo │ todos │ Orochimaru │ DB3
JUTSU │ Mangekyou Sharingan │ Kaleidoscope Copy Wheel Eye │ KEKKEI GENKAI │ — │ kekkei genkai │ suplementar │ curto │ Uchiha Itachi │ DB2
JUTSU │ Mateki: Mugen Onsa │ Demonic Flute: Phantom Sound Chains │ B │ genjutsu │ — │ suplementar │ todos │ Tayuya │ DB2
JUTSU │ Meisaigakure no Jutsu │ Hiding with Camouflage Technique │ A │ ninjutsu │ — │ suplementar │ — │ Taiseki │ DB2
JUTSU │ Mikazuki no Mai │ Dance of the Crescent Moon │ A │ ninjutsu │ — │ ofensivo │ curto │ Gekkou Hayate │ DB1
JUTSU │ Mizu Bunshin no Jutsu │ Water Clone Technique │ C │ ninjutsu │ — │ suplementar │ — │ Momochi Zabuza │ DB1
JUTSU │ Mizuame Teppou │ Starch Syrup Gun │ SENJUTSU │ ninjutsu │ senjutsu │ — │ — │ — │ DB4 mini
JUTSU │ Mizudeppou no Jutsu │ Water Gun Technique │ B │ ninjutsu │ hiden │ ofensivo │ todos │ Hoozuki Suigetsu, Hoozuki Mangetsu, Hoozuki Gengetsu │ DB4
JUTSU │ Mizudeppou: Nichou │ Water Gun: Two Guns │ HIDEN │ ninjutsu │ hiden │ — │ — │ — │ DB4 mini
JUTSU │ Moku Bunshin no Jutsu │ Wood Clone Technique │ A │ ninjutsu │ kekkei genkai │ suplementar │ — │ Yamato │ DB3
JUTSU │ Mokujin no Jutsu │ Wood Human Technique │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ ofensivo/defensivo │ — │ Senju Hashirama, Zetsu │ DB4
JUTSU │ Mokuton Hijutsu: Jukai Koutan │ Wood Release Secret Technique: Nativity of a World of Trees │ HIDEN │ ninjutsu │ hiden │ ofensivo/defensivo/suplementar │ todos │ First Hokage │ DB2
JUTSU │ Mokuton no Jutsu │ Wood Release Technique │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ ofensivo/defensivo/suplementar │ todos │ Yamato │ DB3
JUTSU │ Mokuton: Daijurin no Jutsu │ Wood Release: Great Forest Technique │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ defensivo │ todos │ Yamato │ DB3
JUTSU │ Mokuton: Houbi no Jutsu │ Wood Release: Houbi Technique │ KEKKEI GENKAI │ ninjutsu/fuinjutsu │ kekkei genkai │ — │ — │ — │ DB4 mini
JUTSU │ Mokuton: Mokujouheki │ Wood Release: Wood Locking Wall │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ ofensivo/defensivo │ curto │ Yamato │ DB3
JUTSU │ Mokuton: Mokusatsu Shibari no Jutsu │ Wood Release: Smothering Binding Technique │ KEKKEI GENKAI │ ninjutsu/fuinjutsu │ kekkei genkai │ — │ — │ — │ DB4 mini
JUTSU │ Mokuton: Renchuuka no Jutsu │ Wood Release: Serial Pillar Houses Technique │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ — │ — │ — │ DB4 mini
JUTSU │ Mokuton: Shichuuka no Jutsu │ Wood Release: Four-Pillar House Technique │ KEKKEI GENKAI │ taijutsu │ kekkei genkai │ suplementar │ curto │ Yamato │ DB3
JUTSU │ Mokuton: Shichuurou no Jutsu │ Wood Release: Four-Pillar Prison Technique │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ ofensivo/suplementar │ curto │ Yamato │ DB3
JUTSU │ Mugen Tsukuyomi │ Infinite Tsukuyomi │ KEKKEI MŌRA │ genjutsu │ kekkei mōra │ suplementar │ todos │ Uchiha Madara, Ootsutsuki Kaguya │ DB4
JUTSU │ Mujin Meisai │ Dustless Bewildering Cover │ B │ ninjutsu │ — │ suplementar │ — │ Mu │ DB4
JUTSU │ Mushi Bunshin no Jutsu │ Insect Clone Technique │ HIDEN │ ninjutsu │ hiden │ suplementar │ — │ Aburame Shino │ DB2
JUTSU │ Mushi Jamingu no Jutsu │ Insect Jamming Technique │ HIDEN │ ninjutsu │ hiden │ — │ — │ — │ DB4 mini
JUTSU │ Mushikui │ Bug Bite │ HIDEN │ ninjutsu │ hiden │ — │ — │ — │ DB4 mini
JUTSU │ Nan no Kaizou │ Soft Physique Modification │ HIDEN │ ninjutsu │ hiden │ suplementar │ — │ Tsurugi Misumi, Orochimaru │ DB1
JUTSU │ Nawanuke no Jutsu │ Rope Escape Technique │ E │ ninjutsu │ — │ suplementar │ — │ Uchiha Sasuke │ DB1
JUTSU │ Nehan Shouja no Jutsu │ Temple of Nirvana Technique │ A │ genjutsu │ — │ suplementar │ curto a longo │ Yakushi Kabuto │ DB1
JUTSU │ Nekozume │ Cat Claw │ — │ taijutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Nendo Bunshin │ Clay Clone │ HIDEN │ ninjutsu │ hiden │ suplementar │ — │ Deidara │ DB3
JUTSU │ Nikudan Hari Sensha │ Spiked Human Bullet Tank │ C │ taijutsu │ — │ ofensivo │ curto a médio │ Akimichi Chouji │ DB2
JUTSU │ Nikudan Sensha │ Human Bullet Tank │ C │ taijutsu │ — │ ofensivo │ curto a médio │ Akimichi Chouji │ DB1
JUTSU │ Nikudan Yo-Yo │ Human Bullet Yo-Yo │ HIDEN │ ninjutsu │ hiden │ ofensivo/defensivo │ curto a médio │ Akimichi Chouji, Nara Shikamaru, Yamanaka Ino │ DB4
JUTSU │ Ningendou │ Human Path │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ ofensivo/suplementar │ curto │ Nagato │ DB4
JUTSU │ Oboro Bunshin no Jutsu │ Haze Clone Technique │ D │ ninjutsu │ — │ suplementar │ — │ Mubi, Kagari, Oboro │ DB1
JUTSU │ Oiroke Gyaku Haaremu no Jutsu │ Sexy Reverse Harem Technique │ D │ ninjutsu │ — │ suplementar │ — │ Uzumaki Naruto │ DB4
JUTSU │ Oiroke no Jutsu │ Sexy Technique │ E │ ninjutsu │ — │ suplementar │ — │ Uzumaki Naruto │ DB1
JUTSU │ Oiroke: Onna no Kotachi no Jutsu │ Sexy Technique: Girl on Girl │ D │ ninjutsu │ — │ suplementar │ — │ Sarutobi Konohamaru │ DB3
JUTSU │ Oiroke: Otoko no Kotachi no Jutsu │ Sexy Technique: Boy on Boy │ D │ ninjutsu │ — │ suplementar │ — │ Sarutobi Konohamaru │ DB3
JUTSU │ Omote Renge │ Front Lotus │ B │ taijutsu │ — │ ofensivo │ curto │ Rock Lee │ DB1
JUTSU │ Oodama Rasengan │ Big Ball Rasengan │ A │ ninjutsu │ — │ ofensivo │ curto │ Uzumaki Naruto │ DB3
JUTSU │ Ooiga Gatenga │ Tail Chasing Fang Fang Rotating Fang │ HIDEN │ taijutsu │ hiden │ ofensivo │ curto a médio │ Inuzuka Kiba │ DB4
JUTSU │ Oukashou │ Cherry Blossom Impact │ C │ taijutsu │ — │ ofensivo │ curto │ Haruno Sakura │ DB3
JUTSU │ Raikiri │ Lightning Cutter │ S │ ninjutsu │ — │ ofensivo │ curto │ Hatake Kakashi │ DB1
JUTSU │ Raiton: Gian │ Lightning Release: False Darkness │ B │ ninjutsu │ — │ ofensivo │ todos │ Kakuzu │ DB3
JUTSU │ Raiton: Kage Bunshin no Jutsu │ Lightning Release: Shadow Clone Technique │ A │ ninjutsu │ — │ ofensivo/suplementar │ — │ Hatake Kakashi │ DB4
JUTSU │ Raiton: Kangekiha │ Lightning Release: Wave of Inspiration │ — │ ninjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Raiton: Kuropansa │ Lightning Release: Black Panther │ B │ ninjutsu │ — │ ofensivo │ curto a médio │ Darui │ DB4
JUTSU │ Raiton: Raijuu Tsuiga │ Lightning Beast Tracking Fang │ C │ ninjutsu │ — │ ofensivo/suplementar │ curto a médio │ Hatake Kakashi │ DB4
JUTSU │ Raiton: Shichuu Shibari │ Lightning Release: Four Pillar Bind │ — │ ninjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Rakanken │ Arhat Fist │ — │ taijutsu │ — │ ofensivo │ curto │ Jiroubou │ DB2
JUTSU │ Ranjishigami no Jutsu │ Wild Lion's Mane Technique │ B │ ninjutsu │ — │ ofensivo/suplementar │ todos │ Jiraiya │ DB3
JUTSU │ Ranshinshou │ Body Pathway Derangement │ A │ ninjutsu │ — │ suplementar │ curto │ Tsunade │ DB2
JUTSU │ Rasen Senkou Chou Rinbukou Sanshiki │ Spiralling Flash Super Round Dance Howl Style Three │ — │ ninjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Rasengan │ Spiralling Sphere │ A │ ninjutsu │ — │ ofensivo │ curto │ Uzumaki Naruto, Jiraiya, Fourth Hokage │ DB2
JUTSU │ Rikudou Juubi Kyuuin │ Six Paths Ten Tails Coffin Seal │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ suplementar │ — │ Uchiha Obito, Uchiha Madara │ DB4
JUTSU │ Rikudou Sennin Moudo │ Six Paths Sage Mode │ SENJUTSU │ ninjutsu │ senjutsu │ ofensivo/defensivo/suplementar │ — │ Naruto Uzumaki │ DB4
JUTSU │ Rinkaichuu │ Phosphorus Destruction Insect │ HIDEN │ ninjutsu │ hiden │ — │ — │ — │ DB4 mini
JUTSU │ Rinnegan │ Samsara Eye │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ defensivo/suplementar │ curto │ Nagato │ DB3
JUTSU │ Ryuusa Bakuryuu │ Quicksand Waterfall Flow │ — │ ninjutsu │ — │ ofensivo │ todos │ Gaara │ DB2
JUTSU │ Sabaku Fuyuu │ Desert Suspension │ — │ ninjutsu │ — │ suplementar │ — │ Gaara │ DB2
JUTSU │ Sabaku Kyuu │ Sand Binding Coffin │ — │ ninjutsu │ — │ ofensivo │ curto a médio │ Gaara │ DB1
JUTSU │ Sabaku Rou │ Desert Prison │ B │ ninjutsu │ — │ defensivo │ todos │ Gaara │ DB3
JUTSU │ Sabaku Sousou │ Sand Waterfall Funeral │ — │ ninjutsu │ — │ ofensivo │ curto a médio │ Gaara │ DB1
JUTSU │ Sabaku Taisou │ Sand Waterfall Imperial Funeral │ — │ ninjutsu │ — │ ofensivo │ todos │ Gaara │ DB2
JUTSU │ Saibou Haishutsu │ Cellular Regeneration Ejection │ — │ ninjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Saibou Kyuuin │ Cellular Regeneration Absorption │ — │ ninjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Saikan Chuushutsu no Jutsu │ Delicate Illness Extraction Technique │ B │ ninjutsu │ — │ suplementar │ curto │ Haruno Sakura │ DB3
JUTSU │ Saiko Denshin │ Psycho Mind Transmission │ HIDEN │ ninjutsu │ hiden │ — │ — │ — │ DB4 mini
JUTSU │ Saikou Zettai Bougyo: Shukaku no Tate │ Ultimately Hard Absolute Defence: Shield of Shukaku │ — │ ninjutsu │ — │ defensivo │ curto │ Gaara │ DB2
JUTSU │ Saisei Kekkai │ Self-Repairing Barrier │ — │ ninjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Sangoshou │ Coral Palm │ — │ taijutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Sanpou Kyuuin │ Three Treasures Suction Crush │ B │ ninjutsu │ fuuinjutsu │ ofensivo │ curto a médio │ Chiyo │ DB3
JUTSU │ Satetsu Kaihou │ Iron Sand World Order │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ ofensivo │ todos │ Sasori, Terceiro Kazekage │ DB3
JUTSU │ Satetsu Kesshuu │ Iron Sand Gathering Assault │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ ofensivo │ todos │ Sasori, Terceiro Kazekage │ DB3
JUTSU │ Satetsu Shigure │ Iron Sand Drizzle │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ ofensivo │ todos │ Sasori, Terceiro Kazekage │ DB3
JUTSU │ Sawarabi no Mai │ Dance of the Seedling Fern │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ ofensivo │ todos │ Kimimaro │ DB2
JUTSU │ Sekizou │ Evening Elephant │ A │ taijutsu │ — │ ofensivo │ curto │ Might Guy │ DB4
JUTSU │ Sen'ei Tajashu │ Multiple Hidden Shadow Snake Hands │ B │ ninjutsu │ — │ ofensivo │ curto a médio │ Orochimaru │ DB3
JUTSU │ Senju Soubu │ Thousand Hands Manipulation Fight │ C │ ninjutsu │ — │ ofensivo │ curto a médio │ Sasori │ DB3
JUTSU │ Sennen Goroshi │ One Thousand Years of Death │ E │ taijutsu │ — │ ofensivo │ curto │ Hatake Kakashi │ DB1
JUTSU │ Sennin Moodo │ Sage Mode │ SENJUTSU │ — │ senjutsu │ suplementar │ — │ Jiraiya │ DB3
JUTSU │ Sennou Sousa no Jutsu │ Brainwashing Manipulation Technique │ A │ ninjutsu │ — │ suplementar │ todos │ Sasori │ DB3
JUTSU │ Senpou: Goemon │ Sage Art: Goemon │ SENJUTSU │ ninjutsu │ senjutsu │ ofensivo │ todos │ Jiraiya │ DB3
JUTSU │ Senpou: Inton Raiha │ Sage Art: Yin Release Lightning Dispatch │ SENJUTSU │ ninjutsu │ senjutsu │ — │ — │ — │ DB4 mini
JUTSU │ Senpou: Kawazu Naki │ Sage Art: Frog Call │ SENJUTSU │ ninjutsu │ senjutsu │ — │ — │ — │ DB4 mini
JUTSU │ Senpou: Kebari Senbon │ Sage Art: Needle Senbon │ SENJUTSU │ ninjutsu │ senjutsu │ ofensivo │ curto a médio │ Jiraiya │ DB3
JUTSU │ Senpou: Muki Tensei │ Sage Art: Inorganic Reincarnation │ SENJUTSU │ ninjutsu │ senjutsu │ ofensivo/suplementar │ curto a médio │ Yakushi Kabuto │ DB4
JUTSU │ Senpou: Ranton Kouga │ Sage Art: Storm Release Light Fang │ SENJUTSU │ ninjutsu │ senjutsu │ — │ — │ — │ DB4 mini
JUTSU │ Senpou: Ryousei no Jutsu │ Sage Art: Amphibian Technique │ SENJUTSU │ ninjutsu │ senjutsu │ — │ — │ — │ DB4 mini
JUTSU │ Sensa Kaibyou │ Concealed Sand Picture Cat │ — │ ninjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Sensatsu Suishou │ Thousand Flying Water Needles of Death │ B │ ninjutsu │ — │ ofensivo │ curto a médio │ Haku │ DB1
JUTSU │ Sensengarasu no Jutsu │ Thousand Crows Technique │ C │ ninjutsu │ — │ ofensivo/suplementar │ todos │ Yamashiro Aoba │ DB3
JUTSU │ Sen’eijashu │ Hidden Shadow Snake Hands │ C │ ninjutsu │ — │ ofensivo │ curto │ Mitarashi Anko │ DB1
JUTSU │ Shakuton: Kajousatsu │ Scorch Release: Extremely Steaming Murder │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ — │ — │ — │ DB4 mini
JUTSU │ Sharingan │ Copy Wheel Eye │ KEKKEI GENKAI │ — │ kekkei genkai │ suplementar │ todos │ Hatake Kakashi, Uchiha Sasuke │ DB1
JUTSU │ Shihou Happou Shuriken │ All Directions Shuriken │ A │ ninjutsu │ — │ ofensivo │ curto a médio │ Uzumaki Naruto │ DB2
JUTSU │ Shiki Fuujin │ Dead Demon Consuming Seal │ S │ fuinjutsu │ — │ ofensivo │ curto │ Third Hokage │ DB2
JUTSU │ Shikigami no Mai │ Dance of the Shikigami │ B │ ninjutsu │ — │ ofensivo/suplementar │ todos │ Konan │ DB3
JUTSU │ Shikoku Fuuin │ Fingertip Sealing │ C │ ninjutsu │ fuuinjutsu │ suplementar │ curto │ Jiraiya │ DB3
JUTSU │ Shikomishindan │ Prepared Needle Shot │ C │ ninjutsu │ — │ ofensivo │ curto a médio │ Shizune │ DB2
JUTSU │ Shikon no Jutsu │ Dead Soul Technique │ B │ ninjutsu │ — │ suplementar │ curto a médio │ Yakushi Kabuto │ DB1
JUTSU │ Shikyaku no Jutsu │ Four Legs Technique │ D │ ninjutsu │ — │ suplementar │ — │ Inuzuka Kiba │ DB1
JUTSU │ Shin: Jukai Koutan │ God: Nativity of a World of Trees │ KEKKEI MŌRA │ ninjutsu │ kekkei mōra │ ofensivo/suplementar │ todos │ Uchiha Madara, Ootsutsuki Kaguya │ DB4
JUTSU │ Shinra Tensei │ Shinra Tensei │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ ofensivo/defensivo │ curto │ Nagato │ DB4
JUTSU │ Shinranshin no Jutsu │ Mind Body Disturbance Technique │ B │ ninjutsu │ — │ suplementar │ curto a médio │ Yamanaka Inoichi │ DB2
JUTSU │ Shintenshin no Jutsu │ Mind Body Switch Technique │ C │ ninjutsu │ — │ suplementar │ curto a médio │ Yamanaka Ino │ DB1
JUTSU │ Shirohigi: Jikki Chikamatsu no Shuu │ White Secret Technique: Chikamatsu's Collection of Ten Puppets │ S │ ninjutsu │ — │ ofensivo/defensivo/suplementar │ todos │ Chiyo │ DB3
JUTSU │ Shisekiyoujin │ Four Red Yang Formation │ A │ ninjutsu/fuinjutsu │ — │ suplementar │ — │ Senju Hashirama, Senju Tobirama, Sarutobi Hiruzen, Namikaze Minato │ DB4
JUTSU │ Shishi Rendan │ Lion Combo │ C │ taijutsu │ — │ ofensivo │ curto │ Uchiha Sasuke │ DB1
JUTSU │ Shishienjin │ Four Violet Flames Formation │ B │ ninjutsu │ — │ suplementar │ médio │ Sound Four │ DB1
JUTSU │ Shishou Fuuin │ Four Symbols Seal │ — │ fuinjutsu │ — │ suplementar │ curto │ Fourth Hokage │ DB1
JUTSU │ Shousen no Jutsu │ Mystical Palm Technique │ A │ ninjutsu │ — │ suplementar │ curto │ Yakushi Kabuto │ DB1
JUTSU │ Shoushagan no Jutsu │ Vanishing Facial Copy Technique │ B │ ninjutsu │ — │ suplementar │ curto │ Orochimaru │ DB1
JUTSU │ Shouten no Jutsu │ Substitution Technique │ — │ ninjutsu │ — │ suplementar │ todos │ Pain │ DB3
JUTSU │ Shunshin no Jutsu │ Body Flicker Technique │ D │ ninjutsu │ — │ suplementar │ — │ Gaara, Hatake Kakashi, et al │ DB1
JUTSU │ Shurado │ Asura Path │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ ofensivo/defensivo │ — │ Nagato │ DB4
JUTSU │ Shuriken Kage Bunshin no Jutsu │ Shuriken Shadow Clone Technique │ A │ ninjutsu │ — │ ofensivo │ curto a médio │ Third Hokage │ DB1
JUTSU │ Souen: Hitomigoku │ Puppet Performance: Human Puppet │ A │ ninjutsu │ — │ suplementar │ curto a médio │ Chiyo │ DB3
JUTSU │ Soufuku Kuchiyose no Jutsu │ Multiple Summoning Technique │ B │ ninjutsu │ — │ suplementar │ curto │ Pain │ DB3
JUTSU │ Soufuushasan no Tachi │ Manipulating Windmill Triple Blades │ C │ ninjutsu │ — │ ofensivo │ médio │ Uchiha Sasuke │ DB1
JUTSU │ Souja Sousai no Jutsu │ Twin Snakes Mutual Death Technique │ A │ ninjutsu │ — │ ofensivo │ curto │ Mitarashi Anko │ DB1
JUTSU │ Souma no Kou │ Attack of the Twin Demons │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ ofensivo/defensivo/suplementar │ curto │ Sakon, Ukon │ DB2
JUTSU │ Soushuriken no Jutsu │ Manipulated Shuriken Technique │ D │ ninjutsu │ — │ suplementar │ todos │ Uchiha Sasuke │ DB3
JUTSU │ Soushuuga │ Twin Attacking Fangs │ — │ taijutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Soushuujin │ Manipulating Attack Blades │ C │ ninjutsu │ — │ ofensivo │ curto a médio │ Yashamaru │ DB2
JUTSU │ Souzou Saisei │ Creation Rebirth │ S │ ninjutsu │ — │ suplementar │ — │ Tsunade │ DB2
JUTSU │ Suika no Jutsu │ Hydrification Technique │ HIDEN │ ninjutsu │ hiden │ suplementar │ — │ Hoozuki Suigetsu │ DB3
JUTSU │ Suiken │ Drunken Fist │ C │ taijutsu │ — │ ofensivo/defensivo │ curto │ Rock Lee │ DB2
JUTSU │ Suirou no Jutsu │ Water Prison Technique │ C │ ninjutsu │ — │ suplementar │ curto │ Momochi Zabuza │ DB1
JUTSU │ Suirou Sameodori no Jutsu │ Water Prison Shark Dance Technique │ S │ ninjutsu │ — │ suplementar │ todos │ Hoshigaki Kisame │ DB4
JUTSU │ Suiton: Bakusui Shouha │ Water Release: Exploding Water Colliding Wave │ B │ ninjutsu │ — │ ofensivo/suplementar │ todos │ Hoshigaki Kisame │ DB3
JUTSU │ Suiton: Dai Bakusui Shouha │ Water Release: Great Exploding Colliding Wave │ — │ ninjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Suiton: Daibakufu no Jutsu │ Water Release: Great Waterfall Technique │ A │ ninjutsu │ — │ ofensivo │ médio a longo │ Momochi Zabuza │ DB1
JUTSU │ Suiton: Daikoudan no Jutsu │ Water Release: Great Shark Bullet Technique │ A │ ninjutsu │ — │ ofensivo │ médio a longo │ Hoshigaki Kisame │ DB4
JUTSU │ Suiton: Goshokuzame │ Water Release: Five Feeding Sharks │ B │ ninjutsu │ — │ ofensivo │ todos │ Hoshigaki Kisame │ DB3
JUTSU │ Suiton: Gousuiwan no Jutsu │ Water Release: Great Water Arm Technique │ B │ ninjutsu │ hiden │ suplementar │ — │ Hoozuki Suigetsu │ DB3
JUTSU │ Suiton: Houmatsu Rappa │ Water Release: Bubble Wave │ C │ ninjutsu │ — │ ofensivo/suplementar │ todos │ criatura invocada por Pain │ DB3
JUTSU │ Suiton: Mizuame Nabara │ Water Release: Starch Syrup Capture Field │ C │ ninjutsu │ — │ suplementar │ todos │ Kamizuki Izumo │ DB3
JUTSU │ Suiton: Mizurappa │ Water Release: Violent Water Wave │ C │ ninjutsu │ — │ ofensivo │ curto a médio │ Yahiko │ DB3
JUTSU │ Suiton: Suidanha │ Water Release: Water Severing Wave │ — │ ninjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Suiton: Suigadan │ Water Release: Water Fang Bullet │ B │ ninjutsu │ — │ ofensivo │ curto │ Uchiha Itachi │ DB2
JUTSU │ Suiton: Suijinchuu │ Water Release: Water Formation Pillar │ — │ ninjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Suiton: Suijinheki │ Water Release: Water Formation Wall │ B │ ninjutsu │ — │ suplementar │ curto │ Second Hokage, Hatake Kakashi │ DB2
JUTSU │ Suiton: Suikoudan no Jutsu │ Water Release: Water Shark Bullet Technique │ B │ ninjutsu │ — │ ofensivo │ curto a médio │ Hoshigaki Kisame │ DB2
JUTSU │ Suiton: Suiryuudan no Jutsu │ Water Release: Water Dragon Bullet Technique │ B │ ninjutsu │ — │ ofensivo │ todos │ Momochi Zabuza │ DB1
JUTSU │ Suiton: Takitsubo no Jutsu │ Water Release: Waterfall Basin Technique │ C │ ninjutsu │ — │ ofensivo/suplementar │ todos │ Yamato │ DB3
JUTSU │ Suiton: Tate Eboshi │ Water Release: Tate Eboshi │ — │ ninjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Suiton: Teppoudama │ Water Release: Gunshot │ C │ ninjutsu │ — │ ofensivo │ todos │ Gamabunta │ DB2
JUTSU │ Sumi Bunshin no Jutsu │ Ink Clone Technique │ C │ ninjutsu │ — │ suplementar │ — │ Sai │ DB3
JUTSU │ Sumigasumi no Jutsu │ Ink Mist Technique │ C │ ninjutsu │ — │ suplementar │ — │ Sai │ DB3
JUTSU │ Suna Arare │ Sand Hail │ — │ ninjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Suna Bunshin │ Sand Clone │ — │ ninjutsu │ — │ suplementar │ — │ Gaara │ DB1
JUTSU │ Suna no Tate │ Shield of Sand │ — │ ninjutsu │ — │ defensivo │ curto │ Gaara │ DB1
JUTSU │ Suna no Yoroi │ Armour of Sand │ — │ ninjutsu │ — │ defensivo │ curto │ Gaara │ DB1
JUTSU │ Suna Shigure │ Sand Drizzle │ — │ ninjutsu │ — │ ofensivo │ todos │ Gaara │ DB2
JUTSU │ Suna Shuriken │ Sand Shuriken │ — │ ninjutsu │ — │ ofensivo │ curto a médio │ Gaara │ DB2
JUTSU │ Susano'o │ Susano'o │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ ofensivo/defensivo │ todos │ Uchiha Itachi │ DB3
JUTSU │ Tajuu Kage Bunshin no Jutsu │ Multiple Shadow Clone Technique │ A │ ninjutsu │ — │ suplementar │ — │ Uzumaki Naruto, Hatake Kakashi, et al │ DB1
JUTSU │ Tajuu Mokuton Bunshin no Jutsu │ Multiple Wood Release Clone Technique │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ — │ — │ — │ DB4 mini
JUTSU │ Tanuki Neiri no Jutsu │ Feigning Sleep Technique │ — │ ninjutsu │ — │ suplementar │ — │ Gaara │ DB2
JUTSU │ Taren Fujizuho │ Multiple Lotus Noneself Connected Cannons │ — │ ninjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Tarenken │ Multiple Connected Fists │ KEKKEI GENKAI │ taijutsu │ kekkei genkai │ ofensivo │ curto │ Sakon, Ukon │ DB2
JUTSU │ Tarenkyaku │ Multiple Connected Feet │ KEKKEI GENKAI │ taijutsu │ kekkei genkai │ ofensivo │ curto │ Sakon, Ukon │ DB2
JUTSU │ Tenkyuu │ Heavenly Weeping │ — │ ninjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Tenpenchii │ Tenpenchii │ — │ ninjutsu │ — │ ofensivo │ todos │ Ten-Tails │ DB4
JUTSU │ Tensha Fuuin: Amaterasu │ Transcription Seal: Amaterasu │ KEKKEI GENKAI │ ninjutsu │ fuuinjutsu │ suplementar │ curto │ Uchiha Itachi │ DB3
JUTSU │ Teshi Sendan │ Ten-Finger Drilling Bullets │ KEKKEI GENKAI │ taijutsu │ kekkei genkai │ ofensivo │ curto a médio │ Kimimaro │ DB2
JUTSU │ Tessenka no Mai: Hana │ Dance of the Clematis: Flower │ KEKKEI GENKAI │ taijutsu │ kekkei genkai │ ofensivo │ curto │ Kimimaro │ DB2
JUTSU │ Tessenka no Mai: Tsuru │ Dance of the Clematis: Vine │ KEKKEI GENKAI │ taijutsu │ kekkei genkai │ ofensivo │ curto │ Kimimaro │ DB2
JUTSU │ Togebari │ Rabbit Hair Needle │ KEKKEI MŌRA │ taijutsu │ kekkei mōra │ — │ — │ — │ DB4 mini
JUTSU │ Tomogoroshi no Haikotsu │ All-Killing Ash Bones │ KEKKEI MŌRA │ ninjutsu │ kekkei mōra │ ofensivo │ todos │ Ootsutsuki Kaguya │ DB4
JUTSU │ Toomegane no Jutsu │ Telescope Technique │ A │ ninjutsu │ — │ suplementar │ longo │ Third Hokage │ DB1
JUTSU │ Tsubaki no Mai │ Dance of the Camellia │ KEKKEI GENKAI │ taijutsu │ kekkei genkai │ ofensivo │ curto │ Kimimaro │ DB2
JUTSU │ Tsukuyomi │ Tsukuyomi │ KEKKEI GENKAI │ genjutsu │ kekkei genkai │ suplementar │ curto │ Uchiha Itachi │ DB2
JUTSU │ Tsunoori │ Horn Breaking │ — │ taijutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Tsuuga │ Passing Fang │ D │ taijutsu │ — │ ofensivo │ curto a médio │ Inuzuka Kiba, Akamaru │ DB2
JUTSU │ Tsuuten Kyaku │ Heavenly Foot of Pain │ C │ taijutsu │ — │ ofensivo │ curto │ Tsunade │ DB2
JUTSU │ Uchiha Gaeshi │ Uchiha Return │ B │ ninjutsu │ — │ ofensivo/defensivo │ curto │ Uchiha Madara, Uchiha Obito │ DB4
JUTSU │ Ukojizai no Jutsu │ Art of Rain Liberation │ — │ ninjutsu │ — │ suplementar │ todos │ Pain │ DB3
JUTSU │ Uzumaki Naruto Nisen Rendan │ Uzumaki Naruto Two Thousand Combo │ A │ ninjutsu │ — │ ofensivo │ curto │ Uzumaki Naruto │ DB2
JUTSU │ Uzumaki Naruto Rendan │ Uzumaki Naruto Combo │ B │ ninjutsu │ — │ ofensivo │ curto │ Uzumaki Naruto │ DB1
JUTSU │ Yagai │ Night Guy │ S │ taijutsu │ — │ ofensivo │ curto │ Might Guy │ DB4
JUTSU │ Yamata no Jutsu │ Eight-Branches Technique │ S │ ninjutsu │ — │ ofensivo/defensivo/suplementar │ todos │ Orochimaru │ DB3
JUTSU │ Yanagi no Mai │ Dance of the Willow │ KEKKEI GENKAI │ taijutsu │ kekkei genkai │ ofensivo │ curto │ Kimimaro │ DB2
JUTSU │ Yasaka no Matagama │ Yasaka no Matagama │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ ofensivo │ longo │ Uchiha Itachi, Uchiha Madara │ DB4
JUTSU │ Yasogami Kuugeki │ Eighty Gods Vacuum Attack │ KEKKEI MŌRA │ taijutsu │ kekkei mōra │ ofensivo/defensivo │ curto a médio │ Ootsutsuki Kaguya │ DB4
JUTSU │ Yomotsu Hirasaka │ Yomotsu Hirasaka │ KEKKEI MŌRA │ ninjutsu │ kekkei mōra │ suplementar │ — │ Ootsutsuki Kaguya │ DB4
JUTSU │ Yosakugiri │ Yosaku Cut │ — │ taijutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Youton Chakura Moudo │ Lava Release Chakra Mode │ KEKKEI GENKAI │ taijutsu │ kekkei genkai │ — │ — │ — │ DB4 mini
JUTSU │ Youton: Gomudama │ Lava Release: Rubber Ball │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ — │ — │ — │ DB4 mini
JUTSU │ Youton: Gomuheki │ Lava Release: Rubber Wall │ KEKKEI GENKAI │ ninjutsu │ kekkei genkai │ — │ — │ — │ DB4 mini
JUTSU │ Zankuuha │ Decapitating Airwaves │ D │ ninjutsu │ — │ ofensivo │ curto │ Abumi Zaku │ DB1
JUTSU │ Zankuukyokuha │ Extreme Decapitating Airwaves │ C │ ninjutsu │ — │ ofensivo │ curto a médio │ Abumi Zaku │ DB1
JUTSU │ Zekka Konzetsu no In │ Tongue Curse Eradication Seal │ — │ ninjutsu/fuinjutsu │ — │ — │ — │ — │ DB4 mini
JUTSU │ Zessen Baku │ Tongue Bind │ SENJUTSU │ ninjutsu │ senjutsu │ ofensivo/suplementar │ todos │ Shima │ DB3
JUTSU │ Zessen Zan │ Tongue Blade │ SENJUTSU │ ninjutsu │ senjutsu │ ofensivo │ todos │ Fukasaku │ DB3
JUTSU │ Zesshi Nensan │ Tongue Tooth Sticky Acid │ — │ ninjutsu │ — │ ofensivo │ todos │ Katsuyu │ DB2
```
