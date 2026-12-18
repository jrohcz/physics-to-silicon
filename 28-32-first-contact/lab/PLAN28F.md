# 28F · návštěvník položí otázku, která se sama stane vzpomínkou

Doplňující pokus sjednocující 28 a 32 po prvním průzkumu opakovatelných přepisů na Mini. Předem jsme zjistili, že všechny níže zvolené jazyky jsou v dosahu nalezených pohybů. Zkouška má ukázat, zda lze ze skutečného počasí vybrat **jen dva rytmy jediného kamene**, které pak na jedné nepřetržité hladině povedou rozhovor. Druhé jádro bude skutečným účastníkem pokusu. Není to pokus s člověkem.

## Co se musí naučit

V každém kole přijde buď časný, nebo pozdní tepelný podnět. Návštěvník se jím současně ptá na jednu ze dvou předchozích událostí. Po odpovědi se dnešní otázka sama stane nejnovější zapamatovanou událostí. Např. časná otázka může znamenat „Byla poslední otázka pozdní?“ a pozdní otázka „Byla předposlední otázka časná?“.

V každé populaci má návštěvník jednu z osmi soukromých konvencí. Časný podnět má hodnotu 1, pozdní 0. Bit 0 pravidla prohodí role starší a mladší z obou předchozích událostí. Bez prohození se nula ptá na starší a jednička na mladší. Bity 1 a 2 obracejí požadovanou odpověď pro podnět 0 a 1. V každém okamžiku mají čtyři možné minulosti čtyři různé dvojice odpovědí na možnou dnešní nulu a jedničku.

Při nezávislých rovnoměrných podnětech může přístroj s jedním bitem vnitřní paměti bez dalších stop nabídnout jen dvě takové dvojice. Dvě zbývající historie, každá s pravděpodobností 1/4, musejí mít nejméně jednu chybnou odpověď ze dvou. Proto je jeho střední úspěch nanejvýš 3/4. Je to střední mez, konkrétní los ji může překročit. Zvlášť změříme nejlepší výsledek všech 256 pevných dvoustavových automatů a obou počátečních stavů přímo nad **zkušebními** odečty. Tato silná kontrola smí vybírat zpětně.

## Co dostane pobřeží

Počáteční voda odpovídá historii BB z 32E. Výběr dostane z měření 32E všechny odlišné přijatelné dvojice přepisu a průběžné odpovědi. Každou zastoupí první vyhovující uspořádání. Kandidátem je jakákoli uspořádaná dvojice těchto rytmů s opakováním. První se přehraje při místním odečtu nuly, druhý při jedničce. Žádné omezení na rytmy, které umějí zpoždění, držení posledních dvou bitů nebo správnou odpověď.

- Učení používá tabulku skutečně vyzkoušených následků rytmů na čtyřech stavech. Všechny dvojice začnou ve stejném stavu. Na začátku dvě otázky pro rozehřátí, pak 64 hodnocených. Návštěvník vyšle otázku a po oddechu požadovanou odpověď. Každá z obou zpráv má okno 600 ms, následuje 600 ms bez vysílání. První dvě odpovědi se nehodnotí. Každý kandidát postoupí po každém místním odečtu otázky a získá bod za odpověď shodnou s místním odečtem odpovědi učitele. Při shodě rozhodne první dvojice v pořadí podle čísla přepisu a odečtů, nezávisle na skrytém pravidle.
- Na konci učení proběhnou na jediné skutečně vyvíjené simulované hladině všechny zvolené pohyby od počátku podle naměřených otázek. Vítězná dvojice se už nezmění. Dříve než začnou další losy, musí být tento krok hotov.
- Následuje 96 nových otázek. Čip losuje další bity až po učení na straně návštěvníka. Každé kolo nyní zabere jen 1,2 s. Návštěvník vyšle otázku. Na straně pobřeží už vstupuje do výpočtu pouze znaménko vlastního teplotního odečtu a **jedna stále stejná voda**, na které se přehraje příslušná stovka. Není dovoleno volit podle čísla kola, tabulky minulostí, kartotéky předchozích odečtů ani jejich správnosti. Následující půlku kola odvysílá pobřeží odpověď D8. Zpět už nepřichází žádná oprava. Hodnotí se hlavně to, co se skutečně vrátí na čidlo druhého jádra. Nulu odhaduje příjemce při nekladném rozdílu, ale remíza závěrečného měření odpovědi se počítá jako chyba přenosu i neúspěch.
- Veškerá tepelná okna a ochrany zůstávají z 28. Pořadí osmi konvencí se na vnějším jádře na začátku hlavní série promíchá. Každá proběhne právě jednou. Předchází technická zkouška s 2 + 8 otázkami pro učení a 8 budoucími otázkami. Nezapočítáme ji. Nikdy nezapočítáme žádný pilot jako náhradu za nepříznivý výsledek.

## Co zveřejnit ve výsledcích

Všech osm běhů jednotlivě, přenos otázek i odpovědí, úspěch na výstupu z vody, úspěch na druhém jádře, zvolenou dvojici, počet remíz ve výběru a časové rezervy. Ověřit každou předpověď, stav vody a příjem z odečtů čidel. Vypočítat navíc kontrolu s novou hladinou BB před každou odpovědí. Je to dodatečná změna v přehrání, nikoli nová fyzická série.

Pro úspěch požadovat aspoň 80 % správných přijatých odpovědí přes všechny série. Na výstupu z vody musí být souhrnně o víc než 15 procentních bodů lepší výsledek než při každodenní obnově hladiny a o víc než 5 bodů lepší než u zpětně vybraného nejlepšího dvoustavového automatu. U nejméně šesti z osmi konvencí musí vítěz vyjadřovat pravidlo přesně i bez ohledu na počáteční dvoubitový obsah. To se posuzuje odděleně na všech 8 trojicích událostí ze všech čtyř stavů při dokonalém přenosu.

Popsat případný zásah pojistky, nedostupný hardwarový los, zpoždění čtení aspoň 5 ms, neúplný běh nebo pozdní zmrazení. Nevyřazovat nepovedená pravidla. Výběr ani definice dobré odpovědi nevznikly uvnitř vody. Jestliže se úloha podaří, z praktického hlediska půjde o předání naučeného postupu z tabulkové soutěže dvěma rytmům a ověření, že při rozhovoru už tabulku nepotřebují.
