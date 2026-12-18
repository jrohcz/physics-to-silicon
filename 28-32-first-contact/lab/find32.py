from bench import *
from collections import Counter
import math
COUNT=128
STEPS=16384
SIZE=40976
BRANCH=['selection','drift','redraw']
KEYS='origin best first final checksum seed start_score best_score first_at best_at accepted'.split()
def parse32(data):
    ensure(len(data)==SIZE,'size E32')
    families=[dict(zip(KEYS,row)) for row in struct.iter_unpack('<5Q6I',data[:COUNT*3*64])]
    groups=[families[k::3] for k in range(3)]
    choice,i,when=struct.unpack_from('<QII',data,COUNT*3*64)
    log=data[-STEPS:]
    return groups,choice,i,when,log
def describe32(data):
    groups,choice,i,when,log=parse32(data)
    result={'shore':'%016x'%choice,'family':i,'step':when,'branches':{}}
    wins=[]
    for k,g in enumerate(groups):
        hist=Counter(r['best_score']//4096 for r in g)
        wins.append({j for j,r in enumerate(g) if r['first']})
        result['branches'][BRANCH[k]]={'best':dict(sorted(hist.items())),'full':len(wins[-1])}
    result['tests']={}
    for k in [1,2]:
        yes,no=len(wins[0]-wins[k]),len(wins[k]-wins[0])
        p=sum(math.comb(yes+no,j) for j in range(yes,yes+no+1))/2**(yes+no)
        result['tests'][BRANCH[k]]=dict(yes=yes,no=no,p=p)
    if choice:
        ensure(i==min(wins[0]) and choice==groups[0][i]['first'] and when==groups[0][i]['first_at'],'selection')
        result['accepted_moves']=sum(z<128 for z in log[:when])
        result['initial']='%016x'%groups[0][i]['origin']
    return result
def run(path,resume=False):
    with Node() as n:
        if not resume:
            before=n.status(2)
            ensure(label(before)=='coast','dedicated E32')
            n.run(path,123,before['key'],0,b'',245.77,
                  dict(type='evolution',plan32=digest(ROOT/'PLAN32.md'),ticks='5ms; 128 proposals/tick'))
        elif not (path/'receipt.json').exists():n.collect(path)
        v=get(path/'receipt.json')['after']
        ensure(v['n']==3*COUNT*STEPS//128 and v['kind']==2,'incomplete')
        data=n.read(v['job'],0,SIZE,124)
        ensure(data==n.read(v['job'],0,SIZE,124),'read twice')
        write_new(path/'census.bin',data)
        res=describe32(data)
        print(res,flush=True)
        save(path/'search.json',dict(sha=sha(data),**res))
if __name__=='__main__':run(RESULTS/'evolution','--resume' in sys.argv)
