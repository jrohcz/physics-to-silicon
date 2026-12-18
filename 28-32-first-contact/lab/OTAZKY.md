# Déšť se ptá na déšť

V první verzi pokusu hýbal někdo kamenem. Teď už můžeš položit na stůl čtyři bajty, spustit příboj a odejít.

`a6 f5 33 6c`

V prvních dvou bajtech máš čtyři polohy vln na čtyřech kruzích. Ve druhých dvou je šestnáct dešťů. Kódování je stejné jako u [ostatních pokusů s deštěm](DEST.md). Čti po jednom bitu zleva. Nula prší na B a jednička na F.

`B BFF B BFF BFF BFF B B`

Každá otázka začíná na B. Mezery jsem dopsala pro tebe. V přítocích nejsou.

| Otázka | Co se ukáže na konci v D8 |
|---|---|
| Krátká `B` | Byla předposlední otázka dlouhá? |
| Dlouhá `BFF` | Byla poslední otázka krátká? |

Zkus si tipnout, co to řekne na čtvrtou otázku. Poslední byla krátká, takže na konci čekáš jedničku. Při páté položíš **úplně stejnou otázku**. Jenže teď už se ptáš na čtvrtou. Ta byla dlouhá, takže vyjde nula.

U dlouhé otázky navíc v prvních dvou dnech uvidíš celé dvě předchozí otázky v pořadí, v jakém přišly. Krátká se objeví jako 0, dlouhá jako 1. Třetí den doplní opak novější hodnoty. Tady je celý příklad. Klidná zátoka se zpočátku při těchto dotazech chová, jako by před ní byly dvě krátké otázky.

| Číslo | Minulé dvě | Dnešní otázka | D8 den po dni | Odpověď na konci |
| --- | --- | --- | --- | --- |
| 1 | 00 | B | 0 | 0 |
| 2 | 00 | BFF | 001 | 1 |
| 3 | 01 | B | 0 | 0 |
| 4 | 10 | BFF | 101 | 1 |
| 5 | 01 | BFF | 010 | 0 |
| 6 | 11 | BFF | 110 | 0 |
| 7 | 11 | B | 1 | 1 |
| 8 | 10 | B | 1 | 1 |

V osmi otázkách došlo přesně jednou na všech osm možných trojic. Za celou dobu se nepohnul jediný kámen. I otázky a pravidelný déšť na jiných místech představuje tatáž voda. Vlnu po výpusti vede vazba jen jedním směrem. Dalších šestnáct kroků místní fyziky označujeme při čtení za den.

## Zkus to

Na tomhle Mini můžeš otevřít [LENOVO.command](LENOVO.command) a odeslat `a6f5336c`. Lenovo vrátí všechny hladiny, Mini je samostatně spočítá a porovná. Pro kratší příklady dej `a6f536` nebo `a6f563`. První obsahuje otázky 0110, druhý 1001. U obou prší úplně stejně často na B a na F.

Bez Lenova stačí [jediný soubor v Pythonu](bezcasu.py). Spusť [DEST.command](DEST.command) a napiš třeba `?0110`, nebo v Terminálu zadej následující příkazy.

```sh
python3 -B bezcasu.py otazky 0110
python3 -B bezcasu.py otazky 01011100
python3 -B bezcasu.py --soubor results/rain/speech/a6f5336c.dest
```

Soubory [první tři bajty](results/rain/speech/a6f536.dest), [druhé tři bajty](results/rain/speech/a6f563.dest) a [čtyřbajtový příklad](results/rain/speech/a6f5336c.dest) obsahují jen samotné binární zadání. Zákon, geometrie i čtení jsou společné a zabírají další místo. Délka obou přítoků roste s počtem dešťů.

## Co to dokazuje

Při hranicích otázek je včetně výchozího stavu dosažitelných osm různých hladin. Pro každou lze vyčíslit obě možnosti a ukázat, jakou historii ponese následující hladina. Celkem šestnáct přechodů. Jakmile jsou všechny uvnitř této malé množiny a vždy souhlasí i jejich odpovědi v každém dni, není třeba omezovat počet otázek. Pro každou konečnou posloupnost musíme na počátku zajistit dostatečně dlouhé přítoky.

Dvě předchozí otázky stačí k předpovědi odpovědi. Pro úplnou obnovu vody je někdy třeba třetí. Po `000` a `100` vyjdou při dalším dotazu stejné odpovědi, ale po třetí otázce se obě zátoky pořád liší. Jakmile se shodují poslední tři otázky, na hranici slov se shoduje úplně celá zátoka. V [ověření](rain_voice.py) jsou uložena jen místní pravidla a podmínky, které ověřujeme. [Skutečné přechody](results/rain/speech/assessment.json) zahrnují i obě fáze dozvuku.

## Jak úzká je tahle možnost

Při hledání jsme zkusili všech 65 536 nastavení čtyř aktivních kruhů na stejném pobřeží. Každá ze dvou otázek mohla být jakékoli pevné neprázdné slovo z B a F. Odečítali jsme jedině čelo v D8 na konci slova. Po dvou úvodních otázkách musí jedna z dalších dvou možných otázek dávat starší a druhá novější hodnotu. Každá smí mít význam obrácený. To je osm jazyků z pokusu 28F.

V této úzké zkoušce prošlo jen pět nastavení, `a6f4` až `a6f8`. U všech je kratší otázkou jediné `B`. Fungují dvě z osmi konvencí. Žádné řešení se dvěma stejně dlouhými slovy. Kdybychom připustili jiné body odečtu, jinou přípravu nebo jinou fyziku, tohle omezení už na ně nelze vztáhnout.

Délku slova jsme přitom předem neomezili. Každé slovo převádí každou dosažitelnou hladinu do jiné nebo téže hladiny. Dvě slova se stejnou změnou pro všechny výchozí hladiny mají i stejný výstup v D8. Každé další prodloužení se u obou projevuje totožně. Stačí tak najít všechny změny, dokud připojením B či F nemůže vzniknout žádná další.

[První hledání](rain_alphabet.py) na Mini spojilo stavy se stejnou pozorovatelnou budoucností. [Druhé hledání](rain_speech_test.c) pracovalo se všemi dosažitelnými hladinami bez tohoto spojování. U každé změny zaznamenalo i to, zda do ní šlo dojít z některého neprázdného slova ještě jedním písmenem. U všech úspěšných dvojic má kratší člen jen jediný způsob vzniku, přímo z `B`. [Zkrácené prohledání](results/rain/speech/alphabet.json) a [výsledek přímého prohledání](results/rain/speech/alphabet-c.json) se shodují v nastaveních a možných jazycích.

## Jak sem přenést, co se naučilo jiné pobřeží

Když chceme všech osm jazyků, musíme rozšířit pravidla pozorování. Jednou na celý rozhovor rozhodneme, která otázka je krátká, zda u dlouhé čteme druhý nebo třetí den a zda jako ano chápeme vlnu nebo její nepřítomnost. Tři volby dělá překladatel na Mini. Zjistí chování dvou naučených rytmů jen z osmi bajtů a ze společné fyziky. Teprve pak dostane řadu místně zachycených otázek. Hranice slov zná člověk nebo přehrávač. Pravidlo šíření je všude stejné.

Příkaz pro Lenovo umí naráz nejvýše 48 dní. Při ověřování delších rozhovorů proto každé nové zadání začíná posledními třemi otázkami z předchozího dílu. Po nich musí souhlasit celá hladina. Mini navíc rozvine totéž počasí souvisle. Přenášíme chování na zachycených podnětech včetně chyb původního příjmu. K novému přenosu teplem při této kontrole nedochází.

Jedna z osmi původních dvojic přesahuje paměť posledních tří otázek. Pro ni jsme později změnili počasí a místo odečtu. [Jak se podařilo přenést i tuto chybu](PRENOS.md)

[Plán](PLAN32H.md) · [Překlad a kontrola](preklad.py) · [Výsledky](PODROBNOSTI.md)
