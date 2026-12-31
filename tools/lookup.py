"""Look up an English line, source ID or RAM address. Local source only."""
import sys,json,argparse
from pathlib import Path
from vwf import encode_map
from font import wrap,encode
from build import corpus,output
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('query')
    parser.add_argument('--ram',type=Path)
    args=parser.parse_args()
    ram=args.ram.read_bytes() if args.ram else None
    print(output)
    extra=Path('work/source/extra.json')
    if extra.exists():corpus.update(json.loads(extra.read_text('utf8')))
    for name,g in corpus.items():
        path=Path('work/translation/en',name+'.en.json')
        en=json.loads(path.read_text()) if path.exists() else {}
        for key,r in g['rows'].items():
            text=en.get(key,'')
            rid=name+'/'+key
            if args.query.casefold() not in (rid+' '+text+' '+r['jp']).casefold():continue
            print(rid,g['path'],r['controls'],r['sha256'][:12])
            print(r['jp'],'=>',text or '[pending]')
            if ram and text:
                if name.endswith('_form'):b=encode_map(text.split('@')[0][:30])[:10]
                elif name.startswith('scene'):b=encode(wrap(text))
                elif name.startswith('m') or name=='screve00':b=encode(text[:5])
                else:b=encode_map(text.split('&n')[0].split('@')[0][:10])[:10]
                p=ram.find(b)
                print('RAM',hex(0x80000000+p) if p>=0 else 'no match')
if __name__=='__main__':main()
