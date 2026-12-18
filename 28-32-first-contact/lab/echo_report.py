"""Reporting for the two extensions after 28F / 32H."""
from bench import RESULTS,get
def echo_report(integer,table):
    path=RESULTS/'rain'/'echo'
    search=get(path/'search.json')
    replay=get(path/'replay'/'assessment.json')
    transfer=get(path/'transfer'/'assessment.json')
    returned=get(path/'return.json')
    amounts=search['counts']
    kinds=search['by_kind']
    news=table(['Od kdy musí souhlasit','Případů','Různých nastavení','Přímo čelem','V D8 při libovolné polaritě'],
        ([desc]+[kinds[tag][k] for k in ('total','phases','direct','d8')]
         for tag,desc in [('cold','Od první otázky'),('cold_after_two','Od třetí otázky'),
                          ('prepared','Po předchozím počasí s jinou hladinou')]))
    demos=table(['Zadání','Otázky','Odpovědi','Dní'],
        (['`'+r['key']+'`','`'+r['seq']+'`','`'+r['out']+'`',r['days']] for r in replay['examples'][:5]))
    rr=transfer['result'];proof=transfer['proof']
    future=table(['Dvojice','Hranic','Příprava']+['`'+k+'`' for k in rr['questions']],
        (['`'+r['code']+'`',r['times'],r['prep']]+['`'+s+'`' for s in r['answers']] for r in rr['replies']))
    return ['## Dodatečné hledání po 32H · kam se vejde chyba',
        'Původní převod 32H nepřijal dvojici z prvního běhu. Tady jsme proto povolili odečet na jednom '
        'libovolném místě na konci slova. Význam jedničky je pro obě otázky stejný. Hledali jsme '
        'všechna nastavení i všechna slova při pevné geometrii. Bylo %s uspořádaných dvojic různých '
        'účinků a %s kombinací dvojice s dosažitelnou počáteční hladinou. Požadovanou paměť '
        'umožnilo %s dvojic přinejmenším z jedné hladiny. Počítáme účinky v rámci jednotlivých '
        'nastavení. Nejde o tolik různých způsobů pozorování.'%(
            integer(amounts['pairs']),integer(amounts['placements']),integer(amounts['valid'])),
        news,
        'Řádky nelze sčítat. Případem se rozumí nastavení, dvojice účinků a výchozí hladina. '
        'Jedna dvojice může mít víc vyhovujících míst i mnoho slov se stejným účinkem. '
        'Zkrácené kontroly na a6f5 našly obě původní úspěšné konvence pro D8. '
        'Zvolená dvojice pro 8d54 má nejmenší součet délek od první otázky v klidné vodě. '
        'Nula je BFBBF, jednička FB. Odpovědí je jednička při nepřítomnosti čela ve F3.',
        demos,
        'Při společném výpočtu obou světů jsme našli %d dosažitelných dvojic hladin a ověřili všech '
        '%d přechodů. V původní místně přijaté řadě se shodlo %s odpovědí pro zvolené pohyby '
        'včetně počáteční přípravy. V testu se obnovilo %d zaznamenaných výstupů, včetně chyb '
        'u otázek %s. Souvislý výpočet na Mini zahrnoval %d dní. Na čipu jich bylo ve složeném '
        'rozhovoru stejně po odečtení překryvů a doplnění na celý bajt. Lenovo přijalo %d částí '
        'rozhovoru. S průchodem jednotlivých přechodů a ukázkami to bylo celkem %d zadání '
        'a %s úplných denních stavů.'%(len(replay['proof']['paths']),len(replay['proof']['edges']),
                integer(replay['local']),replay['measured'],', '.join(map(str,replay['errors'])),
                replay['days'],replay['blocks'],replay['queries'],integer(replay['fields'])),
        '[Dodatek](DODATEK32H.md) · [Všechny možnosti čtení](results/rain/echo/search.json) · '
        '[Přehrání v dešti](results/rain/echo/replay/assessment.json)',
        '## Přerušit rozhovor a přenést dvě možné odpovědi',
        'Při přípravě dvou bitů se zkoušejí dvě otázky na oddělených kopiích téhož stavu. '
        'Už máme programy pro obě prostředí. Na %d hranicích jsme pozorovali %d různých původních '
        'hladin, ze kterých získáme čtyři dvojice odpovědí. Šest vylosovaných posledních otázek '
        'bylo společných všem pokusům. V tabulce uvádíme celé jedenáctiznakové řady včetně '
        'první rozhodovací otázky a čtyř jedniček.'%(transfer['seal']['cuts'],transfer['seal']['distinct']),
        future,
        'Lenovo dostalo %d požadavků, přičemž se střídalo %d různých zadání. Všech %s dalších odpovědí souhlasilo '
        's pokračováním původní hladiny na Mini. Vstupy bez hlaviček zabraly %s B a odečty všech %s '
        'denních hladin %s B. Na konci obou řad všechny větve skončily se stejnou dvojicí 11. '
        'V závěru každé řady přišly dvě nuly.'%(rr['queries'],rr['different'],integer(rr['comparisons']),
           integer(rr['sent']),integer(rr['fields']),integer(rr['returned'])),
        'Pro obecné pokračování je rozhodující %d přechodů mezi dvojicemi kompatibilních stavů. '
        'Pro přenos na stejném místě ve F3 při 8d54 jsme ověřili i hranici převodu dvou bitů do deště. '
        'Po průchodu %d situacemi nelze v libovolně dlouhé pevné předloze najít dvě proměnné pozice, '
        'které by stačily. Tři dny měnitelného počasí stačí. Pro návrat opačným směrem jsme '
        'vyzkoušeli všech %d použitelných hladin deště. U všech osmi dvojic rytmů jsme navíc dovolili '
        'na Mini mezi otázkami libovolné přestávky. Ověřili jsme %d stavů při samostatném počítání '
        'každé dvojice rytmů. Převod do 8d54 platí pro první rozhovor.'%(
           len(transfer['edges']),proof['two_slots'],returned['fields'],returned['total']),
        '[Jak přenos vyzkoušet](PRENOS.md) · [Plán](PLAN-PRENOS.md) · [Uzavřené dvojice](results/rain/echo/sealed.json) · '
        '[Výsledky](results/rain/echo/transfer/assessment.json) · [Zpět ke kameni](results/rain/echo/return.json)']
