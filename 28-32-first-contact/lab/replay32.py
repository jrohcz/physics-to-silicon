"""Replay both full and local checks of the physical search from files."""
from find32 import *
from water import *
import subprocess as sp,tempfile
def run_arm(want):
    with tempfile.TemporaryDirectory() as d:
        exe=Path(d)/'search'
        sp.run(['clang','-O3','-Wall','-Wextra','-Werror','-std=c11',str(ROOT/'search.c'),'-o',str(exe)],check=True)
        started=time.monotonic()
        result=sp.check_output([exe])
        print('native',len(result),sha(result),'seconds',round(time.monotonic()-started,2),flush=True)
        ensure(result==want,'native replay disagrees')
def check(p,full=False,archive=False):
    data=(p/'census.bin').read_bytes()
    ensure(get(p/'search.json')==json.loads(json.dumps(dict(sha=sha(data),**describe32(data)))),'census summary')
    cfg=get(p/'request.json')
    ensure(cfg['notes']['plan32']==digest(ROOT/'PLAN32.md') and cfg['op']==123 and not cfg['payload'],'fixed search')
    post=get(p/'receipt.json')['after']
    ensure(post['job']==cfg['job'] and post['n']==49152 and not post['n2'] and not any(post[k] for k in ('cut','flags')),'end of search')
    trace=samples(p)
    ensure(len(trace)==49152 and all(t[3]==128 and not t[7] for t in trace),'search measurements')
    groups,coast,i,when,diary=parse32(data)
    for k,g in enumerate(groups):
        for j,r in enumerate(g):
            ensure(r['origin']==groups[0][j]['origin'] and r['seed']==(0x3200c311+0x9e3779b9*j)&0xffffffff,'paired')
            for name in ['origin','best','final']+(['first'] if r['first'] else []):
                sea=r[name]
                ensure(bin(sea).count('1')==49 and all(sea&(1<<k) for k in LOCKED),'fixed stones')
            ensure((r['best_score']//4096==16)==bool(r['first']),'first map')
            ensure(0<=r['best_at']<=STEPS and r['best_score']>=r['start_score'],'best')
            ensure(0<=r['accepted']<=STEPS and (k==0 or r['accepted']==STEPS),'moves')
            if full:ensure(score(outputs(r['best']))==r['best_score'],'independent scalar best')
    if not coast:return {}
    start=groups[0][i]['origin']
    sea=start
    for edge in diary[:when]:
        next_coast=shift(sea,edge%128)
        if edge<128:sea=next_coast
    ensure(sea==coast,'path')
    ensure(score(outputs(start))==groups[0][i]['start_score'],'first start score')
    summary=probe_summary(coast)
    summary.update(min_margin=min(min(dts(x[0]),dts(x[1])) for x in trace),max_late=max(x[4] for x in trace),
                   start_score=score(outputs(start)),full_score=score(outputs(coast)))
    ensure(len(set(summary['profiles'].values()))==16,'all responses')
    if archive:save(p/'scalar.json',summary)
    print('scalar',hex(sea),'edges',summary['n'],'functions',len(set(summary['profiles'].values())),
          'binary separating probes',summary['binary_separating'],flush=True)
    return summary
if __name__=='__main__':
    p=RESULTS/'evolution'
    if '--native' in sys.argv:run_arm((p/'census.bin').read_bytes())
    check(p,'--all' in sys.argv,'--save' in sys.argv)
