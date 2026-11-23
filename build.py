"""Inline data-projects.json and data-policies.json into src.html -> index.html."""
from pathlib import Path
h = Path(__file__).parent
s = (h/"src.html").read_text()
s = s.replace("__PROJ__", (h/"data-projects.json").read_text().strip()).replace("__POL__", (h/"data-policies.json").read_text().strip()).replace("__DOCS__", (h/"data-docs.json").read_text().strip()).replace("__META__", (h/"data-meta.json").read_text().strip()).replace("__FORKS__", (h/"forks-measured.json").read_text().strip())
import json, base64
ppl = json.loads((h/"people.json").read_text())
for q in ppl:
    raw = (h/"people"/f"{q['u']}.jpg").read_bytes()
    mime = "image/png" if raw[:4] == b"\x89PNG" else "image/jpeg"
    q["img"] = f"data:{mime};base64," + base64.b64encode(raw).decode()
s = s.replace("__PEOPLE__", json.dumps(ppl))
logos = {}
import io
from PIL import Image
def small(f):
    im = Image.open(f); im = im.convert("RGBA"); im.thumbnail((64, 64), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, "WEBP", quality=84, method=6)
    return "data:image/webp;base64," + base64.b64encode(b.getvalue()).decode()
for d in ("logos", "logos-p2f"):
    for f in (h/d).glob("*.png"):
        logos[f.stem] = small(f)
s = s.replace("__LOGOS__", json.dumps(logos))
s = s.replace("__GIT__", (h/"data-git.json").read_text().strip()).replace("__PLATFORM__", (h/"data-platform.json").read_text().strip())
s = s.replace("__FEATURES__", (h/"data-features.json").read_text().strip())
s = s.replace("__BADGES__", (h/"data-badges.json").read_text().strip())
s = s.replace("__P2F__", (h/"data-p2f.json").read_text().strip())
s = s.replace("__TTREASON__", (h/"traction-reasons.json").read_text().strip())
s = s.replace("__KINDS__", (h/"data-kinds.json").read_text().strip()).replace("__KIND222__", (h/"data-kind222.json").read_text().strip())
(h/"index.html").write_text(s)
