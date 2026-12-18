"""Questions chosen only after an acknowledgement of the wet past.
The M92p returns one answer bit before a separate read of the witness."""
from questions_forever import *
from contact import check_inheritance
def board(n):
    v=n.status(2)
    ensure(label(v) in ('river','soutok'),'river or soutok image required')
    code,raw,_=n.req(144)
    ensure(code==v['key'] and len(raw)==12,'stage response')
    return v,struct.unpack('<3I',raw)
def ticket(exclude):
    while True:
        job=1+secrets.randbelow(2**30)
        if job not in exclude:return job
def live_volume(n,p):
    sea=check_inheritance(n)
    v,(volume,card,stage)=board(n)
    req=p/'volume-request.json'
    if not req.exists():
        ensure(stage!=1,'unanswered prior question')
        save(req,dict(utc=now(),before=v,job=ticket([volume,card,v['job']]),
                      terrain='%016x'%sea,plan=digest(ROOT/'PLAN32C.md'),image=label(v)))
    cfg=get(req)
    job=cfg['job']
    ensure(cfg['plan']==digest(ROOT/'PLAN32C.md') and cfg['before']['key']==v['key'],'volume plan')
    if not (p/'volume-receipt.json').exists():
        ensure(stage!=1,'pending question')
        ready=now()
        code,raw,meta=n.req(139,job,v['key'],attempts=1,timeout=90)
        ensure(code==ALL_BYTES and not raw,('catalogue result',code))
        save(p/'volume-receipt.json',dict(utc=ready,complete=now(),ns=meta[1],
             cycles=meta[0],nj=meta[2],job=job,repeat=volume==job))
    v,(volume,card,stage)=board(n)
    ensure(volume==job,'not the measured volume')
    if not (p/'hardware.json').exists():
        raw=n.read(job,0,ALL_BYTES,140)
        ensure(n.read(job,0,ALL_BYTES,140)==raw,'volume changed')
        report=get(p/'exploration.json')
        ensure(sha(raw)==report['sha'],'different from independent predictions')
        write_new(p/'m92p.z',zlib.compress(raw,8))
        save(p/'hardware.json',dict(utc=now(),job=job,after=n.status(),sha=sha(raw),
                                    retries=n.retries,summary=header(raw)))
    data=zlib.decompress((p/'m92p.z').read_bytes())
    ensure(sha(data)==get(p/'hardware.json')['sha'],'volume archive')
    print('volume',header(data),sha(data),flush=True)
    return header(data),sea
def check_one(sea,book,word,answer,data):
    ensure(len(data)==1120,'reading length')
    weather,t,w,n=struct.unpack_from('<4I',data)
    ensure(weather<4 and 1000000<=t<=1000003 and w==word,'history')
    initial=memory_phases(sea)[weather*4+(t%4)]
    result=trace(initial,program(book,word),book['delay'])
    ensure(len(result)==n,'number of steps')
    ensure(b''.join(map(encode,result))==data[16:16+24*n] and not any(data[16+24*n:]),'response proof')
    ensure(answer==int(result[-1][59]==1),'only one crest')
    return weather,t
def read(n,job,word):
    a,b,meta=n.req(142,job,word,attempts=3)
    ensure(a<=1 and not b,('answer',a))
    when=now()
    size,data,_=n.req(143,job,attempts=3)
    ensure(size==len(data)==1120,'a single history')
    return dict(job=job,word=word,answer=a,answer_utc=when,proof_utc=now(),proof=data.hex(),cycles=meta[0])
def ack(n,job,key):
    code,raw,_=n.req(141,job,key,attempts=2,timeout=2)
    ensure(code==job and not raw,('waiting for one question',code))
    return now()
def draw(n,p,book,sea):
    v,(volume,previous,stage)=board(n)
    ensure(volume==get(p/'hardware.json')['job'],'volume disappeared')
    folder=p/'cards'
    folder.mkdir(exist_ok=True)
    used={volume}
    for j in range(256):
        if j%16==0:options=list(range(16))
        card=folder/('%03d'%j)
        card.mkdir(exist_ok=True)
        req=card/'start.json'
        choice=card/'word.json'
        done=card/'result.json'
        if not req.exists():
            job=ticket(used|{previous})
            save(req,dict(job=job,utc=now(),index=j))
        job=get(req)['job']
        ensure(job not in used,'reused id')
        used.add(job)
        if not choice.exists():
            # Start a physical past BEFORE drawing from the remaining deck.
            acknowledged=ack(n,job,v['key'])
            selected=secrets.choice(options)
            save(choice,dict(job=job,ack=acknowledged,selected=selected,word=book['words'][selected],utc=now()))
        q=get(choice)
        options.remove(q['selected'])
        if not done.exists():
            reply=read(n,job,q['word'])
            save(done,reply)
        if j%64==63:print('stored',j+1,'separate readings',flush=True)
    return board(n)
def audit_cards(p=FOREVER):
    sea,_=scenery()
    pack=get(p/'hardware.json')
    book=pack['summary']
    used=set()
    counts=Counter()
    age=Counter()
    joint=Counter()
    successes=0
    prev=pack['utc']
    checks=hashlib.sha256()
    for j in range(256):
        if j%16==0:options=list(range(16))
        card=p/'cards'/('%03d'%j)
        start=get(card/'start.json');q=get(card/'word.json');r=get(card/'result.json')
        ensure(start['index']==j and start['job']==q['job']==r['job'] and q['job'] not in used,'card record')
        used.add(q['job'])
        ensure(prev<=start['utc']<=q['ack']<=q['utc']<=r['answer_utc']<=r['proof_utc'],'commit order')
        prev=r['proof_utc']
        mask=q['selected'];options.remove(mask)
        ensure(book['words'][mask]==q['word']==r['word'],'program')
        state=bytes.fromhex(r['proof'])
        weather,t=check_one(sea,book,q['word'],r['answer'],state)
        counts[WEATHER[weather]]+=1;age[str(t)]+=1
        joint[(mask,weather,t)]+=1
        successes+=r['answer']==(mask>>weather)&1
        checks.update(state)
    return dict(trials=256,correct=successes,histories=dict(counts),ages=dict(age),
                different_inputs=len(joint),trace_sha=checks.hexdigest())
def verify(p=FOREVER,native=False):
    req=get(p/'volume-request.json');receipt=get(p/'volume-receipt.json')
    info=get(p/'hardware.json')
    ensure(req['plan']==digest(ROOT/'PLAN32C.md') and req['image']=='river','build')
    ensure(req['job']==receipt['job']==info['job'] and req['before']['key']==info['after']['key']==
           get(BUILD/req['image']/'build.json')['key'],'volume identity')
    data=zlib.decompress((p/'m92p.z').read_bytes())
    ensure(sha(data)==info['sha'] and header(data)==info['summary'],'device response')
    old=get(p/'exploration.json')
    ensure(certification(data)==old,'full replay')
    if native:ensure(local()==data,'other processor')
    score=audit_cards(p)
    ensure(score==get(p/'trials.json') and score['correct']==256,'separate pasts')
    return dict(volume=info['sha'],answers=old['answers'],trials=score)
def live(p=FOREVER):
    with Node() as n:
        book,sea=live_volume(n,p)
        draw(n,p,book,sea)
    save(p/'trials.json',audit_cards(p))
if __name__=='__main__':
    if '--live' in sys.argv:live()
    print(verify(native='--native' in sys.argv))
