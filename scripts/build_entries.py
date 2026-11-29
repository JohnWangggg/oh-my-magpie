#!/usr/bin/env python3
"""Merge raw catalogs with the curation overlay into data/entries.json —
the single database the static site will be generated from."""
import json, os, datetime

BASE = os.path.join(os.path.dirname(__file__), "..", "data")
raw_mcps = json.load(open(os.path.join(BASE, "raw", "mcps.json")))
raw_skills = json.load(open(os.path.join(BASE, "raw", "skills.json")))
cur = json.load(open(os.path.join(BASE, "curation.json")))

def keyless_guess(m):
    if m["remotes"] and not m["packages"]:
        return True  # remote http, most keyless (verified individually in curation)
    for p in m["packages"]:
        if p["requiredEnv"]:
            return False
    return bool(m["packages"] or m["remotes"])

def launch_info(m):
    """Registry facts, never invented syntax: an npm one-liner we can derive exactly,
    the package a user would install, required env var names, and the remote URL."""
    pk = m["packages"] or []
    envs = sorted({v for p in pk for v in (p.get("requiredEnv") or [])})
    cmd = ""
    for p in pk:
        ident = p.get("identifier") or ""
        args = [str(a) for a in (p.get("args") or [])]
        # npx is mechanical (identifier + passthrough args); uvx args mix python
        # versions and version specs into the same list, so we never derive those.
        if p.get("runtimeHint") == "npx" and not p.get("requiredEnv") and not any("{" in a for a in args):
            while args and args[0] == "-y":
                args.pop(0)
            short, _, last = ident.rpartition("/")
            generic = {"mcp", "server", "cli", "mcp-server", "sdk", "node", "app"}
            name = short.lstrip("@") if (short and last in generic) else (last or ident)
            cmd = "magpie library mcp add %s agents=claude,codex -- npx -y %s%s" % (
                name, ident, "".join(" " + a for a in args))
            break
    launch = next(("%s · %s" % (p.get("registry") or "?", p.get("identifier"))
                   for p in pk if p.get("runtimeHint") in ("npx", "uvx")), "")
    remote = (m.get("remotes") or [""])[0]
    return cmd, envs, launch, remote

entries = []
for m in raw_mcps:
    c = cur["mcps"].get(m["id"], {})
    cmd, envs, launch, remote = launch_info(m)
    e = {
        "id": m["id"], "title": m["title"], "kind": "mcp",
        "description_en": m["description"], "stars": m["stars"],
        "keyless": c.get("keyless", keyless_guess(m)),
        "verdict": c.get("verdict", "uncurated"),
        "scenarios": c.get("scenarios", []),
        "zh": c.get("zh", ""),
        "warning": c.get("warning", ""),
        "conflicts": c.get("conflicts", []),
        "skipReason": c.get("skipReason", ""),
        "verified": c.get("verified"),
        "install": (c.get("verified") or {}).get("install", ""),
        "cmd": cmd, "envs": envs, "launch": launch, "remote": remote,
    }
    entries.append(e)

# skills: group by repo, attach curation
repos = {}
for s in raw_skills:
    r = repos.setdefault(s["source"], {"repo": s["source"], "kind": "skill-repo",
        "skills": [], "installs_total": 0, "official": False})
    r["skills"].append({"id": s["skillId"], "name": s["name"], "installs": s.get("installs", 0)})
    r["installs_total"] += s.get("installs", 0)
    r["official"] = r["official"] or bool(s.get("isOfficial"))
skill_entries = []
for src, r in repos.items():
    c = cur["skills"].get(src, {})
    r.update({
        "verdict": c.get("verdict", "uncurated"),
        "zh": c.get("zh", ""), "warning": c.get("warning", ""),
        "scenarios": c.get("scenarios", []),
    })
    r["skills"].sort(key=lambda x: -x["installs"])
    skill_entries.append(r)
skill_entries.sort(key=lambda x: -x["installs_total"])

# dedup: same title+stars = same project listed twice; keep canonical, mark rest
from collections import defaultdict
bykey = defaultdict(list)
for e in entries:
    bykey[(e["title"], e["stars"])].append(e)
def canon_score(e):
    return (0 if e["verdict"] != "uncurated" else 1, 0 if e["id"].startswith("io.github.") else 1, e["id"])
ndups = 0
for k, group in bykey.items():
    if len(group) < 2: continue
    group.sort(key=canon_score)
    canon = group[0]
    for dup in group[1:]:
        dup["verdict"] = "duplicate"
        dup["skipReason"] = f"目录重复条目，正主是 {canon['id']}"
        ndups += 1
print("duplicates marked:", ndups)


# plugins: raw + curation overrides / kind defaults
raw_plugins = json.load(open(os.path.join(BASE, "raw", "plugins.json")))["plugins"]
pcur = cur.get("plugins", {})
pov = pcur.get("overrides", {})
pdef = pcur.get("kindDefaults", {})
plugin_entries = []
for p in raw_plugins:
    short = p["package"].split("/")[-1]
    kind = p.get("kind", "provider")
    ov = pov.get(short, {})
    dflt = pdef.get(kind, {})
    plugin_entries.append({
        "package": p["package"], "short": short, "name": p["name"], "kind": kind,
        "zh": p["summary"].get("zh", "") or p["summary"].get("en", ""),
        "en": p["summary"].get("en", ""),
        "community": bool(p.get("community", True)),
        "providers": p.get("providers", []),
        "verdict": ov.get("verdict", dflt.get("verdict", "optional")),
        "note": ov.get("note", dflt.get("note", "")),
        "install": f"magpie plugin add {p['package']}",
    })
print("plugins:", len(plugin_entries))
from collections import Counter as _C
print("plugin verdicts:", dict(_C(x["verdict"] for x in plugin_entries)))

out = {
    "generated": datetime.date.today().isoformat(),
    "stats": {
        "mcp_total": len(entries),
        "mcp_curated": sum(1 for e in entries if e["verdict"] != "uncurated"),
        "mcp_recommended": sum(1 for e in entries if e["verdict"] == "recommended"),
        "skill_repos": len(skill_entries),
        "skills_total": len(raw_skills),
    },
    "conflictGroups": cur["conflictGroups"],
    "mcps": entries,
    "skillRepos": skill_entries,
    "plugins": plugin_entries,
}
json.dump(out, open(os.path.join(BASE, "entries.json"), "w"), ensure_ascii=False, indent=1)
print(json.dumps(out["stats"], ensure_ascii=False))
# quick sanity: distribution of verdicts
from collections import Counter
print(Counter(e["verdict"] for e in entries))
print("keyless mcp count:", sum(1 for e in entries if e["keyless"]))
