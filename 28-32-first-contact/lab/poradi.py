"""Check the chain of 43 dual-core jobs between the two RAM readbacks.
This is a consistency check on recorded evidence, not a trusted clock."""
from bench import *
def verify_chain():
    vault=RESULTS/'old-water'
    start=get(vault/'seal.json')
    final=get(vault/'finish.json')
    t=start['utc'];before=start['after']
    at=start['after']['sent']
    sequence=[]
    key=before['key']
    summary=[]
    for category,n,op,kind in [('inquiry',16,133,4),('seasons',8,135,5),('old-water',16,147,7)]:
        for folder in ['qualification']+['%02d'%j for j in range(n)]:
            p=RESULTS/category/folder
            req=get(p/'request.json')
            rec=get(p/'receipt.json')
            ensure(req['image']=='river' and req['op']==op and not req['payload'],'fixed apparatus')
            ensure(t<=req['utc']<=rec['utc'],'clock sequence')
            for k in ('key','job','sent','returned','kind'):
                ensure(before[k]==req['before'][k],('job predecessor',p,k))
            after=rec['after']
            ensure(after['job']==req['job'] and after['kind']==kind and after['key']==key,'job continuity')
            ensure(after['sent']==after['returned']==before['sent']+17,'synchronization and measurement')
            if category=='old-water' and folder=='00':begun=req['utc']
            t=rec['utc'];before=after
            sequence.append(dict(stage=category,folder=folder,start=req['utc'],received=t,
                                 job=before['job'],completed=before['returned']))
        summary.append(dict(stage=category,jobs=n+1,until=t))
    ensure(len(sequence)==43 and t<=final['utc'],'trial count and end')
    for k in ('key','job','sent','returned','kind'):
        ensure(before[k]==final['after'][k],('last readback',k))
    for k in ('sha','alphabet_sha'):ensure(start[k]==final[k],'same archive at both ends')
    def elapsed(end):
        return round((datetime.datetime.fromisoformat(end)-
                      datetime.datetime.fromisoformat(start['utc'])).total_seconds(),3)
    return dict(image=hex(key),from_counter=at,to_counter=before['sent'],jobs=len(sequence),
                archived=start['utc'],main=begun,last=final['utc'],wait=elapsed(begun),
                same_after=elapsed(final['utc']),sha=start['sha'],summary=summary,records=sequence)
if __name__=='__main__':
    out=verify_chain()
    if '--save' in sys.argv:save(RESULTS/'old-water'/'chain.json',out)
    print({k:v for k,v in out.items() if k!='records'})
