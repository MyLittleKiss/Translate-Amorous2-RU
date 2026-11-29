import csv, json, re, time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import quote
from urllib.request import urlopen, Request

BASE = Path(__file__).parent
src = BASE / 'Extracted-strings.tsv'
manual = BASE / 'Manual-RU.tsv'
out = BASE / 'Auto-RU.tsv'

known = {}
with manual.open(encoding='utf-8-sig', newline='') as f:
    for row in csv.reader(f, delimiter='\t'):
        if len(row) >= 2 and row[0].strip(): known[row[0].strip()] = row[1]

rows = list(csv.DictReader(src.open(encoding='utf-8-sig'), delimiter='\t'))
texts = []
for r in rows:
    s = r['English'].strip()
    if s and re.search('[A-Za-z]', s) and s not in known and s not in texts:
        texts.append(s)

def translate(s):
    q = quote(s, safe='')
    url = f'https://translate.googleapis.com/translate_a/single?client=gtx&sl=en&tl=ru&dt=t&q={q}'
    for attempt in range(3):
        try:
            data = json.loads(urlopen(Request(url, headers={'User-Agent':'Mozilla/5.0'}), timeout=20).read())
            return ''.join(x[0] for x in data[0] if x and x[0])
        except Exception:
            time.sleep(1 + attempt)
    return ''

result = dict(known)
with ThreadPoolExecutor(max_workers=8) as pool:
    jobs = {pool.submit(translate, s): s for s in texts}
    for i, job in enumerate(as_completed(jobs), 1):
        s = jobs[job]
        try: result[s] = job.result()
        except Exception: result[s] = ''
        if i % 100 == 0: print(f'{i}/{len(texts)}')

with out.open('w', encoding='utf-8-sig', newline='') as f:
    w = csv.writer(f, delimiter='\t')
    w.writerow(['Оригинал','Перевод'])
    for s in texts:
        if result.get(s): w.writerow([s, result[s]])
print(f'written={sum(bool(result.get(s)) for s in texts)} total={len(texts)}')
