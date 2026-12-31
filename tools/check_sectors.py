"""Check every modified raw sector against allowed extents and regenerate EDC/ECC."""
from build import *
with src.open('rb') as clean,output.open('rb') as test:
    fs=files(clean)
    assert fs==files(test)
    allowed=set()
    def allow(a,n):
        allowed.update(range(a,a+(n+2047)//2048))
    allow(*fs['/SLPS_024.17'])
    allow(*fs['/STR/NR3_OP.STR'])
    for k,l,n in index(read(clean,*fs['/NRK.IX'])):
        if k in resources.targets or k in resources.overlays or k.startswith(('MAP/MAP','SCENE/SC')):
            allow(fs['/NRK.IM'][0]+l//2048,n)
    clean.seek(0)
    test.seek(0)
    count=0
    assert src.stat().st_size==output.stat().st_size
    for i in range(src.stat().st_size//2352):
        a,b=clean.read(2352),test.read(2352)
        if a==b:continue
        assert i in allowed and b==sector(a,b[24:2072]),i
        count+=1
    print(version,count,'changed sectors checked')
