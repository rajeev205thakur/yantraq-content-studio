"""YantraQ AI Final 3-Pack Studio Renderer (Google Gemini 2.5 Flash Preview TTS).
Generates 3 upgraded dynamic motion-graphic Reels (with REAL audio-reactive waveforms!),
3 grid-safe covers, and 3 crisp Feed Posts (1080x1350), strictly ZERO exact prices:
  1. All-8 Languages Master (English, Voice: Orus)
  2. Gujarati Homemaker Special (Gujarati, Voice: Leda)
  3. Malayalam Special (Malayalam, Voice: Aoede)
"""
import array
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
    "master": {
        "top": (255, 255, 255), "mid": (223, 235, 250), "low": (188, 210, 237),
        "wave": (166, 192, 226, 138), "accent": ROYAL,
    },
    "gujarati": {
        "top": (255, 251, 244), "mid": (255, 238, 219), "low": (204, 220, 240),
        "wave": (176, 196, 224, 135), "accent": ROYAL,
    },
    "malayalam": {
        "top": (245, 253, 251), "mid": (214, 239, 236), "low": (180, 214, 228),
        "wave": (132, 186, 196, 138), "accent": (14, 102, 112),
    },
}

LANGS_ALL = ["Marathi", "Tamil", "Telugu", "Kannada", "Bengali", "Malayalam", "Punjabi", "Gujarati"]
URGENT_SET = {"Malayalam", "Tamil", "Gujarati", "Kannada", "Bengali"}

PRON_GUIDE = (
    "CRITICAL PRONUNCIATION FOR 'YantraQ AI':\n"
    "- Say 'YantraQ AI' smoothly and proudly as 'YUN-truh-Q A-I' (first word rhymes with Sanskrit 'Yantra', "
    "crisp letter 'Q', then clear 'A' and 'I'). NEVER say 'Yantra-kay', 'Yantr-cue', or 'EntraQ'.\n"
)


def pick_font(kind, size):
    paths = {
        "bold": [
            "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
            r"C:\Windows\Fonts\segoeuib.ttf",
        ],
        "reg": [
            "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
            r"C:\Windows\Fonts\segoeui.ttf",
        ],
        "italic": [
            "/usr/share/fonts/truetype/noto/NotoSerif-Italic.ttf",
            "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf",
            r"C:\Windows\Fonts\georgiai.ttf",
        ],
        "gu": [
            "/usr/share/fonts/truetype/noto/NotoSansGujarati-Bold.ttf",
            r"C:\Windows\Fonts\Nirmala.ttc",
        ],
        "ml": [
            "/usr/share/fonts/truetype/noto/NotoSansMalayalam-Bold.ttf",
            r"C:\Windows\Fonts\Nirmala.ttc",
        ],
    }
    for p in paths.get(kind, paths["reg"]):
        if os.path.isfile(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def assert_clean(txt, label):
    for bad in ("1500", "1,500", "750", "\u2014", "\u2013"):
        assert bad not in txt, f"BANNED '{bad}' in {label}!"


def ease_out_back(x):
    x = max(0.0, min(1.0, x))
    c1 = 1.4
    c3 = c1 + 1
    return 1 + c3 * ((x - 1) ** 3) + c1 * ((x - 1) ** 2)


def draw_bg(w, h, theme_key, t=0.0):
    th = THEMES[theme_key]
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

    # Warm sunrise AI orb
    ox = int(w * (0.83 + 0.04 * math.sin(t * 0.45)))
    oy = int(h * (0.19 + 0.025 * math.cos(t * 0.5)))
    for rad in range(380, 40, -38):
        od.ellipse([ox - rad, oy - rad, ox + rad, oy + rad], fill=ORANGE + (max(1, int(15 * (1 - rad / 400))),))

    # Secondary cool orb
    ox2, oy2 = int(w * 0.14), int(h * 0.72)
    for rad in range(320, 40, -40):
        od.ellipse([ox2 - rad, oy2 - rad, ox2 + rad, oy2 + rad], fill=th["accent"] + (max(1, int(11 * (1 - rad / 340))),))

    # Rotating dual-orbital brand geometry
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

    # Floating micro-particles
    for pi in range(10):
        px = int((w * ((pi * 0.19 + 0.08) % 0.92)) + math.sin(t * 0.7 + pi) * 16)
        py = int((h * ((pi * 0.17 + 0.12) % 0.76)) + math.cos(t * 0.6 + pi * 1.4) * 18)
        od.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(ORANGE if pi % 2 == 0 else th["accent"]) + (72,))

    # Flowing crest waves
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
        sr = wf.getframerate()
        nch = wf.getnchannels()
        nframes = wf.getnframes()
        raw = wf.readframes(nframes)
    samples = array.array("h")
    samples.frombytes(raw)
    step = max(1, int((sr / fps) * nch))
    rms = []
    for i in range(0, len(samples), step):
        chunk = samples[i:i + step]
        if not chunk:
            break
        s = sum(v * v for v in chunk[::max(1, nch * 4)])
        cnt = max(1, len(chunk[::max(1, nch * 4)]))
        rms.append(math.sqrt(s / cnt) / 14000.0)
    mx = max(rms) if rms else 1.0
    if mx > 0:
        rms = [min(1.0, v / (mx * 0.72)) for v in rms]
    return rms


def gemini_tts(text, voice, lang_note, mood, out_wav):
    assert GEMINI_KEY, "GEMINI_API_KEY missing!"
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
    last_err = None
    for attempt in range(5):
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
            af = (
                "highpass=f=80,equalizer=f=220:width_type=q:w=1.2:g=1.6,"
                "equalizer=f=3400:width_type=q:w=1.4:g=1.5,"
                "acompressor=threshold=-20dB:ratio=2.2:attack=15:release=150"
            )
            subprocess.run([
                "ffmpeg", "-y", "-f", "s16le", "-ar", "24000", "-ac", "1",
                "-i", tmp_pcm, "-af", af, "-ar", "48000", "-ac", "2", out_wav
            ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            os.remove(tmp_pcm)
            r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", out_wav],
                               capture_output=True, text=True, check=True)
            dur = float(json.loads(r.stdout)["format"]["duration"])
            print(f"[TTS OK] voice={voice} dur={dur:.2f}s")
            return dur
        except Exception as e:
            last_err = e
            wait_s = 12 * (attempt + 1)
            print(f"[TTS RETRY {attempt+1}] {voice}: {e} (sleeping {wait_s}s)")
            time.sleep(wait_s)
    raise last_err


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


def render_post(spec, out_png):
    W, H = 1080, 1350
    tk = spec["theme"]
    acc = THEMES[tk]["accent"]
    img = draw_bg(W, H, tk, t=0.6)
    d = ImageDraw.Draw(img)

    lw = paste_logo(img, 64, 50, target_h=52)
    d.line([(64 + lw + 16, 54), (64 + lw + 16, 98)], fill=ORANGE, width=3)
    d.text((64 + lw + 30, 52), "YANTRAQ AI", font=pick_font("bold", 27), fill=NAVY)
    d.text((64 + lw + 30, 86), "PRIVATE LIMITED", font=pick_font("reg", 14), fill=SLATE)
    d.rounded_rectangle([W - 246, 58, W - 64, 100], radius=21, fill=WHITE, outline=LINE_BLUE, width=2)
    d.text((W - 218, 66), "@yantraq.ai", font=pick_font("bold", 21), fill=acc)

    if spec.get("glyph"):
        bx0, by0, bx1, by1 = 716, 174, 1000, 424
        d.rounded_rectangle([bx0, by0, bx1, by1], radius=46, fill=WHITE, outline=ORANGE, width=3)
        gf = pick_font(spec["glyph_font"], 134)
        gb = d.textbbox((0, 0), spec["glyph"], font=gf)
        d.text(((bx0 + bx1 - (gb[2] - gb[0])) // 2 - gb[0], (by0 + by1 - (gb[3] - gb[1])) // 2 - gb[1] - 6),
               spec["glyph"], font=gf, fill=NAVY)
        pf = pick_font("bold", 20)
        pw = int(d.textlength(spec["post_badge"], font=pf)) + 40
        d.rounded_rectangle([64, 172, 64 + pw, 220], radius=24, fill=ORANGE)
        d.text((84, 183), spec["post_badge"], font=pf, fill=WHITE)
        draw_wrapped(d, spec["post_title"], pick_font("bold", 70), NAVY, 64, 248, 628, gap=10, align="left")
        d.line([(64, 430), (420, 430)], fill=ORANGE, width=6)
        draw_wrapped(d, spec["post_hook"], pick_font("italic", 33), acc, 64, 462, W - 128, gap=10, align="left")
        draw_wrapped(d, spec["post_sub"], pick_font("reg", 26), SLATE, 64, 548, W - 128, gap=10, align="left")
        card_y = 668
    else:
        pf = pick_font("bold", 21)
        pw = int(d.textlength(spec["post_badge"], font=pf)) + 44
        d.rounded_rectangle([(W - pw) // 2, 152, (W + pw) // 2, 200], radius=24, fill=ORANGE)
        d.text(((W - (pw - 44)) // 2, 163), spec["post_badge"], font=pf, fill=WHITE)
        draw_wrapped(d, spec["post_title"], pick_font("bold", 64), NAVY, 60, 224, W - 120, gap=10)
        draw_wrapped(d, spec["post_hook"], pick_font("bold", 27), acc, 60, 398, W - 120)
        gw = (W - 128 - 36) // 4
        for i, nm in enumerate(LANGS_ALL):
            r, c = i // 4, i % 4
            x0, y0 = 64 + c * (gw + 12), 468 + r * 76
            urg = nm in URGENT_SET
            d.rounded_rectangle([x0, y0, x0 + gw, y0 + 60], radius=18,
                                fill=ORANGE_SOFT if urg else WHITE, outline=ORANGE if urg else LINE_BLUE, width=2)
            nf = pick_font("bold", 25)
            d.text((x0 + (gw - int(d.textlength(nm, font=nf))) // 2, y0 + 14), nm, font=nf, fill=NAVY)
        card_y = 656

    cw = (W - 128 - 32) // 3
    for i, (h1, h2, col) in enumerate(spec["post_cards"]):
        x0 = 64 + i * (cw + 16)
        d.rounded_rectangle([x0, card_y, x0 + cw, card_y + 198], radius=24, fill=WHITE, outline=LINE_BLUE, width=2)
        d.rounded_rectangle([x0 + 22, card_y + 26, x0 + 76, card_y + 36], radius=5, fill=col)
        draw_wrapped(d, h1, pick_font("bold", 24), NAVY, x0 + 22, card_y + 52, cw - 44, gap=4, align="left")
        draw_wrapped(d, h2, pick_font("reg", 19), SLATE, x0 + 22, card_y + 100, cw - 44, gap=5, align="left")

    d.rounded_rectangle([64, 892, W - 64, 970], radius=22, fill=NAVY)
    wf = pick_font("bold", 23)
    d.text(((W - int(d.textlength(spec["post_bar"], font=wf))) // 2, 916), spec["post_bar"], font=wf, fill=WHITE)

    d.rounded_rectangle([64, 998, W - 64, 1142], radius=22, fill=WHITE, outline=ORANGE, width=2)
    d.text((96, 1020), spec["post_info_title"], font=pick_font("bold", 19), fill=ORANGE)
    draw_wrapped(d, spec["post_info_body"], pick_font("reg", 22), NAVY, 96, 1054, W - 192, gap=6, align="left")

    d.line([(64, H - 130), (W - 64, H - 130)], fill=(182, 200, 224), width=2)
    d.text((64, H - 104), "The Geometry of ", font=pick_font("italic", 28), fill=NAVY)
    d.text((64 + int(d.textlength("The Geometry of ", font=pick_font("italic", 28))), H - 104),
           "Possibility.", font=pick_font("italic", 28), fill=ORANGE)
    d.text((64, H - 64), "HUMAN EXPERTISE  x  DATA  x  AI", font=pick_font("bold", 15), fill=SLATE)
    btn = spec["cta_btn"]
    bw = int(d.textlength(btn, font=pick_font("bold", 19))) + 44
    d.rounded_rectangle([W - 64 - bw, H - 104, W - 64, H - 56], radius=24, fill=ORANGE)
    d.text((W - 64 - bw + 22, H - 92), btn, font=pick_font("bold", 19), fill=WHITE)
    img.convert("RGB").save(out_png, "PNG", optimize=True)


def render_cover(spec, out_png):
    W, H = 1080, 1920
    tk = spec["theme"]
    acc = THEMES[tk]["accent"]
    img = draw_bg(W, H, tk, t=0.9)
    d = ImageDraw.Draw(img)
    lw = paste_logo(img, 74, 304, target_h=52)
    d.line([(74 + lw + 16, 308), (74 + lw + 16, 352)], fill=ORANGE, width=3)
    d.text((74 + lw + 30, 306), "YANTRAQ AI", font=pick_font("bold", 27), fill=NAVY)
    d.text((74 + lw + 30, 338), "@yantraq.ai", font=pick_font("reg", 19), fill=acc)
    pill = spec["cover_badge"]
    pw = int(d.textlength(pill, font=pick_font("bold", 24))) + 56
    d.rounded_rectangle([(W - pw) // 2, 470, (W + pw) // 2, 530], radius=30, fill=ORANGE)
    d.text(((W - (pw - 56)) // 2, 485), pill, font=pick_font("bold", 24), fill=WHITE)
    draw_wrapped(d, spec["cover_hook"], pick_font("bold", 84), NAVY, 64, 592, W - 128, gap=14)
    d.rounded_rectangle([100, 845, W - 100, 1025], radius=40, fill=NAVY)
    draw_wrapped(d, spec["cover_pill"], pick_font("bold", 70), WHITE, 120, 895, W - 240)
    draw_wrapped(d, spec["cover_sub"], pick_font("bold", 34), acc, 80, 1072, W - 160)
    draw_wrapped(d, spec["cover_sub2"], pick_font("reg", 29), SLATE, 80, 1136, W - 160)
    cta = spec["cta_btn"]
    cw = int(d.textlength(cta, font=pick_font("bold", 28))) + 68
    d.rounded_rectangle([(W - cw) // 2, 1245, (W + cw) // 2, 1320], radius=38, fill=ORANGE)
    d.text(((W - (cw - 68)) // 2, 1266), cta, font=pick_font("bold", 28), fill=WHITE)
    d.text((74, 1485), "The Geometry of ", font=pick_font("italic", 30), fill=NAVY)
    d.text((74 + int(d.textlength("The Geometry of ", font=pick_font("italic", 30))), 1485),
           "Possibility.", font=pick_font("italic", 30), fill=ORANGE)
    img.convert("RGB").save(out_png, "PNG", optimize=True)


def render_reel(spec, voice_wav, audio_m4a, total, out_mp4):
    W, H, FPS = 1080, 1920, 24
    tk = spec["theme"]
    acc = THEMES[tk]["accent"]
    rms = compute_rms_per_frame(voice_wav, FPS)
    tmp = out_mp4 + ".frames"
    os.makedirs(tmp, exist_ok=True)
    n_frames = int(math.ceil(total * FPS))
    logo_orig = Image.open(os.path.join(ASSETS, "yq_mark_transparent.png")).convert("RGBA")
    lw_lg = int(logo_orig.size[0] * (116 / logo_orig.size[1]))
    logo_lg = logo_orig.resize((lw_lg, 116), Image.Resampling.LANCZOS)

    beats = spec["beats"]  # list of (frac_end, kind)
    for fi in range(n_frames):
        t = fi / FPS
        frac = t / max(0.01, total)
        amp = rms[fi] if fi < len(rms) else 0.1
        img = draw_bg(W, H, tk, t=t)
        d = ImageDraw.Draw(img)

        # Header
        lw = paste_logo(img, 68, 68, target_h=54)
        d.line([(68 + lw + 16, 72), (68 + lw + 16, 118)], fill=ORANGE, width=3)
        d.text((68 + lw + 30, 70), "YANTRAQ AI", font=pick_font("bold", 26), fill=NAVY)
        d.text((68 + lw + 30, 102), "@yantraq.ai", font=pick_font("reg", 20), fill=acc)
        # Voice tag pill
        vt = spec["voice_tag"]
        vf = pick_font("bold", 17)
        vw = int(d.textlength(vt, font=vf)) + 28
        d.rounded_rectangle([W - 68 - vw, 74, W - 68, 114], radius=20, fill=WHITE, outline=LINE_BLUE, width=2)
        d.text((W - 68 - vw + 14, 83), vt, font=vf, fill=acc)

        # Progress bar
        d.rounded_rectangle([68, 152, W - 68, 160], radius=4, fill=(210, 224, 240))
        pw = int((W - 136) * min(1.0, frac))
        if pw > 6:
            d.rounded_rectangle([68, 152, 68 + pw, 160], radius=4, fill=ORANGE)

        # Active beat
        b_start = 0.0
        b_idx = len(beats) - 1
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
            pill = spec["cover_badge"]
            bw = int(d.textlength(pill, font=pick_font("bold", 28))) + 60
            d.rounded_rectangle([(W - bw) // 2, 488 + yo, (W + bw) // 2, 558 + yo], radius=35, fill=ORANGE)
            d.text(((W - (bw - 60)) // 2, 505 + yo), pill, font=pick_font("bold", 28), fill=WHITE)
            draw_wrapped(d, spec["cover_hook"], pick_font("bold", 88), NAVY, 64, 616 + yo, W - 128, gap=14)
            d.rounded_rectangle([100, 868 + yo, W - 100, 1048 + yo], radius=40, fill=NAVY)
            draw_wrapped(d, spec["cover_pill"], pick_font("bold", 70), WHITE, 120, 918 + yo, W - 240)
            draw_wrapped(d, spec["cover_sub"], pick_font("bold", 34), acc, 80, 1105 + yo, W - 160)

        elif b_kind == "intro":
            d.rounded_rectangle([88, 450 + yo, W - 88, 1220 + yo], radius=42, fill=WHITE, outline=ORANGE, width=3)
            img.paste(logo_lg, ((W - lw_lg) // 2, 540 + yo), logo_lg)
            draw_wrapped(d, "Project\nDhwani V2", pick_font("bold", 84), NAVY, 120, 710 + yo, W - 240, gap=10)
            d.rounded_rectangle([W // 2 - 110, 946 + yo, W // 2 + 110, 956 + yo], radius=5, fill=ORANGE)
            draw_wrapped(d, spec["intro_line1"], pick_font("bold", 38), acc, 110, 992 + yo, W - 220)
            draw_wrapped(d, spec["intro_line2"], pick_font("reg", 32), SLATE, 110, 1066 + yo, W - 220)

        elif b_kind == "langs":
            draw_wrapped(d, "8 INDIAN LANGUAGES OPEN", pick_font("bold", 30), ORANGE, 80, 345, W - 160)
            draw_wrapped(d, "Pick Your Mother Tongue", pick_font("bold", 54), NAVY, 70, 402, W - 140)
            gw = (W - 152 - 28) // 2
            active_i = int((bt / max(0.5, (beats[b_idx][0] - b_start) * total)) * 8) % 8
            for idx, nm in enumerate(LANGS_ALL):
                cp = ease_out_back((bt - idx * 0.11) / 0.34)
                r, c = idx // 2, idx % 2
                x0 = 76 + c * (gw + 28)
                y0 = 530 + r * 148 + int((1 - min(1.1, cp)) * 28)
                hl = (idx == active_i)
                urg = nm in URGENT_SET
                d.rounded_rectangle([x0, y0, x0 + gw, y0 + 112], radius=26,
                                    fill=ORANGE_SOFT if hl else WHITE,
                                    outline=ORANGE if (hl or urg) else LINE_BLUE,
                                    width=5 if hl else 2)
                nf = pick_font("bold", 42)
                d.text((x0 + (gw - int(d.textlength(nm, font=nf))) // 2, y0 + 28), nm, font=nf, fill=NAVY)
            uf = pick_font("bold", 25)
            ul = "Orange Border = Most Urgent Slots!"
            uw = int(d.textlength(ul, font=uf)) + 48
            d.rounded_rectangle([(W - uw) // 2, 1168, (W + uw) // 2, 1218], radius=25, fill=WHITE, outline=ORANGE, width=2)
            d.text(((W - (uw - 48)) // 2, 1180), ul, font=uf, fill=ORANGE)

        elif b_kind == "who":
            draw_wrapped(d, spec["who_title"], pick_font("bold", 30), ORANGE, 80, 395 + yo, W - 160)
            for idx, (lbl, col) in enumerate(spec["who_items"]):
                cp = ease_out_back((bt - idx * 0.14) / 0.36)
                cy = 490 + idx * 176 + int((1 - min(1.1, cp)) * 26)
                d.rounded_rectangle([88, cy, W - 88, cy + 138], radius=28, fill=WHITE, outline=LINE_BLUE, width=2)
                draw_check(d, 152, cy + 69, r=26, col=col)
                draw_wrapped(d, lbl, pick_font("bold", 42), NAVY, 206, cy + 41, W - 310, align="left")

        elif b_kind == "offer":
            draw_wrapped(d, spec["offer_title"], pick_font("bold", 30), ORANGE, 80, 395 + yo, W - 160)
            for idx, (lbl, col) in enumerate(spec["offer_items"]):
                cp = ease_out_back((bt - idx * 0.14) / 0.36)
                cy = 490 + idx * 176 + int((1 - min(1.1, cp)) * 26)
                d.rounded_rectangle([88, cy, W - 88, cy + 138], radius=28,
                                    fill=ORANGE_SOFT if idx == 0 else WHITE,
                                    outline=ORANGE if idx == 0 else LINE_BLUE,
                                    width=4 if idx == 0 else 2)
                draw_check(d, 152, cy + 69, r=26, col=col)
                draw_wrapped(d, lbl, pick_font("bold", 42), NAVY, 206, cy + 41, W - 310, align="left")

        else:  # cta
            d.rounded_rectangle([88, 420 + yo, W - 88, 1320 + yo], radius=40, fill=WHITE, outline=ORANGE, width=3)
            img.paste(logo_lg, ((W - lw_lg) // 2, 505 + yo), logo_lg)
            draw_wrapped(d, spec["cta_head"], pick_font("bold", 56), NAVY, 110, 668 + yo, W - 220)
            btn = spec["cta_btn"]
            bw = int(d.textlength(btn, font=pick_font("bold", 30))) + 72
            d.rounded_rectangle([(W - bw) // 2, 788 + yo, (W + bw) // 2, 876 + yo], radius=44, fill=ORANGE)
            d.text(((W - (bw - 72)) // 2, 813 + yo), btn, font=pick_font("bold", 30), fill=WHITE)
            # Comment CTA pill
            cm = spec["cta_comment"]
            cw2 = int(d.textlength(cm, font=pick_font("bold", 26))) + 56
            d.rounded_rectangle([(W - cw2) // 2, 912 + yo, (W + cw2) // 2, 976 + yo], radius=32, fill=ORANGE_SOFT, outline=ORANGE, width=2)
            d.text(((W - (cw2 - 56)) // 2, 929 + yo), cm, font=pick_font("bold", 26), fill=NAVY)
            draw_wrapped(d, spec["cta_share"], pick_font("bold", 28), acc, 110, 1018 + yo, W - 220)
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
        "id": "final_all8_orus_en",
        "theme": "master",
        "voice": "Orus",
        "voice_tag": "GEMINI: ORUS",
        "lang_label": "All 8 Languages (English)",
        "lang_note": "Speak crisp, warm, natural Indian English.",
        "mood": "confident, grounded, trustworthy Indian tech host speaking sincerely like a mentor on a podcast. Rich natural breath pauses, subtle warmth, zero corporate stiffness.",
        "script": (
            "Wait a second... don't speak fluent English? "
            "Honestly, no problem at all! "
            "At YantraQ AI, we're hiring native speakers across eight Indian languages for Project Dhwani V2: "
            "Marathi, Tamil, Telugu, Kannada, Bengali, Malayalam, Punjabi, and Gujarati. "
            "Whether you're a homemaker, student, freelancer, or gig worker, just pick up your phone in a quiet room and talk naturally on any simple everyday topic in your own mother tongue! "
            "Attractive pay, zero registration fee, no experience needed, and hey, we keep bringing new simple paid projects too! "
            "New contributors only, spots are limited! Comment Voice or fill the short form in bio to unlock all the details. "
            "Tag a friend who needs this! YantraQ AI. The Geometry of Possibility."
        ),
        "title": "FINAL #1 MASTER (8 Languages | Gemini Orus): No English Needed!",
        "post_badge": "NOW HIRING  |  ALL 8 INDIAN LANGUAGES",
        "post_title": "No English Needed.\nJust Your Own Voice!",
        "post_hook": "Talk on Any Simple Topic  |  Paid Work From Home",
        "post_sub": "",
        "post_cards": [
            ("Attractive Pay", "Great payout! Full details shared inside the form.", ORANGE),
            ("Simple & Flexible", "Record on your phone at your own pace.", ROYAL),
            ("More Projects Too", "Join once, get future simple paid gigs as well.", ORANGE),
        ],
        "post_bar": "Homemakers  |  Students  |  Freelancers  |  Gig Workers  (18+)",
        "post_info_title": "ZERO REGISTRATION FEE  |  NEW CONTRIBUTORS ONLY",
        "post_info_body": "No experience needed, just a quiet room and your phone. Comment VOICE or fill the short Google Form in Link in Bio to unlock full details!",
        "cover_badge": "NO ENGLISH NEEDED!",
        "cover_hook": "Speak Your\nOwn Language",
        "cover_pill": "Paid Remote Work",
        "cover_sub": "8 Languages  |  Any Simple Topic",
        "cover_sub2": "Homemakers | Students | Freelancers",
        "intro_line1": "8 Indian Languages Open",
        "intro_line2": "Zero English Required",
        "who_title": "MADE FOR YOU",
        "who_items": [("Homemakers & Ladies", ORANGE), ("Students & Youth", ROYAL), ("Freelancers", ORANGE), ("Gig Workers (18+)", ROYAL)],
        "offer_title": "WHY YANTRAQ AI?",
        "offer_items": [("Attractive Pay Rate!", ORANGE), ("Zero Registration Fee", ROYAL), ("Any Simple Everyday Topic", ORANGE), ("More Paid Projects Too!", ROYAL)],
        "cta_head": "Full Details Inside!",
        "cta_btn": "FILL FORM | LINK IN BIO",
        "cta_comment": 'Comment "VOICE" for Link!',
        "cta_share": "New Contributors Only | Tag a Friend",
        "beats": [(0.14, "hook"), (0.28, "intro"), (0.46, "langs"), (0.64, "who"), (0.82, "offer"), (1.0, "cta")],
        "caption": (
            "Don't speak fluent English? No problem at all! Your own mother tongue is enough.\n\n"
            "Project Dhwani V2 by YantraQ AI is open across 8 Indian languages:\n"
            "Marathi | Tamil | Telugu | Kannada | Bengali | Malayalam | Punjabi | Gujarati\n\n"
            "- Just talk naturally on any simple everyday topic from home\n"
            "- Attractive pay rate (full details shared inside the form!)\n"
            "- Perfect for homemakers, students, freelancers & gig workers (18+)\n"
            "- Zero registration fee | No experience needed\n"
            "- Plus, we keep launching more simple paid remote projects!\n"
            "- New contributors only\n\n"
            f"Comment VOICE or fill the short form via Link in Bio:\n{APPLY_URL}\n\n"
            "Tag a friend who speaks one of these languages!\n\n"
            "The Geometry of Possibility.\n\n"
            "#ProjectDhwani #WorkFromHomeIndia #NoEnglishNeeded #IndicAI #YantraQAI"
        ),
        "suggested_song": "Gemini Human Voice (Orus) + Soft Ambient Pulse (Optional trending Lo-Fi at 10% vol)",
    },
    {
        "id": "final_gujarati_leda",
        "theme": "gujarati",
        "glyph": "\u0a97\u0ac1",
        "glyph_font": "gu",
        "voice": "Leda",
        "voice_tag": "GEMINI: LEDA",
        "lang_label": "Gujarati",
        "lang_note": "Speak completely natural, cheerful, homely everyday Gujarati (Ahmedabad/Surat accent, NOT formal newsreader Gujarati!).",
        "mood": "cheerful, sweet, warm young Gujarati woman sharing a helpful home-based opportunity with homemakers and friends. Real breathing, warm smile, zero robotic stiffness.",
        "script": (
            "અરે, શું નવું જૂનું! તમે હાઉસવાઇફ છો... અને ઇંગ્લિશ નથી આવડતું? "
            "તો સાચું કહું, કોઈ જ વાંધો નથી! "
            "YantraQ AI લાવ્યું છે પ્રોજેક્ટ ધ્વનિ વી ટુ. "
            "બસ શાંત રૂમમાં બેસીને તમારા ફોન પર, તમારી પોતાની ગુજરાતી ભાષામાં કોઈ પણ સિમ્પલ ટોપિક પર દિલથી વાત કરો! "
            "અત્યંત આકર્ષક પેમેન્ટ છે, કોઈ રજીસ્ટ્રેશન ફી નથી, અને કોઈ અનુભવની જરૂર નથી. "
            "ઉપરાંત, અમારી પાસે આવા બીજા સરળ પ્રોજેક્ટ્સ પણ આવતા રહે છે! "
            "નવા કોન્ટ્રિબ્યુટર્સ માટે જગ્યા મર્યાદિત છે. કોમેન્ટમાં ગુજરાતી લખો અથવા બાયોમાં આપેલું ફોર્મ હમણાં જ ભરો, બધી વિગત ત્યાં મળી જશે! ફ્રેન્ડ્સને શેર કરો!"
        ),
        "title": "FINAL #2 GUJARATI SPECIAL (Gemini Leda): Su Navo Juno! Housewife Cho?",
        "post_badge": "GUJARATI SPECIAL  |  GHAR BETHE KAAM",
        "post_title": "Su Navo Juno?\nHousewife Cho?",
        "post_hook": "English na aave? Koi vandho nahi! Fakt Gujarati ma baat karo!",
        "post_sub": "Project Dhwani V2 ma koi pan simple topic par tamaro Gujarati aawaj record karo. Housewives, students & freelancers mate ekdum saral!",
        "post_cards": [
            ("Aakarshak Rate", "Vadhu vigat ane payout form bhari ne malse!", ORANGE),
            ("Koi Pan Topic", "Simple Gujarati ma ghar bethe record karo.", ROYAL),
            ("Bija Projects Pan", "Ek vaar jodaao, navi navi openings malse!", ORANGE),
        ],
        "post_bar": "Koi Experience Nahi   |   Zero Fee   |   18+ Gujarati Speakers",
        "post_info_title": "KEVI RITE APPLY KARVU? (NEW CONTRIBUTORS ONLY)",
        "post_info_body": "Comment GUJARATI karo athava bio ma aapelu Google Form hamna j bharo! Badhi vigat tamne tya mali jase. Friends ne share karo.",
        "cover_badge": "SU NAVO JUNO!",
        "cover_hook": "Housewife Cho?\nEnglish Na Aave?",
        "cover_pill": "Koi Vandho Nahi!",
        "cover_sub": "Fakt Gujarati  |  Aakarshak Rate",
        "cover_sub2": "Ghar Bethe Saral Kaam | Zero Fee",
        "intro_line1": "Gujarati Voice Project",
        "intro_line2": "Tamaro Potano Aawaj!",
        "who_title": "KOI EXPERIENCE NAHI!",
        "who_items": [("Housewives & Ladies", ORANGE), ("Students & Freelancers", ROYAL), ("Shant Room + Phone", ORANGE), ("Free Time Ma Kaam!", ROYAL)],
        "offer_title": "KEM JODAVU JOIE?",
        "offer_items": [("Aakarshak Payment!", ORANGE), ("Zero Registration Fee", ROYAL), ("Bija Projects Pan Che!", ORANGE), ("Badhi Vigat Form Ma!", ROYAL)],
        "cta_head": "Hamna J Form Bharo!",
        "cta_btn": "APPLY | LINK IN BIO",
        "cta_comment": 'Comment "GUJARATI" for Link!',
        "cta_share": "New Contributors Only | Share Karo!",
        "beats": [(0.18, "hook"), (0.35, "intro"), (0.58, "who"), (0.80, "offer"), (1.0, "cta")],
        "caption": (
            "Su navo juno! Tame housewife cho, ane English na aave to kai j vandho nahi!\n\n"
            "YantraQ AI laavyu che Project Dhwani V2 (Gujarati Native Speakers):\n"
            "- Fakt tamari Gujarati bhasha ma koi pan simple topic par vaat karo\n"
            "- Aakarshak payment rate (badhi vigat form ni andar malse!)\n"
            "- Ghar bethe, tamara samay mujab phone par saral kaam (18+)\n"
            "- Zero registration fee | Koi experience nahi | New contributors only\n"
            "- Aava bija saral paid projects pan aavta rahe che!\n\n"
            f"Comment GUJARATI or fill form via Link in Bio:\n{APPLY_URL}\n\n"
            "Tamara family ke friends group ma share karo!\n\n"
            "The Geometry of Possibility.\n\n"
            "#ProjectDhwani #Gujarati #WorkFromHomeGujarat #HomemakerJobs #YantraQAI"
        ),
        "suggested_song": "Gemini Human Voice (Leda) + Soft Ambient Pulse (Optional soft Gujarati acoustic 10%)",
    },
    {
        "id": "final_malayalam_aoede",
        "theme": "malayalam",
        "glyph": "\u0d2e",
        "glyph_font": "ml",
        "voice": "Aoede",
        "voice_tag": "GEMINI: AOEDE",
        "lang_label": "Malayalam",
        "lang_note": "Speak completely natural, warm, friendly Kerala Malayalam (conversational everyday tone, NOT newsreader Malayalam!).",
        "mood": "warm, gentle, smiling young Kerala woman chatting naturally to homemakers, students, and freelancers over evening tea. Authentic Malayalam intonation, natural pauses.",
        "script": (
            "ഹലോ, സുഖമല്ലേ! ഇംഗ്ലീഷ് അറിയില്ലേ? ഒരു സീനും ഇല്ല! "
            "YantraQ AI അവതരിപ്പിക്കുന്നു പ്രോജക്ട് ധ്വനി വി ടൂ. "
            "വീട്ടിൽ ഫ്രീ ടൈമിൽ ഇരുന്നുകൊണ്ട്, നിങ്ങളുടെ ഫോണിൽ, സ്വന്തം മലയാളം ഭാഷയിൽ ഏതെങ്കിലും സിമ്പിൾ വിഷയത്തെ കുറിച്ച് സംസാരിച്ചാൽ മതി! "
            "വീട്ടമ്മമാർക്കും വിദ്യാർത്ഥികൾക്കും ഫ്രീലാൻസർമാർക്കും ഒരുപോലെ അനുയോജ്യമായ മികച്ച വർക്ക് ഫ്രം ഹോം! "
            "അത്യന്തം ആകർഷകമായ പേയ്മെന്റ് ഉണ്ട്, രജിസ്ട്രേഷൻ ഫീ ഒന്നുമില്ല, പരിചയവും ആവശ്യമില്ല. "
            "ഇതുപോലെ വേറെയും സിമ്പിൾ പേയ്ഡ് പ്രോജക്റ്റുകൾ വരുന്നുണ്ട്! "
            "പുതിയ കോൺട്രിബ്യൂട്ടർമാർക്ക് മാത്രം. കമന്റിൽ മലയാളം എന്ന് എഴുതൂ, അല്ലെങ്കിൽ ബയോയിലെ ഫോം ഇപ്പോൾ തന്നെ ഫിൽ ചെയ്യൂ! സുഹൃത്തുക്കൾക്കും ഷെയർ ചെയ്യൂ!"
        ),
        "title": "FINAL #3 MALAYALAM SPECIAL (Gemini Aoede): English Ariyille? Scene Illa!",
        "post_badge": "MALAYALAM SPECIAL  |  VEETTIL WFH",
        "post_title": "English Ariyille?\nOru Scene Um Illa!",
        "post_hook": "Ningalude swantham Malayalam bhashayil simple topic samsarichal mathi!",
        "post_sub": "Project Dhwani V2 vazhi veettil irunnu phone il mathram cheyyavunna saralamaya paid voice recording kaam!",
        "post_cards": [
            ("Attractive Pay", "Full payout & project details form il undu!", ORANGE),
            ("Simple Topic", "Chaya kadi, cinema, daily life... enthenkilum!", (14, 102, 112)),
            ("Vereyum Projects", "Join once, get future simple paid gigs too!", ORANGE),
        ],
        "post_bar": "No Experience Needed   |   Zero Fee   |   18+ Malayalam Speakers",
        "post_info_title": "ENGANE APPLY CHEYYAM? (NEW CONTRIBUTORS ONLY)",
        "post_info_body": "Comment MALAYALAM cheyyu allel bio il ulla Google Form ippo thanne fill cheyyu! Malayalam samsarikkunna friends nu share cheyyu.",
        "cover_badge": "ENGLISH ARIYILLE?",
        "cover_hook": "Oru Scene\nUm Illa!",
        "cover_pill": "Fakt Malayalam!",
        "cover_sub": "Attractive Pay  |  Zero Fee",
        "cover_sub2": "Homemakers | Students | Freelancers",
        "intro_line1": "Malayalam Voice Project",
        "intro_line2": "Veettil Irunnu Saralamayi!",
        "who_title": "ELLAARKKUM PATTUM!",
        "who_items": [("Homemakers & Ladies", ORANGE), ("Students & Freelancers", (14, 102, 112)), ("Silent Room + Phone", ORANGE), ("Free Time Il WFH!", (14, 102, 112))],
        "offer_title": "YANTRAQ AI SPECIAL!",
        "offer_items": [("Attractive Pay Rate!", ORANGE), ("Zero Registration Fee", (14, 102, 112)), ("Vereyum Projects Varum!", ORANGE), ("Full Details Form Il!", (14, 102, 112))],
        "cta_head": "Ippo Thanne Fill Cheyyu!",
        "cta_btn": "APPLY | LINK IN BIO",
        "cta_comment": 'Comment "MALAYALAM" for Link!',
        "cta_share": "New Contributors Only | Share Cheyyu!",
        "beats": [(0.18, "hook"), (0.35, "intro"), (0.58, "who"), (0.80, "offer"), (1.0, "cta")],
        "caption": (
            "English ariyille? Oru scene um illa! Ningalude swantham Malayalam bhashayil enthenkilum simple everyday topic samsarichal mathi!\n\n"
            "Project Dhwani V2 by YantraQ AI (Malayalam Native Speakers):\n"
            "- Veettil irunnu phone il cheyyavunna simple solo voice recording\n"
            "- Attractive pay rate (full details form il undu!)\n"
            "- Homemakers, students, freelancers & gig workers ellavarkkum pattum (18+)\n"
            "- Zero registration fee | Munparichayam aavashyamilla\n"
            "- New contributors only | Ithupole vereyum simple paid remote projects varunnundu!\n\n"
            f"Comment MALAYALAM or fill form via Link in Bio:\n{APPLY_URL}\n\n"
            "Malayalam nannayi samsarikkunna oru friend ine tag cheyyu!\n\n"
            "The Geometry of Possibility.\n\n"
            "#ProjectDhwani #Malayalam #WorkFromHomeKerala #MalayalamVoice #YantraQAI"
        ),
        "suggested_song": "Gemini Human Voice (Aoede) + Soft Ambient Pulse (Optional Kerala acoustic 10%)",
    },
]


def main():
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    new_entries = []
    for idx, sp in enumerate(PACKS):
        print(f"\n=== RENDERING {sp['id']} ({sp['voice']}) ===")
        assert_clean(sp["script"], sp["id"] + "_script")
        assert_clean(sp["caption"], sp["id"] + "_caption")

        v_wav = os.path.join(MEDIA, f"_{sp['id']}.wav")
        a_m4a = os.path.join(MEDIA, f"_{sp['id']}.m4a")
        post_png = os.path.join(MEDIA, f"{sp['id']}_post.png")
        cov_png = os.path.join(MEDIA, f"{sp['id']}_cover.png")
        out_mp4 = os.path.join(MEDIA, f"{sp['id']}.mp4")

        dur = gemini_tts(sp["script"], sp["voice"], sp["lang_note"], sp["mood"], v_wav)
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
            "format": f"Post + Cover + Gemini Reel ({sp['voice']}, {total:.0f}s)",
            "pillar": "Dhwani V2 Hiring",
            "language": sp["lang_label"],
            "status": "pending",
            "source": f"YantraQ AI Studio (Gemini {sp['voice']})",
            "cta_url": APPLY_URL,
            "suggested_song": sp["suggested_song"],
            "caption": sp["caption"],
            "media": f"media/{sp['id']}_post.png",
            "reel_media": f"media/{sp['id']}.mp4",
        })
        if idx < len(PACKS) - 1:
            print("Sleeping 18s for Gemini free-tier RPM safety...")
            time.sleep(18)

    # Archive previous Edge-TTS drafts & put these 3 Gemini Flagship packages right at the TOP!
    new_ids = {e["id"] for e in new_entries}
    old_posts = [p for p in data.get("posts", []) if p["id"] not in new_ids]
    for p in old_posts:
        if p["id"] in ("2026-12-27_dhwani-v2-all8-noprice-en", "2026-12-27_dhwani-v2-gujarati-ladies"):
            p["status"] = "unpublished"
            p["title"] = "[REPLACED BY GEMINI VOICE] " + p["title"]
    data["posts"] = new_entries + old_posts
    data["updated_at"] = datetime.now(IST).isoformat(timespec="seconds")
    with open(DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print("\nALL 3 FINAL GEMINI PACKAGES SAVED & DATA.JSON UPDATED!")


if __name__ == "__main__":
    main()
