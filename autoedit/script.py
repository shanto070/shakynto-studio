"""ধাপ ১: বিষয় বাছাই আর স্ক্রিপ্ট।
Studio এর Gemini key দিয়ে নতুন স্ক্রিপ্ট লেখে; না পেলে topics/bank.json থেকে নেয়।"""
import json, random
from pathlib import Path

ROOT = Path(__file__).resolve().parent
LOG = ROOT.parent / "titles.json"   # Studio এর একই তালিকা, যাতে বিষয় বারবার না আসে

SCENE_TYPES = "hook, stat, big, bars, list, screen, cta"
PROMPT = """You write scripts for viral Bangla YouTube Shorts and Facebook Reels for the channel Shakynto. Category: {category}.
Titles already made (do not repeat these topics): {used}
Rules:
- 65 to 80 seconds (never under one minute), 11 to 14 scenes, all text in natural spoken Bangla.
- First scene type "hook": a question or surprise that makes people stay in the first 3 seconds.
- Last scene type "cta": ask viewers to comment, end with "ফলো করো শাকিন্তো".
- Facts must be correct; for estimates say "প্রায়" or "আনুমানিক". No real people, brands, politics, religion disputes, medical or money advice. Original, not copied.
- "say" is the narration: write numbers as Bangla words (তিনশো). "show" is short on-screen text (max 8 words), numbers as Bangla digits.
- Scene types: {types}. stat and big need "value" (Bangla digits), optional "unit"/"sub". bars needs "items": [{{"label","value" (a number)}}]. list needs "items": [{{"label"}}] (3 items). screen needs "url" of a public website.
- Every scene: "broll" = 2-4 English words for a stock photo search, "icon" = one of cup|coin|chart|shop|question|globe|leaf|bulb|clock|heart.
Return JSON only:
{{"id":"english-slug","category":"{category}","title":"catchy Bangla title under 60 characters","description":"2 lines in Bangla","hashtags":["#Shakynto", "... 10-15 trending Bangla and English hashtags including #shorts #reels"],"scenes":[...]}}"""


def used_titles():
    try:
        return [x.get("title", "") for x in json.loads(LOG.read_text("utf8"))]
    except Exception:
        return []


def validate(s):
    assert s.get("scenes") and s.get("title"), "script missing scenes/title"
    for sc in s["scenes"]:
        assert sc.get("say"), "scene without voice text"
        sc.setdefault("type", "stat"); sc.setdefault("icon", "bulb"); sc.setdefault("show", "")
        if sc["type"] == "bars":
            sc["items"] = [i for i in sc.get("items", []) if isinstance(i.get("value"), (int, float))][:5] or [{"label": "—", "value": 1}]
    tags = s.setdefault("hashtags", [])
    for t in ["#Shakynto", "#shorts", "#reels"]:
        if t not in tags:
            tags.append(t)
    s.setdefault("id", "autoedit"); s.setdefault("description", "")
    return s


def from_gemini(category):
    import studio as S
    return S.ask_json(PROMPT.format(category=category, used=", ".join(used_titles()[-40:]) or "none", types=SCENE_TYPES), 1.0)


def from_bank(category=None, topic_id=None):
    bank = json.loads((ROOT / "topics" / "bank.json").read_text("utf8"))
    if topic_id:
        return next(b for b in bank if b["id"] == topic_id)
    used = set(used_titles())
    pool = [b for b in bank if b["title"] not in used and (not category or b["category"] == category)] \
        or [b for b in bank if b["title"] not in used] or bank
    return random.choice(pool)


def make_script(category, topic_id=None):
    if not topic_id:
        try:
            return validate(from_gemini(category))
        except Exception as e:
            print("[script] Gemini failed, using bank:", str(e)[:120])
    return validate(from_bank(category, topic_id))
