"""Find and independently check each constructive memory example in 32F.
No device access. Words and outcomes in the TSV suffice for direct replay."""
from bench import *
from rain_graph import graph,suffix,witness
from rain32 import recorded,folder,OUT,blocks,timeline,weather_g
from rain_twins import follow,initial
import itertools,bezcasu,io,contextlib

def evidence(data):
    lines=['faze\tprvni\tspolecny_zacatek\topakovani\tkonec\todpoved_B\todpoved_F']
    inf=0
    for pos,digits in enumerate(itertools.product(range(17),repeat=4)):
        if 16 in digits or data[104+pos*2]!=16:continue
        f,n,arcs,bits=graph(digits)
        ensure(f==16 and n==data[105+pos*2],'unclassified case')
        if suffix(arcs,bits)!=-1:continue
        inf+=1
        proof=witness(arcs,bits)
        if proof is None:continue
        _,_,_,stem,loop,tail=proof
        code=''.join(format(t,'x') for t in digits)
        observed=[]
        for first in 'BF':
            a=initial(code,first+stem)
            b=follow(a,code,loop)
            ensure(a==b and loop,'full local return for both histories')
            observed.append(int(follow(a,code,tail)[59]==1))
        ensure(observed[0]!=observed[1],'unobservable histories')
        lines.append('\t'.join(map(str,(code,'B/F',stem,loop,tail,*observed))))
    return ('\n'.join(lines)+'\n').encode(),inf

def short_negative(data):
    i=4;seed=struct.unpack_from('<I',data,4)[0]
    weather,_=weather_g(i,seed)
    components=list(list(blocks(data,16,6,False))[i])
    timeline(components,'00b5',weather)
    for k,item in enumerate(components):
        for j in (0,len(item)//2,len(item)-1):
            tmp=bytearray(item);tmp[j]^=1
            fake=components.copy();fake[k]=tmp
            try:timeline(fake,'00b5',weather)
            except ValueError:pass
            else:raise AssertionError(('changed record passed',k,j))
    # Independent interactive program. These results have to come from
    # a single graph, even across repeated changes and a long hold.
    for bit in (0,1):
        with contextlib.redirect_stdout(io.StringIO()):
            s=bezcasu.pamet(str(bit),'=!1=0!!')
        ensure(s==str(bit)*2+str(1-bit)+'11010','standalone command program')
    print('12 změněných záznamů správně odmítnuto, průvodce ověřen.',flush=True)

def verify(write=False):
    a=recorded('F')
    b=recorded('G')
    short_negative(b)
    rows,c=evidence(a)
    out=get(folder('F')/'assessment.json')
    ensure(out['witnesses']==rows.count(b'\n')-1 and out['memory']['unbounded']==c,'witness count')
    path=OUT/'witnesses.tsv'
    if write:write_new(path,rows)
    ensure(path.read_bytes()==rows,'witness list')
    print('Nezávisle zkontrolované dvojice',rows.count(b'\n')-1,'SHA256',sha(rows))
if __name__=='__main__':
    if '--demo' in sys.argv:
        from rain32 import native
        short_negative(native('G',3228))
        data,n=evidence(native('F',3228))
        print('Místní průzkum',len(data.splitlines())-1,n,sha(data))
    else:verify('--save' in sys.argv)
