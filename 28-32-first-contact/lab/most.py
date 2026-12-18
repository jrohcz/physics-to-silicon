"""Independent check of 97 frozen handoffs. No firmware access.
For a handoff we identify a state by how it would answer either of two
questions; we test rather than assume that this is a sufficient statistic."""
from bench import *
from collections import Counter
import prestehovat as move
import ozvena,dva,kapka,rain_limit,rytmus
from rain_twins import pack
F=move.FOLDER
def possibilities():
    q,names,actions,words=rain_limit.weather_graph(move.CODE)
    target=rain_limit.reduced(rain_limit.rhythm())
    directed=[actions[words.index(w)] for w in move.WORDS]
    # Label by the two hypothetical replies. Drop even a state with
    # the right first answers if any future would become incompatible.
    labels=[sum(ozvena.response(q[f[v]])<<(1-x) for x,f in enumerate(directed))
            for v in range(len(q))]
    good=set(range(len(q)))
    while True:
        valid={v for v in good if all(f[v] in good and labels[f[v]]==target['next'][labels[v]][x]
                   for x,f in enumerate(directed))}
        if valid==good:break
        good=valid
    letters=actions[:2]
    reach=[];active={0}
    for size in range(4):
        reach.append(sorted({labels[j] for j in active&good}))
        active={f[j] for j in active for f in letters}
    ensure(all(len(u)<4 for u in reach[:3]) and len(reach[3])==4,'fixed-length minimum')
    def land(word):
        j=0
        for sym in word:j=letters[int(sym=='F')][j]
        return j
    encoded=[land(w) for w in move.PREP]
    ensure(all(v in good for v in encoded) and [labels[v] for v in encoded]==list(range(4)),'prefix code')
    # Simultaneously follow all four possible two-bit substitutions.
    # A and B here are two *slots*, each usable only once. A permutation
    # of the four possible variable fillings merely permutes the four
    # outcomes. Require four different classes, in any order whatsoever.
    changes=((0,0,0,0),(1,1,1,1),(0,0,1,1),(0,1,0,1))
    start=((0,)*4,0)
    todo=[start];seen={start:0}
    for pos,slots in todo:
        for i,col in enumerate(changes):
            new=(0,0,1,2)[i]
            if new&slots:continue
            nxt=tuple(letters[x][v] for x,v in zip(col,pos))
            index=(nxt,slots|new)
            if index not in seen:
                seen[index]=seen[(pos,slots)]+1
                todo.append(index)
            if index[1]==3 and set(nxt)<=good:
                ensure(len({labels[v] for v in nxt})<4,'two variable positions do suffice')
    # Even though the plan only asked for 24 days, closure establishes
    # the result at all lengths. Check an independent positive control:
    # allow extra copies of the input bits, with complement.
    copies=[]
    for c in range(4):
        a,b=divmod(c,2);prefix=''.join('BF'[x] for x in (0,1-b,1-a,1-a,a))
        j=land(prefix)
        ensure(j in good and labels[j]==c,'code with repetitions')
        copies.append(prefix)
    return dict(total=len(q),compatible=sorted(good),labels=labels,minimal=reach,
                two_slots=len(seen),max_distance=max(seen.values()),code=list(move.PREP),
                encoded=encoded,echoed=copies,
                fields=[pack(w).hex() for w in q],next=[list(f) for f in directed],target=target)

def closed(proof):
    # Every stone field and every rain field, checked as a product.
    states=ozvena.proof()
    colors=proof['target']['colors']
    ensure(len(states['rock'])==len(colors),'original worlds')
    checks=[]
    for k,c in enumerate(colors):
        for j in proof['compatible']:
            if c!=proof['labels'][j]:continue
            for x in (0,1):
                e=states['edges'][2*k+x]
                r=proof['next'][x][j]
                ensure(e['start']==k and e['q']==x,'transition order')
                ensure(e['out']==(1-((bytes.fromhex(proof['fields'][r])[2]>>5)&1)),'observable')
                ensure(r in proof['compatible'] and colors[e['end']]==proof['labels'][r],'closure')
                checks.append([k,j,x,e['out'],e['end'],r])
    return checks
def check_outputs(proof,plan,out):
    saved=dva.past()
    keys=move.received()
    program=rytmus.precti(rain_limit.rhythm())
    traces={};answers=[];tested=0
    ensure(len(out)==2*len(saved)==194,'two continuations for all cuts')
    for i,water in enumerate(saved):
        ensure(dva.pair(water,program)==format(keys[i],'02b'),'wrong handoff bits')
        examples=[]
        for b,s in enumerate(plan['questions']):
            n=2*i+b
            key=plan['packets'][n]
            if key not in traces:traces[key]=kapka.graph(key)
            data=out[n]
            ensure(data==traces[key],('wrong complete fields',i,b))
            ensure(data[48:72].hex()==proof['fields'][proof['encoded'][keys[i]]],'prefix state')
            goal='';field=water
            for x in s:
                field,y=rytmus.zeptej(field,program,int(x));goal+=str(y)
            decoded=ozvena.decode(data,s,3)
            ensure(decoded==goal,('different future',i,s))
            examples.append(goal)
            tested+=len(goal)
        ensure(examples[0][0]+examples[1][0]==format(keys[i],'02b'),'cannot recover two bits')
        answers.append(examples)
    rows=[]
    for k in range(4):
        sample={tuple(r) for j,r in enumerate(answers) if keys[j]==k}
        ensure(len(sample)==1,'future not determined by the two bits')
        i=keys.index(k)
        rows.append(dict(code=format(k,'02b'),times=keys.count(k),prep=move.PREP[k],
               packets=plan['packets'][2*i:2*i+2],answers=answers[i]))
    ensure(len(traces)==8,'two tests of four memories')
    return dict(**move.meta(plan,out),comparisons=tested,replies=rows,questions=plan['questions'])
def verify(save_it=False,native=False,san=False,tests=False):
    seal=dva.verify()
    moment=get(move.ECHO/'sealed.json')
    draw=get(F/'draw.json')
    ensure(draw['utc']>=moment['utc'] and draw['seal']==digest(move.ECHO/'sealed.json'),'late draw')
    plan=move.make_plan(draw['suffix'])
    out=move.check(F,plan,draw['utc'],native,san)
    proof=possibilities()
    main=dict(seal=seal,proof=proof,edges=closed(proof),result=check_outputs(proof,plan,out))
    if tests:
        changed=out.copy()
        changed[0]=bytes([out[0][0]^1])+out[0][1:]
        try:check_outputs(proof,plan,changed)
        except ValueError as exc:ensure('wrong complete fields' in str(exc),'wrong mutation')
        else:raise ValueError('missed a one-bit difference')
        # A two-bit handoff is not an error-correcting code. Replacing
        # any symbol by any of the other three changes a next answer.
        for r in main['result']['replies']:
            for z in main['result']['replies']:
                if r!=z:ensure(any(a[0]!=b[0] for a,b in zip(r['answers'],z['answers'])),'collision')
    if save_it:save(F/'assessment.json',main)
    ensure(main==get(F/'assessment.json'),'different evaluation')
    return main
if __name__=='__main__':
    args=sys.argv[1:]
    a=verify('--save' in args,'--native' in args,'--san' in args,'--tests' in args)
    print(a['result'])
    print('Edges',len(a['edges']),'two variable positions',a['proof']['two_slots'])
