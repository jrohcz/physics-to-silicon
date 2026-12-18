from bench import *
from statistics import mean
def table(path):
    cfg=get(path/'request.json')
    post=get(path/'receipt.json')['after']
    ticks=cfg['a']
    print(path,brief(post))
    here=samples(path)
    there=samples(path,1) if post['dual'] else here
    print('slot  work    coast    other   package  min    W-pkg   Msteps/s    late(us)')
    for i,c in enumerate(bytes.fromhex(cfg['payload'])):
        a=i*ticks;b=a+ticks
        l=here[a:b];r=there[a:b]
        loc=mean(k[5]/5 for k in l)
        alt=mean(k[5]/5 for k in r)
        pk=mean(k[6]/5 for k in l)
        low=min(min(dts(k[0]),dts(k[1])) for k in l+r)
        w=((l[-1][2]-l[0][2])&0xffffffff)/2**post['esu']/max(.025,(len(l)-1)*.025)
        active=sum(k[3] for k in l+r)*128/(len(l)*.025*1e6)
        print('%4d %5d %8.2f %8.2f %9.2f %4d %8.2f %9.1f %8d'%(i,c,loc,alt,pk,low,w,active,max(k[4] for k in l+r)))
if __name__=='__main__':
    for r in sys.argv[1:]:table(RESULTS/r)
