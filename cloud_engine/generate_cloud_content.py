"""YantraQ AI V2 Viral Cloud Content Engine (Zero-PC, Research-Backed 2026 Playbook).
Runs on GitHub Actions Ubuntu runners:
  - Daily 10:00 AM IST: 2 fresh drafts (AI/Tech + Dhwani V2 rotating Professional/Meme/Reel)
  - Every 4 hours IST: AI Research Radar refresh
  - On GitHub Issue opened by rajeev205thakur: custom Post / Meme / Viral Voiced Reel / Edit

V2 Viral Reel Rules (from viral_reels_playbook.md):
  - ZERO transcript walls on screen! Strictly 3-6 punchy words per visual beat.
  - Fast 5-beat storyboard (Hook -> Stat/Curiosity -> 3 Micro Cards -> Trust Signal -> CTA).
  - Separate scroll-stopping Cover Thumbnail (1080x1920, title locked inside central 4:5 grid safe zone).
  - Max 5 focused hashtags (2026 Instagram SEO rule; no #reels/#viral spam).
  - Humanized voice: Google Gemini 2.5 Flash Preview TTS (Sulafat + Director's Acting Prompt)
    with warm vocal EQ mastering & soft ambient music bed ducked under -14 LUFS voice.
  - Automatic fallback: edge-tts en-IN-NeerjaExpressiveNeural.
"""
import argparse
import asyncio
import base64
import json
import math
import os
import subprocess
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone, timedelta
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_PATH = os.path.join(ROOT, "data.json")
ASSETS = os.path.join(ROOT, "assets")
MEDIA = os.path.join(ROOT, "media")
os.makedirs(MEDIA, exist_ok=True)

IST = timezone(timedelta(hours=5, minutes=30))
GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GEMINI_VOICE_POOL = ["Orus", "Sulafat", "Leda", "Aoede", "Charon", "Puck"]
GEMINI_VOICE = os.environ.get("YANTRAQ_GEMINI_VOICE", "Orus")
EDGE_VOICE = "en-IN-PrabhatNeural"

# Bright airy Orange / Blue / White palette (official LinkedIn cover match)
ICE = (245, 248, 253)
SKY_MID = (224, 234, 247)
SKY_LOW = (196, 213, 235)
WAVE_BLUE = (139, 165, 199)
NAVY = (3, 27, 68)
ROYAL = (21, 70, 138)
ORANGE = (249, 121, 2)
ORANGE_SOFT = (255, 239, 224)
BLUE_SOFT = (229, 239, 252)
WHITE = (255, 255, 255)
SLATE = (70, 92, 124)
LINE_BLUE = (206, 220, 238)
GOLD = (232, 184, 109)

APPLY_URL = "https://docs.google.com/forms/d/e/1FAIpQLSdIkQbZfQaARcAkXzswgrTYOD4grGOp3AL5zRblXzD8YNvqQw/viewform?usp=sharing"
LANGS = ["Marathi", "Tamil", "Telugu", "Kannada", "Bengali", "Malayalam", "Punjabi", "Gujarati"]
REGIONAL_HOOKS = {
    "Gujarati": ("JO BAKA!!", "Get Paid for\nGujarati Voice!"),
    "Marathi": ("ARRE BHAU!", "Build AI in\nMarathi!"),
    "Tamil": ("MASS VIBE!", "Your Tamil Voice\nBuilds AI!"),
    "Telugu": ("REAL TALK!", "Speak Telugu.\nGet Paid!"),
    "Kannada": ("SKIP TRAFFIC!", "WFH Kannada\nAI Gig!"),
    "Bengali": ("ADDA TIME!", "Turn Bengali Chats\nInto Cash!"),
    "Malayalam": ("POLI SCENE!", "Malayalam Voice\nAI Gig!"),
    "Punjabi": ("OYE SUNO!", "Punjabi Vibe\nMeets AI!"),
}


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
        "generationConfig": {"responseMimeType": "application/json", "temperature": 0.8},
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
            print(f"[GEMINI] JSON OK via {model}")
            return json.loads(txt)
        except Exception as e:
            print(f"[WARN] Gemini ({model}) failed: {e}")
    return None


def gemini_tts_to_wav(text, out_wav, mood="warm, witty, smiling, relatable Indian creator", voice_override=None):
    if not GEMINI_KEY:
        return False
    chosen_voice = voice_override or GEMINI_VOICE
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent?key={GEMINI_KEY}"
    director_prompt = (
        "### AUDIO PROFILE: YantraQ AI Creator\n"
        "A relatable, sharp Indian creator chatting naturally on a voice note for Instagram Reels.\n\n"
        "CRITICAL PRONUNCIATION FOR 'YantraQ AI':\n"
        "- Pronounce 'YantraQ AI' smoothly and proudly as 'YUN-truh-Q A-I' (first word rhymes with Sanskrit 'Yantra', crisp 'Q', clear 'A I').\n\n"
        "### DIRECTOR'S NOTES:\n"
        f"- Vibe: {mood}.\n"
        "- Sound 100% real and human, like telling a smart friend about something exciting over chai.\n"
        "- NEVER sound robotic, salesy, corporate, or like a newsreader.\n"
        "- Use soft natural pauses at commas and ellipses (...), subtle smile in tone, and natural rhythm.\n\n"
        "### TRANSCRIPT:\n"
        f"{text}"
    )
    body = {
        "contents": [{"parts": [{"text": director_prompt}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": chosen_voice}}},
        },
    }
    req = urllib.request.Request(
        url, data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"}, method="POST"
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            d = json.loads(resp.read().decode("utf-8"))
        pcm = base64.b64decode(d["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
        tmp_pcm = out_wav + ".pcm"
        with open(tmp_pcm, "wb") as f:
            f.write(pcm)
        af = "highpass=f=85,equalizer=f=210:width_type=q:w=1.2:g=1.8,equalizer=f=3600:width_type=q:w=1.4:g=2.0,acompressor=threshold=-18dB:ratio=2.4:attack=12:release=140"
        subprocess.run([
            "ffmpeg", "-y", "-f", "s16le", "-ar", "24000", "-ac", "1",
            "-i", tmp_pcm, "-af", af, "-ar", "48000", "-ac", "2", out_wav
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        os.remove(tmp_pcm)
        print(f"[TTS] Google Gemini ({chosen_voice}) humanized OK")
        return True
    except Exception as e:
        print(f"[WARN] Gemini TTS fallback: {e}")
        return False


def synthesize_voice(text, out_wav, voice_override=None):
    chosen = voice_override or GEMINI_VOICE_POOL[datetime.now(IST).timetuple().tm_yday % len(GEMINI_VOICE_POOL)]
    if gemini_tts_to_wav(text, out_wav, voice_override=chosen):
        return f"Google Gemini TTS ({chosen})"
    import edge_tts
    tmp_mp3 = out_wav + ".mp3"
    async def _run():
        await edge_tts.Communicate(text, EDGE_VOICE, rate="-2%", pitch="+1Hz").save(tmp_mp3)
    asyncio.run(_run())
    af = "highpass=f=85,equalizer=f=210:width_type=q:w=1.2:g=1.8,equalizer=f=3600:width_type=q:w=1.4:g=2.0,acompressor=threshold=-18dB:ratio=2.4:attack=12:release=140"
    subprocess.run(["ffmpeg", "-y", "-i", tmp_mp3, "-af", af, "-ar", "48000", "-ac", "2", out_wav],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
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
    gx, gy = int(w * 0.85), int(h * 0.22)
    for rad in range(int(w * 0.45), 40, -35):
        od.ellipse([gx - rad, gy - rad, gx + rad, gy + rad], fill=ORANGE + (10,))
    cx, cy = int(w * 0.54), int(h * 0.36)
    od.ellipse([cx - int(w * 0.5), cy - int(w * 0.5), cx + int(w * 0.5), cy + int(w * 0.5)], outline=WHITE + (210,), width=3)
    od.ellipse([cx - int(w * 0.66), cy - int(w * 0.66), cx + int(w * 0.66), cy + int(w * 0.66)], outline=WAVE_BLUE + (70,), width=2)
    pts = [(0, h)]
    by = int(h * 0.86)
    for x in range(0, w + 24, 24):
        pts.append((x, by + int(math.sin(x / 210.0 + phase) * 26)))
    pts.append((w, h))
    od.polygon(pts, fill=(176, 198, 228, 130))
    od.line(pts[1:-1], fill=ORANGE + (165,), width=3)
    return Image.alpha_composite(img, ov)


def draw_wrapped(d, text, font, fill, x, y, max_w, gap=12, align="center"):
    paragraphs = (text or "").split("\n")
    lines = []
    for para in paragraphs:
        words, cur = para.split(), ""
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


def paste_logo(img, x, y, target_h=54):
    logo = Image.open(os.path.join(ASSETS, "yq_mark_transparent.png")).convert("RGBA")
    nw = int(logo.size[0] * (target_h / logo.size[1]))
    sm = logo.resize((nw, target_h), Image.Resampling.LANCZOS)
    img.paste(sm, (x, y), sm)
    return nw


def render_viral_cover_and_post(out_path, badge, hook_big, sub_short, stat_big, cta="LINK IN BIO", size=(1080, 1350)):
    """Bold scroll-stopping grid-safe cover OR feed post. ZERO walls of text!"""
    W, H = size
    img = draw_light_bg(W, H, phase=0.45)
    d = ImageDraw.Draw(img)

    # Top logo lockup (inside safe zone for both 4:5 and 9:16!)
    top_y = 64 if H == 1350 else 280
    lw = paste_logo(img, 74, top_y, target_h=52)
    d.line([(74 + lw + 16, top_y + 4), (74 + lw + 16, top_y + 48)], fill=ORANGE, width=3)
    d.text((74 + lw + 30, top_y + 2), "YANTRAQ AI", font=find_font("bold", 26), fill=NAVY)
    d.text((74 + lw + 30, top_y + 34), "@yantraq.ai", font=find_font("reg", 18), fill=ROYAL)

    cy_center = H // 2 - 40
    # Punchy eyebrow pill
    bf = find_font("bold", 26)
    bw = int(d.textlength(badge, font=bf)) + 58
    d.rounded_rectangle([(W - bw) // 2, cy_center - 300, (W + bw) // 2, cy_center - 236], radius=32, fill=ORANGE)
    d.text(((W - (bw - 58)) // 2, cy_center - 282), badge, font=bf, fill=WHITE)

    # HUGE 3-6 word hook headline (instant scroll-stop!)
    y = draw_wrapped(d, hook_big, find_font("bold", 84), NAVY, 74, cy_center - 190, W - 148, gap=18, align="center")

    # Giant stat hero pill
    d.rounded_rectangle([120, y + 32, W - 120, y + 190], radius=34, fill=NAVY)
    draw_wrapped(d, stat_big, find_font("bold", 68), WHITE, 140, y + 66, W - 280, gap=8, align="center")

    # Crisp 1-line sub (max ~7 words)
    draw_wrapped(d, sub_short, find_font("bold", 34), ROYAL, 96, y + 230, W - 192, gap=10, align="center")

    # CTA chip + tagline anchored inside grid-safe zone
    cf = find_font("bold", 26)
    cw = int(d.textlength(cta, font=cf)) + 64
    cta_y = y + 330
    d.rounded_rectangle([(W - cw) // 2, cta_y, (W + cw) // 2, cta_y + 68], radius=34, fill=ORANGE)
    d.text(((W - (cw - 64)) // 2, cta_y + 19), cta, font=cf, fill=WHITE)

    ft_y = H - 120 if H == 1350 else H - 300
    d.text((74, ft_y), "The Geometry of ", font=find_font("italic", 28), fill=NAVY)
    p1w = int(d.textlength("The Geometry of ", font=find_font("italic", 28)))
    d.text((74 + p1w, ft_y), "Possibility.", font=find_font("italic", 28), fill=ORANGE)
    img.convert("RGB").save(out_path, "PNG", optimize=True)


def render_viral_5beat_reel(out_mp4, out_cover, spec):
    """5-Beat fast-cut viral Reel: ZERO transcript walls! Max 3-6 words per visual beat!"""
    tmp = out_mp4 + ".tmp"
    os.makedirs(tmp, exist_ok=True)
    voice_wav = os.path.join(tmp, "voice.wav")
    engine = synthesize_voice(spec["voice_script"], voice_wav)
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", voice_wav],
                       capture_output=True, text=True, check=True)
    dur = float(json.loads(r.stdout)["format"]["duration"]) + 0.6

    # Warm copyright-free ambient music bed ducked softly under crisp -14 LUFS voice
    bg_wav = os.path.join(tmp, "bg.wav")
    expr = "0.015*sin(2*PI*130.81*t)+0.010*sin(2*PI*196*t)+0.008*sin(2*PI*246.94*t)"
    subprocess.run([
        "ffmpeg", "-y", "-f", "lavfi", "-i", f"aevalsrc='{expr}:s=48000:c=stereo'",
        "-t", f"{dur:.2f}", "-af", f"afade=t=in:st=0:d=0.9,afade=t=out:st={max(0,dur-1.4):.2f}:d=1.4,lowpass=f=850", bg_wav
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    audio_m4a = os.path.join(tmp, "mix.m4a")
    subprocess.run([
        "ffmpeg", "-y", "-i", voice_wav, "-i", bg_wav,
        "-filter_complex", "[0:a]volume=1.08[v];[1:a]volume=0.50[b];[v][b]amix=inputs=2:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9[out]",
        "-map", "[out]", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", audio_m4a
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Save scroll-stopping separate grid-safe Cover Thumbnail (1080x1920)
    render_viral_cover_and_post(
        out_cover,
        clean_text(spec["badge"]),
        clean_text(spec["hook_big"]),
        clean_text(spec["sub_short"]),
        clean_text(spec["stat_big"]),
        clean_text(spec["cta_label"]),
        size=(1080, 1920),
    )

    # Fast 5-beat pacing percentages (changes every ~2.5-5s!)
    # Beat 0 (0-18%): Hook | Beat 1 (18-38%): Big Stat | Beat 2 (38-62%): 3 Micro Chips | Beat 3 (62-80%): Trust Proof | Beat 4 (80-100%): Brand CTA
    W, H, FPS = 1080, 1920, 15
    total = int(math.ceil(dur * FPS))
    logo = Image.open(os.path.join(ASSETS, "yq_mark_transparent.png")).convert("RGBA")
    lh = 54
    lw = int(logo.size[0] * (lh / logo.size[1]))
    logo_sm = logo.resize((lw, lh), Image.Resampling.LANCZOS)
    lw_lg = int(logo.size[0] * (112 / logo.size[1]))
    logo_lg = logo.resize((lw_lg, 112), Image.Resampling.LANCZOS)

    for i in range(total):
        t = i / FPS
        frac = t / max(0.01, dur)
        img = draw_light_bg(W, H, phase=t * 0.55)
        d = ImageDraw.Draw(img)

        # Clean top bar
        img.paste(logo_sm, (68, 72), logo_sm)
        d.line([(68 + lw + 16, 76), (68 + lw + 16, 122)], fill=ORANGE, width=3)
        d.text((68 + lw + 30, 74), "YANTRAQ AI", font=find_font("bold", 26), fill=NAVY)
        d.text((68 + lw + 30, 108), "@yantraq.ai", font=find_font("reg", 20), fill=ROYAL)

        # Progress bar
        d.rounded_rectangle([68, 158, W - 68, 166], radius=4, fill=(210, 224, 240))
        pw = int((W - 136) * min(1.0, frac))
        if pw > 6:
            d.rounded_rectangle([68, 158, 68 + pw, 166], radius=4, fill=ORANGE)

        if frac < 0.18:
            # BEAT 1: Scroll-stopping HOOK (max 3-6 words!)
            bf = find_font("bold", 28)
            bbw = int(d.textlength(spec["badge"], font=bf)) + 60
            d.rounded_rectangle([(W - bbw) // 2, 540, (W + bbw) // 2, 608], radius=34, fill=ORANGE)
            d.text(((W - (bbw - 60)) // 2, 558), spec["badge"], font=bf, fill=WHITE)
            draw_wrapped(d, spec["hook_big"], find_font("bold", 96), NAVY, 70, 680, W - 140, gap=22)

        elif frac < 0.38:
            # BEAT 2: Giant Stat Punch
            draw_wrapped(d, spec["stat_label"], find_font("bold", 34), ORANGE, 80, 560, W - 160)
            d.rounded_rectangle([88, 640, W - 88, 960], radius=42, fill=NAVY)
            draw_wrapped(d, spec["stat_big"], find_font("bold", 108), WHITE, 110, 725, W - 220)
            draw_wrapped(d, spec["sub_short"], find_font("bold", 40), ROYAL, 90, 1020, W - 180)

        elif frac < 0.62:
            # BEAT 3: 3 Snappy Micro Chips (3-4 words each!)
            draw_wrapped(d, "HERE'S THE DEAL", find_font("bold", 30), ORANGE, 80, 440, W - 160)
            for idx, chip in enumerate(spec["chips"][:3]):
                cy = 560 + idx * 240
                d.rounded_rectangle([92, cy, W - 92, cy + 184], radius=30, fill=WHITE, outline=ORANGE if idx % 2 == 0 else LINE_BLUE, width=3)
                d.rounded_rectangle([92, cy, 116, cy + 184], radius=12, fill=ORANGE if idx % 2 == 0 else ROYAL)
                draw_wrapped(d, chip, find_font("bold", 50), NAVY, 150, cy + 60, W - 280, align="left")

        elif frac < 0.80:
            # BEAT 4: Trust / Zero-Fee Signal Card
            d.rounded_rectangle([88, 520, W - 88, 1160], radius=38, fill=ORANGE_SOFT, outline=ORANGE, width=4)
            draw_wrapped(d, "TRUST CHECK", find_font("bold", 30), ORANGE, 120, 595, W - 240)
            for idx, tr in enumerate(spec["trust"][:3]):
                draw_wrapped(d, f"YES  |  {tr}", find_font("bold", 44), NAVY, 120, 700 + idx * 120, W - 240)

        else:
            # BEAT 5: Clean Brand CTA End Card
            d.rounded_rectangle([92, 500, W - 92, 1340], radius=38, fill=WHITE, outline=LINE_BLUE, width=3)
            img.paste(logo_lg, ((W - lw_lg) // 2, 575), logo_lg)
            draw_wrapped(d, spec["cta_headline"], find_font("bold", 54), NAVY, 120, 735, W - 240)
            cf = find_font("bold", 32)
            cw = int(d.textlength(spec["cta_label"], font=cf)) + 76
            d.rounded_rectangle([(W - cw) // 2, 875, (W + cw) // 2, 960], radius=43, fill=ORANGE)
            d.text(((W - (cw - 76)) // 2, 899), spec["cta_label"], font=cf, fill=WHITE)
            draw_wrapped(d, "The Geometry of Possibility.", find_font("italic", 42), ORANGE, 120, 1040, W - 240)
            draw_wrapped(d, "Follow @yantraq.ai", find_font("bold", 34), ROYAL, 120, 1140, W - 240)

        # Clean oscillating voice waveform
        bar_w, gap, count = 12, 12, 17
        x0 = W // 2 - (count * (bar_w + gap) - gap) // 2
        for bi in range(count):
            amp = 0.25 + 0.75 * abs(math.sin(t * 7.8 + bi * 0.65))
            bh = int(14 + amp * 48)
            xx = x0 + bi * (bar_w + gap)
            d.rounded_rectangle([xx, H - 236 - bh // 2, xx + bar_w, H - 236 + bh // 2], radius=6, fill=ORANGE if bi % 2 == 0 else ROYAL)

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
    print(f"[VIRAL REEL] Saved {out_mp4} ({os.path.getsize(out_mp4)//1024} KB) | voice={engine}")
    return engine


def load_data():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_data(d):
    d["updated_at"] = datetime.now(IST).isoformat(timespec="seconds")
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(d, f, indent=2, ensure_ascii=False)


def _parse_rss(url, source_name, limit=4):
    items = []
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 YantraQ-Research/1.0"})
    with urllib.request.urlopen(req, timeout=12) as resp:
        xml_bytes = resp.read()
    root = ET.fromstring(xml_bytes)
    for el in root.findall(".//item")[:limit]:
        title = clean_text((el.findtext("title") or "").strip())
        link = (el.findtext("link") or "").strip()
        if title:
            items.append({"source": source_name, "title": title[:160], "url": link})
    if not items:
        ns = {"a": "http://www.w3.org/2005/Atom"}
        for el in root.findall(".//a:entry", ns)[:limit]:
            title = clean_text((el.findtext("a:title", "", ns) or "").strip())
            lnk = el.find("a:link", ns)
            link = (lnk.attrib.get("href", "") if lnk is not None else "").strip()
            if title:
                items.append({"source": source_name, "title": title[:160], "url": link})
    return items


def fetch_live_intel():
    """Fetches real same-day AI news, open-source papers/repos, OpenAI updates & viral Reels/ad hooks (100% free, zero API keys!)."""
    news_items, hook_items = [], []
    rss_news = [
        ("Hugging Face Blog", "https://huggingface.co/blog/feed.xml", 4),
        ("OpenAI News", "https://openai.com/news/rss.xml", 4),
        ("arXiv Speech/NLP", "https://rss.arxiv.org/rss/cs.CL", 3),
        ("Google News AI India", "https://news.google.com/rss/search?q=India+AI+OR+OpenAI+OR+open+source+LLM&hl=en-IN&gl=IN&ceid=IN:en", 5),
    ]
    for nm, url, lim in rss_news:
        try:
            got = _parse_rss(url, nm, lim)
            news_items.extend(got)
            print(f"[INTEL] {nm}: {len(got)} items")
        except Exception as e:
            print(f"[INTEL WARN] {nm}: {e}")

    # Hugging Face Daily Papers (free live JSON API!)
    try:
        req = urllib.request.Request("https://huggingface.co/api/daily_papers?limit=5", headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=12) as resp:
            papers = json.loads(resp.read().decode("utf-8"))
        for p in papers[:5]:
            t = clean_text((p.get("title") or "").strip())
            pid = (p.get("paper") or {}).get("id", "")
            if t:
                news_items.append({"source": "HF Daily Papers", "title": t[:160], "url": f"https://huggingface.co/papers/{pid}" if pid else "https://huggingface.co/papers"})
        print(f"[INTEL] HF Daily Papers: {min(5, len(papers))} items")
    except Exception as e:
        print(f"[INTEL WARN] HF Daily Papers: {e}")

    # GitHub Top Recent Open-Source AI/LLM Repos (free public API!)
    try:
        since = (datetime.now(IST) - timedelta(days=14)).strftime("%Y-%m-%d")
        gh_url = f"https://api.github.com/search/repositories?q=topic:llm+pushed:>{since}&sort=stars&order=desc&per_page=5"
        req = urllib.request.Request(gh_url, headers={"User-Agent": "YantraQ-Research/1.0"})
        with urllib.request.urlopen(req, timeout=12) as resp:
            repos = json.loads(resp.read().decode("utf-8")).get("items", [])
        for r in repos[:5]:
            nm = r.get("full_name", "")
            desc = clean_text((r.get("description") or "")[:90])
            if nm:
                news_items.append({"source": "GitHub Open-Source AI", "title": f"{nm}: {desc}", "url": r.get("html_url", "")})
        print(f"[INTEL] GitHub AI Repos: {min(5, len(repos))} items")
    except Exception as e:
        print(f"[INTEL WARN] GitHub AI Repos: {e}")

    # Viral Instagram Reels Hooks, Creative Ads & AI Marketing Trends
    try:
        hook_items.extend(_parse_rss(
            "https://news.google.com/rss/search?q=Instagram+Reels+viral+hooks+OR+AI+video+ads+marketing&hl=en-IN&gl=IN&ceid=IN:en",
            "Reels & Ad Trends", 5
        ))
        print(f"[INTEL] Reels & Ad Trends: {len(hook_items)} items")
    except Exception as e:
        print(f"[INTEL WARN] Reels & Ad Trends: {e}")

    # Deduplicate by title
    seen, clean_news = set(), []
    for it in news_items:
        key = it["title"].lower()[:45]
        if key not in seen:
            seen.add(key)
            clean_news.append(it)
    return clean_news[:18], hook_items[:5]


def run_research():
    d = load_data()
    live_news, hook_trends = fetch_live_intel()
    d["live_intel"] = live_news[:12]
    existing = [x.get("title", "") for x in d.get("research", [])]
    prompt = (
        "You are a viral Instagram Reels & AI Intelligence researcher for YantraQ AI (@yantraq.ai, Indian AI data & voice company). "
        "Using ONLY the REAL LIVE HEADLINES and REELS/AD TRENDS below, create:\n"
        "1) 3 scored post/Reel ideas (real news, credit exact source & URL! Never invent fake stats).\n"
        "2) 2 fresh viral 1.5-second Reel hook formulas we can reuse to make better ads/Reels.\n\n"
        f"LIVE NEWS & OPEN-SOURCE ITEMS:\n{json.dumps(live_news[:12], ensure_ascii=False)}\n\n"
        f"REELS & AD TRENDS:\n{json.dumps(hook_trends[:5], ensure_ascii=False)}\n\n"
        f"Avoid repeating: {existing[:8]}.\n"
        "Strict JSON: {\"ideas\": [{\"score\": 88-98, \"category\": \"...\", \"title\": \"...\", \"angle\": \"1-line punchy hook\", \"source\": \"exact source name + URL\"}], \"hooks\": [\"hook formula 1\", \"hook formula 2\"]}. Zero em-dashes, zero exact rupee prices."
    )
    out = gemini_json(prompt)
    ts = datetime.now(IST).strftime("%Y%m%d_%H%M")
    if out and out.get("ideas"):
        for idx, idea in enumerate(out["ideas"][:3]):
            d.setdefault("research", []).insert(0, {
                "id": f"res_{ts}_{idx}",
                "date": datetime.now(IST).strftime("%Y-%m-%d"),
                "score": int(idea.get("score", 91)),
                "category": clean_text(idea.get("category", "AI & Tech")),
                "title": clean_text(idea.get("title", "AI Update")),
                "angle": clean_text(idea.get("angle", "")),
                "source": clean_text(idea.get("source", "Live Open-Source Feed")),
                "status": "idea",
            })
    elif live_news:
        # Always store real live items even if Gemini text hits a momentary limit!
        for idx, it in enumerate(live_news[:3]):
            d.setdefault("research", []).insert(0, {
                "id": f"res_{ts}_{idx}",
                "date": datetime.now(IST).strftime("%Y-%m-%d"),
                "score": 90,
                "category": it["source"],
                "title": it["title"],
                "angle": "Turn this fresh public update into a crisp 3-point carousel or 40s explainer!",
                "source": f"{it['source']} | {it['url']}",
                "status": "idea",
            })
    if out and out.get("hooks"):
        for hk in out["hooks"][:2]:
            hc = clean_text(hk)
            if hc and hc not in d.setdefault("reel_hooks_bank", []):
                d["reel_hooks_bank"].insert(0, hc)
        d["reel_hooks_bank"] = d["reel_hooks_bank"][:20]
    d["research"] = d.get("research", [])[:30]
    save_data(d)
    print(f"[RESEARCH] Updated live radar ({len(live_news)} headlines, {len(hook_trends)} ad/reel trends)")


def make_default_dhwani_spec(lang):
    hk_badge, hk_big = "NO ENGLISH NEEDED!", f"Speak {lang}.\nEarn From Home!"
    return {
        "title": f"Project Dhwani V2: {lang} Hiring Reel (No Price)",
        "badge": hk_badge,
        "hook_big": hk_big,
        "stat_label": "PAID REMOTE WORK",
        "stat_big": "Attractive Pay",
        "sub_short": f"Just your {lang} voice",
        "chips": ["Any simple topic", "Zero registration fee", "More projects coming"],
        "trust": ["No English required", "No experience needed", "New contributors only"],
        "cta_headline": "Full Details Inside!",
        "cta_label": "APPLY | LINK IN BIO",
        "voice_script": (
            f"Don't know fluent English? No problem at all! "
            f"If you speak {lang}, you can record simple everyday topics right from home with Yantra Q A I. "
            f"Attractive pay, zero registration fee, and perfect for homemakers, students, and freelancers! "
            f"Plus, we keep launching more simple paid projects too. "
            f"New contributors only, tap the link in bio to fill the short form and get all details!"
        ),
        "caption": (
            f"Don't know English? No problem at all! Speak {lang} on any simple everyday topic from home.\n\n"
            f"Project Dhwani V2 by YantraQ AI:\n"
            f"- Simple solo voice recording on your phone\n"
            f"- Attractive pay rate (full details inside the form!)\n"
            f"- Ideal for homemakers, students, freelancers & gig workers (18+)\n"
            f"- Zero registration fee | No experience needed\n"
            f"- New contributors only | More simple paid projects coming too!\n\n"
            f"Fill the short form via Link in Bio:\n{APPLY_URL}\n\n"
            f"The Geometry of Possibility.\n\n"
            f"#ProjectDhwani #{lang} #WorkFromHomeIndia #NoEnglishNeeded #YantraQAI"
        ),
        "suggested_song": f"Trending {lang} Indie Lo-Fi (Keep Original Voice 100%, Music 12%)",
    }


def run_daily():
    d = load_data()
    now_ist = datetime.now(IST)
    today = now_ist.strftime("%Y-%m-%d")
    ts = now_ist.strftime("%Y%m%d_%H%M")
    all8_done = os.path.isfile(os.path.join(ROOT, ".gemini_pack2_done")) and os.path.isfile(os.path.join(ROOT, ".gemini_pack3_done"))

    # 1. DAILY: Pull REAL live open-source/AI/OpenAI/Reels intel & create 2 verified Feed Posts (1080x1350 PNG)
    live_news, hook_trends = fetch_live_intel()
    hooks_bank = d.get("reel_hooks_bank", [])[:5]
    batch_prompt = (
        "You are a sharp editorial researcher for YantraQ AI (@yantraq.ai, Indian AI data & language company). "
        "Using the REAL LIVE HEADLINES & HOOK TRENDS below, create 2 verified, eye-opening AI / research / global tech update Feed Posts for today (English, short, engaging, GenZ-friendly). "
        f"LIVE HEADLINES:\n{json.dumps(live_news[:10], ensure_ascii=False)}\n\n"
        f"VIRAL REEL & AD HOOK BANK:\n{json.dumps(hooks_bank + [h.get('title','') for h in hook_trends[:3]], ensure_ascii=False)}\n\n"
        "STRICT RULES: Cite the exact real source in each caption, NO hallucinated stats, NO exact rupee amounts, NO AI/voice model badges on cards, max 5 hashtags per caption, short pointed captions (3-5 crisp lines), zero em-dashes or en-dashes. "
        "Strict JSON: {\"posts\": [{\"title\":\"...\",\"badge\":\"2-3 WORDS\",\"hook_big\":\"3-5 WORDS\",\"stat_big\":\"SHORT STAT\",\"sub_short\":\"4-7 WORDS\",\"caption\":\"...\",\"source\":\"...\",\"suggested_song\":\"...\"}]}"
    )
    batch = gemini_json(batch_prompt) or {
        "posts": [
            {
                "title": f"AI Update ({today}): Why Local Voice Data Matters",
                "badge": "INDIC AI UPDATE",
                "hook_big": "Real Accents\nBuild Real AI.",
                "stat_big": "22+ Languages",
                "sub_short": "Human voices beat synthetic text",
                "caption": "AI models still struggle with real Indian accents and everyday slang.\n\n• Human voice data fixes tone & natural pauses\n• Regional languages unlock AI for millions\n\nFollow @yantraq.ai for daily AI drops!\nThe Geometry of Possibility.\n\n#IndicAI #VoiceAI #AIUpdates #TechIndia #YantraQAI",
                "source": "Public AI Research",
                "suggested_song": "Minimal Tech Ambient Instrumental",
            },
            {
                "title": f"Tech Brief ({today}): Open-Source AI Momentum",
                "badge": "GLOBAL AI BRIEF",
                "hook_big": "Smaller Models.\nSmarter Reach.",
                "stat_big": "2026 Shift",
                "sub_short": "Efficient AI runs everywhere now",
                "caption": "Efficient open-weight AI models are making smart tools faster and cheaper worldwide.\n\n• Runs smoothly on everyday phones\n• Better support for non-English speakers\n\nFollow @yantraq.ai for daily AI insights!\nThe Geometry of Possibility.\n\n#OpenSourceAI #FutureTech #AIResearch #GenZTech #YantraQAI",
                "source": "Public Open-Source AI Updates",
                "suggested_song": "Clean Futuristic Lo-Fi Beat",
            },
        ]
    }
    for idx, pspec in enumerate(batch.get("posts", [])[:2]):
        png_rel = f"media/daily_{ts}_post{idx+1}.png"
        render_viral_cover_and_post(
            os.path.join(ROOT, png_rel),
            clean_text(pspec.get("badge", "AI UPDATE")),
            clean_text(pspec.get("hook_big", "AI Moves Fast.")),
            clean_text(pspec.get("sub_short", "Daily AI & research brief")),
            clean_text(pspec.get("stat_big", "AI INSIGHT")),
            "FOLLOW @yantraq.ai",
            size=(1080, 1350),
        )
        d["posts"].insert(0, {
            "id": f"daily_{ts}_p{idx+1}",
            "date": today,
            "title": clean_text(pspec.get("title", f"AI Update {idx+1}")),
            "format": "Feed Post (1080x1350 PNG)",
            "pillar": "AI & Tech Updates",
            "language": "English",
            "status": "pending",
            "source": clean_text(pspec.get("source", "Public AI Research")),
            "cta_url": "https://yantraqai.com",
            "suggested_song": clean_text(pspec.get("suggested_song", "Minimal Lo-Fi")),
            "caption": clean_text(pspec.get("caption", "")),
            "media": png_rel,
            "reel_media": "",
        })

    # 2. EVERY 3 DAYS (ONLY after all 8 Dhwani V2 languages complete!): 1 ~40s Informational Gemini Reel
    if all8_done and (now_ist.timetuple().tm_yday % 3 == 0):
        ai_spec = gemini_json(
            "Create 1 engaging ~38-42s informational Instagram Reel storyboard based on the freshest headline below, using one of our proven viral hook formulas! "
            f"FRESH HEADLINES:\n{json.dumps(live_news[:6], ensure_ascii=False)}\n"
            f"HOOK FORMULAS:\n{json.dumps(hooks_bank[:4], ensure_ascii=False)}\n"
            "RULES: Max 3-6 punchy words per visual field (ZERO walls of text!). Short pointed caption with real source credit, max 5 hashtags, zero exact rupee figures, zero AI model names on screen, natural conversational voice_script (say 'YantraQ AI' once clearly). "
            "Strict JSON keys: title, badge, hook_big, stat_label, stat_big, sub_short, chips (3 items), trust (3 items), cta_headline, cta_label, voice_script, caption, suggested_song. Zero em-dashes."
        )
        if ai_spec:
            ai_cover = f"media/v2_{ts}_ai_cover.png"
            ai_mp4 = f"media/v2_{ts}_ai.mp4"
            tmp_wav = os.path.join(ROOT, f"media/_{ts}_probe.wav")
            if gemini_tts_to_wav(ai_spec["voice_script"], tmp_wav):
                os.remove(tmp_wav)
                render_viral_5beat_reel(os.path.join(ROOT, ai_mp4), os.path.join(ROOT, ai_cover), ai_spec)
                d["posts"].insert(0, {
                    "id": f"v2_{ts}_ai",
                    "date": today,
                    "title": clean_text(ai_spec["title"]),
                    "format": "Informational Voiced Reel + Cover",
                    "pillar": "AI & Tech Insight",
                    "language": "English",
                    "status": "pending",
                    "source": "Public AI Research",
                    "cta_url": "https://yantraqai.com",
                    "suggested_song": clean_text(ai_spec.get("suggested_song", "Upbeat Lo-Fi")),
                    "caption": clean_text(ai_spec["caption"]),
                    "media": ai_cover,
                    "reel_media": ai_mp4,
                })
            else:
                print("[SKIP REEL] Gemini TTS unavailable today; ZERO robotic fallback used!")

    save_data(d)
    print(f"[DAILY] Generated 2 AI/Research Posts (all8_done={all8_done})")


def run_issue(title, body):
    d = load_data()
    today = datetime.now(IST).strftime("%Y-%m-%d")
    ts = datetime.now(IST).strftime("%Y%m%d_%H%M%S")
    spec = gemini_json(
        f"Create 1 viral 5-beat Instagram Reel storyboard for YantraQ AI (@yantraq.ai) fulfilling:\nTITLE: {title}\nBODY: {body}\n"
        "CRITICAL NO-PRICE RULE: NEVER mention Rs. 1,500, 1500, Rs. 750, or exact payout amounts publicly! Use 'Attractive Pay Rate' + 'Full details inside the form' + 'More simple paid projects coming!'. "
        "Emphasize 'No English needed! Speak your own mother tongue on any simple topic!' when hiring. "
        "On-screen text MUST be Roman/Latin script (max 3-6 words per beat, ZERO transcript walls, max 5 hashtags). "
        "Strict JSON keys: title, badge, hook_big, stat_label, stat_big, sub_short, chips (3 items), trust (3 items), cta_headline, cta_label, pillar, language, voice_script, caption, suggested_song. Zero em-dashes."
    ) or make_default_dhwani_spec("Gujarati")
    cover = f"media/req_{ts}_cover.png"
    mp4 = f"media/req_{ts}.mp4"
    render_viral_5beat_reel(os.path.join(ROOT, mp4), os.path.join(ROOT, cover), spec)
    d["posts"].insert(0, {
        "id": f"req_{ts}",
        "date": today,
        "title": clean_text(spec.get("title", title)),
        "format": "Custom Viral Reel + Cover",
        "pillar": clean_text(spec.get("pillar", "Custom Request")),
        "language": clean_text(spec.get("language", "English")),
        "status": "pending",
        "source": "Ask Antigravity Cloud Queue",
        "cta_url": APPLY_URL,
        "suggested_song": clean_text(spec.get("suggested_song", "Upbeat Lo-Fi")),
        "caption": clean_text(spec.get("caption", body)),
        "media": cover,
        "reel_media": mp4,
    })
    save_data(d)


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
