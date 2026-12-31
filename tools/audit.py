"""Run following verify.py. Keep original strings in the ignored source tree."""
from build import *
from collections import Counter
import hashlib
groups={n:g for n,g in corpus.items() if g['rows']}
extras={}
en=Path('work/translation/en')
for p in en.glob('*.en.json'):
    n=p.name[:-8]
    if n in groups:continue
    if n in resources.overlays.values():source=Path('OVR',n+'.OVR')
    elif n=='boot':source=Path('boot.exe')
    else:source=next(Path('work/source').rglob('*-'+n+'.bin')).relative_to('work/source')
    b=(Path('work/source')/source).read_bytes()
    rows={}
    def record(k,i,z):
        jp=z.decode('cp932')
        rows[k]=dict(jp=jp,offset=i,sha256=hashlib.sha256(z).hexdigest(),controls=re.findall('＠|%s|i[0-9]{3}',jp))
    if n=='btlhelp':
        pos=0
        for z in b.splitlines():
            record(str(len(rows)),pos,z)
            pos+=len(z)+2
    elif n.startswith('m'):
        pos=0
        for x in re.split(r'([＠％＋／]|t[0-9])',b[:-1].decode('cp932')):
            z=x.encode('cp932')
            if len(x)>3:record(str(len(rows)),pos,z)
            pos+=len(z)
    else:
        for k in json.loads(p.read_text()):
            i=int(k,16)
            record(k,i,b[i:b.index(0,i)])
    extras[n]=dict(path=source.as_posix(),rows=rows)
groups.update(extras)
out={}
count=0
for n,g in sorted(groups.items()):
    rows=g['rows']
    trans=json.loads((en/(n+'.en.json')).read_text())
    assert rows.keys()==trans.keys(),n
    ids=list(rows)
    digests={k:r['sha256'] for k,r in rows.items()}
    out[n]=dict(path=g['path'],count=len(ids),source=digests,
        batches=[[ids[i],ids[min(i+79,len(ids)-1)]] for i in range(0,len(ids),80)])
    count+=len(rows)
report=dict(build=version,logical=count,verifiedOccurrences=count+19*len(extras['btlhelp']['rows']),
    groups=out,assets={k:sorted(v) for k,v in resources.targets.items()})
print(count,report['verifiedOccurrences'])
dest=Path('docs/coverage.json')
if dest.exists():
    old=json.loads(dest.read_text())
    for n,g in old['groups'].items():
        assert g['source']==out[n]['source'],('Source changed. Review before updating the baseline.',n)
if '--write' in sys.argv:
    Path('work/source/extra.json').write_text(json.dumps(extras,ensure_ascii=False),encoding='utf8')
    dest.write_text(json.dumps(report,indent=1))
