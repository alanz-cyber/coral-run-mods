# Rebuilds index.json from every .coralmod file in the mods folder.
# Each post can be a mod, map, skin, texture pack or other files, with a price and a cover picture.
import base64, json, os, re, urllib.parse
from datetime import datetime, timezone

REPO = os.environ.get("GITHUB_REPOSITORY", "alanz-cyber/coral-run-mods")
RAW = f"https://raw.githubusercontent.com/{REPO}/main/"
KINDS = {"mod", "map", "skin", "texture", "other"}
os.makedirs("pictures", exist_ok=True)


def valid(m, kind):
    if kind == "mod":
        return isinstance(m.get("code"), str)
    if kind == "map":
        return isinstance(m.get("map"), dict) and isinstance(m["map"].get("objects", []), list)
    if kind == "skin":
        return isinstance(m.get("glb"), str) and m["glb"].startswith("data:")
    if kind == "texture":
        return isinstance(m.get("images"), dict) and len(m["images"]) > 0
    return isinstance(m.get("files"), dict)


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:50] or "post"


old = {}
if os.path.exists("index.json"):
    try:
        for it in json.load(open("index.json", encoding="utf-8")):
            old[it.get("url")] = it
    except Exception:
        pass

out, used = [], set()
for name in sorted(os.listdir("mods")):
    if not name.lower().endswith((".coralmod", ".coralmap")):
        continue
    path = os.path.join("mods", name)
    try:
        with open(path, encoding="utf-8") as f:
            m = json.load(f)
        kind = m.get("kind") or ("map" if name.lower().endswith(".coralmap") else "mod")
        if kind not in KINDS:
            kind = "other"
        if not valid(m, kind):
            raise ValueError("this " + kind + " is missing its contents")
    except Exception as e:
        print("Skipping", name, "-", e)
        continue
    url = RAW + "mods/" + urllib.parse.quote(name)
    item = {
        "name": str(m.get("name") or name.rsplit(".", 1)[0])[:40],
        "author": str(m.get("author") or "")[:30],
        "kind": kind,
        "price": max(0, min(1000000, int(float(m.get("price") or 0)))),
        "version": str(m.get("version") or "1.0")[:12],
        "description": str(m.get("description") or "")[:600],
        "size": os.path.getsize(path),
        "url": url,
        "date": old.get(url, {}).get("date") or datetime.now(timezone.utc).strftime("%Y-%m-%d"),
    }
    if kind == "mod":
        item["lang"] = m.get("lang") or "js"
        item["models"] = len(m.get("models") or {})
    if m.get("featured"):
        item["featured"] = True
    pic = m.get("picture")
    mt = re.match(r"data:image/(png|jpe?g|webp);base64,(.+)", pic or "", re.S)
    if mt:
        s = slug(item["name"])
        while s in used:
            s += "-2"
        used.add(s)
        ext = "jpg" if mt.group(1).startswith("jp") else mt.group(1)
        with open(f"pictures/{s}.{ext}", "wb") as f:
            f.write(base64.b64decode(mt.group(2)))
        item["picture"] = RAW + f"pictures/{s}.{ext}"
    out.append(item)

with open("index.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print(len(out), "posts in index.json")
