"""YantraQ AI Human Voice Lab (Google Gemini 2.5 Flash Preview TTS Auditions).
Generates 8 genuinely warm, emotional, human-sounding voice auditions using
GEMINI_API_KEY (stored safely in GitHub Actions Secrets) so Rajeev can listen
side-by-side on mobile and pick the exact voice + YantraQ AI pronunciation!
"""
import base64
import json
import os
import subprocess
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "voice_lab")
os.makedirs(OUT_DIR, exist_ok=True)

GEMINI_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
TTS_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-preview-tts:generateContent?key={GEMINI_KEY}"

PRON_GUIDE = (
    "CRITICAL PRONUNCIATION FOR BRAND NAME 'YantraQ AI':\n"
    "- Say 'YantraQ AI' smoothly and proudly as 'YUN-truh-Q, A-I' (first word rhymes with the Sanskrit word 'Yantra', "
    "followed immediately by crisp letter 'Q', then crisp letters 'A' and 'I').\n"
    "- NEVER say 'Yantra-kay', 'Yan-truk', 'Yantr-cue', or 'EntraQ'. Practice it smoothly like a real Indian founder!"
)

EN_SCRIPT = (
    "Hey! Wait a second... don't speak fluent English? "
    "[warm chuckle] Honestly, no problem at all! "
    "At YantraQ AI, we're hiring native speakers across eight Indian languages for Project Dhwani V2. "
    "Just pick up your phone in a quiet room, and talk naturally about any simple everyday topic in your own mother tongue. "
    "Attractive pay, zero fee, and hey, we keep dropping new paid projects too! "
    "Fill the short form in bio to get all the details."
)

GU_SCRIPT = (
    "અરે, શું નવું જૂનું! તમે હાઉસવાઇફ છો... અને ઇંગ્લિશ નથી આવડતું? "
    "તો સાચું કહું, કોઈ જ વાંધો નથી! "
    "YantraQ AI લાવ્યું છે પ્રોજેક્ટ ધ્વનિ વી ટુ. "
    "બસ શાંત રૂમમાં બેસીને તમારા ફોન પર, તમારી પોતાની ગુજરાતી ભાષામાં કોઈ પણ સિમ્પલ ટોપિક પર દિલથી વાત કરો! "
    "અત્યંત આકર્ષક પેમેન્ટ છે, કોઈ ફી નથી, અને આવા બીજા સરળ પ્રોજેક્ટ્સ પણ આવતા રહે છે. "
    "બાયોમાં આપેલું ફોર્મ હમણાં જ ભરો, બધી વિગત ત્યાં મળી જશે!"
)

AUDITIONS = [
    {
        "id": "en_male_charon",
        "group": "English (All 8 Languages)",
        "label": "Male #1: Charon",
        "vibe": "Warm, calm, trustworthy elder-bro founder tone",
        "voice": "Charon",
        "lang": "en",
        "mood": "warm, calm, reassuring 28-year-old Indian brother chatting naturally over evening chai. Genuine warmth, soft pauses, subtle smile, zero salesy tone.",
        "script": EN_SCRIPT,
    },
    {
        "id": "en_male_puck",
        "group": "English (All 8 Languages)",
        "label": "Male #2: Puck",
        "vibe": "Friendly, upbeat, smiling GenZ creator energy",
        "voice": "Puck",
        "lang": "en",
        "mood": "energetic yet super genuine 24-year-old Indian Instagram creator leaving a voice note for a friend. Natural laugh/smile, crisp pace, real excitement, zero robot stiffness.",
        "script": EN_SCRIPT,
    },
    {
        "id": "en_male_orus",
        "group": "English (All 8 Languages)",
        "label": "Male #3: Orus",
        "vibe": "Deep, confident, crisp studio narrator",
        "voice": "Orus",
        "lang": "en",
        "mood": "confident, grounded, trustworthy Indian tech host speaking like a real podcast mentor. Rich natural pauses, sincere human inflection, effortless authority.",
        "script": EN_SCRIPT,
    },
    {
        "id": "en_female_sulafat",
        "group": "English (All 8 Languages)",
        "label": "Female #1: Sulafat",
        "vibe": "Warm, smiling, natural chai-chat creator",
        "voice": "Sulafat",
        "lang": "en",
        "mood": "super warm, friendly, smiling 25-year-old Indian woman sharing an exciting real opportunity with her best friend. Soft natural breaths, authentic emotion.",
        "script": EN_SCRIPT,
    },
    {
        "id": "en_female_aoede",
        "group": "English (All 8 Languages)",
        "label": "Female #2: Aoede",
        "vibe": "Bright, breezy, engaging conversational voice",
        "voice": "Aoede",
        "lang": "en",
        "mood": "bright, articulate, welcoming young Indian woman talking naturally on camera for Instagram Reels. Expressive rise and fall, warm smile, totally human.",
        "script": EN_SCRIPT,
    },
    {
        "id": "gu_female_sulafat",
        "group": "Gujarati Special (Homemaker & Ladies)",
        "label": "Gujarati Female #1: Sulafat",
        "vibe": "Warm, homely, affectionate Gujarati sister tone",
        "voice": "Sulafat",
        "lang": "gu",
        "mood": "very warm, loving, respectful Gujarati didi/friend from Ahmedabad talking naturally to another homemaker over chai. Real neighborhood warmth, soft reassuring smile, flawless natural Gujarati cadence.",
        "script": GU_SCRIPT,
    },
    {
        "id": "gu_female_leda",
        "group": "Gujarati Special (Homemaker & Ladies)",
        "label": "Gujarati Female #2: Leda",
        "vibe": "Cheerful, soft, youthful smiling Gujarati",
        "voice": "Leda",
        "lang": "gu",
        "mood": "cheerful, gentle, sweet young Gujarati woman sharing a helpful home-based opportunity warmly and casually. Natural breathing, expressive Gujarati intonation, zero robotic stiffness.",
        "script": GU_SCRIPT,
    },
    {
        "id": "gu_male_achird",
        "group": "Gujarati Special (Homemaker & Ladies)",
        "label": "Gujarati Male #1: Achird",
        "vibe": "Friendly, relaxed Gujarati brother/friend vibe",
        "voice": "Achird",
        "lang": "gu",
        "mood": "friendly, grounded, approachable Gujarati guy chatting casually with friends and family. Authentic Ahmedabad warmth, natural relaxed pauses, genuine smile.",
        "script": GU_SCRIPT,
    },
]


def synth_one(item):
    out_mp3 = os.path.join(OUT_DIR, f"{item['id']}.mp3")
    lang_note = (
        "Speak completely natural conversational Indian English."
        if item["lang"] == "en"
        else "Speak completely natural, homely, authentic conversational Gujarati (Ahmedabad/Surat everyday accent, NOT formal newsreader Gujarati!)."
    )
    prompt = (
        "### AUDIO PROFILE: Real Human Creator for YantraQ AI\n"
        f"{lang_note}\n\n"
        f"{PRON_GUIDE}\n\n"
        "### DIRECTOR'S ACTING NOTES:\n"
        f"- Persona & Emotion: {item['mood']}\n"
        "- Sound 100% like a real human speaking on a studio podcast mic or warm WhatsApp voice note.\n"
        "- Use real breath pauses, subtle human micro-expressions, natural pitch flow, and relaxed rhythm.\n"
        "- NEVER sound monotone, rushed, overly formal, robotic, or like an IVR/advertisement.\n"
        "- Do NOT read stage directions like '[warm chuckle]' aloud; perform the warmth naturally instead.\n\n"
        "### TRANSCRIPT:\n"
        f"{item['script']}"
    )
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["AUDIO"],
            "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": item["voice"]}}},
        },
    }
    last_err = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(
                TTS_URL, data=json.dumps(body).encode("utf-8"),
                headers={"Content-Type": "application/json"}, method="POST"
            )
            with urllib.request.urlopen(req, timeout=75) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            pcm = base64.b64decode(data["candidates"][0]["content"]["parts"][0]["inlineData"]["data"])
            tmp_pcm = out_mp3 + ".pcm"
            with open(tmp_pcm, "wb") as f:
                f.write(pcm)
            af = (
                "highpass=f=80,equalizer=f=220:width_type=q:w=1.2:g=1.6,"
                "equalizer=f=3400:width_type=q:w=1.4:g=1.4,"
                "acompressor=threshold=-20dB:ratio=2.2:attack=15:release=160,"
                "loudnorm=I=-14:TP=-1.5:LRA=9"
            )
            subprocess.run([
                "ffmpeg", "-y", "-f", "s16le", "-ar", "24000", "-ac", "1",
                "-i", tmp_pcm, "-af", af, "-ar", "48000", "-ac", "2",
                "-c:a", "libmp3lame", "-b:a", "128k", out_mp3
            ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            os.remove(tmp_pcm)
            print(f"OK   {item['id']} ({item['voice']}): {os.path.getsize(out_mp3)//1024} KB")
            return True
        except Exception as e:
            last_err = e
            print(f"WARN {item['id']} attempt {attempt+1}: {e}")
            time.sleep(3 * (attempt + 1))
    print(f"FAIL {item['id']}: {last_err}")
    return False


def build_html(ok_items):
    cards = []
    for grp in ("English (All 8 Languages)", "Gujarati Special (Homemaker & Ladies)"):
        subset = [x for x in ok_items if x["group"] == grp]
        if not subset:
            continue
        cards.append(f'<h2 class="grp">{grp}</h2>')
        for it in subset:
            cards.append(f"""
            <div class="card">
              <div class="ctop">
                <div>
                  <div class="cname">{it['label']}</div>
                  <div class="cvibe">{it['vibe']}</div>
                </div>
                <span class="pill">{it['voice']}</span>
              </div>
              <audio controls preload="none" src="voice_lab/{it['id']}.mp3"></audio>
              <button class="pick" onclick="copyPick('{it['label']} ({it['voice']})')">Select This Voice</button>
            </div>""")

    html = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1">
<meta name="theme-color" content="#031B44">
<title>YantraQ AI | Human Voice Lab</title>
<style>
  :root{{--navy:#031B44;--royal:#15468A;--orange:#F97902;--ice:#F5F8FD;--sky:#E4EDF9;--line:#CEDCEF;--slate:#465C7C;}}
  *{{box-sizing:border-box}}
  body{{margin:0;font-family:'Segoe UI',system-ui,sans-serif;color:var(--navy);background:linear-gradient(180deg,#fff 0%,var(--ice) 45%,var(--sky) 100%);min-height:100vh;padding-bottom:44px}}
  header{{background:#fff;border-bottom:2px solid var(--line);padding:12px 16px;display:flex;align-items:center;justify-content:space-between;position:sticky;top:0;z-index:10}}
  .brand{{display:flex;align-items:center;gap:10px}}
  .brand img{{height:30px}}
  .btitle{{font-weight:800;font-size:15px}}
  .bsub{{font-size:11px;color:var(--slate)}}
  .bsub em{{color:var(--orange);font-family:Georgia,serif}}
  .back{{text-decoration:none;background:var(--navy);color:#fff;padding:7px 12px;border-radius:999px;font-size:12px;font-weight:700}}
  .wrap{{max-width:720px;margin:0 auto;padding:16px}}
  .intro{{background:#fff;border:1px solid var(--line);border-left:5px solid var(--orange);border-radius:14px;padding:12px 14px;font-size:13px;line-height:1.45;margin-bottom:14px}}
  .grp{{font-size:16px;margin:20px 2px 10px;color:var(--royal)}}
  .card{{background:#fff;border:1px solid var(--line);border-radius:18px;padding:14px;margin-bottom:12px;box-shadow:0 6px 18px rgba(3,27,68,.06)}}
  .ctop{{display:flex;justify-content:space-between;align-items:flex-start;gap:10px;margin-bottom:10px}}
  .cname{{font-weight:800;font-size:15.5px}}
  .cvibe{{font-size:12px;color:var(--slate);margin-top:2px}}
  .pill{{background:#FFEFE0;color:var(--orange);font-weight:800;font-size:11px;padding:4px 10px;border-radius:999px}}
  audio{{width:100%;margin-bottom:10px}}
  .pick{{width:100%;border:0;background:var(--orange);color:#fff;padding:10px;border-radius:11px;font-weight:800;font-size:13px;cursor:pointer}}
  .toast{{position:fixed;bottom:18px;left:50%;transform:translateX(-50%);background:var(--navy);color:#fff;padding:10px 16px;border-radius:999px;font-size:12.5px;font-weight:700;display:none}}
</style>
</head>
<body>
<header>
  <div class="brand">
    <img src="assets/yq_mark_transparent.png" alt="YantraQ AI">
    <div>
      <div class="btitle">YantraQ AI Voice Lab</div>
      <div class="bsub">Google Gemini Natural Voices &bull; <em>The Geometry of Possibility.</em></div>
    </div>
  </div>
  <a class="back" href="index.html">Studio</a>
</header>
<div class="wrap">
  <div class="intro">
    <b>Compare real human Google Gemini voices side-by-side!</b> Every sample uses natural emotional acting prompts + proper <b>YantraQ AI</b> pronunciation, zero robotic tone, and zero exact prices. Listen, then tap <b>Select This Voice</b> and paste the choice to Antigravity so we re-render BOTH Reels in your favorite voice!
  </div>
  {''.join(cards)}
</div>
<div class="toast" id="toast"></div>
<script>
function copyPick(name){{
  const msg = "Use this YantraQ AI voice: " + name;
  navigator.clipboard?.writeText(msg);
  const t = document.getElementById('toast');
  t.textContent = "Copied: " + msg;
  t.style.display = 'block';
  setTimeout(()=>t.style.display='none', 2600);
}}
</script>
</body>
</html>"""
    with open(os.path.join(ROOT, "voice_lab.html"), "w", encoding="utf-8") as f:
        f.write(html)
    print(f"HTML SAVED: voice_lab.html ({len(ok_items)} voices)")


def main():
    assert GEMINI_KEY, "GEMINI_API_KEY missing in environment!"
    ok = []
    for item in AUDITIONS:
        if synth_one(item):
            ok.append(item)
        time.sleep(1.5)
    build_html(ok)


if __name__ == "__main__":
    main()
