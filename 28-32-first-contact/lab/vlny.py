#!/usr/bin/env python3
"""Důkaz pokusu 32D v jednom souboru. Spusť běžným Pythonem 3.
Jediný výpočet nad vodou je lokální krok. Zbytek kontroluje tvrzení."""
MAPA = ('....#...', '.##..#.#', '....#...', '...#..##',
        '#.......', '..#.#...', '..#...#.', '....#...')
ZACATEK = tuple(-1 if c == '#' else 0 for c in ''.join(MAPA))
SOUSEDI = [[j for j in range(64) if abs(i % 8 - j % 8) +
            abs(i // 8 - j // 8) == 1] for i in range(64)]
SLOVO = 'LLDLLLLLDLLD'

def krok(voda, podnet=None):
    # -1 kámen, 0 klid, 1 čelo, 2 a 3 doznívání
    def nove(i, stav):
        if stav == -1:
            return -1
        if stav:
            return (stav + 1) % 4
        return int(i == podnet or any(voda[j] == 1 for j in SOUSEDI[i]))
    return tuple(nove(i, stav) for i, stav in enumerate(voda))

def pohyb(voda, pismeno):
    puvod, cil = 27, {'L': 26, 'D': 35}[pismeno]  # D4, C4, D5
    if voda[cil] == -1:
        puvod, cil = cil, puvod
    if voda[puvod] != -1 or voda[cil] < 0:
        raise ValueError('Nedovolený pohyb')
    pole = list(voda)
    pole[puvod], pole[cil] = 0, -1
    return krok(pole, puvod)

def minulost(boure):
    voda = ZACATEK
    trasa = {11: 'D', 24: 'D', 36: 'L', 41: 'L'}
    for t in range(55):
        if t in trasa:
            voda = pohyb(voda, trasa[t])
        else:
            misto = {0: boure[0], 4: boure[1]}.get(t)
            voda = krok(voda, {'B': 1, 'F': 5}.get(misto))
    return voda

def cteni(voda):
    for pismeno in SLOVO:
        voda = pohyb(pohyb(voda, pismeno), pismeno)
    odpoved = ''
    for t in range(1, 8):
        voda = krok(voda)
        if t in (3, 7):
            odpoved += '1' if voda[59] == 1 else '0'  # D8
    return odpoved, voda

def uzaver(boure):
    # Vyjdi z jediného stavu. Přidej každého dosud neznámého následníka.
    # Pořadí obyčejných kroků a čtení není nijak omezeno.
    fronta = [minulost(boure)]
    odpovedi = set()
    hrany = []
    i = 0
    while i < len(fronta):
        pole = fronta[i]
        odpoved, po_cteni = cteni(pole)
        odpovedi.add(odpoved)
        dalsi = [krok(pole), po_cteni]
        for stav in dalsi:
            if stav not in fronta:
                fronta.append(stav)
        hrany.append(tuple(fronta.index(stav) for stav in dalsi))
        i += 1
    if len(odpovedi) != 1:
        raise ValueError('Čtení přestalo dávat stejnou odpověď')
    return odpovedi.pop(), fronta, hrany

def dukaz():
    vysledky = {b: uzaver(b) for b in ('BB', 'FB', 'BF', 'FF')}
    if len({v[0] for v in vysledky.values()}) != 4:
        raise ValueError('Dvě historie mají stejnou odpověď')
    if len(set(p for _, pole, _ in vysledky.values() for p in pole)) != 44:
        raise ValueError('Nesouhlas počtu stavů')
    return vysledky

if __name__ == '__main__':
    for boure, (odpoved, stavy, hrany) in dukaz().items():
        print(boure, odpoved, len(stavy), 'stavů,', 2 * len(hrany), 'přechodů')
    print('Libovolné střídání čekání a čtení zachovává všechny čtyři odpovědi.')
