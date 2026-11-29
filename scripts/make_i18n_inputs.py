#!/usr/bin/env python3
"""Find entries still missing English copy and slice them into batch inputs
(data/i18n/in-D<n>.json) for translation.

The translations themselves are the tracked asset: data/i18n/i18n-out-*.json.
The in-*.json files are derived and git-ignored. Entries with no Chinese copy
either (duplicates, placeholders) are skipped — the card falls back to the
vendor description in both languages."""
import json, os, glob

BASE = os.path.join(os.path.dirname(__file__), "..")
I18N = os.path.join(BASE, "data", "i18n")
BATCHES = 4

def main():
    ent = json.load(open(os.path.join(BASE, "data", "entries.json")))["mcps"]
    tr = {}
    for f in sorted(glob.glob(os.path.join(I18N, "i18n-out-[BD]*.json"))):
        tr.update(json.load(open(f)))
    todo = [e for e in ent
            if e.get("zh", "").strip() and not (tr.get(e["id"], {}).get("zh") or "").strip()]
    if not todo:
        print("no missing English copy")
        return
    todo.sort(key=lambda e: -len(e["zh"]))
    slices, load = [[] for _ in range(BATCHES)], [0] * BATCHES
    for e in todo:
        i = load.index(min(load))
        slices[i].append(e)
        load[i] += len(e["zh"]) + len(e.get("description_en", ""))
    for n, s in enumerate(slices, 1):
        if not s:
            continue
        s.sort(key=lambda e: e["id"])
        rows = [{"id": e["id"], "title": e["title"], "zh": e["zh"],
                 "desc": e.get("description_en", "")[:200], "verdict": e["verdict"],
                 "stars": e["stars"], "warning": e.get("warning", ""),
                 "skipReason": e.get("skipReason", "")} for e in s]
        out = os.path.join(I18N, f"in-D{n}.json")
        json.dump(rows, open(out, "w"), ensure_ascii=False, indent=1)
        print(f"{out}: {len(rows)} entries")
    print(f"{len(todo)} entries missing English copy, "
          f"{sum(1 for e in ent if (tr.get(e['id'], {}).get('zh') or '').strip())} translated")

if __name__ == "__main__":
    main()
