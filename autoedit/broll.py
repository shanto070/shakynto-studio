"""০২ Free B-roll + ০৬ স্ক্রিন ক্যাপচার (OpenScreen এর বদলে)।
Pexels/Pixabay থেকে ফ্রি লাইসেন্সের পোর্ট্রেট ছবি আনে। key না থাকলে দৃশ্যটা নিজে আঁকা ব্যাকগ্রাউন্ডে চলে।"""
import os, json, urllib.parse, urllib.request
from pathlib import Path

UA = {"User-Agent": "ShakyntoAutoEdit/1.0"}


def _get(url, headers=None):
    req = urllib.request.Request(url, headers={**UA, **(headers or {})})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read()


def pexels(q):
    key = os.environ.get("PEXELS_API_KEY")
    if not key:
        return None
    data = json.loads(_get("https://api.pexels.com/v1/search?" + urllib.parse.urlencode(
        {"query": q, "orientation": "portrait", "per_page": 8}), {"Authorization": key}))
    for p in data.get("photos", []):
        return p["src"]["large2x"], f"Photo: {p['photographer']} / Pexels"


def pixabay(q):
    key = os.environ.get("PIXABAY_API_KEY")
    if not key:
        return None
    data = json.loads(_get("https://pixabay.com/api/?" + urllib.parse.urlencode(
        {"key": key, "q": q, "orientation": "vertical", "image_type": "photo", "safesearch": "true", "per_page": 8})))
    for h in data.get("hits", []):
        return h["largeImageURL"], f"Image: {h['user']} / Pixabay"


def screen_capture(url, out):
    """ওয়েবসাইটের লম্বা স্ক্রিনশট; ভিডিওতে এটার ওপর অটো জুম আর স্ক্রল হয়।"""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        pg.goto(url, wait_until="networkidle", timeout=30000)
        pg.screenshot(path=str(out), full_page=True, type="jpeg", quality=85)
        b.close()


def fetch_broll(script, work, cfg):
    work = Path(work) / "broll"; work.mkdir(parents=True, exist_ok=True)
    credits = []
    used = set()
    for i, sc in enumerate(script["scenes"]):
        sc["image"] = None
        try:
            if sc.get("type") == "screen" and sc.get("url") and cfg.get("screen_capture", {}).get("enabled", True):
                out = work / f"screen{i}.jpg"; screen_capture(sc["url"], out); sc["image"] = str(out)
                continue
            q = sc.get("broll")
            if not q:
                continue
            for prov in (pexels, pixabay):
                if prov.__name__ not in cfg["broll"]["providers"]:
                    continue
                got = prov(q)
                if got and got[0] not in used:
                    used.add(got[0])
                    out = work / f"b{i}.jpg"; out.write_bytes(_get(got[0])); sc["image"] = str(out)
                    credits.append(got[1]); break
        except Exception as e:
            print(f"[broll] scene {i}: {str(e)[:90]} -> drawn background")
    script["credits"] = sorted(set(credits))
    return script
