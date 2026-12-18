#!/usr/bin/env python3
"""32H. Transfer what a rhythm pair does to motionless rain.
Use --collect only after 28F and the ordinary 3-to-8-byte trial.
All readings during this experiment are recovered explicitly from fields."""
from bench import *
from rain_alphabet import OUT
import rain_voice as rain
import kapka,rytmus
BOOK=RESULTS/'language'
PACT=ROOT/'PLAN32H.md'
IMAGE='0a389ddd3657383bebd435b8743c6bec9b4d7750bbe45751e62cae40f08d1622'

def read_index(speaker):
    ensure(len(speaker)==40+162*32 and struct.unpack_from('<II',speaker)==(66,96),'main trial')
    return ''.join(str(int(struct.unpack_from('<h',speaker,40+32*i)[0]>0)) for i in range(162))

def experiment(programs):
    # First freeze the translation without seeing any of the questions.
    opts=rain.options()
    chosen=[rain.translate(pair,opts) for pair,_ in programs]
    packets=[rain.packet(t) for t in rain.TESTS]
    names=rain.laws(opts)
    rows=[]
    for i,((raw,speaker),(option,table,states)) in enumerate(zip(programs,chosen)):
        row=dict(index=i,pair=raw.hex(),table=table,states=states,translated=option is not None)
        rows.append(row)
        if option is None:continue
        asks=read_index(speaker)
        seq=''.join(str(int(b)^option[0]) for b in asks)
        spans=[]
        for start in range(0,len(seq),12):
            begin=max(0,start-3);end=min(start+12,len(seq))
            prefix=len(rain.weather(seq[begin:start]))
            length=len(rain.weather(seq[start:end]))
            spans.append([len(packets),prefix,length])
            packets.append(rain.packet(seq[begin:end]))
        row.update(option=list(option),language=names[option],local=asks,spans=spans,sequence=seq)
    return dict(plan=digest(PACT),image=IMAGE,examples=list(rain.TESTS),packets=packets,translations=rows)

def programs():
    ensure((BOOK/'transfer.json').is_file(),'first finish the verified thermal dialogues')
    return [((p/'rytmus.bin').read_bytes(),(p/'speaker.bin').read_bytes())
            for p in (BOOK/('%02d'%i) for i in range(8))]

def collect():
    ensure((kapka.FOLDER/'assessment.json').is_file(),'first check the three-byte trial')
    ensure(get(BUILD/'soutok'/'build.json')['sha256']==IMAGE,'expected firmware')
    plan=experiment(programs())
    OUT.mkdir(exist_ok=True,parents=True)
    save(OUT/'requests.json',plan)
    if (OUT/'receipt.json').exists():return
    with Node() as n:
        before=kapka.awake(n)
        if not (OUT/'start.json').exists():
            save(OUT/'start.json',dict(before=before,utc=now(),requests=digest(OUT/'requests.json')))
        for i,s in enumerate(plan['packets']):
            p=OUT/('%03d.json'%i)
            if p.exists():continue
            rec=kapka.ask(n,bytes.fromhex(s))
            save(p,rec)
        save(OUT/'receipt.json',dict(after=kapka.awake(n),utc=now(),retries=n.retries))

def raw_read(plan,native,san):
    before=get(OUT/'start.json')
    receipt=get(OUT/'receipt.json')
    ensure(before['before']['key']==receipt['after']['key']==kapka.identity(),'hardware')
    ensure(digest(OUT/'requests.json')==before['requests'],'different requests')
    last=before['utc']
    ensure(last>=get(kapka.FOLDER/'receipt.json')['utc'],'out of order')
    outputs=[]
    for i,s in enumerate(plan['packets']):
        r=get(OUT/('%03d.json'%i))
        ensure(last<=r['sent']<=r['until'] and r['request']==s,('order',i))
        outputs.append(bytes.fromhex(r['fields']))
        last=r['until']
    ensure(last<=receipt['utc'],'missing receipt')
    if native or san:kapka.arm(plan['packets'],b''.join(outputs),san)
    return outputs

def confirm(programs,plan,outputs,full=False):
    proof=rain.proof()
    for i,s in enumerate(plan['packets']):
        ensure(kapka.graph(s)==outputs[i],('complete packet',i))
    examples=[]
    for i,bits in enumerate(rain.TESTS):
        w=rain.weather(bits)
        ensure(rain.continuous(w,True)==outputs[i],'demonstration')
        d8=kapka.answers(outputs[i])
        words=rain.bezcasu.rozdel(bits,d8)
        examples.append(dict(key=plan['packets'][i],bits=bits,rain=w,d8=d8,words=words,
                           final=''.join(w[-1] for w in words)))
    checks=[]
    for r in plan['translations']:
        if not r['translated']:continue
        i=r['index']
        raw,speaker=programs[i]
        # Independent stone path. These desired outputs played no part
        # in choosing a word or feeding weather to the Lenovo.
        pond=rytmus.zacatek();moves=rytmus.precti(raw);answer=''
        for j,q in enumerate(r['local']):
            pond,bit=rytmus.zeptej(pond,moves,int(q))
            ensure(rain.pack(pond)==speaker[48+32*j:72+32*j],('stone state',i,j))
            if j>=66:ensure(speaker[42+32*j]==bit,('original answer',i,j))
            answer+=str(bit)
        ref=rain.continuous(rain.weather(r['sequence']),full)
        joined=bytearray()
        for packet,prefix,size in r['spans']:
            data=outputs[packet]
            if prefix:
                ensure(joined[-24:]==data[(prefix-1)*24:prefix*24],('overlap',i,packet))
            joined.extend(data[prefix*24:(prefix+size)*24])
        ensure(bytes(joined)==ref,('continued sequence',i))
        generated=rain.decode(r['option'],r['local'],kapka.answers(joined))
        ensure(generated[2:]==answer[2:],('behavior',i))
        checks.append(dict(index=i,option=r['option'],language=r['language'],days=len(ref)//24,
                           samples=len(generated)-2,held_out=len(generated)-66,joins=len(r['spans'])-1,
                           correct=generated[66:],trace=sha(ref)))
    entire=b''.join(outputs)
    return dict(proof=proof,examples=examples,transfers=checks,total=len(programs),translated=len(checks),
                samples=sum(t['samples'] for t in checks),held_out=sum(t['held_out'] for t in checks),
                joins=sum(t['joins'] for t in checks),days=sum(t['days'] for t in checks),
                queries=len(outputs),fields=len(entire)//24,sent=sum(len(s)//2 for s in plan['packets']),
                returned=len(entire),sha=sha(entire))

def verify(native=False,save_it=False,san=False,full=False):
    items=programs()
    plan=experiment(items)
    ensure(plan==get(OUT/'requests.json'),'changed instructions')
    result=confirm(items,plan,raw_read(plan,native,san),full)
    for row in result['examples']:
        p=OUT/(row['key']+'.dest')
        if save_it:write_new(p,bytes.fromhex(row['key']))
        ensure(p.read_bytes()==bytes.fromhex(row['key']),'example file')
    if save_it:save(OUT/'assessment.json',result)
    ensure(result==get(OUT/'assessment.json'),'replay')
    return result

def synthetic(full=False):
    # Artificial inputs, no hardware reads or writes.
    import language,random
    d=language.codebook(language.native(80329))
    programs=[]
    for law in range(8):
        r=random.Random(338200+law)
        bits=[r.randrange(2) for _ in range(162)]
        targets=language.target(law,bits)
        series=[v for pair in zip(bits[:66],targets[:66]) for v in pair]+bits[66:]
        speaker,pair,_,_=language.simulate(d,[1 if v else -1 for v in series])
        programs.append((b''.join(struct.pack('>I',d[k]) for k in pair),speaker))
    plan=experiment(programs)
    ensure([x.get('language') for x in plan['translations']]==list(range(8)),'translation of eight examples')
    ensure(rain.translate(programs[0][0][:4]*2,rain.options())[0] is None,'untranslatable rhythm')
    results=[kapka.graph(key) for key in plan['packets']]
    kapka.arm(plan['packets'],b''.join(results),True)
    result=confirm(programs,plan,results,full)
    ensure(result['held_out']==768 and result['samples']==1280,'training and withheld')
    changed=list(results)
    changed[1]=bytes([results[1][0]^1])+results[1][1:]
    try:confirm(programs,plan,changed)
    except ValueError as exc:ensure('complete packet' in str(exc),'wrong mutation')
    else:raise ValueError('missed a changed field')
    print('Výhradně umělá data, osm překladů a odmítnutí změněné hladiny v pořádku.')
    return result
if __name__=='__main__':
    args=sys.argv[1:]
    if '--demo' in args:r=synthetic('--full' in args)
    elif args==['--collect']:
        collect()
        r=verify(True,True,True,True)
    else:r=verify('--native' in args,full='--full' in args)
    print({k:v for k,v in r.items() if k not in ('proof','transfers')})
