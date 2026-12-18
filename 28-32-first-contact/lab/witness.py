from questions32 import *

def show(path=P):
    sea,job=scenery(path)
    q=probe_summary(sea)
    print(hex(sea),q['n'],'moves, none',q['none'],'probes',q['binary_separating'],q['separating'])
    base=blank(sea)
    stages=[observed(from_sky(sea,j)[-1]) for j in range(4)]
    for y in range(0,64,8):print('  '.join(row[y:y+8] for row in [observed(base)]+stages))
    for k,e in enumerate(q['first']):
        print(k,''.join(str((k>>j)&1) for j in range(4)),move_name(sea,e))
    for test in lesion_plan(sea):
        if test['label']=='transplant_first':
            print(move_name(sea,test['edge']),WEATHER[test['origin']],WEATHER[test['donor']],','.join(map(coord,test['locations'])),test['result'])
if __name__=='__main__':show()
