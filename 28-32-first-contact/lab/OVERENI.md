# Jak zopakovat kontrolu

Všechny zdejší příkazy kromě oddílu o živém stroji pracují jen s uloženými daty. Neotevírají spojení, nesahají na žádný jiný počítač a neinstalují balíčky. Použij běžný Python 3.9 nebo novější na počítači s pořadím bajtů little endian. Pro překlad je potřeba Clang. Ze složky s výsledky stačí spustit příkaz v daném bloku.

## Jeden soubor a dvě minuty

```sh
python3 -B vlny.py
```

Tenhle samostatný důkaz se obejde úplně bez dalších souborů. Je v něm zapsán půdorys původního nálezu a dvanáct cest kamene. Zná lokální pravidla, předem nezná 44 konkrétních stavů ani odpovědi v D8. Každý stav dosažitelný čekáním nebo čtením vyzkouší oběma způsoby. Konečné množiny a stálost odpovědí umožňují vyvodit závěr pro libovolně dlouhý sled těchto operací.

V [32F a 32G](DEST.md) máš ještě dvě samostatné možnosti. `python3 -B bezcasu.py 50bd BBFFBB` přehraje celou soustavu jako graf míst, kde vše potřebné pro budoucí vývoj leží už na začátku. `python3 -B dest.py` úplným průchodem stavů ověří všech 16 reakcí na libovolně dlouhý déšť. První verze zahrnuje každý bod každého přítoku. Druhá používá totožný předem vypočitatelný čas příchodu vln, takže jí stačí udržovat stav zátoky.

V [32H](OTAZKY.md) je nejmenší ukázka rozhovoru `python3 -B bezcasu.py otazky 0110`. Celý postup 32H ověří `python3 -B rain_alphabet.py --native` a `python3 -B preklad.py --full --native`. Volba `--full` přidá souvislý výpočet včetně všech míst na obou přítocích po celou dobu rozhovoru, což může zabrat několik minut.

Dodatečnou analýzu výukových chyb zkontroluje `python3 -B skluz.py --san`. Přehraje čtyři varianty výuky každého běhu pomocí jazyka C a nezávislého propočtu v Pythonu. V [popisu první chyby](JEDNICKA.md) jsou i dva malé vstupy do přehrávače.

Dodatečné hledání chybného rozhovoru a přenos dvou bitů rozebírá [Přenos](PRENOS.md). Bez spojení s Lenovem jej prověříš těmito příkazy.

```sh
python3 -B rain_limit.py --native
python3 -B ozvena.py --full --san
python3 -B most.py --san --tests
python3 -B navrat.py
```

První kontrola znovu prochází účinky všech slov, druhá přehraje i souvislých 585 dní na celém grafu. Třetí přepočte všechny hranice a zkusí záměrnou změnu v kopii záznamu. Poslední prověří návrat z deště ke kameni i samostatné předávání na stejném programu mezi přestávkami. Přípravu dvou bitů najdeš v `dva.py`. Příjemce v `prestehovat.py` pro tvorbu počasí čte z minulého rozhovoru jen jejich uložené dvojice.

## Celý soubor výsledků

```sh
python3 -B overit.py
```

Kontrola přepočte záznamy teploměrů, stavy vody, účinky vložených změn, výběr rytmů a hodnocení na všech uzavřených testech. Včetně nevydařených předpovědí. Žádné tajné heslo ani přístup ke stroji nejsou potřeba. Příznak `passed` u jednotlivé série znamená, zda vyšla předem zvolená kritéria hypotézy. Samotné dokončení kontroly dokládá reprodukovatelnost zaznamenaných výsledků včetně případných neúspěchů.

```sh
python3 -B overit.py --native --tests
```

Tady navíc běží úplné hledání všech tří větví z 32 v C, přehrání pozdějších pohybů, milion čtení, celý výběr 400 400 rytmů a rekonstrukce tepelných soutěží z omezeného vstupu. Součástí jsou výslovně umělé zkoušky například s převrácenou budoucností, prázdnou vodou a chybnými odpověďmi. Ty se nepoužívají jako měření Lenova.

```sh
python3 -B rebuild.py
```

Pro přesný překlad historických obrazů se do dočasné složky složí vždy zdroje z odpovídající verze `origin/<obraz>/` a společné díly v `origin/`. Použitá verze překladače je v každém `build/<obraz>/build.json`. Jiná verze může dát jiný strojový kód. Shodu vyžaduje jen kontrola s překladem obrazů. Tuto kontrolu lze připojit k předchozímu příkazu přepínačem `--rebuild`.

V distribučním balíčku je i seznam `SHA256SUMS`. Seznam detekuje změny proti zabaleným souborům, nepředstavuje nezávislou časovou autoritu. V kořeni zůstávají zdroje obrazu `river`. Poslední rozšíření pro 32E až 32G a 28F je v `origin/soutok/`. Jeho samostatný překlad bez instalace spustí `python3 -B build_soutok.py`. Původní plány a jejich samostatné otisky zůstaly oddělené od popisu toho, co jsme zjistili. Vlastní plán po průzkumu má jinou váhu než výsledek odvozený z úplného prohledání malé množiny.

## Odkud se co bere

| Část | Vstup na disku | Nezávislá kontrola |
|---|---|---|
| Čidla | `results/rest` až `results/blind2` | `checksensors.py` |
| 32 | `results/evolution/census.bin` a `questions.json` | `replay32.py`, `water.py`, `questions32.py` |
| 32B | `results/after/m92p.z` | `challenge32.py`, `wakes.py` |
| 32C | `results/late/m92p.z` a `cards/` | `questions_forever.py`, `marbles.py` |
| 32D | `results/again/m92p.z` | `repeated.py`, `vlny.py` |
| 32E | `results/register/m92p.z` | `register_space.py`, `register32.py`, `register_test.c` |
| 32F a 32G | `results/rain/f/`, `results/rain/g/` a `witnesses.tsv` | `rain_graph.py`, `rain_twins.py`, `rain32.py`, `rain_test.c`, `rain_witness.py` |
| 32H | `results/rain/speech/` | `rain_alphabet.py`, `rain_speech_test.c`, `rain_voice.py`, `preklad.py` |
| Přenos chyby | `results/rain/echo/` | `rain_limit.c`, `rain_limit.py`, `ozvena.py` |
| Přerušení a návrat | `results/rain/echo/transfer/` | `dva.py`, `prestehovat.py`, `most.py`, `navrat.py` |
| Přenos fází a počasí | `results/rain/pocket/` | `kapka.py --check`, `packet_test.c`, `bezcasu.py` |
| 28A | `results/contact/` | `judge28.py` a `replay28.c` |
| 28B | `results/inquiry/` | `judge28b.py`, `replay28b.c`, dodatečně `ablation.py` |
| 28C | `results/seasons/` | `judge28c.py`, `replay28c.c`, dodatečně `prefixes.py` |
| 28D | `results/lab-controls/` | `judge28d.py` a `replay28d.c` |
| 28E | `results/old-water/` | `judge28e.py`, `replay28e.c`, časová návaznost v `poradi.py` |
| 28F | `results/language/` | `language.py`, `judge28f.py`, `dialogue_test.c`, `transfer.py`, dodatečně `skluz.py` |

Záznamy 32F a 32G mají po rozbalení zlib přesně rozložení struktur `Rain32` a `RainExtra` ve zdrojích `origin/soutok/raining.h` a `origin/soutok/riverproof.h`. Každé pole vody má po řadě tři 64bitová slova pro čelo a dva dozvuky. V zátoce je nejnižší bit A1. Hodnoty `orbit` a `inlet` popisují počátek každého kroku, `basin` jeho konec. `python3 -B rain_witness.py` na každém řádku tabulky `results/rain/witnesses.tsv` samostatně zkontroluje návrat obou hladin a odlišnost odečtu. Vytvoří též dvanáct porušených kopií záznamu v RAM a zkontroluje, že je vyhodnocení odmítne.

Každý `request.json` v teplotních bězích zachycuje požadavek a předchozí stav. `receipt.json` obsahuje stav po běhu, časy podle Mini a otisky rozbalených záznamů. Soubor `shore.bin.z` nese vzorky prvního jádra, `sky.bin.z` druhého. Formát je zlib a po rozbalení posloupnost 32bajtových záznamů podle `thermal.h`. V Pythonu je čte `bench.samples` jako `<5I2H2I`.

Jeden řádek po 25 ms obsahuje poslední místní a společný údaj DTS, kumulativní rozdíl jednotek RAPL pro celé pouzdro, počet výpočtů, největší zpoždění v mikrosekundách, dva součty pěti měření teplotní rezervy po 5 ms, stav ochrany a kontrolní údaj práce. `evolution` má zvláštní rozvrh po 5 ms a 128 návrzích. Pro rozhodování 28A až C, E a F se používá pouze místní součet. Zbylé hodnoty slouží k ochraně a kontrole. Zařízením vrácené záznamy podle času určuje původní program. Nejde o měření nezávislým analyzátorem sběrnice. RAPL je údaj pouzdra, nelze ho zaměnit se spotřebou celé sestavy ze zásuvky.

Kontrola v C sdílí část zdrojů s přehrávačem na Lenovu. Proto navíc používáme nezávislý výpočet v Pythonu. V `water.py` jsou jednotlivá políčka a jejich sousedé. V `questions_forever.py` pracuje každý bit se samostatnou replikou světa a dvě číslice určují fázi jednoho místa. Kód pro x86 naopak nese v jednom slově všech 64 míst stejné hladiny. Nezávislost výpočetních cest je silnější než dvojí spuštění stejného programu. Stále mohou sdílet stejnou chybu v návrhu otázky.

## Živý stroj

Pro hotové pokusy určené člověku slouží [místní průvodci](PRUVODCE.md). V souborech `bench.py` a `lab_start.py` jsou adresy jediného vyhrazeného stroje v soukromé laboratoři. Nepoužívej obrazy pro jiný hardware. Oddělený kabel je součástí uspořádání. Síťový protokol nemá ověření identity protistrany. Příprava PXE a přístup ke správě napájení patří původní laboratoři. Přístupové údaje do balíčku nepatří.

`lab_start.py` je jediný zdejší nástroj pro záměrný restart této sestavy. Dělá kopii dosavadního obrazu, vymění soubor obsluhovaný PXE na Mini, vyžádá jednorázový síťový start a zkontroluje identifikaci běžícího kódu. Restart ztratí stav v RAM Lenova. Zdejší pokusy nepřistupují k disku Lenova. Zdroj ovladače od 2B je odvozen z experimentu 17 a části sestavení z 15. Podmínky původní licence jsou v [origin/LICENSE](origin/LICENSE).

Živá série vytváří každou složku jednou. Při novém sběru je třeba mít oddělené místo pro nové výsledky a zachovat původní data. Není třeba nic z toho provádět k offline ověření.
