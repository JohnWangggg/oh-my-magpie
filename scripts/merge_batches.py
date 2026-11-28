#!/usr/bin/env python3
"""Merge subagent batch outputs (data/batches/out*.json) into data/curation.json,
then rebuild entries.json. Manual curation always wins over batch output."""
import json, os, glob, sys

BASE = os.path.join(os.path.dirname(__file__), "..", "data")
cur = json.load(open(os.path.join(BASE, "curation.json")))
manual_mcps = set(cur["mcps"].keys())
manual_skills = set(cur["skills"].keys())

stats = {"mcp_added": 0, "skill_added": 0, "skipped_manual": 0, "errors": []}
VALID_V = {"recommended","optional","caution","skip","duplicate"}
VALID_S = {"general","ios","frontend","research","reverse","multi-provider","devops","database","writing","productivity","video","marketing"}

for f in sorted(glob.glob(os.path.join(BASE, "batches", "out*.json"))):
    if "skills" in f: continue
    batch = json.load(open(f))
    for k, v in batch.items():
        if k in manual_mcps:
            stats["skipped_manual"] += 1; continue
        if v.get("verdict") not in VALID_V:
            stats["errors"].append(f"{k}: bad verdict {v.get('verdict')}"); continue
        v["scenarios"] = [s for s in v.get("scenarios",[]) if s in VALID_S]
        cur["mcps"][k] = {kk: v[kk] for kk in ("verdict","scenarios","keyless","zh","warning","skipReason","conflicts") if kk in v and v[kk] not in ("",[])}
        stats["mcp_added"] += 1

sf = os.path.join(BASE, "batches", "out-skills.json")
if os.path.exists(sf):
    for k, v in json.load(open(sf)).items():
        if k in manual_skills: stats["skipped_manual"] += 1; continue
        if v.get("verdict") not in VALID_V: stats["errors"].append(f"skill {k}: bad verdict"); continue
        cur["skills"][k] = {kk: v[kk] for kk in ("verdict","scenarios","zh","warning","pick") if kk in v and v[kk] not in ("",[])}
        stats["skill_added"] += 1

json.dump(cur, open(os.path.join(BASE, "curation.json"), "w"), ensure_ascii=False, indent=1)
print(json.dumps(stats, ensure_ascii=False))
if stats["errors"]: sys.exit(1)
