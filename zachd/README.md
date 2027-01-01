# ভাবো তো যদি (Bhabo To Jodi)

Zach D. Films ধাঁচের 3D "যদি / কেন" বাংলা শর্টস, নতুন Facebook পেজ "ভাবো তো যদি - Bhabo To Jodi" এর জন্য।

- 3D ইঞ্জিন: [claude-animation-skills](https://github.com/artemnovitckii/claude-animation-skills) এর `zach-d-films` (MIT, `engine/LICENSE-claude-animation-skills`)।
  বাংলা কণ্ঠের সময় আর বাংলা ক্যাপশন (Hind Siliguri) যোগ করা হয়েছে (`engine/src/main.js`, `engine/index.html`)।
- `episodes/<id>/`: প্রতিটা পর্বের `shots.js` (3D শট) আর `episode.json` (বাংলা লাইন)।
- `write.py`: Gemini নতুন পর্ব লেখে, কয়েকটা ফ্রেম এঁকে ভুল আর মান যাচাই করে।
- `make.py`: কণ্ঠ (Microsoft এর বাংলা ছেলের কণ্ঠ, শব্দ-সময়সহ), গান, রেন্ডার (GPU ছাড়া SwiftShader), তারপর পেজে পোস্ট।
- চালানো: Actions → "Bhabo To Jodi" → Run workflow। দরকারি Secrets: `BHABO_PAGE_ID`, `BHABO_PAGE_TOKEN`।
