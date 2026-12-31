from functools import lru_cache
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

@lru_cache(None)
def fusion(size=12):
    """Native proportional Latin strikes from TakWolf's 2026.11.10 release."""
    assert size in (12, 10, 8)
    return ImageFont.truetype(str(Path(__file__).with_name('fonts') /
                                 f'fusion-pixel-{size}px-proportional-latin.ttf'), size)


# The field is 512x224 displayed at 4:3. Widen columns before the
# display stretches rows. Preserve one blank column even in an 8px slot.

@lru_cache(None)
def glyph(c):
    if c==' ':
        return Image.new('L',(5,11)),5
    face=fusion(10)
    left,top,right,bottom=face.getbbox(c,anchor='ls')
    assert 0<=left<=right<=16 and -8<=top<=bottom<=3,c
    mask=Image.new('L',(16,11))
    ImageDraw.Draw(mask).text((0,8),c,font=face,fill=255,anchor='ls')
    l,_,r,_=mask.getbbox()
    width=(0,2,3,5,6,7,7,7)[r-l]
    ink=mask.crop((l,0,r,11)).resize((width,11),Image.Resampling.NEAREST)
    return ink,min(width+2,8)

@lru_cache(None)
def dialogue_glyph(c):
    """12px Fusion with column expansion for the 4:3 field."""
    if c==' ':
        return Image.new('L',(4,11)),4
    face=fusion(12)
    baseline=10 if c in '()/♪' else 9
    left,top,right,bottom=face.getbbox(c,anchor='ls')
    assert 0<=left<=right<=16 and top+baseline>=0 and bottom+baseline<=11,c
    mask=Image.new('L',(16,11))
    ImageDraw.Draw(mask).text((0,baseline),c,font=face,fill=255,anchor='ls')
    l,_,r,_=mask.getbbox()
    ink=mask.crop((l,0,r,11))
    # 512x224 -> 512x384. Round five-column letters down to eight
    # so ordinary lowercase text keeps a one-pixel gutter at cell edges.
    width=(0,2,3,5,6,8,10,11,13,14)[min(ink.width,9)]
    ink=ink.resize((width,11),Image.Resampling.NEAREST)
    return ink,width+1

def line_mask(text,face=glyph,tracking=0):
    run=[face(c) for c in text]
    mask=Image.new('L',(sum(step+tracking for _,step in run),11))
    x=0
    for ink,step in run:
        mask.paste(ink,(x,0))
        x+=step+tracking
    return mask
