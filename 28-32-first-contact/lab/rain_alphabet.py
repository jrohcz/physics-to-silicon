"""All phases, all finite pairs of nonempty B/F words for a single D8
observation at the very end. A search on the Mini, not a sensor test.
No bound on word length is assumed."""
import itertools,sys
from collections import Counter
from bench import RESULTS,ensure,save,get,sha
from rain_graph import graph
from language import expected
OUT=RESULTS/'rain'/'speech'

def minimize(arcs,y):
    # Mealy equivalence. We will not ask what the crest was *before*
    # the next nonempty input. Only future observed strings matter.
    classes=(0,)*len(arcs)
    while True:
        index={}
        signatures=[(y[a],y[b],classes[a],classes[b]) for a,b in arcs]
        refined=tuple(index.setdefault(key,len(index)) for key in signatures)
        if classes==refined:break
        classes=refined
    # Number in order of discovery with B always before F.
    todo=[0]
    known={classes[0]:0}
    model=[]
    for i in todo:
        row=[]
        for j in arcs[i]:
            if classes[j] not in known:
                known[classes[j]]=len(todo);todo.append(j)
            row.extend((known[classes[j]],y[j]))
        model.append(tuple(row))
    ensure(len(known)==len(index),'unreachable state')
    return tuple(model)

def catalogue():
    models={}
    full=bytearray()
    for ph in itertools.product(range(16),repeat=4):
        t,n,arcs,y=graph(ph)
        full.extend((t,n))
        # If today's answer only depends on the last two days, the
        # penultimate word can never be heard through two nonempty words.
        if t==16:
            g=minimize(arcs,y)
            models.setdefault(g,[]).append(''.join(format(a,'x') for a in ph))
    return models,sha(full)

def extended(g,v):
    # All effects of appending one letter to the transformation v.
    for i,x in ((0,'B'),(2,'F')):
        yield (tuple(g[j][i] for j in v),tuple(g[j][i+1] for j in v)),x

def all_words(g):
    start=tuple(range(len(g)))
    paths=[start];seen={start:''};actions={}
    for v in paths:
        for action,k in extended(g,v):
            follow,answers=action
            if follow not in seen:
                paths.append(follow);seen[follow]=seen[v]+k
            # A constant answer cannot implement either question.
            # A constant next state would erase the previous question
            # and prevent asking about it just one word later.
            if len(set(follow))>=2 and len(set(answers))==2:
                actions.setdefault(action,seen[v]+k)
    return actions

def same_length(g,target):
    # Iterate *sets* reachable at a fixed length until a set repeats.
    # This includes arbitrarily long synonyms for both words.
    start=tuple(range(len(g)))
    layer=frozenset([start]);seen=set()
    while layer not in seen:
        seen.add(layer)
        effects={x for v in layer for x,_ in extended(g,v)}
        if set(target)<=effects:return len(seen)
        layer=frozenset(f for f,o in effects)
    return None

def analyze(pair):
    t=(pair[0][0],pair[1][0])
    states={}
    todo=[]
    for a,b in ((0,0),(0,1),(1,0),(1,1)):
        k=t[b][t[a][0]]
        # Two histories sharing this state would have the same pair
        # of possible next answers. Every language requires four pairs.
        if k in states:return
        states[k]=(a,b);todo.append(k)
    table={}
    for k in todo:
        a,b=states[k]
        for x in (0,1):
            bit=pair[x][1][k]
            if table.setdefault((a,b,x),bit)!=bit:return
            v=t[x][k]
            if v in states:
                if states[v]!=(b,x):return
            else:
                states[v]=(b,x);todo.append(v)
    ids=[law for law in range(8) if all(expected(law,*h)==b for h,b in table.items())]
    if ids:
        ensure(len(ids)==1,'language collision')
        return ids[0],len(states)

def census():
    m,checksum=catalogue()
    accepted=[];n=0;counts=Counter()
    for g,ph in m.items():
        counts[len(g)]+=len(ph)
        if len(g)<4:continue
        moves=all_words(g)
        # Trying the very same effect twice cannot separate four histories.
        for pair in itertools.permutations(moves,2):
            n+=1
            r=analyze(pair)
            if r is not None:
                accepted.append(dict(phases=ph,law=r[0],states=r[1],
                       words=[moves[x] for x in pair],equal_length=same_length(g,pair)))
    return dict(full=65536,full_sha=checksum,extra=sum(counts.values()),distinct=len(m),
                sizes=[[k,counts[k]] for k in sorted(counts)],tested=n,
                phases=sorted({p for r in accepted for p in r['phases']}),
                laws=sorted({r['law'] for r in accepted}),solutions=accepted,
                same_length=sum(int(r['equal_length'] is not None) for r in accepted))


def c_census(data,san=False):
    """Repeat without quotienting states or discarding constant actions."""
    from register32 import compile_c
    import tempfile,subprocess
    from pathlib import Path
    with tempfile.TemporaryDirectory() as td:
        binary=Path(td)/'words'
        compile_c('rain_speech_test.c',binary,san)
        lines=subprocess.check_output([str(binary)],text=True).splitlines()
    result={k:int(v) for k,v in (row.split() for row in lines[:-1])}
    mask={p:0 for p in data['phases']}
    for r in data['solutions']:
        for p in r['phases']:mask[p]|=1<<r['law']
    ensure(result==mask and data['same_length']==0,'native search vs minimal machines')
    fields=lines[-1].split()
    return dict(masks=result,**{k:int(v) for k,v in zip(fields[::2],fields[1::2])})

def verify(native=False):
    real=census()
    ensure(real==get(OUT/'alphabet.json'),'word search changed')
    f=RESULTS/'rain'/'f'/'assessment.json'
    if f.is_file():ensure(get(f)['full_sha']==real['full_sha'],'different 32F sample')
    if native:ensure(get(OUT/'alphabet-c.json')==c_census(real),'repeat C check')
    return real

if __name__=='__main__':
    if '--save' in sys.argv:
        data=census()
        OUT.mkdir(exist_ok=True,parents=True)
        save(OUT/'alphabet.json',data)
    elif '--save-c' in sys.argv:
        data=get(OUT/'alphabet.json')
        native=c_census(data,'--san' in sys.argv)
        save(OUT/'alphabet-c.json',native)
        print(native)
    else:data=verify('--native' in sys.argv)
    print({k:v if k!='solutions' else len(v) for k,v in data.items()})
