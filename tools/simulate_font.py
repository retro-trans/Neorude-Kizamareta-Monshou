"""Execute the patched R3000 tiles in Unicorn and compare against the TTF."""
import sys
from pathlib import Path
from PIL import Image,ImageChops
from unicorn import Uc,UC_ARCH_MIPS,UC_MODE_MIPS32
from unicorn.mips_const import UC_MIPS_REG_S3,UC_MIPS_REG_SP,UC_MIPS_REG_RA,UC_MIPS_REG_S1,UC_MIPS_REG_A0,UC_MIPS_REG_V0
import vwf,font,fusion
from build import version

out=Path('work/ui')/('fusion-'+version)
out.mkdir(parents=True,exist_ok=True)
cpu=Uc(UC_ARCH_MIPS,UC_MODE_MIPS32)
cpu.mem_map(0,0x200000)
exe=vwf.patch_exe(Path('work/source/boot.exe').read_bytes())
cpu.mem_write(0x10000,bytes(exe[2048:]))
cpu.emu_start(vwf.STUB,0x80012c58,count=20000)
def render(text,fixed=False,scene=False):
    cpu.reg_write(UC_MIPS_REG_SP,0x80130000)
    raw=font.encode(text) if fixed else vwf.run(text)
    cpu.mem_write(0x110000,raw+b'\0\0')
    canvas=Image.new('L',(8*len(raw),16))
    target=canvas.copy()
    x=0
    for c in text:
        ink,step=(fusion.dialogue_glyph if fixed else fusion.glyph)(c)
        target.paste(ink,(x+((vwf.scene_width(c)-ink.width)//2 if fixed else 0),2))
        x+=vwf.scene_width(c) if scene else 16 if fixed else step
    assert x<=canvas.width
    dest=0
    for i in range(0,len(raw),2):
        cpu.reg_write(UC_MIPS_REG_S3,1)
        cpu.reg_write(UC_MIPS_REG_RA,0x80120000)
        cpu.reg_write(UC_MIPS_REG_S1,0x80110000+i)
        cpu.reg_write(UC_MIPS_REG_A0,int.from_bytes(raw[i:i+2],'big'))
        cpu.emu_start(vwf.SCENE_ENTRY if scene else 0x8004f770 if fixed else vwf.DEST,0x80120000,count=8000)
        assert cpu.reg_read(UC_MIPS_REG_S3)==(1 if fixed else 0xffffffff)
        assert cpu.reg_read(UC_MIPS_REG_V0)==0x8008ff80
        tile=Image.frombytes('1',(16,16),bytes(cpu.mem_read(0x8ff80,32)))
        canvas.paste(tile,(dest,0))
        dest+=4*int.from_bytes(cpu.mem_read(0x13001c,4),'little') if scene else 16
    if scene:assert dest==x
    assert not ImageChops.difference(canvas,target).getbbox(),text
    return canvas

def check_palette():
    from unicorn.mips_const import UC_MIPS_REG_A1,UC_MIPS_REG_A2
    from struct import unpack
    for ink,shadow in [(0x421,0x4210),(0x7fff,0x421),(0x421,0x1234),(0x1f,0x4210)]:
        for n,color in enumerate((ink,shadow)):
            cpu.mem_write(0x110000+n*4,bytes((color>>b&31)<<3 for b in (0,5,10)))
        cpu.reg_write(UC_MIPS_REG_SP,0x80130000)
        cpu.reg_write(UC_MIPS_REG_A0,0x80110000)
        cpu.reg_write(UC_MIPS_REG_A1,0x80110004)
        cpu.reg_write(UC_MIPS_REG_A2,0x80110008)
        cpu.emu_start(0x8006b9a4,0x80014588,count=300)
        pal=unpack('<16H',cpu.mem_read(0x8f178,32))
        assert not any(pal[::2])
        if (ink,shadow)==(0x421,0x4210):
            assert pal[1::2]==(0x4ab8,0x10c9,0xca8,0xc86,0x865,0x443,0x422,0x421)
        else:
            assert pal[1::2]==(shadow,)+(ink,)*7
    print('Parchment gradient and flat palette fallbacks passed')

def check_tile_effects():
    """Execute the game caller through the VRAM upload boundary."""
    from unicorn.mips_const import UC_MIPS_REG_A1,UC_MIPS_REG_A2
    for text in ['Ow','fi','Me','WW','av','it']:
        mask=render(text)
        for bold in (0,1):
            cpu.reg_write(UC_MIPS_REG_SP,0x80130000)
            cpu.reg_write(UC_MIPS_REG_A0,0x80110000)
            cpu.reg_write(UC_MIPS_REG_A1,0x80110100)
            cpu.reg_write(UC_MIPS_REG_A2,bold)
            cpu.emu_start(0x8006ba80,0x8006bc08,count=15000)
            packed=cpu.mem_read(0x8f198,128)
            actual=[n for c in packed for n in (c&15,c>>4)]
            for i,pixel in enumerate(actual):
                x,y=i%16,i//16
                shadow=not bold and x and y and mask.getpixel((x-1,y-1))
                want=(15 if bold else max(3,min(15,y*2-1))) if mask.getpixel((x,y)) else 1 if shadow else 0
                assert pixel==want,(text,bold,x,y,pixel,want)
    print('Card and field foreground/shadow tests passed')

if __name__=='__main__':
    check_palette()
    check_tile_effects()
    for c in vwf.alphabet:
        render(c,True)
        render(c+"ga",True,True)
        for n in range(8):render(' '*n+c+'Wm')
    preview=Image.new('RGB',(512,224),'#172039')
    samples=["N-no, I didn't...",'Huh... Oh, thank you.',"...Sheel, you run an item shop?",'And you came to these ruins','to look for old tools?',* [vwf.alphabet[i:i+28] for i in range(0,len(vwf.alphabet),28)],'W'*32]
    for i,s in enumerate(samples):
        m=render(s,i<2,i<2)
        preview.paste('#fff8df',(32,10+23*i,32+m.width,26+23*i),m)
    preview.resize((512,384),Image.Resampling.NEAREST).save(out/'simulation.png')
    print('Passed',len(vwf.alphabet),'fixed glyphs and',8*len(vwf.alphabet),'field runs')

def check_capture(path,text,x,y,scene=False):
    """Sample the middle of each PSX scanline in a bilinear 4:3 capture."""
    frame=Image.open(path).convert('L')
    assert frame.size==(512,384)
    mask=render(text,scene,scene)
    width=mask.getbbox()[2]
    observed=Image.new('L',(width,16))
    for j in range(16):
        row=int((y+j+.5)*384/224)
        observed.paste(frame.crop((x,row,x+width,row+1)),(0,j))
    ink=observed.point(lambda p:255 if p<(100 if scene else 90) else 0)
    expected=mask.crop((0,0,width,16))
    diff=ImageChops.difference(expected,ink)
    errors=diff.histogram()[255]
    print(path,text,errors,'mismatches in',width*16,'pixels')
    assert errors==0

if __name__=='__main__' and '--check' in sys.argv:
    # Reference frames from the build that introduced the scene advances.
    out=Path('work/ui/fusion-0.1.24')
    check_capture(out/'ygg.png','Ygg',9,176,True)
    check_capture(out/'ygg.png',"D-don't touch me!",137,176,True)
    check_capture(out/'ygg.png','Stop poking me!',137,192,True)
    check_capture(out/'scene.png','doze off because I',137,176,True)
    check_capture(out/'field.png','W-what is it?',155,76)
    check_capture(out/'children.png','Oh!',155,60)
    check_capture(out/'children.png','Could that be one of',155,76)
    check_capture(out/'children.png','the children I brought...?',155,92)
