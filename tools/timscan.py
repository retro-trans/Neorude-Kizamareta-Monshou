"""Read original indexed TIMs as visual inventory sheets under ignored work/source."""
from pathlib import Path
import struct,sys
from PIL import Image,ImageDraw
root=Path('work/source')
def preview(p):
    d=p.read_bytes()
    if d[:8] not in (bytes.fromhex('1000000008000000'),bytes.fromhex('1000000009000000')):return
    bits=4 if d[4]==8 else 8
    s=8+struct.unpack_from('<I',d,8)[0]
    w,h=struct.unpack_from('<HH',d,s+8)
    colors=[tuple(((v>>z)&31)*255//31 for z in (0,5,10)) if v else (45,47,52) for v, in struct.iter_unpack('<H',d[20:s])]
    b=d[s+12:]
    image=Image.new('RGB',(16*w//bits,h))
    image.putdata([colors[x] for y in b for x in ((y&15,y>>4) if bits==4 else (y,))])
    return image
if __name__=='__main__':
    for prefix in sys.argv[1:]:
        images=[(p,preview(p)) for p in sorted((root/prefix).rglob('*.tim'))]
        sheet=Image.new('RGB',(1050,4200),'#343e50')
        dr=ImageDraw.Draw(sheet)
        x=y=dy=0
        for p,im in images:
            if im is None:continue
            w=max(100,im.width+4)
            if x+w>1050:y+=dy;x=dy=0
            dr.text((x,y),p.name,fill='yellow')
            sheet.paste(im,(x,y+14))
            x+=w
            dy=max(dy,im.height+19)
        sheet.crop((0,0,1050,y+dy)).save(root/(Path(prefix).stem+'.png'))
