#!/usr/bin/env python3
"""Extract magpie's embedded catalogs (MCP servers, skills) from the app binary,
plus the plugin market cache, into raw JSON files under data/raw/.

Re-runnable: python3 scripts/extract_catalog.py
"""
import json, re, os, sys

BIN = "/Applications/magpie.app/Contents/MacOS/magpie"
CACHE = os.path.expanduser("~/.cache/magpie/plugin-market.json")
OUT = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
os.makedirs(OUT, exist_ok=True)

def balance(text, start, opener="{", closer="}", limit=40000):
    depth = 0; i = start; instr = False; esc = False
    while i < len(text) and i - start < limit:
        ch = text[i]
        if esc: esc = False
        elif ch == "\\": esc = True
        elif ch == '"': instr = not instr
        elif not instr:
            if ch == opener: depth += 1
            elif ch == closer:
                depth -= 1
                if depth == 0: return text[start:i+1]
        i += 1
    return None

def main():
    data = open(BIN, "rb").read().decode("utf-8", "ignore")

    # ---- MCP servers: {"name":"io.github.x/y",...} objects with packages/remotes ----
    pat = re.compile(r'\{"name":"(?:io\.github\.|com\.|dev\.|co\.|org\.|net\.|ai\.)[^"]{3,80}"')
    mcps, seen = [], set()
    for m in pat.finditer(data):
        blob = balance(data, m.start())
        if not blob: continue
        try: o = json.loads(blob)
        except Exception: continue
        if not isinstance(o, dict) or ("packages" not in o and "remotes" not in o): continue
        if o.get("name") in seen: continue
        seen.add(o.get("name"))
        mcps.append({
            "id": o.get("name"),
            "title": o.get("title") or o.get("name","").split("/")[-1],
            "description": o.get("description",""),
            "stars": o.get("stars", 0),
            "website": o.get("websiteUrl") or (o.get("repository") or {}).get("url",""),
            "remotes": [r.get("url") for r in o.get("remotes",[])],
            "packages": [{
                "registry": p.get("registryType"),
                "identifier": p.get("identifier"),
                "runtimeHint": p.get("runtimeHint"),
                "args": [a.get("value") for a in p.get("runtimeArguments",[]) if a.get("value")],
                "requiredEnv": [e["name"] for e in p.get("environmentVariables",[]) if e.get("isRequired")],
            } for p in o.get("packages",[])],
        })
    mcps.sort(key=lambda x: -x["stars"])
    json.dump(mcps, open(os.path.join(OUT, "mcps.json"), "w"), ensure_ascii=False, indent=1)
    print(f"mcps.json: {len(mcps)} entries")

    # ---- skills: [{"source":"owner/repo","skillId":...,"installs":...}] big array ----
    anchor = data.find('[{"source": "')
    skills = []
    if anchor > 0:
        blob = balance(data, anchor, "[", "]", limit=2_000_000)
        if blob:
            try: skills = json.loads(blob)
            except Exception as ex: print("skills parse error:", ex)
    repos = {}
    for s in skills:
        repos.setdefault(s.get("source",""), []).append(s)
    json.dump(skills, open(os.path.join(OUT, "skills.json"), "w"), ensure_ascii=False, indent=1)
    print(f"skills.json: {len(skills)} skills in {len(repos)} repos")

    # ---- plugin market cache ----
    if os.path.exists(CACHE):
        pm = json.load(open(CACHE))
        json.dump(pm, open(os.path.join(OUT, "plugins.json"), "w"), ensure_ascii=False, indent=1)
        n = len(pm) if isinstance(pm, list) else len(pm.get("plugins", pm))
        print(f"plugins.json: copied ({n} entries)")
    else:
        print("plugins.json: cache not found, skipped")

if __name__ == "__main__":
    main()
