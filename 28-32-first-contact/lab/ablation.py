"""Post-hoc ceiling on fixed predictors using signs of local thermal
readings. Deliberately allow peeking at every held-out label for this
control only. Never feed these results to the hardware or the observer."""
from bench import *
from collections import Counter
def limit_on_fixed(rows,key):
    tallies={}
    for x,y in rows:
        counts=tallies.setdefault(key(x),[0,0])
        counts[y]+=1
    return sum(max(counts) for counts in tallies.values())
def check_b():
    root=RESULTS/'inquiry'
    cases=get(root/'series.json')['records']
    details=[]
    for j,item in enumerate(cases):
        p=root/('%02d'%j)
        raw=(p/'questions.bin').read_bytes()
        outside=(p/'weather.bin').read_bytes()
        questions=list(struct.iter_unpack('<QI3h6B',raw[24:]))
        visits=list(struct.iter_unpack('<hh4B',outside[16:]))
        ensure(len(questions)==len(visits)==632,'length')
        r={'index':j}
        for role,arm in [(3,'experiment'),(4,'repeat')]:
            records=[]
            changed=[]
            for q,v in zip(questions,visits):
                if q[7]!=role:continue
                x=(int(q[2]>0),int(q[3]>0))
                y=int(v[2]==item['sign'])
                records.append((x,y))
                changed.append((q[8]!=q[9],x[0]!=x[1],v[2]))
            ensure(len(records)==64 and sum(y for x,y in records)==32,'balanced exposure')
            a=limit_on_fixed(records,lambda x:x[0])
            b=limit_on_fixed(records,lambda x:x[1])
            both=limit_on_fixed(records,lambda x:x)
            ensure(both>=max(a,b,item[arm][0]),'oracle inequality')
            r[arm]=dict(first=a,second=b,better_one=max(a,b),both=both,measured=item[arm][0],
                        actual_differences=sum(int(i) for i,x,y in changed),
                        shifted_active=sum(int(x) for i,x,y in changed if y),
                        shifted_sleep=sum(int(x) for i,x,y in changed if not y))
        details.append(r)
    ensure(len(details)==16,'full series')
    totals={arm:{k:sum(t[arm][k] for t in details) for k in details[0][arm]}
            for arm in ('experiment','repeat')}
    return dict(result=totals,post_hoc=True,records=details)
if __name__=='__main__':
    data=check_b()
    print(data['result'])
    if '--save' in sys.argv:save(RESULTS/'inquiry'/'signals.json',data)
