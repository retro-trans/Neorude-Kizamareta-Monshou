"""Check NRS layout against the actual packed glyph advances."""
from pathlib import Path
import json,re,sys
from PIL import Image
from simulate_font import render,out,check_capture
from font import wrap, TOKEN, SCENE_PIXELS
from vwf import fixed_font,alphabet

def pages(s):
    return re.split('_[iI]',s)

def check():
    from resources import overlay
    scene=overlay(Path('work/source/OVR/SCENE.OVR').read_bytes(),'SCENE')
    for pos in (0x5b20,0x59a8):
        assert int.from_bytes(scene[pos:pos+2],'little')*16==SCENE_PIXELS
    data,_=fixed_font()
    steps=dict(zip(alphabet,[4*x for x in data[13::14]],strict=True))
    count=rows=wide=maximum=0
    examples=[]
    for p in sorted(Path('work/translation/en').glob('scene*.en.json')):
        for key,line in json.loads(p.read_text()).items():
            count+=1
            result=wrap(line)
            assert result.replace('_R',' ')==line.replace('_R',' ')
            for page in pages(result):
                lines=[]
                for row in page.split('_R'):
                    text=TOKEN.sub('',row)
                    if not text:continue
                    x=0
                    for c in text:
                        start=x
                        x+=steps[c]
                        assert not start<256<x,(p,key,text)
                    assert x<SCENE_PIXELS,(p,key,text)
                    maximum=max(maximum,x)
                    rows+=1
                    wide+=x>256
                    lines.append(text)
                if p.name=='scene00.en.json' and key in ('0894','092c') and lines:
                    examples.append(lines)
    print(count,'records,',rows,'nonempty rows,',wide,'using second strip, longest',maximum)
    preview=Image.new('RGB',(512,112),'#1e2635')
    for j,lines in enumerate(examples):
        assert len(lines)<=2
        y=56*j+4
        preview.paste('#f6e3c5',(2,y,510,y+48))
        for x,top,text in [(9,y+8,'Ygg')]+[(137,y+8+i*16,t) for i,t in enumerate(lines)]:
            m=render(text,True,True)
            preview.paste('#18121a',(x,top,x+m.width,top+m.height),m)
    preview.resize((512,192),Image.Resampling.NEAREST).save(out/'layout.png')
    if '--check' in sys.argv:
        for name,lines in zip(('0894','092c'),examples,strict=True):
            for i,t in enumerate(lines):
                check_capture(out/(name+'.png'),t,137,176+i*16,True)
if __name__=='__main__':check()
