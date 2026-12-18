"""Make a local, finite release. No private runs, external lab files,
credentials, unrelated firmware, transient compiler output or uploads."""
from bench import *
from rebuild import IMAGES,inputs
import os,subprocess,tempfile,zipfile
NAME='28-32-prvni-kontakt'
ALLOWED_RESULTS={
    'rest','ripples','cool','short','tune','blind1','blind2','evolution','after',
    'late','again','contact','inquiry','seasons','old-water','lab-controls','register','language','rain'}
C_SOURCES='proof search cards_test replay28 replay28b replay28c replay28d replay28e late_proof repeat_proof register_test dialogue_test rain_test packet_test rain_speech_test rain_limit'.split()
AUX_PY={'replayhost.py','build_delta.py','build_rain.py','build_pramen.py'}
def members():
    keep=set()
    for pat in ('*.py','*.md','*.command','*.sha256'):
        for p in ROOT.glob(pat):
            if p.name not in AUX_PY and '.zip.' not in p.name:keep.add(p)
    for name in C_SOURCES:keep.add(ROOT/(name+'.c'))
    for tag in IMAGES:
        cfg,_=inputs(tag)
        for f in ('build.json','tide.pxe'):keep.add(BUILD/tag/f)
        for f in cfg['inputs']:
            keep.add(ROOT/f if f.startswith('origin/') else ROOT/'origin'/tag/f)
            if tag=='river':keep.add(ROOT/f)
    keep.add(ROOT/'origin'/'LICENSE')
    for p in RESULTS.iterdir():
        if p.name in ALLOWED_RESULTS:
            for f in p.rglob('*'):
                if f.is_file() and all(not x.startswith('.') for x in f.relative_to(p).parts):keep.add(f)
        elif p.name in ('calibration.json','material-clocks.json') or any(
                p.name in ('boot-'+t+'.json','boot-'+t+'-start.json') for t in IMAGES):
            keep.add(p)
    for p in keep:
        ensure(p.resolve().is_relative_to(ROOT) and not p.is_symlink() and p.is_file(),'regular source only')
    return sorted(keep)
def make_local(paths):
    # Some original log fragments may have been offloaded by macOS.
    # Bounded concurrent reads. Do not edit the files or iCloud settings.
    from concurrent.futures import ThreadPoolExecutor
    paths=[p for p in paths if getattr(p.stat(),'st_flags',0)&0x40000000]
    if paths:
        print('Načítám místní kopie souborů',len(paths),flush=True)
        with ThreadPoolExecutor(max_workers=12) as workers:
            for _ in workers.map(digest,paths):pass
def archive(target,final=False):
    make_local([p for p in (ROOT/'origin').glob('**/*') if p.is_file() and not p.is_symlink() and
                (p.parent.name in IMAGES or p.parent.name=='origin')])
    items=members()
    make_local(items)
    checks=[]
    with zipfile.ZipFile(target,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=7) as z:
        for path in items:
            name=path.relative_to(ROOT).as_posix()
            blob=path.read_bytes()
            checks.append(sha(blob)+'  '+name)
            entry=zipfile.ZipInfo(NAME+'/'+name,date_time=time.localtime(path.stat().st_mtime)[:6])
            entry.create_system=3
            mode=0o100755 if path.suffix=='.command' else 0o100644
            entry.external_attr=mode<<16
            z.writestr(entry,blob,compress_type=zipfile.ZIP_DEFLATED,compresslevel=7)
        manifest=('\n'.join(checks)+'\n').encode()
        z.writestr(NAME+'/SHA256SUMS',manifest)
    with zipfile.ZipFile(target) as z:
        ensure(z.testzip() is None,'damaged release')
        ensure(len(z.namelist())==1+len(checks),'missing files')
        for launch in ('KAMEN.command','KONTAKT.command','ROZHOVOR.command','DEST.command','LENOVO.command'):
            ensure(z.getinfo(NAME+'/'+launch).external_attr>>16 & 0o111,'launcher not executable')
    if final:write_new(ROOT/'SHA256SUMS',manifest)
    print('Soubory',len(items),'bajtů',target.stat().st_size,'SHA256',digest(target),flush=True)
def unpack_check(target,stage,full):
    with tempfile.TemporaryDirectory() as d:
        with zipfile.ZipFile(target) as z:
            ensure(all(i.startswith(NAME+'/') and '..' not in Path(i).parts for i in z.namelist()),'paths')
            z.extractall(d)
        args=[sys.executable,'-B','overit.py']
        if stage:args.append('--stage')
        if full:args+=['--native','--tests','--rebuild']
        spath=Path(d)/NAME
        if not stage:
            import re
            for doc in spath.glob('*.md'):
                for match in re.finditer(r'\]\(([^)]+)\)',doc.read_text()):
                    link=match[1].split('#')[0]
                    if not link or '://' in link:continue
                    target=doc.parent/link
                    ensure(target.exists() and target.resolve().is_relative_to(spath.resolve()),('missing link',doc.name,link))
        subprocess.run(args,cwd=spath,check=True)
        for entry in ['KAMEN.command','KONTAKT.command','ROZHOVOR.command','DEST.command','LENOVO.command']:
            subprocess.run(['/bin/zsh','-n',entry],cwd=spath,check=True)
if __name__=='__main__':
    where=ROOT/'pokusy-28-32.zip'
    if '--stage' in sys.argv:
        with tempfile.TemporaryDirectory() as td:
            name=Path(td)/'stage.zip'
            archive(name)
            unpack_check(name,True,'--full' in sys.argv)
    elif '--final' in sys.argv:
        for p in ('late/trials','again/assessment','contact/series','inquiry/series','seasons/series',
                  'old-water/series','lab-controls/3/assessment','register/assessment','rain/f/assessment','rain/g/assessment','rain/pocket/assessment','rain/speech/assessment','rain/echo/search','rain/echo/replay/assessment',
                  'rain/echo/transfer/assessment','rain/echo/return','language/series','language/transfer','language/diagnosis'):
            ensure((RESULTS/(p+'.json')).is_file(),'incomplete '+p)
        ensure((RESULTS/'rain'/'witnesses.tsv').is_file(),'missing individual witnesses')
        with tempfile.TemporaryDirectory() as td:
            name=Path(td)/'release.zip'
            archive(name)
            unpack_check(name,False,True)
            with zipfile.ZipFile(name) as z:manifest=z.read(NAME+'/SHA256SUMS')
            lines=manifest.decode().splitlines()
            make_local([ROOT/line.split('  ',1)[1] for line in lines])
            for line in lines:
                h,filename=line.split('  ',1)
                ensure(digest(ROOT/filename)==h,('source changed while verifying',filename))
            write_new(ROOT/'SHA256SUMS',manifest)
            write_new(where,name.read_bytes())
            write_new(where.with_suffix('.zip.sha256'),(digest(where)+'  '+where.name+'\n').encode())
            print('Ověřený balíček',where)
            import kapesni
            kapesni.package()
            kapesni.rain_package()
    else:raise SystemExit('--stage [--full] | --final')
