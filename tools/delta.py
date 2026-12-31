from build import output,src
from pathlib import Path
import shutil,hashlib,subprocess,sys,tempfile
def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def verify():
    x=shutil.which('xdelta3')
    if not x:raise SystemExit('Install xdelta3 and add it to PATH.')
    assert sha(src)=='22f0218f75b5e621d462310e7ac7e2087c5dbc3e765da325ee6282916304004a'
    print(src,output)
    if '--write' not in sys.argv:return
    with tempfile.TemporaryDirectory(dir='work') as temp:
        delta=Path(temp)/output.with_suffix('.xdelta').name
        test=Path(temp)/'test.bin'
        for action,inp,out in [('-e',output,delta),('-d',delta,test)]:
            subprocess.run([x,action,'-s',src,inp,out],check=True)
        expected=sha(output)
        assert sha(test)==expected
        print(expected,delta.stat().st_size)
        delta.replace(output.with_suffix('.xdelta'))
if __name__=='__main__':verify()
