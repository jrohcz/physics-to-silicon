# 32E · když minulost smíme také měnit

Doplnění po výsledku 32D na Lenovu a po průzkumu na Mini během měření 28B. Dvě bouře mají čtyři možné historie. Při čtení jsme měnili fyzický stav simulované hladiny a zachovávali, kterou minulost znamená. Teď chceme změnit i to, kterou minulost znamená, aniž bychom ji předem museli zjistit.

## Co jsme již vybrali

V průzkumu po 32D jsem na Mini procházela stavy dostupné ze čtyř hladin po kroku 54 přes každé čekání a okamžité výlety kamene D4 doleva nebo dolů a zpět. Vyšlo 58 747 různých stavů na hranicích těchto pohybů a 59 cyklů při čekání. Některé původní cykly jsou po určitých zásazích navždy nedostupné. Proto jsem hledala jiné čtyři reprezentace ve stejném světě a společný způsob jejich seřízení. Zkoušela jsem několik délek a zastoupení písmen. Potom jsem na Mini zkontrolovala i 400 400 pořadí vybraného pokusu, z toho 217 353 použitelných. Cílem je vyčerpávající ověření konstrukce a nezávislé uskutečnění na Lenovu. Počty dostupných stavů zvlášť zkontrolujeme.

Tečka je jeden krok vody. `L` a `D` jsou stále přesuny kamene tam a hned zpátky, každý tedy trvá dva kroky. Vstup může být kterákoli ze 44 hladin po čteních a čekáních z 32D. Provedeme dvakrát za sebou dvanáctipísmenné čtení 32D, aniž použijeme jedinou odpověď, pak `.DD.LLL.D` a 31 kroků čekání. Tím je připravena jedna ze čtyř podob paměti. Při přípravě ani později není dovoleno nahrazovat vodu vzorem podle čísla historie. Ve vyhodnocení značíme čtyři historie čísly 0 až 3 v pořadí BB, FB, BF, FF.

## Sto kroků

1. Vždy `L..L..L.L` a 33 kroků čekání. Dohromady 46 kroků. Účelem je dostat každou přípustnou podobu téže vzpomínky do stejného stavu bez znalosti fáze.
2. Následuje vždy devět teček, čtyři `L` a tři `D` v libovolném pořadí. Dohromady 23 kroků. V kroku 69 zaznamenáme, zda v D8 právě přichází čelo vlny.
3. Počkáme přesně 31 kroků. Po každé stovce lze čekat navíc jakkoli dlouho. Odstup uvnitř stovky měnit nesmíme.

Tím má každá stovka přesně osm cest doleva, tři dolů a 78 kroků bez zásahu. Přehrávač nemá během stovky přístup k odpovědím, minulosti, popiskům ani číslicím udávajícím fázi. Rozhoduje pořadí pohybů a čekání.

## Jak se stanoví význam

Na Lenovu prozkoušet všech 400 400 různých pořadí prostřední části v pořadí tečka, L, D. Čtyřem vstupům odpovídají čtyři seřízené stavy. Pro přijetí každého pořadí je třeba, aby pro každý vstup po kroku 100 byla voda na cyklu délky nejvýše 32. Pro **každou jeho fázi** musí prvních 46 kroků následující stovky vést do jednoho a téhož ze čtyř seřízených stavů. Do slovníku přijmout první pořadí pro každou kombinaci přechodu a čtyř průběžných odpovědí. Tento postup používá rozlišení stavů zvenčí, voda při skutečném hraní provádí jen místní pohyby.

- Prověřit, zda existují všechna čtení zachovávající význam pro všech 16 otázek. Zjistit počet různých přepisů jednou stovkou. Z nich najít nejkratší složení pro každý z 256 přepisů. Navíc zkusit, zda by stačily tři základní přepisy.
- Pokud vyjdou všechna čtení a k přepisu stačí nejvýše čtyři stovky, bude mít program pevnou délku pěti stovek. Nejdřív přečte libovolnou otázku a pak libovolně změní paměť. Do čtyř míst se doplní příslušný počet přepisů beze změny. Vyzkoušet všech 4 096 kombinací otázky a přepisu z každého ze čtyř počátků. Před každou stovkou vylosovat 0 až 255 dalších kroků. Uložit všechny odpovědi a všechna konečná pole každé stovky. Navíc provést 65 536 náhodných stovek bez jediného obnovení původního stavu. Generátor spustí hardwarový los.
- Na Mini zkontrolovat úplnou tabulku nezávisle, včetně nepřijatých pořadí. Prověřit uzavřenost používaných stavů pro seřízení po libovolné pauze. Ověřit každou uloženou hladinu, odpověď i trasu a rovnost s novým sestavením na ARM. Selhání vykázat. Všechny pokusy na Lenovu podléhají stejným tepelným pojistkám. Nový obraz smí nastoupit až po porovnání původního archivu 28E.

Dvě události znamenají dva bity. Libovolné přepisy dvou bitů nepřidávají kapacitu. Schopnost skládat je je přesným, omezeným tvrzením o tomto jednom konečném systému. Konstrukce pevné části rytmu i vnější sestavování programu jsou naše.
