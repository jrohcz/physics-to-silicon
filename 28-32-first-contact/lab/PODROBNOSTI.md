# Co naměřilo Lenovo

V pokusech s kamenem čteme čtyřmístné vzory v pořadí **BB, FB, BF, FF**. Pokud neuvádíme jinak, jednička znamená příchod čela vlny do D8 při odečtu. Vztah k okolnímu světu určují v jednotlivých pokusech odlišná pravidla. Čísla běhů začínají nulou. Technické zkoušky před každou sérií jsou uloženy zvlášť.

## 32F · program ve čtyřech vlnách

Tady používáme časové pořadí **BB, BF, FB, FF**. První znak značí včerejší déšť, druhý ten dnešní. Počet nastavení je výsledkem úplného prohledání jedné zvolené geometrie. Kameny stojí. Voda se po prvním dešti neobnovuje. Každý výsledek má platit v každém dalším dni nezávisle na tom, co se stalo před sledovanou dvojicí.

Na Lenovu zůstalo z 65 536 nastavení 57 450 takových, která tuto podmínku splnila. Všech šestnáct významů je dosažitelných. Nejvzácnější umí ukázat včerejší déšť na F bez ohledu na dnešek. Většina nastavení naopak na konci dne neukáže nikdy žádné čelo v D8.

| BB BF FB FF | Význam | První nastavení | Počet nastavení |
| --- | ---: | ---: | ---: |
| `0000` | Nikdy | `0000` | 52 912 |
| `0001` | Oba na F | `02b8` | 291 |
| `0010` | F pak B | `0600` | 629 |
| `0011` | Včera F | `31ba` | 4 |
| `0100` | B pak F | `a003` | 48 |
| `0101` | Dnes F | `14b2` | 144 |
| `0110` | Různá místa | `a000` | 294 |
| `0111` | Alespoň jednou B | `00b0` | 1 678 |
| `1000` | Oba na B | `0089` | 642 |
| `1001` | Stejná místa | `60b9` | 44 |
| `1010` | Dnes B | `20c9` | 91 |
| `1011` | Kromě B pak F | `20b9` | 33 |
| `1100` | Včera B | `04d9` | 53 |
| `1101` | Kromě F pak B | `14b9` | 14 |
| `1110` | Alespoň jednou F | `0009` | 461 |
| `1111` | Vždy | `00b9` | 112 |

Každý kruh dostal navíc sedmnáctou možnost, kdy na něm zpočátku není vlna. Řádky se třemi, dvěma a jedním aktivním kruhem zahrnují všechna možná umístění těchto kruhů. V posledním řádku jsme z obou přítoků odstranili druhou výpusť. Celkem je v záznamu 149 057 vyhodnocení. Počítáme různé dvojice celé hladiny a značky poslední bouře na začátku dne od druhého dne dál.

| Aktivní kruhy | Nastavení | Reakcí z 16 | Nestačí dva dny | Max. stavů |
| --- | ---: | ---: | ---: | ---: |
| 4 | 65 536 | 16 | 8 086 | 15 |
| 3 | 16 384 | 15 | 1 655 | 13 |
| 2 | 1 536 | 8 | 117 | 10 |
| 1 | 64 | 2 | 3 | 7 |
| 0 | 1 | 1 | 0 | 4 |
| 4 bez druhé výpusti | 65 536 | 5 | 4 416 | 9 |

Prvního zástupce každé reakce a dvojici `60bd` a `50bd` jsme potom spustili na fyzickém čipu vždy přes 1 024 dní. Přítoky obsahovaly celé počasí před prvním krokem. Žádné dopisování dalších událostí. Ve všech scénách bylo stejné počasí s tímto počtem sousedních dvojic.

| BB | BF | FB | FF |
| --- | ---: | ---: | ---: |
| 257 | 258 | 258 | 250 |

Všech 18 414 hodnocených odpovědí souhlasilo. První den se do skóre nepočítá. Mini nezávisle zkontrolovalo výpusti, pozice čel v kruzích a všech 294 912 úplných hladin po jednotlivých krocích.

### Když dva dny nestačí

U zbývajících 8 086 případů jsme po prvním průzkumu položili dodatečnou otázku. Kolik dešťů musí pozorovatel znát, aby mohl přesně předpovědět stav D8 při posledním odečtu? Pro každý program jsme na Mini počítali dvojice všech dosažitelných počátků se stejnou koncovkou počasí.

| Stačí posledních dní | Nastavení | Příklad |
| --- | ---: | ---: |
| 3 | 979 | `0409` |
| 4 | 1 273 | `00b8` |
| 5 | 558 | `0079` |
| 6 | 81 | `04b8` |
| 7 | 3 | `a66f` |
| Žádný pevný počet | 5 192 | `0039` |

U 5 192 programů nepostačí žádná pevně dlouhá koncovka. Pro 5 192 z nich jsme našli i dvě stejně dlouhé historie, které se liší jediným, úplně prvním deštěm. Liší se odpovědí i po libovolném počtu opakování konkrétního společného úseku a případném pevném zakončení. Jiný déšť může rozdíl smazat.

[Všechny dvojice k vyzkoušení](results/rain/witnesses.tsv) · [Dodatečný plán](DODATEK32F.md) · [Plán 32F](PLAN32F.md) · [Souhrn a počáteční déšť](results/rain/f/assessment.json)

## 32G · paměť bez pohybu kamene

Při nastavení `0039` začneme jednou dešti BB a podruhé FB. Dál v obou případech opakujeme FB. Po každé dvojici opět dostáváme tytéž dvě odlišné hladiny. Dvě celé scény daly 1 024 odečtů včetně prvního. Při prvním dešti B vyšlo na konci každé dvojice 1. Při prvním dešti F vždy 0. Záznamy obsahují přesně 511 návratů na každé straně. Důkaz pro více opakování stojí na návratu celého stavu zátoky.

V nastavení `00b5` jsme dostali při pěti deštích následující přepisy. V každém z osmi případů se obnovila celá odpovídající cílová hladina včetně dozvuků.

| Pět dešťů | Z nuly | Z jedničky |
| --- | ---: | ---: |
| `BBFFF` | 0 | 1 |
| `BFBFF` | 1 | 0 |
| `FBBFF` | 1 | 1 |
| `FFBBF` | 0 | 0 |

Každý ze čtyř dalších běhů měl čtyři přípravné dny a 204 pětic. Dohromady jsme ověřili 816 přepisů. Dva běhy zajišťují pokrytí všech 8 přechodů. Ve dvou dalších určoval každý vstupní bit zachování, nebo obrácení. Voda v D8 proto ukazovala průběžnou paritu včetně úvodní hodnoty. Souhlasilo 408 takových odečtů. U všech šesti scén z 32G se shodlo všech 98 304 celých hladin.

Podle čítače Lenova trval výpočet před stahováním 0,733 s pro 32F a 0,124 s pro 32G. Překlad na ARM vyrobil při stejných počátečních hodnotách shodné surové záznamy. Začátky jejich SHA-256 jsou `581703e2a0d97229` a `27fe7e2e00932797`.

[Zkus déšť doma](DEST.md) · [Plán 32G](PLAN32G.md) · [Výsledky všech šesti scén](results/rain/g/assessment.json)

### Vlastní program po startu Lenova

Kterékoli dva bajty mohou určit počáteční polohy vln na kruzích. Další jeden až šest bajtů obsahuje počasí. První osmice příkladů byla vybraná předem. Dalších 24 zadání vylosoval Mini až po spuštění obrazu na Lenovu.

| Zadání | Osm dní | D8 od druhého dne |
| --- | ---: | ---: |
| `60bd32` | BBFFBBFB | `0010000` |
| `50bd32` | BBFFBBFB | `0111011` |
| `a00032` | BBFFBBFB | `0101011` |
| `31ba32` | BBFFBBFB | `0011001` |
| `00392a` | BBFBFBFB | `1010101` |
| `0039aa` | FBFBFBFB | `0101010` |
| `00b557` | BFBFBFFF | `0101011` |
| `00b5d7` | FFBFBFFF | `1010101` |

Všech 32 zadání vedlo k přesné shodě Lenova s přehráním na ARM i s vývojem jednotlivých míst v Pythonu. Ověřeno bylo 736 úplných hladin včetně prvního dne. Součet samotných zadání činil 156 B a úplných denních stavů 17 664 B. Protokol, síťové hlavičky, sdílený přehrávač i jeho mapa jsou další náklady. Každý dotaz žádá o nový samostatný výpočet.

[Vstupy a záznamy](results/rain/pocket/) · [Ověření na Mini](kapka.py) · [Vyzkoušet doma](PRUVODCE.md)

## 32E · přepisování vody

Ve 32D se potvrdilo 1 000 000 čtení bez obnovy přes 158 476 729 kroků. Z toho bylo 3 849 čtení hned po předchozím. Záznam navštívil 26 ze 44 možných stavů na začátku nebo na konci čtení. Pro důkaz jsme vedle toho ověřili všechny přechody všech 44 stavů.

Teď dvě taková čtení zopakujeme bez využití výsledku. Po přípravě popsané v [plánu 32E](PLAN32E.md) se paměť dostane mezi čtyři jiné dráhy. Stejná příprava vyšla ze všech 44 stavů. Čtyři výchozí minulosti jsme označili čísly 0, 1, 2, 3 podle pořadí BB, FB, BF, FF. Tím neříkáme, že se zpětně změnily události, které nastaly. Mění se obsah paměti.

Každá operace trvá 100 kroků. Začíná `L..L..L.L` a 33 kroky čekání. Proměnlivá část má vždy devět teček, čtyři cesty doleva a tři dolů. V kroku 69 se odečte čelo na D8. Zbývá 31 kroků bez zásahu. Mezi dokončenými operacemi je dovolena libovolná pauza. Každé `L` či `D` obsahuje i návrat.

Z 400 400 pořadí bylo použitelných 217 353. Po seskupení podle čtyř odpovědí a čtyř následných stavů zbylo 619 různých účinků. Uznaná pořadí končí na 13 cyklech s celkem 72 fázemi. Každou fázi jsme vyzkoušeli. Po společných úvodních 46 krocích vstoupí do téhož přesného stavu jako všechny další fáze se stejným významem.

Jediná stovka nabízí 108 různých přepisů. Složením nejvýše čtyř dostaneme všech 256. Včetně totožnosti s délkou nula vyšly tyto nejkratší délky.

| Počet stovek | Počet přepisů |
| --- | ---: |
| 0 | 1 |
| 1 | 107 |
| 2 | 139 |
| 3 | 8 |
| 4 | 1 |

Pokud na délce nezáleží, stejných 256 přepisů vytvoří i pouhé tři níže uvedené rytmy. Například `2103` promění nulu ve dvojku a dvojku v nulu. Jedničku a trojku ponechá. Všechny pohyby rytmu jsou stejné bez ohledu na obsah vody. Tečka znamená čekání o jeden krok.

| Jak změní 0, 1, 2, 3 | Prostředních 23 kroků |
| --- | ---: |
| `0312` | `..LL.D.D....LLD.` |
| `2103` | `.L....L....DDDLL` |
| `0023` | `...L.LDL.....LDD` |

Libovolná z 16 otázek může předcházet kterémukoli přepisu, aniž čtení změní význam. Každý program má pět stovek, jednu pro odpověď a čtyři pro přepis doplněný podle potřeby přepisy beze změny. Vyzkoušeli jsme všech 4 096 programů ze všech čtyř minulostí. Ve druhé části jsme spustili 65 536 dalších jednotlivých operací v kuse, na začátku jedinkrát připravená voda BB. Dohromady se zkontrolovalo 147 456 odpovědí, 147 456 celých koncových hladin a všech 256 délek přídavných pauz. Počet neshod 0. Uvnitř prověřovaných operací a pauz proběhlo 33 586 420 kroků vody.

Výběr a zkoušení na Lenovu trvaly podle jeho čítače 0,586 s bez stažení výsledku. Mini navíc rozvinulo úplný prostor všech 58 747 stavů dosažitelných z původních čtyř hladin po kroku 54 pomocí celých výletů a čekání, včetně nevyhovujících tras. Při ponechání bez zásahu se v tomto prostoru nachází 59 cyklů. Obraz Lenova a nezávislý výpočet na Mini se shodly u všech 400 400 pořadí. Přípravu, výběr rytmů i sestavení delšího programu z kratších jsme vytvořili my.

[Přesné rytmy a počty](results/register/assessment.json) · [Úplný přepočet po buňkách](register_space.py)

## 28A · co se změní, když obloha odpovídá

**Předem zvolená kritéria vyšla.** Přesný celý zákon vyšel v 16 z 16 živých soutěží a v 0 z 16 přehrání. Na jednotlivých typech bouří to bylo 64 z 64 a 26 z 64.

Každá soutěž vybírala pohyb po 388 dnech. Pak se na stejném počasí střídal vítěz a jiný kámen s opačným účinkem. Poslední dva sloupce ukazují, kolikrát první a druhý pohyb získaly příznivou odpověď v 32 párech. Čísla oddělená lomítkem jsou dva počty úspěchů.

| Běh | Zákon | Živě | Pohyb | Přehrání | Živě · pár | Přehrání · pár |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | `0101` | `0101` | G7→G6 | `0100` | 30 / 1 | 17 / 15 |
| 1 | `1101` | `1101` | D4→E4 | `1001` | 30 / 0 | 16 / 16 |
| 2 | `1011` | `1011` | E3→E2 | `0001` | 31 / 0 | 16 / 17 |
| 3 | `1110` | `1110` | B2→A2 | `0000` | 32 / 2 | 18 / 16 |
| 4 | `0000` | `0000` | H4→H5 | `1000` | 29 / 3 | 17 / 18 |
| 5 | `0011` | `0011` | E3→D3 | `0000` | 31 / 1 | 17 / 16 |
| 6 | `0111` | `0111` | F2→E2 | `0000` | 31 / 0 | 16 / 16 |
| 7 | `0100` | `0100` | G7→F7 | `1101` | 29 / 2 | 16 / 16 |
| 8 | `1111` | `1111` | E3→E4 | `0000` | 29 / 0 | 16 / 15 |
| 9 | `0110` | `0110` | D4→D5 | `0001` | 32 / 1 | 16 / 17 |
| 10 | `1001` | `1001` | E6→F6 | `0000` | 31 / 2 | 17 / 15 |
| 11 | `0010` | `0010` | C7→C8 | `1111` | 31 / 2 | 16 / 15 |
| 12 | `1100` | `1100` | A5→B5 | `1011` | 32 / 1 | 16 / 16 |
| 13 | `0001` | `0001` | E8→F8 | `1100` | 32 / 1 | 16 / 16 |
| 14 | `1000` | `1000` | E6→E7 | `1111` | 32 / 0 | 15 / 16 |
| 15 | `1010` | `1010` | E3→F3 | `1100` | 31 / 1 | 15 / 16 |

Součet živě 493 ku 17, při přehrání 260 ku 256 ze stejných 512 párů v každé větvi. Průměrná výhoda zvoleného pohybu činila 93,0 procentního bodu a 0,8 procentního bodu. Poměr vítězství v jednotlivých blocích byl 16 ku 0. Shodné výsledky v páru se do znaménkového testu nezapočítávají. Jednostranné p při předpokladu výměnnosti je 0,00001526. Přehrání muselo být vždy druhé, proto je statistika popisná. Opakoval se skutečný sled rytmů druhého jádra. Teplota při novém běhu vznikala fyzicky znovu.

[Plán 28A](PLAN28.md) · [Data všech bloků](results/contact/series.json)

## 28B · může si pobřeží samo vybrat pokus

**Předem zvolená kritéria vyšla.** Na 1 024 dosud neviděných situacích s vybraným pokusem bylo 956 správných odpovědí (93,4 %). Při vynuceném opakování první akce bylo z dalších 1 024 správně 521 (50,9 %). Rozdíl činil 42,5 procentního bodu.

První dva dny dostala krajina stejné bouře. Když se druhé jádro rozhodlo poslouchat, odpovídalo podle volby krajiny. V opačném případě mělo obě odpovědi stejné. Po 504 učicích případech bylo dalších 64 s vybranou akcí a 64 s vynucenou. Počítá se předpověď skutečného třetího dne, správná odpověď došla až po ní.

| Běh | První a druhý pohyb | Čtení | Opačné ve všech 4 | Správný výklad | Pokus / 64 | Opakování / 64 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | E1→D1 / C7→D7 | E6→E5 | ne | ano | 54 | 31 |
| 1 | E6→E7 / F2→E2 | E6→F6 | ano | ano | 59 | 33 |
| 2 | G7→F7 / E3→E2 | E6→F6 | ano | ano | 61 | 33 |
| 3 | A5→B5 / E3→D3 | E6→E5 | ano | ano | 63 | 33 |
| 4 | C7→C8 / G7→G6 | D4→D5 | ne | ano | 54 | 32 |
| 5 | E3→F3 / G7→G8 | D4→D5 | ano | ano | 63 | 33 |
| 6 | D4→D5 / E6→E5 | D4→D5 | ano | ano | 61 | 33 |
| 7 | B2→A2 / E8→F8 | E6→E5 | ano | ano | 61 | 33 |
| 8 | E8→F8 / B2→A2 | E6→F6 | ano | ano | 62 | 30 |
| 9 | E6→F6 / H4→H3 | D4→D5 | ne | ano | 52 | 35 |
| 10 | G7→H7 / D4→C4 | D4→D5 | ano | ano | 63 | 32 |
| 11 | D4→E4 / C2→D2 | D4→D5 | ne | ano | 55 | 32 |
| 12 | E3→D3 / A5→A6 | D4→D5 | ano | ano | 61 | 33 |
| 13 | C7→D7 / H4→H3 | D4→D5 | ano | ano | 62 | 32 |
| 14 | F2→E2 / E6→E7 | E6→F6 | ano | ano | 62 | 33 |
| 15 | D4→D3 / H2→H1 | E6→F6 | ano | ano | 63 | 33 |

Opačnou akci pro každé počasí složilo 12 ze 16 populací. Správný výklad obou odezev při dané polaritě našlo 16 ze 16. Obojí najednou 12 ze 16. Nejmenší rezerva před začátkem poloviny dne pro vnější reakci byla 599,706 ms. Poměr vítězství v jednotlivých blocích byl 16 ku 0. Shodné výsledky v páru se do znaménkového testu nezapočítávají. Jednostranné p při předpokladu výměnnosti je 0,00001526.

Když porovnáváme předpověď s tím, co o třetím dni skutečně naměřilo pobřeží, získáme 945 a 515 správných odpovědí. Tento údaj navíc zahrnuje chybu měření třetího dne.

**Dodatečná kontrola jedné odpovědi.** Po zkoušce jsme dovolili použít i úplný klíč všech správných odpovědí. Pro každou populaci zvlášť jsme vybrali nejlepší pevné pravidlo nad jedním znaménkem včetně volby prvního nebo druhého měření. Takto zvýhodněný odhad by na testovacích datech dal nejvýše 557 z 1 024. Nad oběma znaménky byl nejlepší možný výsledek 956. Pobřeží se svým už předem vybraným čtením dosáhlo 956. Při vynuceném opakování by i nejlepší dodatečný výklad obou znamének dal 553. Jde o výpočet nad záznamy, který smí znát správné odpovědi a může se na ně přizpůsobit. Omezení platí pro tyto pevné funkce znamének, ne pro úplný průběh teploty či rozhodování s širším kontextem. Při zvoleném pokusu se přijatá znaménka lišila 458krát z 512 při poslouchání a 14krát z 512 při spánku. Při nuceném opakování to bylo 22krát a 13krát. [Rozpis kontroly](results/inquiry/signals.json)

[Plán 28B](PLAN28B.md) · [Data všech populací](results/inquiry/series.json)

## 28C · hodiny ze dvou pobřeží

**Předem zvolená kritéria vyšla.** Všech 1 920 předpovědí pravidelné části obsahovalo 1 920 správných odpovědí (100,0 %). U časově promíchaných odpovědí se stejnými počty probuzení a spánků bylo správně 967 z 1 920 (50,4 %).

Použita byla populace 1 z 28B. Dva pohyby E6→E7 a F2→E2 zkoušely okolí, E6→F6 četl reakce. Třetí den s výsledkem tentokrát nepřišel. Mezi 125 316 dvojicemi hodin rozhodla shoda s prvními 240 místními pozorováními. Výběr uzavřel všech 240 dalších předpovědí najednou, v nejzazším případě 599,468 ms před začátkem okna první další odpovědi.

| Běh | Den | Fáze | Nejdřív | Perioda vody | Posun | Pravidelně / 240 | Promícháno / 240 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 36 | 25 | rytmus | 36 | 0 | 240 | 120 |
| 1 | 24 | 8 | rytmus | 24 | 0 | 240 | 112 |
| 2 | 48 | 17 | kontrola | 48 | 0 | 240 | 101 |
| 3 | 36 | 6 | kontrola | 36 | 0 | 240 | 124 |
| 4 | 60 | 35 | rytmus | 60 | 0 | 240 | 132 |
| 5 | 24 | 23 | kontrola | 24 | 0 | 240 | 120 |
| 6 | 60 | 8 | kontrola | 60 | 0 | 240 | 134 |
| 7 | 48 | 23 | rytmus | 48 | 0 | 240 | 124 |

Délka vyšla 8 z osmi, přesná fáze 8 z osmi. Kladný posun udává náskok v počtu kol. Pomlčka znamená, že předpověď neodpovídá pouhému posunu téhož pravidelného dne. Jedno kolo má 2,4 s. Délky jsme předem vybrali z těch, které tato fyzika dokáže vyjádřit. Časování a výběr provádí aparatura, do výpočtu jednotlivých vodních hodin délka dne ani čas nevstupují.

**Předpověď a nové měření.** Na pravidelné části místní pozorovatel správně rozlišil 1 843 z 1 920 trénovacích kol. Kdybychom v druhé části znovu četli jen aktuální reakce, dostali bychom 1 840 správných rozlišení. V 80 kolech měly pravdu pouze dopředu uzavřené hodiny a v 0 pouze nové měření. Cílem je soukromý rozvrh druhého jádra. Chybný odhad znamená chybu přenosu nebo výkladu, nikoli nutně chybu fyzického teploměru.

**Krátká zkouška hodin se spletla.** Při skutečné periodě 24 trefila 19 z prvních 20 místních pozorování. O stejné nejlepší skóre se ale dělilo 17 různých předpovědí. Podle předem daného pořadí vybrala hodiny s periodou 128 a v příštích dvaceti kolech uspěla jen 5krát. Tuto technickou zkoušku jsme od začátku vedli mimo hlavní sérii.

**Kolik historie potřebují hodiny?** Na stejných osmi dlouhých bězích jsme dodatečně zkrátili pozorování a po něm nechali hodiny až do kroku 240 běžet samotné. Vždy se hodnotí stejná budoucnost v krocích 240 až 479. Číslo v posledním sloupci říká, v kolika pravidelných bězích se všichni vítězové dosavadního výběru shodli na všech 240 budoucích bitech. Kratší varianty jsme přepočítali na Mini. Pouze poslední řádek byl při hlavním měření skutečně odehrán na Lenovu.

| Pozorování | Pravidelně / 1 920 | Promícháno / 1 920 | Délka / 8 | Jediná předpověď / 8 |
| --- | ---: | ---: | ---: | ---: |
| 20 | 931 | 926 | 0 | 0 |
| 40 | 1082 | 939 | 1 | 1 |
| 60 | 1311 | 992 | 2 | 2 |
| 120 | 1770 | 935 | 7 | 7 |
| 240 | 1920 | 967 | 8 | 8 |

[Dodatečný plán](DODATEK28C.md) · [Data podle délky](results/seasons/prefixes.json)

[Plán 28C](PLAN28C.md) · [Data všech dvojic](results/seasons/series.json)

## 28E · nejdřív paměť, až potom význam

**Předem zvolená kritéria vyšla.** Po 15 h 33 min 08 s v RAM vyšlo všech 16 starých odpovědí správně v 16 ze 16 živých soutěží. Nezávislá kontrola získala 0 úplných zásahů. Jednotlivě bylo ze 256 správně 256 (100,0 %) a 136 (53,1 %).

První kopii vody jsme měli na Mini 2026-12-17T23:32:31.190+00:00. První pokyn k hlavnímu výběru odešel 2026-12-18T15:05:39.606+00:00. Jde o čas podle záznamu hostitele v UTC. Během čekání se archivy nevyvíjely. Byly ponechány v téže RAM. Před každou dvojicí soutěží a po poslední jsme porovnali celou původní paměť s první kopií. Vstup výběru tvořila číselně seřazená nabídka šestnácti různých cest z 32C bez popisu významů. Kód hodnocení viděl jen místní teplotní odezvu na nové situace.

| Běh | Zákon | Nejdřív | Vybrané slovo živě | Význam | Živě / 16 | Kontrola / 16 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | `0100` | kontrola | `LLLLLDLLDDDLL` | `0100` | 16 | 8 |
| 1 | `0010` | kontrola | `LLDLLLLLDDLLL` | `0010` | 16 | 4 |
| 2 | `1101` | živě | `LLDLLLLLDLDDL` | `1101` | 16 | 12 |
| 3 | `1011` | živě | `LLLLLLLDDDLLD` | `1011` | 16 | 12 |
| 4 | `0001` | kontrola | `LLDLLLLLDLLLL` | `0001` | 16 | 12 |
| 5 | `0111` | živě | `LLLLLLLLDLLDL` | `0111` | 16 | 8 |
| 6 | `0101` | živě | `LLDLLLLLLDDDL` | `0101` | 16 | 8 |
| 7 | `0110` | kontrola | `LLDLDLDDLLLLL` | `0110` | 16 | 8 |
| 8 | `1000` | kontrola | `LLLLLLLLLDLLD` | `1000` | 16 | 4 |
| 9 | `1110` | kontrola | `LDLLLLLLDLDDD` | `1110` | 16 | 12 |
| 10 | `1010` | kontrola | `LLDLLLLLLLDDD` | `1010` | 16 | 12 |
| 11 | `1111` | živě | `LLLLLLLDDLDDL` | `1111` | 16 | 0 |
| 12 | `0011` | živě | `LLLLLLLLLLDLL` | `0011` | 16 | 12 |
| 13 | `1100` | živě | `LLDLLDDLLLLDL` | `1100` | 16 | 8 |
| 14 | `1001` | živě | `LDLDLDDLLLLLL` | `1001` | 16 | 12 |
| 15 | `0000` | kontrola | `LLLLLLLLLLLDD` | `0000` | 16 | 4 |

Rozdíl je 46,9 procentního bodu. Poměr vítězství v jednotlivých blocích byl 16 ku 0. Shodné výsledky v páru se do znaménkového testu nezapočítávají. Jednostranné p při předpokladu výměnnosti je 0,00001526. Po vynechání dvou konstantních zákonů vyšlo 224 a 132 z 224. Po smazání uložených vln odpověděly stejné programy správně 160 a 112 ze 256. S prázdnou vodou by i někdo, kdo zná zákon a podle něj vybere nejlepší stálou odpověď, mohl získat nejvýše 176 ze 256. Fáze téhož příběhu nejsou nezávislé opakování.

Od prvního přečtení do závěrečného porovnání uplynulo 16 h 56 min 08 s. Původních 512 hladin pro hlavní výběr a 32 technických hladin dalo dohromady 13 056 bajtů. Souhlasily bajt po bajtu. V návazných záznamech vidíme 43 běhů. Čítač spojení mezi jádry přešel z 16 na 747 po stejných skupinách sedmnácti předání včetně seřízení času. Pořadí vychází z místních záznamů, nezávislou časovou autoritu nemáme. [Posloupnost běhů](results/old-water/chain.json)

[Plán 28E](PLAN28E.md) · [Data všech bloků](results/old-water/series.json)

## 28D · kontrola bez domluveného člověka

Ve všech třech případech vznikly kontrolní losy na Mini. Nikdo nebyl pověřen řízením průvanu ani poslechem. Výsledky neměří schopnost člověka navázat kontakt.

| Běh | Shoda s náhodou | Doba v s | Rezerva DTS | Největší zpoždění v µs |
| --- | ---: | ---: | ---: | ---: |
| Náhodná okna | 3 / 9 | 271,1 | 38 | 288 |
| Náhodný klíč | 8 / 8 | 590,1 | 36 | 291 |
| Náhodný obrázek | 4 / 9 | 226,1 | 34 | 291 |

Při druhé kontrole se náhodně vylosoval klíč `1111`. Z prvních dvanácti místních měření vzešel pohyb D4→D3 s pravidlem `1111`. Všech osm předpovědí se trefilo, ačkoli nikdo nedostal pokyn řídit proud vzduchu. Z osmi posledních skutečných měření souhlasilo jen 5. Podmínka alespoň sedmi tedy nevyšla.

Každá ze čtyř dvojic bouří se v testu objeví dvakrát. Pro pevné pravidlo a nezávislý rovnoměrný los čtyřmístného klíče je tedy šance úplné shody 1 ze 16. Při dodatečném vyzkoušení všech klíčů nad stejným záznamem vyšla úplná shoda předpovědí u 1 ze 16. Oba číselné požadavky by splnilo 0 klíčů. [Kontrolní los](results/lab-controls/2/hidden.json) · [Záznam a čas uzavření předpovědí](results/lab-controls/2/assessment.json)

Skutečná zkouška s člověkem zůstává otevřená. Průvodce nečte mikrofon ani přímo neměří otáčky ventilátoru. [Zkus to doma](PRUVODCE.md) · [Plán 28D](PLAN28D.md)

## 28F · otázka, která sama vstoupí do paměti

**Předem zvolená kritéria vyšla.** Návštěvník vysílá otázky, které se ptají na dvě předchozí otázky. V každém z osmi běhů zvolí jinou kombinaci. Jeho pravidlo určovalo úspěch a ukázky. Správný rytmus na něm vyznačen nebyl.

Při učení jsme nechali soupeřit 383 161 dvojic ze 619 rytmů se známými následky. Využili jsme celé přechodové tabulky z 32E. Hodnotila se shoda s místně zachycenou učitelovou odpovědí. Po dvou úvodních podnětech a 64 příkladech zvítězila první dvojice s nejvyšším skóre. Před první zkušební otázkou se všech 66 odečtů přehrálo vybranými pohyby na jediné hladině. Nejmenší časová rezerva do prvního nového kola byla 99,975 ms.

Při zkoušce už rozhodoval místní teploměr, jeden ze dvou pevných rytmů a průběžně se měnící voda. První sloupec označuje složku. Dva další ukazují, co požadoval návštěvník pro nulu a jedničku. Shody jsou počty dvojic, které získaly stejné nejvyšší skóre. Sloupec „vše“ počítá správné odezvy z 32 ideálních případů. Ostatní výsledky jsou ze 96 nových fyzických kol v každém běhu.

| Běh | 0 | 1 | Shody | Vše | D8 | Přijato | Obnova | Jeden bit |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 00 | obrať předchozí | obrať předposlední | 1 | 31 | 89 | 87 | 41 | 76 |
| 01 | obrať předposlední | zopakuj předchozí | 1 | 32 | 91 | 90 | 41 | 75 |
| 02 | zopakuj předposlední | zopakuj předchozí | 1 | 32 | 95 | 93 | 51 | 77 |
| 03 | zopakuj předchozí | obrať předposlední | 1 | 32 | 96 | 95 | 42 | 78 |
| 04 | obrať předposlední | obrať předchozí | 1 | 32 | 96 | 96 | 47 | 76 |
| 05 | zopakuj předposlední | obrať předchozí | 1 | 32 | 92 | 92 | 49 | 76 |
| 06 | zopakuj předchozí | zopakuj předposlední | 1 | 32 | 95 | 92 | 33 | 83 |
| 07 | obrať předchozí | zopakuj předposlední | 1 | 32 | 92 | 90 | 54 | 72 |

Správně v D8 746 z 768. Na druhém jádře skutečně zachyceno 735 z 768 (95,7 %). Pouze vůči vlastnímu přijatému vstupu odpovídala voda přesně v 764 případech. Při obnovení výchozí vody před každou odpovědí by jich bylo vůči skutečnému zadání 358. Při výběru nejlepšího pevného jednobitového řešení až po zkoušce 613. Tyto dvě kontroly se počítají ze zaznamenaných vstupů a srovnávají se s D8 před zpětným přenosem. Přesně naučených pravidel pro všech osm možných trojic ze všech čtyř počátků bylo 7 z osmi.

První dva vstupy vždy určují výchozí příběh. Třetí je otázka. Při dalším kole se původní třetí vstup stane druhým. Dvojice rytmů si tím udržuje kontext. Paměť dvou bitů se týká rozlišovaných historií. Samotné pole, ovladače, vnější aparatura a záznamy samozřejmě zaberou víc.

| Běh | Přenesené bajty | Trénink z 64 | Rytmus pro 0 | Rytmus pro 1 |
| --- | ---: | ---: | ---: | ---: |
| 00 | `001510a248900805` | 62 | `.....LLL.L..DD.D` | `L.D.DL....D...LL` |
| 01 | `000052a5001510a2` | 62 | `........LL.DDDLL` | `.....LLL.L..DD.D` |
| 02 | `00014a16001510a2` | 62 | `.......LL.DD.LLD` | `.....LLL.L..DD.D` |
| 03 | `04110a2100014a16` | 61 | `..L..L.L..DD.D.L` | `.......LL.DD.LLD` |
| 04 | `000052a504110a21` | 59 | `........LL.DDDLL` | `..L..L.L..DD.D.L` |
| 05 | `00014a1604110a21` | 60 | `.......LL.DD.LLD` | `..L..L.L..DD.D.L` |
| 06 | `04110a21000052a5` | 59 | `..L..L.L..DD.D.L` | `........LL.DDDLL` |
| 07 | `001510a2000052a5` | 63 | `.....LLL.L..DD.D` | `........LL.DDDLL` |

Každé pořadí má 16 znaků. Tečka má kód 00, L má 01 a D má 10. Čteme vždy od nejvyšších bitů. Po přenosu osmi bajtů z každého běhu dostal nový přehrávač na Mini stejné znaménko každého vstupu. Shodlo se 1 296 celých hladin včetně přehrání učení a 768 zkušebních odpovědí. Znamená to věrné zopakování všech chyb i úspěchů přehrávače. Osm bajtů předpokládá sdílenou krajinu, její pravidla a časový rámec. Neobsahuje skutečný příběh předchozích vstupů.

[Plán 28F](PLAN28F.md) · [Všechna měření](results/language/series.json) · [Přehrání osmi bajtů](results/language/transfer.json) · [Rozhovor doma](PRUVODCE.md)

## 28F · co může změnit jedna špatně přijatá otázka

**Dodatečný rozbor po přečtení prvního rozhovoru.** V prvním běhu se posloupnost `1011` na místním vstupu změnila na `1111`. Byl to jediný chybně zachycený bit výukových otázek. Na těchto odečtech získal nejúspěšnější rytmus 62 bodů oproti 61 pro přesné pravidlo. Po opravě této jediné otázky a novém výběru na Mini získal přednost rytmus s přesnými odpověďmi. Původní výsledek si ponecháváme.

V tabulce uvádíme pro čtyři varianty dvojici čísel. První je skóre vítěze na 64 učicích příkladech. Druhé říká, kolik z 32 zkoušek s dokonalým vstupem následně zvládne. Pozice jsou číslované od nuly včetně prvních dvou přípravných otázek. Upravovali jsme pouze neshodné bity v uložených výukových údajích. Zkoušky na Lenovu se neopakovaly. Poslední sloupec se vztahuje jen k původním osmi bajtům. Udává, kolik posledních otázek včetně dnešní vždy stačí k předpovědi výstupu ze základního počátku.

| Běh | Změněná otázka | Změněný vzor | Původní | Vyslané otázky | Vyslané vzory | Obojí | Stačí znaků |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 00 | 39 | 2 | 62 / 31 | 63 / 32 | 63 / 31 | 64 / 32 | žádný pevný počet |
| 01 | 11 | 57 | 62 / 32 | 63 / 32 | 63 / 32 | 64 / 32 | 3 |
| 02 | 11 | 28 | 62 / 32 | 63 / 32 | 63 / 32 | 64 / 32 | 3 |
| 03 | 50 | — | 61 / 32 | 64 / 32 | 61 / 32 | 64 / 32 | 3 |
| 04 | 20, 21, 35 | 9, 23, 25, 65 | 59 / 32 | 60 / 32 | 61 / 32 | 64 / 32 | 3 |
| 05 | 41 | 32, 47 | 60 / 32 | 62 / 32 | 62 / 32 | 64 / 32 | 3 |
| 06 | 27 | 31, 38 | 59 / 32 | 62 / 32 | 61 / 32 | 64 / 32 | 3 |
| 07 | — | 8 | 63 / 32 | 63 / 32 | 64 / 32 | 64 / 32 | 3 |

U prvního programu mohou za různými začátky následovat libovolně dlouhé stejné řady jedniček. Hladiny si přitom vyměňují dvě různé podoby. Program se vůči žádoucímu pravidlu nad místními otázkami splete na každé sudé jedničce od čtvrté v řadě. Ve zkoušce se to stalo čtyřikrát. U všech čtyř případů jsme v původním měření ověřili návrat celé hladiny po dvou otázkách.

Ve všech rozhovorech dohromady se požadovaná odpověď po nahrazení vyslaných otázek místními odečty změnila 18krát. Odpověď vody se od správné odpovědi na místní otázky lišila 4krát. Zpětný přenos nedoručil skutečnou odpověď vody 11krát včetně remíz. Nesoulady se mohou překrývat nebo vyrušit. Konečný počet nesprávných nebo nerozhodných odpovědí vůči původnímu zadání byl 33.

[Jak chybu vyzkoušet](JEDNICKA.md) · [Dodatek](DODATEK28F.md) · [Jednotlivé odečty a přechody](results/language/diagnosis.json)

## 32H · otázka, která sama vstoupí do paměti

Na témže pevném pobřeží pracujeme s programem `a6f5`. Při otázce B na konci jednoho dne v D8 čteme, jestli byla předposlední otázka dlouhá. Při BFF uvidíme postupně obě předchozí otázky od starší po novější a naposled obrácenou novější. Všechno počasí se položí na přítoky před prvním krokem. Tohle jsou skutečné odpovědi čipu, mezery vyznačují konce otázek.

| Zadání | Otázky | Čelo v D8 po dnech | Odpovědi na konci |
| --- | ---: | ---: | ---: |
| `a6f536` | 0110 | `0 001 010 1` | 0101 |
| `a6f563` | 1001 | `001 0 1 001` | 1011 |
| `a6f5336c` | 01011100 | `0 001 0 101 010 110 1 1` | 01010011 |

Včetně počátku jsme našli 8 dosažitelných stavů na hranici slov. Všech 16 přechodů se vrací do této množiny, a tak odpovědi platí pro libovolně dlouhou konečnou řadu otázek. Tři poslední otázky určují dokonce celou hladinu, dvě otázky určují jen její budoucí odpovědi v tomto rozhovoru.

### Kde se taková slova vůbec dají najít

Při pevné volbě odečtu v D8 vždy na konci neprázdného slova jsme na Mini prohledali všech 65 536 nastavení. Slova mohla být libovolně dlouhá. U prvního výpočtu jsme sloučili shodné pozorovatelné budoucnosti a zbylo 962 854 dvojic účinků k vyzkoušení. Druhá cesta použila úplné hladiny a vyzkoušela 275 128 790 uspořádaných dvojic různých účinků. U obou výpočtů vyšlo stejných pět nastavení `a6f4`, `a6f5`, `a6f6`, `a6f7`, `a6f8`.

V přísné zkoušce vyšly pouze jazyky 4 a 5 z osmi pro 28F. U žádného úspěšného páru nelze vyslovit obě otázky stejně dlouhým deštěm. Jednou musí být samotné B. To je výsledek pro tuto konkrétní zátoku, vstupy, počáteční přípravu a pozorování.

### Z kamene do deště

S volbou významu krátké otázky, druhého nebo třetího dne dlouhé otázky a přiřazení jedničky k čelu či jeho nepřítomnosti jsme ověřili osm různých jazyků. Všechny tři volby jsou pevné po celý běh. Mini je odvodí z osmi přenesených bajtů a sdílených pravidel dříve, než pro přehrání načte místně zachycené otázky. Přeložitelných dvojic bylo 7 z 8.

| Běh | Odvozený jazyk | Krátký vstup | Den čtení dlouhé | Jednička | Dní | Spojení | Test |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 01 | 2 | 0 | 3 | bez čela | 336 | 13 | 96 |
| 02 | 0 | 0 | 2 | čelo | 328 | 13 | 96 |
| 03 | 5 | 1 | 3 | čelo | 338 | 13 | 96 |
| 04 | 6 | 0 | 2 | bez čela | 316 | 13 | 96 |
| 05 | 4 | 0 | 3 | čelo | 316 | 13 | 96 |
| 06 | 1 | 1 | 2 | bez čela | 340 | 13 | 96 |
| 07 | 3 | 1 | 3 | bez čela | 308 | 13 | 96 |

Na nové hladině se od třetí otázky shodlo všech 1 120 odečtů s rytmy kamene. Z toho bylo 672 přímo uložených zkušebních odpovědí D8 z původního pokusu na Lenovu. Přehrávali jsme vstupy, které tehdy dorazily na první jádro. Proto se má zachovat i chyba v odpovědi vůči návštěvníkovi. Nepřenášeli jsme otázky znovu teplem.

Povel Lenova vezme nejvýše 48 dní. Delší rozhovory jsme na něm přehráli po nejvýše dvanácti nových otázkách s překrytím posledních tří. Se souvislým výpočtem všech míst na Mini se shodly úplné denní hladiny za 2 282 dní a přechody ve všech 91 spojích. Včetně překryvů, doplnění na celé bajty a tří krátkých ukázek jsme ověřili 3 264 denních hladin v 101 zadáních. Protokol přenesl 610 B samotných zadání a 78 336 B úplných záznamů hladin bez režie přenosu.

[Návod a vysvětlení](OTAZKY.md) · [Plán](PLAN32H.md) · [Záznam překladu](results/rain/speech/requests.json) · [Důkaz a výsledky](results/rain/speech/assessment.json)

## Dodatečné hledání po 32H · kam se vejde chyba

Původní převod 32H nepřijal dvojici z prvního běhu. Tady jsme proto povolili odečet na jednom libovolném místě na konci slova. Význam jedničky je pro obě otázky stejný. Hledali jsme všechna nastavení i všechna slova při pevné geometrii. Bylo 275 128 790 uspořádaných dvojic různých účinků a 3 131 719 174 kombinací dvojice s dosažitelnou počáteční hladinou. Požadovanou paměť umožnilo 2 206 508 dvojic přinejmenším z jedné hladiny. Počítáme účinky v rámci jednotlivých nastavení. Nejde o tolik různých způsobů pozorování.

| Od kdy musí souhlasit | Případů | Různých nastavení | Přímo čelem | V D8 při libovolné polaritě |
| --- | ---: | ---: | ---: | ---: |
| Od první otázky | 39 | 30 | 14 | 0 |
| Od třetí otázky | 46 | 31 | 20 | 0 |
| Po předchozím počasí s jinou hladinou | 195 | 51 | 98 | 0 |

Řádky nelze sčítat. Případem se rozumí nastavení, dvojice účinků a výchozí hladina. Jedna dvojice může mít víc vyhovujících míst i mnoho slov se stejným účinkem. Zkrácené kontroly na a6f5 našly obě původní úspěšné konvence pro D8. Zvolená dvojice pro 8d54 má nejmenší součet délek od první otázky v klidné vodě. Nula je BFBBF, jednička FB. Odpovědí je jednička při nepřítomnosti čela ve F3.

| Zadání | Otázky | Odpovědi | Dní |
| --- | ---: | ---: | ---: |
| `8d54aa` | `1111` | `0101` | 8 |
| `8d544a6a` | `00111` | `01110` | 16 |
| `8d544c9a` | `01011` | `00001` | 16 |
| `8d544a6aaa` | `001111111` | `011101010` | 24 |
| `8d544c9aaa` | `010111111` | `000010101` | 24 |

Při společném výpočtu obou světů jsme našli 6 dosažitelných dvojic hladin a ověřili všech 12 přechodů. V původní místně přijaté řadě se shodlo 162 odpovědí pro zvolené pohyby včetně počáteční přípravy. V testu se obnovilo 96 zaznamenaných výstupů, včetně chyb u otázek 83, 106, 128, 154. Souvislý výpočet na Mini zahrnoval 585 dní. Na čipu jich bylo ve složeném rozhovoru stejně po odečtení překryvů a doplnění na celý bajt. Lenovo přijalo 16 částí rozhovoru. S průchodem jednotlivých přechodů a ukázkami to bylo celkem 37 zadání a 1 136 úplných denních stavů.

[Dodatek](DODATEK32H.md) · [Všechny možnosti čtení](results/rain/echo/search.json) · [Přehrání v dešti](results/rain/echo/replay/assessment.json)

## Přerušit rozhovor a přenést dvě možné odpovědi

Při přípravě dvou bitů se zkoušejí dvě otázky na oddělených kopiích téhož stavu. Už máme programy pro obě prostředí. Na 97 hranicích jsme pozorovali 5 různých původních hladin, ze kterých získáme čtyři dvojice odpovědí. Šest vylosovaných posledních otázek bylo společných všem pokusům. V tabulce uvádíme celé jedenáctiznakové řady včetně první rozhodovací otázky a čtyř jedniček.

| Dvojice | Hranic | Příprava | `01111100100` | `11111100100` |
| --- | ---: | ---: | ---: | ---: |
| `00` | 15 | FFB | `00101001101` | `01010101101` |
| `01` | 28 | BBB | `00101001101` | `10101001101` |
| `10` | 24 | FBF | `11101001101` | `01010101101` |
| `11` | 30 | BBF | `11101001101` | `11010101101` |

Lenovo dostalo 194 požadavků, přičemž se střídalo 8 různých zadání. Všech 2 134 dalších odpovědí souhlasilo s pokračováním původní hladiny na Mini. Vstupy bez hlaviček zabraly 1 358 B a odečty všech 7 760 denních hladin 186 240 B. Na konci obou řad všechny větve skončily se stejnou dvojicí 11. V závěru každé řady přišly dvě nuly.

Pro obecné pokračování je rozhodující 28 přechodů mezi dvojicemi kompatibilních stavů. Pro přenos na stejném místě ve F3 při 8d54 jsme ověřili i hranici převodu dvou bitů do deště. Po průchodu 519 situacemi nelze v libovolně dlouhé pevné předloze najít dvě proměnné pozice, které by stačily. Tři dny měnitelného počasí stačí. Pro návrat opačným směrem jsme vyzkoušeli všech 8 použitelných hladin deště. U všech osmi dvojic rytmů jsme navíc dovolili na Mini mezi otázkami libovolné přestávky. Ověřili jsme 346 stavů při samostatném počítání každé dvojice rytmů. Převod do 8d54 platí pro první rozhovor.

[Jak přenos vyzkoušet](PRENOS.md) · [Plán](PLAN-PRENOS.md) · [Uzavřené dvojice](results/rain/echo/sealed.json) · [Výsledky](results/rain/echo/transfer/assessment.json) · [Zpět ke kameni](results/rain/echo/return.json)

## Technické zkoušky před hlavními běhy

Předem jsme je vyčlenili kvůli časování a kontrole čidel. Zkrácené učení může dát zcela jiné výsledky. Ani jeden z těchto běhů nevstupuje do hlavního hodnocení.

| Zkouška | Co srovnáváme | První výsledek | Druhý výsledek | Z kolika |
| --- | ---: | ---: | ---: | ---: |
| 28A | Živě a ze záznamu | 4 | 2 | 4 |
| 28B | Zvolená otázka a povinné opakování | 5 | 3 | 8 |
| 28C | Pravidelně a promíchaně | 5 | 12 | 20 |
| 28E | Živě a při náhodné zpětné vazbě | 12 | 12 | 16 |
| 28F | Správně v D8 a přijato druhým jádrem | 5 | 4 | 8 |

U technického 28E se každé soutěže zúčastnila jen čtyři slova. U 28F má ukázková lekce osm bodovaných příkladů. Poslední řádek porovnává dva okamžiky téže odpovědi.

## Místní čidla a příkon v hlavních sériích

V závorkách je počet nerozhodných případů. V přesnosti přenosu je počítáme mezi chyby. V živém rozhodování při nerozhodném výsledku platí stejná větev jako při pozdním rytmu. Zápis „z pobřeží“ hodnotí čidlo druhého jádra. V opačném směru hodnotíme čidlo pobřeží.

| Běh | Čas | Z pobřeží | K pobřeží | Min. rezerva | Max. zpoždění µs | Wh | W |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 28A | 4 h 49 min 18 s | 14 280 / 14 464 (74) | 14 199 / 14 464 (81) | 36 | 258 | 25,38 | 5,26 |
| 28B | 10 h 06 min 45 s | 19 960 / 20 224 (115) | 29 818 / 30 336 (177) | 35 | 1553 | 52,20 | 5,16 |
| 28C | 5 h 07 min 13 s | 15 128 / 15 360 (100) | 15 063 / 15 360 (102) | 36 | 1470 | 27,02 | 5,28 |
| 28E | 1 h 21 min 57 s | 4 032 / 4 096 (26) | 4 021 / 4 096 (27) | 36 | 1067 | 7,22 | 5,29 |
| 28F | 0 h 36 min 30 s | 757 / 768 (7) | 1 271 / 1 296 (8) | 34 | 6 | 3,08 | 5,07 |

Čas zahrnuje dobu měření na Lenovu bez kopírování na Mini, bez čekání mezi bloky a bez kvalifikací. Energie vychází z RAPL celého pouzdra, spotřebu z elektrické zásuvky jsme neměřili. Minimální rezerva je nejmenší zaznamenaný koncový údaj jádra v 25ms bloku. Ochrana kontrolovala i mezilehlé údaje po 5 ms. Společný čas, pouzdro a paměťový prostor jsou součástí pokusu. Není zaručena fyzická izolace ani jediná cesta tepelného vlivu.
