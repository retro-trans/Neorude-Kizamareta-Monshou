"""MSB-first Fusion Pixel rows for PSX tiles and TIM textures."""
from fusion import glyph,fusion,Image,ImageDraw

def rows(mask):
    return mask.convert("1",dither=Image.Dither.NONE).tobytes()

def field():
    from vwf import alphabet
    return b''.join(bytes([step])+rows(ink) for ink,step in map(glyph,alphabet))

def bitmap(text,limit=1000,small=False):
    for size,spacing in ((10,1),(8,1),(8,0)):
        if small and size>8:continue
        data=bytearray()
        for c in text:
            mask=Image.new("L",(16,15))
            ImageDraw.Draw(mask).text((0,12 if size==10 else 11),c,font=fusion(size),fill=255,anchor="ls")
            if c==" ":
                data.extend(bytes([size//2-1])+bytes(15))
                continue
            l,t,r,b=mask.getbbox()
            assert r-l<=8
            data.extend(bytes([r-l+spacing])+rows(mask.crop((l,0,r,15))))
        if sum(data[::16])<=limit:return data
    raise ValueError((text,limit))

def ui_mask(text,limit,small=False):
    """Widen each strike for 512x224 display, fitting the visible ink only."""
    for size in ([8] if small else [10,8]):
        data=bitmap(text,small=size==8)
        letters=[]
        for pos in range(0,len(data),16):
            mask=Image.frombytes('1',(8,15),bytes(data[pos+1:pos+16]))
            box=mask.getbbox()
            letters.append(mask.crop((0,0,box[2],15)) if box else None)
        for scale,gap in [(1.72,2),(1.62,2),(1.6,1),(1.5,1),(1.35,1),(1.25,1),(1,1)]:
            if size==10 and scale<1.5:break
            widths=[int(m.width*scale+.5) if m else size//2 for m in letters]
            length=sum(widths)+gap*(len(letters)-1)
            if length>limit:continue
            result=Image.new('1',(length,15))
            x=0
            for m,w in zip(letters,widths):
                if m:result.paste(m.resize((w,15),Image.Resampling.NEAREST),(x,0))
                x+=w+gap
            return result
    raise ValueError((text,limit))
