import labels,credits
"""Other PAC assets. Preserve all indices and unchanged compressed payloads."""
from nrk import *
import re
from latin import ui_mask
from vwf import encode_map
from font import encode
from records import records
targets={'ITEMBOX/SCREVE00.PAC':{'screve00.txt'},'MAINGAME/GAMEBASE.PAC':{'iteminfo.itm'},
         'TITLE.PAC':{'hazime.tim','tuduki.tim','hazime_r.tim','tuduki_r.tim'}}
targets['MAINGAME/GAMEBASE.PAC'].add('pause.tim')
targets['MAINGAME/BASETIM.PAC']={'pause.tim'}
targets['DEMO/GRAPH00.PAC']={'telop_02.tim'}
targets['TITLE.PAC'].update(['title.tim','sabrogo0.tim','sabrogo1.tim','rafau.tim','rafau_r.tim'])
targets['STAFROLL.PAC']={'end_'+n+('.tim' if len(n)==2 else '.pac') for n in credits.roles}
buttons={'conf.tim':'Config','gback.tim':'Back','nextp.tim':'NEXT PAGE','mae.tim':'Prev','tugi.tim':'Next'}
targets['ITEMBOX/ITEMBOX.PAC']=set(buttons)
targets['DEMO/CARDVIEW.PAC']={'yes.tim','no.tim','cm_end.tim'}
buttons.update({'cm_end.tim':'EXIT','yes.tim':'Yes','no.tim':'No'})
targets['ITEMBOX/ITEMBOX.PAC'].update(s+'.tim' for s in labels.places)
targets['DEMO/TELOP.PAC']={s+'.tim' for s in labels.chapters}
targets['CONFIG/CONFIG.PAC']={s+'.tim' for s in labels.config}|{'mousel.tim','mouser.tim','nomber.tim'}
targets['WORLDMAP.PAC']={x+'.tim' for x in labels.world}
for i in ('01','04','06','09','11','13','14','20'):targets['MEMORY/M'+i+'.PAC']={'m'+i+'.bin'}
for i in '012B':
    for j in '12345':targets['BATTLE/BATTLE'+i+j+'.PAC']={'btlhelp.bin'}
scene_titles={'00':'stitle1','04':'stitle3','06':'stitle4','07':'etitle4','09':'etitle2','10':'stitle5'}
for i,s in scene_titles.items():targets['SCENE/SC'+i+'.PAC']={s+'.tim'}
overlays={'OVR/'+n+'.OVR':n for n in ('GAME','BATTLE','DEMO','SCENE')}
for n in overlays.values():targets['OVPAC/'+n+'.PAC']={n.lower()+'.ovr'}
# The post-save dialog uses full-width cells via the shared KROM hook.
save_dialog={0x160,0x178,0x190,0x198,0x1a0,0x1b0}
def overlay(b,n):
    out=bytearray(b)
    if n in ('boot','DEMO'):
        # Both copies store UV and dimensions independently of the TIM.
        uv=0x71f30 if n=='boot' else 0x13968
        assert b[uv:uv+16]==bytes.fromhex('207218100d00b400d86618100d007400')
        for name in ('tugi.tim','mae.tim'):
            x,y=skill_buttons[name]
            struct.pack_into('<4B',out,uv,(x-832)*4,y,60,16)
            uv+=8
    if n=='SCENE':
        from vwf import SCENE_ENTRY,assemble
        assert b[0x7bf8:0x7c00]==bytes.fromhex('dc3d010c25204400')
        assert b[0x6280:0x6284]==bytes.fromhex('04001124')
        out[0x7bf8:0x7bfc]=assemble(f'jal {SCENE_ENTRY:#x}',0x80097bf8)
        # Same two 256-pixel strips. Let the second one display 96 pixels.
        from font import SCENE_PIXELS
        assert b[0x5b20:0x5b24]==bytes.fromhex('14000224')
        assert SCENE_PIXELS%16==0 and SCENE_PIXELS<=352
        # The scene setup calls the width setter after initialization.
        assert b[0x59a4:0x59ac]==bytes.fromhex('9d62020c14000524')
        out[0x59a8]=out[0x5b20]=SCENE_PIXELS//16
        return bytes(out)
    lines=json.loads(Path('work/translation/en',n+'.en.json').read_text())
    for k,t in lines.items():
        i=int(k,16)
        if n=='GAME' and i in save_dialog:raw=encode(t)
        elif t.startswith('%s'):
            raw=b'%s'+encode_map(t[2:])
            assert b[i:i+2]==b'%s' and b'%' not in raw[2:]
        elif n=='boot' and k=='71d64':
            raw=b''.join(encode_map(t[j:j+20].ljust(20)) for j in range(0,60,20))
        else:raw=encode_map(t)
        old=b[i:b.index(0,i)]
        assert old.count(bytes.fromhex('8197'))==t.count('@')
        assert re.findall(rb'i[0-9]{3}',old)==re.findall(rb'i[0-9]{3}',raw)
        if n=='DEMO' and i in (0x47c,0x49c,0x4a4,0x4ac,0x4bc,0x4cc):
            raw=encode_map(t.ljust(len(old)))
        assert len(raw)<=len(old)
        out[i:i+len(old)]=raw.ljust(len(old),bytes(1))
    return bytes(out)
# Free rectangles on the item screen texture page (coordinates in VRAM words).
# The game draws these two quads at 60x16 regardless of texture size.
skill_buttons={'mae.tim':(880,134),'tugi.tim':(832,146)}
def title(b,s):
    if s in skill_buttons:
        assert len(b)==256 and struct.unpack_from('<HH',b,60)==(6,16)
        b=b[:52]+struct.pack('<I4H',492,*skill_buttons[s],15,16)+bytes(480)
    w,h=struct.unpack_from('<HH',b,60)
    w*=4
    assert len(b)==64+w*h//2
    label='New Game' if s.startswith('hazime') else 'Continue'
    label='Rafau Cave' if s.startswith('rafau') else buttons.get(s,label)
    glyphs=ui_mask(label,w-10 if s=='cm_end.tim' else w-2)
    left=(w-glyphs.width)//2
    mask={(left+x,y+(h-16)//2) for y in range(glyphs.height)
          for x in range(glyphs.width) if glyphs.getpixel((x,y))}
    assert all(0<=i<w and 0<=j<h for i,j in mask)
    def color(x,y):
        if s=='cm_end.tim':
            # Preserve the original bevel around the 40 x 17 gold face.
            if 4<=x<44 and 3<=y<20:return 8 if (x,y) in mask else 1
            return b[64+(y*w+x)//2]>>(4*(x%2))&15
        if s in ('yes.tim','no.tim'):
            if (x,y) in mask:return 1
            return 15 if x<2 or x>w-3 or y<1 or y>h-2 else 12
        if s in buttons:
            if (x,y) in mask:return 0
            return 14 if not x or x==w-1 or not y or y==h-1 else 3
        if h==24:
            return min(15,3*max(0,abs(y-12)-3)+max(0,abs(x-w//2)-43))
        if (x,y) in mask:return 1
        if any((x+i,y+j) in mask for i in (-1,0,1) for j in (-1,0,1)):return 9
        return 15
    return b[:64]+bytes(color(x,y)+16*color(x+1,y) for y in range(h) for x in range(0,w,2))
def extra(b,s):
    trans=json.loads(Path('work/translation/en',s[:-4]+'.en.json').read_text())
    if s=='btlhelp.bin':
        rows=[]
        for i,jp in enumerate(b.decode('cp932').splitlines()):
            t=trans[str(i)]
            assert t.count('@')==jp.count('\uff20')
            raw=bytearray(encode_map(t))
            for j in range(1,len(raw),2):
                if raw[j] in (10,13):raw[j]+=231
            rows.append(raw)
        result=b'\r\n'.join(rows)+b'\r\n'
        assert len(result)<=len(b)
        return result.ljust(len(b),bytes(1))
    pieces=re.split(r'([\uff20\uff05\uff0b\uff0f]|t[0-9])',b[:-1].decode('cp932'))
    i=0
    out=bytearray()
    for x in pieces:
        if len(x)<=3:out.extend(x.encode('cp932'))
        else:
            out.extend(encode(trans[str(i)].ljust(len(x))))
            i+=1
    assert i==len(trans) and len(out)==len(b)-1
    return bytes(out)+bytes(1)
def other(b,s,corpus):
    if s.startswith(('end_','sabrogo','title.')):return credits.draw(b,s)
    if s.endswith('.bin'):return extra(b,s)
    if s.endswith('.ovr'):return overlay(b,s[:-4].upper())
    if s.endswith('.tim') and s not in buttons and s not in targets['TITLE.PAC']:return labels.labels(b,s)
    if s.endswith('.tim'):return title(b,s)
    n=s[:-4]
    rows=corpus[n]['rows']
    assert b==(Path('work/source')/corpus[n]['path']).read_bytes()
    trans=json.loads(Path('work/translation/en',n+'.en.json').read_text())
    assert set(trans)==set(rows)
    if s.endswith('.txt'):
        out=bytearray(b)
        for k,row in rows.items():
            i=row['offset']
            a=row['jp']
            t=trans[k]
            assert re.findall('[@/]',t)==[chr(ord(c)-0xfee0) for c in a if ord(c) in (0xff20,0xff0f)]
            t=t[:-1].ljust(len(a)-1)+t[-1] if t.endswith(('@','/')) else t.ljust(len(a))
            raw=encode(t)
            assert len(raw)==2*len(a)
            out[i:i+len(raw)]=raw
    else:
        out=bytearray(b[:1088])
        for k,row in rows.items():
            r,c=map(int,row['info'].split('.'))
            start=8+12*r
            t=trans[k]
            assert row['jp'].count('&n')==t.count('&n')
            raw=b'&n'.join(encode_map(z) for z in t.split('&n'))
            assert len(t.split('@'))<=3 and max(map(len,t.split('@')))<=32
            struct.pack_into('<H',out,start+c*2,len(out)-start)
            out.extend(raw+b'\0')
        assert len(out)<=len(b)
        out.extend(bytes(len(b)-len(out)))
    return bytes(out)
def replace(d,k,corpus):
    rows=list(pac(d))
    out=bytearray(d[:rows[0][2]-28])
    changed=set()
    for j,s,o,u,v in rows:
        struct.pack_into('<I',out,4+4*j,len(out)+28)
        header=bytearray(d[o-28:o+16])
        payload=d[o+16:o+struct.unpack_from('<I',d,o)[0]]
        assert len(payload)==(v+3)&~3
        if s in targets[k]:
            if s.endswith('.pac'):
                assert d[o+4]==0 and u==v
                [(j2,n,i,a,c)]=pac(payload)
                assert i==36 and n==s[:-4]+'.tim'
                old=unpack(payload[52:52+c])
                assert old==next(Path('work/source',k).glob('*-'+s+'/*-'+n)).read_bytes()
                new=credits.draw(old,n)
                raw=pack(new)
                assert unpack(raw)==new and len(new)==a
                payload=bytearray(payload[:52]+raw+bytes(-len(raw)%4))
                struct.pack_into('<I',payload,24,len(raw))
                struct.pack_into('<I',payload,36,len(payload)-36)
                struct.pack_into('<II',header,12,len(payload),len(payload))
                struct.pack_into('<I',header,28,len(payload)+16)
                changed.add(s)
                out.extend(header+payload)
                continue
            old=unpack(payload[:v])
            assert len(old)==u and old==next(Path('work/source',k).glob('*-'+s)).read_bytes()
            new=other(old,s,corpus)
            cache=Path('work/source/cache')/hashlib.sha256(new).hexdigest()
            if cache.exists():packed=cache.read_bytes()
            else:
                packed=pack(new)
                if '--write' in __import__('sys').argv:cache.write_bytes(packed)
            assert unpack(packed)==new
            if s in skill_buttons:
                assert k=='ITEMBOX/ITEMBOX.PAC' and len(new)==544
                struct.pack_into('<I',header,12,len(new))
            else:assert len(old)==len(new)
            payload=packed+bytes(-len(packed)%4)
            struct.pack_into('<I',header,16,len(packed))
            struct.pack_into('<I',header,28,16+len(payload))
            changed.add(s)
        out.extend(header+payload)
    assert changed==targets[k]
    print(k,'free bytes',len(d)-len(out))
    assert len(out)<=len(d)
    out.extend(d[len(out):])
    for (_,s,o,u,v),(_,s2,a,u2,v2) in zip(rows,pac(out),strict=True):
        assert s==s2 and (u==u2 or s in changed and (s.endswith('.pac') or s in skill_buttons))
        if s not in changed:assert out[a-28:a+16+v2]==d[o-28:o+16+v]
    return out

