"""Czech presentation of measured data. Kept apart from the evaluators."""
from bench import *
def sections(f,g,seconds,number,integer,table):
    hist=f['histogram']
    outcomes=['Nikdy','Oba na F','F pak B','Včera F','B pak F','Dnes F','Různá místa','Alespoň jednou B',
              'Oba na B','Stejná místa','Dnes B','Kromě B pak F','Včera B','Kromě F pak B','Alespoň jednou F','Vždy']
    basic=table(['BB BF FB FF','Význam','První nastavení','Počet nastavení'],
                (['`'+format(i,'04b')+'`',outcomes[i],'`'+f['representatives'][i]+'`',integer(hist[0][i])]
                 for i in range(16)))
    sizes=['4','3','2','1','0','4 bez druhé výpusti']
    variant=table(['Aktivní kruhy','Nastavení','Reakcí z 16','Nestačí dva dny','Max. stavů'],
                  ([sizes[i],integer(sum(h)),f['meanings'][i],integer(h[16]),f['peaks'][i]] for i,h in enumerate(hist)))
    depth=table(['Stačí posledních dní','Nastavení','Příklad'],
                ([k if k!='unbounded' else 'Žádný pevný počet',integer(f['memory'][k]),'`'+f['examples'][k]+'`']
                 for k in sorted(f['memory'])))
    words=g['proof']['arcs']
    changes=table(['Pět dešťů','Z nuly','Z jedničky'],
            (['`'+words[j]['word']+'`',words[j]['after'],words[j+4]['after']] for j in range(4)))
    events=table(['BB','BF','FB','FF'],[list(map(integer,f['events']))])
    return [
        '## 32F · program ve čtyřech vlnách',
        'Tady používáme časové pořadí **BB, BF, FB, FF**. První znak značí včerejší déšť, druhý ten '
        'dnešní. Počet nastavení je výsledkem úplného prohledání jedné zvolené geometrie. '
        'Kameny stojí. Voda se po prvním dešti neobnovuje. Každý výsledek má platit v každém '
        'dalším dni nezávisle na tom, co se stalo před sledovanou dvojicí.',
        'Na Lenovu zůstalo z 65 536 nastavení %s takových, která tuto podmínku splnila. '
        'Všech šestnáct významů je dosažitelných. Nejvzácnější umí ukázat včerejší déšť na F '
        'bez ohledu na dnešek. Většina nastavení naopak na konci dne neukáže nikdy žádné čelo v D8.'%integer(f['valid']),
        basic,
        'Každý kruh dostal navíc sedmnáctou možnost, kdy na něm zpočátku není vlna. Řádky se třemi, '
        'dvěma a jedním aktivním kruhem zahrnují všechna možná umístění těchto kruhů. V posledním řádku '
        'jsme z obou přítoků odstranili druhou výpusť. Celkem je v záznamu %s vyhodnocení. '
        'Počítáme různé dvojice celé hladiny a značky poslední bouře na začátku dne od druhého dne dál.'%integer(f['count']),
        variant,
        'Prvního zástupce každé reakce a dvojici `60bd` a `50bd` jsme potom spustili na fyzickém čipu '
        'vždy přes 1 024 dní. Přítoky obsahovaly celé počasí před prvním krokem. Žádné dopisování '
        'dalších událostí. Ve všech scénách bylo stejné počasí s tímto počtem sousedních dvojic.',
        events,
        'Všech %s hodnocených odpovědí souhlasilo. První den se do skóre nepočítá. Mini nezávisle '
        'zkontrolovalo výpusti, pozice čel v kruzích a všech %s úplných hladin po jednotlivých krocích.'%(
            integer(f['checked']),integer(f['fields'])),
        '### Když dva dny nestačí',
        'U zbývajících %s případů jsme po prvním průzkumu položili dodatečnou otázku. Kolik dešťů '
        'musí pozorovatel znát, aby mohl přesně předpovědět stav D8 při posledním odečtu? Pro každý '
        'program jsme na Mini počítali dvojice všech dosažitelných počátků se stejnou koncovkou počasí.'%integer(hist[0][16]),
        depth,
        'U %s programů nepostačí žádná pevně dlouhá koncovka. Pro %s z nich jsme našli i dvě stejně '
        'dlouhé historie, které se liší jediným, úplně prvním deštěm. Liší se odpovědí i po libovolném '
        'počtu opakování konkrétního společného úseku a případném pevném zakončení. Jiný déšť může rozdíl smazat.'%(
            integer(f['memory']['unbounded']),integer(f['witnesses'])),
        '[Všechny dvojice k vyzkoušení](results/rain/witnesses.tsv) · [Dodatečný plán](DODATEK32F.md) · '
        '[Plán 32F](PLAN32F.md) · [Souhrn a počáteční déšť](results/rain/f/assessment.json)',
        '## 32G · paměť bez pohybu kamene',
        'Při nastavení `0039` začneme jednou dešti BB a podruhé FB. Dál v obou případech opakujeme FB. '
        'Po každé dvojici opět dostáváme tytéž dvě odlišné hladiny. Dvě celé scény daly %s odečtů včetně prvního. '
        'Při prvním dešti B vyšlo na konci každé dvojice 1. Při prvním dešti F vždy 0. Záznamy obsahují '
        'přesně 511 návratů na každé straně. Důkaz pro více opakování stojí na návratu celého stavu zátoky.'%integer(g['twin_readings']),
        'V nastavení `00b5` jsme dostali při pěti deštích následující přepisy. '
        'V každém z osmi případů se obnovila celá odpovídající cílová hladina včetně dozvuků.',
        changes,
        'Každý ze čtyř dalších běhů měl čtyři přípravné dny a 204 pětic. Dohromady jsme ověřili '
        '%s přepisů. Dva běhy zajišťují pokrytí všech %d přechodů. Ve dvou dalších určoval každý vstupní '
        'bit zachování, nebo obrácení. Voda v D8 proto ukazovala průběžnou paritu včetně úvodní hodnoty. '
        'Souhlasilo %s takových odečtů. U všech šesti scén z 32G se shodlo všech %s celých hladin.'%(
             integer(g['actions']),g['transitions'],integer(g['parity']),integer(g['fields'])),
        'Podle čítače Lenova trval výpočet před stahováním %s s pro 32F a %s s pro 32G. '
        'Překlad na ARM vyrobil při stejných počátečních hodnotách shodné surové záznamy. '
        'Začátky jejich SHA-256 jsou `%s` a `%s`.'%(
            number(seconds[0],3),number(seconds[1],3),f['sha'][:16],g['sha'][:16]),
        '[Zkus déšť doma](DEST.md) · [Plán 32G](PLAN32G.md) · [Výsledky všech šesti scén](results/rain/g/assessment.json)']

def rain_report(number,integer,table):
    p=RESULTS/'rain'
    labels=('f','g')
    chunks=sections(*(get(p/k/'assessment.json') for k in labels),
                    [get(p/k/'ready.json')['ns']/1e9 for k in labels],number,integer,table)
    out=get(p/'pocket'/'assessment.json')
    examples=table(['Zadání','Osm dní','D8 od druhého dne'],
        (['`'+key+'`',x,'`'+y+'`'] for key,x,y in out['examples']))
    return chunks+[
       '### Vlastní program po startu Lenova',
       'Kterékoli dva bajty mohou určit počáteční polohy vln na kruzích. '
       'Další jeden až šest bajtů obsahuje počasí. První osmice příkladů byla vybraná předem. '
       'Dalších %s zadání vylosoval Mini až po spuštění obrazu na Lenovu.'%out['fresh'],
       examples,
       'Všech %s zadání vedlo k přesné shodě Lenova s přehráním na ARM i s vývojem jednotlivých '
       'míst v Pythonu. Ověřeno bylo %s úplných hladin včetně prvního dne. Součet samotných zadání '
       'činil %s B a úplných denních stavů %s B. Protokol, síťové hlavičky, sdílený přehrávač i jeho '
       'mapa jsou další náklady. Každý dotaz žádá o nový samostatný výpočet.'%(
          out['queries'],integer(out['fields']),integer(out['sent']),integer(out['returned'])),
       '[Vstupy a záznamy](results/rain/pocket/) · [Ověření na Mini](kapka.py) · [Vyzkoušet doma](PRUVODCE.md)']
