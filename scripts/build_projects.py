"""Build the Projects page data from the photo folders.

Folders:  assets/projects/<category>/<town>/
  category   bathrooms, kitchens, basements, home-remodels, decks (or any new one)
  town       one folder per job, named after the town: edison, metuchen-2, ...
  inside     before.jpg / after.jpg (optional), any other photos,
             info.txt (optional): line 1 = title, line 2 = short description

For every job this:
  * makes web-sized copies of each photo in <job>/web/ (max 1800 px, JPEG)
  * makes a collage in collages/<category>-<town>.jpg (before/after, or a photo grid)
  * writes projects.json, which the Projects page reads
Jobs are listed newest first, by when they were first added to the site.
"""
import json, re, subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps

ROOT = Path(__file__).resolve().parent.parent
PROJ = ROOT / "assets" / "projects"
COLL = ROOT / "collages"
FONT = Path(__file__).resolve().parent / "fonts" / "WorkSans.ttf"
EXTS = {".jpg", ".jpeg", ".png", ".webp", ".heic", ".heif"}
MAX = 1800
ORANGE, DARK = (226, 154, 42), (15, 15, 15)
# Display order and names; any other category folder is added after these.
CATEGORIES = {"bathrooms": "Bathrooms", "kitchens": "Kitchens", "basements": "Basements",
              "home-remodels": "Home Remodels", "decks": "Decks"}

try:  # iPhone photos
    from pillow_heif import register_heif_opener
    register_heif_opener()
except ImportError:
    pass


def font(size, weight="Bold"):
    f = ImageFont.truetype(str(FONT), size)
    try:
        f.set_variation_by_name(weight)
    except Exception:
        pass
    return f


def nice(name):
    name = re.sub(r"[-_ ]+\d+$", "", name)          # edison-2 -> edison
    return re.sub(r"[-_]+", " ", name).strip().title() or "Project"


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "photo"


def first_added(folder):
    try:
        out = subprocess.run(["git", "log", "--diff-filter=A", "--format=%at", "--", str(folder)],
                             cwd=ROOT, capture_output=True, text=True).stdout.split()
        return int(out[-1]) if out else 10**12  # not committed yet = newest
    except Exception:
        return 0


def open_img(p):
    return ImageOps.exif_transpose(Image.open(p)).convert("RGB")


def web_copy(src, dest):
    if dest.exists() and dest.stat().st_mtime >= src.stat().st_mtime:
        return
    im = open_img(src)
    im.thumbnail((MAX, MAX), Image.LANCZOS)
    dest.parent.mkdir(exist_ok=True)
    im.save(dest, "JPEG", quality=82, optimize=True, progressive=True)


def tag(d, x, y, text):
    f = font(30, "ExtraBold")
    tw = d.textlength(text, font=f)
    d.rounded_rectangle((x, y, x + tw + 36, y + 56), 8, fill=ORANGE)
    d.text((x + 18, y + 28), text, font=f, fill=DARK, anchor="lm")


def collage(pics, labels, title, sub, dest):
    """pics: 2 photos side by side (with labels) or up to 4 in a grid."""
    W, H, gap, bar = 1600, 1000, 14, 130
    c = Image.new("RGB", (W, H), DARK)
    d = ImageDraw.Draw(c)
    ah = H - bar - gap * 2
    if len(pics) <= 2 or len(pics) == 3:
        n = len(pics)
        cw = (W - gap * (n + 1)) // n
        boxes = [(gap + i * (cw + gap), gap, cw, ah) for i in range(n)]
    else:
        cw, chh = (W - gap * 3) // 2, (ah - gap) // 2
        boxes = [(gap + (i % 2) * (cw + gap), gap + (i // 2) * (chh + gap), cw, chh) for i in range(4)]
    for (x, y, w, h), p, lab in zip(boxes, pics, labels + [None] * 4):
        c.paste(ImageOps.fit(open_img(p), (w, h), Image.LANCZOS), (x, y))
        if lab:
            tag(d, x + 20, y + 20, lab)
    by = H - bar
    d.text((40, by + (48 if sub else 65)), title, font=font(46, "ExtraBold"), fill=(245, 245, 245), anchor="lm")
    if sub:
        d.text((40, by + 96), sub[:90], font=font(28, "Medium"), fill=(190, 190, 190), anchor="lm")
    d.text((W - 40, by + 65), "Apelles Construction", font=font(34, "Bold"), fill=ORANGE, anchor="rm")
    COLL.mkdir(exist_ok=True)
    c.save(dest, "JPEG", quality=88, optimize=True)


def build_job(cat_slug, cat_name, f):
    photos = sorted(p for p in f.iterdir() if p.is_file() and p.suffix.lower() in EXTS)
    if not photos:
        return None
    info = (f / "info.txt").read_text(encoding="utf-8").splitlines() if (f / "info.txt").exists() else []
    info = [l.strip() for l in info if l.strip()]
    town = nice(f.name)
    title = info[0] if info else town
    desc = info[1] if len(info) > 1 else ""
    by_stem = {p.stem.lower(): p for p in photos}
    before, after = by_stem.get("before"), by_stem.get("after")
    if not (before and after):
        before = after = None
    extras = [p for p in photos if p not in (before, after)]
    web = {}
    for p in photos:
        out = f / "web" / (p.stem + ".jpg")
        web_copy(p, out)
        web[p] = "/" + out.relative_to(ROOT).as_posix()
    cover = after or extras[0]
    job = {"town": town, "title": title, "description": desc, "folder": f.name,
           "cover": web[cover], "before": web.get(before), "after": web.get(after),
           "photos": [web[p] for p in extras]}
    dest = COLL / f"{cat_slug}-{slug(f.name)}.jpg"
    heading = title if info else f"{cat_name.rstrip('s')} · {town}"
    if before and after:
        collage([before, after], ["BEFORE", "AFTER"], heading, desc, dest)
    else:
        collage(extras[:4] if len(extras) != 3 else extras, [], heading, desc, dest)
    job["collage"] = "/" + dest.relative_to(ROOT).as_posix()
    print(f"  {cat_name} / {f.name}: {len(photos)} photos")
    return job


def main():
    cats = [c for c in PROJ.iterdir() if c.is_dir()] if PROJ.exists() else []
    order = list(CATEGORIES)
    cats.sort(key=lambda c: (order.index(c.name) if c.name in order else 99, c.name))
    out = []
    for c in cats:
        name = CATEGORIES.get(c.name, nice(c.name))
        jobs_dirs = [j for j in c.iterdir() if j.is_dir() and j.name != "web"]
        jobs_dirs.sort(key=first_added, reverse=True)
        jobs = [j for j in (build_job(c.name, name, d) for d in jobs_dirs) if j]
        out.append({"slug": c.name, "name": name, "projects": jobs})
    (ROOT / "projects.json").write_text(json.dumps({"categories": out}, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote projects.json: {sum(len(c['projects']) for c in out)} projects in {len(out)} categories")


if __name__ == "__main__":
    sys.exit(main())
