from disc import *
from cd import sector
import re,subprocess,os,struct,sys
root=Path('work/source')
jar=Path(os.environ.get('JPSXDEC_JAR','jpsxdec.jar'))
def cues():
    def f(t):
        h,m,s,ms=map(int,re.split('[:,]',t))
        return 1+round((3600*h+m*60+s+ms/1000)*15)
    table={}
    for block in Path('work/translation/en/NR3_OP.srt').read_text().strip().split('\n\n'):
        num,span,line=block.splitlines()
        a,b=map(f,span.split(' --> '))
        for i in range(a,b):
            assert i not in table
            table[i]=line
    return table
def edits(f,fs,sample=False):
    start,t=fs['/STR/NR3_OP.STR']
    f.seek(start*2352)
    movie=f.read(t//2048*2352)
    groups={}
    lines=cues()
    for j in range(t//2048):
        a=movie[j*2352:(j+1)*2352]
        if a[24:28]!=bytes.fromhex('60010180'):continue
        part,n,i,z=struct.unpack_from('<HHII',a,28)
        if i not in lines or sample and not 275<=i<=339:continue
        g=groups.setdefault(i,[])
        assert part==len(g) and a[50:52]==b'\x03\0'
        g.append((j,a))
    if not sample:assert groups.keys()==lines.keys()
    chunks=[]
    for i,g in groups.items():
        assert len(g)==g[0][1][30]
        data=b''.join(a[56:2072] for j,a in g)
        label=lines[i].encode('ascii')
        chunks.append(struct.pack('>IH',len(data),len(label))+label+data)
    stdin=b''.join(chunks)+bytes(4)
    cache=root/'cache'/hashlib.sha256(Path('tools/Caption.java').read_bytes()+Path("tools/fonts/fusion-pixel-12px-proportional-latin.ttf").read_bytes()+stdin).hexdigest()
    if not cache.exists():
        subprocess.run(['javac','-cp',str(jar),'-d',str(root),'tools/Caption.java'],check=True)
        packed=subprocess.run(['java','-Djava.awt.headless=true','-Xmx512m','-cp',str(root)+os.pathsep+str(jar),'Caption'],input=stdin,stdout=subprocess.PIPE,check=True).stdout
        if '--write' in sys.argv:cache.write_bytes(packed)
    else:packed=cache.read_bytes()
    pos=0
    out={}
    for i,g in groups.items():
        size=struct.unpack_from('>I',packed,pos)[0]
        pos+=4
        frame=packed[pos:pos+size]
        pos+=size
        assert len(frame)==size<=2016*len(g) and size%4==0
        for v,(j,a) in enumerate(g):
            assert sector(a,a[24:2072])==a
            h=bytearray(a[24:56])
            struct.pack_into('<I',h,12,size)
            h[20:28]=frame[:8]
            payload=frame[v*2016:(v+1)*2016].ljust(2016,b'\0')
            out[(start+j)*2352]=sector(a,h+payload)
    assert pos==len(packed)
    print('Subtitle frames',len(groups),'sectors',len(out),'bytes',pos)
    return out
if __name__=='__main__':
    with src.open('rb') as f:
        fs=files(f)
        changes=edits(f,fs,'--sample' in sys.argv)
        start,t=fs['/STR/NR3_OP.STR']
        f.seek(start*2352)
        if '--write' in sys.argv:
            with (root/'preview.str').open('wb') as o:
                for j in range(t//2048):o.write(changes.get((start+j)*2352,f.read(2352)))
