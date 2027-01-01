"""Shakynto AutoEdit: PDF এর ১০টা এডিটিং টুলের কাজ এক পাইপলাইনে, Studio এর ভেতরে।
চালাও:  python autoedit.py --draft                 (শুধু বানাও, পোস্ট করো না)
        python autoedit.py                         (বানিয়ে YouTube + Facebook এ পোস্ট)
        python autoedit.py --topic tea-stall-profit --draft"""
import argparse, datetime, json, os, random, sys, time
from pathlib import Path
import yaml
from autoedit import script as SC, voice as V, broll as B, rhythm as R, audio as A, render as RD, publish as P

HERE = Path(__file__).resolve().parent
CFG = HERE / "autoedit" / "config.yaml"


def done_today(mark=" autoedit"):
    day = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=6)).date().isoformat() + mark
    log = json.loads((HERE / "titles.json").read_text("utf8")) if (HERE / "titles.json").exists() else []
    return sum(1 for x in log if x.get("day") == day and (x.get("video") or x.get("fb")))


def run(category=None, topic=None, publish=True):
    cfg = yaml.safe_load(CFG.read_text("utf8"))
    if publish and os.environ.get("DAILY_MAX"):   # SLOTS: বাংলাদেশ সময়ে যে ঘণ্টাগুলোর পরে একটা করে ভিডিও যাবে
        hour = (datetime.datetime.now(datetime.timezone.utc) + datetime.timedelta(hours=6)).hour
        due = min(int(os.environ["DAILY_MAX"]), sum(hour >= int(h) for h in os.environ.get("SLOTS", "9,12,15,17,19,21").split(",")))
        if done_today() >= due:
            return print(f"এখন কিছু বানানোর নেই: আজ {done_today()}টা হয়েছে, এই সময় পর্যন্ত {due}টা দরকার।")
    category = category or random.choice(cfg["daily"]["categories"])
    work = HERE / "videos" / ("autoedit-" + time.strftime("%Y%m%d-%H%M%S")); work.mkdir(parents=True, exist_ok=True)
    log = lambda m: print(f"[{time.strftime('%H:%M:%S')}] {m}", flush=True)

    sc = SC.make_script(category, topic);       log(f"১. স্ক্রিপ্ট: {sc['title']} ({sc.get('category', category)})")
    log("২. বি-রোল / স্ক্রিন ক্যাপচার");          sc = B.fetch_broll(sc, work, cfg)
    log("৩. ভয়েস + রাফ কাট");                   sc = V.make_voice(sc, work / "voice", cfg)
    log(f"   কণ্ঠ: {sc['voice_engine']}")
    log("৪. ছন্দ (HyperFrames)");               sc = R.timeline(sc, R.profile(cfg), cfg["video"]["max_seconds"])
    log("৫. স্টোরিবোর্ড চেক");                   RD.storyboard(sc, work)
    log("৬. সাউন্ড ইফেক্ট + মিউজিক + মিক্স");     mix = A.mix(sc, work / "mix.wav", cfg)
    log("৭. মোশন গ্রাফিক্স রেন্ডার");             video = RD.render(sc, mix, work / "video.mp4", cfg["video"]["fps"])
    thumb = RD.thumbnail(sc, work)
    result = {"title": sc["title"], "video": str(video), "seconds": sc["total"], "voice": sc["voice_engine"]}
    if publish and sc["voice_engine"] == "espeak":
        log("আসল কণ্ঠ পাওয়া যায়নি, রোবটিক কণ্ঠের ভিডিও তাই পোস্ট হলো না")
    elif publish:
        log("৮. YouTube + Facebook এ পোস্ট");      result["posted"] = P.publish(video, thumb, sc, cfg)
    (work / "script.json").write_text(json.dumps(sc, ensure_ascii=False, indent=1, default=str), "utf8")
    log(f"শেষ: {result}")
    return result


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--category"); ap.add_argument("--topic"); ap.add_argument("--draft", action="store_true"); ap.add_argument("--post", action="store_true")
    a = ap.parse_args()
    run(a.category or os.environ.get("CATEGORY") or None, a.topic or os.environ.get("TOPIC_ID") or None, not a.draft)
