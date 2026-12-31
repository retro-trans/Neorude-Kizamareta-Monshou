"""Redraw role captions without overwriting the staff names."""
import struct
from latin import ui_mask
from fusion import dialogue_glyph,line_mask
roles={
'00':(294,395,{104:'Director',135:'Story',164:'Character Design',192:'Music'}),
'01':(268,385,{33:'3D Map Art',119:'3D Character Art',143:'World Map Art',164:'2D Art',199:'Battle Effects'}),
'02':(10,104,{22:'Sound Effects',46:'Lead Programmer',70:'Battle Code',94:'Additional Code',157:'Opening Movie',206:'3D Cutscenes'}),
'03':(252,369,{43:'Event Direction',68:'Event Text',91:'Event Code'}),
'0402':(12,124,{31:'Package Design',55:'Illustration'}),
'0412':(12,124,{36:'Manual',72:'Quality Control'}),
'0502':(12,124,{19:'Playtesters'}),
'0600':(12,124,{44:'Development Tools',78:'Web Design'}),
'0610':(12,124,{35:'Producer'})}
subtitle='The Engraved Crest'
def mask(t,x,y,limit=168,right=False):
    m=ui_mask(t,limit)
    x-=m.width if right else m.width//2
    for j in range(m.height):
        for i in range(m.width):
            if m.getpixel((i,j)):yield x+i,y+j-8
def draw(b,s):
    if s=='title.tim':
        pix=[v for c in b[64:] for v in (c&15,c>>4)]
        pix[176*20:]=[15]*(176*20)
        for x,y in mask(subtitle,88,31):pix[y*176+x]=0
        return b[:64]+bytes(a+16*c for a,c in zip(pix[::2],pix[1::2]))
    w,h=struct.unpack_from('<HH',b,540)
    w*=2
    assert len(b)==544+w*h
    pal=struct.unpack_from('<256H',b,20)
    white=max(range(256),key=lambda i:sum(pal[i]>>j&31 for j in (0,5,10)))
    pix=bytearray(b[544:])
    if s.startswith('sab'):
        left=128 if s=='sabrogo1.tim' else 0
        title=line_mask(subtitle,dialogue_glyph,1)
        assert title.width<=196
        ink={(x+(198-title.width)//2,y+18) for y in range(title.height)
             for x in range(title.width) if title.getpixel((x,y))}
        for y in range(h):
            for x in range(w):
                a=x+left
                pix[y*w+x]=white if (a,y) in ink else 1 if any((a+i,y+j) in ink for i in (-1,0,1) for j in (-1,0,1)) else 0
    else:
        n=s[4:-4]
        l,r,rows=roles[n]
        def row(l,r,y,t):
            for j in range(y-6,y+7):
                a=(y+7 if j>=y else y-7)*w
                pix[j*w+l:j*w+r]=pix[a+l:a+r]
            for x,j in mask(t,r,y,r-l,right=True):pix[j*w+x]=white
        for y,t in rows.items():row(l,r,y,t)
        if n=='00':
            row(339,478,28,'Neorude')
            row(339,478,43,subtitle)
            row(365,448,82,'Staff')
    return b[:544]+pix
