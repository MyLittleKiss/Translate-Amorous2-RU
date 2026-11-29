import csv, pathlib, os, shutil, datetime
import UnityPy

ROOT = pathlib.Path(os.environ.get('AMOROUS2_DATA_ROOT', r'C:\Users\MyLittleKiss\AppData\Roaming\Amorous2\game\Amorous2_Win64_v1.1.1\Amorous2_Data'))
BASE = pathlib.Path(__file__).parent
translations = {}
with (BASE/'Manual-RU.tsv').open(encoding='utf-8-sig') as f:
    for row in csv.reader(f, delimiter='\t'):
        if len(row) >= 2 and row[0] != 'Оригинал': translations[row[0]] = row[1]

def walk(v):
    if isinstance(v, dict):
        for k, x in list(v.items()):
            if isinstance(x, str) and x in translations: v[k] = translations[x]
            else: walk(x)
    elif isinstance(v, list):
        for x in v: walk(x)

changed=[]
for p in sorted(ROOT.iterdir()):
    if not (p.is_file() and (p.suffix == '.assets' or p.name.startswith('level'))): continue
    env=UnityPy.load(str(p)); count=0
    for obj in env.objects:
        if obj.type.name != 'MonoBehaviour': continue
        try:
            tree=obj.read_typetree(); before=repr(tree); walk(tree)
            if repr(tree)!=before:
                obj.save_typetree(tree); count += 1
        except Exception:
            continue
    if count:
        env.save(p=str(p)); changed.append((p.name,count))
print('changed', changed)
