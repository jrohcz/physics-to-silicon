"""Validate and optionally reconstruct a historical image in a temporary
directory. This program never installs or boots a payload."""
from bench import *
import tempfile,subprocess
IMAGES=['pilot','tides','coast','contact','river','soutok']
def inputs(label):
    manifest=get(BUILD/label/'build.json')
    ensure(label==manifest['label'],'wrong manifest')
    files={}
    for name,h in manifest['inputs'].items():
        p=ROOT/name if name.startswith('origin/') else ROOT/'origin'/label/name
        ensure(p.resolve().is_relative_to((ROOT/'origin').resolve()) and p.is_file(),'missing source')
        ensure(digest(p)==h,(label,name,'historical source differs'))
        files[name]=p.read_bytes()
        if label=='river':ensure(digest(ROOT/name)==h,(label,name,'main source differs'))
    key=int(sha(json.dumps(manifest['inputs'],sort_keys=True).encode())[:8],16)
    ensure(key==manifest['key'],'identification')
    image=BUILD/label/'tide.pxe'
    ensure(manifest['bytes']==image.stat().st_size<=230400 and manifest['sha256']==digest(image),'image')
    return manifest,files
def verify_one(label,compile_image=False):
    old,files=inputs(label)
    if compile_image:
        with tempfile.TemporaryDirectory() as td:
            d=Path(td)
            for name,data in files.items():
                target=d/name
                target.parent.mkdir(exist_ok=True,parents=True)
                write_new(target,data)
            proc=subprocess.run([sys.executable,'-B',str(d/'build.py'),label],cwd=d,
                                stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False,text=True)
            ensure(proc.returncode==0,(label,proc.stderr[-1200:]))
            rebuilt=get(d/'build'/label/'build.json')
            ensure(rebuilt['src']==old['src'] and rebuilt['key']==old['key'],'source differs')
            ensure(rebuilt['sha256']==old['sha256'],('check compiler',old['clang'],rebuilt['clang']))
            ensure((d/'build'/label/'tide.pxe').read_bytes()==(BUILD/label/'tide.pxe').read_bytes(),'binary differs')
    return old['sha256']
def chain(partial=False):
    previous='E27'
    last='';seen=[]
    for label in IMAGES:
        rec=RESULTS/('boot-'+label+'.json')
        if partial and not rec.exists():continue
        m=get(BUILD/label/'build.json')
        done=get(rec);before=get(RESULTS/('boot-'+label+'-start.json'))
        ensure(all(done[k]==v for k,v in before.items()),'boot receipt')
        ensure(done['previous']==previous and done['next']==label,'boot order')
        if previous!='E27':
            old=get(BUILD/previous/'build.json')
            ensure(done['before']['key']==old['key'] and done['previous_sha']==old['sha256'],'previous image')
        ensure(last<=done['utc']<=done['checked'],'boot timestamps')
        ensure(done['sha']==done['readback']==m['sha256'] and done['after']['key']==m['key'],'loaded image')
        ensure(done['after']['bsp']==0 and done['after']['remote_id']==2 and
               done['after']['cpuid']==0x306a9 and done['after']['online'] and not done['after']['launch'],'CPU')
        last=done['checked'];previous=label;seen.append(label)
    return seen
if __name__=='__main__':
    for label in IMAGES:
        print(label,verify_one(label,True),flush=True)
