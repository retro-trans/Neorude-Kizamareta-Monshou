"""Build new text tiles using the original PSX palette indices and our Latin font."""
from latin import ui_mask
import struct
config={
'batcom00':'Icon (L)','batcom01':'Party (L)','batcom02':'Use skill','batcom0a':'Icon (R)','batcom1a':'Party (R)',
'battle':'Fight','commnd00':'Acceleration','commnd01':'Inventory','commnd04':'Change camera','commnd05':'Pause','commnd06':'OK',
'commnd07':'Cursor assist','diamok00':'Cursor type','diamok01':'Cursor speed','diamok02':'Controls','diamok04':'Exit','kettei':'Assign Confirm to a button|on the controller.',
'nasi':'None','type':'Type','suta':'Stack commands','komand':'Commands','kasuta':'Custom','window':'Open window','win_s':'Window style',
'tokushu':'Special','hanten':'Flip icons','kougeki':'Attack','ridatu':'Escape','bougyo':'Guard','camera_r':'Camera (R)','camera_l':'Camera (L)',
'normal':'Norm','minimam':'Max value too low','sta_cans':'Start to cancel','bunsan':'Split','cngp_r':'Party (R)','cngp_l':'Party (L)',
'cancel':'Cancel','cskip':'Skip cursor','openwin':'Assign Open Window|or Inventory to a|controller button.'}
chapters={f'etitle{i}':f'Chapter {i}|End' for i in range(1,5)}
chapters.update(stitle1='Chapter 1|A Girl, a Pirate and Kids',stitle2='Chapter 2|Seal of Binding',stitle3='Chapter 3|Lost Child',stitle4='Chapter 4|A Kind Child',stitle5='Final Chapter|Paradise Lost')
places={'dimen1':'Dimension Gate','kori1':'Snow Maze','shou1':'Rafau Cave','tokei1':'Tower of Time','yasiki1':"Howard's Manor"}
world=dict(zip(('p%02d'%i for i in range(1,14)),['Snow Maze','Rafau Cave',"Howard's Manor",'Tower of Time','Dimension Gate','Homes','Square','Main Street','Airship Dock','Tavern','Alfau','Shops','World Map']))
def labels(d,s):
    name=s[:-4]
    w,h=struct.unpack_from('<HH',d,60)
    w*=4
    assert len(d)==64+w*h//2
    pix=[v for c in d[64:] for v in (c&15,c>>4)]
    # Use the existing opaque near-black entry behind modal warnings.
    # Index zero-color texels show the Config labels through the red tint.
    bg={'kettei':5,'openwin':3,'cskip':1}.get(name,15)
    def fill(top,end,color):
        pix[top*w:end*w]=[color]*((end-top)*w)
    def draw(label,mid,ink=0,sy=1,start=None):
        tiny=name in ('mousel','mouser','nomber')
        limit={'type':43,'nomber':26}.get(name,w-(8 if name in world else 2))
        mask=ui_mask(label,limit,tiny)
        x=(w-mask.width)//2 if start is None else start
        for y in range(mask.height):
            for i in range(mask.width):
                if mask.getpixel((i,y)):
                    for j in range(sy):
                        yy=mid+sy*(y-8)+j
                        assert 0<=x+i<w and 0<=yy<h,(s,x+i,yy)
                        pix[yy*w+x+i]=ink
    if name=='pause':
        fill(0,h,15)
        draw('Pause',h//2,6)
    elif name=='type':
        fill(0,h,15)
        draw('Type',8,start=14)
    elif name=='telop_02':
        fill(0,h,15)
        draw('Play the full game to see what happens next!',h//2,0)
    elif name in world:
        for y in range(4,h-4):
            for x in range(3,w-3):pix[y*w+x]=12
        draw(world[name],h//2,6)
    elif name in places:
        # These five TIMs share white at index 0, but not a dark ink.
        ink={'dimen1':9,'shou1':1,'kori1':1,'yasiki1':2,'tokei1':7}[name]
        fill(h-16,h,0)
        draw(places[name],h-8,ink)
    elif name in ('mousel','mouser','nomber'):
        fill(0,9 if name!='nomber' else 10,7 if name!='nomber' else 15)
        if name=='nomber':
            draw('Fast',5,start=0)
            draw('Slow',5,start=102)
        else:draw('L' if name=='mousel' else 'R',5)
    else:
        fill(0,h,bg)
        if name in chapters:
            a,b=chapters[name].split('|')
            draw(a,13)
            draw(b,h-12)
        else:
            lines=config[name].split('|')
            for i,line in enumerate(lines):draw(line,h//2+(2*i-len(lines)+1)*8)
    return d[:64]+bytes(a+16*b for a,b in zip(pix[::2],pix[1::2]))
