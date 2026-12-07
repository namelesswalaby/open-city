"""Turn the recording of a play session into a transcript and frames to read together.

    python tools/play_review.py <recording.mp4> [--out .test/capture_NNNN] [--step 10]
                                [--model small.en] [--skip-transcript] [--skip-frames]

Everything it writes stays in the out folder under `.test/` (never committed): a recording of
a call shows a desktop and people's voices, so no frame, transcript or clip of it goes into the
repository. Only what a guest did and said about the game is written up, by hand, in NOW.md and
the DEVLOG.

What it writes:
  transcript.txt   one line per spoken segment, `[hh:mm:ss] text`
  segments.json    the same with start and end in seconds
  frames/          one frame every --step seconds (`t_hhmmss.jpg`), and one at every moment the
                   talk says something about the game (a cue word, a laugh, a long silence),
                   named `k_hhmmss.jpg`
  sheets/          the frames in time order, twelve to a sheet with their times written on, so a
                   reader can look through an hour in some thirty pictures
  moments.txt      each cue moment: its time, why it was picked, the words around it
  timing.txt       how long each step took (the pipeline is meant to run after every session)

Needs `pip install faster-whisper` (which brings PyAV, and with it ffmpeg's libraries; no
separate ffmpeg is needed) and Pillow. The model is fetched once into the Hugging Face cache.
Ends with `PLAY_REVIEW: PASS` or `PLAY_REVIEW: FAIL (...)`.
"""
import argparse
import json
import os
import re
import sys
import time

CUES = [
    r"\bstuck\b", r"\bcan'?t\b", r"\bcannot\b", r"\bhow do (i|you)\b", r"\bwhat\b", r"\bwhy\b",
    r"\bweird\b", r"\bwait\b", r"\bhelp\b", r"\bbroken\b", r"\bbug\b", r"\bdied\b", r"\bdead\b",
    r"\bkill(ed)?\b", r"\bwhere\b", r"\bconfus", r"\bwhoa\b", r"\bwow\b", r"\bcool\b", r"\blol\b",
    r"\bhaha", r"\blaugh", r"\boh no\b", r"\bfell\b", r"\bfalling\b", r"\bnothing happen",
    r"\bdoesn'?t work\b", r"\bnot working\b", r"\bbutton\b", r"\bkey\b", r"\bpress\b", r"\bclick\b",
    r"\bmouse\b", r"\bcar\b", r"\bdoor\b", r"\bmap\b", r"\bgun\b", r"\bpolice\b", r"\bcops?\b",
]
CUE_RE = re.compile("|".join(CUES), re.I)
SILENCE_S = 20.0


def hms(t):
    t = int(t)
    return "%02d:%02d:%02d" % (t // 3600, t // 60 % 60, t % 60)


def load_audio(video):
    """16 kHz mono float32, decoded here: faster-whisper 1.2's own reader calls PyAV with an
    argument PyAV 19 no longer takes."""
    import av
    import numpy as np
    parts = []
    with av.open(video) as c:
        rs = av.AudioResampler(format="flt", layout="mono", rate=16000)
        for fr in c.decode(audio=0):
            for o in rs.resample(fr):
                parts.append(o.to_ndarray().reshape(-1))
        for o in rs.resample(None):
            parts.append(o.to_ndarray().reshape(-1))
    return np.concatenate(parts).astype(np.float32) if parts else np.zeros(0, np.float32)


def transcribe(video, out, model_name):
    from faster_whisper import WhisperModel
    audio = load_audio(video)
    print("audio decoded: %.0f s" % (len(audio) / 16000.0), flush=True)
    video = audio
    model = None
    for device, ctype in (("cuda", "float16"), ("cpu", "int8")):
        try:
            model = WhisperModel(model_name, device=device, compute_type=ctype)
            segs, info = model.transcribe(video, language="en", vad_filter=True,
                                          beam_size=5, condition_on_previous_text=False)
            rows = []
            for s in segs:
                rows.append({"start": round(s.start, 2), "end": round(s.end, 2), "text": s.text.strip()})
                if len(rows) % 50 == 0:
                    print("  %s %d segments" % (hms(s.end), len(rows)), flush=True)
            print("transcribed on %s: %d segments, %.0f s of audio" % (device, len(rows), info.duration))
            break
        except Exception as e:  # no CUDA libraries: fall back to the processor
            print("transcribe on %s failed (%s), trying the next" % (device, str(e)[:160]))
            rows = None
    if rows is None:
        raise RuntimeError("no device could transcribe")
    with open(os.path.join(out, "segments.json"), "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=0)
    with open(os.path.join(out, "transcript.txt"), "w", encoding="utf-8") as f:
        for r in rows:
            f.write("[%s] %s\n" % (hms(r["start"]), r["text"]))
    return rows


def moments(rows, duration):
    """Times worth a frame of their own: a cue word, or the middle of a long silence."""
    found = []
    for i, r in enumerate(rows):
        m = CUE_RE.search(r["text"])
        if m:
            found.append((r["start"] + 1.0, "says '%s'" % m.group(0).lower(), i))
    prev_end = 0.0
    for i, r in enumerate(rows + [{"start": duration, "end": duration, "text": ""}]):
        if r["start"] - prev_end >= SILENCE_S:
            found.append(((prev_end + r["start"]) / 2, "silence %.0f s" % (r["start"] - prev_end), i))
        prev_end = max(prev_end, r["end"])
    found.sort()
    kept, last = [], -99.0
    for t, why, i in found:  # one per 4 s is plenty
        if t - last >= 4.0:
            kept.append((t, why, i))
            last = t
    return kept


def grab_frames(video, out, times):
    """times: list of (seconds, prefix). Seeks to each and saves the first frame at or after it."""
    import av
    os.makedirs(os.path.join(out, "frames"), exist_ok=True)
    saved = []
    with av.open(video) as c:
        vs = c.streams.video[0]
        vs.thread_type = "AUTO"
        tb = vs.time_base
        for t, prefix in sorted(times):
            name = "%s_%s.jpg" % (prefix, hms(t).replace(":", ""))
            path = os.path.join(out, "frames", name)
            if os.path.exists(path):
                saved.append((t, name))
                continue
            c.seek(int(t / tb), stream=vs, backward=True, any_frame=False)
            for fr in c.decode(vs):
                if fr.time is not None and fr.time + 0.02 >= t:
                    img = fr.to_image()
                    img.thumbnail((1280, 1280))
                    img.save(path, quality=80)
                    saved.append((t, name))
                    break
    return saved


def duration_of(video):
    import av
    with av.open(video) as c:
        if c.duration:
            return c.duration / 1e6
        vs = c.streams.video[0]
        return float(vs.duration * vs.time_base)


def sheets(out, saved, per=12, cols=4):
    from PIL import Image, ImageDraw
    os.makedirs(os.path.join(out, "sheets"), exist_ok=True)
    saved = sorted(saved)
    tw, th = 480, 270
    n = 0
    for k in range(0, len(saved), per):
        chunk = saved[k:k + per]
        rows = (len(chunk) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * tw, rows * (th + 18)), (20, 20, 20))
        d = ImageDraw.Draw(sheet)
        for j, (t, name) in enumerate(chunk):
            im = Image.open(os.path.join(out, "frames", name))
            im.thumbnail((tw, th))
            x, y = (j % cols) * tw, (j // cols) * (th + 18)
            sheet.paste(im, (x, y + 18))
            d.text((x + 4, y + 3), "%s %s" % (hms(t), "cue" if name.startswith("k_") else ""), fill=(255, 230, 80))
        n += 1
        sheet.save(os.path.join(out, "sheets", "sheet_%03d_%s.jpg" % (n, hms(chunk[0][0]).replace(":", ""))), quality=80)
    return n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("--out", default=".test/capture_review")
    ap.add_argument("--step", type=float, default=10.0)
    ap.add_argument("--model", default="small.en")
    ap.add_argument("--skip-transcript", action="store_true")
    ap.add_argument("--skip-frames", action="store_true")
    a = ap.parse_args()
    if not os.path.isfile(a.video):
        print("PLAY_REVIEW: FAIL (no recording at the path given)")
        return 1
    out = a.out
    if not os.path.abspath(out).replace("\\", "/").split("/")[-2:-1] == [".test"]:
        print("PLAY_REVIEW: FAIL (--out must be a folder directly under .test/, which is never committed)")
        return 1
    os.makedirs(out, exist_ok=True)
    timing = []
    dur = duration_of(a.video)
    print("recording: %s long" % hms(dur))
    t0 = time.time()
    seg_path = os.path.join(out, "segments.json")
    if a.skip_transcript and os.path.exists(seg_path):
        rows = json.load(open(seg_path, encoding="utf-8"))
    else:
        rows = transcribe(a.video, out, a.model)
        timing.append("transcript: %.0f s for %s of recording" % (time.time() - t0, hms(dur)))
    ms = moments(rows, dur)
    with open(os.path.join(out, "moments.txt"), "w", encoding="utf-8") as f:
        for t, why, i in ms:
            ctx = " / ".join(r["text"] for r in rows[max(0, i - 1):i + 2])
            f.write("[%s] %s :: %s\n" % (hms(t), why, ctx))
    if not a.skip_frames:
        t1 = time.time()
        times = [(s * a.step, "t") for s in range(int(dur // a.step) + 1)]
        times += [(t, "k") for t, _, _ in ms if t < dur]
        saved = grab_frames(a.video, out, times)
        n = sheets(out, saved)
        timing.append("frames: %.0f s for %d frames (%d on cues), %d sheets" % (time.time() - t1, len(saved), len(ms), n))
        if not saved:
            print("PLAY_REVIEW: FAIL (no frames could be read)")
            return 1
    with open(os.path.join(out, "timing.txt"), "a", encoding="utf-8") as f:
        for line in timing:
            f.write(line + "\n")
    for line in timing:
        print(line)
    if not rows:
        print("PLAY_REVIEW: FAIL (the transcript is empty)")
        return 1
    print("PLAY_REVIEW: PASS (%d segments, %d cue moments)" % (len(rows), len(ms)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
