# 32H · Déšť, který se ptá na déšť

18. prosince v průběhu 28E. Doplňující zkouška po průzkumu na Mini, před startem obrazu `soutok` a před losováním jazyků 28F. Použijeme jeho už hotový obecný povel pro 3 až 8 bajtů a původní krajinu z 32. SHA-256 hotového obrazu je `0a389ddd3657383bebd435b8743c6bec9b4d7750bbe45751e62cae40f08d1622`. Žádné doplnění firmwaru kvůli této zkoušce.

## Co jsme našli, když každý den přestal být otázkou

Na Mini jsem při volbě světa pro 32F zkoušela také úlohu z 28F. Teď jsem dovolila otázkám trvat různě dlouho. Dvě pevná neprázdná slova z B a F mají označovat dvě otázky. Při prvním hledání čteme jen čelo v D8 na konci slova. Po přípravě dvěma libovolnými otázkami musí každá další odpověď odpovídat témuž jazyku z osmi pro libovolně dlouhý sled otázek. První slovo začíná vždy nad klidnou vodou. Jiné přípravné předpony, jiné místo a časy čtení ani opačná znaménka do tohoto úzkého hledání nepatří.

Průzkum na Mini dal pouze pět nastavení čtyř kruhů z 65 536, `a6f4` až `a6f8`. Vyšly jen dva z osmi jazyků, čísla 4 a 5, a vždy s různě dlouhými slovy. Zopakujeme úplné hledání včetně kontroly možnosti stejně dlouhých slov. Jestliže se úzký výsledek nepotvrdí, uvedeme to. Toto úplné prohledání je místní výpočet na Mini. Na Lenovu ověříme konkrétní důsledky.

Krátké řešení `a6f5` má silnější vlastnost. Označme `B` krátkou a `BFF` dlouhou otázku. Jako začátek počítejme dvě krátké. Během každé otázky se v D8 postupně objeví toto.

| Otázka | První den | Druhý den | Třetí den |
| --- | --- | --- | --- |
| B | Byla předposlední dlouhá? | | |
| BFF | Byla předposlední dlouhá? | Byla poslední dlouhá? | Byla poslední krátká? |

Otázka se potom sama stane poslední. Ověřit úplný graf včetně dozvuků. Po třech slovech musí být celá zátoka určena těmito slovy bez ohledu na předchozí dosažitelný stav. Ověřit i případ, kdy dvě slova pro celou zátoku nestačí. Jediný čtyřbajtový příklad `a6f5336c` odpovídá řadě `01011100`, kde 0 je krátká a 1 dlouhá. S úvodními dvěma nulami zahrne všech osm trojic. Ověříme i tříbajtové `a6f536` a `a6f563`.

## Překlad programů z 28F

Zkusíme přenést chování naučených dvojic na vodu bez pohybu kamene. Zkouška posuzuje přenos, nikoli novou schopnost učení. Zde už dovolíme tři volby pro celý rozhovor.

- Který ze dvou podnětů vyjádří krátká otázka.
- Zda u dlouhé číst druhý, nebo třetí den. U krátké čteme její jediný den.
- Zda jedničku vyjádří příchod čela, nebo nepřítomnost čela. Toto přiřazení je společné oběma otázkám.

Z každého osmibajtového programu odvodíme na Mini jeho odpověď na všechny trojice nad všemi dosažitelnými počátky jako v `rytmus.py`. Volíme podle těchto odpovědí. Žádné čtení klíče, zásahů učitele nebo budoucích otázek pro volbu překladu. Nevyjádřitelné dvojice vykážeme. Odlišit dvě konvence přímo na konci slov od osmi s dodatečnou volbou pozorovatele. Slova pro přenos jsou pořád jen `B` a `BFF`. Mini zná hranice slov, jednotlivá políčka ne.

Každou přeložitelnou dvojici vyzkoušíme od třetí otázky nad celou posloupností místně přečtených znamének z 28F. Porovnáme s přehráním rytmů. U závěrečných 96 otázek také přímo s tehdejším výstupem D8 uloženým Lenovem, i v případech, kdy byl přenos teplem chybný. Odpověď je třeba zachovat i při chybě. Jedná se o přehrání přijatých otázek, nikoli další fyzický rozhovor s druhým jádrem.

Povel přijme nejvýše 48 dní a založí vždy novou vodu. Pošleme nejvýše 12 nových otázek a mimo první kus zopakujeme tři předchozí k obnově celé zátoky. To je nejvýše 45 dní. Poslední bajt doplníme zprava B. Zkontrolujeme všechny denní hladiny včetně doplnění a přechod do nepřerušené řady po opakovaných třech slovech. Pro srovnání spočítáme na Mini každý rozhovor také vcelku. Potřebujeme přesnou shodu všech odpovědí a úplných denních stavů při spojení kusů. Souvislý výpočet této délky na Lenovu tím nevznikne.

Pokud naučený program žádnému z osmi jazyků neodpovídá, nepřiřadíme mu žádný náhradní. Samostatně zkontrolujeme všech osm konvencí i v případě, že se některá v běhu nenaučí. Jde o výsledek pro jednu zvolenou geometrii, stejná pravidla a připravenou obsluhu vstupů a čtení. Velikost dat měříme odděleně od síťové obálky, připraveného světa a čtecí konvence.
