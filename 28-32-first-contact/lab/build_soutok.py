"""Build the last extension beside the five preserved historical images.
Does not read or write the lab's TFTP directory."""
from bench import *
import subprocess as sp,tempfile
def compile_soutok(install=False):
    with tempfile.TemporaryDirectory() as name:
        d=Path(name)
        (d/'origin').mkdir()
        for f in (ROOT/'origin'/'soutok').iterdir():
            if f.suffix in ('.h','.py'):write_new(d/f.name,f.read_bytes())
        for f in ('boot64_avx.s','m92p.inc','udp.inc','build_x64_avx.py'):
            write_new(d/'origin'/f,(ROOT/'origin'/f).read_bytes())
        sp.run([sys.executable,'-B',str(d/'build.py'),'soutok'],cwd=d,check=True)
        if install:
            out=BUILD/'soutok';out.mkdir(exist_ok=True)
            for path in (d/'build'/'soutok').iterdir():write_new(out/path.name,path.read_bytes())
if __name__=='__main__':compile_soutok('--save' in sys.argv)
