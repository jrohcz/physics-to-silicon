#!/usr/bin/env python3
"""A real delayed-choice reading, operated locally after all lab series."""
from marbles import *
import os
MENU=[
    ('Udeřily bouře na různých místech?',6),
    ('Udeřily bouře na stejném místě?',9),
    ('Byla první bouře na F1?',10),
    ('Byla druhá na F1?',12),
    ('Přišla nejdřív B1 a pak F1?',4),
    ('Byla alespoň jedna na F1?',14)]
def choose(vocab):
    print('\nObě bouře jsou dávno pryč. Voda už na Lenovu čeká.')
    print('Kámen se po každém písmenu vrátí na D4. Na konci se dozvíš jediný bit.\n')
    for j,(q,m) in enumerate(MENU):print(' ',j+1,' ',q)
    print('  7   Vymyslím vlastní otázku.')
    print('  8   Zadám přímo pohyby kamene.')
    while True:
        response=input('\nČíslo otázky  ').strip()
        if response in list('123456'):
            m=MENU[int(response)-1][1]
            return vocab['words'][m],m
        if response=='7':
            print('Kdy má být odpověď ano? Zapiš 1 pro ano, 0 pro ne.')
            print('V pořadí BB, FB, BF, FF. Třeba 0110 znamená různá místa.')
            seq=input('Čtyři znaky  ').strip()
            if len(seq)==4 and set(seq)<=set('01'):
                m=int(seq[::-1],2)
                return vocab['words'][m],m
        if response=='8':
            print('L znamená vlevo na C4 a zpět. D dolů na D5 a zpět.')
            seq=''.join(input('Třináct písmen  ').upper().split())
            if len(seq)==13 and set(seq)<=set('LD'):return int(seq.replace('L','0').replace('D','1'),2),None
        print('Neplatná volba. Minulost zůstává připravená.')
def ready(n):
    v,(volume,card,stage)=board(n)
    info=get(FOREVER/'hardware.json')
    if not volume:
        # A newly PXE-booted copy of the exact same image may have no
        # resident vocabulary. Rebuild, without writing any files or rebooting.
        print('V čerstvé RAM chybí slovník. Lenovo ho teď spočítá znovu.',flush=True)
        volume=info['job']
        size,body,_=n.req(139,volume,v['key'],attempts=1,timeout=90)
        ensure(size==ALL_BYTES and not body,'Výpočet slovníku se nezdařil.')
    ensure(volume==info['job'],'V RAM je jiná rozpracovaná zkouška.')
    size,chunk,_=n.req(140,volume,0,0)
    archived=zlib.decompressobj().decompress((FOREVER/'m92p.z').read_bytes(),1280)
    ensure(size==1280 and chunk==archived,'Slovník v RAM se liší od záznamu 32C.')
    return v,volume,card,stage,info['summary']
def run():
    os.umask(0o077)
    print('\nJeden kámen   ·   Živá otázka na Lenovu\n')
    print('Lenovo vylosuje dvě bouře. Které, to se dozvíš až po odpovědi.')
    print('Měření teplot k této zkoušce nepotřebuješ. Průvodce nic nerestartuje.')
    if input('Napiš ano pro start.  ').strip().lower()!='ano':return
    with Node() as n:
        v,volume,card,stage,vocab=ready(n)
        sea=check_inheritance(n)
        job=card if stage==1 else ticket({volume,card,v['job']})
        p=ROOT/'soukrome'/('kamen-%d'%job)
        if stage==1:ensure((p/'start.json').exists(),'Čeká jiný rozpracovaný pokus.')
        p.mkdir(exist_ok=True,parents=True,mode=0o700)
        if not (p/'start.json').exists():save(p/'start.json',dict(utc=now(),job=job))
        when=ack(n,job,v['key'])
        if not (p/'word.json').exists():
            word,mask=choose(vocab)
            save(p/'word.json',dict(job=job,word=word,mask=mask,ack=when,utc=now()))
        choice=get(p/'word.json')
        word,mask=choice['word'],choice['mask']
        letters=' '.join('←' if e==26 else '↓' for e in program(vocab,word))
        print('\nPošlu jen tento sled pohybů\n'+letters,flush=True)
        result=read(n,job,word)
        save(p/'result.json',result)
        ans=result['answer']
        weather,t=check_one(sea,vocab,word,ans,bytes.fromhex(result['proof']))
        print('\nDo D8 právě '+('dorazilo' if ans else 'nedorazilo')+' čelo vlny.')
        if mask is not None:
            ensure(ans==(mask>>weather)&1,'nesouhlas s otázkou')
            print('Odpověď je '+('ANO.' if ans else 'NE.'))
        else:
            group=memory_phases(sea)
            sets=[]
            for j in range(4):
                states={int(trace(w,program(vocab,word),5)[-1][59]==1) for w in group[4*j:4*j+4]}
                sets.append(str(next(iter(states))) if len(states)==1 else '?')
            print('Výstupy pro BB FB BF FF   '+' '.join(sets))
            if '?' in sets:print('Otazník znamená závislost na neznámé fázi.')
        print('Teď otevírám kontrolní záznam. Bouře zasáhly '+' a '.join(i+'1' for i in WEATHER[weather])+'.')
        print('Po ustálení proběhlo dalších %d kroků před otázkou.'%t)
        print('Všechny kroky čtení se shodují s přehráním na Mini.')
        print('Záznam je jen na Mini v',p)
if __name__=='__main__':
    try:run()
    except KeyboardInterrupt:print('\nNepřečtenou hladinu můžeš otevřít znovu.')
    except (OSError,ValueError) as e:
        print('Zkouška se nepodařila.',str(e))
        print('Ověř přímé spojení Mini a stejného Lenova s původním obrazem a slovníkem 32C.')
        sys.exit(1)
