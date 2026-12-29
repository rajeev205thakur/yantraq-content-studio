"""FINAL Gujarati Reel matching the exact approved poster:
  - "Jo Bakka! Pocket money ni tension levani j nahi!"
  - "Cha Par Charcha" (NOT Cha Ni Charcha)
  - "Ek vaar group ma jodai jao, nava paid gigs pan malta raheshe!"
  - ZERO "Comment" CTA (direct Google Form / WhatsApp ready!)
  - ZERO "bhai", ZERO "College & GenZ Special"
  - ZERO AI/model/voice badges, ZERO exact payout figures
  - Custom Studio Mic + Steaming Kitli Chai vector art (matching final poster!)
  - 100% pure Gujarati Unicode + consistent friendly-casual 'tame' grammar
  - Pure humanized Gemini MALE voice (Puck) with strict Gujarati pronunciation guide
"""
import importlib.util
import json
import math
import os
from datetime import datetime, timezone, timedelta
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
MEDIA = os.path.join(ROOT, "media")
DATA_PATH = os.path.join(ROOT, "data.json")
IST = timezone(timedelta(hours=5, minutes=30))

ORANGE = (249, 121, 2)
ORANGE_BRIGHT = (255, 146, 38)
ORANGE_SOFT = (255, 238, 220)
NAVY = (3, 27, 68)
NAVY_MID = (14, 52, 114)
WHITE = (255, 255, 255)
SLATE = (70, 92, 124)
LINE_BLUE = (200, 217, 238)
YELLOW_POP = (255, 214, 51)
ACC = (196, 82, 12)


def load_engine():
    path = os.path.join(ROOT, "cloud_engine", "render_tn_kn_bn_pack.py")
    spec = importlib.util.spec_from_file_location("eng", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def assert_pure_gujarati_script(txt):
    bad = [ch for ch in txt if 0x0900 <= ord(ch) <= 0x097F]
    assert not bad, f"DEVANAGARI LEAKED: {bad}"
    assert "ભાઈ" not in txt, "Remove bhai!"
    assert "કમેન્ટ" not in txt and "કોમેન્ટ" not in txt, "Remove comment CTA!"


def make_mic_chai_badge(size_w=260, size_h=160):
    art_w, art_h = 520, 320
    art = Image.new("RGBA", (art_w, art_h), (0, 0, 0, 0))
    ad = ImageDraw.Draw(art)
    for rr in range(150, 20, -18):
        ad.ellipse([260 - rr, 162 - rr, 260 + rr, 162 + rr], fill=ORANGE + (max(3, int(22 * (1 - rr / 160))),))

    mx, my = 188, 138
    for r, col in [(64, ORANGE), (92, NAVY_MID)]:
        ad.arc([mx - r, my - r, mx + r, my + r], 140, 220, fill=col + (185,), width=7)
    ad.rounded_rectangle([mx - 42, my - 72, mx + 42, my + 24], radius=42, fill=NAVY)
    for gy in (my - 48, my - 30, my - 12, my + 6):
        ad.rounded_rectangle([mx - 24, gy, mx + 24, gy + 7], radius=3, fill=ORANGE if gy == my - 30 else (72, 108, 164))
    ad.arc([mx - 60, my - 28, mx + 60, my + 62], 0, 180, fill=ORANGE, width=11)
    ad.line([(mx, my + 62), (mx, my + 98)], fill=NAVY, width=12)
    ad.rounded_rectangle([mx - 40, my + 92, mx + 40, my + 108], radius=8, fill=NAVY)

    tx, ty = 342, 164
    for sx, h_off in [(tx - 24, 0), (tx, -12), (tx + 24, 4)]:
        ad.arc([sx - 12, ty - 118 + h_off, sx + 12, ty - 78 + h_off], 240, 90, fill=ORANGE + (200,), width=6)
        ad.arc([sx - 12, ty - 86 + h_off, sx + 12, ty - 48 + h_off], 60, 270, fill=ORANGE + (140,), width=6)

    glass_outer = [(tx - 54, ty - 42), (tx + 54, ty - 42), (tx + 40, ty + 88), (tx - 40, ty + 88)]
    ad.polygon(glass_outer, fill=(235, 244, 255), outline=NAVY)
    ad.line(glass_outer + [glass_outer[0]], fill=NAVY, width=8, joint="curve")
    chai_fill = [(tx - 44, ty - 10), (tx + 44, ty - 10), (tx + 34, ty + 78), (tx - 34, ty + 78)]
    ad.polygon(chai_fill, fill=(214, 122, 34))
    ad.ellipse([tx - 44, ty - 19, tx + 44, ty - 1], fill=(252, 224, 186), outline=(184, 92, 18), width=3)
    for rx_top, rx_bot in [(-24, -18), (0, 0), (24, 18)]:
        ad.line([(tx + rx_top, ty - 6), (tx + rx_bot, ty + 76)], fill=(255, 255, 255, 95), width=4)
    ad.rounded_rectangle([tx - 46, ty + 80, tx + 46, ty + 96], radius=8, fill=NAVY)
    ad.rounded_rectangle([tx - 68, ty + 94, tx + 68, ty + 106], radius=6, fill=ORANGE)

    for (px, py, pr, pcol) in [
        (264, 72, 12, YELLOW_POP),
        (256, 114, 8, ORANGE),
        (106, 94, 7, ORANGE),
        (428, 112, 9, NAVY_MID),
        (434, 212, 7, ORANGE),
    ]:
        ad.polygon([(px, py - pr), (px + pr * 0.35, py - pr * 0.35), (px + pr, py),
                    (px + pr * 0.35, py + pr * 0.35), (px, py + pr),
                    (px - pr * 0.35, py + pr * 0.35), (px - pr, py),
                    (px - pr * 0.35, py - pr * 0.35)], fill=pcol)
    return art.resize((size_w, size_h), Image.Resampling.LANCZOS)


def render_custom_reel(mod, sp, voice_wav, audio_m4a, total, out_mp4):
    import subprocess
    W, H, FPS = 1080, 1920, 24
    tk = sp["theme"]
    rms = mod.compute_rms_per_frame(voice_wav, FPS)
    tmp = out_mp4 + ".frames"
    os.makedirs(tmp, exist_ok=True)
    n_frames = int(math.ceil(total * FPS))
    logo_orig = Image.open(os.path.join(ASSETS, "yq_mark_transparent.png")).convert("RGBA")
    lw_lg = int(logo_orig.size[0] * (112 / logo_orig.size[1]))
    logo_lg = logo_orig.resize((lw_lg, 112), Image.Resampling.LANCZOS)
    mic_chai = make_mic_chai_badge(364, 224)

    beats = sp["beats"]
    for fi in range(n_frames):
        t = fi / FPS
        frac = t / max(0.01, total)
        amp = rms[fi] if fi < len(rms) else 0.1
        img = mod.draw_bg(W, H, tk, t=t)
        d = ImageDraw.Draw(img)

        # Clean brand header (ZERO AI/model/voice badges!)
        lw = mod.paste_logo(img, 68, 68, target_h=54)
        d.line([(68 + lw + 16, 72), (68 + lw + 16, 118)], fill=ORANGE, width=3)
        d.text((68 + lw + 30, 70), "YANTRAQ AI", font=mod.pick_font("bold", 26), fill=NAVY)
        d.text((68 + lw + 30, 102), "@yantraq.ai", font=mod.pick_font("reg", 20), fill=ACC)

        # Progress bar
        d.rounded_rectangle([68, 152, W - 68, 160], radius=4, fill=(210, 224, 240))
        pw = int((W - 136) * min(1.0, frac))
        if pw > 6:
            d.rounded_rectangle([68, 152, 68 + pw, 160], radius=4, fill=ORANGE)

        b_start, b_idx = 0.0, len(beats) - 1
        for bi, (be, _) in enumerate(beats):
            if frac < be:
                b_idx = bi
                break
            b_start = be
        b_kind = beats[b_idx][1]
        bt = (frac - b_start) * total
        p = mod.ease_out_back(bt / 0.45)
        yo = int((1 - min(1.2, p)) * 40)

        if b_kind == "hook":
            pill = "JO BAKKA!"
            bw = int(d.textlength(pill, font=mod.pick_font("bold", 30))) + 76
            d.rounded_rectangle([(W - bw) // 2, 340 + yo, (W + bw) // 2, 412 + yo], radius=36, fill=NAVY)
            d.ellipse([(W - bw) // 2 + 22, 366 + yo, (W - bw) // 2 + 40, 384 + yo], fill=ORANGE_BRIGHT)
            d.text(((W - bw) // 2 + 52, 357 + yo), pill, font=mod.pick_font("bold", 30), fill=WHITE)
            # Hero Mic + Kitli Chai icon
            img.alpha_composite(mic_chai, ((W - 364) // 2, 434 + yo))
            mod.draw_wrapped(d, "Pocket Money\nNi Tension", mod.pick_font("bold", 84), NAVY, 64, 678 + yo, W - 128, gap=12)
            d.rounded_rectangle([120, 916 + yo, W - 120, 1068 + yo], radius=40, fill=ORANGE)
            mod.draw_wrapped(d, "Levani J Nahi!", mod.pick_font("bold", 68), WHITE, 130, 954 + yo, W - 260)
            mod.draw_wrapped(d, "Solid Rate  |  Zero Fee  |  WFH", mod.pick_font("bold", 34), ACC, 80, 1122 + yo, W - 160)
            mod.draw_wrapped(d, "Cha Par Charcha • Hostel • Ghar", mod.pick_font("reg", 29), SLATE, 80, 1178 + yo, W - 160)

        elif b_kind == "intro":
            d.rounded_rectangle([88, 430 + yo, W - 88, 1235 + yo], radius=42, fill=WHITE, outline=ORANGE, width=3)
            img.paste(logo_lg, ((W - lw_lg) // 2, 505 + yo), logo_lg)
            mod.draw_wrapped(d, "Project\nDhwani V2", mod.pick_font("bold", 82), NAVY, 120, 668 + yo, W - 240, gap=10)
            d.rounded_rectangle([W // 2 - 110, 898 + yo, W // 2 + 110, 908 + yo], radius=5, fill=ORANGE)
            mod.draw_wrapped(d, "Cha Par Charcha!", mod.pick_font("bold", 44), ACC, 110, 944 + yo, W - 220)
            mod.draw_wrapped(d, "English ni magajmari nahi,\nfakt Gujarati ma vaat!", mod.pick_font("reg", 34), SLATE, 110, 1020 + yo, W - 220, gap=8)

        elif b_kind == "who":
            mod.draw_wrapped(d, "BADHA MATE EKDUML SARAL!".replace("EKDUML", "EKDUM"), mod.pick_font("bold", 30), ORANGE, 80, 395 + yo, W - 160)
            for idx, (lbl, col) in enumerate(sp["who_items"]):
                cp = mod.ease_out_back((bt - idx * 0.14) / 0.36)
                cy = 490 + idx * 176 + int((1 - min(1.1, cp)) * 26)
                d.rounded_rectangle([88, cy, W - 88, cy + 138], radius=28, fill=WHITE, outline=LINE_BLUE, width=2)
                mod.draw_check(d, 152, cy + 69, r=26, col=col)
                mod.draw_wrapped(d, lbl, mod.pick_font("bold", 41), NAVY, 206, cy + 42, W - 310, align="left")

        elif b_kind == "offer":
            mod.draw_wrapped(d, "YANTRAQ AI SPECIAL!", mod.pick_font("bold", 30), ORANGE, 80, 395 + yo, W - 160)
            for idx, (lbl, col) in enumerate(sp["offer_items"]):
                cp = mod.ease_out_back((bt - idx * 0.14) / 0.36)
                cy = 490 + idx * 176 + int((1 - min(1.1, cp)) * 26)
                d.rounded_rectangle([88, cy, W - 88, cy + 138], radius=28,
                                    fill=ORANGE_SOFT if idx == 0 else WHITE,
                                    outline=ORANGE if idx == 0 else LINE_BLUE,
                                    width=4 if idx == 0 else 2)
                mod.draw_check(d, 152, cy + 69, r=26, col=col)
                mod.draw_wrapped(d, lbl, mod.pick_font("bold", 39), NAVY, 206, cy + 43, W - 310, align="left")

        else:
            # Clean Form-only CTA (ZERO "Comment" pill!)
            d.rounded_rectangle([88, 410 + yo, W - 88, 1320 + yo], radius=40, fill=WHITE, outline=ORANGE, width=3)
            img.paste(logo_lg, ((W - lw_lg) // 2, 488 + yo), logo_lg)
            mod.draw_wrapped(d, "2 Min Ma Form Bharo!", mod.pick_font("bold", 54), NAVY, 110, 646 + yo, W - 220)
            btn = "APPLY VIA FORM"
            bw = int(d.textlength(btn, font=mod.pick_font("bold", 32))) + 90
            d.rounded_rectangle([(W - bw) // 2, 770 + yo, (W + bw) // 2, 862 + yo], radius=46, fill=ORANGE)
            d.text(((W - (bw - 90)) // 2, 795 + yo), btn, font=mod.pick_font("bold", 32), fill=WHITE)
            mod.draw_wrapped(d, "Niche aapelu Google Form bharo\nane voice sample upload karo!", mod.pick_font("reg", 30), SLATE, 120, 902 + yo, W - 240, gap=6)
            mod.draw_wrapped(d, "New Contributors Only | Friends Sathe Share Karo!", mod.pick_font("bold", 25), ACC, 108, 1018 + yo, W - 216)
            d.line([(W // 2 - 80, 1086 + yo), (W // 2 + 80, 1086 + yo)], fill=LINE_BLUE, width=3)
            mod.draw_wrapped(d, "The Geometry of Possibility.", mod.pick_font("italic", 40), ORANGE, 110, 1124 + yo, W - 220)
            mod.draw_wrapped(d, "Follow @yantraq.ai", mod.pick_font("bold", 32), NAVY, 110, 1210 + yo, W - 220)

        mod.draw_reactive_wave(d, W // 2, H - 230, amp, t, ACC)
        d.text((68, H - 108), "The Geometry of Possibility.", font=mod.pick_font("italic", 28), fill=NAVY)
        d.text((W - 280, H - 104), "yantraqai.com", font=mod.pick_font("bold", 26), fill=ORANGE)
        img.convert("RGB").save(os.path.join(tmp, f"f_{fi:04d}.png"), "PNG")

    subprocess.run([
        "ffmpeg", "-y", "-framerate", str(FPS), "-i", os.path.join(tmp, "f_%04d.png"),
        "-i", audio_m4a, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "22",
        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out_mp4
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for fn in os.listdir(tmp):
        os.remove(os.path.join(tmp, fn))
    os.rmdir(tmp)
    print(f"[REEL OK] {os.path.basename(out_mp4)} ({os.path.getsize(out_mp4)//1024} KB, {total:.2f}s)")


def main():
    mod = load_engine()
    mod.THEMES["guj_final"] = {
        "top": (255, 250, 241),
        "mid": (253, 237, 218),
        "low": (205, 224, 248),
        "wave": (152, 182, 224, 140),
        "accent": ACC,
    }

    sp = {
        "id": "pack_guj_genz_final",
        "theme": "guj_final",
        "voice": "Puck",
        "lang_label": "Gujarati (Final Poster Reel)",
        "lang_note": (
            "CRITICAL GUJARATI LANGUAGE & PRONUNCIATION GUIDE:\n"
            "- Speak 100% pure, authentic, everyday Gujarati (natural Ahmedabad/Surat friendly tone, NOT Hindi-accented Gujarati and NOT stiff newsreader Gujarati!).\n"
            "- Pronounce every Gujarati vowel and retroflex consonant clearly: "
            "'જો બકા' as crisp 'Jo Baka!' (warm affectionate smile), "
            "'પોકેટ મનીનું ટેન્શન લેવાનું જ નહીં' smoothly with emphasis on 'લેવાનું જ નહીં!', "
            "'ચા પર ચર્ચા' clearly as 'Chaa par charchaa' (NOT 'chai'), "
            "'એક વાર ગ્રુપમાં જોડાઈ જાઓ' naturally as 'Ek vaar group maa jodaai jaao', "
            "'નવા પેઈડ ગિગ્સ પણ મળતા રહેશે' clearly with proper Gujarati 'ળ' (retroflex L) in 'મળતા' and crisp 'શ' in 'રહેશે', "
            "'શાંત રૂમમાં' with clear Gujarati 'શ'.\n"
            "- Keep natural breathing pauses at commas, periods, and exclamation marks. ZERO robotic cadence."
        ),
        "mood": (
            "warm, upbeat, smiling young Gujarati creator (around 22-24) chatting naturally with friends over evening cutting chai. "
            "Relaxed, trustworthy, energetic, clear diction, genuine warmth, zero salesy shouting."
        ),
        # 100% pure Gujarati Unicode, consistent friendly-casual 'tame' register, ZERO 'bhai', ZERO 'Comment'!
        "script": (
            "જો બકા! પોકેટ મનીનું ટેન્શન લેવાનું જ નહીં! "
            "ઇંગ્લિશની મગજમારી નહીં, ફક્ત ગુજરાતીમાં જ વાત કરો. "
            "YantraQ AI લઈને આવ્યું છે પ્રોજેક્ટ ધ્વનિ વી ટૂ, એકદમ સિમ્પલ સીન! "
            "હોસ્ટેલ રૂમ હોય કે ઘર, ફ્રી ટાઈમમાં શાંત રૂમમાં, તમારા ફોનથી ક્રિકેટ, ચા પર ચર્ચા, મીમ્સ કે ડેઈલી લાઈફ જેવા કોઈ પણ ટોપિક પર વાત કરો! "
            "સ્ટુડન્ટ્સ, ફ્રીલાન્સર્સ અને યંગસ્ટર્સ, બધા માટે સુપર મોકો છે. "
            "સોલિડ પેમેન્ટ રેટ છે, ઝીરો રજીસ્ટ્રેશન ફી, અને કોઈ એક્સપિરિયન્સની પણ જરૂર નથી. "
            "એક વાર ગ્રુપમાં જોડાઈ જાઓ, નવા પેઈડ ગિગ્સ પણ મળતા રહેશે! "
            "ફક્ત નવા કોન્ટ્રિબ્યુટર્સ માટે જ! "
            "નીચે આપેલું ગૂગલ ફોર્મ બે મિનિટમાં ભરો, અને તમારો વોઈસ સેમ્પલ અપલોડ કરો. "
            "ફ્રેન્ડ્સ સાથે શેર કરવાનું ભૂલશો નહીં!"
        ),
        "title": "GUJARATI FINAL: Jo Bakka! Pocket Money Ni Tension Levani J Nahi!",
        "who_items": [
            ("Students & Youth (18+)", ORANGE),
            ("Freelancers & Creators", ACC),
            ("Quiet Room + Phone", ORANGE),
            ("No English Tension!", ACC),
        ],
        "offer_items": [
            ("Solid Pay Rate!", ORANGE),
            ("Zero Registration Fee", ACC),
            ("Group Ma Jodai Jao!", ORANGE),
            ("New Contributors Only!", ACC),
        ],
        "beats": [(0.20, "hook"), (0.37, "intro"), (0.58, "who"), (0.80, "offer"), (1.0, "cta")],
        "caption": (
            "Jo Bakka! Pocket money ni tension levani j nahi!\n\n"
            "English ni magajmari nahi, hostel hoy ke ghar, fakt tamari potani Gujarati ma cricket, cha par charcha ke daily life par vaat kari ne kamao!\n\n"
            "Project Dhwani V2 | YantraQ AI:\n"
            "• Quiet room + tamaro phone (zero experience jaroori!)\n"
            "• Zero registration fee | Solid pay rate (badhi vigat form ma che)\n"
            "• New contributors only (18+ | previous Dhwani V1 paid contributors not eligible)\n"
            "• Ek vaar group ma jodai jao, nava paid gigs pan malta raheshe!\n\n"
            f"2 min ma Google Form bharo:\n{mod.APPLY_URL}\n\n"
            "Friends sathe share karo, badha sathe apply karo!\n\n"
            "The Geometry of Possibility.\n\n"
            "#ProjectDhwani #Gujarati #WorkFromHomeGujarat #Ahmedabad #YantraQAI"
        ),
        "suggested_song": "Original Gujarati Voiceover + Soft Ambient Bed (Optional Gujarati acoustic 8-10%)",
    }

    assert_pure_gujarati_script(sp["script"])
    mod.assert_pack_clean(sp)

    v_wav = os.path.join(MEDIA, f"_{sp['id']}.wav")
    a_m4a = os.path.join(MEDIA, f"_{sp['id']}.m4a")
    out_mp4 = os.path.join(MEDIA, f"{sp['id']}.mp4")

    print("\n=== RENDERING FINAL GUJARATI REEL (pack_guj_genz_final) ===")
    dur, _ = mod.synth_voice(sp["script"], sp["voice"], sp["lang_note"], sp["mood"], v_wav, sp["theme"])
    total = mod.build_mixed_audio(v_wav, dur, a_m4a)
    render_custom_reel(mod, sp, v_wav, a_m4a, total, out_mp4)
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
        "source": "Official YantraQ AI Gujarati Campaign",
        "cta_url": mod.APPLY_URL,
        "suggested_song": sp["suggested_song"],
        "caption": sp["caption"],
        "media": "media/post_gujarati_genz_boys.png",
        "reel_media": f"media/{sp['id']}.mp4",
    }

    with open(DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)
    old = [p for p in data.get("posts", []) if p["id"] not in (sp["id"], "pack_guj_genz_v1")]
    data["posts"] = [entry] + old
    data["updated_at"] = datetime.now(IST).isoformat(timespec="seconds")
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

    print(f"DONE! {sp['id']}.mp4 ({total:.2f}s) saved & data.json updated!")


if __name__ == "__main__":
    main()
