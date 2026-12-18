"""Audit of the tabletop experiment. Forecast reconstruction deliberately
runs before the operator's data is opened. No hardware/network IO."""
from judge28 import *
from water import WEATHER,move_name
import subprocess as sp,tempfile
CONTROL=RESULTS/'lab-controls'
PRIVATE=ROOT/'soukrome'
DURATION={1:271,2:590,3:226}
def weather28d(seed):
    rng=Rand(seed,0,0x18471e85)
    seq=[]
    for _ in range(5):
        group=list(range(4));rng.shuffle(group)
        seq.extend(group)
    return seq
def encode_key(q):
    return ''.join('1' if (q>>i)&1 else '2' for i in range(4))
def imaged(word):
    return ''.join('?' if not v else str(v) for v in word)
def read_meeting(raw):
    ensure(len(raw)==264,'report size')
    head=struct.unpack_from('<6I',raw)
    rows=list(struct.iter_unpack('<II4B',raw[24:]))
    mode,n,edge,score,lead,valid=head
    ensure(mode in DURATION and n==(20 if mode==2 else 9) and valid==1,'length')
    ensure(not any(any(x) for x in rows[n:]),'unused rows')
    return head,rows[:n]
def physical_replay(sea,seed,mode,local,raw):
    head,rows=read_meeting(raw)
    m,n,edge,score,lead,valid=head
    ensure(m==mode and len(local)==40*DURATION[mode],'length')
    table=profiles(sea)
    ensure(len(table)==45 and table[91]==6,'inheritance')
    weather=[255]*9 if mode==1 else weather28d(seed) if mode==2 else [r[2] for r in rows]
    ensure([r[2] for r in rows]==weather,'weathers')
    if mode==3:
        ensure(all(0<=w<=3 for w in weather) and (edge,score,lead)==(91,0,0),'sender')
        moves=[2-decide(table,edge,w) for w in weather]
        ensure(rows==[(0,0,w,0,b,0) for w,b in zip(weather,moves)],'outward image')
        pulses=bytearray(len(local))
        for i,b in enumerate(moves):
            begin=400+960*i+320*(b-1)
            pulses[begin:begin+160]=bytes([1])*160
        return dict(image=imaged(moves),weather=weather),bytes(pulses)
    measures=[]
    offsets=[]
    for j in range(n):
        pos=400+1160*j
        first=sum(local[pos+320:pos+480])
        second=sum(local[pos+800:pos+960])
        diff=first-second
        hit1=1 if diff>0 else 2 if diff<0 else 0
        ensure(rows[j][:4]==(first,second,weather[j],hit1) and not rows[j][5],'thermometer')
        measures.append(hit1)
        offsets.append(diff)
    result=dict(received=imaged(measures),differences=offsets)
    if mode==2:
        def score_for(e):
            return sum(2-decide(table,e,w)==x for w,x in zip(weather[:12],measures[:12]))
        best=max(sorted(table),key=score_for)
        ensure(best==edge and score==score_for(best) and 0<lead<=5001000,'selection')
        future=[2-decide(table,edge,w) for w in weather[12:]]
        ensure([r[4] for r in rows]==[0]*12+future,'anticipation')
        result.update(weather=weather,guessed_rule=encode_key(table[edge]),forecast=imaged(future),
                      selected=edge,move=move_name(sea,edge),score=score,lead_us=lead)
    else:
        ensure((edge,score,lead)==(255,0,0) and not any(r[4] for r in rows),'listener')
    return result,bytes([1,0,0,0])*(len(local)//4)
def recheck_c(seed,mode,local,raw,pulses,exe):
    lottery=0
    if mode==3:
        lottery=262144+sum(r[2]<<(2*j) for j,r in enumerate(read_meeting(raw)[1]))
    def replay(case):
        samples_in=struct.pack('<%dH'%len(case),*case)
        return sp.check_output([exe,str(mode),str(seed),str(lottery)],input=samples_in)
    expected=raw[:16]+struct.pack('<I',5000000 if mode==2 else 0)+raw[20:]+pulses
    ensure(replay(local)==expected,'native decision trace')
    if mode==2:
        stop=400+12*1160
        changed=replay(local[:stop]+[150]*(len(local)-stop))
        result=read_meeting(changed[:264])
        ensure(changed[:24]==expected[:24] and [r[4] for r in result[1]]==
               [r[4] for r in read_meeting(expected[:264])[1]],'future altered sealed guess')
    return sha(expected)
def score28d(mode,d,record):
    operator=record['operator']
    committed=record['answers']
    ensure(len(committed)==(4 if mode==2 else 9) and set(committed)<=set('12?' if mode==3 else '12'),'answer format')
    same=lambda x,y:sum(a==b for a,b in zip(x,y) if a!='?')
    if mode==1:
        hits=same(committed,d['received'])
        out=dict(hits=hits,total=9,threshold=hits>=8)
    elif mode==2:
        expected=''.join(committed[w] for w in d['weather'])
        hits=same(expected[12:],d['forecast'])
        data=same(expected[12:],d['received'][12:])
        out=dict(hits=hits,total=8,sensor_hits=data,train_hits=same(expected[:12],d['received'][:12]),
                 exact_rule=committed==d['guessed_rule'],threshold=(hits==8 and data>=7))
    else:
        hits=same(committed,d['image'])
        out=dict(hits=hits,total=9,threshold=hits>=8)
    eligible=operator and record['followed'] and record['timing_ok']
    out.update(operator=operator,qualified=eligible,success=out['threshold'] if eligible else None)
    return out
def evaluate_d(p,exe=None):
    cfg=get(p/'request.json')
    report=get(p/'receipt.json')
    state=report['after']
    mode=cfg['b']
    ensure(cfg['image'] in ('river','soutok') and cfg['op']==137 and not cfg['payload'],'mode')
    ensure(cfg['notes']['plan']==digest(ROOT/'PLAN28D.md'),'plan')
    ensure(cfg['image_sha']==get(BUILD/cfg['image']/'build.json')['sha256'],'image')
    ensure(state['job']==cfg['job']==report['readback']['job'] and state['key']==cfg['before']['key'],'job')
    ensure(state['n']==DURATION[mode]*40 and not state['n2'] and state['kind']==6 and
           not (state['dual'] or state['flags'] or state['cut']) and state['late']<5000 and
           abs(state['elapsed']-DURATION[mode]-.1)<.01,'timing')
    x=samples(p,0)
    ensure(len(x)==state['n'],'samples')
    for core,pkg,_,_,_,s,h,stop,_ in x:
        ensure(core>>31 and not ((core|pkg)&0x15) and min(dts(core),dts(pkg))>=25 and
               not stop and min(s,h)>=125,'DTS')
    sea=int(cfg['notes']['shore'],16)
    ensure(sea==parse32((RESULTS/'evolution'/'census.bin').read_bytes())[1],'lineage')
    local=[row[5] for row in x]
    raw=(p/'meeting.bin').read_bytes()
    predictions,pulses=physical_replay(sea,cfg['a'],mode,local,raw)
    ensure(pulses==bytes(int(bool(row[3])) for row in x),'activity windows')
    if exe:recheck_c(cfg['a'],mode,local,raw,pulses,exe)
    answers=get(p/'answers.json')
    start=get(p/'start.json')
    timing=get(p/'timing.json')
    step=8 if mode==3 else 12
    expected=[10+j*(24 if mode==3 else 29)+k*step for j in range(20 if mode==2 else 9) for k in range(3)]
    ensure([x[0] for x in timing]==expected and len(timing)==answers['events'] and
           max(x[1] for x in timing)==answers['max_delay_ms'],'time sequence')
    ensure(cfg['utc']<=start['ack']<=answers['utc']<=report['utc'] and start['job']==cfg['job']==answers['job'],'commit before collection')
    ensure(answers['operator']==cfg['notes']['operator'],'type')
    ensure(answers['timing_ok']==(start['ack_ms']<100 and answers['max_delay_ms']<500 and
           answers['events']==(27 if mode!=2 else 60)),'operator pacing')
    if mode==1 or not answers['operator']:
        pre=get(p/'hidden.json')
        ensure(pre['answers']==answers['answers'] and start['ack']<=pre['utc']<=answers['utc'],'draw')
        ensure((datetime.datetime.fromisoformat(pre['utc'])-datetime.datetime.fromisoformat(start['ack'])).total_seconds()<10,'late draw')
    score=score28d(mode,predictions,answers)
    return dict(mode=mode,score=score,physical=predictions,joules=round(x[-1][2]/2**state['esu'],3),
                min_margin=min(min(dts(a[0]),dts(a[1])) for a in x),max_late_us=state['late'],
                seconds=state['elapsed'],meeting_sha=sha(raw))
def compile_d(d,san=False):
    exe=Path(d)/'human-replay'
    args=['clang','-O2','-Wall','-Wextra','-Werror','-Wno-unused-function','-Wno-unused-variable']
    if san:args+=['-fsanitize=address,undefined','-fno-omit-frame-pointer']
    sp.run([*args,str(ROOT/'replay28d.c'),'-o',str(exe)],check=True)
    return exe
def verify_controls(san=False):
    with tempfile.TemporaryDirectory() as d:
        exe=compile_d(d,san)
        out=[]
        for i in (1,2,3):
            p=CONTROL/str(i)
            verified=evaluate_d(p,exe)
            ensure(verified==get(p/'assessment.json') and not verified['score']['operator'],'control record')
            out.append(verified)
        return out
if __name__=='__main__':
    for record in verify_controls('--san' in sys.argv):print(record)
