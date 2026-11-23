"""Per-repo docs inventory, stance excerpt, Discord counts and media links. Run: python3 collect_docs.py > data-docs.json"""
import json, re, subprocess, sys, time, base64, urllib.request

PROJ = json.load(open("data-projects.json"))
DOCS = {
    "vision": ["VISION.md", "PHILOSOPHY.md", "MANIFESTO.md", "PRINCIPLES.md", "docs/VISION.md", "docs/vision.md"],
    "contributing": ["CONTRIBUTING.md", ".github/CONTRIBUTING.md", "docs/CONTRIBUTING.md", "CONTRIBUTING.rst", "CONTRIBUTING"],
    "conduct": ["CODE_OF_CONDUCT.md", ".github/CODE_OF_CONDUCT.md"],
    "governance": ["GOVERNANCE.md", ".github/GOVERNANCE.md", "MAINTAINERS.md", "MAINTAINERS", "OWNERS"],
    "security": ["SECURITY.md", ".github/SECURITY.md"],
    "agents": ["AGENTS.md", "CLAUDE.md", "GEMINI.md", ".clinerules", ".cursorrules"],
    "roadmap": ["ROADMAP.md", "docs/ROADMAP.md"],
    "ai_policy": ["AI_POLICY.md", ".github/AI_POLICY.md", "docs/AI_POLICY.md"],
}

def gh(path):
    r = subprocess.run(["gh", "api", path], capture_output=True, text=True)
    return json.loads(r.stdout) if r.returncode == 0 and r.stdout.strip() else None

def text(repo, path):
    j = gh(f"repos/{repo}/contents/{path}")
    if isinstance(j, dict) and j.get("content"):
        try: return base64.b64decode(j["content"]).decode("utf-8", "replace")
        except Exception: return None
    return None

def first_para(md, limit=320):
    out = []
    for line in md.splitlines():
        t = line.strip()
        if not t or t.startswith(("#", "<", "!", "[!", "|", "```", "---", ">")) or t.startswith("[![") :
            if out: break
            continue
        out.append(t)
        if len(" ".join(out)) > limit: break
    s = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", " ".join(out))
    s = re.sub(r"[*_`]", "", s)
    return s[:limit].rsplit(" ", 1)[0] + ("…" if len(s) > limit else "") if s else None

def section(md, names):
    m = re.search(r"^#{1,3}\s*(?:[^\n]*?)(%s)[^\n]*\n" % "|".join(names), md, re.I | re.M)
    if not m: return None, None
    return m.group(0).strip("# \n"), first_para(md[m.end():])

def discord(code):
    try:
        req = urllib.request.Request(f"https://discord.com/api/v10/invites/{code}?with_counts=true", headers={"User-Agent": "DiscordBot (state-of-oss research, 1.0)"})
        with urllib.request.urlopen(req, timeout=10) as r:
            j = json.load(r)
        return {"code": code, "name": (j.get("guild") or {}).get("name"), "members": j.get("approximate_member_count"), "online": j.get("approximate_presence_count")}
    except Exception as e:
        return {"code": code, "error": str(e)[:60]}

out = {}
for p in PROJ:
    r = p["r"]
    meta = gh(f"repos/{r}") or {}
    root = gh(f"repos/{r}/contents/") or []
    names = {x["name"] for x in root if isinstance(x, dict)}
    dot = gh(f"repos/{r}/contents/.github") or []
    dnames = {".github/" + x["name"] for x in dot if isinstance(x, dict)}
    docsd = gh(f"repos/{r}/contents/docs") or []
    docnames = {"docs/" + x["name"] for x in docsd if isinstance(x, dict)} if isinstance(docsd, list) else set()
    allnames = names | dnames | docnames
    have = {k: next((f for f in fs if f in allnames), None) for k, fs in DOCS.items()}
    have["pr_template"] = next((f for f in allnames if "pull_request_template" in f.lower()), None)
    have["issue_templates"] = ".github/ISSUE_TEMPLATE" in dnames
    readme = text(r, "README.md") or text(r, "readme.md") or ""
    stance_src, stance = None, None
    if have["vision"]:
        v = text(r, have["vision"]) or ""
        stance_src, stance = have["vision"], first_para(v)
    if not stance:
        h, para = section(readme, ["philosophy", "principles", "non-goals", "vision", "why ", "mission", "goals", "manifesto"])
        if para: stance_src, stance = f"README · {h[:40]}", para
    contrib_line = None
    if have["contributing"]:
        c = text(r, have["contributing"]) or ""
        contrib_line = first_para(c, 260)
    blob = readme + " " + (meta.get("homepage") or "")
    codes = list(dict.fromkeys(re.findall(r"discord\.(?:gg|com/invite)/([A-Za-z0-9-]+)", blob)))[:2]
    yt = list(dict.fromkeys(re.findall(r"https?://(?:www\.)?(?:youtube\.com/watch\?v=[\w-]+|youtu\.be/[\w-]+|youtube\.com/@[\w.-]+)", readme)))[:3]
    docsite = meta.get("homepage") or None
    out[r.lower()] = {
        "docs": have, "discussions": meta.get("has_discussions"), "stance": stance, "stance_src": stance_src,
        "contrib": contrib_line, "discord": [discord(c) for c in codes], "youtube": yt, "site": docsite,
    }
    print("ok", r, file=sys.stderr)
    time.sleep(0.4)
print(json.dumps(out, indent=1))
