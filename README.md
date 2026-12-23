# State of Open Source 2026

A data explainer on what happened to open source when agents started writing most of the code. Public pull requests on GitHub quadrupled in a year; review, not code, became the scarce thing. The page measures 222 repos the same way to show who still earns trust.

**Read it:** https://claude.ai/artifact/LYG17WfBwn4z4sgZxH6oAs

Four parts plus an appendix:
1. **What changed:** the flood of agent PRs, GitHub's growth, and what new repos are (by language, topic and kind).
2. **Who survives:** the traction test (stars per month against commits in the last 90 days), the map, five checks, vibe-coded projects, the Lovable iceberg, and fork families.
3. **How maintainers respond:** review load, the policy timeline from banning tools to gating people, "send the problem, not the patch", and contribution documents.
4. **What it means:** what the survivors share, and fourteen builders who set the terms.

Companion teardowns: [cmux, taken apart](https://claude.ai/artifact/KSSj5qCfZjjYjGjkdpgPsG) and [Handy, taken apart](https://claude.ai/artifact/Veg8QmPqMbFLG8GtFkcdq2).

## How it is built

`src.html` is the page. `build.py` inlines the data files and logos and writes `index.html`, a single self-contained file.

```bash
python3 build.py
```

Requires Python 3 with Pillow (logos are resized to 64px WebP at build time).

## Data and method

Measured on 21 and 22 Nov 2026 with the GitHub REST API, GitHub search and shallow clones.

| File | What it holds | Made by |
|---|---|---|
| `data-projects.json` | 68 profiled projects: stars, contributors, top contributor share, commits in the last two 90-day windows, releases, PRs merged and closed | `measure_agent_tools.py`, `merge_v2.py` |
| `data-p2f.json` | Free alternatives to 166 paid apps, same measures | GitHub API |
| `data-policies.json` | 26 dated AI-contribution policy moves, each with a source link | hand-collected |
| `data-kinds.json` | 57 GitHub topic tags: new public repos in 2025, 2026 and all time | `measure_kinds.py` |
| `data-kind222.json` | Kind, audience and platform for each of the 222 repos | model-assisted, checked by hand |
| `traction-reasons.json` | Researched reasons for repos that went quiet or stopped, each with a source | hand-researched |
| `data-features.json` | Which GitHub features 222 repos use | `measure_features.py` |
| `data-platform.json`, `data-git.json` | Platform counts and the Git/GitHub timeline | `gh_platform_counts.py`, hand-collected |

Caveats, also stated on the page:
- Stars, commit trailers and topic tags are self-reported signals. Read them as relative, not exact.
- Contributor counts come from GitHub's contributor list. Very large projects are approximate.
- An agent that leaves no trailer counts as human, so AI shares are a floor.
- Topic tagging itself rose in 2026, so compare tags with each other, not with zero.

Corrections are welcome as issues or pull requests.

## Licence

- Code (`*.py`, the HTML, CSS and JS): MIT, see `LICENSE`.
- Text and derived data: CC BY 4.0.
- Logos, product names and builder photos belong to their owners and are not covered by either licence. See `NOTICE`.
