"""Inventory strings by source offset. Keep Japanese under work/source."""
from nrk import *
import re,sys
root=Path('work/source')
def records(p):
    d=p.read_bytes()
    if p.suffix=='.frm':
        end=struct.unpack_from('<I',d)[0]
        i=0
        while struct.unpack_from('<I',d,i)[0]:i+=4
        i+=4
        while i+2<end:
            j=d.index(0,i+2,end)
            yield i+2,d[i+2:j],d[i:i+2].hex()
            i=j+1
        assert not any(d[i:end]),(p,i,end)
    elif p.suffix=='.nrs':
        for m in re.finditer(rb'\x11\x00.\x00\x00\x00[^\0]',d,re.S):
            i=m.start()
            if i%2:continue
            block=d[i+6:i+2*d[i+2]]
            if b'\0' in block and len(block.split(b'\0',1)[1])<=1:
                yield i,block.split(b'\0')[0],'op17'
    elif p.suffix=='.itm':
        for row in range(90):
            for col,ptr in enumerate(struct.unpack_from('<4H',d,8+12*row)):
                i=8+12*row+ptr
                assert i>=1088
                yield i,d[i:d.index(0,i)],f'{row}.{col}'
    elif p.suffix=='.txt':
        for m in re.finditer(b'[^\r\n\x1a]+',d):yield m.start(),m.group(),'page'
def dump():
    result={}
    counts={}
    for path in json.loads((root/'manifest.json').read_text()):
        p=root/path
        if p.suffix not in ('.frm','.nrs','.itm','.txt'):continue
        name=p.stem[5:]
        rows={}
        for off,b,info in records(p):
            key=f'{off:04x}'
            if key in rows:key+='-'+info
            jp=b.decode('cp932')
            rows[key]=dict(jp=jp,info=info,offset=off,sha256=hashlib.sha256(b).hexdigest(),
                           controls=re.findall(r'_[a-zA-Z][0-9]*|＠|&[a-zA-Z]',jp))
        result[name]=dict(path=path,rows=rows)
        counts[name]=len(rows)
    print(sum(counts.values()),counts)
    print(next(iter(result['scene00']['rows'].items())))
    if '--write' in sys.argv:
        (root/'records.json').write_text(json.dumps(result,ensure_ascii=False,indent=1),encoding='utf8')
        Path('docs/counts.json').write_text(json.dumps(counts,indent=1))
if __name__=='__main__':dump()


