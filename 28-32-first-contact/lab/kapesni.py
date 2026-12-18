"""Make a tiny local copy of the eight learned pairs and the shared
interpreter. Check the actual contents from outside this checkout."""
from bench import *
from transfer import replay_words
import tempfile,subprocess,zipfile
TEXT="""# Osm bajtů z Lenova

Otevři ROZHOVOR.command na Macu. Na jiném počítači s Pythonem 3.9 nebo novějším
spusť ve složce tohoto souboru příkaz python3 -B rytmus.py.

Vyber běh číslem 1 až 8. Zadej třeba 0001011100. První dva znaky naladí vodu.
U dalších osmi se zkus dovtípit, jak odpovídá. Každá nová otázka se sama
stává součástí minulosti, na kterou se můžeš zeptat příště. Můžeš také vložit
tečky, které nechají hladinu běžet dál bez otázky. Samotný otazník prozradí,
co oba rytmy opravdu dělají. Prázdný řádek skončí.

V prvním běhu zkus !11111111. Dvě samostatné hladiny dostanou totožné
pokračování po jiném začátku. Na jedné zazní 01010101 a na druhé 10101010.
Tenhle rozdíl vznikl při chybě učení. Od čtvrté jedničky v řadě dostaneš
na každé sudé jedničce opačnou odpověď, než si návštěvník původně přál.

Zkus přenést přerušený rozhovor. V prvním běhu hned na začátku napiš 0,
pak na zvláštním řádku @. Dostaneš @10. V dešťovém přehrávači z balíčku
ctyri-bajty.zip napiš @10 11111111. Vrátí se 01010101 a nová dvojice @00.
Tu můžeš napsat zpátky sem na samostatný řádek a pokračovat. Na stejném
pobřeží se dá navázat v kterémkoli běhu, pokud v obou případech zvolíš
stejný program. Překlad do deště 8d54 je určený pro první běh.

Osm běhů bylo zaznamenáno při učení z tepelných odečtů dvou jader Lenova.
Při tomto místním přehrání se nic neposílá. V balíčku je osm výherních dvojic.
První má cestu results/language/00/rytmus.bin a poslední 07/rytmus.bin.
Každá dvojice je samostatný osmibajtový záznam dvou pořadí pohybů kamene.
Pro jejich přehrání jsou potřeba společná pravidla ve vlny.py a rytmus.py.
Neobsahuje to původní záznam teplot ani větu s požadovaným pravidlem.

Při přesunu na další počítač můžeš odnést jen oba soubory .py a jedno
rytmus.bin. V tom případě spusť python3 -B rytmus.py rytmus.bin.
"""
def package():
    root='osm-bajtu'
    programs=['results/language/%02d/rytmus.bin'%j for j in range(8)]
    files={'CTI-ME.md':TEXT.encode()}
    for name in ['rytmus.py','vlny.py','ROZHOVOR.command',*programs]:
        files[name]=(ROOT/name).read_bytes()
    with tempfile.TemporaryDirectory() as name:
        d=Path(name)
        archive=compressed(d,root,files,'ROZHOVOR.command')
        for i,program in enumerate(programs):
            pair=(d/root/program).read_bytes()
            ensure(len(pair)==8,'length')
            record=(ROOT/program).with_name('speaker.bin').read_bytes()
            replay_words(pair,record)
            res=subprocess.run([sys.executable,'-B','rytmus.py'],cwd=d/root,text=True,
                input=str(i+1)+'\n0001011100\n?\n!11111111\n1.0\n\n',capture_output=True,check=True)
            ensure('Dvakrát stejný dotaz' in res.stdout,'paired player')
            ensure(pair.hex(' ') in res.stdout and 'Trojice' in res.stdout and 'nedotčená' in res.stdout,'local run')
        test=subprocess.run(['/bin/zsh','./ROZHOVOR.command'],cwd=d/root,text=True,
                input='\n001101\n?\n\n\n',capture_output=True,check=True)
        ensure('Trojice' in test.stdout,'installer-free launcher')
        turn=subprocess.run(['/bin/zsh','./ROZHOVOR.command'],cwd=d/root,text=True,
                input='1\n0\n@\n@00\n1111\n@\n\n\n',capture_output=True,check=True)
        ensure(all(part in turn.stdout for part in ('Další přenos @10','Obnoveno @00','0101','Další přenos @00')),'portable handoff')
        finish(archive)

def compressed(d,root,files,launcher):
    archive=d/(root+'.zip')
    with zipfile.ZipFile(archive,'x') as out:
        for rel,raw in files.items():
            entry=zipfile.ZipInfo(root+'/'+rel)
            entry.create_system=3
            entry.external_attr=(0o100755 if rel.endswith('.command') else 0o100644)<<16
            out.writestr(entry,raw,compress_type=zipfile.ZIP_DEFLATED)
    with zipfile.ZipFile(archive) as src:
        ensure(src.testzip() is None,'zip')
        ensure(src.getinfo(root+'/'+launcher).external_attr>>16 & 0o111,'mode')
        src.extractall(d)
    return archive
def finish(archive):
    dest=ROOT/archive.name
    write_new(dest,archive.read_bytes())
    write_new(dest.with_suffix('.zip.sha256'),(digest(dest)+'  '+dest.name+'\n').encode())
    print(dest.name,dest.stat().st_size,digest(dest))

RAIN_TEXT="""# Čtyři bajty z Lenova

Na Macu otevři DEST.command a napiš ?01011100. Na jiném počítači s Pythonem
stačí spustit python3 -B bezcasu.py otazky 01011100. Své otázky vyjádříš
nulou nebo jedničkou. Zkus se dvakrát za sebou zeptat na totéž.

Krátká otázka 0 trvá jediný den, kdy prší na B. Zeptá se, jestli byla
předposlední otázka dlouhá. Dlouhá otázka 1 přinese počasí BFF. Zeptá se,
jestli byla poslední otázka krátká. Odpověď je na konci slova. Když během
třídenní otázky sleduješ první dva dny, ukážou obě minulé otázky popořadě.
Na začátku to vypadá, jako by zazněly dvě krátké.

Vyzkoušej si původní čtyři bajty přijaté Lenovem.

    python3 -B bezcasu.py --soubor a6f5336c.dest

Příklady a6f536 a a6f563 mají jen tři bajty a obsahují otázky 0110 a 1001.
První dva bajty popisují počáteční polohy čtyř vln na kruzích, zbytek
je počasí v počátečních polohách vln na dvou přítocích. Kameny se nehýbou.
Všechna místa používají tentýž zákon, který je i s půdorysem v bezcasu.py.
Soubor .dest je vstup pro tento přehrávač. Sám se nespouští.

## Jak přenést i chybu z prvního rozhovoru

Pět souborů začínajících 8d54 používá jiné počasí. Voda v nich přehrává
i chybu, kterou se v prvním pokusu naučil druhý přehrávač s kamenem.
Nula znamená BFBBF, jednička FB. Na konci slova znamená nepřítomnost
čela na F3 jedničku. Příklad 8d54aa má tři bajty a ukáže 1111 → 0101.

    python3 -B bezcasu.py --soubor 8d54aa.dest

V DEST.command zkus !11111111. Nebo přenes první rozhovor z balíčku
osm-bajtu.zip. Po samotné nule a dotazu @ jsi tam dostal @10. Tady napiš
@10 11111111 a dostaneš 01010101 a @00. Za @ patří oba bity pro začátek
a potom další otázky. Spustíš to i na jiném počítači s Pythonem.

    python3 -B bezcasu.py prenos '@10 11111111'

Tahle kopie funguje i bez sítě a bez dalšího počítače.
"""
def rain_files():
    raw=get(RESULTS/'rain'/'speech'/'assessment.json')
    items={'CTI-ME.md':RAIN_TEXT.encode()}
    for name in ['DEST.command','bezcasu.py']:items[name]=(ROOT/name).read_bytes()
    for e in raw['examples']:
        key=e['key']
        name=key+'.dest'
        items[name]=(RESULTS/'rain'/'speech'/name).read_bytes()
        ensure(items[name].hex()==key,'input bytes')
    echo=RESULTS/'rain'/'echo'/'replay'
    for e in get(echo/'assessment.json')['examples'][:5]:
        name=e['key']+'.dest'
        items[name]=(echo/name).read_bytes()
        ensure(items[name].hex()==e['key'],'echo bytes')
    return items,raw['examples']

def test_rain(d,examples):
    for e in examples:
        out=subprocess.run([sys.executable,'-B','bezcasu.py','--soubor',e['key']+'.dest'],text=True,
            capture_output=True,check=True,cwd=d)
        ensure(e['d8'] in out.stdout,'unpacked 32H example')
        out=subprocess.run(['/bin/zsh','./DEST.command'],cwd=d,text=True,
            input='?'+e['bits']+'\n\n',capture_output=True,check=True)
        ensure(e['key'] in out.stdout and e['d8'] in out.stdout,'unpacked 32H launcher')

    out=subprocess.run(['/bin/zsh','./DEST.command'],cwd=d,text=True,
            input='@10 11111111\n!11111111\n\n',capture_output=True,check=True)
    ensure(all(t in out.stdout for t in ('01010101','10101010','Další přenos @00')),'rain handoff')
    for test in get(RESULTS/'rain'/'echo'/'replay'/'assessment.json')['examples'][:5]:
        out=subprocess.run([sys.executable,'-B','bezcasu.py','--soubor',test['key']+'.dest'],text=True,
            capture_output=True,check=True,cwd=d)
        ensure('Voda          '+test['out'] in out.stdout,'unpacked mistake')

def rain_package():
    files,examples=rain_files()
    with tempfile.TemporaryDirectory() as name:
        d=Path(name)
        archive=compressed(d,'ctyri-bajty',files,'DEST.command')
        test_rain(d/'ctyri-bajty',examples)
        finish(archive)

if __name__=='__main__':
    package()
    rain_package()
