"""Can ordinary rain express the *actual* first measured error?
All calculations in this module run locally. See DODATEK32H.md."""
from bench import *
from register32 import compile_c
from functools import lru_cache
import dest,rytmus,subprocess,tempfile
OUT=RESULTS/'rain'/'echo'
PLAN=ROOT/'DODATEK32H.md'
BOOK=RESULTS/'language'
def rhythm(k=0):
    return (BOOK/('%02d'%k)/'rytmus.bin').read_bytes()

def reduced(raw):
    # The next two possible answers witness the four distinguishable
    # classes. We check that the future classes really are well-defined.
    code=rytmus.precti(raw)
    states=[rytmus.zacatek()]
    colors=[];edges=[]
    for p in states:
        row=[];c=0
        for bit in (0,1):
            t,y=rytmus.zeptej(p,code,bit)
            if t not in states:states.append(t)
            c=c*2+y;row.append(states.index(t))
        colors.append(c);edges.append(row)
        ensure(len(states)<=128,'unexpectedly long closure')
    t={}
    for c,row in zip(colors,edges):
        to=[colors[i] for i in row]
        ensure(t.setdefault(c,to)==to,'ambiguous reduction')
    key=str(colors[0])+''.join(str(v) for i in range(4) for v in t[i])
    ensure({t[t[colors[0]][x]][y] for x in (0,1) for y in (0,1)}==set(range(4)),'prefixes')
    return dict(raw=raw.hex(),key=key,colors=colors,edges=edges,
                next=[t[i] for i in range(4)],initial=colors[0])

@lru_cache(maxsize=64)
def weather_graph(code):
    ponds=[dest.KLID];letters=[[],[]];starts=['']
    for i,w in enumerate(ponds):
        for x in (0,1):
            f=dest.den(w,code,x)
            if f not in ponds:ponds.append(f);starts.append(starts[i]+'BF'[x])
            letters[x].append(ponds.index(f))
    # BFS over actions; an action remembers its shortest nonempty word.
    names={};words=[]
    def add(f,w):
        if f not in names:names[f]=w;words.append(f)
    for x in (0,1):add(tuple(letters[x]),'BF'[x])
    for f in words:
        for x in (0,1):add(tuple(letters[x][v] for v in f),names[f]+'BF'[x])
    return ponds,starts,words,list(names.values())

def sites(mask):
    return [chr(65+i%8)+str(i//8+1) for i in range(64) if mask>>i&1]

def check_line(line,model):
    key,ia,ib,h,s,t=line.split()
    a,b,start=int(ia),int(ib),int(h)
    ponds,starts,all_maps,names=weather_graph(key)
    target=model['next']
    actions=[all_maps[a],all_maps[b]]
    go=lambda p,x:(actions[x][p[0]],target[p[1]][x])
    q=[(max(start,0),model['initial'])]
    if start==-1:
        for _ in range(2):q=[go(st,x) for st in q for x in (0,1)]
    found={}
    for v,c in q:
        for x in (0,1):
            end=go((v,c),x)
            if end not in q:q.append(end)
            bit=(c>>(1-x))&1
            ensure(found.setdefault(end[0],bit)==bit,'single-site read impossible')
    ensure(len(q)==len(set(x[0] for x in q)),'same water, two meanings')
    # Evaluate every wet site from its own column in the water records.
    loc=[]
    for reverse in (0,1):
        m=sum(1<<j for j in range(64) if dest.KLID[j]==0 and
              all(int(ponds[v][j]==1)==(y^reverse) for v,y in found.items()))
        loc.append(m)
    ensure(loc==[int(s,16),int(t,16)] and any(loc),'different observation')
    return dict(phase=key,zero=names[a],one=names[b],
                preparation=starts[max(start,0)],skip=2 if start==-1 else 0,
                crest=sites(loc[0]),absence=sites(loc[1]))

def read(text,model):
    lines=text.splitlines()
    items=lines[-1].split()
    counts={k:int(v) for k,v in zip(items[::2],items[1::2])}
    rows=[check_line(s,model) for s in lines[:-1]]
    return counts,rows

def native(san=False):
    with tempfile.TemporaryDirectory() as d:
        binary=Path(d)/'colors'
        compile_c('rain_limit.c',binary,san)
        texts=[]
        for i in (0,3,5):
            f=[str(binary),reduced(rhythm(i))['key']]
            if i:f.append('control')
            texts.append(subprocess.check_output(f))
    return texts
def run(save_it=False,recompile=False,san=False):
    if save_it:OUT.mkdir(exist_ok=True,parents=True)
    data=native(san) if save_it or recompile else None
    tests=[]
    for j,k in enumerate((0,3,5)):
        p=OUT/('search-%02d.txt'%k)
        if save_it:write_new(p,data[j])
        text=p.read_bytes()
        if data:ensure(data[j]==text,'new enumeration changed')
        model=reduced(rhythm(k))
        figures,rows=read(text.decode(),model)
        if k:
            pair=('B','BFF') if k==5 else ('BFF','B')
            ensure(any((r['zero'],r['one'])==pair and 'D8' in r['crest'] and
                       not r['preparation'] and r['skip']==2 for r in rows),'missing positive control')
            tests.append(dict(index=k,model=model,words=list(pair),counts=figures,sha=sha(text)))
        else:
            main=dict(plan=digest(PLAN),model=model,sha=sha(text),counts=figures,candidates=rows)
            ensure(figures['pairs']==get(RESULTS/'rain'/'speech'/'alphabet-c.json')['pairs'],'wrong atlas')
            ensure(figures['phases']==65536,'incomplete')
            by_kind={}
            for tag,group in [('cold',[r for r in rows if not r['preparation'] and r['skip']==0]),
                              ('cold_after_two',[r for r in rows if r['skip']==2]),
                              ('prepared',[r for r in rows if r['preparation']])]:
                by_kind[tag]=dict(total=len(group),phases=len({r['phase'] for r in group}),
                    direct=sum(bool(r['crest']) for r in group),
                    d8=sum('D8' in r['crest']+r['absence'] for r in group))
            cold=[r for r in rows if not r['preparation'] and r['skip']==0]
            key=lambda r:(len(r['zero'])+len(r['one']),max(len(r['zero']),len(r['one'])),
                           r['phase'],r['zero'],r['one'])
            best=min(cold,key=key)
            main.update(by_kind=by_kind,best=best,shortest=sum(key(r)[:1]==key(best)[:1] for r in cold))
    main['controls']=tests
    p=OUT/'search.json'
    if save_it:save(p,main)
    ensure(get(p)==main,'changed search')
    return main
if __name__=='__main__':
    args=sys.argv[1:]
    r=run('--save' in args,'--native' in args or '--san' in args,'--san' in args)
    print({k:v for k,v in r.items() if k not in ('candidates','controls')})
