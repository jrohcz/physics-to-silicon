# Kde zůstalo včera

Tohle je dodatečný průzkum první úspěšné krajiny z pokusu 32. Vybírali jsme jak kámen, tak časy jeho vracení po prohlédnutí dat. Nejde o nový slepý test úspěšnosti evoluce. K přesnému tvrzení o chování této jedné krajiny stačí úplná kontrola konečné množiny stavů.

Polož prst na jediné libovolné mokré místo a zkus z pohybu hladiny odhadnout dvě dávné bouře. V témže světě to půjde vždy, někdy, nebo vůbec. Rozhodne, kudy a kdy někdo prošel s kamenem. Po všech uvedených přesunech leží všech 15 kamenů na stejných místech jako úplně na začátku.

## Krok 19

Dvě bouře udeří na B1 nebo F1 v krocích 0 a 4. Pohyb píšeme před krok, v němž se provede. Pokud ve chvíli 11 posuneme D4 na D5, vlna dojde do D8 přesně v kroku 19 právě tehdy, když bouře udeřily na různých místech. Čtení je pasivní. Pokračujeme bez mazání vody a bez dalších bouří.

## 1. Kterékoliv místo prozradí obě bouře

V kroku 24 vrátíme kámen z D5 na D4. Pak už se ničeho nedotkneme.

| První a druhé místo | První krok opakujícího se stavu | Perioda celé hladiny | Ukázka příchodů do D8 za periodu |
| --- | ---: | ---: | --- |
| B, B | 35 | 10 | `1000100000` |
| F, B | 35 | 4 | `1000` |
| B, F | 33 | 8 | `00100000` |
| F, F | 35 | 1 | `0` |

Jednička znamená nové čelo. Po ustálení každé z 49 mokrých míst vidí v dané historii stejnou řadu až na časový posun. Fázi ani polohu měřidla nemusíme znát. **Dvanáct po sobě jdoucích pozorování stačí** k rozlišení všech historií. Pro každou periodu stačí vypsat řetězce délky dvanáct ze všech možných počátků. Tyto čtyři množiny jsou disjunktní. Jedenáct odečtů `00010001000` připouští dvě minulosti. Tím je doložena i dolní mez. Jde o délku pozorování, nikoli množství nezávislé informace, a odečítá se v každém kroku světa.

## 2. V každém místě je stejný rytmus

Po prvním návratu přidáme ještě dva pohyby **téhož kamene**. V kroku 36 jde z D4 na C4, v kroku 41 zpět. Od kroku 54 má každá historie periodu čtyři. Každé mokré místo v každé historii vidí stále dokola klid, čelo a dva stupně doznívání. Při neznámé počáteční fázi žádné místo samo o sobě nepozná vůbec nic o těch dvou bouřích. Ani nekonečným pasivním pozorováním. Se známým časem od počátku experimentu by šlo o jinou otázku.

Pro kontrolu označíme klid 0, čelo 1 a doznívání 2 a 3. Každé mokré místo zvětší svoji fázi o 1 modulo 4 při každém kroku. Čas se vyruší při odečtení dvou fází pozorovaných současně. Žádné takové číslo není uloženo v kamenech.

| Bouře | F1 minus A1 modulo 4 | D6 minus A1 modulo 4 |
| --- | ---: | ---: |
| B, B | 1 | 2 |
| F, B | 3 | 0 |
| B, F | 1 | 0 |
| F, F | 3 | 2 |

Ze vztahu A1 a F1 poznáš první bouři. Ze vztahu F1 a D6 druhou. Ze vztahu A1 a D6 poznáš, jestli byly stejné. Každý z těchto vztahů je stálý. Z 1 176 dvojic mokrých míst má 362 jediný možný vzájemný posun a 814 jen dva. Žádná dvojice tedy nedokáže rozlišit všechny čtyři počátky, ani při nekonečném pasivním pozorování. Trojice **A1, F1, D6** to umí v jediném společném odečtu, vidíme-li všechny čtyři fáze. Stačí sledovat i pouhá čela na těchto třech místech tři kroky. Společný okamžik odečtu znát musíme, počátek cyklu nikoli.

### Jak ji přečíst jedním místem

Po ustálení může hráč v libovolné fázi posunout kámen z A5 na B5. Od tohoto okamžiku včetně sleduje, zda do B8 dorazilo čelo. Už nemusí vidět další políčko. Dvanáct výsledků určuje minulost.

| Bouře | Čtyři možné dvanáctikrokové odpovědi v B8 |
| --- | --- |
| B, B | `000000000000` · `000010000000` · `010000000000` · `100000000000` |
| F, B | `000100010001` · `001000100010` · `010001000100` · `100010001000` |
| B, F | `000001000000` · `000010000010` · `010000010000` · `100000100000` |
| F, F | `000001000100` · `000010001000` · `010000010001` · `100000100010` |

Ze 45 pohybů krát 64 adres včetně kamenů je to jediná dvojice, která při odečtu od zásahu splní podmínku do 12 kroků včetně. Předchozí fáze jsou neznámé a předchozí měření nejsou k dispozici. Zásah je skutečný. Po okamžitém vrácení kamene po dvanáctém odečtu se ani jedna ze 16 kombinací minulosti a fáze nevrátila do svého původního cyklu. To nedokazuje nevratnost všech možných způsobů čtení.

### Co nevydrží

Nahradili jsme na všech čtyřech drahách, ve všech čtyřech fázích a na všech 49 mokrých místech jednu místní fázi jednou ze tří ostatních. Ve 1 020 z 2 352 případů se hladina sama vrátila na původní dráhu. Ve 1 332 případech skončila na nové dráze. Žádná z těchto jednotlivých změn ji přímo nepřepnula na jednu ze tří ostatních používaných drah. Tyto umělé zásahy slouží jako test citlivosti, nejsou to přirozené pohyby kamenů.

## 3. Dva sousedé

Znovu začneme ze stejných dvou bouří. V kroku 11 jde místo D4 kámen z G7 na F7 a v kroku 20 zpět. Periody jsou po řadě 8, 4, 1, 8. B B a F F dávají všude totéž až na fázi. Sedm společných odečtů příchodu čela na D5 a D6 už rozliší všechny minulosti i bez znalosti počátku cyklu. Stačí i sedm jiných sousedních dvojic. Pro žádnou sousední dvojici šest takových odečtů nestačilo.

## Ověření

Celá hladina v každém kroku je uspořádání kamenů a všech místních fází. Jakmile se za nezměněných pravidel a bez dalších vstupů přesně zopakuje, z determinismu plyne stejná budoucnost. To je důkaz trvání v matematickém modelu. Počítač po vypnutí RAM tuto paměť ztratí. Fyzicky se šíření vln stále simuluje.

- [Úplný výčet](results/after/dynamics.json) obsahuje celá období a dostupné odpovědi.
- [Nezávislá pravidla po jednotlivých místech](water.py) a [kontrola všech fází a zásahů](wakes.py) nepřebírají bitové posuny z firmwaru.
- [Krátké ověření](challenge32.py) porovnává kromě počátečních 96 kroků také tři režimy po dalších 1 000 003 krocích, všech 45 pohybů na 16 fázových stavech a všech 2 352 místních poruch po 256 krocích. [Kód bitových masek](wakes.h) vrací 153 504 bajtů surového záznamu. Python počítá vzdálený výsledek pomocí přesně ověřené periody, C prochází i těch více než dvanáct milionů tichých kroků po jednom.
