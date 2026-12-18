from bench import *
import random
def plan(seed,n=64):
    pairs=[(i,j) for i in range(2) for j in range(2)]*(n//4)
    random.Random(seed).shuffle(pairs)
    return pairs
def slots(pairs):
    out=[]
    for a,b in pairs:
        s=['0']*16
        s[1+4*a]='1'
        s[9+4*b]='2'
        out+=s
    return ''.join(out)
if __name__=='__main__':
    with Node() as n:pilot(n,sys.argv[1],int(sys.argv[2]),slots(plan(int(sys.argv[3]))))
