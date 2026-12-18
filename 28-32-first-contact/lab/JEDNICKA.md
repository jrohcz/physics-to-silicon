# Jak jedna chybně zachycená otázka změnila paměť

Otevři [ROZHOVOR.command](ROZHOVOR.command). Zvol první běh a napiš `!11111111`. Dostaneš dvě kopie téže počáteční zátoky a tytéž naučené pohyby. Liší se úplně první otázka. Za mezerou je shodné pokračování.

```text
Otázky   0 11111111
Odečty   0 01010101

Otázky   1 11111111
Odečty   0 10101010
```

Přidej za vykřičník další jedničky. Nebo jednu z nich změň na nulu a sleduj, kdy se obě odpovědi sejdou.

Pro tento pokus stačí [osm původních bajtů](results/language/00/rytmus.bin), [přehrávač](rytmus.py) a [pravidla vody](vlny.py). V přehrávači není záznam výuky ani předpis druhého jádra. Žádné čidlo při tomto opakování nepoužíváme.

**Dodatečně jsme v jiném počasí na Lenovu ověřili stejnou chybu.** [Stačí tři bajty](PRENOS.md) a můžeš si přenést i rozehraný rozhovor.

## Co mělo první pobřeží dělat

Druhé jádro vylosovalo pro první běh 28F pravidlo číslo 7. Při nule vrať opak předchozí otázky. Při jedničce vrať opak předposlední. První dvě otázky slouží k přípravě. Dál by pro správnou odpověď mělo vždy stačit znát tři poslední otázky včetně dnešní.

U prvního skutečně vybraného programu `00 15 10 a2 48 90 08 05` žádná pevná délka koncovky nestačí. Je to chyba vůči zadání. Přitom právě díky ní lze rozlišit dávný první vstup po libovolném počtu jedniček.

**Důkaz je krátký.** Po `01` je celá první hladina ve stavu A. Po `11` je druhá ve stavu B. Jeden stejný pohybový rytmus pro jedničku převádí A do B a B do A. U prvního přechodu přijde do D8 vlna, u druhého nepřijde. Ověřujeme všechna místa zátoky včetně obou dozvuků. Po dvou dalších jedničkách tak máme stejnou dvojici jako na začátku. Proto rozdíl nemá časové omezení pro toto konkrétní pokračování.

Každý nový zásah přitom stojí práci a energii. Rozlišení dvou začátků stále znamená jen jeden bit. Žádný rostoucí archiv není třeba.

## Co se opravdu stalo na čipu

V souboru [speaker.bin](results/language/00/speaker.bin) jsou všechny hladiny z prvního běhu včetně kroků, při kterých se odpověď spletla. Počítáme od nuly, včetně otázek 0 a 1 na začátku, test začíná číslem 66. Proti tomu, co se skutečně dostalo na vstup pobřeží, se výstup vody v testu spletl čtyřikrát.

| Číslo otázky | Posledních pět přijatých otázek | Poslední tři úplné hladiny | Požadováno | Vlna |
|---|---|---|---:|---:|
| 83 | 01111 | B, A, B | 0 | 1 |
| 106 | 01111 | B, A, B | 0 | 1 |
| 128 | 01111 | B, A, B | 0 | 1 |
| 154 | 01111 | B, A, B | 0 | 1 |

A a B zde pojmenovávají celé zaznamenané stavy zátoky, nikoli místa bouří. Číslo 4 se vztahuje jen ke srovnání s místně zachycenými otázkami. Při porovnání s původně vyslanými otázkami bylo správně 89 z 96 odpovědí vody. Na čidle návštěvníka nakonec vyšlo 87 z 96.

## Jediná změna ve výuce

Kam se to dostalo do paměti? V otázkách 38 až 41 vyslal návštěvník `1011`. Na pozici 39 vyšel na druhém konci místní rozdíl +5, takže pobřeží obdrželo `1111`. Na konci tohoto úseku čekal učitel jedničku. Při `1011` je předposlední otázkou nula. Při `1111` je to jednička. Rytmus, který by na místním vstupu přesně dodržoval zadání, by proto dostal o bod méně.

Nad uloženými odečty jsme dodatečně vyzkoušeli všechny čtyři kombinace. Během výuky se od vyslaných bitů lišila jediná otázka a jediná odpověď učitele. Vždy soutěžilo všech 383 161 dvojic z téhož slovníku. Při shodě bodů rozhodovalo stejné pořadí jako na Lenovu.

| Co při přehrání dosadíme | Body vítěze z 64 | Body přesného pravidla z 64 | Vítězů se stejným počtem bodů | Správně z 32 ideálních případů |
|---|---:|---:|---:|---:|
| Původní odečty | 62 | 61 | 1 | 31 |
| Vyslanou otázku 39 | 63 | 63 | 2 | 32 |
| Vyslanou odpověď učitele 2 | 63 | 62 | 1 | 31 |
| Obojí | 64 | 64 | 2 | 32 |

První řádek reprodukuje běh Lenova. Zbývající tři jsou změny v místním přehrání na Mini. Výměna otázky č. 39 stačila, aby se při stejném výběru druhá čtveřice bajtů změnila z `48 90 08 05` na `00 01 4a 16`. Původní záznam a skóre pokusu jsme ponechali. Nevíme, proč čidlo právě v tom okně dalo nesprávné znaménko. Opakování celé tepelné výuky by mohlo mít jiné chyby.

## Kdy se to pokazí příště

Po zjištění chyby na první sérii jsme prošli všechny možné návaznosti pro tuto konkrétní dvojici rytmů. V kontrolním výpočtu sledujeme vedle celé vody ještě poslední dvě otázky a délku současné řady jedniček. Délky větší než tři dělíme už jen na sudé a liché. Celkem je dosažitelných 11 takto popsaných stavů. Obě možné otázky vedou dohromady na 22 přechodů. Všechny souhlasí s následujícím tvrzením.

**Od třetí otázky dál se původní program vůči pravidlu pro své vstupy zmýlí právě při čtvrté, šesté, osmé a každé další sudé jedničce v nepřerušené řadě.** Po nule se délka počítá od začátku.

Kdyby jednotlivé otázky tvořily neomezený proud nezávislých spravedlivých losů, pravděpodobnost posledních pěti znaků `01111` by byla 1/32. Dvě další jedničky sníží pravděpodobnost čtyřikrát. Součet 1/32 + 1/128 + 1/512 + … vychází 1/24. To je teoretická četnost chyb pro předpokládané rozdělení vstupů tohoto jediného naučeného programu. Pozorovaných 4 z 96 vychází shodou okolností stejně. Tento rozbor jsme vytvořili až při znalosti záznamu.

[Původní plán 28F](PLAN28F.md) · [Kdy nás napadlo chybu rozebrat](DODATEK28F.md) · [Dodatečná analýza](skluz.py) · [Všechny záznamy a přechody](results/language/diagnosis.json)
