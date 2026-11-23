"""Trendshift awards (rank, period, first date, scope) for repos whose README carries a Trendshift badge. Run after scan_badges.py: python3 scan_trendshift.py"""
import json, re, subprocess
b = json.load(open("data-badges.json"))
for r, v in b.items():
    if "trendshift" not in v: continue
    s = subprocess.run(["curl","-sL",f"https://trendshift.io/repositories/{v['trendshift']}"],capture_output=True,text=True).stdout.replace('\\"','"')
    aw, seen = [], set()
    for m in re.finditer(r'First achieved ","(?:on|in)"," ",\["\$","[^"]+",null,\{(?:"prefetch":false,"href":"([^"]*)",)?"className":"[^"]*","children":"([^"]+)"\}\]," ","([^"]+)"\]\}\],.{0,400}?"alt":"(#\d+) Repository Of The (Day|Week|Month)"', s):
        k = (m.group(4), m.group(5), m.group(3))
        if k in seen: continue
        seen.add(k); aw.append({"rank": m.group(4), "per": m.group(5), "date": m.group(2), "scope": m.group(3), "href": m.group(1)})
    v["ts_awards"] = aw
    print(r, aw)
json.dump(b, open("data-badges.json","w"))
