"""Post hoc diagnostics for 28F. Unaltered trials stay in results/language.
Counterfactual inputs are constructed in memory only, after the trial."""
from judge28f import source_f
from language import BOOK,codebook,machine_data,simulate,target,native_f,all_exact,normalized_f
from bench import *
from rain_graph import suffix,witness
from rain_twins import pack
import rytmus

def memory(pair):
    # The initial water is the prepared BB, exactly as it is in the player.
    # Split an endpoint by its last output, for a graph with vertex labels.
    words=rytmus.precti(pair)
    fields=[(rytmus.zacatek(),None)]
    arcs=[]
    for field,_ in fields:
        row=[]
        for bit in (0,1):
            after=rytmus.zeptej(field,words,bit)
            if after not in fields:fields.append(after)
            row.append(fields.index(after))
        arcs.append(tuple(row))
        ensure(len(fields)<=128,'too many endpoints')
    labels=[v for _,v in fields]
    depth=suffix(arcs,labels)
    art=dict(events=depth,states=len({v for v,_ in fields}),nodes=len(fields),
             arcs=[list(x) for x in arcs],readings=labels,fields=[pack(w).hex() for w,_ in fields])
    if depth<0:
        found=witness(arcs,labels)
        if found is not None:
            _,_,_,start,repeated,tail=found
            def bits(w):return w.replace('B','0').replace('F','1')
            start,repeated,tail=map(bits,(start,repeated,tail))
            def step(i,s):
                for v in s:i=arcs[i][int(v)]
                return i
            a,b=(step(0,head+start) for head in '01')
            ensure(repeated and step(a,repeated)==a and step(b,repeated)==b,'closed pair')
            tails=[labels[step(i,tail)] for i in [a,b]]
            ensure(tails[0]!=tails[1],'distinguishable')
            art['example']=dict(after=start,loop=repeated,tail=tail,positions=[a,b],out=tails)
    return art

def word_trace(pair,start):
    field=rytmus.zacatek();words=rytmus.precti(pair)
    states=[];seq=''
    for x in start:
        field,b=rytmus.zeptej(field,words,int(x))
        seq+=str(b);states.append(pack(field).hex())
    return seq,states

def parity_error(raw,law):
    """Additional description of the first program's particular defect.
    The observer tracks run lengths 0,1,2,3 then even (4) and odd (5).
    The actual two paths of the stone never get these labels."""
    ensure(law==7,'first protocol')
    from language import expected
    from fractions import Fraction
    moves=rytmus.precti(raw)
    queue=[(rytmus.zacatek(),'',0)]
    edges=[]
    for field,hist,r in queue:
        for x in (0,1):
            after,y=rytmus.zeptej(field,moves,x)
            count=(r+1 if r<5 else 4) if x else 0
            wanted=expected(law,int(hist[0]),int(hist[1]),x) if len(hist)==2 else None
            if wanted is not None:
                ensure((wanted!=y)==(count==4),'not precisely even runs of length at least four')
            item=(after,(hist+str(x))[-2:],count)
            if item not in queue:queue.append(item)
            edges.append([len(edges)//2,x,queue.index(item),y,wanted])
        ensure(len(queue)<100,'proof is not closing')
    # In a doubly infinite stream of independent fair bits, a maximal
    # run up to the current bit of length r>0 has probability 2^(-1-r).
    frequency=Fraction(1,32)/(1-Fraction(1,4))
    return dict(vertices=[[pack(f).hex(),h,r] for f,h,r in queue],
                edges=edges,infinite_fair_stream=str(frequency))

def diagnose(index,dictionary,native=False,san=False):
    p=BOOK/('%02d'%index)
    info=get(p/'assessment.json')
    raw=(p/'speaker.bin').read_bytes()
    teacher=(p/'elder.bin').read_bytes()
    pair=(p/'rytmus.bin').read_bytes()
    law=info['law']
    nt,n,rule,idx,ok,pad=struct.unpack_from('<6I',teacher)
    ensure((nt,n,rule,idx,ok,pad)==(66,96,law,index,1,0),'same record')
    sent=list(teacher[24:24+162])
    ideal=target(law,sent)
    ensure(bytes(ideal)==teacher[186:348],'answers sent')
    decoded=struct.unpack_from('<96h',teacher,348)
    short,local=source_f(p)
    ensure(not short,'no pilot')
    q=[int(h>0) for h in local[:132:2]+local[132:]]
    labels=target(law,q)
    correction=[int(h>0) for h in local[1:132:2]]
    # Keep the actual differences including ties. When replacing a
    # mismatched bit, use the same magnitude or 1 for an original tie.
    def replace_one(v,b):
        if int(v>0)==b:return v
        return max(1,abs(v))*(2*b-1)
    def diffs(a,b,k):
        return [dict(j=j,sent=b[j],used=x,sensor=local[2*j+k])
                for j,x in enumerate(a[:66]) if b[j]!=x]
    qdiff=diffs(q,sent,0);tdiff=diffs(correction,ideal,1)
    opts={};tests=[];references=[]
    for name,bq,bt in [('observed',0,0),('questions',1,0),('lesson',0,1),('both',1,1)]:
        climate=local[:]
        for j in range(66):
            if bq:climate[2*j]=replace_one(local[2*j],sent[j])
            if bt:climate[2*j+1]=replace_one(local[2*j+1],ideal[j])
        ensure(climate[132:]==local[132:],'unchanged test')
        actual,keys,out,_=simulate(dictionary,climate)
        tests.append((False,climate));references.append(actual)
        score,ties=struct.unpack_from('<II',actual,20)
        enc=b''.join(struct.pack('>I',dictionary[key]) for key in keys)
        fit=all_exact(law,keys)
        if name=='observed':
            ensure(actual==normalized_f(raw)[0] and enc==pair,'exact original')
            ensure(score==info['score'] and ties==info['ties'] and fit==info['all_inputs'],'training')
        # In a perfect realization the first two questions have erased
        # any dependence of future answers on the initial state.
        decision=[int(t>0) for t in climate[:132:2]]
        aim=[int(t>0) for t in climate[1:132:2]]
        fit_score=sum(y==z for y,z in zip(target(law,decision)[2:],aim[2:]))
        opts[name]=dict(pair=enc.hex(),score=score,perfect_score=fit_score,ties=ties,
                        exact=fit,local=sum(x==y for x,y in zip(out,labels[66:])))
    if native or san:
        ensure(native_f(dictionary,tests,san)==references,'native re-selection on all readings')
    graph=memory(pair)
    output,fields=word_trace(pair,''.join(map(str,q)))
    errors=[];totals=[0]*3
    for j in range(162):
        ensure(fields[j]==raw[48+32*j:72+32*j].hex(),('original hardware state',index,j))
        if j<66:continue
        real=raw[42+j*32]
        ensure(int(output[j])==real,'original D8')
        back=decoded[j-66]
        heard=None if not back else int(back>0)
        flags=[int(ideal[j]!=labels[j]),int(labels[j]!=real),int(real!=heard)]
        totals=[x+y for x,y in zip(totals,flags)]
        if any(flags):
            errors.append(dict(j=j,asked=ideal[j],local=labels[j],water=real,
                               received=heard,inputs=''.join(map(str,q[j-9:j+1])),
                               flags=flags))
    failure=sum(t['asked']!=t['received'] for t in errors)
    ensure(failure==96-info['received'] and totals[1]==96-info['on_received'] and
           totals[2]==96-info['from_shore'][0],'error counts')
    result=dict(index=index,rule=law,question_changes=qdiff,lesson_changes=tdiff,
                variants=opts,graph=graph,events=errors,counts=totals,failed=failure)
    if index==0:
        # Return in the full 24-byte fields, not just the output trace.
        lhs,aa=word_trace(pair,'0'+'1'*13);rhs,bb=word_trace(pair,'1'*14)
        ensure(aa[1:3]==aa[3:5] and bb[:2]==bb[2:4] and aa[1:3]==[bb[0],bb[1]],
               'exact alternating cycle')
        ensure(all(a!=b for a,b in zip(lhs[1:],rhs[1:])),'different output')
        local_misses=[v['j'] for v in errors if v['flags'][1]]
        periods=[]
        for j in local_misses:
            last=fields[j-2:j+1]
            ensure(q[j-4:j+1]==[0,1,1,1,1] and last==[bb[1],bb[0],bb[1]],'measured return')
            ensure(output[j-1:j+1]=='01','two measured outputs')
            periods.append(dict(index=j,from_index=j-2,field_sequence=[1,0,1]))
        ensure(local_misses==[83,106,128,154],'all four returns')
        result['parity']=parity_error(pair,law)
        result['cycle']=dict(leading_zero=lhs,leading_one=rhs,states=bb[:2],
                             periods=periods,window_sent=sent[38:42],window_used=q[38:42],
                             credited=correction[41],trigger=output[41],ideal_local=labels[41])
    return result

def analyze(count=8,native=False,san=False):
    dictionary=codebook(machine_data())
    records=[diagnose(i,dictionary,native,san) for i in range(count)]
    return dict(records=records,distinct=len(records),
                exact={k:sum(r['variants'][k]['exact']==32 for r in records) for k in records[0]['variants']},
                unbounded=[r['index'] for r in records if r['graph']['events']==-1],
                comparisons=[sum(r['counts'][k] for r in records) for k in range(3)],
                net=sum(r['failed'] for r in records))

if __name__=='__main__':
    count=(len(list(BOOK.glob('[0-9][0-9]/assessment.json'))) if '--partial' in sys.argv else 8)
    d=analyze(count,'--native' in sys.argv,'--san' in sys.argv)
    if '--save' in sys.argv:
        ensure(count==8,'whole series only')
        save(BOOK/'diagnosis.json',d)
    if '--partial' not in sys.argv:ensure(get(BOOK/'diagnosis.json')==d,'diagnoses differ')
    print({k:v for k,v in d.items() if k!='records'})
    r=d['records'][0]
    print(r['variants'],r['cycle'])
