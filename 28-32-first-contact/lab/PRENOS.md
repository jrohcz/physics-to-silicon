# Jak přestěhovat rozehranou větu dvěma bity

Jedno místo na vodě, na kterém právě je nebo není vlna, nám nestačilo. Zkusili jsme si místo toho zapamatovat, **co by tato voda odpověděla na každou ze dvou otázek, kdyby přišla jako příští**. Na dvou oddělených kopiích položíme jednou nulu, jednou jedničku. Obě odpovědi čteme ze stejného okamžiku v minulosti.

U prvního programu z Lenova je v těchto dvou bitech všechno potřebné pro libovolně dlouhé pokračování rozhovoru. Dokonce i jeho [chyba](JEDNICKA.md). Když se změní způsob, jakým se s vodou smí pracovat, může být důležité i to, co jsme zahodili.

## Zkus to za minutu

1. Na Mini otevři [ROZHOVOR.command](ROZHOVOR.command) a vyber **1**. Na prvním řádku napiš `0`, na dalším samotné `@`. Po první otázce dostaneš dvojici **`@10`**. Můžeš okno zavřít.
2. Otevři [LENOVO.command](LENOVO.command) pro přímé spojení s Lenovem, nebo [DEST.command](DEST.command) na libovolném Macu s Pythonem. Napiš **`@10 11111111`**. Voda odpoví **`01010101`**. Pro příště ti zbývá **`@00`**.
3. Vrať se k prvnímu rozhovoru v [ROZHOVOR.command](ROZHOVOR.command). Zadej `@00`, teprve na další řádek `1111`. Na vodě vyjde `0101`. Úplně stejný výsledek máš dostat, když v novém prvním rozhovoru zadáš `0111111111111` najednou a podíváš se na poslední čtyři odpovědi.
4. V dešti změň začátek na **`@01 11111111`**. Teď přijde **`10101010`**. Zkus mezi jedničky vložit nulu a porovnat oba začátky.

Když používáš Terminal, na prvním počítači stačí `python3 -B rytmus.py`, na druhém `python3 -B bezcasu.py prenos '@10 11111111'`. V první složce musí být i `vlny.py` a příslušný osmibajtový program. Na druhém stačí `bezcasu.py`. Číslo 1 v nabídce znamená běh s indexem 00 v záznamech. Přenos mezi kamenem a deštěm `8d54` je určený právě pro něj. U ostatních dvojic rytmů můžeš znakem `@` přerušit a obnovit rozhovor se stejnou dvojicí.

## Jak jsme přišli na to, že dva bity stačí

Na Lenovu tvořil každou odpověď jeden ze dvou naučených rytmů kamene. Vodu v každém poli simulují tři čtyřiašedesátibitová čísla. Uchovávají celé čelo a obě fáze dozvuku. Kameny máme dané. Mezi otázkami jsme při společném výchozím stavu a okamžitém pokračování pro první rozhovor našli šest různých úplných hladin.

Na každou se podíváme přes dvě možné budoucnosti. Jejich odpovědi tvoří čtyři dvojice. Při další otázce zůstane dvojice správnou informací o stavu. Stačí si přečíst tento krátký záznam z výpočtu.

| Co může přijít jako odpověď na 0 a na 1 | Po otázce 0 zbude | Po otázce 1 zbude | Jak připravit déšť |
|---|---|---|---|
| 00 | 10 | 01 | FFB |
| 01 | 10 | 00 | BBB |
| 10 | 11 | 01 | FBF |
| 11 | 11 | 01 | BBF |

Vezmi třeba `10`. Když se zeptáš jedničkou, dostaneš druhý znak, tedy nulu. Zbude `01`. Při další jedničce dostaneš jedničku a zbude `00`. Potom se `01` s `00` střídají, dokud přicházejí jedničky. **Délka paměti o začátku nemá pro toto pokračování pevnou mez. Počet uložených bitů se přitom nezvyšuje.**

Proč se nedá zůstat u jediného bitu? Všechny čtyři dvojice jsou dosažitelné a každé dvě se liší v odpovědi na jednu z otázek. O té se můžeš rozhodnout až po přenosu. Při přesném přenosu pevné šířky bez dalších stop musí příjemce odlišit aspoň čtyři možnosti. Na konkrétní zadané pokračování může stačit méně.

Tabulka slouží ke kontrole. V přehrávači kamene se skutečně provádějí pohyby. V novém přehrávači se pohybují vlny na kruzích, v přítocích a v zátoce. Pro získání dvou odpovědí se zkusí obě možnosti na kopiích vody. Pro návrat ke kameni přehrávač zkusí všechny čtyři dvojice počátečních otázek a vezme hladinu se shodnými budoucími odpověďmi.

## Co jsme museli změnit, abychom přenesli i chybu

[Původní převod 32H](PLAN32H.md) zachoval sedm přesně naučených pravidel v dešti `a6f5`. První běh v něm zůstal nepřeložený. Původní čtení na D8 podle posledních tří otázek jeho chování nedokázalo vyjádřit. V [dodatečném hledání](DODATEK32H.md) jsme znovu připustili všech 65 536 poloh čtyř vln na stávajících kruzích. Pro každou otázku jsme směli použít libovolné pevné neprázdné slovo z B a F. Odečítat jsme dovolili čelo na jednom pevném místě na konci slova. Pro obě otázky platí stejná volba významu. Jedničkou je buď příchod čela, nebo jeho nepřítomnost.

**`8d54`** určuje polohy vln na čtyřech kruzích. Nula trvá pět dní `BFBBF`. Jednička trvá dva dny `FB`. Na konci slova je jedničkou nepřítomnost čela v **F3**. Kameny stojí. Voda se řídí stejným místním pravidlem jako dřív. Pravidlo šíření nezná číslo dne, slova ani dvě přenesené odpovědi.

Na Mini jsme spočítali všechny různé účinky neprázdných slov na všech denních hladinách. Každé takové slovo posílá každou hladinu do jedné další. Po doplnění B nebo F mohou dva shodné účinky vést zase jen ke shodnému účinku. Proto lze po uzavření množiny těchto změn skončit, i když délku slov neomezíme. Ze všech 275 128 790 uspořádaných dvojic různých účinků jsme hledali ty, které zachovají všechny potřebné rozdíly mezi historiemi. Každou dosažitelnou hladinu při čtení jsme museli umět jednoznačně označit jednou dvojicí budoucích odpovědí. Lenovo pak ověřilo účinky vybrané dvojice na úplných hladinách.

Pro klidnou počáteční vodu vyšlo 39 dvojic účinků ve 30 nastaveních, které od první otázky umožňují i čtení na jednom místě. Dvojici s nejkratším součtem délek slov, sedm dní, má sedm nastavení. `8d54` je první podle čísla. Ani při povolení přípravného počasí se nenašel odečet v samotném D8 na konci slova. Stejné omezení vyšlo po vynechání prvních dvou odpovědí. Každý ze čtyř stavů je totiž dosažitelný po některých dvou otázkách, včetně stavu počátečního. Kdyby od třetí otázky existovalo řešení, dosazením těch dvou otázek do přípravy bychom měli řešení od první odpovědi. Výsledek platí pro tuto krajinu, tyto přítoky a tento způsob čtení.

## Tři bajty, ve kterých je vidět omyl

Do [LENOVO.command](LENOVO.command) napiš `8d54aa`. Případně spusť `python3 -B bezcasu.py --soubor results/rain/echo/replay/8d54aa.dest`. Poslední bajt je `10101010`, takže na F a B prší čtyřikrát za sebou. Tím zadáš čtyři jedničky.

| Číslo otázky | Otázka | Míst s vlnou nebo s dozvukem | Odpověď |
|---|---|---:|---:|
| 1 | FB | 10 | 0 |
| 2 | FB | 0 | 1 |
| 3 | FB | 10 | 0 |
| 4 | FB | 0 | 1 |

Při čtvrté otázce by podle zadání návštěvníka měla vyjít nula. Vyšla jednička. Je to stejná chyba, kterou jsme zaznamenali na výstupu pohyblivého kamene. Záznam obsahuje [všech osm úplných denních stavů](results/rain/echo/replay/000.json). Po každé druhé otázce se zátoka vrací do klidu. Čtyři kruhy a přítoky jsou mimo ni. Dva různé příběhy se při vhodném začátku střídají mezi klidnou a rozvlněnou vodou v opačném pořadí. V každém jednotlivém okamžiku se liší.

Dva pětibajtové příklady mají stejný počet dešťů na obou místech a stejných posledních šest otázek. Zkus `8d544a6aaa` a `8d544c9aaa`. Po `001` následuje `101010`, po `010` následuje `010101`. Můžeš si zkontrolovat i [první](results/rain/echo/replay/8d544a6aaa.dest) a [druhý](results/rain/echo/replay/8d544c9aaa.dest) soubor.

V celé původní řadě 162 přijatých otázek včetně výuky souhlasí obě provedení se stejnými naučenými pohyby. V závěrečných 96 otázkách máme na Lenovu zaznamenané i tehdejší skutečné výstupy D8. Souhlasí všech 96 včetně čtyř omylů. Při přehrání jsme na Lenovu skládali 16 částí po nejvýše 48 dnech, na Mini běželo všech 585 dní dohromady. V každém místě spojení jsme přehráli takovou část předchozích otázek, která obnoví celou zátoku bez ohledu na výchozí stav z pětice dosažitelných hladin na hranicích otázek. U této konkrétní řady stačilo nejvýše pět otázek. Pro jiné řady taková pevná mez neplatí.

## Cena tří kapek

Před přerušením rozhovoru jde o dva bity. Přímý zápis dvěma dešti v libovolně dlouhé společné předloze na `8d54` selhal. Ověřili jsme všech 519 dosažitelných situací, když souběžně sledujeme čtyři možné výplně dvou volných míst a to, které z míst už prošlo. Doplnit lze společné B, společné F nebo jedno dosud nepoužité místo. Ani po uzavření všech možností nelze odlišit všechny čtyři budoucnosti. Tím jsme navíc překročili původní záměr ověřit délky do 24 dní.

Dovolíme-li tři různé pozice, stačí tři dny podle tabulky výše. Na drátě je pak zadání ještě delší. Obsahuje i polohy čtyř vln, další otázky a doplnění do celých bajtů. Přenos dále vyžaduje oba přehrávače, síťové zprávy a kontrolní odečty.

## Co se přestěhovalo na skutečném stroji

Na Mini jsme z původních nahraných hladin odvodili dvojice pro začátek a pro všech 96 hranic po další zkušební otázce. Všech 194 bitů šlo do [25 bajtů](results/rain/echo/future.bin) včetně šesti nul na konci. [Tento záznam](results/rain/echo/sealed.json) jsme uzavřeli před [losem](results/rain/echo/transfer/draw.json) společného pokračování. Přijímač dostal dvojice, předepsaný převod do deště a nové otázky. Původní rozhovor si znovu nepřehrával.

Na Lenovu jsme z každého přerušení vyzkoušeli dvě pokračování, `01111100100` a `11111100100`. První otázku volíme zvlášť, po ní následují čtyři jedničky a šest vylosovaných bitů. Všech 2 134 odpovědí se shodlo. Šlo o 194 skutečných požadavků, přitom jen osm různých zadání pro čtyři výchozí dvojice. Na konci dal stejný závěr `100` ve všech případech dvojici `11`. Rozlišovací zkouška tedy stojí na prvních odpovědích. Přechody všech čtyř možností při návratu jsme ověřili na Mini i mimo tuto konkrétní řadu.

Vše se opírá o dvě konkrétní otázky a o předem společné postupy. Přenáší se přesně schopnost odpovídat na ně v budoucnu. O vědomí nebo životě tento výsledek nic nevypovídá.

[Plán](PLAN-PRENOS.md) · [Hledání](results/rain/echo/search.json) · [První převod](results/rain/echo/replay/assessment.json) · [Dva bity](results/rain/echo/transfer/assessment.json) · [Návrat](results/rain/echo/return.json) · [Ověření](OVERENI.md)
