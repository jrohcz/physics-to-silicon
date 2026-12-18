"""Two requests separated in real time. 125 presents only two past
 * events, 126 chooses one move from the resulting shared water state.
 * 127 is a diagnostic replacement of the surface at t=10. """
from find32 import *
from water import *
import random
P=RESULTS/'evolution'
def scenery(p=P):
    data=(p/'census.bin').read_bytes()
    coast=parse32(data)[1]
    ensure(coast,'no coast')
    return coast,get(p/'request.json')['job']
def run(path=P):
    sea,job=scenery(path)
    experiments=lesion_plan(sea)
    options=moves(sea)
    states=[from_sky(sea,j)[-1] for j in range(4)]
    out=dict(utc=now(),job=job,sea='%016x'%sea,events=[],lesions=[])
    with Node() as n:
        before=n.status(2)
        ensure(before['job']==job and label(before)=='coast','original search is not present')
        out['before']=before
        def ask(e,w):
            response,raw,meta=n.req(126,job,e)
            ensure(raw==encode(future(w,e)[-1]) and response==bit(w,e),('response differs',e))
            return dict(edge=e,answer=response,field=raw.hex(),clock=meta[0])
        def init(j):
            ack,raw,meta=n.req(125,job,j)
            ensure(ack==10 and raw==encode(states[j]),('start',j))
            return dict(history=j,utc=now(),field=raw.hex(),clock=meta[0])
        for j in [2,0,3,1]:
            event=init(j)
            t=time.monotonic_ns()
            seed=secrets.randbits(64)
            order=options[:]
            random.Random(seed).shuffle(order)
            # The order is not chosen until the acknowledgement is in.
            event.update(seed=seed,order_chosen_ns=time.monotonic_ns()-t,answers=[])
            for e in order:
                event['answers'].append(ask(e,states[j]))
            event['done']=now()
            out['events'].append(event)
            print('history',WEATHER[j],len(order),'edges',flush=True)
        for probe in experiments:
            original=init(probe['origin'])
            word=bytes.fromhex(probe['state'])
            ack,raw,meta=n.req(127,job,0,0,word)
            ensure(ack==10 and raw==word,'state substitution')
            answer=ask(probe['edge'],decode_field(sea,word))
            out['lesions'].append(dict(test=probe,original=original,installed=raw.hex(),reply=answer))
        out['after']=n.status(2)
        out['retries']=n.retries
        out['end']=now()
    save(path/'questions.json',out)
    verify(path)
def verify(path=P):
    sea,job=scenery(path)
    q=get(path/'questions.json')
    ensure(q['job']==q['before']['job']==q['after']['job']==job,'search retained')
    ensure(q['before']['key']==q['after']['key']==get(path/'request.json')['before']['key'],'same firmware')
    ensure(q['sea']=='%016x'%sea,'map key')
    options=moves(sea)
    states=[from_sky(sea,j)[-1] for j in range(4)]
    profile={e:0 for e in options}
    ensure([r['history'] for r in q['events']]==[2,0,3,1],'four distinct pasts')
    for r in q['events']:
        j=r['history']
        ensure(r['field']==encode(states[j]).hex(),'observed field')
        expected=options[:]
        random.Random(r['seed']).shuffle(expected)
        ensure([a['edge'] for a in r['answers']]==expected,'fresh edge order')
        for a in r['answers']:
            e=a['edge']
            ensure(a['field']==encode(future(states[j],e)[-1]).hex() and a['answer']==bit(states[j],e),'end of wave')
            profile[e]+=a['answer']<<j
    ensure(profile==outputs(sea) and len(set(profile.values()))==16,'device repertoire')
    plan=lesion_plan(sea)
    ensure(len(plan)==len(q['lesions']),'all interventions')
    for test,row in zip(plan,q['lesions']):
        ensure(row['test']==test and row['installed']==test['state'],'causal test')
        ensure(row['original']['field']==encode(states[test['origin']]).hex(),'before exchange')
        r=row['reply']
        ensure(r['answer']==test['result'] and r['field']==test['outcome'] and r['edge']==test['edge'],'causal response')
    print('raw water matches',4*len(options),len(plan),'interventions')
    print('transplants',Counter(len(r['locations']) for r in plan if 'locations' in r))
if __name__=='__main__':
    if '--live' in sys.argv:run()
    else:verify()
