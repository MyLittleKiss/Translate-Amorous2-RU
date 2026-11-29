import collections, os, pathlib, sys
import UnityPy

root = pathlib.Path(os.environ["APPDATA"]) / "Amorous2/game/Amorous2_Win64_v1.1.1/Amorous2_Data"
keys = [b"Explore club Amorous", b"Design a brand new fursona", b"Character Creator", b"Support Us"]
for path in sorted(root.iterdir()):
    if not (path.suffix == ".assets" or path.name.startswith("level")) or not path.is_file():
        continue
    env = UnityPy.load(str(path))
    matches = []
    classes = collections.Counter()
    for obj in env.objects:
        classes[obj.type.name] += 1
        if obj.type.name in ("MonoBehaviour", "TextAsset"):
            raw = obj.get_raw_data()
            found = [k.decode() for k in keys if k.lower() in raw.lower()]
            if found:
                try:
                    tree = obj.read_typetree()
                    fields = [k for k,v in tree.items() if isinstance(v,str)]
                except Exception as exc:
                    fields = [str(exc)]
                matches.append((obj.path_id,obj.type.name,found,fields))
    print(path.name, classes["MonoBehaviour"], classes["TextAsset"], matches[:20], flush=True)
