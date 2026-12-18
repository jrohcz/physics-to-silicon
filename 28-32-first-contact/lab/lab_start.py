#!/usr/bin/env python3
"""One-shot dedicated lab PXE. No automatic reboot from any test script."""
from pathlib import Path
import sys,os,contextlib,io,tempfile,subprocess
from bench import *
LAB=Path.home()/'Projects'/'m92p-baremetal-lab'
TFTP=LAB/'tftpboot'/'boot.pxe'
OLD='7c460a67efc50c8bfcfb546cf0a42a31620ac2e5b908a856340a71aad1a6844c'
def atomic(data):
    with tempfile.NamedTemporaryFile(dir=TFTP.parent,delete=False) as t:
        t.write(data)
        t.flush()
        os.fsync(t.fileno())
        os.fchmod(t.fileno(),0o644)
    os.replace(t.name,TFTP)
    ensure(TFTP.read_bytes()==data,'PXE readback')
def power():
    sys.path.insert(0,str(LAB/'scripts'))
    import amt_ctl as lab
    # Use the lab's own client and selector templates. Change only next
    # boot source/role. Skip its optional changes to boot settings.
    cfg=lab.load_env()
    ensure(cfg['AMT_HOST']=='10.92.0.2','lab controller')
    cli=lab.AMTClient(cfg['AMT_HOST'],cfg.get('AMT_PORT','16992'),cfg['AMT_USER'],cfg['AMT_PASS'])
    class NextBoot:
        def __init__(self):self.actions=[]
        def get(self,uri):
            ensure(uri==lab.NS_INTEL+'AMT_BootSettingData','scope')
            return cli.get(uri)
        def put(self,uri,data):
            # No PUT. Existing configuration remains in force.
            return self.get(uri)
        def invoke(self,resource,op,body,selectors):
            expected=['ChangeBootOrder','SetBootConfigRole','RequestPowerStateChange']
            ensure(op==expected[len(self.actions)],'AMT sequence')
            if op==expected[0]:ensure('Force PXE Boot' in body,'source')
            if op==expected[1]:ensure('<p:Role>1</p:Role>' in body,'one boot')
            if op==expected[2]:ensure('<p:PowerState>10</p:PowerState>' in body,'reset')
            reply=cli.invoke(resource,op,body,selectors=selectors)
            vals=[d.get('ReturnValue') for _,d in lab.extract_items(reply)]
            ensure('0' in vals or (op==expected[-1] and '4096' in vals),(op,vals))
            self.actions.append([op,vals])
            return reply
    m=NextBoot()
    with contextlib.redirect_stdout(io.StringIO()):
        lab.cmd_boot_pxe(m,use_sol=True)
        ensure(len(m.actions)==2,'single PXE')
        lab.cmd_power(m,10,'HARD-RESET')
    return m.actions
def install(old,new):
    dest=BUILD/new
    info=get(dest/'build.json')
    image=(dest/'tide.pxe').read_bytes()
    ensure(info['sha256']==sha(image) and len(image)==info['bytes']<=230400,'image')
    with Node() as n:
        prev=TFTP.read_bytes()
        if old=='E27':
            ensure(sha(prev)==OLD,'existing E27')
            before=[n.req(94,j)[0] for j in range(5)]
            ensure(before==[0x27001201,6708,32496,4,0],'E27 active')
        else:
            before=n.status(2)
            ensure(label(before)==old and get(BUILD/old/'build.json')['sha256']==sha(prev),'existing TIDE')
            ensure(before['sent']==before['returned'],'running task')
        ensure(subprocess.run(['pgrep','-f','[/ ]pxe_server[.]py( |$)'],stdout=subprocess.DEVNULL).returncode==0,'no PXE server')
        recovery=ROOT/'recovery'
        recovery.mkdir(exist_ok=True)
        write_new(recovery/(old+'.pxe'),prev)
        ensure(TFTP.read_bytes()==prev,'PXE changed')
        rec={'utc':now(),'before':before,'previous':old,'previous_sha':sha(prev),'next':new,'sha':sha(image)}
        print('matched lab image and node',old,'=>',new,flush=True)
        atomic(image)
        try:
            rec['actions']=power()
        except BaseException:
            if TFTP.read_bytes()==image:atomic(prev)
            raise
        print('single PXE requested',rec['actions'],flush=True)
        save(RESULTS/('boot-'+new+'-start.json'),rec)
        confirm(new)
def confirm(new):
    deadline=time.monotonic()+85
    while True:
        try:
            node=Node()
            break
        except OSError:
            if time.monotonic()>deadline:raise
            time.sleep(.5)
    with node as n:
        rec=get(RESULTS/('boot-'+new+'-start.json'))
        while True:
            try:
                v=n.status()
                if label(v)==new:break
            except (OSError,ValueError):
                pass
            if time.monotonic()>deadline:raise TimeoutError('no readback of '+new)
            time.sleep(.45)
        rec['after']=v
        rec['checked']=now()
        rec['readback']=digest(TFTP)
        save(RESULTS/('boot-'+new+'.json'),rec)
        print(brief(rec['after']),flush=True)
        ensure(label(rec['after'])==new and rec['readback']==rec['sha'],'readback')
if __name__=='__main__':install(*sys.argv[1:])
