"""Which GitHub features the measured projects use. Run: python3 measure_features.py > data-features.json"""
import json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
repos = sorted({p["r"] for p in json.load(open("data-projects.json"))} | {p["r"] for p in json.load(open("data-p2f.json"))}, key=str.lower)
def api(path):
    r = subprocess.run(["gh","api",path],capture_output=True,text=True)
    return json.loads(r.stdout) if r.returncode==0 and r.stdout.strip() else None
def one(r):
    m = api(f"repos/{r}") or {}
    if not m: return None
    wf = api(f"repos/{r}/actions/workflows?per_page=1") or {}
    root = {x["name"].lower() for x in (api(f"repos/{r}/contents/") or []) if isinstance(x,dict)}
    gh = {x["name"].lower() for x in (api(f"repos/{r}/contents/.github") or []) if isinstance(x,dict)}
    rel = api(f"repos/{r}/releases?per_page=1")
    any_ = lambda *n: any(x in root or x in gh for x in n)
    return {"r": m["full_name"], "f": {
      "Issues": bool(m.get("has_issues")),
      "Discussions": bool(m.get("has_discussions")),
      "Wiki": bool(m.get("has_wiki")),
      "Pages": bool(m.get("has_pages")),
      "Actions workflows": (wf.get("total_count") or 0) > 0,
      "Releases": bool(rel),
      "Dependabot": "dependabot.yml" in gh or "dependabot.yaml" in gh,
      "Renovate": any_("renovate.json", "renovate.json5", ".renovaterc"),
      "Issue templates": "issue_template" in gh,
      "PR template": any("pull_request_template" in x for x in root | gh),
      "CONTRIBUTING": any_("contributing.md", "contributing"),
      "CODEOWNERS": "codeowners" in gh or "codeowners" in root,
      "SECURITY policy": any_("security.md"),
      "Code of conduct": any_("code_of_conduct.md"),
      "Sponsors (FUNDING)": "funding.yml" in gh,
      "Agent rules file": any_("agents.md", "claude.md", "gemini.md", ".cursorrules", "copilot-instructions.md"),
      "Dev container": ".devcontainer" in root or ".devcontainer" in gh,
      "Topics": bool(m.get("topics")),
    }}
with ThreadPoolExecutor(6) as ex:
    rows = [x for x in ex.map(one, repos) if x]
print(json.dumps({"n": len(rows), "rows": rows}))
print(len(rows), file=sys.stderr)
