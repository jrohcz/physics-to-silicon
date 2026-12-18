"""Only after rebuilding the selection from training data and evaluating
the sealed histories does this verifier load the visitor's target law."""
from eclipse import *
from judge28 import Rand,check_work,accuracy,check_log,hit,stats
import math
@lru_cache(maxsize=32)
def programs_e(sea,alphabet):
    vocab=words_on_device(alphabet)
    phases=memory_phases(sea)+[blank(sea)]
    return {word:[trace(state,program(vocab,word),vocab['delay'])[-1] for state in phases]
            for word in vocab['words']}
def winds_e(seed,part,count):
    rng=Rand(seed,part,0x195d2eb7)
    values=[]
    for j in range(count//8):
        v=[0,1,2,3]*2;rng.shuffle(v)
        values.extend(v)
    return values
def learn_e(sea,alphabet,seed,part,count,local):
    rng=Rand(seed,part,0x55861d93)
    table=programs_e(sea,alphabet)
    wind=winds_e(seed,part,count)
    order=sorted(table)
    rng.shuffle(order)
    selected=None
    top=-1
    log=[]
    for word in order[:count//8]:
        score=0
        for _ in range(8):
            t=len(log)
            age=rng.rand(4)
            act=int(table[word][4*wind[t]+age][59]==1)
            score+=int(local[t]>0)
            log.append((word,wind[t],age,local[t],act,score,0))
        if score>top:selected,top=word,score
    return selected,top,log
def reconstruct_e(sea,alphabet,seed,index,local,prior,record,check_time=True):
    n,block,valid,pad=struct.unpack_from('<4I',record)
    ensure((n,block,valid,pad)==(64 if index==16 else 256,index,1,0) and n==len(local),'training header')
    ensure(len(record)==3904 and not any(record[832+12*n:]),'training length')
    rows=list(struct.iter_unpack('<HBBiBBH',record[832:832+12*n]))
    total=n//2
    outcomes=[]
    for arm in (0,1):
        region=slice(arm*total,(arm+1)*total)
        word,score,choices=learn_e(sea,alphabet,seed,arm,total,local[region])
        ensure(choices==rows[region],('coastal selection',index,arm))
        offset=16+arm*408
        actual,reported,committed,read,answers,pad=struct.unpack_from('<6I',record,offset)
        ensure((actual,reported,pad)==(word,score,0),'selected intervention')
        if check_time:
            target=(arm+1)*total*1200000
            ensure(target<=committed<=read<target+5000,('late answer',target,committed,read))
        # Open the matching group only after the learner's word is fixed.
        group=identify(prior,sea)[index*2+arm]
        fields=programs_e(sea,alphabet)[word]
        seen=fields[:16]
        ensure(all(len({w[59]==1 for w in seen[t:t+4]})==1 for t in range(0,16,4)),'phase independence')
        expected=b''.join(encode(fields[k]) for k in group)
        ensure(record[offset+24:offset+408]==expected,'old response surface')
        ensure(answers==sum(int(fields[k][59]==1)<<j for j,k in enumerate(group)),'archived mouth')
        mask=sum(int(fields[i*4][59]==1)<<i for i in range(4))
        outcomes.append(dict(word=word,score=score,mask=mask,answers=answers,group=group,
                             erased=int(fields[16][59]==1),commit_us=committed,read_us=read))
    return outcomes,rows
def verify_archive(p=ARCHIVE):
    cfg=get(p/'seal-request.json');seal=get(p/'seal.json')
    wet=(p/'prior.bin').read_bytes()
    alphabet=(p/'alphabet.bin').read_bytes()
    sea,_=scenery()
    ensure(cfg['plan']==digest(ROOT/'PLAN28E.md') and int(cfg['terrain'],16)==sea,'plan and coast')
    ensure(cfg['job']==seal['job'] and cfg['before']['key']==seal['after']['key']==get(BUILD/'river'/'build.json')['key'],'identity')
    volume=get(FOREVER/'hardware.json')
    ensure(cfg['from32']==volume['job'],'lineage')
    match_alphabet(alphabet,volume['summary'])
    ensure(seal['sha']==sha(wet) and sha(alphabet)==seal['alphabet_sha'],'archive hash')
    ensure(cfg['utc']<=seal['utc'] and len(identify(wet,sea))==seal['groups']==34,'archive completeness')
    return wet,alphabet,sea
def evaluate_e(p):
    cfg,v=check_log(p)
    ensure(cfg['notes']['plan']==digest(ROOT/'PLAN28E.md') and not cfg['payload'],'fixed 28E')
    ensure(cfg['op']==147 and v['kind']==7 and cfg['b'] in (0,1),'late weather')
    prior,alphabet,sea=verify_archive()
    seal=get(ARCHIVE/'seal.json')
    ensure(cfg['utc']>seal['utc'] and cfg['before']['key']==seal['after']['key'],'archive precedes visitor')
    ensure(cfg['notes']['prior']==sha(prior) and cfg['notes']['alphabet']==sha(alphabet),'prior')
    index=16 if cfg['b'] else int(p.name)
    n=64 if index==16 else 256
    x=samples(p,0)
    ensure(len(x)==n*48,'samples')
    local=[hit(x,t+27,5) for t in range(0,len(x),48)]
    choices,rows=reconstruct_e(sea,alphabet,cfg['a'],index,local,prior,(p/'lessons.bin').read_bytes())
    # Everything above can be reproduced without the external law or logs.
    sky=(p/'judge.bin').read_bytes()
    count,idx,law,first,valid,pad=struct.unpack_from('<6I',sky)
    ensure((count,idx,valid,pad)==(n,index,1,0) and law<16 and first<2,'outside')
    ensure(len(sky)==2072 and not any(sky[24+8*n:]),'sky length')
    y=samples(p,1)
    ensure(len(y)==len(x),'other observer')
    weather=list(struct.iter_unpack('<4Bi',sky[24:24+8*n]))
    inputs=[];replies=[];observations=[]
    for i,day in enumerate(rows):
        offset=i*48
        remote=hit(y,offset+3,5)
        arm=i//(n//2)
        word,w,age,received,early,score,pad=day
        wind,empty,role,act,d=weather[i]
        live=int(arm!=first)
        ensure((w,255,live,remote)==(wind,empty,role,d) and act in (0,1),'sky observation')
        if live:ensure(act==int((d>0)==((law>>w)&1)),'contingent response')
        check_work(x,offset,early)
        check_work(y,offset+24,act)
        ensure(not any(t[3] for t in x[offset+24:offset+48]+y[offset:offset+24]),'resting listener')
        inputs.append(early);replies.append(act);observations.append(d)
    entry=dict(index=index,law=law,first=first,from_shore=accuracy(inputs,observations),
               from_sky=accuracy(replies,local),min_margin=min(dts(r[0]) for s in (x,y) for r in s),
               max_delay_us=max(v['late'],v['late2']),joules=round(x[-1][2]/2**v['esu'],4),seconds=v['elapsed'])
    for j,c in enumerate(choices):
        active=(first!=j)
        total=sum(replies[j*n//2:(j+1)*n//2])
        if not active:ensure(total==n//4,'sham balance')
        truth=sum(((law>>(k//4))&1)<<i for i,k in enumerate(c.pop('group')))
        c['hits']=16-bin(truth^c['answers']).count('1')
        c['blank_hits']=16-bin(truth^(65535*c['erased'])).count('1')
        c['exact']=int(c['mask']==law)
        ensure((c['hits']==16)==bool(c['exact']),'coverage')
        c['early_replies']=total
        entry['live' if active else 'sham']=c
    return entry
def stats_e(rows):
    n=len(rows)*16
    def sums(key):
        return [sum(r[arm][key] for r in rows) for arm in ('live','sham')]
    a,b=sums('hits');exact=sums('exact')
    pos=sum(r['live']['exact']>r['sham']['exact'] for r in rows)
    neg=sum(r['live']['exact']<r['sham']['exact'] for r in rows)
    p=sum(math.comb(pos+neg,j) for j in range(pos,pos+neg+1))/2**(pos+neg)
    other=[r for r in rows if r['law'] not in (0,15)]
    return dict(blocks=len(rows),n=n,hits=[a,b],rates=[a/n,b/n],exact=exact,
                nonconstant_hits=[sum(r[key]['hits'] for r in other) for key in ('live','sham')],
                nonconstant_n=len(other)*16,blank_hits=sums('blank_hits'),paired=[pos,neg],p=p,
                passed=len(rows)==16 and exact[0]>=11 and p<.025 and a>=224 and .4<=b/n<=.6 and (a-b)/n>.30)
def batch_e():
    prior,alphabet,sea=verify_archive()
    start=get(ARCHIVE/'seal.json');end=get(ARCHIVE/'finish.json')
    ensure(start['sha']==end['sha'] and start['alphabet_sha']==end['alphabet_sha'],'preservation')
    rows=[];prev=start['utc']
    for i in range(16):
        p=ARCHIVE/('%02d'%i)
        cfg=get(p/'request.json')
        ensure(prev<=cfg['utc'] and cfg['before']['key']==end['after']['key'],'history order')
        prev=get(p/'receipt.json')['utc']
        r=evaluate_e(p)
        ensure(r==get(p/'assessment.json') and i==r['index'],'assessment')
        rows.append(r)
    ensure(end['utc']>=prev and sum(r['first'] for r in rows)==8 and
           sorted(r['law'] for r in rows)==list(range(16)),'timing and order')
    time0=datetime.datetime.fromisoformat(start['utc'])
    time1=datetime.datetime.fromisoformat(get(ARCHIVE/'00'/'request.json')['utc'])
    return dict(result=stats_e(rows),seconds_before_main=(time1-time0).total_seconds(),records=rows)
def compile_e(folder,san=False):
    exe=Path(folder)/'replay'
    args=['clang','-O2' if san else '-O3','-Wall','-Wextra','-Werror','-Wno-unused-function']
    if san:args+=['-fsanitize=address,undefined','-fno-omit-frame-pointer']
    sp.run([*args,str(ROOT/'replay28e.c'),'-o',str(exe)],check=True)
    return exe
def replay_study(exe,seed,index,alphabet,prior,seq,raw):
    def replay(water):
        return sp.check_output([exe,str(seed),str(index)],
             input=alphabet+water+struct.pack('<%di'%len(seq),*seq))
    expected=bytearray(raw)
    for i in (24,432):expected[i:i+8]=bytes(8)
    observed=replay(prior)
    ensure(expected==observed,'thermal-only replay')
    empty=replay(bytes(len(prior)))
    ensure(empty[832:]==observed[832:],'archive changed training')
    for offset in (16,424):
        ensure(empty[offset:offset+8]==observed[offset:offset+8],'archive changed choice')
        answers=struct.unpack_from('<I',empty,offset+16)[0]
        ensure(answers in (0,65535),'blank water can only give a constant')
    return dict(sha=sha(observed),blank=sha(empty))
def replay_all_e(san=False,partial=False):
    prior,alphabet,sea=verify_archive()
    out={}
    with tempfile.TemporaryDirectory() as d:
        exe=compile_e(d,san)
        for j in [16]+list(range(16)):
            p=ARCHIVE/('qualification' if j==16 else '%02d'%j)
            if partial and not (p/'assessment.json').exists():continue
            seed=get(p/'request.json')['a']
            x=samples(p,0)
            seq=[hit(x,t+27,5) for t in range(0,len(x),48)]
            out[p.name]=replay_study(exe,seed,j,alphabet,prior,seq,(p/'lessons.bin').read_bytes())
    return out
if __name__=='__main__':
    if '--full' in sys.argv:
        report=batch_e()
        print(report['result'],report['seconds_before_main'])
        checked=replay_all_e('--san' in sys.argv)
        if '--save' in sys.argv:
            save(ARCHIVE/'series.json',report)
            save(ARCHIVE/'climate-replay.json',checked)
    elif '--partial' in sys.argv:
        rows=[get(p) for p in sorted(ARCHIVE.glob('[0-9][0-9]/assessment.json'))]
        if rows:print(stats_e(rows),rows[-1])
    else:
        z=evaluate_e(ARCHIVE/'qualification')
        print(z)
        if '--save' in sys.argv:save(ARCHIVE/'qualification'/'assessment.json',z)
