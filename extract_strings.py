import csv, os, pathlib, re, struct
import UnityPy

project = pathlib.Path(__file__).parent
root = pathlib.Path(os.environ["APPDATA"]) / "Amorous2/game/Amorous2_Win64_v1.1.1/Amorous2_Data"
with (project / "Manual-RU.tsv").open(encoding="utf-8-sig") as file:
    translations = {row[0].casefold(): row[1] for row in list(csv.reader(file, delimiter="\t"))[1:]}

def strings(raw):
    offset = 0
    while offset + 4 <= len(raw):
        size = struct.unpack_from("<I", raw, offset)[0]
        end = offset + 4 + ((size + 3) & ~3)
        if 2 <= size <= 8192 and end <= len(raw) and not any(raw[offset+4+size:end]):
            try:
                value = raw[offset+4:offset+4+size].decode("utf-8")
                if all(c.isprintable() or c in "\r\n\t" for c in value) and re.search("[a-zA-Z]", value):
                    yield offset, end, value
                    offset = end
                    continue
            except UnicodeDecodeError:
                pass
        offset += 4

with (project / "Extracted-strings.tsv").open("w", encoding="utf-8-sig", newline="") as file:
    writer = csv.writer(file, delimiter="\t")
    writer.writerow(["Asset", "PathID", "Offset", "English", "Russian", "Class"])
    for path in sorted(root.iterdir()):
        if not path.is_file() or not (path.suffix == ".assets" or re.fullmatch(r"level\d+", path.name)):
            continue
        env = UnityPy.load(str(path))
        for obj in env.objects:
            if obj.type.name not in ("MonoBehaviour", "TextAsset"):
                continue
            kind = obj.type.name
            if kind == "MonoBehaviour":
                try:
                    script = obj.parse_as_object(check_read=False).m_Script
                    kind = script.deref_parse_as_object().m_ClassName
                except (FileNotFoundError, ValueError, AttributeError, KeyError):
                    pass
            for offset, end, value in strings(obj.get_raw_data()):
                if " " in value or value.casefold() in translations:
                    writer.writerow([path.name, obj.path_id, offset, value, translations.get(value.strip().casefold(),""), kind])

