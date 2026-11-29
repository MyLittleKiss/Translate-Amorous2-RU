import csv
import os
from pathlib import Path
import struct

import UnityPy

project = Path(__file__).parent
game = Path(os.environ["APPDATA"]) / "Amorous2/game/Amorous2_Win64_v1.1.1/Amorous2_Data"
name = "sharedassets0.assets"
main_menu = 12780
translations = {}
for translation_file in (project / "Manual-RU.tsv", project / "Auto-RU.tsv"):
    with translation_file.open(encoding="utf-8-sig", newline="") as file:
        for a, b in list(csv.reader(file, delimiter="\t"))[1:]:
            if a.strip() and b.strip(): translations[a.strip().casefold()] = b
translations.update({
    "♥ support us": "♥ ПОДДЕРЖАТЬ ИГРУ",
    "⌂ home": "⌂ ГЛАВНАЯ",
    "⚙ settings": "⚙ НАСТРОЙКИ",
    "○ exit": "○ ВЫХОД",
    "support amorous 2": "ПОДДЕРЖАТЬ AMOROUS 2",
    "would you like to support the game on patreon?": "Хочешь поддержать игру на Patreon?",
    "maybe later": "МОЖЕТ, ПОЗЖЕ",
    "window mode": "Режим окна",
    "intimacy studio": "СТУДИЯ БЛИЗОСТИ",
    "explore moments, animations and dialogue with the cast.": "Смотри сцены и анимации, знакомься с репликами персонажей.",
})

def serialized_string(value):
    data = value.encode("utf-8")
    return struct.pack("<I", len(data)) + data + bytes(-len(data) % 4)

from collections import defaultdict

groups = defaultdict(list)
with (project / "Extracted-strings.tsv").open(encoding="utf-8-sig", newline="") as file:
    for row in csv.DictReader(file, delimiter="\t"):
        groups[row["Asset"]].append(row)

output = project / "manual-preview"
output.mkdir(exist_ok=True)
for filename, rows in groups.items():
    patches = defaultdict(list)
    seen_offsets = set()
    for row in rows:
        source = row["English"]
        target = translations.get(source.strip().casefold())
        if target:
            if source.isupper():
                target = target.upper()
            key = (int(row["PathID"]), int(row["Offset"]))
            if key in seen_offsets:
                continue
            seen_offsets.add(key)
            patches[int(row["PathID"])].append(
                (int(row["Offset"]), serialized_string(source), serialized_string(target))
            )
    if not patches:
        continue
    env = UnityPy.load(str(game / filename))
    assets_file = None
    for obj in env.objects:
        if obj.path_id not in patches:
            continue
        raw = obj.get_raw_data()
        for offset, old, new in sorted(patches[obj.path_id], reverse=True):
            if raw[offset:offset + len(old)] != old:
                raise ValueError(f"{filename}, object {obj.path_id}, offset {offset}: source differs")
            raw = raw[:offset] + new + raw[offset + len(old):]
        obj.set_raw_data(raw)
        assets_file = obj.assets_file
    if assets_file is None:
        raise ValueError(f"No matching objects in {filename}")
    (output / filename).write_bytes(assets_file.save())
    print(filename, sum(len(items) for items in patches.values()))
