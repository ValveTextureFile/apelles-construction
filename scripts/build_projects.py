"""Build the Projects page data from the photo folders.

For every folder in assets/projects/ this:
  * makes web-sized copies of each photo in <folder>/web/ (max 1800 px, JPEG)
  * makes a before/after collage in collages/<folder>.jpg for social media
  * writes projects.json, which the Projects page reads

Folder rules (see HOW-TO-ADD-PHOTOS.md):
  before.jpg / after.jpg   the main before and after pair (any image type)
  any other photos         shown as extra photos under the pair
  info.txt (optional)      line 1 = title, line 2 = short description
Folders are listed newest first, by when they were first added to the site.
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


def nice_title(name):
    name = re.sub(r"^\d{4}[-_]?\d{0,2}[-_]?\d{0,2}[-_ ]*", "", name)
    return re.sub(r"[-_]+", " ", name).strip().title() or "Project"


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") or "photo"


def first_added(folder):
    try:
        out = subprocess.run(
            ["git", "log", "--diff-filter=A", "--format=%at", "--", str(folder)],
            cwd=ROOT, capture_output=True, text=True).stdout.split()
        return int(out[-1]) if out else 10**12  # not committed yet = newest
    except Exception:
        return 0


def open_img(p):
    im = Image.open(p)
    im = ImageOps.exif_transpose(im)
    return im.convert("RGB")


def web_copy(src, dest):
    if dest.exists() and dest.stat().st_mtime >= src.stat().st_mtime:
        return
    im = open_img(src)
    im.thumbnail((MAX, MAX), Image.LANCZOS)
    dest.parent.mkdir(exist_ok=True)
    im.save(dest, "JPEG", quality=82, optimize=True, progressive=True)


def cover(im, w, h):
    return ImageOps.fit(im, (w, h), Image.LANCZOS)


def collage(before, after, title, sub, dest):
    W, H, gap, bar = 1600, 1000, 14, 130
    cw, ch = (W - gap * 3) // 2, H - bar - gap * 2
    c = Image.new("RGB", (W, H), DARK)
    d = ImageDraw.Draw(c)
    for i, (p, lab) in enumerate(((before, "BEFORE"), (after, "AFTER"))):
        x = gap + i * (cw + gap)
        c.paste(cover(open_img(p), cw, ch), (x, gap))
        f = font(30, "ExtraBold")
        tw = d.textlength(lab, font=f)
        d.rounded_rectangle((x + 20, gap + 20, x + 20 + tw + 36, gap + 76), 8, fill=ORANGE)
        d.text((x + 38, gap + 48), lab, font=f, fill=DARK, anchor="lm")
    by = H - bar
    d.text((40, by + (48 if sub else 65)), title, font=font(46, "ExtraBold"), fill=(245, 245, 245), anchor="lm")
    if sub:
        d.text((40, by + 96), sub, font=font(28, "Medium"), fill=(190, 190, 190), anchor="lm")
    brand = "Apelles Construction"
    bf = font(34, "Bold")
    d.text((W - 40, by + 65), brand, font=bf, fill=ORANGE, anchor="rm")
    COLL.mkdir(exist_ok=True)
    c.save(dest, "JPEG", quality=88, optimize=True)


def main():
    projects = []
    folders = [f for f in PROJ.iterdir() if f.is_dir()] if PROJ.exists() else []
    folders.sort(key=first_added, reverse=True)
    for f in folders:
        photos = sorted(p for p in f.iterdir() if p.is_file() and p.suffix.lower() in EXTS)
        if not photos:
            continue
        info = (f / "info.txt").read_text(encoding="utf-8").splitlines() if (f / "info.txt").exists() else []
        info = [l.strip() for l in info if l.strip()]
        title = info[0] if info else nice_title(f.name)
        desc = info[1] if len(info) > 1 else ""
        by_stem = {p.stem.lower(): p for p in photos}
        before, after = by_stem.get("before"), by_stem.get("after")
        extras = [p for p in photos if p not in (before, after)]
        if not before or not after:  # no labelled pair: first two photos become the pair
            pool = [p for p in (before, after) if p] + extras
            before, after, extras = (pool + [None, None])[0], (pool + [None, None])[1], pool[2:]
        web = {}
        for p in photos:
            out = f / "web" / (p.stem + ".jpg")
            web_copy(p, out)
            web[p] = "/" + out.relative_to(ROOT).as_posix()
        entry = {"title": title, "description": desc, "folder": f.name,
                 "before": web.get(before), "after": web.get(after),
                 "photos": [web[p] for p in extras]}
        if before and after:
            dest = COLL / (slug(f.name) + ".jpg")
            collage(before, after, title, desc, dest)
            entry["collage"] = "/" + dest.relative_to(ROOT).as_posix()
        projects.append(entry)
        print(f"  {title}: {len(photos)} photos")
    (ROOT / "projects.json").write_text(json.dumps(projects, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote projects.json with {len(projects)} projects")


if __name__ == "__main__":
    sys.exit(main())
