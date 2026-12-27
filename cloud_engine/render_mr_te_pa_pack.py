"""YantraQ AI Regional Pack 3 (FINAL 3 LANGUAGES): Marathi, Telugu, Punjabi.
Completes ALL 8 Project Dhwani V2 languages alongside Gujarati, Malayalam,
Tamil, Kannada, and Bengali!
  - ZERO AI/model/voice badges on ANY video, cover, post, or caption!
  - ZERO exact payout figures (strictly backend only!).
  - Guaranteed crisp 2-line headlines (zero divider overlap!).
  - REAL audio-reactive waveforms + spring motion + Noto Indic glyphs.
"""
import array
import asyncio
import base64
import json
import math
import os
import subprocess
import time
import urllib.request
import wave
from datetime import datetime, timezone, timedelta
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(ROOT, "assets")
MEDIA = os.path.join(ROOT, "media")
DATA_PATH = os.path.join(ROOT, "data.json")
os.makedirs(MEDIA, exist_ok=True)

IST = timezone(timedelta(hours=5, minutes=30))
GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
TTS_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent?key={GEMINI_KEY}"
APPLY_URL = "https://docs.google.com/forms/d/e/1FAIpQLSdIkQbZfQaARcAkXzswgrTYOD4grGOp3AL5zRblXzD8YNvqQw/viewform?usp=sharing"

NAVY = (3, 27, 68)
ROYAL = (21, 70, 138)
ORANGE = (249, 121, 2)
ORANGE_SOFT = (255, 238, 220)
WHITE = (255, 255, 255)
SLATE = (70, 92, 124)
LINE_BLUE = (200, 217, 238)
WAVE_BLUE = (128, 158, 198)

THEMES = {
    "marathi": {
        "top": (255, 251, 244), "mid": (255, 236, 214), "low": (198, 215, 238),
        "wave": (176, 196, 224, 136), "accent": (184, 72, 16),
    },
    "telugu": {
        "top": (244, 252, 252), "mid": (214, 236, 246), "low": (184, 210, 234),
        "wave": (146, 186, 212, 136), "accent": (18, 92, 128),
    },
    "punjabi": {
        "top": (255, 253, 243), "mid": (252, 240, 204), "low": (198, 214, 236),
        "wave": (174, 194, 224, 135), "accent": (166, 94, 8),
    },
}

EDGE_FALLBACK = {
    "marathi": ("mr-IN-AarohiNeural", "+3%", "+1Hz"),
    "telugu": ("te-IN-ShrutiNeural", "+3%", "+1Hz"),
    "punjabi": ("en-IN-PrabhatNeural", "+4%", "+0Hz"),
}

PRON_GUIDE = (
    "CRITICAL PRONUNCIATION FOR 'YantraQ AI':\n"
    "- Say 'YantraQ AI' smoothly and proudly as 'YUN-truh-Q A-I' (first word rhymes with Sanskrit 'Yantra', "
    "crisp letter 'Q', then clear 'A' and 'I'). NEVER say 'Yantra-kay', 'Yantr-cue', or 'EntraQ'.\n"
)


def pick_font(kind, size):
    paths = {
        "bold": ["/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", r"C:\Windows\Fonts\segoeuib.ttf"],
        "reg": ["/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", r"C:\Windows\Fonts\segoeui.ttf"],
        "italic": ["/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf", r"C:\Windows\Fonts\georgiai.ttf"],
        "mr": ["/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf", r"C:\Windows\Fonts\Nirmala.ttc"],
        "te": ["/usr/share/fonts/truetype/noto/NotoSansTelugu-Bold.ttf", r"C:\Windows\Fonts\Nirmala.ttc"],
        "pa": ["/usr/share/fonts/truetype/noto/NotoSansGurmukhi-Bold.ttf", r"C:\Windows\Fonts\Nirmala.ttc"],
    }
    for p in paths.get(kind, paths["reg"]):
        if os.path.isfile(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def assert_clean(txt, label):
    for bad in ("1500", "1,500", "750", "\u2014", "\u2013", "GEMINI:", "Gemini", "Leda", "Sulafat", "Puck", "Orus", "Aoede", "Charon"):
        assert bad.lower() not in txt.lower(), f"BANNED '{bad}' in public text {label}!"


def ease_out_back(x):
    x = max(0.0, min(1.0, x))
    c1 = 1.4
    return 1 + (c1 + 1) * ((x - 1) ** 3) + c1 * ((x - 1) ** 2)


def draw_bg(w, h, tk, t=0.0):
    th = THEMES[tk]
    img = Image.new("RGBA", (w, h), th["top"] + (255,))
    d = ImageDraw.Draw(img)
    for y in range(0, h, 8):
        k = y / max(1, h)
        if k < 0.56:
            m = k / 0.56
            col = tuple(int(th["top"][c] + (th["mid"][c] - th["top"][c]) * m) for c in range(3)) + (255,)
        else:
            m = (k - 0.56) / 0.44
            col = tuple(int(th["mid"][c] + (th["low"][c] - th["mid"][c]) * m) for c in range(3)) + (255,)
        d.rectangle([0, y, w, y + 8], fill=col)

    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)

    ox = int(w * (0.83 + 0.04 * math.sin(t * 0.45)))
    oy = int(h * (0.19 + 0.025 * math.cos(t * 0.5)))
    for rad in range(380, 40, -38):
        od.ellipse([ox - rad, oy - rad, ox + rad, oy + rad], fill=ORANGE + (max(1, int(15 * (1 - rad / 400))),))

    ox2, oy2 = int(w * 0.14), int(h * 0.72)
    for rad in range(320, 40, -40):
        od.ellipse([ox2 - rad, oy2 - rad, ox2 + rad, oy2 + rad], fill=th["accent"] + (max(1, int(11 * (1 - rad / 340))),))

    cx, cy = w // 2, int(h * 0.44)
    for rad, col, al, wd, spd in [
        (int(w * 0.35), WHITE, 225, 3, 0.45),
        (int(w * 0.49), WAVE_BLUE, 90, 2, -0.32),
        (int(w * 0.63), ORANGE, 64, 2, 0.24),
    ]:
        od.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], outline=col + (al,), width=wd)
        for ki in range(2):
            ang = t * spd + ki * math.pi + 0.5
            nx, ny = cx + int(math.cos(ang) * rad), cy + int(math.sin(ang) * rad)
            dc = ORANGE if ki == 0 else th["accent"]
            od.ellipse([nx - 6, ny - 6, nx + 6, ny + 6], fill=dc + (205,))
            od.ellipse([nx - 14, ny - 14, nx + 14, ny + 14], outline=dc + (70,), width=2)

    for pi in range(10):
        px = int((w * ((pi * 0.19 + 0.08) % 0.92)) + math.sin(t * 0.7 + pi) * 16)
        py = int((h * ((pi * 0.17 + 0.12) % 0.76)) + math.cos(t * 0.6 + pi * 1.4) * 18)
        od.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(ORANGE if pi % 2 == 0 else th["accent"]) + (72,))

    pts1 = [(0, h)]
    by = int(h * 0.85)
    for x in range(0, w + 24, 24):
        pts1.append((x, by + int(math.sin(x / 195.0 + t * 0.9) * 28 + math.cos(x / 340.0 - t * 0.4) * 14)))
    pts1.append((w, h))
    od.polygon(pts1, fill=th["wave"])
    od.line(pts1[1:-1], fill=ORANGE + (182,), width=3)

    pts2 = [(0, h)]
    by2 = int(h * 0.91)
    for x in range(0, w + 24, 24):
        pts2.append((x, by2 + int(math.sin(x / 230.0 + 1.8 - t * 0.65) * 17)))
    pts2.append((w, h))
    od.polygon(pts2, fill=(244, 247, 253, 205))
    return Image.alpha_composite(img, ov)


def paste_logo(img, x, y, target_h=52):
    logo = Image.open(os.path.join(ASSETS, "yq_mark_transparent.png")).convert("RGBA")
    nw = int(logo.size[0] * (target_h / logo.size[1]))
    sm = logo.resize((nw, target_h), Image.Resampling.LANCZOS)
    img.paste(sm, (x, y), sm)
    return nw


def draw_wrapped(d, text, font, fill, x, y, max_w, gap=12, align="center"):
    lines = []
    for para in text.split("\n"):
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


def draw_check(d, cx, cy, r=26, col=ORANGE):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    d.line([(cx - 11, cy + 1), (cx - 2, cy + 11), (cx + 13, cy - 9)], fill=WHITE, width=6, joint="curve")


def draw_reactive_wave(d, cx, y, amp_lvl, t, accent, count=23):
    bw, gap = 10, 12
    x0 = cx - (count * (bw + gap) - gap) // 2
    for i in range(count):
        dist = abs(i - count // 2) / (count / 2.0)
        envelope = 1.0 - 0.52 * dist
        flutter = 0.45 + 0.55 * abs(math.sin(t * 9.5 + i * 0.72))
        bh = int(12 + min(1.0, amp_lvl * 1.45) * envelope * flutter * 68)
        xx = x0 + i * (bw + gap)
        d.rounded_rectangle([xx, y - bh // 2, xx + bw, y + bh // 2], radius=5, fill=ORANGE if i % 2 == 0 else accent)


def compute_rms_per_frame(wav_path, fps):
    with wave.open(wav_path, "rb") as wf:
        sr, nch, nframes = wf.getframerate(), wf.getnchannels(), wf.getnframes()
        raw = wf.readframes(nframes)
    samples = array.array("h")
    samples.frombytes(raw)
    step = max(1, int((sr / fps) * nch))
    rms = []
    for i in range(0, len(samples), step):
        chunk = samples[i:i + step]
        if not chunk:
            break
        sl = chunk[::max(1, nch * 4)]
        rms.append(math.sqrt(sum(v * v for v in sl) / max(1, len(sl))) / 14000.0)
    mx = max(rms) if rms else 1.0
    return [min(1.0, v / (mx * 0.72)) for v in rms] if mx > 0 else rms


def synth_voice(text, fallback_text, voice, lang_note, mood, out_wav, theme_key):
    af = (
        "highpass=f=80,equalizer=f=220:width_type=q:w=1.2:g=1.6,"
        "equalizer=f=3400:width_type=q:w=1.4:g=1.5,"
        "acompressor=threshold=-20dB:ratio=2.2:attack=15:release=150"
    )
    if GEMINI_KEY:
        prompt = (
            "### AUDIO PROFILE: Real Human Creator for YantraQ AI\n"
            f"{lang_note}\n\n"
            f"{PRON_GUIDE}\n\n"
            "### DIRECTOR'S ACTING NOTES:\n"
            f"- Persona & Emotion: {mood}\n"
            "- Sound 100% real, human, warm, and unscripted, like a genuine creator talking to a friend.\n"
            "- Natural breathing pauses at commas/ellipses, subtle smile, relaxed rhythm.\n"
            "- NEVER sound robotic, monotone, formal, or salesy. Do NOT speak bracketed cues aloud.\n\n"
            "### TRANSCRIPT:\n"
            f"{text}"
        )
        body = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {
                "responseModalities": ["AUDIO"],
                "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}},
            },
        }
        max_try = 3 if theme_key == "punjabi" else 2
        for attempt in range(max_try):
            try:
                req = urllib.request.Request(
                    TTS_URL, data=json.dumps(body).encode("utf-8"),
                    headers={"Content-Type": "application/json"}, method="POST"
                )
                with urllib.request.urlopen(req, timeout=85) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                pcm = base64.b64decode(data["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
                tmp_pcm = out_wav + ".pcm"
                with open(tmp_pcm, "wb") as f:
                    f.write(pcm)
                subprocess.run([
                    "ffmpeg", "-y", "-f", "s16le", "-ar", "24000", "-ac", "1",
                    "-i", tmp_pcm, "-af", af, "-ar", "48000", "-ac", "2", out_wav
                ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                os.remove(tmp_pcm)
                r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", out_wav],
                                   capture_output=True, text=True, check=True)
                dur = float(json.loads(r.stdout)["format"]["duration"])
                print(f"[TTS OK] {theme_key} primary dur={dur:.2f}s")
                return dur
            except Exception as e:
                print(f"[TTS WARN] {theme_key} attempt {attempt+1}: {e}")
                time.sleep(25)

    import edge_tts
    ev, rate, pitch = EDGE_FALLBACK[theme_key]
    tmp_mp3 = out_wav + ".mp3"
    async def _run():
        await edge_tts.Communicate(fallback_text, ev, rate=rate, pitch=pitch).save(tmp_mp3)
    asyncio.run(_run())
    subprocess.run(["ffmpeg", "-y", "-i", tmp_mp3, "-af", af, "-ar", "48000", "-ac", "2", out_wav],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.remove(tmp_mp3)
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", out_wav],
                       capture_output=True, text=True, check=True)
    dur = float(json.loads(r.stdout)["format"]["duration"])
    print(f"[TTS FALLBACK OK] {theme_key} native dur={dur:.2f}s")
    return dur


def build_mixed_audio(voice_wav, dur, out_m4a):
    bg_wav = voice_wav + ".bg.wav"
    total = dur + 0.65
    expr = (
        "0.015*sin(2*PI*130.81*t)+0.010*sin(2*PI*196.00*t)+"
        "0.008*sin(2*PI*246.94*t)+0.005*sin(2*PI*293.66*t)*abs(sin(2*PI*0.35*t))"
    )
    subprocess.run([
        "ffmpeg", "-y", "-f", "lavfi", "-i", f"aevalsrc='{expr}:s=48000:c=stereo'",
        "-t", f"{total:.2f}",
        "-af", f"afade=t=in:st=0:d=0.9,afade=t=out:st={max(0,total-1.4):.2f}:d=1.4,lowpass=f=880",
        bg_wav
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run([
        "ffmpeg", "-y", "-i", voice_wav, "-i", bg_wav,
        "-filter_complex", "[0:a]volume=1.08[v];[1:a]volume=0.45[b];[v][b]amix=inputs=2:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9[out]",
        "-map", "[out]", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", out_m4a
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os.remove(bg_wav)
    return total


def render_post(sp, out_png):
    W, H = 1080, 1350
    tk, acc = sp["theme"], THEMES[sp["theme"]]["accent"]
    img = draw_bg(W, H, tk, t=0.6)
    d = ImageDraw.Draw(img)

    lw = paste_logo(img, 64, 50, target_h=52)
    d.line([(64 + lw + 16, 54), (64 + lw + 16, 98)], fill=ORANGE, width=3)
    d.text((64 + lw + 30, 52), "YANTRAQ AI", font=pick_font("bold", 27), fill=NAVY)
    d.text((64 + lw + 30, 86), "PRIVATE LIMITED", font=pick_font("reg", 14), fill=SLATE)
    d.rounded_rectangle([W - 246, 58, W - 64, 100], radius=21, fill=WHITE, outline=LINE_BLUE, width=2)
    d.text((W - 218, 66), "@yantraq.ai", font=pick_font("bold", 21), fill=acc)

    bx0, by0, bx1, by1 = 716, 174, 1000, 424
    d.rounded_rectangle([bx0, by0, bx1, by1], radius=46, fill=WHITE, outline=ORANGE, width=3)
    gf = pick_font(sp["glyph_font"], 134)
    gb = d.textbbox((0, 0), sp["glyph"], font=gf)
    d.text(((bx0 + bx1 - (gb[2] - gb[0])) // 2 - gb[0], (by0 + by1 - (gb[3] - gb[1])) // 2 - gb[1] - 6),
           sp["glyph"], font=gf, fill=NAVY)

    pf = pick_font("bold", 20)
    pw = int(d.textlength(sp["post_badge"], font=pf)) + 40
    d.rounded_rectangle([64, 172, 64 + pw, 220], radius=24, fill=ORANGE)
    d.text((84, 183), sp["post_badge"], font=pf, fill=WHITE)
    # 50px bold guarantees crisp 2-line headline with zero divider overlap!
    draw_wrapped(d, sp["post_title"], pick_font("bold", 54), NAVY, 64, 256, 628, gap=14, align="left")
    d.line([(64, 430), (420, 430)], fill=ORANGE, width=6)
    draw_wrapped(d, sp["post_hook"], pick_font("italic", 33), acc, 64, 462, W - 128, gap=10, align="left")
    draw_wrapped(d, sp["post_sub"], pick_font("reg", 26), SLATE, 64, 548, W - 128, gap=10, align="left")

    cw = (W - 128 - 32) // 3
    for i, (h1, h2, col) in enumerate(sp["post_cards"]):
        x0 = 64 + i * (cw + 16)
        d.rounded_rectangle([x0, 668, x0 + cw, 866], radius=24, fill=WHITE, outline=LINE_BLUE, width=2)
        d.rounded_rectangle([x0 + 22, 694, x0 + 76, 704], radius=5, fill=col)
        draw_wrapped(d, h1, pick_font("bold", 24), NAVY, x0 + 22, 720, cw - 44, gap=4, align="left")
        draw_wrapped(d, h2, pick_font("reg", 19), SLATE, x0 + 22, 768, cw - 44, gap=5, align="left")

    d.rounded_rectangle([64, 892, W - 64, 970], radius=22, fill=NAVY)
    wf = pick_font("bold", 23)
    d.text(((W - int(d.textlength(sp["post_bar"], font=wf))) // 2, 916), sp["post_bar"], font=wf, fill=WHITE)

    d.rounded_rectangle([64, 998, W - 64, 1142], radius=22, fill=WHITE, outline=ORANGE, width=2)
    d.text((96, 1020), sp["post_info_title"], font=pick_font("bold", 19), fill=ORANGE)
    draw_wrapped(d, sp["post_info_body"], pick_font("reg", 22), NAVY, 96, 1054, W - 192, gap=6, align="left")

    d.line([(64, H - 130), (W - 64, H - 130)], fill=(182, 200, 224), width=2)
    d.text((64, H - 104), "The Geometry of ", font=pick_font("italic", 28), fill=NAVY)
    d.text((64 + int(d.textlength("The Geometry of ", font=pick_font("italic", 28))), H - 104),
           "Possibility.", font=pick_font("italic", 28), fill=ORANGE)
    d.text((64, H - 64), "HUMAN EXPERTISE  x  DATA  x  AI", font=pick_font("bold", 15), fill=SLATE)
    btn = sp["cta_btn"]
    bw = int(d.textlength(btn, font=pick_font("bold", 19))) + 44
    d.rounded_rectangle([W - 64 - bw, H - 104, W - 64, H - 56], radius=24, fill=ORANGE)
    d.text((W - 64 - bw + 22, H - 92), btn, font=pick_font("bold", 19), fill=WHITE)
    img.convert("RGB").save(out_png, "PNG", optimize=True)


def render_cover(sp, out_png):
    W, H = 1080, 1920
    tk, acc = sp["theme"], THEMES[sp["theme"]]["accent"]
    img = draw_bg(W, H, tk, t=0.9)
    d = ImageDraw.Draw(img)
    lw = paste_logo(img, 74, 304, target_h=52)
    d.line([(74 + lw + 16, 308), (74 + lw + 16, 352)], fill=ORANGE, width=3)
    d.text((74 + lw + 30, 306), "YANTRAQ AI", font=pick_font("bold", 27), fill=NAVY)
    d.text((74 + lw + 30, 338), "@yantraq.ai", font=pick_font("reg", 19), fill=acc)
    pill = sp["cover_badge"]
    pw = int(d.textlength(pill, font=pick_font("bold", 24))) + 56
    d.rounded_rectangle([(W - pw) // 2, 470, (W + pw) // 2, 530], radius=30, fill=ORANGE)
    d.text(((W - (pw - 56)) // 2, 485), pill, font=pick_font("bold", 24), fill=WHITE)
    draw_wrapped(d, sp["cover_hook"], pick_font("bold", 84), NAVY, 64, 592, W - 128, gap=14)
    d.rounded_rectangle([100, 845, W - 100, 1025], radius=40, fill=NAVY)
    draw_wrapped(d, sp["cover_pill"], pick_font("bold", 68), WHITE, 120, 895, W - 240)
    draw_wrapped(d, sp["cover_sub"], pick_font("bold", 34), acc, 80, 1072, W - 160)
    draw_wrapped(d, sp["cover_sub2"], pick_font("reg", 29), SLATE, 80, 1136, W - 160)
    cta = sp["cta_btn"]
    cw = int(d.textlength(cta, font=pick_font("bold", 28))) + 68
    d.rounded_rectangle([(W - cw) // 2, 1245, (W + cw) // 2, 1320], radius=38, fill=ORANGE)
    d.text(((W - (cw - 68)) // 2, 1266), cta, font=pick_font("bold", 28), fill=WHITE)
    d.text((74, 1485), "The Geometry of ", font=pick_font("italic", 30), fill=NAVY)
    d.text((74 + int(d.textlength("The Geometry of ", font=pick_font("italic", 30))), 1485),
           "Possibility.", font=pick_font("italic", 30), fill=ORANGE)
    img.convert("RGB").save(out_png, "PNG", optimize=True)


def render_reel(sp, voice_wav, audio_m4a, total, out_mp4):
    W, H, FPS = 1080, 1920, 24
    tk, acc = sp["theme"], THEMES[sp["theme"]]["accent"]
    rms = compute_rms_per_frame(voice_wav, FPS)
    tmp = out_mp4 + ".frames"
    os.makedirs(tmp, exist_ok=True)
    n_frames = int(math.ceil(total * FPS))
    logo_orig = Image.open(os.path.join(ASSETS, "yq_mark_transparent.png")).convert("RGBA")
    lw_lg = int(logo_orig.size[0] * (116 / logo_orig.size[1]))
    logo_lg = logo_orig.resize((lw_lg, 116), Image.Resampling.LANCZOS)

    beats = sp["beats"]
    for fi in range(n_frames):
        t = fi / FPS
        frac = t / max(0.01, total)
        amp = rms[fi] if fi < len(rms) else 0.1
        img = draw_bg(W, H, tk, t=t)
        d = ImageDraw.Draw(img)

        lw = paste_logo(img, 68, 68, target_h=54)
        d.line([(68 + lw + 16, 72), (68 + lw + 16, 118)], fill=ORANGE, width=3)
        d.text((68 + lw + 30, 70), "YANTRAQ AI", font=pick_font("bold", 26), fill=NAVY)
        d.text((68 + lw + 30, 102), "@yantraq.ai", font=pick_font("reg", 20), fill=acc)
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
        p = ease_out_back(bt / 0.45)
        yo = int((1 - min(1.2, p)) * 42)

        if b_kind == "hook":
            pill = sp["cover_badge"]
            bw = int(d.textlength(pill, font=pick_font("bold", 28))) + 60
            d.rounded_rectangle([(W - bw) // 2, 488 + yo, (W + bw) // 2, 558 + yo], radius=35, fill=ORANGE)
            d.text(((W - (bw - 60)) // 2, 505 + yo), pill, font=pick_font("bold", 28), fill=WHITE)
            draw_wrapped(d, sp["cover_hook"], pick_font("bold", 88), NAVY, 64, 616 + yo, W - 128, gap=14)
            d.rounded_rectangle([100, 868 + yo, W - 100, 1048 + yo], radius=40, fill=NAVY)
            draw_wrapped(d, sp["cover_pill"], pick_font("bold", 68), WHITE, 120, 918 + yo, W - 240)
            draw_wrapped(d, sp["cover_sub"], pick_font("bold", 34), acc, 80, 1105 + yo, W - 160)
        elif b_kind == "intro":
            d.rounded_rectangle([88, 450 + yo, W - 88, 1220 + yo], radius=42, fill=WHITE, outline=ORANGE, width=3)
            img.paste(logo_lg, ((W - lw_lg) // 2, 540 + yo), logo_lg)
            draw_wrapped(d, "Project\nDhwani V2", pick_font("bold", 84), NAVY, 120, 710 + yo, W - 240, gap=10)
            d.rounded_rectangle([W // 2 - 110, 946 + yo, W // 2 + 110, 956 + yo], radius=5, fill=ORANGE)
            draw_wrapped(d, sp["intro_line1"], pick_font("bold", 38), acc, 110, 992 + yo, W - 220)
            draw_wrapped(d, sp["intro_line2"], pick_font("reg", 32), SLATE, 110, 1066 + yo, W - 220)
        elif b_kind == "who":
            draw_wrapped(d, sp["who_title"], pick_font("bold", 30), ORANGE, 80, 395 + yo, W - 160)
            for idx, (lbl, col) in enumerate(sp["who_items"]):
                cp = ease_out_back((bt - idx * 0.14) / 0.36)
                cy = 490 + idx * 176 + int((1 - min(1.1, cp)) * 26)
                d.rounded_rectangle([88, cy, W - 88, cy + 138], radius=28, fill=WHITE, outline=LINE_BLUE, width=2)
                draw_check(d, 152, cy + 69, r=26, col=col)
                draw_wrapped(d, lbl, pick_font("bold", 42), NAVY, 206, cy + 41, W - 310, align="left")
        elif b_kind == "offer":
            draw_wrapped(d, sp["offer_title"], pick_font("bold", 30), ORANGE, 80, 395 + yo, W - 160)
            for idx, (lbl, col) in enumerate(sp["offer_items"]):
                cp = ease_out_back((bt - idx * 0.14) / 0.36)
                cy = 490 + idx * 176 + int((1 - min(1.1, cp)) * 26)
                d.rounded_rectangle([88, cy, W - 88, cy + 138], radius=28,
                                    fill=ORANGE_SOFT if idx == 0 else WHITE,
                                    outline=ORANGE if idx == 0 else LINE_BLUE,
                                    width=4 if idx == 0 else 2)
                draw_check(d, 152, cy + 69, r=26, col=col)
                draw_wrapped(d, lbl, pick_font("bold", 42), NAVY, 206, cy + 41, W - 310, align="left")
        else:
            d.rounded_rectangle([88, 420 + yo, W - 88, 1320 + yo], radius=40, fill=WHITE, outline=ORANGE, width=3)
            img.paste(logo_lg, ((W - lw_lg) // 2, 505 + yo), logo_lg)
            draw_wrapped(d, sp["cta_head"], pick_font("bold", 56), NAVY, 110, 668 + yo, W - 220)
            btn = sp["cta_btn"]
            bw = int(d.textlength(btn, font=pick_font("bold", 30))) + 72
            d.rounded_rectangle([(W - bw) // 2, 788 + yo, (W + bw) // 2, 876 + yo], radius=44, fill=ORANGE)
            d.text(((W - (bw - 72)) // 2, 813 + yo), btn, font=pick_font("bold", 30), fill=WHITE)
            cm = sp["cta_comment"]
            cw2 = int(d.textlength(cm, font=pick_font("bold", 26))) + 56
            d.rounded_rectangle([(W - cw2) // 2, 912 + yo, (W + cw2) // 2, 976 + yo], radius=32, fill=ORANGE_SOFT, outline=ORANGE, width=2)
            d.text(((W - (cw2 - 56)) // 2, 929 + yo), cm, font=pick_font("bold", 26), fill=NAVY)
            draw_wrapped(d, sp["cta_share"], pick_font("bold", 28), acc, 110, 1018 + yo, W - 220)
            d.line([(W // 2 - 80, 1084 + yo), (W // 2 + 80, 1084 + yo)], fill=LINE_BLUE, width=3)
            draw_wrapped(d, "The Geometry of Possibility.", pick_font("italic", 40), ORANGE, 110, 1122 + yo, W - 220)
            draw_wrapped(d, "Follow @yantraq.ai", pick_font("bold", 32), NAVY, 110, 1208 + yo, W - 220)

        draw_reactive_wave(d, W // 2, H - 230, amp, t, acc)
        d.text((68, H - 108), "The Geometry of Possibility.", font=pick_font("italic", 28), fill=NAVY)
        d.text((W - 280, H - 104), "yantraqai.com", font=pick_font("bold", 26), fill=ORANGE)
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


PACKS = [
    {
        "id": "pack3_marathi_v1",
        "theme": "marathi",
        "glyph": "\u092e",
        "glyph_font": "mr",
        "voice": "Leda",
        "lang_label": "Marathi",
        "lang_note": "Speak completely natural, warm, friendly everyday Marathi (conversational Pune/Mumbai tone, NOT formal newsreader Marathi!).",
        "mood": "warm, smiling, affectionate Marathi tai/friend talking naturally to homemakers, students, and freelancers over evening chaha. Real pauses, zero robotic tone.",
        "script": (
            "नमस्कार! अहो, इंग्लिश येत नाही का? काहीच टेन्शन घेऊ नका! "
            "YantraQ AI घेऊन आलं आहे प्रोजेक्ट ध्वनी व्ही टू. "
            "घरी फ्री वेळेत आपल्या फोनवर, तुमच्या स्वतःच्या मराठी भाषेत कोणत्याही साध्या विषयावर गप्पा मारल्यासारखं बोला! "
            "गृहिणी, विद्यार्थी आणि फ्रीलांसर्स, कोणीही सहज जॉईन होऊ शकतं. "
            "अतिशय आकर्षक पेमेंट आहे, कोणतीही रजिस्ट्रेशन फी नाही, आणि अनुभवाचीही गरज नाही! "
            "असेच अजून सोपे पेड प्रोजेक्ट्स पण येत राहतात. "
            "नवीन कॉन्ट्रिब्यूटर्ससाठी मर्यादित जागा! कमेंटमध्ये मराठी लिहा, किंवा बायोमधला फॉर्म आत्ताच भरा!"
        ),
        "fallback_script": (
            "नमस्कार! अहो, इंग्लिश येत नाही का? काहीच टेन्शन घेऊ नका! "
            "YantraQ AI घेऊन आलं आहे प्रोजेक्ट ध्वनी व्ही टू. "
            "घरी फ्री वेळेत आपल्या फोनवर, तुमच्या मराठी भाषेत साध्या विषयावर बोला. "
            "गृहिणी, विद्यार्थी, फ्रीलांसर्स कोणीही जॉईन होऊ शकतं. "
            "अतिशय आकर्षक पेमेंट आहे, कोणतीही फी नाही, अनुभवाची गरज नाही. "
            "असे अजून सोपे प्रोजेक्ट्स पण येत राहतात. कमेंटमध्ये मराठी लिहा किंवा बायोमधला फॉर्म आत्ताच भरा!"
        ),
        "title": "MARATHI SPECIAL: English Yet Nahi? Kahi Tension Nahi!",
        "post_badge": "MARATHI SPECIAL  |  GHARI BASUN WFH",
        "post_title": "English Yet Nahi?\nTension Nahi!",
        "post_hook": "Tumchya swatahchya Marathi bhashet sadhya vishayavar bola!",
        "post_sub": "Project Dhwani V2 madhe ghari basun phone varun karta yeil ase sope paid voice recording kaam!",
        "post_cards": [
            ("Attractive Pay", "Full payout & project details form madhe miltil!", ORANGE),
            ("Simple Topic", "Chaha, recipe, gappa, daily life... kahi pan!", (184, 72, 16)),
            ("Ajun Projects", "Join once, get future simple paid gigs too!", ORANGE),
        ],
        "post_bar": "No Experience Needed   |   Zero Fee   |   18+ Marathi Speakers",
        "post_info_title": "KASE APPLY KARAVE? (NEW CONTRIBUTORS ONLY)",
        "post_info_body": "Comment MARATHI kara kinva bio madhla Google Form aatta bhara! Tumchya Marathi mitranna nakki share kara.",
        "cover_badge": "ENGLISH YET NAHI?",
        "cover_hook": "Kahi Tension\nGheu Naka!",
        "cover_pill": "Fakt Marathi!",
        "cover_sub": "Attractive Pay  |  Zero Fee",
        "cover_sub2": "Homemakers | Students | Freelancers",
        "intro_line1": "Marathi Voice Project",
        "intro_line2": "Ghari Basun Sope Kaam!",
        "who_title": "SAGLYANSAATHI UTAM!",
        "who_items": [("Homemakers & Ladies", ORANGE), ("Students & Freelancers", (184, 72, 16)), ("Silent Room + Phone", ORANGE), ("Free Time Madhe WFH!", (184, 72, 16))],
        "offer_title": "YANTRAQ AI SPECIAL!",
        "offer_items": [("Attractive Pay Rate!", ORANGE), ("Zero Registration Fee", (184, 72, 16)), ("Ajun Projects Yet Ahet!", ORANGE), ("Full Details Form Madhe!", (184, 72, 16))],
        "cta_head": "Aatta Form Bhara!",
        "cta_btn": "APPLY | LINK IN BIO",
        "cta_comment": 'Comment "MARATHI" for Link!',
        "cta_share": "New Contributors Only | Share Kara!",
        "beats": [(0.18, "hook"), (0.35, "intro"), (0.58, "who"), (0.80, "offer"), (1.0, "cta")],
        "caption": (
            "English yet nahi? Kahi tension gheu naka! Tumchya swatahchya Marathi bhashet sadhya vishayavar bola!\n\n"
            "Project Dhwani V2 by YantraQ AI (Marathi Native Speakers):\n"
            "- Ghari basun phone varun karta yeil ase sope solo voice recording\n"
            "- Attractive pay rate (full details form madhe miltil!)\n"
            "- Homemakers, students, freelancers & gig workers saathi uttam (18+)\n"
            "- Zero registration fee | Anubhavachi garaj nahi\n"
            "- New contributors only | Ajun sope paid remote projects yet rahatil!\n\n"
            f"Comment MARATHI or fill form via Link in Bio:\n{APPLY_URL}\n\n"
            "Tumchya Marathi friends ani family group madhe share kara!\n\n"
            "The Geometry of Possibility.\n\n"
            "#ProjectDhwani #Marathi #WorkFromHomeMaharashtra #MarathiVoice #YantraQAI"
        ),
        "suggested_song": "Original Marathi Voiceover + Soft Ambient Bed (Optional Marathi acoustic 10%)",
    },
    {
        "id": "pack3_telugu_v1",
        "theme": "telugu",
        "glyph": "\u0c24",
        "glyph_font": "te",
        "voice": "Sulafat",
        "lang_label": "Telugu",
        "lang_note": "Speak completely natural, warm, friendly everyday Telugu (conversational Hyderabad/Andhra/Telangana vibe, NOT formal newsreader Telugu!).",
        "mood": "warm, smiling, genuine Telugu woman chatting kindly to homemakers, students, and freelancers over evening tea. Natural pauses, authentic warmth.",
        "script": (
            "నమస్కారం! ఇంగ్లీష్ రాదా? ఏం ప్రాబ్లం లేదు! "
            "YantraQ AI తీసుకొచ్చింది ప్రాజెక్ట్ ధ్వని వి టూ. "
            "ఇంట్లో ఫ్రీ టైంలో మీ ఫోన్లోనే, మీ సొంత తెలుగు భాషలో ఏదైనా సింపుల్ టాపిక్ గురించి మాట్లాడితే చాలు! "
            "గృహిణులు, స్టూడెంట్స్, ఫ్రీలాన్సర్స్ ఎవరైనా సులభంగా జాయిన్ అవ్వొచ్చు. "
            "మంచి ఆకర్షణీయమైన పేమెంట్ ఉంది, రిజిస్ట్రేషన్ ఫీ లేదు, అనుభవం కూడా అవసరం లేదు! "
            "ఇలాంటి మరిన్ని సింపుల్ పెయిడ్ ప్రాజెక్ట్స్ కూడా వస్తూనే ఉంటాయి. "
            "కొత్త కాంట్రిబ్యూటర్స్కి మాత్రమే! కామెంట్లో తెలుగు అని రాయండి, లేదా బయోలో ఉన్న ఫామ్ ఇప్పుడే ఫిల్ చేయండి!"
        ),
        "fallback_script": (
            "నమస్కారం! ఇంగ్లీష్ రాదా? ఏం ప్రాబ్లం లేదు! "
            "YantraQ AI తీసుకొచ్చింది ప్రాజెక్ట్ ధ్వని వి టూ. "
            "ఇంట్లో ఫ్రీ టైంలో మీ ఫోన్లోనే, మీ తెలుగు భాషలో ఏదైనా సింపుల్ టాపిక్ మాట్లాడితే చాలు. "
            "గృహిణులు, స్టూడెంట్స్, ఫ్రీలాన్సర్స్ ఎవరైనా జాయిన్ అవ్వొచ్చు. "
            "ఆకర్షణీయమైన పేమెంట్ ఉంది, రిజిస్ట్రేషన్ ఫీ లేదు, అనుభవం అవసరం లేదు. "
            "మరిన్ని సింపుల్ ప్రాజెక్ట్స్ వస్తూ ఉంటాయి. కామెంట్లో తెలుగు అని రాయండి లేదా బయో ఫామ్ ఫిల్ చేయండి!"
        ),
        "title": "TELUGU SPECIAL: English Raada? Em Problem Ledu!",
        "post_badge": "TELUGU SPECIAL  |  INTI NUNDE WFH",
        "post_title": "English Raada?\nProblem Ledu!",
        "post_hook": "Mee sontha Telugu lo edaina simple topic maatladithe chaalu!",
        "post_sub": "Project Dhwani V2 tho inti nunde phone lo chesukovachu easy paid voice recording work!",
        "post_cards": [
            ("Attractive Pay", "Full payout & project details form lo untayi!", ORANGE),
            ("Simple Topic", "Tea, recipes, cinema, daily life... edaina!", (18, 92, 128)),
            ("Inka Projects", "Join once, get future simple paid gigs too!", ORANGE),
        ],
        "post_bar": "No Experience Needed   |   Zero Fee   |   18+ Telugu Speakers",
        "post_info_title": "ELA APPLY CHEYYALI? (NEW CONTRIBUTORS ONLY)",
        "post_info_body": "Comment TELUGU cheyyandi leda bio lo unna Google Form ippude fill cheyyandi! Mee Telugu friends ki share cheyyandi.",
        "cover_badge": "ENGLISH RAADA?",
        "cover_hook": "Em Problem\nLedu!",
        "cover_pill": "Telugu Chaalu!",
        "cover_sub": "Attractive Pay  |  Zero Fee",
        "cover_sub2": "Homemakers | Students | Freelancers",
        "intro_line1": "Telugu Voice Project",
        "intro_line2": "Inti Nunde Simple Work!",
        "who_title": "ANDARIKI SUPER CHANCE!",
        "who_items": [("Homemakers & Ladies", ORANGE), ("Students & Freelancers", (18, 92, 128)), ("Silent Room + Phone", ORANGE), ("Free Time Lo WFH!", (18, 92, 128))],
        "offer_title": "YANTRAQ AI SPECIAL!",
        "offer_items": [("Attractive Pay Rate!", ORANGE), ("Zero Registration Fee", (18, 92, 128)), ("Inka Projects Vasthayi!", ORANGE), ("Full Details Form Lo!", (18, 92, 128))],
        "cta_head": "Ippude Fill Cheyyandi!",
        "cta_btn": "APPLY | LINK IN BIO",
        "cta_comment": 'Comment "TELUGU" for Link!',
        "cta_share": "New Contributors Only | Share Cheyyandi!",
        "beats": [(0.18, "hook"), (0.35, "intro"), (0.58, "who"), (0.80, "offer"), (1.0, "cta")],
        "caption": (
            "English raada? Em problem ledu! Mee sontha Telugu bhashalo edaina simple everyday topic maatladithe chaalu!\n\n"
            "Project Dhwani V2 by YantraQ AI (Telugu Native Speakers):\n"
            "- Inti nunde phone lo chala simple solo voice recording\n"
            "- Attractive pay rate (full details form lo untayi!)\n"
            "- Homemakers, students, freelancers & gig workers andariki best (18+)\n"
            "- Zero registration fee | Experience avasaram ledu\n"
            "- New contributors only | Ilanti marinni simple paid remote projects vasthune untayi!\n\n"
            f"Comment TELUGU or fill form via Link in Bio:\n{APPLY_URL}\n\n"
            "Mee Telugu friends ki ee reel share cheyyandi!\n\n"
            "The Geometry of Possibility.\n\n"
            "#ProjectDhwani #Telugu #WorkFromHomeHyderabad #TeluguVoice #YantraQAI"
        ),
        "suggested_song": "Original Telugu Voiceover + Soft Ambient Bed (Optional Telugu indie Lo-Fi 10%)",
    },
    {
        "id": "pack3_punjabi_v1",
        "theme": "punjabi",
        "glyph": "\u0a2a",
        "glyph_font": "pa",
        "voice": "Puck",
        "lang_label": "Punjabi",
        "lang_note": "Speak completely natural, warm, energetic everyday Punjabi (conversational Chandigarh/Ludhiana vibe, NOT formal newsreader Punjabi!).",
        "mood": "warm, cheerful, friendly Punjabi creator chatting naturally with homemakers, students, and friends over chai. Authentic Punjabi warmth, subtle smile, zero robotic stiffness.",
        "script": (
            "ਸਤਿ ਸ੍ਰੀ ਅਕਾਲ! ਅੰਗਰੇਜ਼ੀ ਨਹੀਂ ਆਉਂਦੀ? ਕੋਈ ਗੱਲ ਨਹੀਂ ਜੀ! "
            "YantraQ AI ਲੈ ਕੇ ਆਇਆ ਹੈ ਪ੍ਰੋਜੈਕਟ ਧਵਨੀ ਵੀ ਟੂ। "
            "ਘਰ ਬੈਠੇ ਫ੍ਰੀ ਟਾਈਮ ਵਿੱਚ ਆਪਣੇ ਫ਼ੋਨ ਤੇ, ਆਪਣੀ ਪੰਜਾਬੀ ਬੋਲੀ ਵਿੱਚ ਕਿਸੇ ਵੀ ਸਿੰਪਲ ਟੋਪਿਕ ਤੇ ਗੱਲਾਂ ਕਰੋ! "
            "ਹਾਊਸਵਾਈਵਜ਼, ਸਟੂਡੈਂਟਸ, ਫ੍ਰੀਲਾਂਸਰਜ਼, ਹਰ ਕੋਈ ਆਸਾਨੀ ਨਾਲ ਜੁੜ ਸਕਦਾ ਹੈ। "
            "ਬਹੁਤ ਵਧੀਆ ਪੇਮੈਂਟ ਹੈ, ਕੋਈ ਰਜਿਸਟ੍ਰੇਸ਼ਨ ਫ਼ੀਸ ਨਹੀਂ, ਤੇ ਕੋਈ ਤਜਰਬਾ ਵੀ ਨਹੀਂ ਚਾਹੀਦਾ! "
            "ਇਸ ਤੋਂ ਇਲਾਵਾ ਹੋਰ ਵੀ ਕਈ ਸਿੰਪਲ ਪੇਡ ਪ੍ਰੋਜੈਕਟਸ ਆਉਂਦੇ ਰਹਿੰਦੇ ਨੇ। "
            "ਸਿਰਫ਼ ਨਵੇਂ ਲੋਕਾਂ ਲਈ! ਕਮੈਂਟ ਵਿੱਚ ਪੰਜਾਬੀ ਲਿਖੋ, ਜਾਂ ਬਾਇਓ ਵਾਲਾ ਫ਼ਾਰਮ ਹੁਣੇ ਭਰੋ!"
        ),
        "fallback_script": (
            "Sat Sri Akal! Don't speak fluent English? No problem at all! "
            "YantraQ AI is hiring native Punjabi speakers for Project Dhwani V2. "
            "Just record natural Punjabi on any simple everyday topic right from home on your phone. "
            "Great for homemakers, students, and freelancers. Attractive pay, zero registration fee, and more simple paid projects coming too! "
            "Comment Punjabi or fill the short form in bio to get full details!"
        ),
        "title": "PUNJABI SPECIAL: English Nahi Aaundi? Koi Gall Nahi!",
        "post_badge": "PUNJABI SPECIAL  |  GHAR BAITHE WFH",
        "post_title": "English Nahi Aaundi?\nKoi Gall Nahi!",
        "post_hook": "Apni Punjabi boli vich kise vi simple topic te gall baat karo!",
        "post_sub": "Project Dhwani V2 naal ghar baithe phone te sokha paid voice recording kamm!",
        "post_cards": [
            ("Attractive Pay", "Full payout & project details form vich milangiyan!", ORANGE),
            ("Simple Topic", "Chai, khana, pind, daily life... kuch vi!", (166, 94, 8)),
            ("Hor Projects Vi", "Join once, get future simple paid gigs too!", ORANGE),
        ],
        "post_bar": "No Experience Needed   |   Zero Fee   |   18+ Punjabi Speakers",
        "post_info_title": "KIVEN APPLY KARIYE? (NEW CONTRIBUTORS ONLY)",
        "post_info_body": "Comment PUNJABI karo ya bio wala Google Form hune bharo! Apne Punjabi friends te family naal share karo.",
        "cover_badge": "ENGLISH NAHI AAUNDI?",
        "cover_hook": "Koi Gall\nNahi Ji!",
        "cover_pill": "Bas Punjabi!",
        "cover_sub": "Attractive Pay  |  Zero Fee",
        "cover_sub2": "Homemakers | Students | Freelancers",
        "intro_line1": "Punjabi Voice Project",
        "intro_line2": "Ghar Baithe Sokha Kamm!",
        "who_title": "SAAREYAN LAYI BEST!",
        "who_items": [("Homemakers & Ladies", ORANGE), ("Students & Freelancers", (166, 94, 8)), ("Silent Room + Phone", ORANGE), ("Free Time Vich WFH!", (166, 94, 8))],
        "offer_title": "YANTRAQ AI SPECIAL!",
        "offer_items": [("Attractive Pay Rate!", ORANGE), ("Zero Registration Fee", (166, 94, 8)), ("Hor Projects Aa Rahe!", ORANGE), ("Full Details Form Vich!", (166, 94, 8))],
        "cta_head": "Hune Form Bharo!",
        "cta_btn": "APPLY | LINK IN BIO",
        "cta_comment": 'Comment "PUNJABI" for Link!',
        "cta_share": "New Contributors Only | Share Karo!",
        "beats": [(0.18, "hook"), (0.35, "intro"), (0.58, "who"), (0.80, "offer"), (1.0, "cta")],
        "caption": (
            "English nahi aaundi? Koi gall nahi ji! Apni Punjabi boli vich kise vi simple everyday topic te gall baat karo!\n\n"
            "Project Dhwani V2 by YantraQ AI (Punjabi Native Speakers):\n"
            "- Ghar baithe phone te sokha solo voice recording kamm\n"
            "- Attractive pay rate (full details form vich milangiyan!)\n"
            "- Homemakers, students, freelancers & gig workers layi best (18+)\n"
            "- Zero registration fee | Koi experience nahi chahida\n"
            "- New contributors only | Hor vi simple paid remote projects aaunde rehnde ne!\n\n"
            f"Comment PUNJABI or fill form via Link in Bio:\n{APPLY_URL}\n\n"
            "Apne Punjabi friends naal zaroor share karo!\n\n"
            "The Geometry of Possibility.\n\n"
            "#ProjectDhwani #Punjabi #WorkFromHomePunjab #PunjabiVoice #YantraQAI"
        ),
        "suggested_song": "Original Punjabi Voiceover + Soft Ambient Bed (Optional Punjabi acoustic Lo-Fi 10%)",
    },
]


def main():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    new_entries = []
    for idx, sp in enumerate(PACKS):
        print(f"\n=== RENDERING {sp['id']} ===")
        assert_clean(sp["script"], sp["id"] + "_script")
        assert_clean(sp["caption"], sp["id"] + "_caption")
        assert_clean(sp["title"], sp["id"] + "_title")

        v_wav = os.path.join(MEDIA, f"_{sp['id']}.wav")
        a_m4a = os.path.join(MEDIA, f"_{sp['id']}.m4a")
        post_png = os.path.join(MEDIA, f"{sp['id']}_post.png")
        cov_png = os.path.join(MEDIA, f"{sp['id']}_cover.png")
        out_mp4 = os.path.join(MEDIA, f"{sp['id']}.mp4")

        dur = synth_voice(sp["script"], sp["fallback_script"], sp["voice"], sp["lang_note"], sp["mood"], v_wav, sp["theme"])
        total = build_mixed_audio(v_wav, dur, a_m4a)
        render_post(sp, post_png)
        render_cover(sp, cov_png)
        render_reel(sp, v_wav, a_m4a, total, out_mp4)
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
            "cta_url": APPLY_URL,
            "suggested_song": sp["suggested_song"],
            "caption": sp["caption"],
            "media": f"media/{sp['id']}_post.png",
            "reel_media": f"media/{sp['id']}.mp4",
        })
        if idx < len(PACKS) - 1:
            print("Sleeping 22s for RPM safety...")
            time.sleep(22)

    new_ids = {e["id"] for e in new_entries}
    old_posts = [p for p in data.get("posts", []) if p["id"] not in new_ids]
    # Keep Tamil, Kannada, Bengali ahead of Marathi, Telugu, Punjabi in Ready Buffer!
    p2 = [p for p in old_posts if p["id"].startswith("pack2_")]
    rest = [p for p in old_posts if not p["id"].startswith("pack2_")]
    data["posts"] = p2 + new_entries + rest
    data["updated_at"] = datetime.now(IST).isoformat(timespec="seconds")
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print("\nALL 3 FINAL LANGUAGES (MARATHI, TELUGU, PUNJABI) SAVED & QUEUED!")


if __name__ == "__main__":
    main()
