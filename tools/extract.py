from nrk import *
import sys
from collections import Counter
write='--write' in sys.argv
root=Path('work/source')
def save(name,data):
    p=root/name
    if write:
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(data)
def walk(k,d):
    for j,s,o,u,v in pac(d):
        path=f'{k}/{j:04d}-{s}'
        h,mode=struct.unpack_from('<II',d,o)
        b=d[o+16:o+16+v]
        assert mode in [0,3] and len(b)==v
        z=unpack(b) if mode else b
        assert len(z)==u,(path,len(z),u)
        counts[s.split('.')[-1]]+=1
        if s.endswith('.pac'):
            yield from walk(path,z)
        else:
            yield path,z
def run():
    with src.open('rb') as f:
        fs=files(f)
        ix,im,exe=[read(f,*fs[k]) for k in ['/NRK.IX','/NRK.IM','/SLPS_024.17']]
    archive={k:im[l:l+t] for k,l,t in index(ix)}
    assert len(archive)==221 and b''.join(archive.values())==im
    save('boot.exe',exe)
    result={}
    for k,d in archive.items():
        for path,z in (walk(k,d) if k.endswith('.PAC') else [(k,d)]):
            if path.endswith('.ovr'):
                key=path.replace('OVPAC','OVR').split('.PAC')[0]+'.OVR'
                if key in archive: assert archive[key].startswith(z),path
                else: print('no raw counterpart',key)
            result[path]=[len(z),hashlib.sha256(z).hexdigest(),z.count(b'_s'),z.count('です'.encode('cp932'))]
            save(path,z)
    print(counts,len(result),list(result.items())[:1])
    print(sorted(result.items(),key=lambda pair:-pair[1][-1])[:2])
    save('manifest.json',json.dumps(result,indent=1).encode())
counts=Counter()
if __name__=='__main__':run()
