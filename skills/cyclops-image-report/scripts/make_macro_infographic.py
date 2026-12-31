from PIL import Image
import subprocess, sys, datetime, json, tempfile
from pathlib import Path

DATE = sys.argv[1]   # YYYY-MM-DD
OUT = sys.argv[2]
DATA_JSON = sys.argv[3]

MONTHS = ['January','February','March','April','May','June','July','August','September','October','November','December']
d = datetime.date.fromisoformat(DATE)
date_label = f"{d.day} {MONTHS[d.month-1]} {d.year}"

CATS = ['Campaign', 'Booster', 'Mass Report']

HERE = Path(__file__).resolve().parent
single_script = HERE / 'make_monitoring_infographic.py'
out_path = Path(OUT)
out_path.parent.mkdir(parents=True, exist_ok=True)

raw = json.loads(Path(DATA_JSON).read_text())
# accept category keys case-insensitively
lower = {str(k).lower(): v for k, v in raw.items()} if isinstance(raw, dict) else {}
parts = []
for cat in CATS:
    cat_data = lower.get(cat.lower())
    if cat_data is None:
        cat_data = {}
    part = out_path.parent / f".{out_path.stem}_{cat.lower().replace(' ', '_')}.png"
    part_json = out_path.parent / f".{out_path.stem}_{cat.lower().replace(' ', '_')}.json"
    part_json.write_text(json.dumps(cat_data, ensure_ascii=False))
    title = f"{cat} {date_label}"
    subprocess.run([sys.executable, str(single_script), DATE, title, str(part), str(part_json)], check=True)
    parts.append(part)
    try: part_json.unlink()
    except OSError: pass

imgs = [Image.open(p).convert('RGB') for p in parts]
w = max(i.width for i in imgs)
h = sum(i.height for i in imgs)
canvas = Image.new('RGB', (w, h), (25,31,45))
y = 0
for im in imgs:
    canvas.paste(im, (0, y))
    y += im.height
canvas.save(out_path, optimize=True)
for p in parts:
    p.unlink(missing_ok=True)
print('saved', out_path, canvas.size)
