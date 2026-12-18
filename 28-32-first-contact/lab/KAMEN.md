# Jeden kámen, dvě dávné bouře

Kdybys měl před sebou starý počítač a chtěl zkusit jedinou věc, otevři na Mini **KAMEN.command**. Tenhle pokus běží na samotném Lenovu s obrazem `river` nebo `soutok` a se slovníkem 32C. K síti se připojí až po tvém souhlasu. Není potřeba ani stojací ventilátor, ani druhý člověk.

Počítač si vybere dvě bouře. Které, to před tebou zatím zatají. Na ploše osmi krát osmi políček se rozběhnou vlny. Jeden kámen udělá dva výlety a vrátí se domů. Voda se ustálí v opakujícím se pohybu, v němž každý kousek hladiny sám o sobě vypadá stejně. Necháme ji běžet ještě přes milion kroků včetně náhodného posunu. Pak se vývoj zastaví a Lenovo potvrdí, že je připravené. Do této chvíle jsi nezvolil, na co se chceš zeptat.

Teď si polož otázku. Třeba **„Přišla nejdřív bouře z B a pak z F?“** Na Lenovu se smí zeptat jediný kámen, který sedí na D4. Na každé písmeno udělá dva kroky. `L` znamená doleva na C4 a zpět. `D` znamená dolů na D5 a zpět. Po třináctém návratu počkáme ještě pět kroků. Jestli právě dorazilo čelo vlny do D8, odpověď zní ano.

Pro tuto otázku vyhovuje ze všech 8 192 třináctipísmenných možností **jediné slovo**.

`LLDLLLLLDDLLL`

Po odpovědi se otevře kontrolní záznam. Mini přehraje vývoj po jednotlivých políčkách, včetně všech 32 stavů při čtení. Pokud se rozhodneš otázku opakovat, začne nový pokus s novou minulostí. Kámen se vrací, voda se změnila.

## Co znamenají ostatní slova

Dvojici bouří píšeme v časovém pořadí. Čtveřice odpovědí je vždy pro BB, FB, BF, FF. Třetí sloupec vybírá první vyhovující slovo při pořadí L před D. Poslední sloupec udává počet všech použitelných slov pro tutéž otázku s týmž časem čtení.

| Otázka | Odpovědi | Jedno slovo | Počet |
|---|---|---|---:|
| Nikdy | 0000 | `LLLLLLLLLLLDD` | 2 497 |
| Obě na B | 1000 | `LLLLLLLLLDLLD` | 63 |
| F, pak B | 0100 | `LLLLLDLLDDDLL` | 139 |
| Druhá na B | 1100 | `LLDLLDDLLLLDL` | 4 |
| B, pak F | 0010 | `LLDLLLLLDDLLL` | 1 |
| První na B | 1010 | `LLDLLLLLLLDDD` | 6 |
| Různá místa | 0110 | `LLDLDLDDLLLLL` | 5 |
| Aspoň jednou B | 1110 | `LDLLLLLLDLDDD` | 2 |
| Obě na F | 0001 | `LLDLLLLLDLLLL` | 6 |
| Stejné místo | 1001 | `LDLDLDDLLLLLL` | 2 |
| První na F | 0101 | `LLDLLLLLLDDDL` | 4 |
| První na F nebo druhá na B | 1101 | `LLDLLLLLDLDDL` | 6 |
| Druhá na F | 0011 | `LLLLLLLLLLDLL` | 33 |
| První na B nebo druhá na F | 1011 | `LLLLLLLDDDLLD` | 160 |
| Aspoň jednou F | 0111 | `LLLLLLLLDLLDL` | 30 |
| Vždy | 1111 | `LLLLLLLDDLDDL` | 663 |

Zbývajících 4 571 slov záleží přinejmenším u jedné historie na počáteční fázi. U libovolné otázky si proto v průvodci můžeš vybrat i vlastní slovo. Jeho odpověď se změří. Kde závisí na fázi, objeví se otazník.

## Co jsme prohledali

Otázku jsme zkoušeli z hlediska pozorovatele, který neví, jak dlouho se minulost už přelévá. Musí stačit vždy stejná adresa D8, stejná délka slova a stejná chvíle od posledního návratu. Na prvním úspěšném pobřeží z 32 existuje 49 možností, jak jednomu kameni vybrat dvě legální sousední cesty. Vyzkoušeli jsme všechna slova délek 1 až 13, každé ze 16 počátečních polí a čtení po 0 až 19 dalších krocích. Získali jsme 256 869 760 jednobitových pozorování.

Při dvanácti písmenech vyšlo nejvýše patnáct různých odpovědí nezávislých na fázi. Všech šestnáct má v této množině právě jedna kombinace. Kámen D4, cesty na C4 a D5, třináct výletů, čekání pět kroků. Čas a typ manipulace jsou výsledky průzkumu. Mimo vymezenou množinu o minimální délce nic netvrdíme.

Pro jeden zvolený význam se může hodit mnoho slov. To je důležité pro další měření. Když venkovní podmínky zvýhodní jedno chování, mohou mezi sebou soutěžit **pohyby**, aniž je potřeba uložit význam otázky do každého z nich.

## Cena za odpověď

Každým z šestnácti vybraných slov jsme zasáhli všechny čtyři počátky ve všech čtyřech fázích. V 10 z 256 případů se hladina časem vrátila na původní dráhu. Ani jedno z vybraných slov nevrátilo původní dráhu u všech vstupů. U sedmi slov byly i po novém ustálení čtyři původní příběhy ještě vzájemně rozlišitelné podle celé dráhy. Samo o sobě to nezaručuje, že další stejná otázka bude fungovat.

Průzkum a předem popsaná pravidla následné kontroly jsou v [PLAN32C.md](PLAN32C.md). [Tabulky výsledků](results/late/exploration.json) obsahují i všechny ostatní dvojice cest. O tom, co se uchovalo před otázkou, pojednává [Kde zůstalo včera](PAMET.md).
