import csv,re
from pathlib import Path
p=Path(r'E:\Amorous2-RU')
source={}
with (p/'Extracted-strings.tsv').open(encoding='utf-8-sig',newline='') as f:
    for r in csv.DictReader(f,delimiter='\t'): source.setdefault(r['English'].strip(),r['English'].strip())
rows=[]
with (p/'Auto-RU.tsv').open(encoding='utf-8-sig',newline='') as f: rows=list(csv.reader(f,delimiter='\t'))
for i,row in enumerate(rows):
    if i==0 or len(row)<2: continue
    en,ru=row[0],row[1]
    tags=re.findall(r'<sprite\s*=[^>]+>',en,flags=re.I)
    if tags:
        found=re.findall(r'<sprite\s*=[^>]+>',ru,flags=re.I)
        for x in found: ru=ru.replace(x,'',1)
        for tag in tags: ru += ' '+tag
        row[1]=ru.strip()
with (p/'Auto-RU.tsv').open('w',encoding='utf-8-sig',newline='') as f: csv.writer(f,delimiter='\t').writerows(rows)
print('tag-bearing translations repaired')
