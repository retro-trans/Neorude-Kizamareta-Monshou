"""Validate the English-only exports. Source rows stay in work/source."""
import json,re
from pathlib import Path

root=Path('work/translation/en')
count=0
for path in sorted(root.glob('*.en.json')):
    rows=json.loads(path.read_text('utf8'))
    if not isinstance(rows,dict):raise ValueError(path)
    for key,value in rows.items():
        if not isinstance(value,str) or re.search(r'[\u3040-\u30ff\u3400-\u9fff]',key+value):
            raise ValueError((path,key))
    count+=len(rows)
if not count:raise ValueError('No English records found')
print(count,'English-only rows checked')
