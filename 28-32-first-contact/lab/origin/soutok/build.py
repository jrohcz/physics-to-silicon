#!/usr/bin/env python3
"""Offline builder for the single, dedicated M92p. No network effects."""
from pathlib import Path
import tempfile,hashlib,sys,json,subprocess
ROOT=Path(__file__).resolve().parent
ORIGIN=ROOT/'origin'
BUILD=ROOT/'build'
def sha(blob):
    return hashlib.sha256(blob).hexdigest()
def digest(path):
    return sha(path.read_bytes())
def cpp_bytes(blob):
    return ',\n'.join(','.join(str(c) for c in blob[i:i+48]) for i in range(0,len(blob),48))
def ap_entry():
    # Entry address is SIPI vector 0x50. Reuse tested identity mapping and
    # SSE/AVX setup, never reinitialize the BSP's tables or touch A20 again.
    s=(ORIGIN/'boot64_avx.s').read_text()
    s=s[s.index('    .code16'):s.index('    /* Fast A20')]+s[s.index('    /* Load 64-bit GDT'):]
    s=s.replace('mov $0x7C00, %sp','mov $0x6000, %sp')
    s=s.replace('lgdt (gdt64_desc - _start + 0x7C00)','lgdt %cs:(gdt64_desc - _start)')
    s=s.replace('0x7C00','0x50000').replace('0x00070000','0x00090000')
    s=s.replace('    /* Call C entry point kmain() placed at exact physical 0x8000 */','    /* Mailbox contains the address of the AP entry function */')
    s=s.replace('mov $0x0000000000008000, %rax','movq 0x51000, %rax')
    assert s.count('0x50000')==2 and '0x51000' in s
    return s
def transport():
    s=(ORIGIN/'udp.inc').read_text()
    def one(a,b):
        nonlocal s
        assert s.count(a)==1,a
        s=s.replace(a,b)
    one('g_tx_frame[128]','g_tx_frame[1536]')
    one('(8 + sizeof(rep_t))','(8 + sizeof(rep_t) + extra_n)')
    one('nic_send(f, (uint16_t)(42 + sizeof(rep_t)));',
        'if(extra_n)memcpy(f+42+sizeof(rep_t),extra,extra_n);\n    nic_send(f,(uint16_t)(42+sizeof(rep_t)+extra_n));')
    one('=== M92p ZERO-OS L3 CORTICAL BANK (504M) + RING-0 RUP GATE (E17) ===','=== TIDE 28 / 32 ===')
    one('init_arenas();','station_init();')
    s=s.replace('EXP17_NODE','TIDE').replace('0 interrupts','local timer')
    one('while (running) {','uint64_t listen=0;\n    while (running) {')
    one('            __asm__ volatile ("pause");','''            if(naps[0] && stamp()>listen)nap(stamp()+2*TICKS_MS);
            else __asm__ volatile("pause");''')
    one('        d->status = 0;', '        listen=stamp()+TICKS_MS*3;\n        d->status = 0;')
    one('if (req->magic == 0x32424149U) {','''if (req->magic == 0x32424149U && pkt[14]==0x45 &&
                    pkt[26]==10 && pkt[27]==92 && pkt[28]==0 && pkt[29]==1 &&
                    pkt[30]==10 && pkt[31]==92 && pkt[32]==0 && pkt[33]==10 &&
                    !(pkt[20]&0x3f) && !pkt[21] && len<=PKT_BUF_SZ &&
                    (pkt[38]*256u+pkt[39]) >= 8+sizeof(req_t) &&
                    (pkt[38]*256u+pkt[39]+34u) <= len) {''')
    one('@@DISPATCH@@','''                    extra_n=0;
                    rep.result = command(req->op,req->arg0,req->arg1,req->arg2,
                        pkt+42+sizeof(req_t),pkt[38]*256u+pkt[39]-8-sizeof(req_t));''')
    one('done_rpc:','                    if (pending) run_pending();')
    one('uint64_t rpc_total = 0;', '')
    one('rpc_total++;','')
    return s
def build(tag):
    assert tag.replace('_','').isalnum()
    BUILD.mkdir(exist_ok=True)
    out=BUILD/tag
    out.mkdir(exist_ok=True)
    parts=['origin/m92p.inc','wave.h','land.h','recur.h','wakes.h','thermal.h',
           'contest.h','visit.h','questions.h','witness.h','lagoon.h','dawn.h','human.h',
           'late.h','cards.h','fossil.h','strata.h','repeated.h','register.h','dialect.h','dialogue.h','raining.h','riverproof.h','packet32.h','station.h']
    dependencies=['build.py','origin/boot64_avx.s','origin/udp.inc','origin/build_x64_avx.py',*parts]
    manifest={k:digest(ROOT/k) for k in dependencies}
    key=int(sha(json.dumps(manifest,sort_keys=True).encode())[:8],16)
    with tempfile.TemporaryDirectory() as tmp:
        e={'__name__':'builder'}
        py=(ORIGIN/'build_x64_avx.py').read_text().replace('/tmp/m92p_',tmp+'/m92p_')
        exec(compile(py,'build_x64_avx.py','exec'),e)
        boot=e['extract_boot64'](str(ORIGIN/'boot64_avx.s'))
        ap=out/'second.s'
        ap.write_text(ap_entry())
        second=e['extract_boot64'](str(ap))
        code='// Dedicated M92p only. Generated with build.py\n'+(ROOT/parts[0]).read_text()+'\n'
        code+='#define BUILD_ID 0x%08xU\n'%key
        code+='static const uint8_t second_boot[]={\n'+cpp_bytes(second)+'\n};\n'
        for part in parts[1:]:
            code+='\n// --- '+part+' ---\n'+(ROOT/part).read_text()+'\n'
        code+=transport()
        src=out/'tide.c'
        if src.exists() and src.read_text()!=code:
            raise RuntimeError('new tag required for different firmware')
        src.write_text(code)
        image=boot+e['link_elf64_flat'](str(src))
        assert len(image)<e['MAX_TOTAL_SIZE']
        dst=out/'tide.pxe'
        if dst.exists() and dst.read_bytes()!=image:
            raise RuntimeError('new tag required for a different compiler')
        dst.write_bytes(image)
        report=dict(label=tag,key=key,sha256=sha(image),bytes=len(image),src=digest(src),
                    inputs=manifest,clang=subprocess.check_output(['clang','--version']).decode().splitlines()[0])
        (out/'build.json').write_text(json.dumps(report,indent=2)+'\n')
        print(tag,hex(key),len(image),sha(image))
if __name__=='__main__':build(sys.argv[1])
