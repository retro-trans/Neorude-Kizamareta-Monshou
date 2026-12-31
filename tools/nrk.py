from disc import *
import struct
def unpack(b):
    it=iter(b)
    def flags():
        x=next(it)+256*next(it)
        while True:
            for i in range(15):yield x>>i&1
            y=next(it)+256*next(it)
            yield x>>15
            x=y
    bits=flags()
    out=bytearray()
    while True:
        if next(bits):
            out.append(next(it))
            continue
        if next(bits):
            lo,h=next(it),next(it)
            dist=lo+((h&248)<<5)
            n=(h&7)+2
            if n==2:
                n=next(it)+1
                if n==1:return bytes(out)
                if n==2:continue
        else:
            n=2+2*next(bits)+next(bits)
            dist=next(it)
        assert 0<dist<=len(out)
        for _ in range(n):out.append(out[-dist])
def index(ix):
    def name(i):return ix[i:ix.index(0,i)].decode().replace(chr(92),'/')
    count,start,dirs,names=struct.unpack_from('<4H',ix)
    assert len(ix)==start+count*16
    for p,q,l,n,z in struct.iter_unpack('<HHIII',ix[start:]):
        yield name(dirs+p)+name(names+q),l*2048,n*2048
def pac(d):
    n=struct.unpack_from('<I',d)[0]
    for j,(o,) in enumerate(struct.iter_unpack('<I',d[4:4+n*4])):
        h=d[o-28:o]
        s=bytes((x-64)%256 for x in h[:12] if x).decode()
        size,compressed=struct.unpack_from('<II',h,12)
        yield j,s,o,size,compressed

def pack(data):
    # 80010004 loads the next flag word immediately after bit 15.
    buf=bytearray(2)
    pos=bit=0
    def emit(x):
        nonlocal bit,pos
        buf[pos+bit//8]|=x<<(bit%8)
        bit+=1
        if bit==16:
            bit=0
            pos=len(buf)
            buf.extend(b'\0\0')
    # Minimum bit-cost parsing, excluding final control-word rounding.
    cost=[0]*(len(data)+1)
    choices=[None]*len(data)
    for i in range(len(data)-1,-1,-1):
        best=(9+cost[i+1],1,0)
        for limit,minimum,cap in ((255,2,5),(8191,3,256)):
            hi=min(cap,len(data)-i)
            lo=minimum
            if lo>hi:continue
            def match(n):
                return data.rfind(data[i:i+n],max(0,i-limit),i+n-1)
            j=match(lo)
            if j<0:continue
            while lo<hi:
                mid=(lo+hi+1)//2
                x=match(mid)
                if x<0:hi=mid-1
                else:lo,j=mid,x
            for length in range(minimum,lo+1):
                bits=12 if limit==255 else 18 if length<=9 else 26
                best=min(best,(bits+cost[i+length],length,i-j))
        cost[i],*choices[i]=best
    i=0
    while i<len(data):
        best,dist=choices[i]
        emit(int(best==1))
        if best==1:buf.append(data[i])
        elif best<=5 and dist<=255:
            emit(0);emit((best-2)>>1);emit(best&1)
            buf.append(dist)
        else:
            emit(1)
            buf.extend([dist&255,(dist>>8)*8+(best-2 if best<=9 else 0)])
            if best>9:buf.append(best-1)
        i+=best
    emit(0);emit(1)
    buf.extend(b'\0\0\0')
    assert unpack(buf)==data
    return bytes(buf)
