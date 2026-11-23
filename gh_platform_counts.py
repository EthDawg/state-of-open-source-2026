"""Public repo counts from GitHub search: per creation year and per language (2026 and all time). Run: python3 gh_platform_counts.py > data-platform.json"""
import json, subprocess, time, sys
def n(q):
    for t in range(4):
        r = subprocess.run(["gh","api","-X","GET","search/repositories","-f",f"q={q}","-f","per_page=1"],capture_output=True,text=True)
        if r.returncode==0: return json.loads(r.stdout)["total_count"]
        time.sleep(8*(t+1))
    return None
out={"years":{}, "lang_all":{}, "lang_2026":{}}
for y in range(2008,2027):
    end = "2026-11-21" if y==2026 else f"{y}-12-31"
    out["years"][y]=n(f"created:{y}-01-01..{end}"); print(y,out["years"][y],file=sys.stderr); time.sleep(2.5)
LANGS=["Python","JavaScript","TypeScript","Java","C++","C","C#","Go","Rust","PHP","Ruby","Shell","Swift","Kotlin","Dart","HTML","CSS","Jupyter Notebook","Vue","Lua","R","Scala","Zig","Elixir","Haskell","Objective-C","MDX","Svelte","Nix","Solidity"]
for l in LANGS:
    out["lang_all"][l]=n(f'language:"{l}"'); time.sleep(2.5)
    out["lang_2026"][l]=n(f'language:"{l}" created:2026-01-01..2026-11-21'); time.sleep(2.5)
    print(l,out["lang_all"][l],out["lang_2026"][l],file=sys.stderr)
out["total_2026_stars10"]=n("created:2026-01-01..2026-11-21 stars:>=10")
out["total_2025_stars10"]=n("created:2025-01-01..2025-11-21 stars:>=10")
print(json.dumps(out,indent=1))
