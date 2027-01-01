"""The lines the painted people say aloud (docs/people_painted.md), spoken by Piper and made older.

Piper speaks each line in a public-domain voice whose credit is in tools/radio_talk/claudia.json (read there, and refused
if the voice's file is not the one the credit was written for). Then pyworld (MIT) moves the pitch, shakes it slowly and
adds breath; the part after the longest pause may be lowered. walaby chose the older woman's by ear from four on 2027-01-01.

Piper's takes are random: a new one is another reading, not the one walaby chose. So a file that is there is left alone
unless --again is given.

    python3 tools/make_person_lines.py VOICES_FOLDER [--again] [--to=FOLDER]
        VOICES_FOLDER holds <voice>.onnx and <voice>.onnx.json (tools/radio_talk/README.md, "Getting the voices").
        Needs: pip install piper-tts==1.9.0 pyworld soundfile numpy "setuptools<80"
"""
import hashlib
import json
import os
import sys
import tempfile
import wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "mods", "base", "sounds", "voice")
LINES = {
    "older_woman_draws": {"words": "Oh, dearie, don't make me blast you.", "voice": "en_US-ljspeech-high", "slow": 1.35, "pause": 0.5,
                          "pitch": 1.06, "then": 0.72, "shake": 0.025, "breath": 0.2, "wide": 1.3},
}


def older(x, rate, pitch, line, rng):
    import numpy as np
    import pyworld as pw
    f, t = pw.harvest(x, rate, f0_floor=70, f0_ceil=500)
    f = pw.stonemask(x, f, t, rate)
    shape, breath = pw.cheaptrick(x, f, t, rate), pw.d4c(x, f, t, rate)
    voiced = f > 0
    wander = np.convolve(rng.normal(size=len(f)), np.ones(8) / 8, "same")
    turn = 2 * np.pi * np.cumsum(5.2 + 0.8 * wander) * 0.005
    mid, out = np.median(f[voiced]), f.copy()
    out[voiced] = mid * (f[voiced] / mid) ** line["wide"] * pitch * (1 + line["shake"] * np.sin(turn[voiced]) + 0.012 * rng.normal(size=voiced.sum()))
    shape = shape * (1 + 1.6 * line["shake"] * np.sin(turn + 0.6))[:, None] ** 2
    hz = np.linspace(0, rate / 2, shape.shape[1])
    breath = np.clip(breath + line["breath"] * np.clip(hz / 4000, 0.1, 1) * (1 - breath), 0, 1)
    return pw.synthesize(out, np.ascontiguousarray(shape), np.ascontiguousarray(breath), rate, 5.0)


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        sys.exit(__doc__)
    import numpy as np
    import soundfile as sf
    from piper import PiperVoice, SynthesisConfig
    out = next((a[5:] for a in sys.argv if a.startswith("--to=")), OUT)
    with open(os.path.join(ROOT, "tools", "radio_talk", "claudia.json"), encoding="utf-8") as fh:
        credits = json.load(fh)["piper"]["voices"]
    for name, line in LINES.items():
        dst = os.path.join(out, name + ".wav")
        if os.path.exists(dst) and "--again" not in sys.argv:
            print("PERSON_LINES %s is there: left alone" % name)
            continue
        model = os.path.join(args[0], line["voice"] + ".onnx")
        with open(model, "rb") as fh:
            if hashlib.sha256(fh.read()).hexdigest() != credits[line["voice"]]["sha256"]:
                sys.exit("PERSON_LINES: %s is not the file its credit was written for" % line["voice"])
        with tempfile.TemporaryDirectory() as tmp:
            raw = os.path.join(tmp, "raw.wav")
            with wave.open(raw, "wb") as w:
                PiperVoice.load(model).synthesize_wav(line["words"], w, syn_config=SynthesisConfig(length_scale=line["slow"], noise_w_scale=0.8))
            x, rate = sf.read(raw)
        loud = np.where(abs(x) > 0.01)[0]
        x = x[max(0, loud[0] - 400):loud[-1] + 1500]
        first = int(0.25 * len(x))
        quiet = [float(np.mean(x[a:a + 2200] ** 2)) for a in range(first, int(0.6 * len(x)), 220)]
        cut = first + int(np.argmin(quiet)) * 220 + 1100
        rng = np.random.default_rng()
        y = np.concatenate([np.zeros(1700), older(x[:cut], rate, line["pitch"], line, rng), np.zeros(int(line["pause"] * rate)),
                            older(x[cut:], rate, line["pitch"] * line["then"], line, rng), np.zeros(3000)])
        os.makedirs(out, exist_ok=True)
        sf.write(dst, y / abs(y).max() * 0.708, rate, subtype="PCM_16")
        print("PERSON_LINES %s: %.1f s" % (name, len(y) / rate))


if __name__ == "__main__":
    main()
