from PIL import Image, ImageDraw, ImageFont
import json, sys
from pathlib import Path

SEARCH_DATE = sys.argv[1]      # YYYY-MM-DD (for title/date context only; data comes from MCP JSON)
TITLE = sys.argv[2]            # e.g. Booster 30 December 2026
OUT = sys.argv[3]
DATA_JSON = sys.argv[4]

PLATFORMS = [('twitter','Twitter'),('facebook','Facebook'),('tiktok','Tiktok'),('youtube','Youtube'),('instagram','Instagram')]
STATUS_ORDER = ['OK','In Progress','Error','Canceled','Expired']
COLORS = {
    'OK': (1,126,250),            # #017EFA  Success
    'In Progress': (80,227,194),  # #50E3C2  In Progress (incl. In Queue)
    'Error': (227,80,122),        # #E3507A  Failed
    'Canceled': (152,3,252),      # #9803FC  Canceled
    'Expired': (60,61,69),        # #3C3D45  Expired
}
BG = (25,31,45)
TITLE_COLOR = (157,164,182)
LABEL_COLOR = (211,217,231)

FONT_DIR = Path(__file__).resolve().parent.parent / 'assets'

def normalize_platform_map(obj):
    """Accept mapping pkey/label -> graph_status dict or full monitoring response."""
    result = {}
    if not isinstance(obj, dict):
        return result
    lower = {str(k).lower(): v for k, v in obj.items()}
    for pkey, label in PLATFORMS:
        val = lower.get(pkey) or lower.get(label.lower())
        if val is None:
            continue
        gs = val.get('graph_status', val) if isinstance(val, dict) else {}
        if isinstance(gs, list) or not isinstance(gs, dict):
            gs = {}
        result[label] = gs
    return result

raw = json.loads(Path(DATA_JSON).read_text())
raw_map = normalize_platform_map(raw)
data = {}
for p, label in PLATFORMS:
    gs = raw_map.get(label, {})
    vals = {k: int(gs.get(k, 0) or 0) for k in ['OK','In Progress','Error','Canceled','Expired']}
    # In Queue digabung ke In Progress (warna sama seperti Job Status platform)
    vals['In Progress'] += int(gs.get('In Queue', 0) or 0)
    data[label] = vals
print(json.dumps(data, indent=1))

W, H = 1600, 475
S = 4
img = Image.new('RGB', (W*S, H*S), BG)
d = ImageDraw.Draw(img)
font_title = ImageFont.truetype(str(FONT_DIR / 'Arimo-700.ttf'), int(round(55*S)))
font_label = ImageFont.truetype(str(FONT_DIR / 'Arimo-400.ttf'), int(round(28*S)))

d.text((60*S, 82*S), TITLE, font=font_title, fill=TITLE_COLOR, anchor='ls')

cy = 289.5
R = 126.0
r_inner = 61.5

# Skip platform yang tidak punya job sama sekali
active = [(p, label) for p, label in PLATFORMS if sum(data[label].values()) > 0]
n = len(active)
spacing = 275.0
centers = [800 + (i - (n - 1) / 2.0) * spacing for i in range(n)]

for (p, label), cx in zip(active, centers):
    vals = data[label]
    total = sum(vals.values())
    d.text((cx*S, 148*S), label, font=font_label, fill=LABEL_COLOR, anchor='ms')
    if total <= 0:
        continue
    angle = -90.0
    bbox = [(cx-R)*S, (cy-R)*S, (cx+R)*S, (cy+R)*S]
    for st in STATUS_ORDER:
        v = vals[st]
        if v <= 0:
            continue
        sweep = 360.0 * v / total
        d.pieslice(bbox, angle, angle + sweep, fill=COLORS[st])
        angle += sweep
    inner_bbox = [(cx-r_inner)*S, (cy-r_inner)*S, (cx+r_inner)*S, (cy+r_inner)*S]
    d.ellipse(inner_bbox, fill=BG)

out_path = Path(OUT)
out_path.parent.mkdir(parents=True, exist_ok=True)
out_img = img.resize((W, H), Image.LANCZOS)
out_img.save(out_path, optimize=True)
print('saved', out_path, out_img.size)
