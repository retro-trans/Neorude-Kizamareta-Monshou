"""Proportional Latin renderer for 16-pixel KROM tiles."""
import keystone as ks
from latin import field,rows
from fusion import dialogue_glyph,Image
from font import encode

SCENE_ENTRY=0x8008f558

def scene_width(c):
    return 8 if c==" " else (dialogue_glyph(c)[1]+3)//4*4

def fixed_font():
    pool=[]
    table=bytearray()
    for c in alphabet:
        table.extend(encode(c)[::-1])
        ink,_=dialogue_glyph(c)
        mask=Image.new("L",(16,11))
        mask.paste(ink,((scene_width(c)-ink.width)//2,0))
        for row in map(rows,[mask.crop((0,y,16,y+1)) for y in range(11)]):
            if row not in pool:pool.append(row)
            table.append(pool.index(row))
        table.append(scene_width(c)//4)
    return bytes(table),b"".join(pool)
from struct import pack,pack_into,unpack_from
import string,re
alphabet=" "+string.ascii_letters+string.digits+"!?.,'-:;"+'"'+"()/+%&"
alphabet+='♪'
assert len(alphabet)==79  # lookup bound in vwf.s
def run(text):
    assert len(text)<=32,text
    text+=' '*(len(text)%2)
    out=bytearray()
    for i in range(0,len(text),2):
        a,b=map(alphabet.index,text[i:i+2])
        out.extend([0xa0+a//3+(32 if not i else 0),1+80*(a%3)+b])
    return bytes(out)
def encode_map(s):
    out=bytearray()
    for x in re.split(r'(@|i[0-9]{3}|%[gh])',s):
        if x=='@':out.extend('＠'.encode('cp932'))
        elif re.fullmatch('i[0-9]{3}|%[gh]',x):out.extend(x.encode())
        else:out.extend(run(x))
    return bytes(out)
# Clear the temporary source before entering the game's original .bss setup.
STUB=0x80082e40
SRC=0x80078060
DEST=0x8008f400
FONT=0x8008f620
HOOK=0x8006bac0
def assemble(code,addr):
    asm=ks.Ks(ks.KS_ARCH_MIPS,ks.KS_MODE_MIPS32|ks.KS_MODE_LITTLE_ENDIAN)
    return bytes(asm.asm('.set noreorder\n'+code,addr)[0])
def patch_exe(exe):
    import resources
    d=bytearray(resources.overlay(exe,'boot'))
    def put(a,b):
        p=a-0x8000f800
        assert not any(d[p:p+len(b)])
        d[p:p+len(b)]=b
    assert unpack_from('<I',d,16)[0]==0x80012c58
    pack_into('<I',d,16,STUB)
    d[0x48d08:0x48d1c]=bytes.fromhex('ff0082307fff4224000000000800e0037c00422c')
    small=field()
    table,pool=fixed_font()
    offset=FONT+len(small)-0x80090000
    asm=open('tools/vwf.s').read().replace('FIXED_TABLE',str(offset)).replace('ROW_POOL',str(offset+len(table)))
    code=assemble(asm,DEST)
    entry=SCENE_ENTRY+8
    assert DEST+len(assemble(asm.split("scene_entry:")[0],DEST))==SCENE_ENTRY
    assert d[0x3ff70:0x3ff7c]==bytes.fromhex("b0000a240800400151000924")
    d[0x3ff70:0x3ff78]=assemble(f"j {entry:#x}\nnop",0x8004f770)
    shadow=DEST+len(assemble(asm.split('shadow:')[0],DEST))
    # Keep the original lhu in the jump delay slot.
    assert d[0x5c348:0x5c350]==bytes.fromhex('427803000000a495')
    assert d[0x5c38c:0x5c390]==bytes.fromhex('06006012')
    d[0x5c348:0x5c34c]=assemble(f'j {shadow:#x}',0x8006bb48)
    d[0x5c38c:0x5c390]=bytes.fromhex('0600601a') # blez s3,8006bba8
    assert len(code)<=FONT-DEST
    payload=code.ljust(FONT-DEST,b'\0')+small+table+pool
    payload+=bytes(-len(payload)%4)
    # The PSX tile loop ORs foreground over shadow index 1. Odd ink
    # indices keep overlapping strokes identical to unobstructed strokes.
    shade=DEST+len(payload)
    ramp=assemble("""
    # Card prompts use a separate CLUT with ink only at index 15.
    bne $s3,$zero,last
    addiu $a2,$zero,15
    sltiu $t8,$s1,9
    beq $t8,$zero,last
    addiu $a2,$zero,15
    sltiu $t8,$s1,2
    bne $t8,$zero,top
    sll $a2,$s1,1
    j 0x8006bb58
    addiu $a2,$a2,-1
top:
    addiu $a2,$zero,3
last:
    j 0x8006bb58
    nop
""",shade)
    # Tail-call the original DrawSync. Mirror the supplied ink for
    # colored prompts and only shade the field parchment color pair.
    palette=shade+len(ramp)
    setup=assemble("""
    lhu $t0,30($s0)
    addiu $t1,$zero,0x421
    bne $t0,$t1,flat
    addiu $t1,$zero,0x4210
    bne $a2,$t1,flat
    nop
    addiu $t0,$zero,0x4ab8
    sh $t0,2($s0)
    addiu $t0,$zero,0x10c9
    sh $t0,6($s0)
    addiu $t0,$zero,0x0ca8
    sh $t0,10($s0)
    addiu $t0,$zero,0x0c86
    sh $t0,14($s0)
    addiu $t0,$zero,0x0865
    sh $t0,18($s0)
    addiu $t0,$zero,0x0443
    sh $t0,22($s0)
    addiu $t0,$zero,0x0422
    j 0x80014588
    sh $t0,26($s0)
flat:
    sh $t0,6($s0)
    sh $t0,10($s0)
    sh $t0,14($s0)
    sh $t0,18($s0)
    sh $t0,22($s0)
    j 0x80014588
    sh $t0,26($s0)
""",palette)
    assert d[0x5c350:0x5c358]==bytes.fromhex('0f00062421500000')
    assert d[0x5c254:0x5c25c]==bytes.fromhex('6251000c020006a6')
    d[0x5c350:0x5c354]=assemble(f'j {shade:#x}',0x8006bb50)
    d[0x5c254:0x5c258]=assemble(f'jal {palette:#x}',0x8006ba54)
    payload+=ramp+setup
    assert len(payload)<0xb80
    put(SRC,payload)
    put(STUB,assemble(f"""
    lui $t0,0x8008
    addiu $t0,$t0,-32672
    lui $t1,0x8009
    addiu $t1,$t1,-3072
    addiu $t2,$zero,{len(payload)}
copy:
    lw $t3,0($t0)
    addiu $t2,$t2,-4
    sw $t3,0($t1)
    sw $zero,0($t0)
    addiu $t0,$t0,4
    bne $t2,$zero,copy
    addiu $t1,$t1,4
    j 0x80012c58
    nop
""",STUB))
    assert unpack_from('<I',d,HOOK-0x8000f800)[0]==0x0c013ddc
    pack_into('<I',d,HOOK-0x8000f800,0x0c000000|(DEST&0xfffffff)>>2)
    assert len(d)==len(exe)
    return d



