"""Measure agent-era tools with the same fields as data-projects.json. Run: python3 measure_agent_tools.py > agent-tools.json"""
import json, re, subprocess, sys

REPOS = {
    "herdrdev/herdr": "agent", "manaflow-ai/cmux": "agent", "ParadevAI/Paradev": "agent", "smtg-ai/claude-squad": "agent",
    "kunchenguid/firstmate": "agent", "kunchenguid/no-mistakes": "agent", "kunchenguid/lavish-axi": "agent",
    "kunchenguid/gnhf": "agent", "kunchenguid/treehouse": "agent", "kunchenguid/axi": "agent",
    "standardagents/dmux": "agent", "johannesjo/parallel-code": "agent", "stravu/crystal": "agent",
    "wainmann/agent-manager": "agent", "craigsc/cmux": "agent",
}
if len(sys.argv) > 1:
    REPOS = json.load(open(sys.argv[1]))
NOW = "2026-11-22T00:00:00Z"; D90 = "2026-08-24T00:00:00Z"; D180 = "2026-05-26T00:00:00Z"

def api(path, headers=False):
    args = ["gh", "api", "-i" if headers else "", path]
    out = subprocess.run([a for a in args if a], capture_output=True, text=True)
    return out.stdout if out.returncode == 0 else None

def count(path):
    raw = api(path + ("&" if "?" in path else "?") + "per_page=1", headers=True)
    if raw is None: return None
    head, _, body = raw.partition("\r\n\r\n") if "\r\n\r\n" in raw else raw.partition("\n\n")
    m = re.search(r'[?&]page=(\d+)>; rel="last"', head)
    if m: return int(m.group(1))
    try: return len(json.loads(body))
    except Exception: return 0

rows = []
for r, c in REPOS.items():
    meta = api(f"repos/{r}")
    if not meta: print(f"skip {r}", file=sys.stderr); continue
    m = json.loads(meta)
    contrib = api(f"repos/{r}/contributors?per_page=100")
    top = None
    if contrib:
        cs = json.loads(contrib)
        tot = sum(x["contributions"] for x in cs) or 1
        top = round(cs[0]["contributions"] / tot, 3) if cs else None
    root = api(f"repos/{r}/contents/")
    names = [x["name"] for x in json.loads(root)] if root else []
    rows.append(dict(
        r=m["full_name"], n=m["name"], c=c, st=m["stargazers_count"], cr=m["created_at"], arch=m["archived"],
        ct=count(f"repos/{r}/contributors?anon=1"), top=top,
        c90=count(f"repos/{r}/commits?since={D90}"), prev=count(f"repos/{r}/commits?since={D180}&until={D90}"),
        rel=count(f"repos/{r}/releases"), ag=any(n in names for n in ("AGENTS.md", "CLAUDE.md", ".claude")),
        tests=any(n.lower() in ("tests", "test", "__tests__", "spec") for n in names),
        desc=m.get("description"), lic=(m.get("license") or {}).get("spdx_id"),
    ))
    print(f"ok {r}", file=sys.stderr)
print(json.dumps(rows, indent=1))
