"""Dry run only. Real random trials have separate records in results/late."""
from marbles import *
def verify_player(san=False):
    with tempfile.TemporaryDirectory() as td:
        exe=Path(td)/'test'
        args=['clang','-O2' if san else '-O3','-Wall','-Wextra','-Werror','-Wno-unused-function','-Wno-unused-variable']
        if san:args+=['-fsanitize=address,undefined','-fno-omit-frame-pointer']
        sp.run([*args,str(ROOT/'cards_test.c'),'-o',str(exe)],check=True)
        data=sp.check_output([exe])
    ensure(len(data)==64+256*1120,'complete deck')
    sea,_=scenery()
    vocab=get(FOREVER/'exploration.json')['full']
    ensure(list(struct.unpack_from('<16H',data,32))==vocab['words'],'word selection')
    for i in range(256):
        mask=i>>4
        weather=i%4
        age=1000000+((i>>2)&3)
        word=vocab['words'][mask]
        expected=(mask>>weather)&1
        raw=data[64+1120*i:64+1120*(i+1)]
        ensure(check_one(sea,vocab,word,expected,raw)==(weather,age),'all ages')
    return sha(data)
if __name__=='__main__':print('Synthetic histories and every word',verify_player('--san' in sys.argv))
