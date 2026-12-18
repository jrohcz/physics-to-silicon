#!/usr/bin/env python3
"""Offline verification. No Node objects, firmware upload, or network IO.
Use --native for the complete search and replays with Clang. Use --rebuild
on the same compiler to also reproduce the six boot images."""
from bench import *
import register32,judge28f,transfer,ablation,prefixes,poradi,rain32
import rebuild,checksensors,replay32,questions32,wakes,challenge32,marbles,repeated
import judge28,judge28b,judge28c,judge28d,judge28e,calendar_pool,replay_climate
import subprocess as sp
PLANS=['PLAN','KANAL','PLAN32','PLAN32C','PLAN32D','PLAN28','PLAN28B','PLAN28C','PLAN28D','PLAN28E','PLAN32E','PLAN32F','DODATEK32F','PLAN32G','PLAN32H','PLAN28F','DODATEK28F','DODATEK28C','DODATEK32H','PLAN-PRENOS']
def check_manifests():
    for name in PLANS:
        digest_line=(ROOT/(name+'.sha256')).read_text().strip()
        ensure(digest_line==digest(ROOT/(name+'.md'))+'  '+name+'.md','plan '+name)
    path=ROOT/'SHA256SUMS'
    count=0
    if path.exists():
        seen=set()
        for row in path.read_text().splitlines():
            h,filename=row.split('  ',1)
            p=ROOT/filename
            ensure(p.resolve().is_relative_to(ROOT) and not p.is_symlink(),'manifest path')
            ensure(filename not in seen and digest(p)==h,'checksum '+filename)
            seen.add(filename)
            count+=1
    print('Plány',len(PLANS),'souborů v seznamu SHA256SUMS',count,flush=True)
def summary(value):
    return json.loads(json.dumps(value))
def same(value,p):
    ensure(summary(value)==get(p),('different report',p))
def verify_tides(stage,native):
    tasks=[
        ('28A',judge28.BANK,16,judge28.evaluate,judge28.series),
        ('28B',judge28b.INQUIRY,16,judge28b.evaluate_b,judge28b.batch_b),
        ('28C',judge28c.CLOCKS,8,judge28c.evaluate_c,judge28c.batch_c),
        ('28E',judge28e.ARCHIVE,16,judge28e.evaluate_e,judge28e.batch_e)]
    complete=[]
    for index,(name,folder,n,evaluate,batch) in enumerate(tasks):
        pilot=folder/'qualification'
        if stage and not (pilot/'assessment.json').is_file():continue
        same(evaluate(pilot),pilot/'assessment.json')
        if stage and not (folder/'series.json').is_file():
            cases=sorted(folder.glob('[0-9][0-9]/assessment.json'))
            for doc in cases:same(evaluate(doc.parent),doc)
            print(name,'zatím ověřeno',len(cases),'z',n,flush=True)
            continue
        result=batch()
        same(result,folder/'series.json')
        ensure(len(result['records'])==n,'series length')
        if native:
            check=(replay_climate.reproduce(index) if index<3 else judge28e.replay_all_e())
            same(check,folder/'climate-replay.json')
        print(name,'záznamy souhlasí · splněna kritéria',result['result']['passed'],flush=True)
        if name=='28B':same(ablation.check_b(),folder/'signals.json')
        if name=='28C':same(prefixes.prefixes(),folder/'prefixes.json')
        if name=='28E':same(poradi.verify_chain(),folder/'chain.json')
        complete.append(name)
    if not stage or (judge28d.CONTROL/'3'/'assessment.json').exists():
        if native:judge28d.verify_controls()
        else:
            for i in [1,2,3]:
                p=judge28d.CONTROL/str(i)
                r=judge28d.evaluate_d(p)
                same(r,p/'assessment.json')
                ensure(r['score']['success'] is None,'control is not a human contact')
        print('28D · tři kontrolní běhy bez obsluhy ověřeny',flush=True)
        complete.append('28D')
    if not stage or (judge28f.BOOK/'series.json').exists():
        p=judge28f.BOOK
        same(judge28f.evaluate_f(p/'qualification'),p/'qualification'/'assessment.json')
        language=judge28f.batch_f()
        same(language,p/'series.json')
        if native:same(judge28f.replay_f(),p/'climate-replay.json')
        offline=transfer.transfer_all()
        same(offline,p/'transfer.json')
        import skluz
        slip=skluz.analyze(native=native)
        same(slip,p/'diagnosis.json')
        print('28F · možné délky historie a kontrola upravených výukových příkladů',slip['exact'],flush=True)
        complete.append('28F')
        print('28F · kritéria',language['result']['passed'],'přeneseno vstupů',offline['inputs'],flush=True)
    return complete
def verify(stage=False,native=False,firmware=False,tests=False):
    ensure(__debug__,'Spusť bez Python -O, ověřujeme i tvrzení assert.')
    check_manifests()
    for name in rebuild.IMAGES:rebuild.verify_one(name,firmware)
    print('Obrazy ověřené po startu',rebuild.chain(stage),flush=True)
    same(checksensors.analyze(),RESULTS/'calibration.json')
    print('Kalibrace i oddělené měření citlivosti souhlasí.',flush=True)
    p=RESULTS/'evolution'
    if native:replay32.run_arm((p/'census.bin').read_bytes())
    same(replay32.check(p,full=True),p/'scalar.json')
    questions32.verify()
    challenge32.check(native=native,host_only=stage and not (wakes.WAVES/'hardware.json').exists())
    if stage and not (marbles.FOREVER/'trials.json').exists():
        if native:same(marbles.certification(marbles.local()),marbles.FOREVER/'exploration.json')
    else:
        verified=marbles.verify(native=native)
        print('32C · odečtů',verified['answers'],'oddělených otázek',verified['trials']['correct'],flush=True)
    if stage and not (repeated.AGAIN/'assessment.json').exists():
        if native:ensure(repeated.check_proof(repeated.native(483111))['errors']==0,'32D host check')
    else:
        reading=repeated.verify(recompile=native)
        print('32D · stavů',reading['states'],'přechodů',reading['arcs'],'chyb',reading['errors'],flush=True)
    if not stage or (register32.OUT/'assessment.json').is_file():
        rewrites=register32.verify(recompile=native)
        print('32E · přepisů',rewrites['closure'],'ověřených operací',rewrites['operations'],flush=True)
    elif native:
        proof=register32.check(register32.native(91273))
        print('32E · pouze místní zkouška, přepisů',proof['closure'],flush=True)
    if not stage or (rain32.folder('G')/'assessment.json').is_file():
        drops=rain32.verify(recompile=native)
        if tests:
            import rain_witness
            rain_witness.verify()
        print('32F a 32G · všechny fáze',drops['F']['count'],'přehrané hladiny',
              drops['F']['fields']+drops['G']['fields'],'přechody',drops['G']['transitions'],flush=True)
    elif native:
        rain32.verify(demo=True)
        print('32F a 32G · zatím místní zkouška.',flush=True)
    if not stage or (RESULTS/'rain'/'pocket'/'assessment.json').is_file():
        import kapka
        tiny=kapka.verify(native)
        print('Přenos · zadání',tiny['queries'],'úplných denních stavů',tiny['fields'],flush=True)
    import rain_alphabet,preklad
    grammar=rain_alphabet.verify(native)
    print('32H · přesné čtení na konci slova',grammar['phases'],flush=True)
    if not stage or (rain_alphabet.OUT/'assessment.json').is_file():
        transfer_rain=preklad.verify(native=native,full=tests)
        print('Překlad pohybů do deště · zkušebních odpovědí',transfer_rain['held_out'],flush=True)
    elif tests:preklad.synthetic()
    if not stage or (RESULTS/'rain'/'echo'/'return.json').is_file():
        import rain_limit,ozvena,most,navrat
        lim=rain_limit.run(recompile=native)
        echo=ozvena.verify(native=native,whole=tests)
        handoff=most.verify(native=native,tests=tests)
        both=navrat.check()
        print('Přenos chyby · výběr',lim['best']['phase'],'odpovědí',echo['measured'],
            'chyby na místech',echo['errors'],'hranice',handoff['seal']['cuts'],
            'pokračování',handoff['result']['comparisons'],'přenos zpět',both['physical_endpoints'],flush=True)
    same(calendar_pool.catalogue(questions32.scenery()[0]),RESULTS/'material-clocks.json')
    complete=verify_tides(stage,native)
    if tests:
        for path in ('calendar_test.py','cards_test.py','human_test.py','fossil_test.py','language.py','language_test.py'):
            sp.run([sys.executable,'-B',str(ROOT/path),'--san'],check=True,cwd=ROOT)
    if not stage:
        ensure(len(complete)==6,'missing a series')
        import podrobnosti
        ensure(podrobnosti.report()==(ROOT/'PODROBNOSTI.md').read_text(),'results tables changed')
        print('Ověřeno. Výsledek kontrol souborů neříká, že vyšla každá hypotéza.')
    else:print('Průběžná kontrola. Hotové série',complete)
if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--native',action='store_true')
    args.add_argument('--rebuild',action='store_true')
    args.add_argument('--tests',action='store_true')
    args.add_argument('--stage',action='store_true',help='Výslovně neúplná kontrola během sběru dat.')
    opts=args.parse_args()
    verify(opts.stage,opts.native,opts.rebuild,opts.tests)
