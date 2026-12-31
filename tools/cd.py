"""PS1 Mode 2 Form 1 only."""
from struct import pack_into
def double(x):
    return (x<<1)^(0x11d if x&128 else 0)
undo={i^double(i):i for i in range(256)}
def parity(data,major,minor,mult,inc):
    a=bytearray(major*2)
    for i in range(major):
        p=(i>>1)*mult+(i&1)
        x=y=0
        for _ in range(minor):
            y^=data[p]
            x=double(x^data[p])
            p=(p+inc)%(major*minor)
        a[i]=undo[double(x)^y]
        a[i+major]=a[i]^y
    return a
def sector(raw,payload):
    assert len(raw)==2352 and raw[15]==2 and not raw[18]&32
    assert raw[16:20]==raw[20:24] and len(payload)==2048
    b=bytearray(raw)
    b[24:2072]=payload
    edc=0
    for x in b[16:2072]:
        edc^=x
        for _ in range(8):edc=(edc>>1)^(0xd8018001 if edc&1 else 0)
    pack_into('<I',b,2072,edc)
    b[12:16]=bytes(4)
    b[2076:2248]=parity(b[12:],86,24,2,86)
    b[2248:]=parity(b[12:],52,43,86,88)
    b[12:16]=raw[12:16]
    return b
