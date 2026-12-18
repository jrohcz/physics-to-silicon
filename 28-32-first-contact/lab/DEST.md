# Počítač, na který stačí pršet

Zkus dvě téměř stejné hladiny. Nad oběma se přežene přesně stejné počasí `BBFFBB`. Na jedné posuň jednu vlnu o místo dopředu. Pak už se ničeho nedotýkej.

| Počasí | B | B | F | F | B | B |
| --- | --- | --- | --- | --- | --- | --- |
| `60bd` | · | 0 | 0 | 1 | 0 | 0 |
| `50bd` | · | 0 | 1 | 1 | 1 | 0 |

Když na konci dne přijde vlna do D8, zapíšeš 1. Když nepřijde, zapíšeš 0. První den nemá včerejšek. Ve druhém řádku stačí déšť na F jeden den ze dvou. V prvním musí na F pršet oba dny.

**Zkus si to.** Na Mini otevři [DEST.command](DEST.command). Na jakémkoli jiném počítači s Pythonem 3 stačí soubor [bezcasu.py](bezcasu.py). Oba výpočty můžeš spustit postupně i takhle.

```sh
python3 -B bezcasu.py 60bd BBFFBB
python3 -B bezcasu.py 50bd BBFFBB
```

Změň délku a pořadí bouří. Na `a000` dostaneš pokaždé jedničku, když déšť změnil místo. V `31ba` znamená jednička, že **včera** pršelo na F. Dnešní déšť do tohoto odečtu nemluví. O den později si ho můžeš přečíst.

## Kde leží zadání

Všechno začíná stejnou zátokou. Znak `#` označuje kámen, tečka volnou vodu. Kameny stojí. První nález ze 32 zůstává stejný.

```text
   ABCDEFGH
1  ....#...
2  .##..#.#
3  ....#...
4  ...#..##
5  #.......
6  ..#.#...
7  ..#...#.
8  ....#...
```

Ve volné vodě může být klid, čelo vlny nebo jeden ze dvou stupňů dozvuku. Kde je klid a od souseda přichází vlna, vznikne nové čelo. Kde už je čelo, přichází první dozvuk, druhý dozvuk a pak klid. Všechna místa se mění najednou podle stavu v předchozím kroku.

K zátoce připojíme čtyři stejně velké kruhy vody a dvě přímé řady. I na nich platí stejná pravidla. Uvnitř každé části jsou vazby obousměrné. Osm pevných spojení mezi částmi vede jen směrem do zátoky. To je důležité. Bez těchto spojení by šlo o jiný pokus.

- **Čtyři číslice programu** jsou počáteční polohy čtyř vln na kruzích po šestnácti místech. Číslice čteme postupně pro A6, H3, F6 a C3. Jsou v šestnáctkové soustavě. Například `b` znamená 11 a `d` znamená 13. U `60bd` dorazí první čelo na výpusť A6 po šesti krocích. U `50bd` je o jeden krok blíž. Vlna má vždy za sebou i obě políčka dozvuku. Posouváme proto celý třípolíčkový útvar.
- **Počasí** je uloženo v počátečních polohách vln na dvou dlouhých přítocích vedoucích k B1 a F1. Na každých šestnáct míst připadne jedno čelo buď v levém, nebo v pravém přítoku. Minou se dvě výpusti téhož přítoku s odstupem dvanácti kroků. Jedna vlna je tedy v zátoce poznat dvakrát.
- **Odečet** je pozorování jediného místa po každých šestnácti krocích. Den je naše jednotka pro čtení. Dovnitř místního pravidla se číslo dne, místo výpusti ani program neposílají.

V [bezcasu.py](bezcasu.py) je příprava soustavy ve funkci `priprav` a celý její další vývoj ve funkci `krok`. Ta dostane pouze sousedy a současný stav. Při 1 024 dnech má tato soustava 32 896 míst včetně patnácti kamenů. Dva bajty popisují pouze začátky čtyř kruhů při společné geometrii. Velikost přítoků roste s délkou vstupu.

## Když se déšť ptá na minulost

Zadej `python3 -B bezcasu.py otazky 01011100`. Zkus postupně měnit nuly a jedničky. Tady má jedna otázka jeden den nebo tři. [Jak se na třech dnech ukážou obě předchozí otázky](OTAZKY.md)

## Jediná první kapka

```sh
python3 -B bezcasu.py 0039 BBFBFBFBFB
python3 -B bezcasu.py 0039 FBFBFBFBFB
```

V obou případech se po prvních dvou bouřích opakuje `FB`. První počasí začíná na B, druhé na F. Na konci každé dvojice je odpověď první vody 1 a druhé 0. Změň jen začátek a připoj třeba ještě deset stejných dvojic.

Proč takové pokračování funguje libovolně dlouho? Z `BB` vzejde jedna hladina a `FB` ji vrátí přesně do téhož stavu. Z `FB` vzejde druhá hladina a i tu stejná dvojice `FB` vrátí beze změny. Stačí ověřit tyto dva návraty včetně obou druhů dozvuku. Kruhy se po každém dni vracejí do výchozí podoby. Přítoky přinášejí další dvojici, dokud jsou na nich další vlny. Sem patří omezení důkazu. Jiná posloupnost může vzpomínku smazat.

## Čtyři povely z pěti dešťů

U `00b5` použij pro nulu začátek `BF` a pro jedničku `FF`. Pak můžeš skládat následující povely. Čti až po celé pětici.

| Co potřebuješ | Pokyn v průvodci | Počasí | Z nuly | Z jedničky |
| --- | --- | --- | --- | --- |
| Ponechat | `=` | `BBFFF` | 0 | 1 |
| Obrátit | `!` | `BFBFF` | 1 | 0 |
| Napsat jedničku | `1` | `FBBFF` | 1 | 1 |
| Napsat nulu | `0` | `FFBBF` | 0 | 0 |

Všimni si, že každý povel má dvakrát B a třikrát F. Všechny končí stejným deštěm. Liší se pořadí. Při těchto dvou omezeních jde o nejkratší možnou délku. U čtyř dešťů a stejného posledního zbývají jen tři volná místa. Se stejným počtem obou druhů kapek se dají obsadit nejvýše třemi způsoby.

```sh
python3 -B bezcasu.py pamet 0 '1=!!0'
```

Po pěti povelech přečteš postupně `1 1 0 1 0`. Příprava řadu rozepíše do dvou přítoků celou předem. Uvnitř jednotlivého kroku se povel už nikde nevyhodnocuje. Na hranicích pětic vždy dostaneme přesně jednu ze dvou hladin včetně dozvuků. Počet možných pokračování proto nemusíme omezovat. Když nulu vyjádříš zachováním a jedničku obrácením, čteš po každé pětici, zda byl dosavadní počet jedniček lichý. Předpokladem je začátek v nule.

## Co jsme museli vymyslet

My jsme zvolili fyziku, zapojení, body odečtu i způsob hledání. Přidali jsme kruhy, přítoky a jednosměrné výpusti. Dlouho jsme zkoušeli různé časy i umístění. Na původním nehybném pobřeží před zařazením druhé výpusti jsme měli dílčí úspěchy, nenašli jsme v daném hledání úplný soubor reakcí. Ten se podařil až se dvěma výpustmi na přítok. Je to výsledek pro jednu vybranou geometrii. Obecnou nutnost druhé výpusti jsme neprokázali.

[Krátké ověření šestnácti otázek](dest.py) · [Důkaz návratů a osmi přechodů](rain_twins.py) · [Výsledky](PODROBNOSTI.md) · [Postup 32F](PLAN32F.md) · [Delší paměť](DODATEK32F.md) · [Postup 32G](PLAN32G.md)
