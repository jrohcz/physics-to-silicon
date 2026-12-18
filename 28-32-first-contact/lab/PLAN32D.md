# 32D · paměť, která se při čtení mění

Dodatečný průzkum před prvním testem této části na Lenovu. Na Mini vyšla opakovatelná otázka. Nyní je cílem ověřit každý přechod a provést velký počet skutečných opakování. Pravidla samotného vývoje vody zůstávají z 32. Nepřidáváme jiná políčka ani indikátory minulosti do vody.

## Co jsme zjistili na Mini

Při prvním průzkumu v 32C se po čtení vracelo do původního cyklu jen velmi málo historií. U některých se však měnilo místo, kde byla informace vyjádřena, a přitom zůstávala čitelná. Zkoušeli jsme proto i další cesty kamene a jiné okamžiky čtení. Počáteční mezivýsledek pro slovo `LLDLLLLLDLLD` při dlouhé pauze byl 33 dostupných stavů. Když dovolíme další čtení hned po předchozím, včetně dosud neustálené vody, vznikne 44 stavů.

Příprava hladiny je táž jako v 32C do kroku 54. Od této chvíle se smí libovolně střídat pouze dvě operace.

- **Čekání** posune celou vodu o jeden krok.
- **Čtení** provede všech 12 vycházek téhož kamene, celkem 24 kroků. L z D4 na C4 a zpět. D z D4 na D5 a zpět. Třetí a sedmý krok po posledním návratu se podíváme do D8. Každý odečet zaznamená přítomnost nového čela. Po druhém odečtu je voda připravená na kteroukoli operaci včetně okamžitého dalšího čtení.

## Proč jde o libovolný počet čtení

Výchozí stav každé historie vložíme do vlastní množiny. Ze všech jejích členů počítáme úplné stavy následníků po čekání i čtení. Každý dosud neznámý stav přidáme. Zastavíme se, až v každé množině budou přítomni oba následníci každého jejího prvku. Pokud každé čtení uvnitř jedné množiny vrací stejné dva bity a pokud jsou tyto odpovědi čtyři různé, žádná posloupnost čekání a čtení nemůže znemožnit rozlišení výchozích událostí. Důkaz je indukcí podle délky posloupnosti. Čas neznámého čekání je libovolný, program čtení má přesně určený čas.

Samostatný soubor [vlny.py](vlny.py) stačí k ověření samotného důkazu. Kontrola přímo na Lenovu má vyzkoušet délky jedna až dvanáct v rostoucím pořadí při pevných okamžicích odečtu 3 a 7. Písmena vycházejí ze dvou hran zvolených při 32C. Kód výběru nemá dostat číslo vyhovujícího slova ani očekávanou pravdivostní tabulku. Požaduje se jen, aby při opakovaném čtení byly výstupy stálé a vzájemně různé. Volba časů je výsledkem předchozího průzkumu.

## Jak odlišit důkaz od zkoušky na křemíku

1. Exportovat na Mini celý seznam dosažitelných polí, obě hrany každého z nich a výsledek čtení. Porovnat se samostatným výpočtem po jednotlivých místech. Navíc otestovat všech 8 192 třináctipísmenných slov z 32C na všech těchto polích. Zjistit, zda i po libovolném počtu čtení bude stále možné položit každou z 16 závěrečných otázek. Závěrečná otázka už nemá povinnost paměť zachovat.
2. V oddělené části udělat čtyři pokusy po 250 000 čteních, jeden pro každou minulost. Mezi čteními nechat vodu přirozeně pokročit o 0 až 255 kroků. Semeno pro délky čekání vylosuje Lenovo. Žádné obnovování nebo dosazování uloženého vzoru do vody mezi čteními. Zaznamenat každý odstup, identitu hladiny před čtením i po něm a odpověď. Kontrola na Mini ověří každý přechod a počet skutečně odehraných kroků. Nulový počet chyb v konečné sérii sám o sobě nedokazuje možnost neomezeného opakování.
3. Vykázat všechna selhání. Ochrany čipu zůstávají zapnuté. Archiv 28E se nepoužívá. Přetrvávají dvě původní události, tedy dohromady dva bity rozlišitelného obsahu. Jde o výpočetně simulovanou vodu a omezenou odolnost proti dvěma povoleným operacím. Nic z toho nezaručuje odolnost proti libovolnému fyzickému poškození nebo přerušení napájení.
