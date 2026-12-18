"""Make the 32H section from the recorded data."""
from bench import RESULTS,get

def deviations(d,table):
    def changes(v):return ', '.join(str(x['j']) for x in v) or '—'
    def score(v):
        return str(v['score'])+' / '+str(v['exact'])
    titles=['Běh','Změněná otázka','Změněný vzor','Původní','Vyslané otázky','Vyslané vzory','Obojí','Stačí znaků']
    rows=[]
    for r in d['records']:
        v=r['variants']
        rows.append(['%02d'%r['index'],changes(r['question_changes']),changes(r['lesson_changes']),
                     *[score(v[k]) for k in ('observed','questions','lesson','both')],
                     r['graph']['events'] if r['graph']['events']>=0 else 'žádný pevný počet'])
    return ['## 28F · co může změnit jedna špatně přijatá otázka',
        '**Dodatečný rozbor po přečtení prvního rozhovoru.** V prvním běhu se posloupnost '
        '`1011` na místním vstupu změnila na `1111`. Byl to jediný chybně zachycený bit '
        'výukových otázek. Na těchto odečtech získal nejúspěšnější rytmus 62 bodů oproti 61 '
        'pro přesné pravidlo. Po opravě této jediné otázky a novém výběru na Mini získal '
        'přednost rytmus s přesnými odpověďmi. Původní výsledek si ponecháváme.',
        'V tabulce uvádíme pro čtyři varianty dvojici čísel. První je skóre vítěze na 64 učicích '
        'příkladech. Druhé říká, kolik z 32 zkoušek s dokonalým vstupem následně zvládne. '
        'Pozice jsou číslované od nuly včetně prvních dvou přípravných otázek. Upravovali jsme '
        'pouze neshodné bity v uložených výukových údajích. Zkoušky na Lenovu se neopakovaly. '
        'Poslední sloupec se vztahuje jen k původním osmi bajtům. Udává, kolik posledních otázek '
        'včetně dnešní vždy stačí k předpovědi výstupu ze základního počátku.',
        table(titles,rows),
        'U prvního programu mohou za různými začátky následovat libovolně dlouhé stejné řady jedniček. '
        'Hladiny si přitom vyměňují dvě různé podoby. Program se vůči žádoucímu pravidlu nad '
        'místními otázkami splete na každé sudé jedničce od čtvrté v řadě. Ve zkoušce se to stalo '
        'čtyřikrát. U všech čtyř případů jsme v původním měření ověřili návrat celé hladiny po dvou otázkách.',
        'Ve všech rozhovorech dohromady se požadovaná odpověď po nahrazení vyslaných otázek '
        'místními odečty změnila %dkrát. Odpověď vody se od správné odpovědi na místní otázky lišila '
        '%dkrát. Zpětný přenos nedoručil skutečnou odpověď vody %dkrát včetně remíz. Nesoulady se '
        'mohou překrývat nebo vyrušit. Konečný počet nesprávných nebo nerozhodných odpovědí vůči '
        'původnímu zadání byl %d.'%(*d['comparisons'],d['net']),
        '[Jak chybu vyzkoušet](JEDNICKA.md) · [Dodatek](DODATEK28F.md) · '
        '[Jednotlivé odečty a přechody](results/language/diagnosis.json)']

def speech_report(integer,table):
    p=RESULTS/'rain'/'speech'
    atlas=get(p/'alphabet.json')
    full=get(p/'alphabet-c.json')
    data=get(p/'assessment.json')
    rows=table(['Zadání','Otázky','Čelo v D8 po dnech','Odpovědi na konci'],
        (['`'+e['key']+'`',e['bits'],'`'+' '.join(e['words'])+'`',e['final']] for e in data['examples']))
    proofs=data['proof']
    cases=table(['Běh','Odvozený jazyk','Krátký vstup','Den čtení dlouhé','Jednička','Dní','Spojení','Test'],
        (['%02d'%r['index'],r['language'],r['option'][0],r['option'][1],
          ['čelo','bez čela'][r['option'][2]],r['days'],r['joins'],r['held_out']] for r in data['transfers']))
    return [
        '## 32H · otázka, která sama vstoupí do paměti',
        'Na témže pevném pobřeží pracujeme s programem `a6f5`. Při otázce B na konci jednoho dne '
        'v D8 čteme, jestli byla předposlední otázka dlouhá. Při BFF uvidíme postupně obě předchozí '
        'otázky od starší po novější a naposled obrácenou novější. Všechno počasí se položí na '
        'přítoky před prvním krokem. Tohle jsou skutečné odpovědi čipu, mezery vyznačují konce otázek.',
        rows,
        'Včetně počátku jsme našli %d dosažitelných stavů na hranici slov. Všech %d přechodů se '
        'vrací do této množiny, a tak odpovědi platí pro libovolně dlouhou konečnou řadu otázek. '
        'Tři poslední otázky určují dokonce celou hladinu, dvě otázky určují jen její budoucí '
        'odpovědi v tomto rozhovoru.'%(len(proofs['fields']),len(proofs['edges'])),
        '### Kde se taková slova vůbec dají najít',
        'Při pevné volbě odečtu v D8 vždy na konci neprázdného slova jsme na Mini prohledali '
        'všech %s nastavení. Slova mohla být libovolně dlouhá. U prvního výpočtu jsme sloučili '
        'shodné pozorovatelné budoucnosti a zbylo %s dvojic účinků k vyzkoušení. Druhá cesta '
        'použila úplné hladiny a vyzkoušela %s uspořádaných dvojic různých účinků. U obou výpočtů '
        'vyšlo stejných pět nastavení %s.'%(
            integer(atlas['full']),integer(atlas['tested']),integer(full['pairs']),
            ', '.join('`'+k+'`' for k in atlas['phases'])),
        'V přísné zkoušce vyšly pouze jazyky %s z osmi pro 28F. U žádného úspěšného páru nelze '
        'vyslovit obě otázky stejně dlouhým deštěm. Jednou musí být samotné B. To je výsledek pro '
        'tuto konkrétní zátoku, vstupy, počáteční přípravu a pozorování.'%' a '.join(map(str,atlas['laws'])),
        '### Z kamene do deště',
        'S volbou významu krátké otázky, druhého nebo třetího dne dlouhé otázky a přiřazení '
        'jedničky k čelu či jeho nepřítomnosti jsme ověřili osm různých jazyků. Všechny tři volby '
        'jsou pevné po celý běh. Mini je odvodí z osmi přenesených bajtů a sdílených pravidel '
        'dříve, než pro přehrání načte místně zachycené otázky. Přeložitelných dvojic bylo %d z %d.'%(
            data['translated'],data['total']),
        cases,
        'Na nové hladině se od třetí otázky shodlo všech %s odečtů s rytmy kamene. Z toho bylo %s '
        'přímo uložených zkušebních odpovědí D8 z původního pokusu na Lenovu. Přehrávali jsme '
        'vstupy, které tehdy dorazily na první jádro. Proto se má zachovat i chyba v odpovědi vůči '
        'návštěvníkovi. Nepřenášeli jsme otázky znovu teplem.'%(
             integer(data['samples']),integer(data['held_out'])),
        'Povel Lenova vezme nejvýše 48 dní. Delší rozhovory jsme na něm přehráli po nejvýše dvanácti '
        'nových otázkách s překrytím posledních tří. Se souvislým výpočtem všech míst na Mini se '
        'shodly úplné denní hladiny za %s dní a přechody ve všech %s spojích. Včetně překryvů, '
        'doplnění na celé bajty a tří krátkých ukázek jsme ověřili %s denních hladin v %d zadáních. '
        'Protokol přenesl %s B samotných zadání a %s B úplných záznamů hladin bez režie přenosu.'%(
            integer(data['days']),integer(data['joins']),integer(data['fields']),data['queries'],
            integer(data['sent']),integer(data['returned'])),
        '[Návod a vysvětlení](OTAZKY.md) · [Plán](PLAN32H.md) · [Záznam překladu](results/rain/speech/requests.json) · '
        '[Důkaz a výsledky](results/rain/speech/assessment.json)']
