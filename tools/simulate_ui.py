"""Preview the translated 4bpp UI tiles at the game's display aspect."""
from pathlib import Path
from PIL import Image, ImageDraw
from build import version, resources
import struct

def check_button_layout():
    page=Path('work/source/ITEMBOX/ITEMBOX.PAC')
    # Match both draw tables against the generated TIMs, including
    # the UV origin. Checking the artwork alone misses stale UVs.
    tables=[]
    for name,path,offset in [('boot','boot.exe',0x71f30),('DEMO','OVR/DEMO.OVR',0x13968)]:
        patched=resources.overlay((Path('work/source')/path).read_bytes(),name)
        tables.append(patched[offset:offset+16])
    used=set()
    for path in sorted(page.glob('*.tim')):
        key=path.name.split('-',1)[1]
        data=path.read_bytes()
        if key in resources.buttons:data=resources.other(data,key,{})
        x,y,w,h=struct.unpack_from('<4H',data,56)
        cells={(i,j) for i in range(x,x+w) for j in range(y,y+h)}
        assert not used.intersection(cells),key
        used.update(cells)
        if key in resources.skill_buttons:
            offset=0 if key=='tugi.tim' else 8
            for table in tables:
                u,v,width,height,page_id,clut=struct.unpack_from('<4BHH',table,offset)
                assert (page_id*64+u//4,v,width,height)==(x,y,w*4,h),key
                assert (clut%64*16,clut//64)==struct.unpack_from('<HH',data,12)
        if key in ('mae.tim','tugi.tim','conf.tim','gback.tim'):
            assert (w,h)==(15,16) and 832<=x<=896-w and 0<=y<=256-h
            mask=resources.ui_mask(resources.buttons[key],58)
            pixels=bytes(n for v in data[64:] for n in (v&15,v>>4))
            actual=Image.frombytes('L',(60,16),pixels).point(lambda v:255 if v==0 else 0)
            expected=Image.new('L',(60,16))
            expected.paste(mask,((60-mask.width)//2,0))
            assert actual.tobytes()==expected.tobytes(),key

def preview():
    check_button_layout()
    out=Path('work/ui')/('fusion-'+version)
    out.mkdir(parents=True,exist_ok=True)
    pages=['CONFIG/CONFIG.PAC','ITEMBOX/ITEMBOX.PAC','WORLDMAP.PAC',
           'DEMO/TELOP.PAC','DEMO/CARDVIEW.PAC','MAINGAME/BASETIM.PAC']
    canvas=Image.new('RGB',(864,2400),'#152334')
    draw=ImageDraw.Draw(canvas)
    heights=[0]*3
    count=0
    for page in pages:
        for key in sorted(resources.targets[page]):
            if not key.endswith('.tim'):continue
            raw=next((Path('work/source')/page).glob('*-'+key)).read_bytes()
            data=resources.other(raw,key,{})
            w,h=struct.unpack_from('<HH',data,60)
            w*=4
            assert len(data)==64+w*h//2
            if key in resources.skill_buttons:
                assert len(raw)==256 and (w,h)==(60,16)
            else:assert len(raw)==len(data)
            indices=bytes(n for v in data[64:] for n in (v&15,v>>4))
            tile=Image.frombytes('L',(w,h),indices)
            name=key[:-4]
            # Show the ink with uniform contrast, independent of palette swaps.
            value=0
            if name in resources.labels.world or name=='pause':value=6
            if name in resources.labels.places:
                value={'dimen1':9,'shou1':1,'kori1':1,'yasiki1':2,'tokei1':7}[name]
                tile=tile.crop((0,h-16,w,h))
            if name in ('yes','no'):value=1
            if name=='cm_end':value=8
            if name in ('mousel','mouser','nomber'):tile=tile.crop((0,0,w,10))
            ink=tile.point(lambda v:255 if v==value else 0)
            assert ink.getbbox(),key
            ink=ink.resize((w,round(tile.height*384/224)),Image.Resampling.NEAREST)
            col=heights.index(min(heights))
            x,y=288*col+12,heights[col]+5
            draw.text((x,y),f'{key}   {w} x {h}',fill='#91bcd9')
            canvas.paste('#32465b',(x,y+16,x+w,y+16+ink.height))
            canvas.paste('white',(x,y+16,x+w,y+16+ink.height),ink)
            heights[col]+=ink.height+27
            count+=1
    assert max(heights)<=canvas.height
    canvas.crop((0,0,canvas.width,max(heights))).save(out/'tiles.png')
    print(count,'UI tiles')
if __name__=='__main__':preview()

