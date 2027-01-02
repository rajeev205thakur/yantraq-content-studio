"""Surgical 2-voice zero-hum Gemini fix: Marathi + Telugu (final 2 of 8 languages!).
Fixes the exact 2 audible slips caught in real audio QA:
  - Marathi: 'बायो मधला' clearly (NOT 'daayo madhla'!) + 'शांत खोलीत' + 'फक्त नवीन कॉन्ट्रिब्यूटर्ससाठी!'
  - Telugu: 'తెలుగు' in pure Telugu Unicode (NOT Latin 'TELUGU' which slipped to 'kalupu'!) + 'నిశ్శబ్ద గదిలో' (quiet room)
Also marks Tamil & Punjabi as published in data.json with their live Instagram URLs.
"""
import importlib.util
import json
import os
import time
from datetime import datetime, timezone, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEDIA = os.path.join(ROOT, "media")
DATA_PATH = os.path.join(ROOT, "data.json")
IST = timezone(timedelta(hours=5, minutes=30))


def load_mod3():
    path = os.path.join(ROOT, "cloud_engine", "render_mr_te_pa_pack.py")
    spec = importlib.util.spec_from_file_location("mod3", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    mod3 = load_mod3()

    mr = dict(next(p for p in mod3.PACKS if p["id"] == "pack3_marathi_v1"))
    mr["lang_note"] = (
        "Speak completely natural, warm, friendly everyday Marathi (conversational Pune/Mumbai tone, NOT formal newsreader Marathi!).\n"
        "CRITICAL WORD PRONUNCIATION:\n"
        "- Pronounce 'बायो मधला' crystal clearly as 'BAA-yo madh-laa' with a firm 'B' sound (NEVER 'daayo' or 'daao'!).\n"
        "- Pronounce 'शांत खोलीत' cleanly as 'shaant kho-leet'.\n"
        "- Pronounce 'मराठी' cleanly as 'Ma-raa-thee'.\n"
        "- ZERO 'hmm', 'uh', humming, or throat-clearing sounds between sentences."
    )
    mr["script"] = (
        "नमस्कार! अहो, इंग्लिश येत नाही का? काहीच टेन्शन घेऊ नका! "
        "YantraQ AI घेऊन आलं आहे प्रोजेक्ट ध्वनी व्ही टू. "
        "घरी फ्री वेळेत, शांत खोलीत तुमच्या फोनवर, तुमच्या स्वतःच्या मराठी भाषेत कोणत्याही साध्या विषयावर गप्पा मारल्यासारखं बोला! "
        "गृहिणी, विद्यार्थी आणि फ्रीलान्सर्स, कोणीही सहज जॉईन होऊ शकतं. "
        "अतिशय आकर्षक पेमेंट आहे, कोणतीही रजिस्ट्रेशन फी नाही, आणि अनुभवाचीही गरज नाही! "
        "असेच अजून सोपे पेड प्रोजेक्ट्स सुद्धा येत राहतात. "
        "फक्त नवीन कॉन्ट्रिब्यूटर्ससाठी! "
        "कमेंटमध्ये मराठी लिहा! किंवा बायो मधला फॉर्म आत्ताच भरा."
    )

    te = dict(next(p for p in mod3.PACKS if p["id"] == "pack3_telugu_v1"))
    te["lang_note"] = (
        "Speak completely natural, warm, friendly everyday Telugu (conversational Hyderabad/Andhra/Telangana vibe, NOT formal newsreader Telugu!).\n"
        "CRITICAL WORD PRONUNCIATION:\n"
        "- Pronounce 'తెలుగు' crystal clearly as 'TE-lu-gu' (NEVER 'kalupu' or 'telupu'!).\n"
        "- Pronounce 'బయో లో' crystal clearly as 'BAA-yo lo' with a firm 'B' sound.\n"
        "- Pronounce 'నిశ్శబ్ద గదిలో' smoothly.\n"
        "- ZERO 'hmm', 'uh', humming, or throat-clearing sounds between sentences."
    )
    te["script"] = (
        "నమస్కారం! ఇంగ్లీష్ రాదా? ఏం ప్రాబ్లం లేదు! "
        "YantraQ AI తీసుకొచ్చింది ప్రాజెక్ట్ ధ్వని వి టూ. "
        "ఇంట్లో ఫ్రీ టైంలో, నిశ్శబ్ద గదిలో మీ ఫోన్లోనే, మీ సొంత తెలుగు భాషలో ఏదైనా సింపుల్ టాపిక్ గురించి మాట్లాడితే చాలు! "
        "గృహిణులు, స్టూడెంట్స్, ఫ్రీలాన్సర్స్ ఎవరైనా సులభంగా జాయిన్ అవ్వొచ్చు. "
        "చాలా మంచి పేమెంట్ ఉంది, రిజిస్ట్రేషన్ ఫీ లేదు, అనుభవం కూడా అవసరం లేదు! "
        "ఇలాంటి మరిన్ని సింపుల్ పెయిడ్ ప్రాజెక్ట్స్ కూడా వస్తూనే ఉంటాయి. "
        "కొత్త కాంట్రిబ్యూటర్స్ కి మాత్రమే! "
        "కామెంట్ లో తెలుగు అని రాయండి! లేదా బయో లో ఉన్న ఫామ్ ఇప్పుడే ఫిల్ చేయండి."
    )

    new_entries = []
    for idx, sp in enumerate([mr, te]):
        print(f"\n=== RENDERING CLEAN ZERO-HUM {sp['id']} ===")
        mod3.assert_pack_clean(sp)
        v_wav = os.path.join(MEDIA, f"_{sp['id']}.wav")
        a_m4a = os.path.join(MEDIA, f"_{sp['id']}.m4a")
        post_png = os.path.join(MEDIA, f"{sp['id']}_post.png")
        cov_png = os.path.join(MEDIA, f"{sp['id']}_cover.png")
        out_mp4 = os.path.join(MEDIA, f"{sp['id']}.mp4")

        dur = mod3.synth_voice(sp["script"], "", sp["voice"], sp["lang_note"], sp["mood"], v_wav, sp["theme"])
        total = mod3.build_mixed_audio(v_wav, dur, a_m4a)
        mod3.render_post(sp, post_png)
        mod3.render_cover(sp, cov_png)
        mod3.render_reel(sp, v_wav, a_m4a, total, out_mp4)
        os.remove(v_wav)
        os.remove(a_m4a)

        new_entries.append({
            "id": sp["id"],
            "date": datetime.now(IST).strftime("%Y-%m-%d"),
            "title": sp["title"],
            "format": f"Post + Cover + Reel MP4 ({total:.0f}s)",
            "pillar": "Dhwani V2 Hiring",
            "language": sp["lang_label"],
            "status": "pending",
            "source": "Official YantraQ AI Opening",
            "cta_url": mod3.APPLY_URL,
            "suggested_song": "Pure Clean Voiceover (Zero Hum) - Optional trending instrumental 8-12% on Instagram App",
            "caption": sp["caption"],
            "media": f"media/{sp['id']}_post.png",
            "reel_media": f"media/{sp['id']}.mp4",
        })
        if idx == 0:
            print("Sleeping 22s for RPM safety...")
            time.sleep(22)

    with open(DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    new_ids = {e["id"] for e in new_entries}
    live_urls = {
        "pack2_tamil_v1": "https://www.instagram.com/yantraq.ai/reel/DhsuFzKN-_p/",
        "pack3_punjabi_v1": "https://www.instagram.com/yantraq.ai/reel/DhsuRftvU2x/",
    }
    rest = []
    for p in data.get("posts", []):
        if p["id"] in new_ids:
            continue
        if p["id"] in live_urls:
            p = dict(p)
            p["status"] = "published"
            p["published_url"] = live_urls[p["id"]]
        rest.append(p)

    data["posts"] = new_entries + rest
    data["updated_at"] = datetime.now(IST).isoformat(timespec="seconds")
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print("\nDONE! Marathi + Telugu clean zero-hum Reels saved & Tamil/Punjabi marked published.")


if __name__ == "__main__":
    main()
