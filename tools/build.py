import movie
import resources
from nrk import *
from cd import sector
import re,sys,shutil
from font import encode,wrap
from vwf import patch_exe,encode_map
version='0.8.0'
output=Path('work/output')/('nrk-en-'+version+'.bin')
def align(n):return (n+3)&~3
corpus=json.loads(Path('work/source/records.json').read_text('utf8'))
def scene(z,name):
    group=corpus[name]
    assert (Path('work/source')/group['path']).read_bytes()==z
    lines=json.loads(Path('work/translation/en',name+'.en.json').read_text())
    assert set(lines)==set(group['rows'])
    pointers=list(range(80,80+4*z[8],4))
    for i in pointers.copy():
        a=struct.unpack_from('<I',z,i)[0]
        n,t=struct.unpack_from('<II',z,a)
        assert t==a+72
        pointers.extend([a+4,a+32,*range(t,t+4*n,4)])
    # NRS _aNN indexes a sequential, NUL-separated name table.
    # Preserve internal names and the alignment of every following block.
    labels=json.loads(Path('work/glossary/en.json').read_text('utf8'))['sceneLabels']
    edits=[]
    starts=[struct.unpack_from('<I',z,80+4*i)[0] for i in range(z[8])]
    for a in starts:
        off=struct.unpack_from('<I',z,a+32)[0]
        count=struct.unpack_from('<I',z,a)[0]
        used={int(j) for key,line in lines.items() if a<=int(key,16)<off for j in re.findall('_a([0-9]+)',line)}
        if not used:continue
        assert max(used)<count
        names=z[off:].split(bytes(1),count)[:count]
        size=sum(len(v)+1 for v in names)
        for j in used:
            label=labels[names[j].decode('cp932')]
            assert len(label)<=7
            names[j]=encode(label)
        table=b''.join(v+bytes(1) for v in names)
        table+=bytes((size-len(table))%4)
        edits.append((off,size,table))
    for key,line in sorted(lines.items()):
        p=int(key,16)
        op,w,arg=struct.unpack_from('<HHH',z,p)
        assert op==17 and not arg
        old=z[p+6:p+2*w].split(b'\0')[0].decode('cp932')
        tokens=lambda x:re.findall(r'_[a-zA-Z][0-9]*',x)
        assert old==group['rows'][key]['jp'] and tokens(old)==tokens(line),key
        # SCENE.OVR +87ac checks strlen < 385. Continue only at
        # existing page controls and retain a single source record.
        pages=[]
        for chunk in re.split('(?=_i)',wrap(line)):
            if not chunk:continue
            payload=encode(chunk)
            assert len(payload)<=384,(name,key,len(payload))
            if pages and len(pages[-1])+len(payload)<=384:pages[-1]+=payload
            else:pages.append(payload)
        commands=bytearray()
        for page in pages:
            b=page+b'\0'
            b+=bytes((-len(b))%2)
            commands.extend(struct.pack('<HHH',17,3+len(b)//2,0)+b)
        if (len(commands)-2*w)%4:
            q=len(commands)-6-len(b)
            struct.pack_into('<H',commands,q+2,4+len(b)//2)
            commands.extend(bytes(2))
        edits.append((p,2*w,commands))
    edits.sort()
    assert all(p+n<=q for (p,n,_),(q,_,_) in zip(edits,edits[1:]))
    def move(a):
        return a+sum(len(b)-n for p,n,b in edits if p<a)
    d=bytearray(z)
    for p,n,b in reversed(edits):d[p:p+n]=b
    for off in pointers:
        a=struct.unpack_from('<I',z,off)[0]
        new=move(a)
        assert 0<=new<len(d) and new%4==a%4
        struct.pack_into('<I',d,move(off),new)
    for p,n,b in edits:
        a=move(p)
        assert d[a:a+len(b)]==b
    return bytes(d)
def form(z,name):
    import textwrap
    group=corpus[name]
    assert (Path('work/source')/group['path']).read_bytes()==z
    lines=json.loads(Path('work/translation/en',name+'.en.json').read_text())
    assert set(lines)<=set(group['rows'])
    srcrows=group['rows']
    start=next(iter(srcrows.values()))['offset']-2
    end=struct.unpack_from('<I',z)[0]
    result=bytearray(z[:start])
    moved={0:0}
    for key,x in srcrows.items():
        moved[x['offset']-2]=len(result)
        raw=x['jp'].encode('cp932')
        if key in lines:
            line=lines[key]
            assert line.count('@')==x['jp'].count('\uff20')
            line='@'.join('@'.join(textwrap.wrap(t,30,break_long_words=False,break_on_hyphens=False)) for t in line.split('@'))
            assert max(map(len,line.split('@')))<=30
            assert re.findall(r'i[0-9]{3}|%[gh]',line)==re.findall(r'i[0-9]{3}|%[gh]',x['jp'])
            assert line.count('@')<4,(key,line)
            raw=encode_map(line)
        result.extend(bytes.fromhex(x['info'])+raw+b'\0')
    result.extend(bytes((-len(result))%4))
    delta=len(result)-end
    result.extend(z[end:])
    for i in range(0,start-4,4):
        a=struct.unpack_from('<I',z,i)[0]
        assert end<=a<len(z)
        struct.pack_into('<I',result,i,a+delta)
    refs=0
    for i in range(end,len(z),4):
        target=i+struct.unpack_from('<i',z,i)[0]
        if target in moved:
            pos=i+delta
            struct.pack_into('<i',result,pos,moved[target]-pos)
            assert pos+struct.unpack_from('<i',result,pos)[0]==moved[target]
            refs+=1
    print(name,'redirected',refs)
    return bytes(result)
def patch(d):
    rows=list(pac(d))
    j,s,o,u,v=next(row for row in rows if row[1].endswith(('.nrs','.frm')))
    z=unpack(d[o+16:o+16+v])
    new=(form if s.endswith('.frm') else scene)(z,s[:-4])
    cache=Path('work/source/cache')/hashlib.sha256(new).hexdigest()
    if cache.is_file():b=cache.read_bytes()
    else:
        b=pack(new)
        if '--write' in sys.argv:
            cache.parent.mkdir(exist_ok=True)
            cache.write_bytes(b)
    change=align(len(b))-align(v)
    print(s,u,len(new),v,len(b),change)
    end=rows[-1][2]+struct.unpack_from('<I',d,rows[-1][2])[0]
    assert end+change<=len(d)
    out=bytearray(d)
    tail=o+16+align(v)
    if j+1<len(rows):assert tail==rows[j+1][2]-28
    else:assert tail==end
    out[tail+change:end+change]=d[tail:end]
    out[o+16:tail+change]=b.ljust(align(len(b)),b'\0')
    struct.pack_into('<II',out,o-16,len(new),len(b))
    struct.pack_into('<I',out,o,16+align(len(b)))
    for k,_,addr,_,_ in rows[j+1:]:struct.pack_into('<I',out,4+4*k,addr+change)
    assert len(out)==len(d)
    for (k,name,a,size,c),(_,name2,a2,size2,c2) in zip(rows,pac(out)):
        assert name==name2
        if k==j:assert unpack(out[a2+16:a2+16+c2])==new
        else:assert d[a-28:a+16+c]==out[a2-28:a2+16+c2]
    return out
def build(write):
    if write:Path("work/source/cache").mkdir(parents=True,exist_ok=True)
    with src.open('rb') as f:
        fs=files(f)
        edits={}
        checks=[]
        start,t=fs['/SLPS_024.17']
        d=read(f,start,t)
        boot=patch_exe(d)
        checks.append((start,t,boot))
        for i in range(0,t,2048):
            if d[i:i+2048]==boot[i:i+2048]:continue
            a=(start+i//2048)*2352
            f.seek(a)
            raw=f.read(2352)
            assert sector(raw,d[i:i+2048])==raw
            edits[a]=sector(raw,boot[i:i+2048])
        for k,l,t in index(read(f,*fs['/NRK.IX'])):
            if k.startswith('SCENE/SC'):name='scene'+k[-6:-4]
            elif k.startswith('MAP/MAP'):name='a'+k[-6:-4]+'_form'
            elif k in resources.targets or k in resources.overlays:name=None
            else:continue
            if name and not Path('work/translation/en',name+'.en.json').exists():continue
            start=fs['/NRK.IM'][0]+l//2048
            d=read(f,start,t)
            if name and k in resources.targets:d0=d;d=resources.replace(d,k,corpus)
            if k in resources.overlays:out=resources.overlay(d,resources.overlays[k])
            else:out=patch(d) if name else resources.replace(d,k,corpus)
            if name and k in resources.targets:d=d0
            checks.append((start,t,out))
            for i in range(0,t,2048):
                if out[i:i+2048]==d[i:i+2048]:continue
                a=(start+i//2048)*2352
                f.seek(a)
                raw=f.read(2352)
                assert sector(raw,d[i:i+2048])==raw
                edits[a]=sector(raw,out[i:i+2048])
        edits.update(movie.edits(f,fs))
        print('Changed sectors',len(edits))
    if write:
        output.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(src,output)
        with output.open('r+b') as f:
            for a,b in edits.items():
                f.seek(a);f.write(b)
            for start,t,out in checks:assert read(f,start,t)==out
        output.with_suffix('.cue').write_text(src.with_suffix('.cue').read_text().replace(src.name,output.name))
if __name__=='__main__':build('--write' in sys.argv)








