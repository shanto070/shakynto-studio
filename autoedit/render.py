"""০৪ Storyboard (প্রতি দৃশ্যের স্থির ছবি + অটো চেক) আর ফাইনাল রেন্ডার।
HTML কম্পোজিশনকে হেডলেস Chromium এ ফ্রেম ধরে ধরে আঁকা হয়, তারপর ffmpeg দিয়ে MP4।"""
import json, subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
FONTS = (HERE / "assets" / "fonts").as_uri()


def build_page(script, work):
    tl = {"total": script["total"], "punch": script["punch"], "scenes": [
        {k: sc.get(k) for k in ("type", "show", "value", "unit", "sub", "items", "icon", "say", "start", "dur",
                                "voice_at", "voice_dur", "beats", "url")} | {"image": Path(sc["image"]).as_uri() if sc.get("image") else None}
        for sc in script["scenes"]]}
    html = (HERE / "composition.html").read_text().replace("FONTS/", FONTS + "/") \
        .replace("/*TIMELINE*/null", json.dumps(tl, ensure_ascii=False))
    page = Path(work) / "composition.html"; page.write_text(html)
    return page


def _open(p, page_path):
    b = p.chromium.launch(args=["--disable-web-security", "--allow-file-access-from-files"])
    pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
    pg.goto(page_path.as_uri())
    fits = pg.evaluate("window.ready")
    return b, pg, fits


def storyboard(script, work):
    """প্রতি দৃশ্যের মাঝের একটা ফ্রেম + একসাথে একটা শিট। লেখা না ধরলে আগেই ছোট করা হয়।"""
    from playwright.sync_api import sync_playwright
    work = Path(work); page = build_page(script, work); shots = []
    with sync_playwright() as p:
        b, pg, fits = _open(p, page)
        for i, sc in enumerate(script["scenes"]):
            pg.evaluate(f"renderAt({sc['start'] + min(sc['dur'] * 0.7, sc['dur'] - 0.2)})")
            out = work / f"board{i}.jpg"; pg.screenshot(path=str(out), type="jpeg", quality=80); shots.append(out)
        b.close()
    for i, f in enumerate(fits):
        if f < 0.99:
            print(f"[storyboard] scene {i}: text too big, auto-shrunk to {f:.0%}")
    n = len(shots); cols = min(n, 4)
    inputs = sum([["-i", str(s)] for s in shots], [])
    grid = "".join(f"[{i}:v]scale=270:480[s{i}];" for i in range(n))
    layout = "|".join(f"{(i % cols) * 270}_{(i // cols) * 480}" for i in range(n))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *inputs, "-filter_complex",
                    grid + "".join(f"[s{i}]" for i in range(n)) + f"xstack=inputs={n}:layout={layout}:fill=black",
                    str(work / "storyboard.jpg")], check=True)
    script["fits"] = fits
    return work / "storyboard.jpg"


def render(script, audio, out, fps=30):
    from playwright.sync_api import sync_playwright
    work = Path(out).parent; page = build_page(script, work)
    frames = int(script["total"] * fps)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps), "-c:v", "mjpeg",
                           "-i", "-", "-i", str(audio), "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast",
                           "-crf", "20", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest",
                           "-movflags", "+faststart", str(out)], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        b, pg, _ = _open(p, page)
        for f in range(frames):
            pg.evaluate(f"renderAt({f / fps:.4f})")
            ff.stdin.write(pg.screenshot(type="jpeg", quality=90))
            if f % 150 == 0:
                print(f"[render] {f}/{frames}")
        b.close()
    ff.stdin.close(); ff.wait()
    return out


def thumbnail(script, work):
    """থাম্বনেইল: হুক দৃশ্যের সবচেয়ে ভরা মুহূর্ত।"""
    from playwright.sync_api import sync_playwright
    page = build_page(script, work); out = Path(work) / "thumbnail.jpg"
    sc = script["scenes"][0]
    with sync_playwright() as p:
        b, pg, _ = _open(p, page)
        pg.evaluate(f"renderAt({sc['start'] + sc['dur'] - 0.15}); document.getElementById('cap').innerHTML=''")
        pg.screenshot(path=str(out), type="jpeg", quality=90); b.close()
    return out
