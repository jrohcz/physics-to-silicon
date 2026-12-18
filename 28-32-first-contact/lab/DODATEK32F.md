# Co si pamatuje déšť, který neodpovídá na jednoduchou otázku

18. prosince, po prvních lokálních kontrolách 32F, před zkouškou na Lenovu. Počet 8 086 nejednoznačných souborů fází už známe. Dosud jsme je pouze vyloučili ze slovníku funkcí posledních dvou dešťů. Dodatečně na Mini vyhodnotíme, kolik předchozích událostí je třeba znát právě u těchto 8 086 programů se čtyřmi živými kruhy a oběma výpustmi. Všechny výsledky ponecháme, ať vyjdou jakkoli.

## Společná koncovka

Konečný graf jednoho programu obsahuje stav před prvním dnem a všechny dosažitelné hladiny po celých dnech. Z každého stavu vedou dvě hrany. Zvolíme libovolné dva počátky z tohoto grafu a přivedeme od té chvíle stejný déšť na obě hladiny. Po k dnech se ptáme, které dvojice hladin ještě mohou nastat a zda mezi nimi existují dvě různé odpovědi v D8. Každý počátek má nějakou přípustnou minulost. Dva počátky se mohou lišit délkou této minulosti.

Tyto množiny dvojic se jen zužují. Z libovolného pokusu lze odstranit první den společné koncovky a začít z jeho výsledku. Jakmile nastane shoda v D8 u všech dvojic, stačí znát posledních k událostí pro každé počasí délky nejméně k. Když se množina už nemění a přesto zůstává rozdíl, žádná konečná délka nestačí. Tím ještě není zaručeno, že lze uchovat první bit při *každém* pokračování.

Pokud se objeví taková neomezená závislost, zkusíme najít konkrétní dvojici stejně dlouhých příběhů začínajících různým prvním deštěm a s totožným dalším počasím. Po pevném začátku se může opakovat krátký úsek s případným pevným dojezdem ke čtení. Důkaz musí ověřit návrat celé dvojice hladin na koncích opakovaného úseku a rozdíl odpovědí po čtení. Není dovoleno tvrdit nekonečné uchování pouze z délky měření. Důkaz o libovolně dlouhých sezónách počítá s přiměřeně dlouhými přítoky.
