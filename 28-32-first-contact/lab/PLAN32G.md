# 32G · Přepisovatelná paměť z počasí

Doplňující důkaz a technická zkouška, 18. prosince před posledním startem Lenova. Vychází z pozorování na Mini popsaného v [dodatku k 32F](DODATEK32F.md). Po vyhodnocení 8 086 nastavení máme 5 192 takových, kde žádná pevná délka koncovky nestačí. Na Mini jsme hledali, zda dvě různé hladiny s různým čelem D8 mohou po čtyřech různých druzích deště zajistit všechny čtyři možné změny jednoho bitu. Zejména jsme zkoušeli cesty stejné délky a stejného počtu kapek. Průzkum dal příklad níže. Zde ověřujeme jeho existenci, nikoli výjimečnost.

## Dva předem odzkoušené příklady

Geometrie, počáteční podmínky, vazby a čas čtení jsou stejné jako v [32F](PLAN32F.md).

1. Při fázích `0039` začít `BB` nebo `FB`. Dále libovolněkrát opakovat `FB`. Po každé dvojici mají být původní dvě hladiny obnoveny v úplnosti a odpovědi v D8 různé. Provedeme i dvě celé zkoušky na Lenovu pro 1 024 událostí. Počasí se liší v jediné první bouři. Toto konkrétní udržování vyžaduje popsané pokračování. Jiné počasí může rozdíl smazat.
2. Při fázích `00b5` začít `BF` pro nulu, `FF` pro jedničku. Přehrání pěti bouří `BBFFF` má hodnotu zachovat, `BFBFF` obrátit, `FBBFF` nastavit jedničku a `FFBBF` nastavit nulu. V každém případě má po provedení zbýt *celá* správná hladina. Všechny čtyři povely mají dvě B, tři F a poslední bouři na F. Kratší čtveřice povelů při stejném počtu výskytů a společné poslední bouři nemůže existovat. Na nejvýš třech volných místech mají slova se stejnými počty nejvýš tři různá pořadí.

## Další pokusy na stejném čipu

- Pro oba vstupní stavy `00b5` použít čtyřdenní přípravu `FBFF` a `FFFF`. Ověřit shodu s dvoudenní přípravou. Pak vždy 204 pětic. V jednom páru zkoušek oběma hladinám předložit stejnou řadu povelů. Začíná nastavením nuly, zachováním, obrácením, zachováním, nastavením jedničky, obrácením, nastavením jedničky a nastavením nuly. Zbývajících 196 povelů vybrat pseudonáhodně z počátečního stavu vylosovaného na Lenovu. Požadujeme, aby se v součtu opravdu ověřilo všech osm přechodů ze dvou stavů čtyřmi povely.
- Ve druhém páru zkoušek používat 204 původně stejných pseudonáhodných vstupních bitů. Nula se při přípravě přítoků zanese jako zachování, jednička jako obrácení. Ověřit po *každé* pětici, zda D8 odpovídá paritě všech dosavadních bitů včetně počátečního. Vložení vstupních bitů do pětic tedy děláme my před spuštěním. Vývoj vody nečte číslo povelu, dosavadní paritu, žádné dřívější reakce ani seznam povelů.
- Celkem šest scén včetně dvou pro `0039`. Přítoky se připraví celé před prvním krokem. Z každé scény uložit jejich počáteční stav, příchody na výpustích, polohy čel v kruzích a celou hladinu po každém kroku. Po posledním dni ověřit vyprázdnění přítoků a návrat kruhů. Stejné teplotní pojistky jako v 32F. Ověřit shodu surového záznamu s ARM, všechny výstupy a stavy s nezávislým výpočtem a uzavření množiny stavů pro každý povel. Jakýkoli nesouhlas uvést.

Je to jediný přepisovatelný bit. Program spolu se vstupem je ve výchozím rozmístění vln. S délkou pokusu roste potřebná délka přítoků. Stejný počet dešťů ani kapek nezaručuje stejný příkon.
