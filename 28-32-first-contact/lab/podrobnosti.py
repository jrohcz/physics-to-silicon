"""Turn immutable machine-readable assessments into Czech tables."""
from bench import *
from water import WEATHER,move_name
from questions32 import scenery
from statistics import mean

def num(x,prec=1):
    return format(x,',.'+str(prec)+'f').replace(',',' ').replace('.',',')
def percent(x):
    return num(x*100)+' %'
def integer(x):return num(x,0)
def delta(x):return num(x*100)+' procentního bodu'
def pattern(x):return chr(96)+''.join(str((x>>j)&1) for j in range(4))+chr(96)
def word(x):
    return chr(96)+format(x,'013b').replace('0','L').replace('1','D')+chr(96)
def table(header,records):
    items=list(records)
    ensure(all(len(row)==len(header) for row in items),'table size')
    def line(row):return '| '+' | '.join(map(str,row))+' |'
    return '\n'.join([line(header),line(['---']+['---:']*(len(header)-1))]+[line(row) for row in items])
def hms(s):
    t=round(s)
    return '%d h %02d min %02d s'%(t//3600,(t//60)%60,t%60)
def passed(r):
    return '**Předem zvolená kritéria vyšla.**' if r['passed'] else '**Předem zvolená kritéria jako celek nevyšla.**'
def read(folder):
    return get(RESULTS/folder/'series.json')
def paired(r):
    a,b=r['paired']
    return ('Poměr vítězství v jednotlivých blocích byl %d ku %d. Shodné výsledky v páru se do znaménkového '
            'testu nezapočítávají. Jednostranné p při předpokladu výměnnosti je %s.'%(a,b,num(r['p'],8)))
def arm_a(data,sea):
    r=data['result'];rows=data['records']
    def points(arm):
        return '%d ku %d'%(sum(t[arm]['chosen'] for t in rows),sum(t[arm]['contrary'] for t in rows))
    def score(c):return str(c['chosen'])+' / '+str(c['contrary'])
    return ['## 28A · co se změní, když obloha odpovídá',
            passed(r)+' Přesný celý zákon vyšel v %d z 16 živých soutěží a v %d z 16 přehrání. '
            'Na jednotlivých typech bouří to bylo %d z 64 a %d z 64.'%(*r['matched'],*r['inputs']),
            'Každá soutěž vybírala pohyb po 388 dnech. Pak se na stejném počasí střídal vítěz a jiný '
            'kámen s opačným účinkem. Poslední dva sloupce ukazují, kolikrát první a druhý pohyb '
            'získaly příznivou odpověď v 32 párech. Čísla oddělená lomítkem jsou dva počty úspěchů.',
            table(['Běh','Zákon','Živě','Pohyb','Přehrání','Živě · pár','Přehrání · pár'],
                  ([t['index'],pattern(t['law']),pattern(t['masks'][0]),move_name(sea,t['winners'][0]),
                    pattern(t['masks'][1]),score(t['live']),score(t['echo'])] for t in rows)),
            'Součet živě %s, při přehrání %s ze stejných 512 párů v každé větvi. Průměrná výhoda '
            'zvoleného pohybu činila %s a %s. '%(points('live'),points('echo'),delta(r['live']),delta(r['echo']))+
            paired(r)+' Přehrání muselo být vždy druhé, proto je statistika popisná. Opakoval se skutečný '
            'sled rytmů druhého jádra. Teplota při novém běhu vznikala fyzicky znovu.',
            '[Plán 28A](PLAN28.md) · [Data všech bloků](results/contact/series.json)']
def signal_analysis():
    report=get(RESULTS/'inquiry'/'signals.json')['result']
    a,b=report['experiment'],report['repeat']
    return ('**Dodatečná kontrola jedné odpovědi.** Po zkoušce jsme dovolili použít i úplný klíč všech '
            'správných odpovědí. Pro každou populaci zvlášť jsme vybrali nejlepší pevné pravidlo nad '
            'jedním znaménkem včetně volby prvního nebo druhého měření. Takto zvýhodněný odhad by na '
            'testovacích datech dal nejvýše %d z 1 024. Nad oběma znaménky byl nejlepší možný výsledek %d. '
            'Pobřeží se svým už předem vybraným čtením dosáhlo %d. Při vynuceném opakování by i nejlepší '
            'dodatečný výklad obou znamének dal %d. Jde o výpočet nad záznamy, který smí znát správné odpovědi '
            'a může se na ně přizpůsobit. Omezení platí pro tyto pevné funkce znamének, ne pro úplný průběh '
            'teploty či rozhodování s širším kontextem. '%(a['better_one'],a['both'],a['measured'],b['both'])+
            'Při zvoleném pokusu se přijatá znaménka lišila %dkrát z 512 při poslouchání a %dkrát z 512 '
            'při spánku. Při nuceném opakování to bylo %dkrát a %dkrát. [Rozpis kontroly](results/inquiry/signals.json)'%
            (a['shifted_active'],a['shifted_sleep'],b['shifted_active'],b['shifted_sleep']))
def arm_b(data,sea):
    r=data['result'];rows=data['records']
    def probe(t):return move_name(sea,t['founder'])+' / '+move_name(sea,t['question'])
    return ['## 28B · může si pobřeží samo vybrat pokus',
            passed(r)+' Na 1 024 dosud neviděných situacích s vybraným pokusem '
            'bylo %d správných odpovědí (%s). Při vynuceném opakování první akce bylo z dalších '
            '1 024 správně %d (%s). Rozdíl činil %s.'%(r['experiment'][0],percent(r['correct_rates'][0]),
            r['repeat'][0],percent(r['correct_rates'][1]),delta(r['correct_rates'][0]-r['correct_rates'][1])),
            'První dva dny dostala krajina stejné bouře. Když se druhé jádro rozhodlo poslouchat, '
            'odpovídalo podle volby krajiny. V opačném případě mělo obě odpovědi stejné. '
            'Po 504 učicích případech bylo dalších 64 s vybranou akcí a 64 s vynucenou. '
            'Počítá se předpověď skutečného třetího dne, správná odpověď došla až po ní.',
            table(['Běh','První a druhý pohyb','Čtení','Opačné ve všech 4','Správný výklad','Pokus / 64','Opakování / 64'],
                  ([t['index'],probe(t),move_name(sea,t['reader']),'ano' if t['complement'] else 'ne',
                    'ano' if t['exact_reader'] else 'ne',t['experiment'][0],t['repeat'][0]] for t in rows)),
            'Opačnou akci pro každé počasí složilo %d ze 16 populací. Správný výklad obou odezev při '
            'dané polaritě našlo %d ze 16. Obojí najednou %d ze 16. Nejmenší rezerva před začátkem '
            'poloviny dne pro vnější reakci byla %s ms. '%(r['all_questions'],r['all_readers'],r['both'],
            num(r['min_lead_us']/1000,3))+paired(r),
            'Když porovnáváme předpověď s tím, co o třetím dni skutečně naměřilo pobřeží, získáme '
            '%d a %d správných odpovědí. Tento údaj navíc zahrnuje chybu měření třetího dne.'%
            (r['experiment'][1],r['repeat'][1]),
            signal_analysis(),
            '[Plán 28B](PLAN28B.md) · [Data všech populací](results/inquiry/series.json)']
def observe_length():
    all_lengths=get(RESULTS/'seasons'/'prefixes.json')
    pilot=get(RESULTS/'seasons'/'qualification'/'assessment.json')
    sample=next(v for v in all_lengths['pilot']['records'] if v['mode']=='regular')
    return ('**Krátká zkouška hodin se spletla.** Při skutečné periodě %d trefila %d z prvních 20 '
            'místních pozorování. O stejné nejlepší skóre se ale dělilo %d různých předpovědí. Podle '
            'předem daného pořadí vybrala hodiny s periodou %d a v příštích dvaceti kolech uspěla jen %dkrát. '
            'Tuto technickou zkoušku jsme od začátku vedli mimo hlavní sérii.'%(
            pilot['period'],sample['score'],sample['futures'],sample['period'],sample['correct'])+
            '\n\n**Kolik historie potřebují hodiny?** Na stejných osmi dlouhých bězích jsme dodatečně '
            'zkrátili pozorování a po něm nechali hodiny až do kroku 240 běžet samotné. Vždy se hodnotí '
            'stejná budoucnost v krocích 240 až 479. Číslo v posledním sloupci říká, v kolika pravidelných '
            'bězích se všichni vítězové dosavadního výběru shodli na všech 240 budoucích bitech. '
            'Kratší varianty jsme přepočítali na Mini. Pouze poslední řádek byl při hlavním měření skutečně '
            'odehrán na Lenovu.\n\n'+
            table(['Pozorování','Pravidelně / 1 920','Promícháno / 1 920','Délka / 8','Jediná předpověď / 8'],
                  ([t['k'],t['regular'],t['shuffled'],t['periods'],t['agree']] for t in all_lengths['counts']))+
            '\n\n[Dodatečný plán](DODATEK28C.md) · [Data podle délky](results/seasons/prefixes.json)')
def new_readout(rows):
    def split(t):
        k=t['regular']
        agree=k['future_local']
        ahead=k['correct']
        local=k['future_detections']
        only=(ahead-local+t['n']-agree)//2
        return only,t['n']-agree-only
    both=[split(t) for t in rows]
    return ('**Předpověď a nové měření.** Na pravidelné části místní pozorovatel správně rozlišil '
            '%s z %s trénovacích kol. Kdybychom v druhé části znovu četli jen aktuální reakce, dostali '
            'bychom %s správných rozlišení. V %s kolech měly pravdu pouze dopředu uzavřené hodiny a v %s '
            'pouze nové měření. Cílem je soukromý rozvrh druhého jádra. Chybný odhad znamená chybu přenosu '
            'nebo výkladu, nikoli nutně chybu fyzického teploměru.'%(
                integer(sum(t['regular']['train_detections'] for t in rows)),integer(sum(t['n'] for t in rows)),
                integer(sum(t['regular']['future_detections'] for t in rows)),
                integer(sum(a for a,b in both)),integer(sum(b for a,b in both))))
def arm_c(data,sea):
    r=data['result'];rows=data['records']
    selection=get(RESULTS/'seasons'/'00'/'request.json')['notes']['from_inquiry']
    report=[move_name(sea,selection[k]) for k in ('foundation','question','reader')]
    def shift(a):return '—' if a is None else a
    return ['## 28C · hodiny ze dvou pobřeží',
            passed(r)+' Všech %s předpovědí pravidelné části obsahovalo %s správných odpovědí (%s). '
            'U časově promíchaných odpovědí se stejnými počty probuzení a spánků bylo správně %s z %s (%s).'%(
            integer(r['n']),integer(r['hits'][0]),percent(r['rates'][0]),integer(r['hits'][1]),
            integer(r['n']),percent(r['rates'][1])),
            'Použita byla populace %d z 28B. Dva pohyby %s a %s zkoušely okolí, %s četl reakce. '
            'Třetí den s výsledkem tentokrát nepřišel. Mezi 125 316 dvojicemi hodin rozhodla '
            'shoda s prvními 240 místními pozorováními. Výběr uzavřel všech 240 dalších předpovědí '
            'najednou, v nejzazším případě %s ms před začátkem okna první další odpovědi.'%
            (selection['index'],*report,num(r['earliest_margin']/1000,3)),
            table(['Běh','Den','Fáze','Nejdřív','Perioda vody','Posun','Pravidelně / 240','Promícháno / 240'],
                  ([t['index'],t['period'],t['phase'],'kontrola' if t['shuffled_first'] else 'rytmus',
                    t['regular']['duration'],shift(t['regular']['near_clock_phase']),
                    t['regular']['correct'],t['shuffled']['correct']] for t in rows)),
            'Délka vyšla %d z osmi, přesná fáze %d z osmi. Kladný posun udává náskok v počtu kol. '
            'Pomlčka znamená, že předpověď neodpovídá pouhému posunu téhož pravidelného dne. '
            'Jedno kolo má 2,4 s. Délky jsme předem vybrali z těch, které tato fyzika dokáže vyjádřit. '
            'Časování a výběr provádí aparatura, do výpočtu jednotlivých vodních hodin délka dne ani čas nevstupují.'%
            (r['periods'],r['phase_aligned']),
            new_readout(rows),
            observe_length(),
            '[Plán 28C](PLAN28C.md) · [Data všech dvojic](results/seasons/series.json)']
def arm_e(data):
    r=data['result'];rows=data['records']
    seal=get(RESULTS/'old-water'/'seal.json')
    before=get(RESULTS/'old-water'/'00'/'request.json')
    return ['## 28E · nejdřív paměť, až potom význam',
            passed(r)+' Po %s v RAM vyšlo všech 16 starých odpovědí správně v %d ze 16 živých soutěží. '
            'Nezávislá kontrola získala %d úplných zásahů. Jednotlivě bylo ze 256 správně %d (%s) a %d (%s).'%(
            hms(data['seconds_before_main']),*r['exact'],r['hits'][0],percent(r['rates'][0]),
            r['hits'][1],percent(r['rates'][1])),
            'První kopii vody jsme měli na Mini %s. První pokyn k hlavnímu výběru odešel %s. '
            'Jde o čas podle záznamu hostitele v UTC. Během čekání se archivy nevyvíjely. '
            'Byly ponechány v téže RAM. Před každou dvojicí soutěží a po poslední jsme porovnali celou původní '
            'paměť s první kopií. Vstup výběru tvořila číselně seřazená nabídka šestnácti různých cest '
            'z 32C bez popisu významů. Kód hodnocení viděl jen místní teplotní odezvu na nové situace.'%(
            seal['utc'],before['utc']),
            table(['Běh','Zákon','Nejdřív','Vybrané slovo živě','Význam','Živě / 16','Kontrola / 16'],
                  ([t['index'],pattern(t['law']),'živě' if t['first'] else 'kontrola',word(t['live']['word']),
                    pattern(t['live']['mask']),t['live']['hits'],t['sham']['hits']] for t in rows)),
            'Rozdíl je %s. '%delta(r['rates'][0]-r['rates'][1])+paired(r)+
            ' Po vynechání dvou konstantních zákonů vyšlo %d a %d z %d. Po smazání uložených vln '
            'odpověděly stejné programy správně %d a %d ze 256. S prázdnou vodou by i někdo, kdo zná zákon '
            'a podle něj vybere nejlepší stálou odpověď, mohl získat nejvýše 176 ze 256. Fáze téhož příběhu '
            'nejsou nezávislé opakování.'%(*r['nonconstant_hits'],r['nonconstant_n'],*r['blank_hits']),
            archive_chain(),
            '[Plán 28E](PLAN28E.md) · [Data všech bloků](results/old-water/series.json)']
def archive_chain():
    v=get(RESULTS/'old-water'/'chain.json')
    return ('Od prvního přečtení do závěrečného porovnání uplynulo %s. '
            'Původních 512 hladin pro hlavní výběr a 32 technických hladin dalo dohromady 13 056 bajtů. '
            'Souhlasily bajt po bajtu. V návazných záznamech vidíme %d běhů. '
            'Čítač spojení mezi jádry přešel z %d na %d po stejných skupinách sedmnácti předání '
            'včetně seřízení času. Pořadí vychází z místních záznamů, nezávislou časovou autoritu nemáme. '
            '[Posloupnost běhů](results/old-water/chain.json)'%(
               hms(v['same_after']),v['jobs'],v['from_counter'],v['to_counter']))
def arm_d():
    cases=[get(RESULTS/'lab-controls'/str(j)/'assessment.json') for j in (1,2,3)]
    from judge28d import score28d,encode_key
    reading=cases[1]['physical']
    answers=get(RESULTS/'lab-controls'/'2'/'answers.json')
    test=[score28d(2,reading,dict(answers,answers=encode_key(j))) for j in range(16)]
    def marks(c):
        return str(c['score']['hits'])+' / '+str(c['score']['total'])
    return ['## 28D · kontrola bez domluveného člověka',
            'Ve všech třech případech vznikly kontrolní losy na Mini. Nikdo nebyl pověřen řízením '
            'průvanu ani poslechem. Výsledky neměří schopnost člověka navázat kontakt.',
            table(['Běh','Shoda s náhodou','Doba v s','Rezerva DTS','Největší zpoždění v µs'],
                  ([name,marks(c),num(c['seconds']),c['min_margin'],c['max_late_us']] for name,c in zip(
                    ['Náhodná okna','Náhodný klíč','Náhodný obrázek'],cases))),
            'Při druhé kontrole se náhodně vylosoval klíč `%s`. Z prvních dvanácti místních '
            'měření vzešel pohyb %s s pravidlem `%s`. Všech osm předpovědí se trefilo, ačkoli '
            'nikdo nedostal pokyn řídit proud vzduchu. Z osmi posledních skutečných měření souhlasilo '
            'jen %d. Podmínka alespoň sedmi tedy nevyšla.'%(
                answers['answers'],reading['move'],reading['guessed_rule'],cases[1]['score']['sensor_hits']),
            'Každá ze čtyř dvojic bouří se v testu objeví dvakrát. Pro pevné pravidlo a nezávislý '
            'rovnoměrný los čtyřmístného klíče je tedy šance úplné shody 1 ze 16. Při dodatečném vyzkoušení '
            'všech klíčů nad stejným záznamem vyšla úplná shoda předpovědí u %d ze 16. '
            'Oba číselné požadavky by splnilo %d klíčů. [Kontrolní los](results/lab-controls/2/hidden.json) · '
            '[Záznam a čas uzavření předpovědí](results/lab-controls/2/assessment.json)'%(
                sum(t['hits']==8 for t in test),sum(t['threshold'] for t in test)),
            'Skutečná zkouška s člověkem zůstává otevřená. Průvodce nečte mikrofon ani přímo neměří '
            'otáčky ventilátoru. [Zkus to doma](PRUVODCE.md) · [Plán 28D](PLAN28D.md)']
def pilots():
    a,b,c,e,f=[get(RESULTS/name/'qualification'/'assessment.json')
                for name in ('contact','inquiry','seasons','old-water','language')]
    return ['## Technické zkoušky před hlavními běhy',
        'Předem jsme je vyčlenili kvůli časování a kontrole čidel. Zkrácené učení může dát zcela jiné '
        'výsledky. Ani jeden z těchto běhů nevstupuje do hlavního hodnocení.',
        table(['Zkouška','Co srovnáváme','První výsledek','Druhý výsledek','Z kolika'],
              [('28A','Živě a ze záznamu',*a['correct_inputs'],4),
               ('28B','Zvolená otázka a povinné opakování',b['experiment'][0],b['repeat'][0],8),
               ('28C','Pravidelně a promíchaně',c['regular']['correct'],c['shuffled']['correct'],c['n']),
               ('28E','Živě a při náhodné zpětné vazbě',e['live']['hits'],e['sham']['hits'],16),
               ('28F','Správně v D8 a přijato druhým jádrem',f['correct_water'],f['received'],f['n'])]),
        'U technického 28E se každé soutěže zúčastnila jen čtyři slova. U 28F má ukázková lekce osm '
        'bodovaných příkladů. Poslední řádek porovnává dva okamžiky téže odpovědi.']
def climate(parts):
    def entry(key,rows):
        def read(k):
            correct,ties,total=[sum(t[k][j] for t in rows) for j in range(3)]
            return integer(correct)+' / '+integer(total)+' ('+integer(ties)+')'
        j=sum(r['joules'] for r in rows);s=sum(r['seconds'] for r in rows)
        return [key,hms(s),read('from_shore'),read('from_sky'),min(r['min_margin'] for r in rows),
                max(r['max_delay_us'] for r in rows),num(j/3600,2),num(j/s,2)]
    return ['## Místní čidla a příkon v hlavních sériích',
            'V závorkách je počet nerozhodných případů. V přesnosti přenosu je počítáme mezi chyby. '
            'V živém rozhodování při nerozhodném výsledku platí stejná větev jako při pozdním rytmu. '
            'Zápis „z pobřeží“ hodnotí čidlo druhého jádra. V opačném směru hodnotíme čidlo pobřeží.',
            table(['Běh','Čas','Z pobřeží','K pobřeží','Min. rezerva','Max. zpoždění µs','Wh','W'],
                  (entry(k,v['records']) for k,v in parts)),
            'Čas zahrnuje dobu měření na Lenovu bez kopírování na Mini, bez čekání mezi bloky a bez '
            'kvalifikací. Energie vychází z RAPL celého pouzdra, spotřebu z elektrické zásuvky jsme '
            'neměřili. Minimální rezerva je nejmenší zaznamenaný koncový údaj jádra v 25ms bloku. '
            'Ochrana kontrolovala i mezilehlé údaje po 5 ms. Společný čas, pouzdro a paměťový prostor jsou '
            'součástí pokusu. Není zaručena fyzická izolace ani jediná cesta tepelného vlivu.']
def new_mind():
    r=get(RESULTS/'register'/'assessment.json')
    receipt=get(RESULTS/'register'/'receipt.json')
    q=get(RESULTS/'again'/'assessment.json')
    words=r['generators']
    trios=table(['Jak změní 0, 1, 2, 3','Prostředních 23 kroků'],
                (['`'+key+'`','`'+v+'`'] for key,v in words.items()))
    return ['## 32E · přepisování vody',
            'Ve 32D se potvrdilo %s čtení bez obnovy přes %s kroků. Z toho bylo %s čtení hned po předchozím. '
            'Záznam navštívil %d ze 44 možných stavů na začátku nebo na konci čtení. Pro důkaz jsme vedle toho '
            'ověřili všechny přechody všech 44 stavů.'%(integer(q['trials']),integer(q['ticks']),integer(q['immediate']),q['touched']),
            'Teď dvě taková čtení zopakujeme bez využití výsledku. Po přípravě popsané v [plánu 32E](PLAN32E.md) '
            'se paměť dostane mezi čtyři jiné dráhy. Stejná příprava vyšla ze všech 44 stavů. Čtyři výchozí '
            'minulosti jsme označili čísly 0, 1, 2, 3 podle pořadí BB, FB, BF, FF. Tím neříkáme, že se zpětně '
            'změnily události, které nastaly. Mění se obsah paměti.',
            'Každá operace trvá 100 kroků. Začíná `L..L..L.L` a 33 kroky čekání. Proměnlivá část má vždy '
            'devět teček, čtyři cesty doleva a tři dolů. V kroku 69 se odečte čelo na D8. Zbývá 31 kroků '
            'bez zásahu. Mezi dokončenými operacemi je dovolena libovolná pauza. Každé `L` či `D` obsahuje i návrat.',
            'Z %s pořadí bylo použitelných %s. Po seskupení podle čtyř odpovědí a čtyř následných stavů '
            'zbylo %s různých účinků. Uznaná pořadí končí na %s cyklech s celkem %s fázemi. Každou fázi jsme '
            'vyzkoušeli. Po společných úvodních 46 krocích vstoupí do téhož přesného stavu jako všechny další '
            'fáze se stejným významem.'%(integer(r['words']),integer(r['valid']),r['distinct'],r['used_cycles'],r['phases']),
            'Jediná stovka nabízí %d různých přepisů. Složením nejvýše čtyř dostaneme všech %d. Včetně totožnosti '
            's délkou nula vyšly tyto nejkratší délky.'%(r['single'],r['closure']),
            table(['Počet stovek','Počet přepisů'],enumerate(r['histogram'])),
            'Pokud na délce nezáleží, stejných 256 přepisů vytvoří i pouhé tři níže uvedené rytmy. '
            'Například `2103` promění nulu ve dvojku a dvojku v nulu. Jedničku a trojku ponechá. '
            'Všechny pohyby rytmu jsou stejné bez ohledu na obsah vody. Tečka znamená čekání o jeden krok.',
            trios,
            'Libovolná z 16 otázek může předcházet kterémukoli přepisu, aniž čtení změní význam. '
            'Každý program má pět stovek, jednu pro odpověď a čtyři pro přepis doplněný podle potřeby '
            'přepisy beze změny. Vyzkoušeli jsme všech %s programů ze všech čtyř minulostí. Ve druhé části jsme '
            'spustili %s dalších jednotlivých operací v kuse, na začátku jedinkrát připravená voda BB. '
            'Dohromady se zkontrolovalo %s odpovědí, %s celých koncových hladin a všech %d délek přídavných pauz. '
            'Počet neshod %d. Uvnitř prověřovaných operací a pauz proběhlo %s kroků vody.'%(
              integer(r['pairs']),integer(r['streak']),integer(r['operations']),integer(r['operations']),r['gaps'],r['errors'],integer(r['ticks'])),
            'Výběr a zkoušení na Lenovu trvaly podle jeho čítače %s s bez stažení výsledku. Mini navíc rozvinulo '
            'úplný prostor všech %s stavů dosažitelných z původních čtyř hladin po kroku 54 pomocí celých výletů '
            'a čekání, včetně nevyhovujících tras. Při ponechání bez zásahu se v tomto prostoru nachází %d cyklů. '
            'Obraz Lenova a nezávislý výpočet na Mini se shodly u všech 400 400 pořadí. Přípravu, výběr rytmů '
            'i sestavení delšího programu z kratších jsme vytvořili my.'%(
                num(receipt['ns']/1e9,3),integer(r['space']),r['cycles']),
            '[Přesné rytmy a počty](results/register/assessment.json) · [Úplný přepočet po buňkách](register_space.py)']
def arm_f(data):
    r=data['result'];rows=data['records']
    exported=get(RESULTS/'language'/'transfer.json')
    def key(law,q):
        old=(law&1)^q
        meaning=('předchozí' if old else 'předposlední')
        return ('obrať ' if law&(2<<q) else 'zopakuj ')+meaning
    return ['## 28F · otázka, která sama vstoupí do paměti',
            passed(r)+' Návštěvník vysílá otázky, které se ptají na dvě předchozí otázky. V každém z osmi běhů '
            'zvolí jinou kombinaci. Jeho pravidlo určovalo úspěch a ukázky. Správný rytmus na něm vyznačen nebyl.',
            'Při učení jsme nechali soupeřit %s dvojic ze %s rytmů se známými následky. Využili jsme celé '
            'přechodové tabulky z 32E. Hodnotila se shoda s místně zachycenou učitelovou odpovědí. Po dvou '
            'úvodních podnětech a 64 příkladech zvítězila první dvojice s nejvyšším skóre. Před první zkušební '
            'otázkou se všech 66 odečtů přehrálo vybranými pohyby na jediné hladině. Nejmenší časová rezerva '
            'do prvního nového kola byla %s ms.'%(integer(rows[0]['pairs']),integer(rows[0]['rhythms']),
                num(min(t['freeze_lead'] for t in rows)/1000,3)),
            'Při zkoušce už rozhodoval místní teploměr, jeden ze dvou pevných rytmů a průběžně se měnící voda. '
            'První sloupec označuje složku. Dva další ukazují, co požadoval návštěvník pro nulu a jedničku. '
            'Shody jsou počty dvojic, které získaly stejné nejvyšší skóre. Sloupec „vše“ počítá správné odezvy '
            'z 32 ideálních případů. Ostatní výsledky jsou ze 96 nových fyzických kol v každém běhu.',
            table(['Běh','0','1','Shody','Vše','D8','Přijato','Obnova','Jeden bit'],
                  (['%02d'%t['index'],key(t['law'],0),key(t['law'],1),t['ties'],t['all_inputs'],
                    t['correct_water'],t['received'],t['erased'],t['onebit']] for t in rows)),
            'Správně v D8 %d z %d. Na druhém jádře skutečně zachyceno %d z %d (%s). Pouze vůči vlastnímu '
            'přijatému vstupu odpovídala voda přesně v %d případech. Při obnovení výchozí vody před každou '
            'odpovědí by jich bylo vůči skutečnému zadání %d. Při výběru nejlepšího pevného jednobitového '
            'řešení až po zkoušce %d. Tyto dvě kontroly se počítají ze zaznamenaných vstupů a srovnávají se '
            's D8 před zpětným přenosem. Přesně naučených pravidel pro všech osm možných trojic ze všech '
            'čtyř počátků bylo %d z osmi.'%(r['correct_water'],r['n'],r['received'],r['n'],percent(r['received']/r['n']),
              r['on_received'],r['erased'],r['onebit'],r['exact']),
            'První dva vstupy vždy určují výchozí příběh. Třetí je otázka. Při dalším kole se původní třetí '
            'vstup stane druhým. Dvojice rytmů si tím udržuje kontext. Paměť dvou bitů se týká rozlišovaných '
            'historií. Samotné pole, ovladače, vnější aparatura a záznamy samozřejmě zaberou víc.',
            table(['Běh','Přenesené bajty','Trénink z 64','Rytmus pro 0','Rytmus pro 1'],
                  (['%02d'%t['index'],'`'+t['hex']+'`',t['score'],'`'+t['words'][0]+'`','`'+t['words'][1]+'`'] for t in rows)),
            'Každé pořadí má 16 znaků. Tečka má kód 00, L má 01 a D má 10. Čteme vždy od nejvyšších bitů. '
            'Po přenosu osmi bajtů z každého běhu dostal nový přehrávač na Mini stejné znaménko každého '
            'vstupu. Shodlo se %s celých hladin včetně přehrání učení a %s zkušebních odpovědí. Znamená to '
            'věrné zopakování všech chyb i úspěchů přehrávače. Osm bajtů předpokládá sdílenou krajinu, její '
            'pravidla a časový rámec. Neobsahuje skutečný příběh předchozích vstupů.'%(
                integer(exported['inputs']),integer(exported['answers'])),
            '[Plán 28F](PLAN28F.md) · [Všechna měření](results/language/series.json) · '
            '[Přehrání osmi bajtů](results/language/transfer.json) · [Rozhovor doma](PRUVODCE.md)']

def report():
    from rain_report import rain_report
    from echo_report import echo_report
    from speech_report import speech_report,deviations
    sea,_=scenery()
    a,b,c,e=(read(k) for k in ('contact','inquiry','seasons','old-water'))
    f=read('language')
    parts=[('28A',a),('28B',b),('28C',c),('28E',e),('28F',f)]
    chunks=['# Co naměřilo Lenovo',
            'V pokusech s kamenem čteme čtyřmístné vzory v pořadí **BB, FB, BF, FF**. Pokud neuvádíme jinak, jednička znamená příchod čela vlny '
            'do D8 při odečtu. Vztah k okolnímu světu určují v jednotlivých pokusech odlišná pravidla. '
            'Čísla běhů začínají nulou. Technické zkoušky před každou sérií jsou uloženy zvlášť.']
    chunks+=rain_report(num,integer,table)+new_mind()+arm_a(a,sea)+arm_b(b,sea)+arm_c(c,sea)+arm_e(e)+arm_d()+arm_f(f)+deviations(get(RESULTS/'language'/'diagnosis.json'),table)+speech_report(integer,table)+echo_report(integer,table)+pilots()+climate(parts)
    return '\n\n'.join(chunks)+'\n'
if __name__=='__main__':
    text=report()
    if '--save' in sys.argv:write_new(ROOT/'PODROBNOSTI.md',text.encode())
    else:print(text)
