"""Add agent-era tools, skills libraries and classics to data-projects.json (idempotent)."""
import json
from pathlib import Path
h = Path(__file__).parent
base = json.load(open(h / "src-projects-merged-v1.json")) if (h / "src-projects-merged-v1.json").exists() else json.load(open(h / "data-projects.json"))
if not (h / "src-projects-merged-v1.json").exists():
    json.dump(base, open(h / "src-projects-merged-v1.json", "w"))
have = {p["r"].lower() for p in base}
NAMES = {"mattpocock/skills": "mattpocock/skills", "anthropics/skills": "anthropics/skills", "craigsc/cmux": "cmux (craigsc)",
         "kunchenguid/lavish-axi": "lavish", "affaan-m/ECC": "ECC", "addyosmani/agent-skills": "addyosmani/agent-skills",
         "alirezarezvani/claude-skills": "claude-skills (410)", "ComposioHQ/awesome-claude-skills": "awesome-claude-skills"}
added = 0
for f in ("agent-tools.json", "skills-classics.json", "gtan.json"):
    for p in json.load(open(h / f)):
        if p["r"].lower() in have:
            continue
        p["n"] = NAMES.get(p["r"], p["n"])
        p["status"] = "archived" if p["arch"] else ("stale" if p["c90"] == 0 else "active")
        p["fund"] = None
        base.append(p); have.add(p["r"].lower()); added += 1
json.dump(base, open(h / "data-projects.json", "w"))
print("added", added, "total", len(base))
