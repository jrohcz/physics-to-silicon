"""K přehrání stačí tento soubor, vlny.py a osm bajtů.
Přehrávač nemá čidlo, záznam učení, hodiny ani tabulku významů."""
from pathlib import Path
import sys
import vlny

def precti(data):
    if len(data)!=8:raise ValueError('Soubor musí mít přesně osm bajtů.')
    znaky=''.join('.LD?'[(b>>k)&3] for b in data for k in (6,4,2,0))
    cesty=(znaky[:16],znaky[16:])
    if any(sorted(s)!=sorted('.........LLLLDDD') for s in cesty):
        raise ValueError('Nesouhlasí počet nebo druh pohybů.')
    return cesty

def prejdi(pole,cesta):
    for c in cesta:
        if c=='.':
            pole=vlny.krok(pole)
        else:
            pole=vlny.pohyb(pole,c)
            pole=vlny.pohyb(pole,c)
    return pole

def zacatek(boure='BB'):
    pred=(vlny.SLOVO+'.'*7)*2
    return prejdi(vlny.minulost(boure),pred+'.DD.LLL.D'+'.'*31)

def zeptej(pole,cesty,bit):
    pole=prejdi(pole,'L..L..L.L'+'.'*33+cesty[bit])
    odpoved=int(pole[59]==1)
    return prejdi(pole,'.'*31),odpoved

def odhal(cesty):
    # Samostatná kontrola mimo přehrávač. Projdeme konečný uzávěr
    # všech dosažitelných polí, včetně libovolných přestávek.
    fronta=[zacatek(k) for k in ('BB','FB','BF','FF')]
    videl=set(fronta)
    vystup={}
    for pole in fronta:
        kroky=[zeptej(pole,cesty,x) for x in (0,1)]
        vystup[pole]=kroky
        for nove in (vlny.krok(pole),kroky[0][0],kroky[1][0]):
            if nove not in videl:
                videl.add(nove)
                fronta.append(nove)
        if len(videl)>512:raise ValueError('Voda opustila ověřený rozsah.')
    # Každou trojici zkusíme ze všech polí. Každý možný odstup před
    # dalším vstupem musí pro tuto dvojici dát totožné nové pole i bit.
    for pole in fronta:
        if vystup[pole]!=vystup[vlny.krok(pole)]:
            raise ValueError('Výsledek závisí na fázi.')
    mapa={}
    for i in range(8):
        s=format(i,'03b')
        moznosti=set()
        for pole in fronta:
            for c in s:pole,odp=vystup[pole][int(c)]
            moznosti.add(odp)
        mapa[s]=next(iter(moznosti)) if len(moznosti)==1 else None
    return mapa,len(videl)

def vyznam(mapa):
    text=[]
    for bit in '01':
        vzor=[mapa[xy+bit] for xy in ('00','01','10','11')]
        vyklad={(0,0,1,1):'zopakuj předposlední',(1,1,0,0):'obrať předposlední',
                (0,1,0,1):'zopakuj předchozí',(1,0,1,0):'obrať předchozí'}
        text.append(bit+'   '+vyklad.get(tuple(vzor),'jiné pravidlo'))
    return text

def dvojhlas(cesty,spolecne):
    # Obě ukázky mají vlastní vodu. Do rozehrané zátoky nesahají.
    if not spolecne or len(spolecne)>64 or set(spolecne)-set('01'):
        print('Za vykřičník napiš jednu až 64 nul nebo jedniček.')
        return
    print('Dvakrát stejný dotaz po jiném začátku.')
    stopy=[]
    for prvni in '01':
        pole=zacatek()
        odpovedi=''
        obrazky=[]
        for c in prvni+spolecne:
            pole,b=zeptej(pole,cesty,int(c))
            odpovedi+=str(b)
            obrazky.append(pole)
        print('Otázky   '+prvni+' '+spolecne)
        print('Odečty   '+odpovedi[0]+' '+odpovedi[1:])
        stopy.append(obrazky)
    if len(set(spolecne))==1:
        videl={}
        for i,stav in enumerate(zip(*stopy)):
            if stav in videl:
                prvni=videl[stav]
                print('Obě celé hladiny se vrátily do svých stavů po',i-prvni,'opakováních.')
                print('Při pokračování stejným znakem se tato část bude opakovat.')
                break
            videl[stav]=i
    print('Tvoje rozehraná hladina zůstala nedotčená.')

def par_odpovedi(pole,cesty):
    # Dvě nezávislé možnosti. Nečte se výukový záznam ani minulá zpráva.
    return ''.join(str(zeptej(pole,cesty,x)[1]) for x in (0,1))

def navaz(cesty,par):
    if len(par)!=2 or set(par)-set('01'):raise ValueError('Za @ patří přesně dva bity.')
    dosazene={}
    for slovo in ('00','01','10','11'):
        pole=zacatek()
        for x in slovo:pole,_=zeptej(pole,cesty,int(x))
        dosazene[par_odpovedi(pole,cesty)]=pole
    if len(dosazene)!=4:raise ValueError('U této dvojice rytmů nelze takto navázat.')
    return dosazene[par]

def rozhovor(data):
    cesty=precti(data)
    pole=zacatek()
    print('\nVýpravy pro nulu a pro jedničku')
    print(' 0  '+cesty[0]+'\n 1  '+cesty[1])
    print('\nPokaždé se zeptáš na minulost a sám ji otázkou změníš.')
    print('Začni třeba 0001011100. První dva znaky naladí vodu.')
    print('Pak zkus uhodnout, na co se ptáš nulou a na co jedničkou.')
    print('Tečka znamená jeden krok bez zásahu. Otazník prozradí pravidlo.')
    print('Pro srovnání různých začátků napiš !11111111 nebo jinou řadu za !.')
    print('Samotné @ přečte dvě odpovědi. Například @10 obnoví stav z těchto bitů.')
    print('S deštěm 8d54 lze takto střídat pouze první z osmi rozhovorů.')
    print('Prázdný řádek ukončí rozhovor. Nic se neukládá.\n')
    while True:
        zprava=''.join(input('Ty       ').split())
        if not zprava:return
        if zprava.startswith('@'):
            if zprava=='@':
                print('Další přenos @'+par_odpovedi(pole,cesty))
            else:
                try:pole=navaz(cesty,zprava[1:])
                except ValueError as ex:print(ex)
                else:print('Obnoveno @'+par_odpovedi(pole,cesty))
            continue
        if zprava.startswith('!'):
            dvojhlas(cesty,zprava[1:] or '11111111')
            continue
        if zprava=='?':
            mapa,n=odhal(cesty)
            print('Zkusila jsem všechny trojice nad',n,'dosažitelnými hladinami.')
            print(*vyznam(mapa),sep='\n')
            print('Trojice  '+' '.join(mapa))
            print('Odpověď  '+' '.join('  '+('?' if v is None else str(v)) for v in mapa.values()))
            print('Tvoje hladina zůstala nedotčená.\n')
            continue
        if set(zprava)-set('01.') or len(zprava)>128:
            print('Použij nejvýš 128 nul, jedniček a teček nebo samotný otazník.')
            continue
        odpovedi=''
        for c in zprava:
            if c=='.':pole=vlny.krok(pole);odpovedi+='.'
            else:
                pole,b=zeptej(pole,cesty,int(c))
                odpovedi+=str(b)
        print('Voda     '+odpovedi+'\n')

if __name__=='__main__':
    try:
        if len(sys.argv)==2:
            cesta=Path(sys.argv[1])
        else:
            print('\nPříliv   ·   Osm bajtů z Lenova\n')
            print('Vyber jeden z osmi rozhovorů s druhým jádrem.')
            vyber=input('Vyber běh 1 až 8, nebo stiskni Enter pro první. ').strip() or '1'
            if vyber not in '1 2 3 4 5 6 7 8'.split():raise ValueError('Neznámý běh.')
            cesta=Path(__file__).resolve().parent/'results'/'language'/('%02d'%(int(vyber)-1))/'rytmus.bin'
        data=cesta.read_bytes()
        print('Přeneseno',data.hex(' '))
        rozhovor(data)
    except (KeyboardInterrupt,EOFError):
        print()
    except (ValueError,OSError) as problem:
        print('Přehrávání se nepodařilo.',problem)
        sys.exit(1)
