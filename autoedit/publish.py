"""পোস্ট করা: Studio এর নিজের YouTube আর Facebook ফাংশন দিয়েই, একই key (SHAKYNTO_SETTINGS, FB_PAGE_ID, FB_PAGE_TOKEN)।"""
import datetime, json, re
from pathlib import Path


def yt_meta(script):
    tags = [t.lstrip("#") for t in script["hashtags"]]
    hs = " ".join("#" + re.sub(r"[\s#,.!?'\"()\-–:;।]+", "", t) for t in tags[:15])
    credit = ("\n" + " · ".join(script["credits"])) if script.get("credits") else ""
    return dict(title=script["title"][:98], description=f"{script['description']}\n\nভিডিও: Shakynto{credit}\n{hs}",
                tags=", ".join(tags[:20]))


def publish(video, thumb, script, cfg, mark=" autoedit"):
    import studio as S
    d = Path(video).parent
    s = {"title": script["title"], "format": "short", "yt": yt_meta(script)}
    now = datetime.datetime.now(datetime.timezone.utc); dhaka = now + datetime.timedelta(hours=6)
    at = (now + datetime.timedelta(minutes=15)).strftime("%Y-%m-%dT%H:%M:%SZ")
    res = dict(day=dhaka.date().isoformat() + mark, title=script["title"], video="")
    import os
    where = os.environ.get("WHERE", "both")
    if where in ("both", "youtube") and cfg["publish"].get("youtube") and S.settings().get("yt"):
        try: res["video"] = S.upload(d, s, at)
        except Exception as e: print("YouTube problem:", e)
    if where in ("both", "facebook") and cfg["publish"].get("facebook"):
        try:
            fb = S.facebook(d, s, now.strftime("%Y-%m-%dT%H:%M:%SZ"), now=True)
            if fb: res["fb"] = fb
        except Exception as e: print("Facebook problem, YouTube is fine:", e)
    log = json.loads(S.LOG.read_text("utf8")) if S.LOG.exists() else []
    S.LOG.write_text(json.dumps(log + [res], ensure_ascii=False, indent=1), "utf8")
    return res
