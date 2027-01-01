"""০৫ HyperFrames ধাপ: কাটের ছন্দ ঠিক করা।
প্রিসেট থেকে, অথবা কোনো রেফারেন্স ভিডিও থেকে সে কত সেকেন্ড পরপর কাট করে সেটা মেপে।"""
import re, subprocess

PRESETS = {
    # hook_cut: প্রথম ৫ সেকেন্ডে কত সেকেন্ড পরপর কাট/জুম, body_cut: বাকি অংশে
    "viral_fast": {"hook_cut": 0.9, "body_cut": 1.8, "lead": 0.12, "tail": 0.28, "punch": 1.10},
    "calm_explainer": {"hook_cut": 1.6, "body_cut": 3.0, "lead": 0.25, "tail": 0.5, "punch": 1.04},
}


def cuts_from_reference(path):
    """ffmpeg দিয়ে রেফারেন্স ভিডিওর দৃশ্য বদলের সময় বের করে।"""
    r = subprocess.run(["ffmpeg", "-i", path, "-vf", "select='gt(scene,0.32)',showinfo", "-an", "-f", "null", "-"],
                       capture_output=True, text=True)
    times = [float(t) for t in re.findall(r"pts_time:([\d.]+)", r.stderr)]
    return times


def profile(cfg):
    rc = cfg.get("rhythm", {})
    p = dict(PRESETS.get(rc.get("preset"), PRESETS["viral_fast"]))
    ref = rc.get("reference_video")
    if ref:
        t = cuts_from_reference(ref)
        first = [x for x in t if x < 5]
        rest = [x for x in t if x >= 5]
        if len(first) >= 2:
            p["hook_cut"] = max(0.5, 5 / (len(first) + 1))
        if len(rest) >= 2:
            p["body_cut"] = max(0.8, (rest[-1] - rest[0]) / (len(rest) - 1))
        print(f"[rhythm] reference: {len(t)} cuts -> hook {p['hook_cut']:.2f}s, body {p['body_cut']:.2f}s")
    return p


def timeline(script, p, max_seconds=58):
    t = 0.0
    for i, sc in enumerate(script["scenes"]):
        lead = 0.05 if i == 0 else p["lead"]
        sc["start"] = round(t, 3)
        sc["voice_at"] = round(t + lead, 3)
        sc["dur"] = round(lead + sc["voice_dur"] + p["tail"], 3)
        # দৃশ্যের ভেতরের ছোট কাট (ব্যাকগ্রাউন্ড বদল/জুম পাঞ্চ)
        step = p["hook_cut"] if t < 5 else p["body_cut"]
        sc["beats"] = [round(x * step, 3) for x in range(1, int(sc["dur"] / step) + 1) if x * step < sc["dur"] - 0.3]
        t += sc["dur"]
    if t > max_seconds:
        print(f"[rhythm] warning: {t:.1f}s is longer than {max_seconds}s")
    script["total"] = round(t + 0.6, 3)
    script["punch"] = p["punch"]
    return script
