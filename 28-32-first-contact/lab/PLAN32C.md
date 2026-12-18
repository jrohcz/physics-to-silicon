# 32C · otázka po ztrátě hodin

**Dodatečný průzkum.** Tohle je zkouška existence a úplné prohledání malé vymezené množiny, nikoli nová slepá studie. Na Mini už jsem našla kandidáta. Na Lenovu se zatím měří 28A. Pro odpovědi jsem nejprve zkoušela jednu nebo dvě vycházky různých délek a potom stejně dlouhé vycházky z téhož místa. Druhá cesta vedla k těmto podmínkám. Výsledek nemusí platit na libovolném terénu ani v delších oknech.

## Co smí být mezi minulostí a otázkou

Zůstává první pobřeží z pokusu 32. Po dvou bouřích přesuneme jediný kámen v D4 v čase 11 směrem dolů, v 24 zpátky, v 36 doleva, v 41 zpátky. Ostatní leží. Na všech čtyřech drahách se po kroku 54 opakuje celá hladina s periodou 4. Úplná kontrola časů 54 až 57 a návratu v 58 je tedy i kontrolou libovolně dlouhého čekání. Terén je původní. Z paměti vody nesmíme před otázkou nic přečíst. Přehrávač nedostane dvojici bouří, jejich stáří, fázi ani význam otázky.

## Co je otázka

Vyber jediný kámen a dvě různé hrany, přes které může do sousední vody. Každé písmeno znamená jít přes jednu z těchto hran a v následujícím kroku zpět. Kámen se vždy vrátí domů. Jen uvolněním původního místa vzniká vlna. Nikdy nezastavujeme, nemažeme ani nekopírujeme vodu uprostřed čtení v jedné realizaci. Po posledním návratu lze nechat krajinu běžet dalších 0 až 19 kroků. Přečteme jedinou odpověď, zda je v D8 právě čelo. Odečet s nulovým čekáním znamená stav po kroku posledního návratu.

Pro všechny otázky musí zůstat stejné oba směry, počet písmen i čekání na odpověď. Slovo lze měnit bez znalosti minulosti. Započteme jen odpovědi, které pro každou minulost vycházejí stejně ve všech čtyřech možných počátečních fázích. Pokud takto získáme všech šestnáct vzorů, umíme položit každou ano/ne otázku na dvě bouře. Kódování významů otázkám přiřadí až člověk při popisu.

## Vymezený důkaz

- Na prvním terénu je 49 možných neuspořádaných dvojic hran téhož kamene. Zkoušíme každé slovo délky 1 až 13 včetně. Pro každé vrátí Lenovo dvacet 16bitových čísel. Jednotlivé bity jsou skutečné stavy čela v D8 v pořadí čtyři fáze BB, čtyři FB, čtyři BF a čtyři FF. Celkem 802 718 slov a 256 869 760 jednobitových pozorování. Porovnání na Mini musí obsáhnout i slova, která se nehodí k žádné otázce.
- Předběžně vyšla jediná úplná trojice parametrů. Jde o kámen D4, levý a dolní směr, třináct vycházek a pět kroků čekání. Při dvanácti písmenech vyšlo nejvýše patnáct vzorů. Není dovoleno z toho vyvodit obecnou minimální délku programu. Rozsah čekání byl zvolen při průzkumu. Čtení může změnit uloženou informaci. Vrací se kameny, co se stane s vodou se změří zvlášť.
- Výstupní bity a výběr slov na Lenovu se porovnají se samostatnou implementací běžící na Mini, která používá nezávislé rozložení stavů. Zástupce každé otázky se ověří ještě krokováním jednotlivých míst. Provedeme i smazání veškeré vody a test přetrvání paměti po odpovědi.
- Navíc proběhne 256 samostatných případů v RAM na Lenovu. Lenovo nejprve vytvoří konkrétní místní minulost a z neznámé fáze uchová jen stav vody pro přehrávač. Potvrdí připravenost bez vydání počasí nebo stavu. Mini zvolí slovo až poté, podle nového losu ze zbývajících otázek v zamíchané šestnáctici. Na Lenovo pošle pouze pohyby. Po odpovědi teprve získá vnější kontrolní záznam. Stroj během této zkoušky nepřepíná podle významu slov ani podle třídy minulosti. Kontrolní záznamy aparatury jsou v téže RAM. Ověřujeme datové závislosti a chování, nikoli hardwarovou izolaci adres.

Je to stále lidsky vymezený svět a přehrávač. Kameny změnily vodu, vlny vykonaly konkrétní přechody. Netvrdíme, že vznikl život, libovolně velká paměť nebo univerzální počítač.
