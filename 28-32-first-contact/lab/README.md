# První kontakt · 28 a 32

Na jednom starém Lenovu jsme zkoušeli, jak se ve světě s jednoduchým místním pravidlem dá uchovat minulost, položit otázka a poznat, že něco za hranicí světa reaguje. Inspirací byla myšlenka z našeho rozhovoru brát program jako přenositelnou informaci o tom, co se stalo, ze které si konkrétní křemík vytvoří potřebnou budoucnost.

Nejzajímavější výsledek vznikl, když se první pobřeží naučilo něco špatně. Při další jedničce jeho odpověď někdy závisela na otázce z libovolně vzdálené minulosti. **Dva bity o stavu rozhovoru stačily k tomu, aby v něm jiný program mohl pokračovat se vším všudy včetně chyby.** Příjemce přitom používal déšť na pevném pobřeží. Původní program hýbal kamenem.

## Zkus přenést vlastní rozhovor

- V [ROZHOVOR.command](ROZHOVOR.command) na Mini vyber první běh. Zadej `0` a pak na samostatném řádku `@`. Dostaneš `@10`. Můžeš průvodce zavřít.
- V [LENOVO.command](LENOVO.command) napiš `@10 11111111`. Na Lenovu vyjde `01010101`. Zopakuj to s `@01 11111111` a vyjde `10101010`. Bez Lenova totéž udělá [DEST.command](DEST.command).
- První ze dvou přenesených bitů říká, jak by voda odpověděla na nulu. Druhý říká, jak by z téhož okamžiku odpověděla na jedničku. Příště se můžeš rozhodnout jakkoli. Ověřili jsme úplný soubor přechodů i 2 134 odpovědí na Lenovu. Společný přehrávač a převod dvojice do tří dnů deště musíš mít předem.

[Jak to funguje a co to stojí](PRENOS.md) · [Příběh jediné špatně zachycené otázky](JEDNICKA.md) · [Zkouška s člověkem](PRUVODCE.md)

## Čtyři bajty, které si můžeš zkusit sám

**`a6 f5 33 6c`**

Na Mini otevři [LENOVO.command](LENOVO.command) a napiš `a6f5336c`. Bez Lenova otevři [DEST.command](DEST.command) a zadej `?01011100`. Druhý zápis jsou tytéž otázky před překladem do deště.

V prvních dvou bajtech určíš počáteční polohy čtyř vln na čtyřech kruzích. Zbytek je počasí uložené v počátečních polohách vln na dvou přítocích. Kameny stojí. Voda se na každém místě vyvíjí podle stejného pravidla. Krok fyziky dostane současný stav a sousedy. Rytmus, délky otázek ani pořadí bouří v něm nejsou.

Krátký déšť B se ptá, jestli byla předposlední otázka dlouhá. Dlouhý BFF se ptá, jestli byla poslední krátká. **Každá otázka sama změní to, na co se dá zeptat příště.** Uprostřed té dlouhé navíc uvidíš obě minulé v pořadí, v jakém přišly.

| Otázka | B | BFF | B | BFF | BFF | BFF | B | B |
|---|---|---|---|---|---|---|---|---|
| Po dnech v D8 | 0 | 001 | 0 | 101 | 010 | 110 | 1 | 1 |

Čtvrtá i pátá otázka vypadají úplně stejně. Čtvrtá končí jedničkou, pátá nulou. Čtvrtou otázkou sis totiž změnil odpověď na pátou. Při tomto zadání čip dostal čtyři bajty a odevzdal šestnáct úplných denních stavů, dohromady 384 bajtů. Kód přehrávače, přenosové hlavičky, pravidla a geometrie jsou navíc.

[Otázky, soubory a důkaz](OTAZKY.md) · [Zkusit další příklady](PRUVODCE.md) · [Úplná měření a kontroly](PODROBNOSTI.md) · [Zopakovat ověření](OVERENI.md)

## Co bylo uvnitř čtyř bajtů

K zátoce z prvního pokusu jsme napojili čtyři kruhy, dva přítoky a osm jednosměrných vazeb dovnitř. Umístění, časy a zapojení jsme hledali na Mini. Uvnitř zátoky zůstal první úplný nález z pokusu 32 beze změn. Vlnu na jednom kruhu jsme posunuli o jediné políčko z `60bd` na `50bd`. Při stejných bouřích se význam odečtu v D8 změnil z „oba dny pršelo na F“ na „alespoň jeden den pršelo na F“.

Při prohledání 65 536 nastavení se našlo všech šestnáct možných reakcí na dva po sobě jdoucí deště. Většinou se přitom v D8 neukázalo nic. Při 52 912 nastaveních vyšlo od druhého dne vždy 0, pouhá čtyři nastavení ukázala včerejší polohu bez ohledu na dnešek. V úplných záznamech z Lenova se všech 393 216 hladin ve 24 dlouhých scénách shodlo s výpočtem Mini po každém jednotlivém kroku.

U dalších 5 192 nastavení žádný pevný počet posledních dešťů nestačí pro přesnou předpověď. U všech máme [konkrétní příklad](results/rain/witnesses.tsv), kdy se dvě stejně dlouhá počasí liší jediným, úplně prvním deštěm. Konkrétní společné pokračování přitom může být libovolně dlouhé a v D8 pořád půjde oba začátky rozeznat. Jiný déšť může rozdíl smazat.

Při `00b5` stačí pět dešťů pro jednu změnu paměti. Dvakrát prší na B a třikrát na F, naposledy vždy na F. Pouhým pořadím se rozhodne, jestli si má voda ponechat svou hodnotu, obrátit ji, napsat nulu, nebo napsat jedničku. Při každém z těchto přepisů se obnoví celá příslušná hladina. Na Lenovu jsme kromě důkazu všech osmi přechodů ověřili 816 po sobě jdoucích operací ve čtyřech bězích.

[Co dovede déšť](DEST.md) · [Přehrávač v jednom souboru](bezcasu.py) · [Původní záměr](PLAN.md)

## Dvanáct kroků tam a zpět

Představ si zátoku osm krát osm. Patnáct polí zabírají kameny, ostatní voda. Vlna zasáhne B1 nebo F1, o čtyři kroky později přijde druhá. Jsou tedy čtyři možné minulosti. Vlnu vidí vždy jen nejbližší čtyři sousedé. Voda za čelem vlny dva kroky odpočívá. Přesun kamene uhasí vlnu v místě, kam se kámen přemístil. Na uvolněném místě vytryskne voda.

Po krátké přípravě se všech 15 kamenů ocitne zase na svých původních místech. Když se neví, jak dlouho svět běží, nedá se z jediného místa určit minulost ani nekonečným sledováním. Dokonce žádná dvojice míst nerozliší všechny čtyři historie. Ve vzájemném časovém posunu mezi třemi místy A1, F1 a D6 se ale obě bouře zachovaly. [Jak se na to přišlo](PAMET.md).

Zkus s jediným kamenem na D4 udělat toto.

`LLDLLLLLDLLD`

Každé L znamená doleva a zpět, každé D dolů a zpět. Po posledním návratu se podívej na D8 ve třetím a sedmém kroku. Zapiš jedničku, pokud právě přišlo čelo vlny.

| První bouře | Druhá bouře | D8 po třech krocích | D8 po sedmi |
|---|---|---:|---:|
| B | B | 0 | 0 |
| F | B | 0 | 1 |
| B | F | 1 | 1 |
| F | F | 1 | 0 |

První odečet říká, zda druhá bouře přišla na F. Druhý říká, zda se místa lišila. Společně dají přesnou minulost. Teď můžeš se stejnou hladinou rovnou začít znovu, nebo čekat jakkoli dlouho. **Hladina se mění. Odpovědi se zachovávají.**

Všechny možnosti se vejdou do 44 různých stavů. Každý z nich má dva dovolené následníky, po kroku bez zásahu a po celém čtení. Všech 88 přechodů zůstává uvnitř správné skupiny. To je důvod, proč tvrzení platí pro libovolně dlouhý sled těchto operací. Lenovo potom provedlo čtyřikrát 250 000 čtení ze stále se měnící vody. V 158 476 729 krocích neudělalo při žádném čtení chybu. Dokonce 3 849krát začalo další čtení okamžitě. Tato konečná zkouška prověřuje konkrétní provedení na procesoru. Pro důkaz stačí [jeden krátký soubor v Pythonu](vlny.py). [Podmínky a omezení 32D](PLAN32D.md).

## Otázka může přijít později

Nevíš, zda tě jednou bude zajímat pořadí bouří, jejich shoda, nebo jestli vůbec někdy přišla bouře na F. Tohle rozhodnutí můžeš odložit. Třináct cest téhož kamene a jediný pohled na D8 dokážou položit každou ze šestnácti možných otázek s odpovědí ano či ne o dvou dávných bouřích. Třináctá cesta zde patří jinému způsobu čtení. Ten už zachování paměti nezaručuje.

V každém z 256 samostatných běhů na Lenovu nechal Mac nejdřív vzniknout skrytou hladinu. Až po potvrzení připravenosti vybral otázku. Odpovědi vyšly 256krát z 256. V náhodném vzorku bylo 166 různých kombinací otázky, historie a fáze. Samostatné úplné prohledání obsáhlo 256 869 760 jednobitových pozorování.

[Slovník a úplné prohledání 32C](KAMEN.md) · [Zkouška doma](PRUVODCE.md)

## Dokážeme vzpomínku přepsat?

Lenovo prozkoušelo 400 400 různých pořadí pohybů téhož kamene. Všechny pokusy používaly stejný počet pohybů i kroků čekání. Změnou jejich pořadí se z původních čtyř možností dalo udělat cokoli, co dovolují dvě uložené události.

Můžeš třeba chtít přepsat první bouři na B, ale jen tehdy, když i druhá byla na B. Stejná cesta kamene projde všemi čtyřmi minulostmi. Změní se jedině FB, ze kterého vznikne BB. Přehrávač během této cesty nic nečte, aby se podle toho rozhodoval.

Ze 108 různých přepisů jednou operací šlo složit všech 256 možných přepisů nejvýše čtyřmi operacemi. Tři vhodně zvolené operace dokonce stačí jako celá abeceda, pokud na délce nezáleží. Každou z šestnácti otázek lze přečíst a následně provést libovolný přepis. Na skutečném stroji jsme ověřili všech 4 096 kombinací ze všech čtyř počátků a potom dalších 65 536 náhodných operací na jedné hladině. Mini ověřilo všech 147 456 odpovědí a úplných koncových stavů bez jediné neshody. [Postup 32E](PLAN32E.md) · [Přesné rytmy](results/register/assessment.json)

## Co bylo nalezeno a co jsme zadali

Při hledání dostalo každé pobřeží stejná pravidla a počet kamenů. Předem jsme zkoušeli rozměry, umístění bouří, časy, zákon šíření i způsob výběru. Na Lenovu pak proběhlo 128 rodů se stejným počtem návrhů ve třech větvích. Výběr zvýhodňoval počet **odlišných reakcí** na staré počasí po jediném místním pohybu. Nepředal krajině žádnou konkrétní tabulku správných odpovědí.

| Postup | Rodů s úplnou nabídkou všech šestnácti odpovědí |
|---|---:|
| Výběr podle pestrosti reakcí | 21 ze 128 |
| Přijetí každého sousedního pohybu | 0 ze 128 |
| Vždy celé nové náhodné pobřeží | 0 ze 128 |

Další pokusy vždy používají první úplný nález. Byl to rod s indexem 6, návrh 367, po 48 přijatých změnách. Vzniklo 45 legálních přesunů. Mac se na každý zvlášť zeptal Lenova pro všechny čtyři historie. Všech 180 výsledných hladin včetně doznívání souhlasilo s nezávislým výpočtem. Při cílené výměně části hladiny mezi dvěma historiemi šla ve třinácti ze šestnácti ověřených případů přesunout odpověď pomocí jediného místa. U zbývajících tří byla potřeba dvě.

[Plán 32](PLAN32.md) · [Hledání](results/evolution/search.json) · [Odpovědi a zásahy](results/evolution/questions.json)

## Co je za hranicí vody

Pobřeží může dát procesoru práci dříve nebo později. Druhé fyzické jádro běžící mimo simulovaný svět vnímá změnu na vlastním čidle. Může se zachovat podle ní, nebo ji ignorovat. I odpověď je výpočet vln, který se projeví na čidle prvního jádra. Jedno jádro neodečítá log druhého, když se rozhoduje. Při kalibraci na dosud nepoužitém pořadí šlo správně rozlišit 127 ze 128 pokusů jedním směrem a 125 ze 128 zpátky.

Kód pro časování, volbu pohybů, soutěž, přepočet teploty na lokální podnět a vyhodnocení jsme napsali my. Jádra mají společný fyzický čip, dobu začátku i délky oken. Odezva měřená digitálním čidlem je skutečná. Neizolovali jsme všechny možné mechanismy na úrovni pouzdra a mezi jádry není hardwarová hranice důvěry. Síť zůstala připojená, během časovaných pokusů Lenovo nevyřizovalo příkazy.

V 28A se prostředí chovalo podle jednoho ze šestnácti skrytých pravidel. V živé části se pobřeží vždy naučilo správně odpovědět pro všechny čtyři kombinace bouří. Při zopakování přesně téhož sledu odpovědí druhého jádra s nově promíchaným počasím to nedokázalo v žádném ze šestnácti běhů. V tomto testu muselo přehrání vždy následovat až po živé části. [Výsledky 28A](results/contact/series.json)

V 28B následovaly první dva dny stejné bouře. Když se pokus s druhým zásahem mohl vyvinout podle úspěchu předpovědi třetího dne, bylo správně 956 z 1 024. Při povinném opakování prvního zásahu bylo správně 521 z 1 024. Zajímavý je i dodatečný test. Kdybychom znali správná řešení testu a směli si v každém běhu vybrat nejlepší pevnou funkci jednoho odečteného znaménka, dali bychom nanejvýš 557. Maximem pro dvě znaménka bylo 956, přesně tolik, kolik předem vybrané pohyby opravdu daly. [Původní zkouška](results/inquiry/series.json) · [Dodatečná kontrola](results/inquiry/signals.json)

Ve 28C se střídání spánku a bdění druhého jádra řídilo tajným periodickým rozvrhem. Dvoje spojené hodiny z vln dostaly 240 kol na pozorování. Poté najednou odevzdaly předpovědi na dalších 240 kol ještě před první další odpovědí. Osmkrát z osmi souhlasila délka cyklu i jeho začátek. Vyšlo 1 920 správných předpovědí z 1 920. V promíchaných kontrolách se stejným zastoupením výsledků to bylo 967. Nové měření po každé otázce by v pravidelné části dalo 1 840 správných odpovědí. Zde se používají umělé dny z předem vybrané sady. [Hodiny](results/seasons/series.json) · [Jak závisely na délce pozorování](results/seasons/prefixes.json)

### Jak by vypadal falešný kontakt

V 28D jsme spustili tři kontroly bez domluveného účastníka. Shodlo se 3 z 9 náhodně vylosovaných oken a 4 z 9 náhodných tipů na obrázek. V prostřední kontrole se náhodně vybralo pravidlo `1111`. I bez člověka se podle čidla prosadil pohyb D4 → D3, který odpovídá pořád stejně. Výsledkem bylo **osm správných předpovědí z osmi**. Skutečné čidlo přitom s losem souhlasilo jen v pěti případech z osmi. K přijetí výsledku bychom vedle skutečného účastníka vyžadovali aspoň sedm. [Kontrolní pokus](results/lab-controls/2/assessment.json) · [Vlastní pokus s člověkem](PRUVODCE.md)

### Význam přišel o patnáct hodin později

V 28E leželo v RAM 512 hladin pro hlavní pokus a dalších 32 pro technickou zkoušku. Druhé jádro vylosovalo pravidla hlavní série až po 15 h 33 min 08 s. V každém bloku se na čerstvých bouřích vybralo ze šestnácti cest kamene bez popisu významu. Jedinou odměnou pro výběr bylo to, co se dalo vyčíst z vlastního čidla. Každá vítězná cesta pak už bez opravy přečetla šestnáct starých hladin.

| Jaká byla odezva | Úplně správné bloky | Odpovědi na staré vodě | Tentýž pohyb po smazání vody |
|---|---:|---:|---:|
| Podle toho, co pobřeží udělalo | 16 z 16 | 256 z 256 | 160 z 256 |
| Nezávisle na tom, co udělalo | 0 z 16 | 136 z 256 | 112 z 256 |

Pořadí obou podmínek se střídalo podle losu. Stejnou minulost jsme zastoupili ve čtyřech různých fázích. Jednotkou porovnání je proto celý blok. Při posledním čtení po 16 h 56 min 08 s bylo všech 13 056 bajtů archivu beze změny. V průběhu čekání se tyto vlny v paměti dál nevyvíjely. [Výsledky](results/old-water/series.json) · [Časová posloupnost 43 běhů](results/old-water/chain.json)

[Kalibrace](KANAL.md) · [Plán celého pokusu](PLAN.md) · [Jak nezávisle zkontrolovat výsledky](OVERENI.md)

## Osm rozhovorů dvou jader

V 28F se otázka po odpovědi sama stane nejnovější ze dvou zapamatovaných událostí. Na každý ze dvou podnětů smí pobřeží odpovědět jen jedním pevným rytmem kamene. Zkoušelo se 383 161 dvojic. Po 64 hodnocených příkladech se výběr uzavřel a přišlo 96 nových otázek. Nikdo už jeho odpovědi neopravoval. Úspěch se posuzuje podle toho, co přijme druhé jádro.

| Co měříme | Správné odpovědi ze 768 |
|---|---:|
| Nová voda před každou otázkou, dodatečné přehrání | 358 |
| Nejlepší dvoustavový postup vybraný zpětně na testu v každém běhu | 613 |
| Skutečná voda v D8 proti vyslaným otázkám | 746 |
| Skutečný návrat na čidlo druhého jádra | 735 |

Proti vstupům, které první čidlo opravdu přijalo, odpověděla voda správně 764krát. Všechna čtyři selhání patří prvnímu běhu. Ve zbývajících sedmi naučené dvojice splnily zadané pravidlo při přesném vstupu ve všech 32 případech na běh. Jedna dvojice má osm bajtů. Po přenesení na Mini a dosazení týchž místně zachycených otázek se shodlo všech 1 296 úplných stavů zátoky a všech 768 testovacích odpovědí vody. [Plán 28F](PLAN28F.md) · [Běhy](results/language/series.json) · [Přehrání](results/language/transfer.json)

### Když se kámen přestal hýbat

Při původním převodu 32H se do deště `a6f5` vešlo sedm naučených rozhovorů. Překladatel na Mini směl zvolit význam krátké otázky, den čtení dlouhé otázky a přiřazení jedničky k čelu vlny nebo k jeho nepřítomnosti. Pak se výklad už neměnil. Při přísnějším odečtu na konci slova v D8 šly přímo vyjádřit jen dvě z osmi původně zadaných konvencí. Fungovalo jen pět nastavení ze všech 65 536 a vždy byla obě slova různě dlouhá. [Proč to lze tvrdit i pro libovolně dlouhá slova](OTAZKY.md)

Při skutečném přehrání sedmi rozhovorů se shodlo všech 672 původních odpovědí vody v testu. Předávali jsme už zaznamenané otázky tak, jak je zachytilo čidlo. Tím se zachovaly i omyly vůči původnímu vysílateli. Lenovo přehrávalo po částech. Mini ověřilo celou řadu souvisle. Původní výsledek zůstává sedm z osmi. [Výsledky 32H](results/rain/speech/assessment.json)

U prvního běhu se v době učení změnila otázka 39 z nuly na jedničku. Z původního `1011` se na vstupu stalo `1111`. Po změně jen této jediné otázky zpátky na nulu v dodatečném přehrání vyhrál přesný postup. Na skutečném Lenovu vyhrál jiný. Když přicházejí jedničky, dělá chybu na čtvrté, šesté, osmé a každé další sudé v řadě. [Jak to víme](JEDNICKA.md)

Pro tuto chybu jsme nakonec našli nové počasí `8d54` a odečet ve F3. V dodatečné zkoušce souhlasilo všech 96 původních odpovědí včetně čtyř chyb. Přímo na Lenovu zkus `8d54aa`. Při druhé a čtvrté otázce je celá zátoka klidná. Na další stejný déšť znovu odpoví. [Tři bajty, nalezené řešení a přenos v obou směrech](PRENOS.md)

## Hranice tvrzení

Voda a kameny jsou simulované v paměti Lenova. Čip i odezva jeho teplotních čidel jsou skutečné. Vnější výběr, pozorovatel a časování jsou naše práce. Zkoušky dokládají omezenou paměť a výpočet v konkrétním světě. Neprokazují vznik života, vědomí, obecně programovatelného počítače uvnitř vody ani světové prvenství. Pro zkoušku s člověkem máme tři kontrolní běhy bez účastníka a průvodce [KONTAKT.command](KONTAKT.command). Dorozumění s člověkem průvanem nebo zvukem zůstává otevřené.
