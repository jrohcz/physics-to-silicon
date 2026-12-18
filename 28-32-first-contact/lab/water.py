"""Independent, scalar semantics of E32. A single cell is rock (-1),
ready (0), front (1), first (2) or second (3) receding step."""
import itertools,struct
from collections import Counter
BOARD=range(64)
INLETS=(1,5)
MOUTH=59
LOCKED={1,5,59}
NEAR=[[m for m in BOARD if abs(m%8-n%8)+abs(m//8-n//8)==1] for n in BOARD]
WEATHER=('BB','FB','BF','FF')
def coord(i):return 'ABCDEFGH'[i%8]+str(1+i//8)
def blank(sea):
    return tuple(0 if sea&(1<<i) else -1 for i in BOARD)
def tick(field,splash=None):
    result=[]
    for i,phase in enumerate(field):
        if phase==-1:new=-1
        elif phase==0:new=int(i==splash or any(field[j]==1 for j in NEAR[i]))
        else:new=(phase+1)%4
        result.append(new)
    return tuple(result)
def from_sky(sea,j):
    field=blank(sea)
    trace=[]
    for i in range(11):
        field=tick(field,INLETS[j%2] if i==0 else INLETS[j//2] if i==4 else None)
        trace.append(field)
    return trace
def moves(sea):
    field=blank(sea)
    return sorted(i+(64 if j==i+8 else 0)
                  for i in BOARD if i not in LOCKED for j in NEAR[i]
                  if i<j and j not in LOCKED and field[i]!=field[j])
def ends(edge):
    assert 0<=edge<128
    start=edge%64
    end=start+(1 if edge<64 else 8)
    assert end in NEAR[start] and not {start,end}&LOCKED
    return start,end
def direction(sea,edge):
    i,j=ends(edge)
    if sea&(1<<i):i,j=j,i
    assert not (sea&(1<<i)) and (sea&(1<<j))
    return i,j
def move_name(sea,e):
    return '→'.join(map(coord,direction(sea,e)))
def shift(sea,edge):
    i,j=direction(sea,edge)
    return sea+(1<<i)-(1<<j)
def future(field,edge):
    trace=[]
    if edge is None:
        field=tick(field)
    else:
        i,j=ends(edge)
        if field[i]>=0:i,j=j,i
        assert field[i]==-1 and field[j]>=0
        w=list(field)
        w[i]=0;w[j]=-1
        field=tick(w,i)
    trace.append(field)
    for _ in range(8):
        field=tick(field)
        trace.append(field)
    return trace
def bit(field,edge):
    return int(future(field,edge)[-1][MOUTH]==1)
def code(states,e):
    return sum(bit(w,e)<<j for j,w in enumerate(states))
def outputs(sea):
    states=[from_sky(sea,j)[-1] for j in range(4)]
    return {e:code(states,e) for e in moves(sea)}
def score(profiles):
    groups=Counter(profiles.values())
    def bonus(n):
        return 1+42*int(n>=2)+18*int(n>=3)+5*int(n>=4)+max(n-4,0)
    return 4096*len(groups)+sum(bonus(n) for n in groups.values())
def encode(field):
    return struct.pack('<3Q',*(sum(1<<j for j in BOARD if field[j]==p) for p in (1,2,3)))
def decode_field(sea,packed):
    field=list(blank(sea))
    for phase,bits in enumerate(struct.unpack('<3Q',packed),1):
        for j in BOARD:
            if bits&(1<<j):
                assert field[j]==0
                field[j]=phase
    return tuple(field)
def observed(w):
    return ''.join('#.123'[p+1] for p in w)
def transplant(w,donor,places):
    return tuple(donor[i] if i in places else x for i,x in enumerate(w))
def smallest(items,pred,limit=None):
    for n in range(1,len(items)+1 if limit is None else min(len(items),limit)+1):
        for places in itertools.combinations(items,n):
            if pred(places):return places
    return None
def lesion_plan(sea):
    states=[from_sky(sea,j)[-1] for j in range(4)]
    choices=outputs(sea)
    experiments=[]
    def record(label,w,e,**kw):
        experiments.append(dict(label=label,edge=e,state=encode(w).hex(),
                                outcome=encode(future(w,e)[-1]).hex(),result=bit(w,e),**kw))
    def changes(j,donor,e,which):
        v,w=states[j],states[donor]
        regions=[k for k in BOARD if v[k]!=w[k]]
        assert bit(v,e)!=bit(w,e)
        found=smallest(regions,lambda ks:bit(transplant(v,w,ks),e)==bit(w,e),3)
        if found is None:found=tuple(regions)
        record('transplant_'+which,transplant(v,w,found),e,origin=j,donor=donor,
               locations=list(found),minimal=len(found)<=3)
        record('restore_'+which,v,e,origin=j)
    for sym in (6,9):
        e=next(e for e,v in choices.items() if v==sym)
        for j,w in enumerate(states):
            record('unmodified',w,e,origin=j)
            record('erase',blank(sea),e,origin=j)
            record('rescue',w,e,origin=j)
            changes(j,j^1,e,'first')
            changes(j,j^2,e,'second')
    return experiments
def probe_summary(sea):
    states=[from_sky(sea,j)[-1] for j in range(4)]
    profiles=outputs(sea)
    assert set(profiles.values())==set(range(16))
    def unique(ks):
        return len({tuple(w[k] for k in ks) for w in states})==4
    distinguish=smallest(list(BOARD),unique,3)
    # A probe in the field is allowed to see only the crest, not the age.
    def binary(ks):
        return len({tuple(w[k]==1 for k in ks) for w in states})==4
    binary_read=smallest(list(BOARD),binary,3)
    return dict(n=len(profiles),press={k:move_name(sea,k) for k in profiles},
                profiles=profiles,first=[next(k for k in profiles if profiles[k]==v) for v in range(16)],
                none=code(states,None),
                separating=[coord(k) for k in distinguish] if distinguish else [],
                binary_separating=[coord(k) for k in binary_read] if binary_read else [])
