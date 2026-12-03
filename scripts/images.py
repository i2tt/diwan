"""Find or generate high-resolution images.

Usage: python images.py search "desert dunes at dawn" [count]
       python images.py generate "dark abstract gold waves"

Search uses Pexels (PEXELS_API_KEY), then Unsplash (UNSPLASH_ACCESS_KEY), and otherwise
Wikimedia Commons, which needs no key. Only public domain, CC0 and CC BY images are
taken from it, and CC BY requires the credit to be shown.
Generation uses Gemini (GEMINI_API_KEY) and is billed to that key.
"""
import base64
import html
import io
import json
import os
import pathlib
import re
import sys
import time

import requests
from PIL import Image

OUT = pathlib.Path(os.environ.get("DIWAN_IMAGES", pathlib.Path.home() / "Pictures" / "diwan"))
AGENT = {"User-Agent": "diwan-images/1.0"}


def key(name):
    value = os.environ.get(name, "")
    return "" if value.startswith("PUT_") else value


def get(url, headers=None, **kwargs):
    for wait in (3, 8, None):
        r = requests.get(url, headers={**AGENT, **(headers or {})}, timeout=60, **kwargs)
        if r.status_code != 429 or wait is None:
            break
        time.sleep(wait)
    r.raise_for_status()
    return r


def save(data, name):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / name
    path.write_bytes(data)
    return str(path)


def _pexels(query, count, orientation):
    found = get("https://api.pexels.com/v1/search", {"Authorization": key("PEXELS_API_KEY")},
                params={"query": query, "per_page": count, "orientation": orientation,
                        "size": "large"}).json()["photos"]
    for p in found:
        yield (f"pexels-{p['id']}", p["src"]["original"] + "?auto=compress&w=2560",
               f"{p['photographer']} / Pexels", p["url"])


def _unsplash(query, count, orientation):
    auth = {"Authorization": f"Client-ID {key('UNSPLASH_ACCESS_KEY')}"}
    found = get("https://api.unsplash.com/search/photos", auth,
                params={"query": query, "per_page": count,
                        "orientation": "squarish" if orientation == "square" else orientation}).json()["results"]
    for p in found:
        # Unsplash API guidelines require this ping when a photo is used
        get(p["links"]["download_location"], auth)
        yield (f"unsplash-{p['id']}", p["urls"]["raw"] + "&w=2560&q=85&fm=jpg",
               f"{p['user']['name']} / Unsplash", p["links"]["html"])


def _wikimedia(query, count, orientation):
    found = get("https://commons.wikimedia.org/w/api.php",
                params={"action": "query", "format": "json", "generator": "search", "gsrnamespace": 6,
                        "gsrlimit": 40, "gsrsearch": f"{query} filetype:bitmap filew:>2500",
                        "prop": "imageinfo", "iiprop": "url|size|extmetadata", "iiurlwidth": 1920}
                ).json().get("query", {}).get("pages", {})
    for p in sorted(found.values(), key=lambda p: p["index"]):
        info = p["imageinfo"][0]
        meta = info.get("extmetadata", {})
        licence = meta.get("LicenseShortName", {}).get("value", "")
        # share-alike licences would reach into the deck, so they are skipped
        if not licence.startswith(("CC0", "Public domain", "CC BY ")):
            continue
        ratio = info["width"] / info["height"]
        if {"landscape": ratio < 1.3, "portrait": ratio > 0.8, "square": not 0.8 <= ratio <= 1.25}[orientation]:
            continue
        author = html.unescape(re.sub(r"<[^>]+>", "", meta.get("Artist", {}).get("value", ""))).strip()
        yield (f"wikimedia-{p['pageid']}", info["thumburl"],
               f"{author[:40] or 'Unknown'} / Wikimedia Commons, {licence}", info["descriptionurl"])


def search(query, count=3, orientation="landscape", min_width=1600):
    """Download up to `count` images; returns dicts with path, credit, url and size."""
    count = max(1, min(count, 10))
    provider = _pexels if key("PEXELS_API_KEY") else _unsplash if key("UNSPLASH_ACCESS_KEY") else _wikimedia
    results = []
    for name, link, credit, page in provider(query, count, orientation):
        try:
            data = get(link).content
            width, height = Image.open(io.BytesIO(data)).size
        except (requests.RequestException, OSError):
            continue
        if width < min_width and orientation == "landscape":
            continue
        results.append({"path": save(data, f"{name}.jpg"), "credit": credit, "url": page,
                        "size": f"{width}x{height}"})
        if len(results) == count:
            break
    return results


def generate(prompt, aspect_ratio="16:9"):
    if not key("GEMINI_API_KEY"):
        raise ValueError("Set GEMINI_API_KEY to generate images")
    model = os.environ.get("GEMINI_IMAGE_MODEL", "gemini-nano-banana-2.1")
    r = requests.post(
        f"https://generativelanguage.googleapis.com/v1/models/{model}:generateContent",
        headers={"x-goog-api-key": key("GEMINI_API_KEY")},
        json={"contents": [{"parts": [{"text": prompt}]}],
              "generationConfig": {"responseModalities": ["TEXT", "IMAGE"],
                                   "imageConfig": {"aspectRatio": aspect_ratio, "imageSize": "2K"}}},
        timeout=180)
    if not r.ok:
        raise ValueError(f"Gemini {r.status_code}: {r.text[:500]}")
    for part in r.json()["candidates"][0]["content"]["parts"]:
        if "inlineData" in part:
            ext = part["inlineData"]["mimeType"].split("/")[-1]
            return save(base64.b64decode(part["inlineData"]["data"]), f"gemini-{time.time_ns()}.{ext}")
    raise ValueError("Gemini returned no image")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 3 or sys.argv[1] not in ("search", "generate"):
        sys.exit(__doc__)
    if sys.argv[1] == "search":
        count = int(sys.argv[3]) if len(sys.argv) > 3 else 3
        print(json.dumps(search(sys.argv[2], count), ensure_ascii=False, indent=2))
    else:
        print(generate(sys.argv[2]))
