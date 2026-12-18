"""Observe a physical conversation twice, once from each thermal log."""
from language import *
from checksensors import check_log,hit
from judge28 import check_work,accuracy

def source_f(p):
    cfg=get(p/'request.json')
    trial=bool(cfg['b'])
    learn_n,n=(10,8) if trial else (66,96)
    events=samples(p)
    channels=[hit(events,i+3) for i in range(0,(2*learn_n+n)*48,48)]
    return trial,channels
def evaluate_f(p,write_pair=False):
    cfg,v=check_log(p)
    ensure(cfg['image']=='soutok' and cfg['op']==153 and cfg['a']==v['key'] and
           not cfg['payload'] and cfg['notes']['plan']==digest(PACT),'28F firmware or rule')
    ensure(cfg['b'] in (0,1) and v['kind']==8,'28F mode')
    trial,climate=source_f(p)
    nt,n=(10,8) if trial else (66,96)
    ensure(cfg['seconds']==(nt*96+n*48)/40,'planned duration')
    left,right=samples(p),samples(p,1)
    speaker=(p/'speaker.bin').read_bytes()
    visitor=(p/'elder.bin').read_bytes()
    header=struct.unpack_from('<10I',speaker)
    t2,n2,law,idx,ok,pad=struct.unpack_from('<6I',visitor)
    index=0xffffffff if trial else int(p.name)
    ensure((t2,n2,idx,ok,pad)==(nt,n,index,1,0) and law<8,'teacher')
    questions=list(visitor[24:24+nt+n])
    ensure(set(questions)<={0,1},'binary questions')
    ideal=target(law,questions)
    heard=[]
    pos=0
    for j in range(nt+n):
        tx=[questions[j],ideal[j]] if j<nt else [questions[j]]
        for signal in tx:
            check_work(right,pos,signal)
            ensure(not any(r[3] for r in right[pos+24:pos+48]+left[pos:pos+24]),'listening')
            if j<nt:
                ensure(not any(r[3] for r in left[pos+24:pos+48]),'no return during tuition')
            else:heard.append(hit(right,pos+27))
            pos+=48
    ensure(pos==len(left)==len(right),'sampling sequence')
    expected_elder=struct.pack('<6I162s162s96h4x',nt,n,law,index,1,0,bytes(questions),bytes(ideal),
                               *(heard+[0]*(96-n)))
    ensure(expected_elder==visitor,'all decisions by visitor and readout')
    evidence=machine_data()
    ensure(cfg['notes']['dictionary']==sha(evidence),'32E register')
    dictionary=codebook(evidence)
    normalized,times=normalized_f(speaker)
    shadow,pair,answers,erased=simulate(dictionary,climate,trial)
    ensure(shadow==normalized,'water or selection from local measurements')
    for j,answer in enumerate(answers):
        check_work(left,nt*96+j*48+24,answer)
    input_q=climate[:nt*2:2]+climate[nt*2:]
    wanted=ideal[nt:]
    fit=all_exact(law,pair)
    local=[int(x>0) for x in input_q]
    clean=target(law,local)[nt:]
    savebits=b''.join(struct.pack('>I',dictionary[key]) for key in pair)
    if write_pair:write_new(p/'rytmus.bin',savebits)
    ensure((p/'rytmus.bin').read_bytes()==savebits,'transfer of two patterns')
    equal=lambda x,y:sum(a==b for a,b in zip(x,y))
    return dict(index=index,law=law,train=nt-2,n=n,rhythms=header[2],pairs=header[2]**2,
                keys=list(pair),words=[unpack_rhythm(dictionary[key]) for key in pair],hex=savebits.hex(),
                score=header[5],ties=header[6],all_inputs=fit,from_shore=accuracy(answers,heard),
                from_sky=accuracy(questions,input_q),examples=accuracy(ideal[2:nt],climate[5:2*nt:2]),
                on_received=equal(answers,clean),correct_water=equal(answers,wanted),
                received=accuracy(wanted,heard)[0],erased=equal(erased,wanted),
                onebit=onebit(local[nt:],wanted),freeze_lead=times[0],reply_lead=min(times[1:]),
                max_delay_us=max(v['late'],v['late2']),min_margin=min(dts(r[0]) for s in (left,right) for r in s),
                joules=round(left[-1][2]/2**v['esu'],4),seconds=v['elapsed'])
def batch_f():
    rows=[]
    for j in range(8):
        p=BOOK/('%02d'%j)
        item=evaluate_f(p)
        ensure(get(p/'assessment.json')==item,'stored conversation')
        rows.append(item)
    ensure(sorted(v['law'] for v in rows)==list(range(8)),'dialect deck')
    totals={k:sum(item[k] for item in rows) for k in ('n','on_received','correct_water','received','erased','onebit')}
    obs=totals['correct_water']
    exact=sum(v['all_inputs']==32 for v in rows)
    checks=[totals['received']/totals['n']>=.80,(obs-totals['erased'])/totals['n']>.15,
            (obs-totals['onebit'])/totals['n']>.05,exact>=6]
    return dict(result=dict(**totals,exact=exact,checks=checks,passed=all(checks)),records=rows)
def replay_f(partial=False,san=False):
    folders=[BOOK/'qualification']+[BOOK/('%02d'%k) for k in range(8)]
    if partial:folders=[p for p in folders if (p/'speaker.bin').exists()]
    ensure(folders,'no 28F')
    items=[source_f(p) for p in folders]
    future=[]
    for short,d in items:
        t=20 if short else 132
        future.append((short,d[:t]+[-v if v else 1 for v in d[t:]]))
    play=native_f(codebook(machine_data()),items+future,san)
    rec={}
    for i,p in enumerate(folders):
        blob,_=normalized_f((p/'speaker.bin').read_bytes())
        ensure(blob==play[i],'C replay from local input only')
        ensure(blob[:2152]==play[i+len(items)][:2152],'training depends on future')
        rec[p.name]=sha(blob)
    return dict(replayed=rec,altered_future=len(items))
if __name__=='__main__':
    args=sys.argv[1:]
    if '--full' in args:
        result=batch_f()
        replay=replay_f(san='--san' in args)
        if '--save' in args:
            save(BOOK/'series.json',result)
            save(BOOK/'climate-replay.json',replay)
        print(result['result'])
    elif '--partial' in args:
        for p in sorted(BOOK.glob('[0-9][0-9]/assessment.json')):print(get(p))
    else:
        p=BOOK/'qualification'
        q=evaluate_f(p,'--save' in args)
        if '--save' in args:save(p/'assessment.json',q)
        print(q)
        print(replay_f(True,'--san' in args))
