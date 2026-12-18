from bench import *
from statistics import mean
def result(dir):
    p=RESULTS/dir
    req=get(p/'request.json')
    notes=req['notes']
    slots=notes['slots']
    unit=notes['ms']//25
    n=len(slots)//16
    post=get(p/'receipt.json')['after']
    print(brief(post))
    for src in (0,1):
        trace=samples(p,1-src)
        sender=samples(p,src)
        print('from',src,'min margin',min(min(dts(x[0]),dts(x[1])) for x in sender))
        def values(i,j,off,width,index=5):
            k=(16*i+8*src+1+4*j)*unit+off
            return sum(trace[t][index] for t in range(k,k+width))
        for index in (5,6):
            def delta(i,j,off,width,pre):
                return (-values(i,j,off,width,index)+(values(i,j,-width,width,index) if pre else 0))
            def contrast(i,w,l,pre):
                first=0 if slots[i*16+src*8+1]==str(src+1) else 1
                return delta(i,first,w,l,pre)-delta(i,1-first,w,l,pre)
            for off,width,pre in [(0,unit,False),(1,unit,False),(1,unit,True),(unit,unit,False),(unit-1,unit,True),(0,unit,True),(1,2*unit,False)]:
                data=[contrast(i,off,width,pre) for i in range(n)]
                print(('CORE' if index==5 else 'PKG'),off,width,pre,
                      'hit',sum(x>0 for x in data),'ties',data.count(0),'mean/min',round(mean(data)/(5*width),2),round(min(data)/(5*width),2))
if __name__=='__main__':
    for name in sys.argv[1:]:result(name)
