#!/usr/bin/env python3
"""Scrape every image from the Paramount Physiotherapy website.

Two sources, merged and de-duplicated by content hash:
  1. The WordPress media library (wp-json/wp/v2/media), which lists every
     uploaded image, including ones not linked from any page.
  2. A crawl of the site's own pages: <img> src/srcset/lazy attributes,
     <source srcset>, inline CSS background-image and og:image.

Output: assets/scraped/<nn>-<name>.<ext> plus assets/scraped/manifest.json
(url, alt, page, width, height, bytes). Images under 300 px on the short side
(icons, sprites, tracking pixels) go to assets/scraped/_small/.

Usage:  python3 -I scrape.py [https://www.paramountphysiotherapy.com.au/]
"""
import hashlib
import io
import json
import re
import sys
import time
from collections import deque
from pathlib import Path
from urllib.parse import urljoin, urlparse, urldefrag

import requests
from bs4 import BeautifulSoup
from PIL import Image

START = sys.argv[1] if len(sys.argv) > 1 else "https://www.paramountphysiotherapy.com.au/"
HERE = Path(__file__).resolve().parent
OUT = HERE / "assets" / "scraped"
SMALL = OUT / "_small"
MAX_PAGES = 80
UA = requests.utils.default_user_agent()
IMG_EXT = (".jpg", ".jpeg", ".png", ".webp", ".gif", ".avif", ".svg")
SKIP_PATH = re.compile(r"/(wp-admin|wp-login|feed|xmlrpc|cart|checkout|my-account)\b|\?", re.I)
WP_SIZE = re.compile(r"-\d{2,5}x\d{2,5}(?=\.(?:jpe?g|png|webp|gif|avif)$)", re.I)

S = requests.Session()
# default requests User-Agent (the egress proxy refuses browser-like ones)
host = urlparse(START).netloc.removeprefix("www.")


def same_site(u):
    return urlparse(u).netloc.removeprefix("www.") == host


def get(u, **kw):
    for i in range(3):
        try:
            r = S.get(u, timeout=30, **kw)
            return r
        except requests.RequestException as e:
            if i == 2:
                print("  ! fail", u, e)
                return None
            time.sleep(1.5 * (i + 1))


def biggest_from_srcset(srcset):
    best, best_w = None, -1
    for part in srcset.split(","):
        bits = part.strip().split()
        if not bits:
            continue
        w = 0
        if len(bits) > 1 and bits[1].endswith("w"):
            try:
                w = int(bits[1][:-1])
            except ValueError:
                pass
        if w >= best_w:
            best, best_w = bits[0], w
    return best


found = {}  # url -> {alt, page}


def add(url, alt="", page=""):
    if not url or url.startswith("data:"):
        return
    url = urldefrag(url)[0]
    if url not in found:
        found[url] = {"alt": (alt or "").strip(), "page": page}
    elif alt and not found[url]["alt"]:
        found[url]["alt"] = alt.strip()


# 1. WordPress media library
print("== WordPress media library")
api = urljoin(START, "/wp-json/wp/v2/media")
page = 1
while True:
    r = get(api, params={"per_page": 100, "page": page, "media_type": "image"})
    if not r or r.status_code != 200:
        break
    try:
        items = r.json()
    except ValueError:
        break
    if not items:
        break
    for it in items:
        add(it.get("source_url"), it.get("alt_text") or (it.get("title") or {}).get("rendered", ""), "media-library")
    print(f"  page {page}: {len(items)} items")
    if len(items) < 100:
        break
    page += 1

# 2. Crawl pages
print("== Crawling pages")
seen, q = set(), deque([START])
while q and len(seen) < MAX_PAGES:
    u = q.popleft()
    if u in seen or SKIP_PATH.search(u):
        continue
    seen.add(u)
    r = get(u)
    if not r or r.status_code != 200 or "text/html" not in r.headers.get("content-type", ""):
        continue
    print("  ", u)
    soup = BeautifulSoup(r.text, "html.parser")
    for m in soup.select('meta[property="og:image"], meta[name="twitter:image"]'):
        add(urljoin(u, m.get("content", "")), "", u)
    for img in soup.find_all("img"):
        alt = img.get("alt", "")
        for attr in ("src", "data-src", "data-lazy-src", "data-orig-file", "data-large-file"):
            if img.get(attr):
                add(urljoin(u, img[attr]), alt, u)
        for attr in ("srcset", "data-srcset", "data-lazy-srcset"):
            if img.get(attr):
                add(urljoin(u, biggest_from_srcset(img[attr])), alt, u)
    for src in soup.find_all("source"):
        if src.get("srcset"):
            add(urljoin(u, biggest_from_srcset(src["srcset"])), "", u)
    for el in soup.find_all(style=True):
        for m in re.finditer(r"url\(['\"]?([^'\")]+)", el["style"]):
            add(urljoin(u, m.group(1)), "", u)
    for st in soup.find_all("style"):
        for m in re.finditer(r"url\(['\"]?([^'\")]+\.(?:jpe?g|png|webp|avif))", st.text, re.I):
            add(urljoin(u, m.group(1)), "", u)
    for a in soup.find_all("a", href=True):
        h = urldefrag(urljoin(u, a["href"]))[0]
        if same_site(h) and not h.lower().endswith(IMG_EXT + (".pdf",)) and h not in seen:
            q.append(h)
        elif h.lower().endswith(IMG_EXT):
            add(h, a.get_text(" ", strip=True), u)

# Prefer the full-size original over WordPress's resized copies.
cands = {}
for url, meta in found.items():
    if not urlparse(url).path.lower().endswith(IMG_EXT):
        continue
    orig = WP_SIZE.sub("", url)
    key = orig
    cands.setdefault(key, {"urls": [], **meta})
    cands[key]["urls"] = [orig] + [x for x in cands[key]["urls"] if x != orig] + ([url] if url != orig else [])
    if meta["alt"] and not cands[key]["alt"]:
        cands[key]["alt"] = meta["alt"]

print(f"== Downloading {len(cands)} candidate images")
OUT.mkdir(parents=True, exist_ok=True)
SMALL.mkdir(exist_ok=True)
hashes, manifest, n = set(), [], 0
for key, meta in cands.items():
    data, used = None, None
    for u in meta["urls"]:
        r = get(u)
        if r is not None and r.status_code == 200 and r.content:
            data, used = r.content, u
            break
    if not data:
        continue
    h = hashlib.sha1(data).hexdigest()
    if h in hashes:
        continue
    hashes.add(h)
    name = Path(urlparse(used).path).name
    stem = re.sub(r"[^a-zA-Z0-9_-]+", "-", Path(name).stem)[:60]
    ext = Path(name).suffix.lower() or ".jpg"
    w = hgt = 0
    if ext != ".svg":
        try:
            with Image.open(io.BytesIO(data)) as im:
                w, hgt = im.size
        except Exception:
            pass
    small = ext != ".svg" and min(w, hgt) < 300
    n += 1
    fname = f"{n:03d}-{stem}{ext}"
    (SMALL if small else OUT).joinpath(fname).write_bytes(data)
    manifest.append({"file": ("_small/" if small else "") + fname, "url": used, "alt": meta["alt"],
                     "page": meta["page"], "width": w, "height": hgt, "bytes": len(data)})
    print(f"  {fname}  {w}x{hgt}{'  (small)' if small else ''}")

(OUT / "manifest.json").write_text(json.dumps(manifest, indent=2))
big = [m for m in manifest if not m["file"].startswith("_small/")]
print(f"== Done: {len(manifest)} unique images ({len(big)} usable, {len(manifest) - len(big)} small) "
      f"from {len(seen)} pages -> {OUT}")
