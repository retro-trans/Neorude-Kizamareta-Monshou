from pathlib import Path
import json,hashlib
src=next(Path('.').glob('*.bin'))
def read(f,l,n):
    f.seek(l*2352)
    d=f.read((n+2047)//2048*2352)
    return b''.join(d[i+24:i+2072] for i in range(0,len(d),2352))[:n]
def files(f):
    def walk(e,p):
        l=int.from_bytes(e[2:6],'little')
        n=int.from_bytes(e[10:14],'little')
        if not e[25]&2:
            yield p,(l,n)
            return
        d=read(f,l,n)
        i=0
        while i<n:
            if not d[i]:
                i=(i//2048+1)*2048
                continue
            r=d[i:i+d[i]]
            i+=len(r)
            if r[33]>1: yield from walk(r,p+'/'+r[33:33+r[32]].decode().split(';')[0])
    return dict(walk(read(f,16,2048)[156:],''))
if __name__=='__main__':
    with src.open('rb') as f:
        fs=files(f)
        Path('docs/disc.json').write_text(json.dumps(fs,indent=1))
        print(len(fs),list(fs.items())[:30],read(f,*fs['/SYSTEM.CNF'])[:90])
        from collections import Counter
        print(Counter(Path(k).suffix for k in fs).most_common(25))
