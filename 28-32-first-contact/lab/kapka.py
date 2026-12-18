#!/usr/bin/env python3
"""A complete portable input, 2 phase bytes followed by 1 to 6 bytes
of weather, MSB first. Network is used only with --live or --collect."""
from bench import *
import bezcasu
from rain_twins import pack
FOLDER=RESULTS/'rain'/'pocket'
EXAMPLES=['60bd32','50bd32','a00032','31ba32','00392a','0039aa','00b557','00b5d7']

def unpack(s):
    try:d=bytes.fromhex(s)
    except ValueError:raise ValueError('Použij jen číslice 0–9 a písmena A–F.')
    ensure(3<=len(d)<=8,'Zadej 3 až 8 bajtů. Každý se zapisuje dvěma číslicemi.')
    weather=''.join('BF'[(v>>i)&1] for v in d[2:] for i in range(7,-1,-1))
    return d,d[:2].hex(),weather

def graph(s):
    d,code,weather=unpack(s)
    adj,w=bezcasu.priprav(code,weather)
    data=bytearray()
    for _ in weather:
        for tick in range(16):w=bezcasu.krok(adj,w)
        data.extend(pack(w[:64]))
    return bytes(data)

def answers(raw):
    return ''.join(str((byte>>3)&1) for byte in raw[7::24])

def identity():
    return get(BUILD/'soutok'/'build.json')['key']

def awake(node):
    status=node.status(1)
    ensure(status['key']==identity() and status['sent']==status['returned'] and not status['launch'],
           'K pokusu je potřeba volné Lenovo s obrazem soutok.')
    return status

def ask(node,body):
    job=1+secrets.randbelow(2**30)
    sent=now()
    count,data,metrics=node.req(159,job,identity(),0,body,attempts=2,timeout=1.5)
    ensure(count==len(data)==(len(body)-2)*8*24,('Chybí část měření',count))
    return dict(job=job,request=body.hex(),sent=sent,until=now(),ns=metrics[1],fields=data.hex())

def rozbal(raw):
    stav=[]
    for f,b,c in struct.iter_unpack('<3Q',raw):
        stav.append([-1 if v=='#' else ((f>>j)&1)+2*((b>>j)&1)+3*((c>>j)&1)
                     for j,v in enumerate(''.join(bezcasu.POBREZI))])
    return stav
def prenos_packet(t):
    par,otazky,w=bezcasu.rozepis(t)
    ensure(len(w)<=48,'Příprava a otázky zaberou víc než 48 dní. Pošli kratší pokračování.')
    w+='B'*(-len(w)%8)
    packet='8d54'+bytes(int(w[i:i+8].replace('B','0').replace('F','1'),2) for i in range(0,len(w),8)).hex()
    return packet,otazky,par
def play(s,live=False):
    par=otazky=''
    if s.startswith('@'):s,otazky,par=prenos_packet(s)
    body,code,weather=unpack(s)
    if live:
        with Node() as n:
            awake(n)
            raw=bytes.fromhex(ask(n,body)['fields'])
        ensure(graph(s)==raw,'Neshoda s místním výpočtem')
    else:raw=graph(s)
    if par:print('Zadání        ',s)
    print('Program        ',code)
    print('Počasí         ',weather)
    if code=='8d54' and (otazky or bezcasu.otazky_z_destu(weather)):
        if not otazky:otazky=bezcasu.otazky_z_destu(weather)
        bezcasu.ukaz_ozvenu(otazky,rozbal(raw),par)
        if par:print('Případné B za poslední otázkou doplňují bajt. Další dvojici z poslední hladiny dopočítá Mini.')
    elif code=='a6f5':
        print('Čelo v D8      ',answers(raw))
        words=weather.replace('BFF','1').replace('B','0')
        if 'F' not in words:
            print('Otázky         ',words)
            print('Po otázkách    ',' '.join(bezcasu.rozdel(words,answers(raw))))
    else:print('Čelo v D8       ·'+answers(raw)[1:])
    if live:
        print('Lenovo a Mini se shodují ve všech',len(weather),'celých hladinách.')
        print('Odeslané zadání',len(body),'B · vrácená voda',len(raw),'B · bez síťových hlaviček')
    else:print('Místní průchod bez připojení k Lenovu.')
    print()

def interactive():
    print('Déšť na Lenovu · živé čtení po vyhrazeném kabelu')
    print('Zkus a6f5336c. Dvě předchozí otázky se ukážou v prvních dvou dnech každého BFF.')
    print('Zkus 8d54aa pro chybu prvního rozhovoru. Pro navázání napiš třeba @10 11111111.')
    print('Napiš třeba 60bd32, potom 50bd32. Počasí 32 bude v obou případech BBFFBBFB.')
    print('První čtyři číslice určují začátek vln. Dalších 2 až 12 číslic určuje déšť.')
    print('Enter bez zadání skončí. Odesláním každého zadání spustíš jeden pokus.')
    while True:
        t=input('Zadání pro Lenovo > ').strip()
        if not t:return
        try:play(t,True)
        except ValueError as ex:print(ex)
        except OSError:
            print('Lenovo není dostupné. Zkontroluj, zda už neběží jiné měření.')
            return

def collect():
    ensure((RESULTS/'language'/'series.json').is_file(),'first finish the thermal work')
    FOLDER.mkdir(exist_ok=True,parents=True)
    with Node() as n:
        before=awake(n)
        if not (FOLDER/'requests.json').exists():
            fresh=[secrets.token_bytes(3+i%6).hex() for i in range(24)]
            save(FOLDER/'requests.json',dict(before=before,utc=now(),packets=EXAMPLES+fresh))
        plan=get(FOLDER/'requests.json')
        ensure(before['key']==plan['before']['key'],'different board')
        for i,s in enumerate(plan['packets']):
            p=FOLDER/('%02d.json'%i)
            if p.exists():continue
            record=ask(n,unpack(s)[0])
            save(p,record)
        if not (FOLDER/'receipt.json').exists():
            save(FOLDER/'receipt.json',dict(after=awake(n),utc=now(),retries=n.retries))

def arm(payloads,expected,san=False):
    from register32 import compile_c
    import tempfile,subprocess
    with tempfile.TemporaryDirectory() as td:
        binary=Path(td)/'test'
        compile_c('packet_test.c',binary,san)
        entries=[unpack(s)[0] for s in payloads]
        query=b''.join(bytes([len(item)])+item for item in entries)
        ensure(subprocess.check_output([str(binary)],input=query)==expected,'native playback')

def verify(native=False,save_it=False,san=False):
    plan=get(FOLDER/'requests.json');receipt=get(FOLDER/'receipt.json')
    ensure(plan['before']['key']==receipt['after']['key']==identity(),'hardware')
    seq=plan['packets']
    ensure(len(seq)==32 and seq[:8]==EXAMPLES and
           [len(bytes.fromhex(s)) for s in seq[8:]]==list(range(3,9))*4,'sample design')
    full=bytearray();last=plan['utc'];examples=[]
    ensure(get(RESULTS/'boot-soutok.json')['checked']<=last,'chosen after boot')
    for i,s in enumerate(seq):
        r=get(FOLDER/('%02d.json'%i))
        ensure(last<=r['sent']<=r['until'] and r['request']==s,'order')
        last=r['until']
        raw=bytes.fromhex(r['fields'])
        ensure(graph(s)==raw,('disagreement',s))
        full.extend(raw)
        if i<8:examples.append([s,unpack(s)[2],answers(raw)[1:]])
    ensure(last<=receipt['utc'],'complete')
    if native or san:arm(seq,bytes(full),san)
    summary=dict(queries=len(seq),fresh=24,fields=len(full)//24,
                 sent=sum(len(bytes.fromhex(s)) for s in seq),returned=len(full),
                 examples=examples,sha=sha(full))
    if save_it:save(FOLDER/'assessment.json',summary)
    ensure(get(FOLDER/'assessment.json')==summary,'test summary')
    return summary

if __name__=='__main__':
    args=sys.argv[1:]
    try:
        if args==['--collect']:
            collect()
            print(verify(True,True,True))
        elif args==['--demo']:
            sample=EXAMPLES+['1a27'+'35'*n for n in range(1,7)]
            arm(sample,b''.join(graph(s) for s in sample),True)
            for s in EXAMPLES[:3]:play(s)
        elif args==['--live']:interactive()
        elif len(args)==2 and args[0] in ('--local','--live'):play(args[1],args[0]=='--live')
        elif args==['--check']:print(verify(True))
        else:print('python3 -B kapka.py --local 60bd32  |  python3 -B kapka.py --live 60bd32')
    except (EOFError,KeyboardInterrupt):print()
    except OSError as e:raise SystemExit('Měření není k dispozici. '+str(e))
    except ValueError as e:raise SystemExit(str(e))
