#!/usr/bin/env python3
"""Pokus 32F. Ověření jednoho nehybného pobřeží pro jakkoli dlouhý déšť.
Stačí tento soubor a běžný Python. Nepotřebuje měření ani slovník z Lenova."""
MAPA = ('....#...', '.##..#.#', '....#...', '...#..##',
        '#.......', '..#.#...', '..#...#.', '....#...')
KLID = tuple(-1 if c == '#' else 0 for c in ''.join(MAPA))
SOUSEDI = [[j for j in range(64) if abs(i % 8 - j % 8) +
            abs(i // 8 - j // 8) == 1] for i in range(64)]
PRAMENY = (40, 23, 45, 18)  # A6 H3 F6 C3
KAPKY = (1, 5)               # B1 F1
USTI = 59                    # D8
UKAZKY = ('0000', '02b8', '0600', '31ba', 'a003', '14b2', 'a000', '00b0',
          '0089', '60b9', '20c9', '20b9', '04d9', '14b9', '0009', '00b9')

def zmena(pole, dest):
    def nove(i, stav):
        if stav == -1:
            return -1
        if stav:
            return (stav + 1) % 4
        return int(i in dest or any(pole[j] == 1 for j in SOUSEDI[i]))
    return tuple(nove(i, stav) for i, stav in enumerate(pole))

def den(pole, faze, boure):
    if len(faze) != 4 or boure not in (0, 1):
        raise ValueError('Čtyři fáze v šestnáctkové soustavě a jedna bouře B nebo F.')
    prameny = tuple(int(c, 16) for c in faze)
    for t in range(16):
        kapky = {PRAMENY[i] for i in range(4) if prameny[i] == t}
        if t in (0, 12):
            kapky.add(KAPKY[boure])
        pole = zmena(pole, kapky)
    return pole

def uzaver(faze):
    # Vedle vody si pouze kontrolor poznamenává poslední déšť.
    fronta = [(den(KLID, faze, b), b) for b in (0, 1)]
    odpovedi = [set() for _ in range(4)]
    hrany = []
    for pole, vcera in fronta:
        for dnes in (0, 1):
            nove = den(pole, faze, dnes)
            odpovedi[2 * vcera + dnes].add(int(nove[USTI] == 1))
            potom = (nove, dnes)
            if potom not in fronta:
                fronta.append(potom)
            hrany.append(fronta.index(potom))
    tabulka = ''.join(str(next(iter(o))) if len(o) == 1 else '?' for o in odpovedi)
    return tabulka, fronta, hrany

def dukaz():
    vysledky = {f: uzaver(f) for f in UKAZKY + ('60bd','50bd')}
    if {v[0] for v in vysledky.values()} != {format(i, '04b') for i in range(16)}:
        raise ValueError('Neúplný soubor reakcí')
    if (vysledky['60bd'][0], vysledky['50bd'][0]) != ('0001', '0111'):
        raise ValueError('Posun jedné kapky')
    return vysledky

if __name__ == '__main__':
    print('Fáze   BB BF FB FF   stavů / přechodů')
    for f, (o, q, h) in dukaz().items():
        print(f, '   ', '  '.join(o), '   ', len(q), '/', len(h))
    print('Každý přechod zůstává mezi ověřenými stavy.')
