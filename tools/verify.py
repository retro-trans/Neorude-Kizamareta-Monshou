from build import *
from vwf import alphabet
import unicodedata
def decode_map(b):
    s=''
    while b:
        if b[:2]==b'\x81\x97':
            s=s.rstrip()+'@'
            b=b[2:]
        elif b.startswith(b'%'):
            assert b[:2] in (b'%h',b'%g',b'%s')
            s=s.rstrip()+(' ' if s and not s.endswith('@') else '')+b[:2].decode()
            b=b[2:]
        elif b.startswith(b'i'):
            s=s.rstrip()+(' ' if s and not s.endswith('@') else '')+b[:4].decode()
            b=b[4:]
        else:
            a,v=b[:2]
            assert 160<=a<=218 and 1<=v<=240
            s+=alphabet[(a&31)*3+(v-1)//80]+alphabet[(v-1)%80]
            b=b[2:]
    return s.rstrip()
def verify():
    with output.open('rb') as f:
        fs=files(f)
        base,size=fs['/NRK.IM']
        im=read(f,base,(size+2047)//2048*2048)
        assert read(f,*fs['/SLPS_024.17'])==patch_exe(Path('work/source/boot.exe').read_bytes())
        ix=read(f,*fs['/NRK.IX'])
    with src.open('rb') as clean, output.open('rb') as rebuilt:
        expected=movie.edits(clean,fs)
        start,t=fs['/STR/NR3_OP.STR']
        clean.seek(start*2352)
        rebuilt.seek(start*2352)
        for j in range(t//2048):
            assert rebuilt.read(2352)==expected.get((start+j)*2352,clean.read(2352))
    boot=json.loads(Path('work/translation/en/boot.en.json').read_text())
    with output.open('rb') as f:exe=read(f,*fs['/SLPS_024.17'])
    for key,line in boot.items():
        i=int(key,16)
        assert decode_map(exe[i:exe.index(0,i)])==line
    total=len(boot)
    for k,l,t in index(ix):
        if k in resources.overlays:
            n=resources.overlays[k]
            actual=im[l:l+t]
            assert actual==resources.overlay(Path('work/source',k).read_bytes(),n)
            if n=='SCENE':continue
            lines=json.loads(Path('work/translation/en',n+'.en.json').read_text())
            for key,line in lines.items():
                i=int(key,16)
                if n=='GAME' and i in resources.save_dialog:
                    assert actual[i:actual.index(0,i)]==encode(line)
                    continue
                assert decode_map(actual[i:actual.index(0,i)]).strip()==line.strip(),(n,key)
            total+=len(lines)
            continue
        if k in resources.targets:
            with src.open('rb') as clean:
                orig=read(clean,fs['/NRK.IM'][0]+l//2048,t)
            expected=resources.replace(orig,k,corpus)
            if k.startswith('SCENE/'):expected=patch(expected)
            assert im[l:l+t]==expected,(k,l,t,len(expected),len(im))
            for j,s,o,u,v in pac(im[l:l+t]):
                if s not in resources.targets[k]:continue
                if s.endswith('.pac'):
                    z=im[l+o+16:l+o+16+v]
                    [(jj,nn,ii,aa,cc)]=pac(z)
                    assert len(unpack(z[ii+16:ii+16+cc]))==aa
                    continue
                b=unpack(im[l+o+16:l+o+16+v])
                assert len(b)==u
                if s not in resources.targets[k] or s.endswith('.tim'):continue
                if s.endswith('.bin'):
                    values=json.loads(Path('work/translation/en',s[:-4]+'.en.json').read_text())
                    if s=='btlhelp.bin':
                        for i,line in enumerate(b.rstrip(bytes(1)).split(b'\r\n')[:-1]):
                            raw=bytearray(line)
                            for pos in range(1,len(raw),2):
                                if raw[pos] in (241,244):raw[pos]-=231
                            assert decode_map(raw)==values[str(i)]
                    total+=len(values)
                    continue
                if s.endswith('.ovr'):
                    a,z=next((a,z) for path,a,z in index(ix) if path=='OVR/'+s.upper())
                    assert im[a:a+len(b)]==b
                    continue
                lines=json.loads(Path('work/translation/en',s[:-4]+'.en.json').read_text())
                for key,row in corpus[s[:-4]]['rows'].items():
                    if s.endswith('.itm'):
                        r,c=map(int,row['info'].split('.'))
                        base=8+12*r
                        i=base+struct.unpack_from('<H',b,base+2*c)[0]
                        raw=b[i:b.index(0,i)]
                        assert '&n'.join(decode_map(z) for z in raw.split(b'&n'))==lines[key].replace(' &n','&n'),key
                    else:
                        i=row['offset']
                        assert b[i:i+len(lines[key].rstrip('@/ '))*2]==encode(lines[key].rstrip('@/ '))
                    total+=1
            if not k.startswith('SCENE/'):continue
        if not k.startswith(('SCENE/','MAP/')):continue
        d=im[l:l+t]
        for j,s,o,u,v in pac(d):
            if not s.endswith(('.frm','.nrs')):continue
            path=Path('work/translation/en',s[:-4]+'.en.json')
            if not path.exists():continue
            original=(Path('work/source')/corpus[s[:-4]]['path']).read_bytes()
            actual=unpack(d[o+16:o+16+v])
            assert len(actual)==u
            lines=json.loads(path.read_text())
            if s.endswith('.frm'):
                i=next(iter(corpus[s[:-4]]['rows'].values()))['offset']
                for key,x in corpus[s[:-4]]['rows'].items():
                    b=actual[i:actual.index(0,i)]
                    if key in lines:
                        canon=lambda s:s.replace('@',' ').strip()
                        assert canon(decode_map(b))==canon(lines[key]),key
                    else:assert b==x['jp'].encode('cp932')
                    i+=len(b)+3
                assert actual==form(original,s[:-4])
            else:
                assert actual==scene(original,s[:-4])
            total+=len(lines)
    print('Verified records',total)
if __name__=='__main__':verify()

