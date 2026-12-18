# Kolik pozorování stačí

Krátká technická zkouška měla 20 pozorování a 20 předpovědí. Rytmus vyšel chybně. Tento dodatek vzniká po ní během sběru prvního dlouhého bloku, před získáním jeho výsledku. Hlavní kritéria v [28C](PLAN28C.md) se nemění.

Na Mini zpětně vyzkoušíme předpovědi stejného úseku po prvních 20, 40, 60, 120 a 240 odečtech. Po uzavření výběru se příslušné hodiny nechají samovolně vyvíjet až do kroku 240. Hodnotí se vždy stejných 240 budoucích poloh od 240 do 479. Kontrola pro pravidelný a promíchaný režim je táž. Záznam ukáže přesnost, rozpoznání délky v pravidelném případě a to, zda **všechny** hodiny s nejlepším dosavadním skóre předpovídají do posledního pozorovaného kroku úplně stejnou budoucnost. Při shodě v počtu dosavadních hlasů nadále platí původní volba prvního v pořadí.

Předpověď s 240 vstupy musí souhlasit se skutečným záznamem Lenova včetně totožnosti vítězné dvojice, všech budoucích bitů a skóre. Kratší varianty počítáme z týchž dat jen na Mini. Nejde o nové nezávislé pokusy ani o hledání nejvhodnějšího okamžiku pro zastavení měření.

U krátké zkoušky samostatně spočítáme, kolik různých dvacetimístných předpovědí se dělilo o nejvyšší skóre při pohledu na prvních dvacet kol. Za srovnatelnou s hlavním testem ji nevydáváme.
