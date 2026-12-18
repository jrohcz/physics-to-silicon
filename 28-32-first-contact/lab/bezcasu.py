#!/usr/bin/env python3
"""Počítač, na který stačí pršet. Celý svět v jediném souboru.
Zkus python3 -B bezcasu.py 60bd BBFFBB nebo změň první číslici na 5.
Žádný další soubor, tabulka, ovladač ani spojení s Lenovem nejsou potřeba."""
import sys

POBREZI = ('....#...', '.##..#.#', '....#...', '...#..##',
           '#.......', '..#.#...', '..#...#.', '....#...')
PRAMENY = (40, 23, 45, 18)
POTOKY = (1, 5)

def priprav(faze, pocasi):
    if len(faze)!=4 or not pocasi or set(pocasi)-set('BF'):
        raise ValueError('Použij čtyři číslice 0–9 či A–F a řadu dešťů B nebo F.')
    # Území a spojení. Hrany směřují od každého jmenovaného souseda
    # do zkoumaného místa. Uvnitř každé části jsou obousměrné.
    voda = [-1 if c=='#' else 0 for c in ''.join(POBREZI)]
    sousedi = [[j for j in range(64) if abs(i%8-j%8)+abs(i//8-j//8)==1]
               for i in range(64)]
    for c, cil in zip(faze,PRAMENY):
        zacatek = len(voda)
        sousedi[cil].append(zacatek)
        vrchol = -int(c,16)
        for i in range(16):
            sousedi.append([zacatek+(i-1)%16, zacatek+(i+1)%16])
            vek = (vrchol-i)%16
            voda.append(1+vek if vek<3 else 0)
    for symbol, cil in zip('BF',POTOKY):
        zacatek = len(voda)
        delka = 16*len(pocasi)
        sousedi[cil].extend((zacatek, zacatek+12))
        voda.extend([0]*delka)
        for i in range(delka):
            sousedi.append([zacatek+j for j in (i-1,i+1) if 0<=j<delka])
        for k, s in enumerate(pocasi):
            if s==symbol:
                misto = zacatek+16*k+12
                voda[misto:misto+3] = [1,2,3]
    return sousedi, voda

def krok(sousedi, voda):
    # To je celý zákon. Žádné hodiny, číslo dne, čtení programu ani vstupu.
    dalsi = []
    for stav, okoli in zip(voda,sousedi):
        if stav<0:
            dalsi.append(-1)
        elif stav:
            dalsi.append((stav+1)%4)
        else:
            dalsi.append(int(any(voda[j]==1 for j in okoli)))
    return dalsi

def vypocet(faze, pocasi):
    sousedi, voda = priprav(faze, pocasi)
    odpovedi = ''
    for _ in range(len(pocasi)):
        for _ in range(16):
            voda = krok(sousedi, voda)
        odpovedi += str(int(voda[59]==1))
    return odpovedi

def ukaz(faze, pocasi):
    vysledek = vypocet(faze, pocasi)
    print('Fáze pramenů A6 H3 F6 C3   ', ' '.join(faze))
    print('Déšť na B1 nebo F1        ',pocasi)
    print('Vlna v D8                  ·'+vysledek[1:])
    print('První den nemá včerejšek. Jednička znamená příchod čela vlny.')
    print()

def pamet(prvni, pokyny):
    pismo = {'=':'BBFFF', '!':'BFBFF', '1':'FBBFF', '0':'FFBBF'}
    if prvni not in ('0','1') or not pokyny or set(pokyny)-set(pismo):
        raise ValueError('Na začátek 0 nebo 1 a pak neprázdnou řadu ze znaků = ! 0 1.')
    priprava = 'FF' if prvni=='1' else 'BF'
    dest = [pismo[p] for p in pokyny]
    odpovedi = vypocet('00b5', priprava+''.join(dest))
    print('Program 00b5 · 2× B a 3× F na každý povel')
    print('Začátek',priprava,'·',odpovedi[1])
    for symbol, slovo, bit in zip(pokyny,dest,odpovedi[6::5]):
        print(symbol,'  ',slovo,'  →  ',bit)
    print()
    return odpovedi[1::5]

def rozdel(otazky, vystup):
    meze, i = [], 0
    for bit in otazky:
        delka = 1 if bit == '0' else 3
        meze.append(vystup[i:i+delka])
        i += delka
    if i != len(vystup):
        raise ValueError('Nesouhlasí počet dní.')
    return meze

def rec(otazky):
    if not otazky or set(otazky)-set('01'):
        raise ValueError('Otázky se zapisují pomocí 0 a 1.')
    pocasi = ''.join('B' if x=='0' else 'BFF' for x in otazky)
    vystup = vypocet('a6f5', pocasi)
    slova = rozdel(otazky,vystup)
    print('Program a6f5. Začínáme se dvěma krátkými otázkami v paměti.')
    print('Otázka   Déšť    D8    Odpověď na konci')
    for x,slovo in zip(otazky,slova):
        print('  '+x+'      '+('B  ' if x=='0' else 'BFF')+'    '+slovo.ljust(3)+'       '+slovo[-1])
    print('B se ptá, jestli byla předposlední otázka dlouhá.')
    print('BFF se ptá, jestli byla poslední krátká. První dva dny ukazují obě předchozí otázky.')
    print('Odečty po dnech',vystup)
    if len(pocasi)%8==0 and len(pocasi)<=48:
        otisk = bytes(int(pocasi[i:i+8].replace('B','0').replace('F','1'),2)
                      for i in range(0,len(pocasi),8))
        print('Zadání pro Lenovo','a6f5'+otisk.hex())
    print()
    return slova

OZVENA=('BFBBF','FB')
PRIPRAVA=('FFB','BBB','FBF','BBF')

def otazky_z_destu(pocasi):
    slova=''
    while pocasi:
        for i,kus in enumerate(OZVENA):
            if pocasi.startswith(kus):
                slova+=str(i)
                pocasi=pocasi[len(kus):]
                break
        else:return None
    return slova

def rozepis(zadani):
    zadani=''.join(zadani.split())
    if not zadani.startswith('@') or set(zadani[1:])-set('01') or len(zadani)<4:
        raise ValueError('Napiš @, dva bity a pak další otázky. Třeba @10 11111111.')
    par,otazky=zadani[1:3],zadani[3:]
    if len(otazky)>48:raise ValueError('Zkus nejvýš 48 otázek najednou.')
    return par,otazky,PRIPRAVA[int(par,2)]+''.join(OZVENA[int(x)] for x in otazky)

def moznosti(hladina):
    # Dvě nezávislé kopie téže zátoky. Kruhy jsou na hranici dne
    # zase ve výchozí poloze. Přítoky přinesou vždy jen jednu otázku.
    odpoved=''
    for pocasi in OZVENA:
        sousedi,voda=priprav('8d54',pocasi)
        voda[:64]=hladina
        for _ in range(16*len(pocasi)):voda=krok(sousedi,voda)
        odpoved+=str(int(voda[21]!=1))
    return odpoved

def odecti(otazky,hladiny,uvod=0):
    i=uvod
    vystup=''
    for x in otazky:
        i+=len(OZVENA[int(x)])
        vystup+=str(int(hladiny[i-1][21]!=1))
    return vystup,moznosti(hladiny[i-1])

def prubeh(pocasi):
    sousedi,voda=priprav('8d54',pocasi)
    hladiny=[]
    for _ in pocasi:
        for _ in range(16):voda=krok(sousedi,voda)
        hladiny.append(voda[:64])
    return hladiny

def ukaz_ozvenu(otazky,hladiny,par=''):
    vysledek,dalsi=odecti(otazky,hladiny,3 if par else 0)
    if par:print('Přenesené bity',par,'· příprava',PRIPRAVA[int(par,2)])
    print('Otázky       ',otazky)
    print('Voda         ',vysledek)
    print('Další přenos @'+dalsi)
    print('F3 · na konci slova znamená nepřítomnost čela jedničku.')
    return vysledek,dalsi

def navaz(zadani):
    par,otazky,pocasi=rozepis(zadani)
    return ukaz_ozvenu(otazky,prubeh(pocasi),par)

def dva_zacatky(pokracovani):
    if not pokracovani or len(pokracovani)>32 or set(pokracovani)-set('01'):
        raise ValueError('Za ! napiš nejvýše 32 nul a jedniček.')
    for prvni in '01':
        s=prvni+pokracovani
        ukaz_ozvenu(s,prubeh(''.join(OZVENA[int(x)] for x in s)))

def soubor(jmeno):
    with open(jmeno,'rb') as f:zapis = f.read(9)
    if not 3<=len(zapis)<=8:raise ValueError('Použij soubor o třech až osmi bajtech.')
    faze=zapis[:2].hex()
    pocasi=''.join('BF'[int(c)] for bajt in zapis[2:] for c in format(bajt,'08b'))
    print('Zadání',zapis.hex())
    print('Déšť  ',pocasi)
    if faze=='8d54' and otazky_z_destu(pocasi):
        ukaz_ozvenu(otazky_z_destu(pocasi),prubeh(pocasi))
    else:print('D8    ',vypocet(faze,pocasi))

def main(args):
    if len(args)==2 and args[0]=='prenos':
        navaz(args[1])
        return
    if len(args)==2 and args[0]=='otazky':
        rec(args[1])
        return
    if len(args)==2 and args[0]=='--soubor':
        soubor(args[1])
        return
    if len(args)==3 and args[0]=='pamet':
        pamet(args[1],args[2])
        return
    if len(args)==2:
        ukaz(args[0].lower(),args[1].upper())
        return
    if args:
        raise ValueError('Spusť bez parametrů, nebo s fázemi a počasím.')
    print('Zkusíme stejný déšť dvakrát. Jednu vlnu posuneme o jedno místo.')
    for f in ('60bd','50bd'):
        ukaz(f,'BBFFBB')
    print('Nebo necháme déšť změnit paměť. = zachová bit, ! ho obrátí, 0 a 1 zapisují.')
    pamet('0','1=!!0')
    print('Chceš položit otázku deštěm? Napiš ?01011100. Nula trvá jeden den, jednička tři.')
    print('První rozhovor 28F obnovíš pomocí @10 11111111. Pro dva různé začátky napiš !11111111.')
    print('Zadej déšť, třeba FFBFBBB. Nebo povely, třeba 1=!!0. Prázdný řádek ukončí pokus.')
    while True:
        pocasi = input('Déšť nebo povely > ').strip().upper()
        if not pocasi:return
        if pocasi.startswith(('@','!')):
            try:
                if pocasi[0]=='@':navaz(pocasi)
                else:dva_zacatky(pocasi[1:] or '11111111')
            except ValueError as ex:print(ex)
            continue
        if pocasi.startswith('?'):
            otazky = pocasi[1:] or '01011100'
            if len(otazky)>32 or set(otazky)-set('01'):
                print('Za otazník napiš nejvýše 32 nul a jedniček.')
            else:rec(otazky)
            continue
        if not set(pocasi)-set('=!01'):
            if len(pocasi)>24:
                print('V průvodci lze zadat najednou nejvýše 24 povelů.')
                continue
            start = input('Výchozí bit, Enter pro 0 > ').strip() or '0'
            if start in ('0','1'):pamet(start,pocasi)
            else:print('Zvol 0 nebo 1.')
            continue
        if len(pocasi)>96 or set(pocasi)-set('BF'):
            print('Do průvodce zadej nejvýše 96 dešťů, každý buď B, nebo F.')
            continue
        faze = input('Čtyři fáze v šestnáctkové soustavě. Enter pro a000 > ').strip().lower() or 'a000'
        if len(faze)!=4 or set(faze)-set('0123456789abcdef'):
            print('Jsou potřeba čtyři číslice 0–9 nebo a–f.')
            continue
        ukaz(faze,pocasi)
if __name__=='__main__':
    try:main(sys.argv[1:])
    except (EOFError,KeyboardInterrupt):print()
    except (OSError,ValueError) as exc:raise SystemExit(str(exc))
