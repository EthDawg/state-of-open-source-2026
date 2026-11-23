"""Which listing sites each repo's README shows a badge or link for (Trendshift id, openalternative, Product Hunt, Hacker News...). Run: python3 scan_badges.py > data-badges.json"""
import json, re, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
repos = sorted({p["r"] for p in json.load(open("data-projects.json"))} | {p["r"] for p in json.load(open("data-p2f.json"))}, key=str.lower)
def one(r):
    p = subprocess.run(["gh","api","-H","Accept: application/vnd.github.raw",f"repos/{r}/readme"],capture_output=True,text=True)
    t = p.stdout if p.returncode==0 else ""
    o = {}
    m = re.search(r"trendshift\.io/(?:api/badge/)?repositories/(\d+)", t)
    if m: o["trendshift"] = int(m.group(1))
    m = re.search(r"producthunt\.com/(?:posts|products)/([\w-]+)", t)
    if m: o["producthunt"] = m.group(1)
    if re.search(r"openalternative\.co", t): o["openalternative"] = True
    m = re.search(r"news\.ycombinator\.com/item\?id=(\d+)", t)
    if m: o["hn"] = int(m.group(1))
    if re.search(r"deepwiki\.com", t): o["deepwiki"] = True
    m = re.search(r"discord\.(?:gg|com/invite)/([\w-]+)", t)
    if m: o["discord"] = m.group(1)
    return r.lower(), o
with ThreadPoolExecutor(8) as ex:
    out = dict(ex.map(one, repos))
print(json.dumps({k:v for k,v in out.items() if v}))
print(sum('trendshift' in v for v in out.values()), sum(bool(v) for v in out.values()), len(out), file=sys.stderr)
