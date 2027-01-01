# AutoEdit (Studio এর ভেতরে)

PDF এর ১০টা ভিডিও এডিটিং টুলের কাজ এক জায়গায়: স্ক্রিপ্ট → বি-রোল → কণ্ঠ + রাফ কাট → কাটের ছন্দ (HyperFrames) → স্টোরিবোর্ড চেক → সাউন্ড ইফেক্ট + মিউজিক → মোশন গ্রাফিক্স রেন্ডার → YouTube + Facebook।

- চালানো: Actions → "AutoEdit videos" → Run workflow। publish বন্ধ রাখলে শুধু ভিডিও বানায়, Artifacts এ পাওয়া যায়।
- কণ্ঠ: Studio এর Gemini কণ্ঠ, না পেলে Microsoft নিউরাল বাংলা। দুটোই না পেলে রোবটিক কণ্ঠে বানায়, কিন্তু পোস্ট করে না।
- একই key: SHAKYNTO_SETTINGS, FB_PAGE_ID, FB_PAGE_TOKEN। ঐচ্ছিক PEXELS_API_KEY / PIXABAY_API_KEY দিলে পেছনে আসল ছবি বসে।
- পুরোনো studio.py, cartoon.py, viral.py আর তাদের workflow এ কোনো পরিবর্তন নেই।
