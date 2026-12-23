# Rebuilds index.json from every .coralmod file in the mods folder.
import json, os, urllib.parse
REPO = os.environ.get("GITHUB_REPOSITORY", "alanz-cyber/coral-run-mods")
out = []
for name in sorted(os.listdir("mods")):
    if not name.lower().endswith(".coralmod"):
        continue
    try:
        with open(os.path.join("mods", name), encoding="utf-8") as f:
            m = json.load(f)
        if not isinstance(m.get("code"), str):
            raise ValueError("no code")
    except Exception as e:
        print("Skipping", name, "-", e)
        continue
    out.append({
        "name": str(m.get("name") or name[:-9])[:40],
        "author": str(m.get("author") or "")[:30],
        "version": str(m.get("version") or "1.0")[:12],
        "description": str(m.get("description") or "")[:300],
        "lang": m.get("lang") or "js",
        "models": len(m.get("models") or {}),
        "url": f"https://raw.githubusercontent.com/{REPO}/main/mods/" + urllib.parse.quote(name),
    })
with open("index.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print(len(out), "mods in index.json")
