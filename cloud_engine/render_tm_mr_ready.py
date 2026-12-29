"""Targeted 2-voice Gemini render: Fresh Tamil (QA-polished) + Marathi (Pack 3).
Strictly Gemini-ONLY humanized voices (ZERO edge-tts, ZERO model badges, ZERO exact prices).
Also marks Kannada & Bengali as published in data.json with their live Instagram URLs.
"""
import importlib.util
import json
import os
import sys
import time
from datetime import datetime, timezone, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEDIA = os.path.join(ROOT, "media")
DATA_PATH = os.path.join(ROOT, "data.json")
IST = timezone(timedelta(hours=5, minutes=30))


def load_mod(name, filename):
    path = os.path.join(ROOT, "cloud_engine", filename)
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def run_tamil(mod2):
    sp = dict(next(p for p in mod2.PACKS if p["id"] == "pack2_tamil_v1"))
    # Clean QA polish: natural quiet-room mention + crisp sentence break at ending to avoid TTS stutter
    sp["script"] = (
        "வணக்கம்! இங்கிலீஷ் தெரியலையா? கவலையே படாதீங்க! "
        "YantraQ AI கொண்டு வந்திருக்கு ப்ராஜெக்ட் த்வனி வி டூ. "
        "வீட்ல ஃப்ரீயா இருக்குற நேரத்துல, அமைதியான ரூம்ல உங்க போன்ல, உங்க சொந்த தமிழ் மொழியில எந்த ஒரு சிம்பிள் டாபிக் பத்தியும் பேசினா போதும்! "
        "குடும்பப் பெண்கள், ஸ்டூடண்ட்ஸ், ஃப்ரீலான்சர்ஸ் யாரு வேணாலும் ஜாயின் பண்ணலாம். "
        "அசத்தலான பேமெண்ட் இருக்கு, ரெஜிஸ்ட்ரேஷன் ஃபீ எதுவுமே இல்ல, முன் அனுபவமும் தேவையில்ல! "
        "இதே மாதிரி இன்னும் நிறைய சிம்பிள் பெய்ட் ப்ராஜெக்ட்ஸும் வந்துட்டு இருக்கு. "
        "புதியவர்களுக்கு மட்டும்! "
        "கமெண்ட்ல தமிழ்னு போடுங்க! இல்லன்னா, பயோல இருக்குற ஃபார்மை இப்போ ஃபில் பண்ணுங்க."
    )
    sp["post_hook"] = "Unga sondha Tamil mozhiyila chinna topic pathi pesina pothum!"
    sp["post_cards"] = [
        sp["post_cards"][0],
        sp["post_cards"][1],
        ("More Projects", "Join once, stay notified for future simple paid gigs!", mod2.ORANGE),
    ]
    sp["offer_items"] = [
        sp["offer_items"][0],
        sp["offer_items"][1],
        ("Innum Neriya Projects!", mod2.ORANGE),
        sp["offer_items"][3],
    ]
    mod2.assert_pack_clean(sp)

    v_wav = os.path.join(MEDIA, f"_{sp['id']}.wav")
    a_m4a = os.path.join(MEDIA, f"_{sp['id']}.m4a")
    post_png = os.path.join(MEDIA, f"{sp['id']}_post.png")
    cov_png = os.path.join(MEDIA, f"{sp['id']}_cover.png")
    out_mp4 = os.path.join(MEDIA, f"{sp['id']}.mp4")

    print("\n=== RENDERING FRESH TAMIL (pack2_tamil_v1) ===")
    dur, _ = mod2.synth_voice(sp["script"], sp["voice"], sp["lang_note"], sp["mood"], v_wav, sp["theme"])
    total = mod2.build_mixed_audio(v_wav, dur, a_m4a)
    mod2.render_post(sp, post_png)
    mod2.render_cover(sp, cov_png)
    mod2.render_reel(sp, v_wav, a_m4a, total, out_mp4)
    os.remove(v_wav)
    os.remove(a_m4a)

    return {
        "id": sp["id"],
        "date": datetime.now(IST).strftime("%Y-%m-%d"),
        "title": sp["title"],
        "format": f"Post + Cover + Reel MP4 ({total:.0f}s)",
        "pillar": "Dhwani V2 Hiring",
        "language": sp["lang_label"],
        "status": "pending",
        "source": "Official YantraQ AI Opening",
        "cta_url": mod2.APPLY_URL,
        "suggested_song": sp["suggested_song"],
        "caption": sp["caption"],
        "media": f"media/{sp['id']}_post.png",
        "reel_media": f"media/{sp['id']}.mp4",
    }


def run_marathi(mod3):
    sp = dict(next(p for p in mod3.PACKS if p["id"] == "pack3_marathi_v1"))
    # Clean quiet-room mention in spoken script as well
    sp["script"] = (
        "नमस्कार! अहो, इंग्लिश येत नाही का? काहीच टेन्शन घेऊ नका! "
        "YantraQ AI घेऊन आलं आहे प्रोजेक्ट ध्वनी व्ही टू. "
        "घरी फ्री वेळेत, शांत खोलीत तुमच्या फोनवर, तुमच्या स्वतःच्या मराठी भाषेत कोणत्याही साध्या विषयावर गप्पा मारल्यासारखं बोला! "
        "गृहिणी, विद्यार्थी आणि फ्रीलान्सर्स, कोणीही सहज जॉईन होऊ शकतं. "
        "अतिशय आकर्षक पेमेंट आहे, कोणतीही रजिस्ट्रेशन फी नाही, आणि अनुभवाचीही गरज नाही! "
        "असेच अजून सोपे पेड प्रोजेक्ट्स सुद्धा येत राहतात. "
        "नवीन कॉन्ट्रिब्यूटर्ससाठी मर्यादित जागा! "
        "कमेंटमध्ये MARATHI लिहा! किंवा बायोमधला फॉर्म आत्ताच भरा."
    )
    mod3.assert_pack_clean(sp)

    v_wav = os.path.join(MEDIA, f"_{sp['id']}.wav")
    a_m4a = os.path.join(MEDIA, f"_{sp['id']}.m4a")
    post_png = os.path.join(MEDIA, f"{sp['id']}_post.png")
    cov_png = os.path.join(MEDIA, f"{sp['id']}_cover.png")
    out_mp4 = os.path.join(MEDIA, f"{sp['id']}.mp4")

    print("\n=== RENDERING FRESH MARATHI (pack3_marathi_v1) ===")
    dur = mod3.synth_voice(sp["script"], sp["fallback_script"], sp["voice"], sp["lang_note"], sp["mood"], v_wav, sp["theme"])
    total = mod3.build_mixed_audio(v_wav, dur, a_m4a)
    mod3.render_post(sp, post_png)
    mod3.render_cover(sp, cov_png)
    mod3.render_reel(sp, v_wav, a_m4a, total, out_mp4)
    os.remove(v_wav)
    os.remove(a_m4a)

    return {
        "id": sp["id"],
        "date": datetime.now(IST).strftime("%Y-%m-%d"),
        "title": sp["title"],
        "format": f"Post + Cover + Reel MP4 ({total:.0f}s)",
        "pillar": "Dhwani V2 Hiring",
        "language": sp["lang_label"],
        "status": "pending",
        "source": "Official YantraQ AI Opening",
        "cta_url": mod3.APPLY_URL,
        "suggested_song": sp["suggested_song"],
        "caption": sp["caption"],
        "media": f"media/{sp['id']}_post.png",
        "reel_media": f"media/{sp['id']}.mp4",
    }


def main():
    mod2 = load_mod("mod2", "render_tn_kn_bn_pack.py")
    mod3 = load_mod("mod3", "render_mr_te_pa_pack.py")

    tamil_entry = run_tamil(mod2)
    print("Sleeping 22s for RPM safety...")
    time.sleep(22)
    marathi_entry = run_marathi(mod3)

    with open(DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    new_ids = {tamil_entry["id"], marathi_entry["id"]}
    updated_posts = []
    live_urls = {
        "pack2_kannada_v1": "https://www.instagram.com/yantraq.ai/reel/DhhfRQuuwN5/",
        "pack2_bengali_v1": "https://www.instagram.com/yantraq.ai/reel/DhhfY5jNitW/",
    }
    for p in data.get("posts", []):
        if p["id"] in new_ids:
            continue
        if p["id"] in live_urls:
            p = dict(p)
            p["status"] = "published"
            p["published_url"] = live_urls[p["id"]]
        updated_posts.append(p)

    data["posts"] = [tamil_entry, marathi_entry] + updated_posts
    data["updated_at"] = datetime.now(IST).isoformat(timespec="seconds")
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print("\nDONE! Tamil (fresh clean) + Marathi rendered & data.json updated (Kannada + Bengali marked published).")


if __name__ == "__main__":
    main()
