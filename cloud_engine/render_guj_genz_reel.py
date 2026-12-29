"""Gujarati GenZ / College Boys Reel (100% pure Gemini MALE voice: Puck).
Clean brand-only visuals: ZERO AI/model/voice badges, ZERO exact payout figures.
Reuses rendering engine from render_tn_kn_bn_pack.py.
"""
import importlib.util
import json
import os
from datetime import datetime, timezone, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEDIA = os.path.join(ROOT, "media")
DATA_PATH = os.path.join(ROOT, "data.json")
IST = timezone(timedelta(hours=5, minutes=30))


def load_engine():
    path = os.path.join(ROOT, "cloud_engine", "render_tn_kn_bn_pack.py")
    spec = importlib.util.spec_from_file_location("eng", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def assert_pure_gujarati(txt):
    bad = [ch for ch in txt if 0x0900 <= ord(ch) <= 0x097F]
    assert not bad, f"DEVANAGARI CHARS LEAKED IN GUJARATI SCRIPT: {bad}"


def main():
    mod = load_engine()
    # Add vibrant Gujarati GenZ theme
    mod.THEMES["guj_genz"] = {
        "top": (255, 250, 241),
        "mid": (253, 237, 218),
        "low": (205, 224, 248),
        "wave": (152, 182, 224, 140),
        "accent": (196, 82, 12),
    }

    sp = {
        "id": "pack_guj_genz_v1",
        "theme": "guj_genz",
        "voice": "Puck",
        "lang_label": "Gujarati (GenZ Boys)",
        "lang_note": (
            "Speak completely natural, energetic, friendly, everyday Gujarati like a cool young guy from Ahmedabad/Surat "
            "(conversational college/hostel buddy vibe, NOT formal newsreader Gujarati!)."
        ),
        "mood": (
            "smiling, chilled-out, energetic 22-year-old Gujarati guy talking excitedly to his college friends "
            "over cutting chai at a kitli. Genuine laughter/warmth, natural breathing pauses, zero robotic or salesy tone."
        ),
        "script": (
            "ઓ બકા! શું ચાલે છે ભાઈ? પોકેટ મનીનું ટેન્શન છે કે શું? "
            "ચિલ કર! YantraQ AI લઈને આવ્યું છે પ્રોજેક્ટ ધ્વનિ વી ટૂ, એકદમ સિમ્પલ સીન! "
            "હોસ્ટેલ હોય કે ઘર, ફ્રી ટાઈમમાં શાંત રૂમમાં બસ તારા ફોનથી, તારી પોતાની ગુજરાતી ભાષામાં ક્રિકેટ, ચા કે ડેઈલી લાઈફ જેવા કોઈ પણ સિમ્પલ ટોપિક પર ગપ્પા માર! "
            "કોલેજ સ્ટુડન્ટ્સ, ફ્રીલાન્સર્સ અને યંગસ્ટર્સ, બધા માટે સુપર મોકો છે. ઇંગ્લિશ ના આવડે તો કંઈ વાંધો નહીં! "
            "સોલિડ પેમેન્ટ રેટ છે, ઝીરો રજીસ્ટ્રેશન ફી, અને કોઈ એક્સપિરિયન્સની પણ જરૂર નથી! "
            "આવા બીજા મસ્ત પેઇડ પ્રોજેક્ટ્સ પણ આવતા રહે છે. "
            "ફક્ત નવા કોન્ટ્રિબ્યુટર્સ માટે જ! "
            "કમેન્ટમાં ગુજરાતી લખ! અથવા બાયોવાળું ફોર્મ હમણાં જ ભરી દે. ગેંગમાં શેર કરવાનું ભૂલતો નહીં!"
        ),
        "title": "GUJARATI GENZ SPECIAL: Pocket Money Ni Tension? Chhod!",
        "cover_badge": "O BAKA! COLLEGE & GENZ",
        "cover_hook": "Pocket Money\nTension? Chhod!",
        "cover_pill": "Scene Set Che!",
        "cover_sub": "Solid Rate  |  Zero Fee  |  WFH",
        "intro_line1": "Gujarati GenZ Edition",
        "intro_line2": "Hostel Hoy Ke Ghar, Full Vibe!",
        "who_title": "AA BADHA MATE SCENE SET!",
        "who_items": [
            ("College Boys & Youth (18+)", mod.ORANGE),
            ("Freelancers & Creators", (196, 82, 12)),
            ("Quiet Room + Phone", mod.ORANGE),
            ("No English Tension!", (196, 82, 12)),
        ],
        "offer_title": "YANTRAQ AI GENZ DROP!",
        "offer_items": [
            ("Solid Pay Rate!", mod.ORANGE),
            ("Zero Registration Fee", (196, 82, 12)),
            ("Chai, Cricket & Gappa!", mod.ORANGE),
            ("New Contributors Only!", (196, 82, 12)),
        ],
        "cta_head": "2 Min Ma Form Bhar!",
        "cta_btn": "APPLY | LINK IN BIO",
        "cta_comment": 'Comment "GUJARATI" for Link!',
        "cta_share": "Gang Ma Share Kar Bhai!",
        "beats": [(0.19, "hook"), (0.36, "intro"), (0.58, "who"), (0.80, "offer"), (1.0, "cta")],
        "caption": (
            "O Baka! Pocket money ni tension chhod! Scene set che bhai, English ni magajmari nahi, fakt Gujarati ma vaat kar!\n\n"
            "Project Dhwani V2 by YantraQ AI (Gujarati GenZ & College Special):\n"
            "• Hostel room hoy ke ghar, quiet room ma phone thi simple solo voice recording\n"
            "• Solid pay rate (full details form ma che!)\n"
            "• College students, freelancers & youth (18+) mate super chance\n"
            "• Zero registration fee | Koi experience jaroori nahi\n"
            "• New contributors only (previous Dhwani V1 paid contributors not eligible) | Nava paid gigs pan malta rahese!\n\n"
            f"Comment GUJARATI or fill form via Link in Bio:\n{mod.APPLY_URL}\n\n"
            "Tari gang ma share kar, badha sathe apply karo!\n\n"
            "The Geometry of Possibility.\n\n"
            "#ProjectDhwani #GujaratiGenZ #CollegeJobsGujarat #Ahmedabad #YantraQAI"
        ),
        "suggested_song": "Original Gujarati Male Voiceover + Soft Ambient Bed (Optional Gujarati indie hip-hop 8-10%)",
    }

    assert_pure_gujarati(sp["script"])
    mod.assert_pack_clean(sp)

    v_wav = os.path.join(MEDIA, f"_{sp['id']}.wav")
    a_m4a = os.path.join(MEDIA, f"_{sp['id']}.m4a")
    out_mp4 = os.path.join(MEDIA, f"{sp['id']}.mp4")

    print("\n=== RENDERING GUJARATI GENZ MALE REEL (pack_guj_genz_v1) ===")
    dur, _ = mod.synth_voice(sp["script"], sp["voice"], sp["lang_note"], sp["mood"], v_wav, sp["theme"])
    total = mod.build_mixed_audio(v_wav, dur, a_m4a)
    mod.render_reel(sp, v_wav, a_m4a, total, out_mp4)
    os.remove(v_wav)
    os.remove(a_m4a)

    entry = {
        "id": sp["id"],
        "date": datetime.now(IST).strftime("%Y-%m-%d"),
        "title": sp["title"],
        "format": f"Post + Reel MP4 ({total:.0f}s)",
        "pillar": "Dhwani V2 Hiring",
        "language": sp["lang_label"],
        "status": "pending",
        "source": "Official YantraQ AI GenZ Campaign",
        "cta_url": mod.APPLY_URL,
        "suggested_song": sp["suggested_song"],
        "caption": sp["caption"],
        "media": "media/post_gujarati_genz_boys.png",
        "reel_media": f"media/{sp['id']}.mp4",
    }

    with open(DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    old = [p for p in data.get("posts", []) if p["id"] != sp["id"]]
    data["posts"] = [entry] + old
    data["updated_at"] = datetime.now(IST).isoformat(timespec="seconds")
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"DONE! {sp['id']}.mp4 ({total:.2f}s) saved & data.json updated!")


if __name__ == "__main__":
    main()
