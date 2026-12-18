# Zkus to doma

Na Mini je pět spouštěčů. **DEST** a **ROZHOVOR** pracují samostatně. **LENOVO**, **KAMEN** a **KONTAKT** používají vyhrazené Lenovo na přímém kabelu. Nic nerestartují. Nepotřebují přístup k mikrofonu, účty ani připojení k internetu. Pokud právě běží výzkumné měření, nech ho v klidu dokončit. V provozu používej jednu kopii průvodce.

## Chci přenést rozhovor mezi dvěma světy

Otevři **ROZHOVOR.command**. Vyber **1**, zadej **0** a potom na dalším řádku samotné **@**. Zapamatuj si odpověď **@10**. Otevři **LENOVO.command** a napiš `@10 11111111`. Zkus i `@01 11111111`. Bez Lenova funguje úplně stejně **DEST.command**. Dva bity lze přenést i zpátky. [Návod, vysvětlení a měření](PRENOS.md)

V **LENOVO.command** také funguje `8d54aa`. Do tří bajtů se vešly čtyři jedničky pro první naučený program. U čtvrté uvidíš, jak se zachovala jeho původní chyba. V této ukázce se čte nepřítomnost čela v F3.

## Chci se deště zeptat na minulost

Otevři **LENOVO.command** a napiš `a6f5336c`. Anebo otevři **DEST.command** bez Lenova a napiš `?01011100`. Je to stejný rozhovor. Nula trvá jeden den, jednička tři. Dva předchozí dotazy uvidíš pokaždé v prvních dvou dnech jedničky. Pak si zkus poslat jiné otázky. [Co znamená třetí den](OTAZKY.md)

## Chci poslat tři bajty na skutečné Lenovo

Otevři **LENOVO.command** a napiš `60bd32`. Potom změň jedinou číslici a pošli `50bd32`. Všech osm dešťů zůstane stejných. První odpověď ještě nemá včerejšek a je označena tečkou.

Můžeš si vymyslet vlastní čísla. První dva bajty určují výchozí polohy vln na čtyřech kruzích. Zbytek je počasí. V každém dalším bajtu je osm bouří, od nejvyššího bitu. Nula prší na B, jednička na F. Třeba `32` v šestnáctkové soustavě je `00110010`, tedy `BBFFBBFB`. Pokus přijímá celkem tři až osm bajtů.

Lenovo si vytvoří celou soustavu a vrátí všechna políčka zátoky po každém dni. Mini vedle toho provede výpočet po jednotlivých místech a oba výsledky porovná. Tři bajty označují obsah zadání. Povely k přenosu a síťové hlavičky jsou další data, odpověď s důkazem za osm dní má 192 bajtů. Počítač potřebuje už připravený přehrávač i půdorys v paměti. Vlastní vstupy do tohoto průvodce se neukládají do výzkumné série.

## Chci si něco naprogramovat deštěm

Otevři **DEST.command**. Zkus nejdřív dva řádky se stejným počasím `BBFFBB`. Poprvé jako program vyber `60bd`, podruhé `50bd`. O jediný krok se posune jediná počáteční vlna. Význam výstupu se změní z „oba na F“ na „alespoň jeden na F“.

Místo počasí můžeš zadat řadu povelů, třeba `1=!!0`. Značka `=` ponechá zapamatovanou hodnotu, vykřičník ji obrátí. Každý povel před startem položí na přítoky pět vln. [Návod, pokusy a důkaz](DEST.md) · [Přehrávač v jednom souboru](bezcasu.py)

## Chci si promluvit s tím, co se na Lenovu naučilo

Otevři **ROZHOVOR.command**. Tenhle pokus běží i bez Lenova. Vyber jeden z osmi skutečných běhů 28F. Mini dostane osm bajtů s rytmy kamene. Na obrazovce je uvidíš jako dvě krátké řady teček a písmen. Zadej třeba `0001011100`. První dva znaky vytvoří začátek příběhu. Dalších osm odpovědí pokryje všech osm různých trojic. Podle odpovědí můžeš zkusit poznat, na kterou minulou otázku ses právě zeptal a zda přišla přímá, nebo obrácená odpověď.

Pro nejzvláštnější chybu zvol první běh a napiš `!11111111`. Uvidíš vedle sebe dva rozhovory, které začaly jinak a teď dostávají stejné otázky. Při pokračování jedničkami se jejich odpovědi už nesejdou. Proč k tomu stačila jediná změna přijatého bitu, ukazuje [rozbor prvního běhu](JEDNICKA.md).

Ptej se dál. Tečka nechá hladinu jeden krok běžet bez otázky. Samotný otazník přehraje možné historie na jiných kopiích vody a ukáže, co oba rytmy skutečně dělají. Odpověď je odvozená ze samotných pohybů. Záznam pravidla druhého jádra se do přehrávače nenačítá.

Ke kopii na jiném počítači s Pythonem stačí společně uložit `vlny.py`, `rytmus.py` a vybraný `rytmus.bin` ze složky `results/language/00` až `07`. Ve stejné složce spusť `python3 -B rytmus.py rytmus.bin`. Osm bajtů nese jen dvě naučená pořadí pohybů. Pravidla vody, časy a krajina jsou ve sdíleném přehrávači.

## Mám minutu

Otevři **KAMEN.command**. V Terminálu potvrď start. Lenovo si vymyslí minulost a potvrdí, že ji má. Až teď vyber otázku. Můžeš si vymyslet vlastní. Například „Přišly bouře na různá místa?“ má v pořadí BB, FB, BF, FF odpovědi `0110`. Průvodce předá Lenovu jen trasu jednoho kamene. Nakonec porovná záznam s nezávislým výpočtem na Mini.

Pokud průvodce zavřeš po vylosování historie a před odesláním pohybu, stejná složka na Mini umožní pokračovat v rozpracované otázce. Pro novou otázku se připraví nová historie. Podrobnosti jsou v [KAMEN.md](KAMEN.md).

## Chci si sáhnout na svět zvenčí

Otevři **KONTAKT.command**. Před startem si vždy přečti pokyny. Samotné otevření nezahájí měření. Máš na výběr tři samostatné pokusy.

| Volba | Čas | Co je potřeba | Co se skutečně měří |
|---|---:|---|---|
| 1 · Co Lenovo ucítí | 4 min 31 s | Stolní ventilátor | Zda místní teploměr trefí, kdy jsi na počítač namířil vzduch |
| 2 · Tvoje pravidlo | 9 min 50 s | Stolní ventilátor, papír a tužka | Zda pohyb kamene vybraný podle prvních 12 odpovědí správně předpoví dalších 8 |
| 3 · Co uslyšíš ty | 3 min 46 s | Tiché okolí, papír a tužka | Zda tvůj obrázek souhlasí s devíti skutečnými rytmy výpočtu |

Začni jedničkou. Pokud šlo poznat alespoň osm dvojic z devíti, má smysl zkusit složitější pravidlo. Když výsledek nevyjde, uchováme i ten. Nedá se tím odlišit slabé proudění od pomalé odezvy nebo nedodržení rytmu. Smyslem prvního pokusu je zjistit, co naše konkrétní sestava dokáže zachytit.

U dvojky si na papír napiš `BB  FB  BF  FF`. Pod každý pár si soukromě zapiš **1 nebo 2**. Tvoje pravidlo může být úplně nesmyslné. Před začátkem ho do počítače nezadávej. Teprve až budou všechna měření hotová a původní předpovědi zamčené, opiš z papíru ty čtyři znaky. Potom se přenese záznam z Lenova. V poloze jedna míří ventilátor na počítač v prvním okně a v poloze dvě ve druhém. Ostatní dobu fouká stranou.

Používej jen vnější stolní ventilátor. Ponech větrací otvory volné, nepřidávej led, kapaliny ani zdroj tepla. S počítačem během zkoušky nehýbej. Nikde se nenastavují otáčky interního ventilátoru. Při zkoušce poslechu stolní ventilátor vypni.

U trojky si kresli čtvereček po čtverečku. Označ 1, 2 nebo ?. Až budeš mít všech devět znaků, přepiš je po řádcích do průvodce. Lenovo mohlo skutečně počítat, aniž to bylo slyšet. Slyšitelný rozdíl zase může mít i jiný zdroj než jeho ventilátor.

Každý pokus se ukládá do zvláštní složky v `soukrome/` vedle průvodce. Tato data v balíčku výzkumu nejsou. Pokud někdo odpověděl za tebe nebo se nepodařilo dodržet intervaly, řekni to průvodci. Úplná pravidla včetně kritéria první zkoušky jsou v [PLAN28D.md](PLAN28D.md).

## Když se něco přeruší

Počítač po startu měření až do konce nevyřizuje naše síťové příkazy. Průvodce můžeš kdykoli zastavit pomocí Ctrl+C. Pokud už měření běželo, na Lenovu samo doběhne. Žádné automatické restarty. Při ztrátě spojení až po uzavření lidských odpovědí lze ještě před dalším během načíst stejný výsledek ručně pomocí `python3 -B human.py --recover soukrome/nazev-behu`. Nahraď `nazev-behu` skutečným jménem složky. Nedoplňuj chybějící odpovědi dodatečně.

Pokud Lenovo mezitím ztratilo napájení, v RAM už měření není. Pro živé čtení kamene potřebuje obraz `river` nebo `soutok`. Na čerstvě spuštěném stejném obrazu si po potvrzení startu umí průvodce nechat znovu spočítat slovník. Spouštěče nikdy samy nepožádají o restart. [Ověření uložených dat](OVERENI.md) funguje i bez Lenova. Pro samostatný důkaz zachování paměti stačí jediný soubor `vlny.py`.
