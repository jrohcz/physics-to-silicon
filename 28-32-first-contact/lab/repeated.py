"""32D. Prove the closure independently and replay every logged visit."""
from marbles import *
import vlny
AGAIN=RESULTS/'again'
SPAN=4012472
def find_first(sea):
    # The first sieve considers all four initial phases for every history.
    # Closure checks on the surviving words are ordinary scalar updates.
    tried=0;survived=0
    for depth,delay,vector in fields(sea,(26,91),memory_phases(sea)):
        if delay==3:first=vector
        if delay!=7:continue
        for word,(a,b) in enumerate(zip(first,vector)):
            tried+=1
            if a not in VOCAB or b not in VOCAB:continue
            u,v=VOCAB[a],VOCAB[b]
            if len({(u>>j&1,v>>j&1) for j in range(4)})!=4:continue
            survived+=1
            actions=[91 if t=='1' else 26 for t in format(word,'0%db'%depth)]
            fits=True
            for j in range(4):
                states=[stop_field(sea,j,REL,55)[-1]]
                for s in states:
                    path=trace(s,actions,7)
                    if ((path[-5][59]==1)!=(u>>j&1) or (path[-1][59]==1)!=(v>>j&1)):
                        fits=False;break
                    for target in (tick(s),path[-1]):
                        if target not in states:states.append(target)
                if not fits:break
            if fits:return depth,word,tried,survived
    raise ValueError('no repeatable reading')
def closure():
    graph=vlny.dukaz()
    answer=[]
    origin=[];fields_=[]
    for j,key in enumerate(WEATHER):
        pair,states,edges=graph[key]
        start=len(answer);origin.append(start)
        for state,(wait,read) in zip(states,edges):
            fields_.append(state)
            answer.append(dict(state=observed(state),owner=j,wait=start+wait,read=start+read,reply=int(pair,2)))
    return answer,origin,fields_
def terminal_words(sea,states):
    # The 44 simultaneous replicas double at every left/down choice.
    # Use one Python integer per bit of phase and cell across all replicas.
    size=len(states)
    groups=[sum(1<<i for i,a in enumerate(closure()[0]) if a['owner']==j) for j in range(4)]
    z=binary_worlds(states)
    for k in range(13):z,wet=fork(z,sea,27,26,35,size<<k)
    for _ in range(5):z=advance_cells(z,wet)
    fronts=z[0][MOUTH]&~z[1][MOUTH]
    blob=fronts.to_bytes(size*1024,'little')
    choices=[]
    for pos in reversed_codes(13):
        offset=pos*size
        n=offset//8
        visible=(int.from_bytes(blob[n:n+7],'little')>>(offset%8))&((1<<size)-1)
        m=0
        for j,g in enumerate(groups):
            if (visible&g)==g:m|=1<<j
            elif visible&g:m=16;break
        choices.append(m)
    return bytes(choices)
def check_proof(d):
    sea,_=scenery()
    ensure(len(d)==SPAN,'proof size')
    magic,width,word,n,lo,hi,run,seed,ticks,tried,capped=struct.unpack_from('<8IQ2I',d)
    ensure((magic,lo,hi,run,capped)==(0x32304452,26,91,250000,0) and seed,'search')
    first=find_first(sea)
    ensure(first[:3]==(width,word,tried),'first closed word')
    operations=format(word,'0%db'%width).replace('0','L').replace('1','D')
    ensure(operations==vlny.SLOVO,'independent rule')
    graph,starts,fields_=closure()
    ensure(len(graph)==n==len(set(fields_)),'closure cardinality')
    end=184+128*32
    for i,rec in enumerate(graph):
        expected=encode(fields_[i])+struct.pack('<4BI',rec['owner'],rec['wait'],rec['read'],rec['reply'],0)
        ensure(d[184+i*32:184+i*32+32]==expected,('transition',i))
    ensure(not any(d[184+n*32:end]),'unused graph records')
    final=terminal_words(sea,fields_)
    ensure(d[end:end+8192]==final,'final questions')
    counts=[final.count(i) for i in range(17)]
    selected=[final.index(i) for i in range(16)]
    ensure(struct.unpack_from('<34I',d,48)==(*counts,*selected,0),'final repertoire')
    # Every idle trajectory of up to 255 steps, built from the independent graph.
    jumps=[]
    for i in range(n):
        chain=[i]
        while len(chain)<256:chain.append(graph[chain[-1]]['wait'])
        jumps.append(chain)
    rng=seed
    seen=set()
    errs=0
    loops=0
    gap_counts=[0]*256
    for j in range(4):
        pos=end+8192+4*j*run
        node=starts[j]
        for gap,before,after,answer in struct.iter_unpack('<4B',d[pos:pos+4*run]):
            rng^=(rng<<13)&0xffffffff
            rng^=rng>>17
            rng^=(rng<<5)&0xffffffff
            idx=jumps[node][rng&255]
            node=graph[idx]['read']
            errs+=int((rng&255,idx,node,graph[idx]['reply'])!=(gap,before,after,answer))
            gap_counts[gap]+=1
            seen.add(idx);seen.add(node)
            loops+=gap+2*width+7
    ensure(loops==ticks,'counted evolution')
    return dict(word=operations,tried=tried,candidates=first[-1],states=n,arcs=2*n,
                answers={key:format(graph[s]['reply'],'02b') for key,s in zip(WEATHER,starts)},
                classes=[sum(node['owner']==j for node in graph) for j in range(4)],
                terminal_counts=counts,terminal_words=selected,
                ticks=ticks,trials=4*run,errors=errs,touched=len(seen),immediate=gap_counts[0],
                gaps=sum(v>0 for v in gap_counts),sha=sha(d),graph=graph)
def native(seed,san=False):
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/'cycle'
        args=['clang','-O2' if san else '-O3','-Wall','-Wextra','-Werror','-Wno-unused-function']
        if san:args+=['-fsanitize=address,undefined','-fno-omit-frame-pointer']
        sp.run([*args,str(ROOT/'repeat_proof.c'),'-o',str(path)],check=True)
        return sp.check_output([path,str(seed)])
def live(p=AGAIN):
    with Node() as n:
        v,(volume,card,stage)=board(n)
        ensure(volume==get(FOREVER/'hardware.json')['job'] and stage!=1,'vocabulary')
        p.mkdir(exist_ok=True,parents=True)
        if not (p/'request.json').exists():
            save(p/'request.json',dict(utc=now(),before=v,job=ticket({volume,card,v['job']}),
                plan=digest(ROOT/'PLAN32D.md'),from32=volume))
        cfg=get(p/'request.json')
        if not (p/'receipt.json').exists():
            code,raw,meta=n.req(149,cfg['job'],v['key'],attempts=1,timeout=60)
            ensure(code==SPAN and not raw,('closure proof',code))
            a=n.read(cfg['job'],0,SPAN,150)
            ensure(n.read(cfg['job'],0,SPAN,150)==a,'repeat archive')
            write_new(p/'m92p.z',zlib.compress(a,8))
            save(p/'receipt.json',dict(utc=now(),after=n.status(),job=cfg['job'],sha=sha(a),
                 cycles=meta[0],ns=meta[1],nj=meta[2],retries=n.retries))
    outcome=verify(p,True,True)
    ensure(outcome['errors']==0,'errors in repeated readings')
    return outcome
def verify(p=AGAIN,recompile=False,write=False):
    cfg=get(p/'request.json');post=get(p/'receipt.json')
    ensure(cfg['plan']==digest(ROOT/'PLAN32D.md') and cfg['from32']==get(FOREVER/'hardware.json')['job'],'plan')
    ensure(post['job']==cfg['job'] and cfg['before']['key']==post['after']['key']==get(BUILD/'river'/'build.json')['key'],'device')
    data=zlib.decompress((p/'m92p.z').read_bytes())
    ensure(sha(data)==post['sha'],'trial bytes')
    if recompile:ensure(native(struct.unpack_from('<I',data,28)[0])==data,'native million')
    result=check_proof(data)
    if write:save(p/'assessment.json',result)
    ensure(result==get(p/'assessment.json'),'repeated certificate')
    return result
def brief_again(result):
    return {k:v for k,v in result.items() if k not in ('graph','terminal_words','terminal_counts')}
if __name__=='__main__':
    if '--live' in sys.argv:report=live()
    elif '--offline' in sys.argv:report=check_proof(native(483111,'--san' in sys.argv))
    else:report=verify(recompile='--native' in sys.argv)
    print(brief_again(report))
