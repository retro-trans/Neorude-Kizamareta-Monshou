def encode(line):
    def fw(c):
        if c=='♪':return c
        if c==' ':return '　'
        if c=="'":return '’'
        if c=='-':return '－'
        return chr(ord(c)+0xfee0)
    return ''.join(x if x.startswith('_') else ''.join(map(fw,x)) for x in re.split('(_[a-zA-Z][0-9]*)',line)).encode('cp932')
import re


# Scene sprites start at x=136. Leave 24 pixels for the right border/prompt.
SCENE_PIXELS=352
TOKEN=re.compile(r'_[a-zA-Z][0-9]*')

def width(text):
    from vwf import scene_width
    return sum(map(scene_width,TOKEN.sub('',text)))

def fits(text):
    from vwf import scene_width
    # SCENE +5dd0 switches texture strips at 64 VRAM words. Never let
    # the switch consume part of a variable-width character.
    x=0
    for c in TOKEN.sub('',text):
        end=x+scene_width(c)
        if x<256<end or end>=SCENE_PIXELS:return False
        x=end
    return True

def wrap_row(row):
    # Minimize scrolling, then prefer longer lines without a stranded word.
    words=row.split(' ')
    best={len(words):(0,0,[])}
    for i in reversed(range(len(words))):
        options=[]
        for j in range(i+1,len(words)+1):
            segment=' '.join(words[i:j])
            if not fits(segment):break
            if j not in best:continue
            count,cost,rest=best[j]
            n=width(segment)
            penalty=(SCENE_PIXELS-n)**2 if rest else max(0,100-n)**2*3
            if rest and TOKEN.sub('',words[j-1]) in ('I','a','an','the','my','your'):
                penalty+=12000
            options.append((1+count,cost+penalty,[segment]+rest))
        if options:best[i]=min(options)
    if 0 not in best:raise ValueError(row)
    return '_R'.join(best[0][2])

def wrap(line):
    # Reflow only the text within a page. Preserve pauses, speaker, emphasis,
    # speed, explicit empty rows and breaks across page controls.
    parts=re.split('(_[iI])',line)
    for i in range(0,len(parts),2):
        page=parts[i]
        rows=page.split('_R')
        if len(rows)>1 and not re.search(r'_[aAfF]', '_R'.join(rows[1:])) and all(TOKEN.sub('',r).strip() for r in rows):
            merged=wrap_row(' '.join(rows))
            separate='_R'.join(map(wrap_row,rows))
            if separate.count('_R')>=2 and merged.count('_R')<separate.count('_R'):
                parts[i]=merged
                continue
        parts[i]='_R'.join(map(wrap_row,rows))
    result=''.join(parts)
    assert TOKEN.findall(result.replace('_R',' '))==TOKEN.findall(line.replace('_R',' '))
    return result
