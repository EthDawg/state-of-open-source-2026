"""GitHub-wide counts of public repos by self-applied topic, for the 'What it is' lens.
Three windows per topic: created 1 Jan-21 Nov 2025, same window 2026, and all time. Writes data-kinds.json."""
import json, subprocess, time, sys
KINDS = [
 ("Libraries and frameworks", ["library", "framework", "sdk", "ui-components", "python-library", "npm-package"]),
 ("Developer tools", ["cli", "developer-tools", "vscode-extension", "neovim-plugin", "terminal", "tmux"]),
 ("AI agents and models", ["llm", "ai-agent", "mcp-server", "claude-code", "agent-skills", "rag", "chatbot"]),
 ("Data and research", ["dataset", "machine-learning", "deep-learning", "data-science", "jupyter-notebook"]),
 ("Web apps and self-hosted", ["self-hosted", "webapp", "dashboard", "saas", "homelab"]),
 ("Infrastructure and primitives", ["database", "docker", "kubernetes", "devops", "infrastructure-as-code"]),
 ("Desktop apps", ["desktop-app", "electron", "tauri", "macos-app"]),
 ("Mobile apps", ["android", "ios", "flutter", "react-native", "mobile-app"]),
 ("Browser extensions", ["chrome-extension", "browser-extension"]),
 ("Games and creative", ["game", "game-engine", "godot", "minecraft"]),
 ("Content and lists", ["awesome-list", "tutorial", "documentation", "cheatsheet", "prompts"]),
]
W = {"y2025": "created:2025-01-01..2025-11-21", "y2026": "created:2026-01-01..2026-11-21", "all": ""}
out = {"measured": "2026-11-22", "windows": W, "kinds": []}
def count(q):
    for attempt in range(5):
        r = subprocess.run(["gh", "api", "-X", "GET", "search/repositories", "-f", f"q={q}", "-f", "per_page=1", "--jq", ".total_count"], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip().isdigit():
            return int(r.stdout.strip())
        time.sleep(20)
    print("FAIL", q, r.stderr[:200], file=sys.stderr); return None
for kind, topics in KINDS:
    ks = {"kind": kind, "topics": []}
    for t in topics:
        row = {"t": t}
        for k, w in W.items():
            row[k] = count(f"topic:{t} {w}".strip()); time.sleep(2.2)
        print(kind, row, flush=True); ks["topics"].append(row)
    out["kinds"].append(ks)
    json.dump(out, open("data-kinds.json", "w"), indent=1)
json.dump(out, open("data-kinds.json", "w"), indent=1)
print("done")
