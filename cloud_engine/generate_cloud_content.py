"""100% Zero-PC Cloud Content Engine for YantraQ AI (@yantraq.ai).
Runs on GitHub Actions Ubuntu runners:
  - Daily 10:00 AM IST: 2 fresh drafts (AI/Tech + Dhwani V2 priority language)
  - Every 4 hours IST: AI Research Radar refresh
  - On GitHub Issue opened by rajeev205thakur: custom Post / Meme / Voiced Reel / Edit

Voice Priority:
  1. Google Gemini 2.5 Flash Preview TTS (GEMINI_API_KEY -> voice: Sulafat / Zephyr / Kore)
  2. Automatic Fallback: edge-tts en-IN-NeerjaExpressiveNeural (studio Indian English)
"""
import argparse
import asyncio
import base64
import json
import math
import os
import re
import subprocess
import sys
import urllib.request
from datetime import datetime, timezone, timedelta
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(ROOT, "data.json")
ASSETS = os.path.join(ROOT, "assets")
MEDIA = os.path.join(ROOT, "media")
os.makedirs(MEDIA, exist_ok=True)

IST = timezone(timedelta(hours=5, minutes=30))
GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GEMINI_VOICE = os.environ.get("YANTRAQ_GEMINI_VOICE", "Sulafat")
EDGE_VOICE = "en-IN-NeerjaExpressiveNeural"

# Official Palette (bright airy LinkedIn-cover match)
ICE = (245, 248, 253)
SKY_MID = (224, 234, 247)
SKY_LOW = (196, 213, 235)
WAVE_BLUE = (139, 165, 199)
NAVY = (3, 27, 68)
ROYAL = (21, 70, 138)
ORANGE = (249, 121, 2)
ORANGE_SOFT = (255, 239, 224)
WHITE = (255, 255, 255)
SLATE = (70, 92, 124)
LINE_BLUE = (206, 220, 238)

APPLY_URL = "https://docs.google.com/forms/d/e/1FAIpQLSdIkQbZfQaARcAkXzswgrTYOD4grGOp3AL5zRblXzD8YNvqQw/viewform?usp=sharing"
LANGS = ["Marathi", "Tamil", "Telugu", "Kannada", "Bengali", "Malayalam", "Punjabi", "Gujarati"]


def find_font(kind="bold", size=32):
    candidates = {
        "bold": [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf",
            r"C:\Windows\Fonts\segoeuib.ttf",
        ],
        "reg": [
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
            r"C:\Windows\Fonts\segoeui.ttf",
        ],
        "italic": [
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
            "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf",
            r"C:\Windows\Fonts\georgiai.ttf",
        ],
    }
    for p in candidates.get(kind, candidates["reg"]):
        if os.path.isfile(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def clean_text(s):
    return (s or "").replace("\u2014", ", ").replace("\u2013", " to ").replace("Ma'am", "").strip()


def gemini_json(prompt):
    if not GEMINI_KEY:
        return None
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0.7},
    }
    for model in ("gemini-3.8-flash", "gemini-3.5-flash-lite", "gemini-2.5-flash"):
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={GEMINI_KEY}"
        req = urllib.request.Request(
            url, data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json"}, method="POST"
        )
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                d = json.loads(resp.read().decode("utf-8"))
            txt = d["candidates"][0]["content"]["parts"][0]["text"]
            print(f"[GEMINI] Text OK via {model}")
            return json.loads(txt)
        except Exception as e:
            print(f"[WARN] Gemini text ({model}) failed: {e}")
    return None


def gemini_tts_to_wav(text, out_wav, mood="warm, upbeat, and natural like chatting with a friend"):
    """Primary signature voice: Google Gemini 2.5 Flash Preview TTS with full Director's Acting Prompt."""
    if not GEMINI_KEY:
        return False
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent?key={GEMINI_KEY}"
    director_prompt = (
        "### AUDIO PROFILE: YantraQ AI Host\n"
        "A friendly, sharp, relatable 25-year-old Indian tech creator sharing a genuine opportunity on Instagram Reels.\n\n"
        "### DIRECTOR'S NOTES:\n"
        f"- Mood & energy: {mood}.\n"
        "- Sound 100% human, relaxed, and conversational, like leaving a crisp voice note for a smart friend.\n"
        "- NEVER sound like a corporate ad, newsreader, or robotic AI narrator.\n"
        "- Use natural Indian English pronunciation, soft breath pauses on commas and ellipses (...), gentle smile in the voice, and subtle pitch lift on hooks.\n"
        "- Keep pacing unhurried, clear, and easy to understand even with light background music.\n\n"
        "### TRANSCRIPT:\n"
        f"{text}"
    )
    body = {
        "contents": [{"parts": [{"text": director_prompt}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {
                "voiceConfig": {
                    "prebuiltVoiceConfig": {"voiceName": GEMINI_VOICE}
                }
            },
        },
    }
    req = urllib.request.Request(
        url, data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"}, method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            d = json.loads(resp.read().decode("utf-8"))
        part = d["candidates"][0]["content"]["parts"][0]["inlineData"]
        pcm = base64.b64decode(part["data"])
        tmp_pcm = out_wav + ".pcm"
        with open(tmp_pcm, "wb") as f:
            f.write(pcm)
        # Warm human vocal EQ mastering chain
        af_chain = "highpass=f=85,equalizer=f=210:width_type=q:w=1.2:g=1.8,equalizer=f=3600:width_type=q:w=1.4:g=2.0,acompressor=threshold=-18dB:ratio=2.4:attack=12:release=140"
        subprocess.run([
            "ffmpeg", "-y", "-f", "s16le", "-ar", "24000", "-ac", "1",
            "-i", tmp_pcm, "-af", af_chain, "-ar", "48000", "-ac", "2", out_wav
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.remove(tmp_pcm)
        print(f"[TTS] Google Gemini ({GEMINI_VOICE}) humanized OK")
        return True
    except Exception as e:
        print(f"[WARN] Gemini TTS fallback to edge-tts: {e}")
        return False


def synthesize_voice(text, out_wav):
    if gemini_tts_to_wav(text, out_wav):
        return f"Google Gemini TTS ({GEMINI_VOICE})"
    import edge_tts
    tmp_mp3 = out_wav + ".mp3"
    async def _run():
        await edge_tts.Communicate(text, EDGE_VOICE, rate="+6%").save(tmp_mp3)
    asyncio.run(_run())
    subprocess.run([
        "ffmpeg", "-y", "-i", tmp_mp3, "-ar", "48000", "-ac", "2", out_wav
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.remove(tmp_mp3)
    print(f"[TTS] Fallback edge-tts ({EDGE_VOICE}) OK")
    return f"edge-tts ({EDGE_VOICE})"


def draw_light_bg(w, h, phase=0.0):
    img = Image.new("RGBA", (w, h), ICE + (255,))
    d = ImageDraw.Draw(img)
    for y in range(0, h, 8):
        t = y / max(1, h)
        r = int(WHITE[0] + (SKY_LOW[0] - WHITE[0]) * t)
        g = int(WHITE[1] + (SKY_LOW[1] - WHITE[1]) * t)
        b = int(WHITE[2] + (SKY_LOW[2] - WHITE[2]) * t)
        d.rectangle([0, y, w, y + 8], fill=(r, g, b, 255))
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    cx, cy = int(w * 0.54), int(h * 0.36)
    od.ellipse([cx - int(w * 0.5), cy - int(w * 0.5), cx + int(w * 0.5), cy + int(w * 0.5)], outline=WHITE + (200,), width=3)
    od.ellipse([cx - int(w * 0.66), cy - int(w * 0.66), cx + int(w * 0.66), cy + int(w * 0.66)], outline=WAVE_BLUE + (70,), width=2)
    pts = [(0, h)]
    by = int(h * 0.85)
    for x in range(0, w + 24, 24):
        pts.append((x, by + int(math.sin(x / 210.0 + phase) * 24)))
    pts.append((w, h))
    od.polygon(pts, fill=(176, 198, 228, 130))
    od.line(pts[1:-1], fill=ORANGE + (165,), width=3)
    return Image.alpha_composite(img, ov)


def draw_wrapped(d, text, font, fill, x, y, max_w, gap=10, align="left"):
    words, lines, cur = (text or "").split(), [], ""
    for wd in words:
        cand = (cur + " " + wd).strip()
        if d.textlength(cand, font=font) <= max_w or not cur:
            cur = cand
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    yy = y
    for ln in lines:
        bb = d.textbbox((0, 0), ln, font=font)
        lw, lh = bb[2] - bb[0], bb[3] - bb[1]
        lx = x if align == "left" else x + (max_w - lw) // 2
        d.text((lx, yy), ln, font=font, fill=fill)
        yy += lh + gap
    return yy


def render_post_png(out_path, badge, headline, body, cta="FOLLOW @yantraq.ai"):
    W, H = 1080, 1350
    img = draw_light_bg(W, H, phase=0.4)
    d = ImageDraw.Draw(img)
    logo = Image.open(os.path.join(ASSETS, "yq_mark_transparent.png")).convert("RGBA")
    lh = 54
    lw = int(logo.size[0] * (lh / logo.size[1]))
    img.paste(logo.resize((lw, lh), Image.Resampling.LANCZOS), (64, 52), logo.resize((lw, lh), Image.Resampling.LANCZOS))
    d.line([(64 + lw + 16, 56), (64 + lw + 16, 102)], fill=ORANGE, width=3)
    d.text((64 + lw + 32, 54), "YANTRAQ AI", font=find_font("bold", 27), fill=NAVY)
    d.text((64 + lw + 32, 88), "@yantraq.ai", font=find_font("reg", 18), fill=ROYAL)

    bf = find_font("bold", 20)
    bw = int(d.textlength(badge, font=bf)) + 44
    d.rounded_rectangle([64, 168, 64 + bw, 218], radius=25, fill=ORANGE)
    d.text((86, 180), badge, font=bf, fill=WHITE)

    y = draw_wrapped(d, headline, find_font("bold", 62), NAVY, 64, 256, W - 128, gap=14)
    d.rounded_rectangle([64, y + 18, 220, y + 26], radius=4, fill=ORANGE)
    d.rounded_rectangle([64, y + 58, W - 64, min(H - 190, y + 470)], radius=28, fill=WHITE, outline=LINE_BLUE, width=2)
    draw_wrapped(d, body, find_font("reg", 30), SLATE, 104, y + 100, W - 208, gap=14)

    d.line([(64, H - 134), (W - 64, H - 134)], fill=(182, 200, 224), width=2)
    p1 = "The Geometry of "
    d.text((64, H - 108), p1, font=find_font("italic", 28), fill=NAVY)
    d.text((64 + int(d.textlength(p1, font=find_font("italic", 28))), H - 108), "Possibility.", font=find_font("italic", 28), fill=ORANGE)
    cf = find_font("bold", 19)
    cw = int(d.textlength(cta, font=cf)) + 42
    d.rounded_rectangle([W - 64 - cw, H - 106, W - 64, H - 58], radius=24, fill=NAVY)
    d.text((W - 64 - cw + 21, H - 94), cta, font=cf, fill=WHITE)
    img.convert("RGB").save(out_path, "PNG", optimize=True)


def render_voiced_reel(out_mp4, badge, headline, voice_script, cta="APPLY | LINK IN BIO", display_body=""):
    tmp = out_mp4 + ".tmp"
    os.makedirs(tmp, exist_ok=True)
    voice_wav = os.path.join(tmp, "voice.wav")
    engine = synthesize_voice(voice_script, voice_wav)
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", voice_wav], capture_output=True, text=True, check=True)
    dur = float(json.loads(r.stdout)["format"]["duration"]) + 0.8

    # Soft ambient bed
    bg_wav = os.path.join(tmp, "bg.wav")
    expr = "0.016*sin(2*PI*130.81*t)+0.011*sin(2*PI*196*t)+0.008*sin(2*PI*246.94*t)"
    subprocess.run([
        "ffmpeg", "-y", "-f", "lavfi", "-i", f"aevalsrc='{expr}:s=48000:c=stereo'",
        "-t", f"{dur:.2f}", "-af", f"afade=t=in:st=0:d=1,afade=t=out:st={max(0,dur-1.5):.2f}:d=1.5,lowpass=f=900", bg_wav
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    audio_m4a = os.path.join(tmp, "mix.m4a")
    subprocess.run([
        "ffmpeg", "-y", "-i", voice_wav, "-i", bg_wav,
        "-filter_complex", "[0:a][1:a]amix=inputs=2:duration=first,loudnorm=I=-15:TP=-1.5:LRA=9[out]",
        "-map", "[out]", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", audio_m4a
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Render clean vertical Reel frames (12 fps for fast cloud rendering, silky smooth waveform!)
    W, H, FPS = 1080, 1920, 15
    logo = Image.open(os.path.join(ASSETS, "yq_mark_transparent.png")).convert("RGBA")
    lh = 56
    lw = int(logo.size[0] * (lh / logo.size[1]))
    logo_sm = logo.resize((lw, lh), Image.Resampling.LANCZOS)

    total = int(math.ceil(dur * FPS))
    for i in range(total):
        t = i / FPS
        img = draw_light_bg(W, H, phase=t * 0.5)
        d = ImageDraw.Draw(img)
        img.paste(logo_sm, (68, 72), logo_sm)
        d.line([(68 + lw + 16, 76), (68 + lw + 16, 124)], fill=ORANGE, width=3)
        d.text((68 + lw + 32, 74), "YANTRAQ AI", font=find_font("bold", 26), fill=NAVY)
        d.text((68 + lw + 32, 108), "@yantraq.ai", font=find_font("reg", 20), fill=ROYAL)

        d.rounded_rectangle([68, 160, W - 68, 168], radius=4, fill=(210, 224, 240))
        pw = int((W - 136) * min(1.0, t / dur))
        if pw > 6:
            d.rounded_rectangle([68, 160, 68 + pw, 168], radius=4, fill=ORANGE)

        pf = find_font("bold", 25)
        bw = int(d.textlength(badge, font=pf)) + 56
        d.rounded_rectangle([(W - bw) // 2, 260, (W + bw) // 2, 322], radius=31, fill=ORANGE)
        d.text(((W - (bw - 56)) // 2, 276), badge, font=pf, fill=WHITE)

        d.rounded_rectangle([84, 420, W - 84, 1340], radius=36, fill=WHITE, outline=LINE_BLUE, width=3)
        if t < dur * 0.72:
            draw_wrapped(d, headline, find_font("bold", 64), NAVY, 128, 520, W - 256, gap=16, align="center")
            shown = (display_body or voice_script).strip()
            draw_wrapped(d, shown, find_font("reg", 31), SLATE, 136, 860, W - 272, gap=12, align="center")
        else:
            lw2 = int(logo.size[0] * (112 / logo.size[1]))
            img.paste(logo.resize((lw2, 112), Image.Resampling.LANCZOS), ((W - lw2) // 2, 540), logo.resize((lw2, 112), Image.Resampling.LANCZOS))
            draw_wrapped(d, "The Geometry of Possibility.", find_font("italic", 44), ORANGE, 120, 710, W - 240, align="center")
            draw_wrapped(d, "HUMAN EXPERTISE  x  DATA  x  AI", find_font("bold", 22), SLATE, 120, 790, W - 240, align="center")
            cf = find_font("bold", 30)
            cw = int(d.textlength(cta, font=cf)) + 72
            d.rounded_rectangle([(W - cw) // 2, 920, (W + cw) // 2, 1002], radius=41, fill=ORANGE)
            d.text(((W - (cw - 72)) // 2, 942), cta, font=cf, fill=WHITE)
            draw_wrapped(d, "Follow @yantraq.ai", find_font("bold", 34), ROYAL, 120, 1070, W - 240, align="center")

        # Live waveform
        bar_w, gap, count = 12, 12, 17
        x0 = W // 2 - (count * (bar_w + gap) - gap) // 2
        for bi in range(count):
            amp = 0.25 + 0.75 * abs(math.sin(t * 7.2 + bi * 0.65))
            bh = int(16 + amp * 54)
            xx = x0 + bi * (bar_w + gap)
            d.rounded_rectangle([xx, H - 250 - bh // 2, xx + bar_w, H - 250 + bh // 2], radius=6, fill=ORANGE if bi % 2 == 0 else ROYAL)

        d.text((68, H - 108), "The Geometry of Possibility.", font=find_font("italic", 28), fill=NAVY)
        d.text((W - 280, H - 104), "yantraqai.com", font=find_font("bold", 26), fill=ORANGE)
        img.convert("RGB").save(os.path.join(tmp, f"f_{i:04d}.png"), "PNG")

    subprocess.run([
        "ffmpeg", "-y", "-framerate", str(FPS), "-i", os.path.join(tmp, "f_%04d.png"),
        "-i", audio_m4a, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "23",
        "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out_mp4
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    for fn in os.listdir(tmp):
        os.remove(os.path.join(tmp, fn))
    os.rmdir(tmp)
    print(f"[REEL] Saved {out_mp4} ({os.path.getsize(out_mp4)//1024} KB) | voice={engine}")
    return engine


def load_data():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(d):
    d["updated_at"] = datetime.now(IST).isoformat(timespec="seconds")
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2, ensure_ascii=False)


def run_research():
    d = load_data()
    existing = [x.get("title", "") for x in d.get("research", [])]
    prompt = (
        "Generate 2 fresh, accurate, genuinely useful AI or Indic AI / open-source tech post ideas for an Indian AI data company Instagram page (@yantraq.ai). "
        f"Avoid repeating these existing titles: {existing[-10:]}. "
        "Return strict JSON: {\"ideas\": [{\"score\": 85-98, \"category\": \"...\", \"title\": \"...\", \"angle\": \"GenZ-friendly English hook\", \"source\": \"Public / Open-Source AI\"}]}. "
        "Do not use em-dashes or en-dashes."
    )
    out = gemini_json(prompt)
    if out and out.get("ideas"):
        ts = datetime.now(IST).strftime("%Y%m%d_%H%M")
        for idx, idea in enumerate(out["ideas"][:2]):
            d.setdefault("research", []).insert(0, {
                "id": f"res_{ts}_{idx}",
                "date": datetime.now(IST).strftime("%Y-%m-%d"),
                "score": int(idea.get("score", 88)),
                "category": clean_text(idea.get("category", "AI & Tech")),
                "title": clean_text(idea.get("title", "AI Update")),
                "angle": clean_text(idea.get("angle", "")),
                "source": clean_text(idea.get("source", "Public AI News")),
                "status": "idea",
            })
        d["research"] = d["research"][:25]
        save_data(d)
        print("[RESEARCH] Added", len(out["ideas"][:2]), "ideas.")


def run_daily():
    d = load_data()
    today = datetime.now(IST).strftime("%Y-%m-%d")
    slug_ts = datetime.now(IST).strftime("%Y%m%d_%H%M")
    # Pick next language not used most recently
    used = [p.get("language") for p in d.get("posts", []) if p.get("pillar") == "Dhwani V2 Hiring"][:6]
    next_lang = next((l for l in LANGS if l not in used), LANGS[0])

    # 1. AI/Tech Post
    ai_spec = gemini_json(
        "Create 1 sharp GenZ-friendly English Instagram post + 25s spoken Reel script about a positive AI, voice AI, or open-source tech insight useful to Indian students & freelancers. "
        "Return strict JSON: {\"title\":\"...\",\"badge\":\"AI & TECH\",\"headline\":\"...\",\"body\":\"...\",\"voice_script\":\"...\",\"caption\":\"...\",\"suggested_song\":\"...\"}. "
        "End caption with 'The Geometry of Possibility.' and 8 hashtags. No em-dashes or en-dashes."
    ) or {
        "title": f"Daily AI Insight ({today}): Why Voice AI Needs Real Humans",
        "badge": "AI & TECH INSIGHT",
        "headline": "Why Real Human Voices Beat Synthetic Audio",
        "body": "AI models learn tone, pauses, emotions, and natural accents from real speakers. Clean human data is the secret behind trustworthy voice AI.",
        "voice_script": "Ever wondered why some A I voices sound robotic while others feel real? The secret is real human speech data. Natural pauses, regional accents, and everyday emotion cannot be faked. That is why human expertise powers better A I. Follow at yantra q dot A I. The Geometry of Possibility.",
        "caption": "Why real human voices still beat synthetic audio.\n\nClean natural speech teaches AI accents, emotion, and real-world clarity.\n\nFollow @yantraq.ai for daily AI updates!\n\nThe Geometry of Possibility.\n#AIUpdates #VoiceAI #IndicAI #TechIndia #YantraQAI",
        "suggested_song": "Minimal Ambient Tech Beat (Instagram Audio)",
    }

    ai_png = f"media/auto_{slug_ts}_ai.png"
    ai_mp4 = f"media/auto_{slug_ts}_ai.mp4"
    render_post_png(os.path.join(ROOT, ai_png), clean_text(ai_spec["badge"]), clean_text(ai_spec["headline"]), clean_text(ai_spec["body"]))
    render_voiced_reel(os.path.join(ROOT, ai_mp4), clean_text(ai_spec["badge"]), clean_text(ai_spec["headline"]), clean_text(ai_spec["voice_script"]), "FOLLOW @yantraq.ai", clean_text(ai_spec["body"]))

    d["posts"].insert(0, {
        "id": f"auto_{slug_ts}_ai",
        "date": today,
        "title": clean_text(ai_spec["title"]),
        "format": "Post PNG + Voiced Reel MP4",
        "pillar": "AI & Tech Insight",
        "language": "English",
        "status": "pending",
        "source": "Gemini Cloud Studio",
        "cta_url": "https://yantraqai.com",
        "suggested_song": clean_text(ai_spec.get("suggested_song", "Upbeat Tech Lo-Fi")),
        "caption": clean_text(ai_spec["caption"]),
        "media": ai_png,
        "reel_media": ai_mp4,
    })

    # 2. Dhwani V2 Regional Hiring (rotating Professional / Meme / Voiced Reel)
    dh_spec = gemini_json(
        f"Create 1 playful, engaging, professional hiring post + 25s spoken Reel script for Project Dhwani V2 targeting native {next_lang} speakers in India. "
        "Include a clean light cultural hook/meme phrase suitable for GenZ (English primary). Facts: Rs. 1,500 for 2 hrs (24 x 5-min clips), Rs. 750/hr, WFH, 18+, no experience, new contributors only (no Dhwani V1 paid CBs). "
        "Return strict JSON: {\"title\":\"...\",\"badge\":\"DHWANI V2 HIRING\",\"headline\":\"...\",\"body\":\"...\",\"voice_script\":\"...\",\"caption\":\"...\",\"suggested_song\":\"...\"}. No em-dashes or en-dashes."
    ) or {
        "title": f"Project Dhwani V2: Calling {next_lang} Native Speakers",
        "badge": f"HIRING | {next_lang.upper()}",
        "headline": f"Get Paid to Speak {next_lang}!",
        "body": f"Work from home with Project Dhwani V2. 24 solo clips of 5 mins each (2 hrs total). Earn Rs. 1,500 (Rs. 750/hr). 18+, no experience, new contributors only.",
        "voice_script": f"Calling native {next_lang} speakers across India. Join Project Dhwani V2 by Yantra Q A I. Record twenty four five minute clips from home and earn fifteen hundred rupees. No experience needed. New contributors only. Apply via our link in bio. The Geometry of Possibility.",
        "caption": f"Your {next_lang} voice can help build AI that understands India.\n\nProject Dhwani V2 | WFH | Rs. 1,500 for 2 hrs (Rs. 750/hr) | 18+ | New contributors only.\n\nApply: {APPLY_URL}\n\nThe Geometry of Possibility.\n#ProjectDhwani #{next_lang} #WorkFromHome #YantraQAI",
        "suggested_song": f"{next_lang} Indie Acoustic / Lo-Fi Beat (Instagram Audio)",
    }

    dh_png = f"media/auto_{slug_ts}_{next_lang.lower()}.png"
    dh_mp4 = f"media/auto_{slug_ts}_{next_lang.lower()}.mp4"
    render_post_png(os.path.join(ROOT, dh_png), clean_text(dh_spec["badge"]), clean_text(dh_spec["headline"]), clean_text(dh_spec["body"]), "APPLY | LINK IN BIO")
    render_voiced_reel(os.path.join(ROOT, dh_mp4), clean_text(dh_spec["badge"]), clean_text(dh_spec["headline"]), clean_text(dh_spec["voice_script"]), "APPLY | LINK IN BIO", clean_text(dh_spec["body"]))

    d["posts"].insert(0, {
        "id": f"auto_{slug_ts}_{next_lang.lower()}",
        "date": today,
        "title": clean_text(dh_spec["title"]),
        "format": "Post PNG + Voiced Reel MP4",
        "pillar": "Dhwani V2 Hiring",
        "language": next_lang,
        "status": "pending",
        "source": "Official YantraQ AI Opening",
        "cta_url": APPLY_URL,
        "suggested_song": clean_text(dh_spec.get("suggested_song", "Upbeat Corporate Lo-Fi")),
        "caption": clean_text(dh_spec["caption"]),
        "media": dh_png,
        "reel_media": dh_mp4,
    })

    save_data(d)
    print(f"[DAILY] Generated 2 voiced drafts (AI + {next_lang}).")


def run_issue(title, body):
    d = load_data()
    today = datetime.now(IST).strftime("%Y-%m-%d")
    slug_ts = datetime.now(IST).strftime("%Y%m%d_%H%M%S")
    spec = gemini_json(
        "You are the social media designer for YantraQ AI Private Limited (@yantraq.ai). "
        "Official tagline: 'The Geometry of Possibility.' Light airy Orange/Blue/White theme, GenZ-friendly English primary (light Hinglish only if requested). "
        f"Execute this user request:\nTITLE: {title}\nBODY:\n{body}\n\n"
        "Return strict JSON: {\"title\":\"...\",\"badge\":\"YANTRAQ AI\",\"pillar\":\"Custom Request\",\"language\":\"...\",\"headline\":\"...\",\"body\":\"...\",\"voice_script\":\"...\",\"caption\":\"...\",\"suggested_song\":\"...\",\"cta\":\"APPLY | LINK IN BIO\"}. "
        "No em-dashes or en-dashes."
    ) or {
        "title": clean_text(title),
        "badge": "CUSTOM REQUEST",
        "pillar": "Custom Request",
        "language": "English",
        "headline": clean_text(title)[:60],
        "body": clean_text(body)[:260],
        "voice_script": clean_text(body)[:320] + " Yantra Q A I. The Geometry of Possibility.",
        "caption": f"{clean_text(title)}\n\n{clean_text(body)}\n\nThe Geometry of Possibility.\n#YantraQAI #IndicAI",
        "suggested_song": "Upbeat Modern Instrumental (Instagram Audio)",
        "cta": "FOLLOW @yantraq.ai",
    }
    png_rel = f"media/req_{slug_ts}.png"
    mp4_rel = f"media/req_{slug_ts}.mp4"
    render_post_png(os.path.join(ROOT, png_rel), clean_text(spec["badge"]), clean_text(spec["headline"]), clean_text(spec["body"]), clean_text(spec.get("cta", "FOLLOW @yantraq.ai")))
    render_voiced_reel(os.path.join(ROOT, mp4_rel), clean_text(spec["badge"]), clean_text(spec["headline"]), clean_text(spec["voice_script"]), clean_text(spec.get("cta", "FOLLOW @yantraq.ai")), clean_text(spec["body"]))
    d["posts"].insert(0, {
        "id": f"req_{slug_ts}",
        "date": today,
        "title": clean_text(spec["title"]),
        "format": "Custom Post PNG + Voiced Reel MP4",
        "pillar": clean_text(spec.get("pillar", "Custom Request")),
        "language": clean_text(spec.get("language", "English")),
        "status": "pending",
        "source": "Ask Antigravity Cloud Queue",
        "cta_url": APPLY_URL if "dhwani" in (title + body).lower() else "https://yantraqai.com",
        "suggested_song": clean_text(spec.get("suggested_song", "Upbeat Instrumental")),
        "caption": clean_text(spec["caption"]),
        "media": png_rel,
        "reel_media": mp4_rel,
    })
    save_data(d)
    print(f"[ISSUE] Created custom post + voiced Reel: {spec['title']}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["daily", "research", "issue"], required=True)
    ap.add_argument("--title", default="")
    ap.add_argument("--body", default="")
    args = ap.parse_args()
    if args.mode == "research":
        run_research()
    elif args.mode == "daily":
        run_daily()
    elif args.mode == "issue":
        run_issue(args.title, args.body)
