#!/usr/bin/env python3
"""A local guide to the M92p. No reboot, microphone or network traffic
during any of the three human observation windows. See PLAN28D.md."""
from judge28d import *
import os
NAMES_D={1:'Co Lenovo ucítí',2:'Dokáže pobřeží uhodnout tvoje pravidlo',3:'Co uslyšíš ty'}
def guide(mode):
    print('\n'+NAMES_D[mode]+'\n')
    print('Hraje pouze tvoje vyhrazené Lenovo. Odpočítávání běží tady na Mini.')
    print('Až začneš, počkej do konce. Počítač může na pár minut přestat odpovídat.')
    if mode!=3:
        print('Připrav stolní ventilátor zvenku. Nech otvory volné, nic nezakrývej.')
        print('Proud vzduchu směruj na Lenovo nebo stranou podle okna. O pauze stranou.')
    if mode==1:
        print('Devět dvojic. Vždy následuj pokyn na obrazovce. Celkem 4 minuty 31 sekund.')
    elif mode==2:
        print('Na papír si soukromě napiš čtyři číslice pro BB, FB, BF, FF v tomto pořadí.')
        print('Jednička znamená vítr v prvním okně, dvojka ve druhém. Zkus použít obě.')
        print('Klíč teď nikam nepiš. Mini ukáže jen dvojici bouří a číslo okna.')
        print('U každé dvojice dodrž svůj klíč. Opakuje se 20 dvojic, celkem 9 minut 50 sekund.')
    else:
        print('Vypni stolní ventilátor. Připrav si tužku a čtverec 3 × 3.')
        print('Poslouchej dvě osmivteřinová okna. Které znělo výrazněji?')
        print('Do políčka napiš 1 nebo 2. Když nevíš, napiš ?. Pokračuj po řádcích.')
        print('V pauze bude čas zapsat odpověď. Celkem 3 minuty 46 sekund.')
    print('Pokud potřebuješ skončit, stiskni Ctrl+C. Lenovo samo dokončí měření.')
def cues(mode,seed,hints):
    events=[]
    count=20 if mode==2 else 9
    span=8 if mode==3 else 12
    interval=24 if mode==3 else 29
    for j in range(count):
        prefix='%02d/%02d  '%(j+1,count)
        if mode==2:prefix+='Bouře  '+WEATHER[weather28d(seed)[j]]+'   '
        if mode==3:prefix+='Řádek %d, sloupec %d   '%(1+j//3,1+j%3)
        for k in (1,2):
            action='Poslouchej' if mode==3 else 'Použij svůj klíč'
            if mode==1:action='VÍTR NA LENOVO' if hints[j]==str(k) else 'VÍTR STRANOU'
            events.append((10+j*interval+(k-1)*span,span,prefix+'Okno '+str(k)+'   '+action))
        events.append((10+j*interval+2*span,interval-2*span,
                       prefix+('Pauza   Zapiš na papír 1, 2 nebo ?' if mode==3 else 'Pauza   VÍTR STRANOU')))
    return events
def guide_time(start,mode,seed,hidden,operator):
    history=[]
    def sleep_to(t):
        due=start+t
        time.sleep(max(0,due-time.monotonic()))
        return round((time.monotonic()-due)*1000,3)
    def line(msg):
        print('\r'+msg.ljust(78),end='',flush=True)
    if operator:
        for i in range(10):
            sleep_to(i)
            line('Začínáme za %d s'%(10-i))
    for offset,span,msg in cues(mode,seed,hidden):
        late=sleep_to(offset)
        history.append([offset,late])
        if operator:
            for j in range(span):
                if j:sleep_to(offset+j)
                line(msg+'   %2d s'%(span-j))
    sleep_to(DURATION[mode]+.1)
    if operator:print('\nHotovo. Lenovo čeká. Teď zaznamenej své odpovědi.')
    return history
def ask(text,n,allowed):
    while True:
        reply=''.join(input(text+'  ').split())
        if len(reply)==n and set(reply)<=set(allowed):return reply
        print('Zadej %d znaků ze sady %s.'%(n,', '.join(allowed)))
def picture(word):
    return [' '.join({'1':'■','2':'□','?':'?'}[s] for s in word[i:i+3]) for i in range(0,9,3)]
def display(result,answers):
    d=result['physical'];s=result['score']
    if result['mode']==1:
        print('Proud vzduchu podle pokynů   '+answers)
        print('Lenovo podle teploměru       '+d['received'])
    if result['mode']==2:
        print('Pořadí bouří        BB  FB  BF  FF')
        print('Klíč z papíru        '+'   '.join(answers))
        print('Klíč z vody          '+'   '.join(d['guessed_rule']))
        print('Vybraný pohyb       '+d['move'])
        print('Předpovědi vznikly %.3f s před první z osmi ověřovacích dvojic.'%(d['lead_us']/1e6))
        print('Teploměr v závěru zachytil %d z 8 odpovědí.'%s['sensor_hits'])
    if result['mode']==3:
        print('■ první okno   □ druhé okno   ? bez tipu')
        print('Lenovo       Ty')
        for a,b in zip(picture(d['image']),picture(answers)):print(a+'        '+b)
    print('Shoda %d z %d.'%(s['hits'],s['total']))
    if not s['qualified']:
        print('Bez ověřené účasti nebo přesného časování se výsledek nepočítá.')
    elif s['success']:print('Předem daná hranice vyšla. Závěr platí pro tento pokus.')
    else:print('Předem daná hranice nevyšla. Výsledek zachováváme.')
def finish_d(n,p,t=None):
    cfg=get(p/'request.json')
    answers=get(p/'answers.json')
    if not (p/'receipt.json').exists():n.collect(p,True,t)
    job=cfg['job']
    data=n.read(job,0,264,138)
    ensure(data==n.read(job,0,264,138),'report changed')
    write_new(p/'meeting.bin',data)
    result=evaluate_d(p)
    save(p/'assessment.json',result)
    if answers['operator']:display(result,answers['answers'])
    else:print('Bez obsluhy',result,flush=True)
    print('Záznam je jen na Mini v',p,flush=True)
def take_d(n,mode,operator):
    v=n.status(2)
    image=label(v)
    ensure(image in ('river','soutok'),'Pro pokus musí na Lenovu běžet obraz river nebo soutok.')
    ensure(v['nap'] and v['nap2'] and v['sent']==v['returned'] and not v['launch'],'časovače')
    sea=check_inheritance(n)
    job=secrets.randbelow(2**30)+1
    ensure(job!=v['job'],'duplicate job')
    # No human rule or image is carried by the public weather seed.
    seed=secrets.randbits(32) if mode==2 else 0
    p=PRIVATE/('%s-%d-%d'%(time.strftime('%Y%m%d-%H%M%S'),mode,job)) if operator else CONTROL/str(mode)
    p.mkdir(parents=True,exist_ok=False,mode=0o700)
    cfg=dict(utc=now(),before=v,image=image,image_sha=get(BUILD/image/'build.json')['sha256'],
             job=job,op=137,a=seed,b=mode,payload='',seconds=DURATION[mode],
             notes=dict(operator=operator,shore='%016x'%sea,plan=digest(ROOT/'PLAN28D.md')))
    save(p/'request.json',cfg)
    print('Začátek',cfg['utc'],'·',cfg['seconds'],'s ·',p.name,flush=True)
    t=time.monotonic()
    code,_,_=n.req(137,job,seed,mode,attempts=1,timeout=1)
    ack=time.monotonic()
    ensure(code==job,'Lenovo pokus nepřijalo')
    ack_delay=round((ack-t)*1000,3)
    save(p/'start.json',dict(ack=now(),job=job,ack_ms=ack_delay))
    hidden=''
    if mode==1 or not operator:
        hidden=''.join(secrets.choice('12') for _ in range(4 if mode==2 else 9))
        save(p/'hidden.json',dict(utc=now(),answers=hidden))
    # No network IO between the single start ACK and committing answers.
    events=guide_time(.5*(t+ack)+.1,mode,seed,hidden,operator)
    save(p/'timing.json',events)
    delay=max(x[1] for x in events)
    answers=hidden
    followed=False
    if operator:
        if mode==2:answers=ask('Klíč z papíru pro BB FB BF FF',4,'12')
        if mode==3:answers=ask('Obrázek po řádcích v devíti znacích',9,'12?')
        followed=input('Podařilo se dodržet všechna okna? [ano/ne]  ').strip().lower()=='ano'
    save(p/'answers.json',dict(utc=now(),job=job,operator=operator,followed=followed,
        answers=answers,max_delay_ms=delay,events=len(events),timing_ok=ack_delay<100 and delay<500))
    finish_d(n,p,t)
def run_cli(args):
    os.umask(0o077)
    if args and args[0]=='--controls':
        with Node() as n:
            for a in args[1:]:
                ensure(a in ('1','2','3'),'mode')
                take_d(n,int(a),False)
        return
    if len(args)==2 and args[0]=='--recover':
        p=Path(args[1]).resolve()
        ensure(p.parent in [PRIVATE,CONTROL] and (p/'answers.json').exists(),'missing sealed answers')
        with Node() as n:finish_d(n,p)
        return
    if args or not sys.stdin.isatty():raise SystemExit('Spusť v Terminálu bez parametrů.')
    print('\nPrvní kontakt   ·   Lenovo M92p\n')
    for j,text in NAMES_D.items():print(j,' ',text)
    mode=input('\nVyber jeden pokus. Enter zavře průvodce.  ').strip()
    if mode not in ('1','2','3'):return
    guide(int(mode))
    if input('\nPřipraveno? Napiš ano pro start.  ').strip().lower()!='ano':return
    with Node() as n:take_d(n,int(mode),True)
if __name__=='__main__':
    try:run_cli(sys.argv[1:])
    except KeyboardInterrupt:
        print('\nPrůvodce skončil. Případné měření na Lenovu samo doběhne.')
        sys.exit(130)
    except OSError as e:
        print('Chyba spojení nebo místního záznamu.',str(e))
        print('Zkontroluj spojení Mini a Lenova. Probíhající měření nech doběhnout.')
        sys.exit(1)
