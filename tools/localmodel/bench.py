#!/usr/bin/env python3
"""The local-model trial (item 203): a coding model run on this Mac with mlx-lm, no Claude Code,
on two helper jobs, scored by tools/localmodel/score.py.

  python3 tools/localmodel/bench.py digest LOG [LOG ...]   the log digest, against the script's
  python3 tools/localmodel/bench.py type                   the three planned changes in cases.json
  python3 tools/localmodel/bench.py all LOG [LOG ...]      both, the model loaded once

The model is read from .test/localmodel/<OC_LOCALMODEL or qwen3-coder-30b-a3b-4bit>; the answers,
timings and scores go to .test/localmodel/results-<job>.json. Greedy decoding (the same answer each
run). mlx-lm is installed for one account only: python3 -m pip install --user mlx-lm.

The typed change is fenced: a scratch clone at .test/localmodel/wt with its remote removed, the
file put back as it was before the commit, the model's blocks applied there, the commit's own
check run there (OC_SLOT of this checkout, so its own port); this checkout and the main one are
compared before and after, and the run fails loudly if either changed.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
import score  # noqa: E402

OUT = os.path.join(ROOT, ".test", "localmodel")
MODEL = os.path.join(OUT, os.environ.get("OC_LOCALMODEL", "qwen3-coder-30b-a3b-4bit"))
CHUNK = int(os.environ.get("OC_LOCALMODEL_CHUNK", "48000"))     # characters of log a request

_m = {}


def model():
    if not _m:
        from mlx_lm import load
        t = time.time()
        _m["model"], _m["tok"] = load(MODEL)
        _m["load_s"] = round(time.time() - t, 1)
        print("MODEL loaded %s in %.1f s" % (os.path.basename(MODEL), _m["load_s"]), flush=True)
    return _m["model"], _m["tok"]


def ask(system: str, user: str, max_tokens: int = 1500) -> dict:
    from mlx_lm import stream_generate
    import mlx.core as mx
    m, tok = model()
    ids = tok.apply_chat_template([{"role": "system", "content": system}, {"role": "user", "content": user}],
                                  add_generation_prompt=True)
    t = time.time()
    text, last = "", None
    for r in stream_generate(m, tok, ids, max_tokens=max_tokens):
        text += r.text
        last = r
    return {"text": text, "secs": round(time.time() - t, 1), "prompt_tokens": last.prompt_tokens,
            "prompt_tps": round(last.prompt_tps, 1), "gen_tokens": last.generation_tokens,
            "gen_tps": round(last.generation_tps, 1), "peak_gb": round(mx.get_peak_memory() / 1e9, 2)}


DIGEST_SYS = "You read Godot test logs for a programmer. You copy lines out exactly as they are; you never reword, explain or invent a line."
DIGEST_ASK = """Below is part {n} of {of} of a test log. Copy out, exactly as written, one per line:
- every result line (like `NAME: PASS` or `NAME: FAIL: ...`) and every line saying FAILED or FAIL;
- the first line of each different kind of ERROR (skip an ERROR that differs from one already copied only in a file name, path or number);
- WATCHDOG and STALL lines;
- for the first FAILED line in this part, the 3 lines before it and the 3 after it as well.
Copy nothing else and write no words of your own. If there is none of these, answer NONE.

----- LOG PART {n} OF {of} -----
{text}
----- END OF PART -----"""


def chunks(log: str):
    lines, cur, out = log.splitlines(keepends=True), "", []
    for l in lines:
        if len(cur) + len(l) > CHUNK and cur:
            out.append(cur)
            cur = ""
        cur += l[:2000]                     # one very long line does not fill a request
    if cur:
        out.append(cur)
    return out


def digest(paths):
    res = []
    for p in paths:
        log = open(p, encoding="utf-8", errors="replace").read()
        parts = chunks(log)
        answers, stats = [], []
        for i, c in enumerate(parts):
            a = ask(DIGEST_SYS, DIGEST_ASK.format(n=i + 1, of=len(parts), text=c))
            stats.append({k: a[k] for k in a if k != "text"})
            answers.append(a["text"])
            print("  part %d/%d: %d prompt tokens at %.0f/s, %d out at %.1f/s, %.0f s" % (
                i + 1, len(parts), a["prompt_tokens"], a["prompt_tps"], a["gen_tokens"], a["gen_tps"], a["secs"]), flush=True)
        seen, lines = set(), []
        for a in answers:
            for l in a.splitlines():
                if l.strip() and l.strip() != "NONE" and l not in seen:
                    seen.add(l)
                    lines.append(l)
        d = "\n".join(lines)
        sd = score.script_digest(log)
        r = {"log": os.path.relpath(p, ROOT), "bytes": len(log), "log_tokens": score.tokens(log),
             "parts": len(parts), "secs": round(sum(s["secs"] for s in stats), 1),
             "prompt_tokens": sum(s["prompt_tokens"] for s in stats), "gen_tokens": sum(s["gen_tokens"] for s in stats),
             "peak_gb": max(s["peak_gb"] for s in stats),
             "model": {"score": score.score(log, d), "tokens": score.tokens(d)},
             "script": {"score": score.score(log, sd), "tokens": score.tokens(sd)},
             "digest": d}
        print("DIGEST %s: model %s (~%d tokens, %.0f s) | script %s (~%d tokens) | log ~%d tokens" % (
            r["log"], _brief(r["model"]["score"]), r["model"]["tokens"], r["secs"],
            _brief(r["script"]["score"]), r["script"]["tokens"], r["log_tokens"]), flush=True)
        res.append(r)
    json.dump(res, open(os.path.join(OUT, "results-digest.json"), "w"), indent=1)
    return res


def _brief(s):
    return "results %d/%d, fails %d/%d, ERROR kinds %d/%d, first failure %s, made up %d" % (
        s["results"] + s["fails"] + s["error_kinds"] + (s["first_fail"], s["made_up"]))


TYPE_SYS = "You are a careful programmer making one planned change to one file. You answer only with SEARCH/REPLACE blocks."
TYPE_ASK = """Make this change to {file}:

{ask}

Answer with one or more blocks in exactly this form, and nothing else:
<<<<<<< SEARCH
(lines copied exactly from the file, enough to be found once)
=======
(those lines as they should be)
>>>>>>> REPLACE

----- {file} -----
{src}
----- END -----"""


def git(cwd, *a):
    return subprocess.run(["git"] + list(a), cwd=cwd, capture_output=True, text=True).stdout


def state(path):
    return git(path, "rev-parse", "HEAD") + git(path, "status", "--porcelain", "--untracked-files=no")


def typing():
    cases = json.load(open(os.path.join(HERE, "cases.json")))["cases"]
    main = os.path.dirname(os.path.abspath(git(ROOT, "rev-parse", "--path-format=absolute", "--git-common-dir").strip()))
    before = {p: state(p) for p in (ROOT, main)}
    wt = os.path.join(OUT, "wt")
    if not os.path.isdir(os.path.join(wt, ".git")):
        subprocess.run(["git", "clone", "--quiet", "--shared", "--no-checkout", ROOT, wt], check=True)
        subprocess.run(["git", "remote", "remove", "origin"], cwd=wt, check=True)
    head = git(ROOT, "rev-parse", "HEAD").strip()
    assert git(wt, "remote").strip() == "", "the scratch clone has a remote"
    res = []
    for c in cases:
        subprocess.run(["git", "checkout", "--quiet", "--force", head], cwd=wt, check=True)
        old = git(wt, "show", "%s^:%s" % (c["commit"], c["file"]))
        want = git(wt, "show", "%s:%s" % (c["commit"], c["file"]))
        assert old and want and git(wt, "show", "HEAD:" + c["file"]) == want, "file changed since " + c["commit"]
        open(os.path.join(wt, c["file"]), "w").write(old)
        a = ask(TYPE_SYS, TYPE_ASK.format(file=c["file"], ask=c["ask"], src=old))
        new, why = score.apply_blocks(old, score.parse_blocks(a["text"]))
        r = {"case": c, "secs": a["secs"], "prompt_tokens": a["prompt_tokens"], "prompt_tps": a["prompt_tps"],
             "gen_tokens": a["gen_tokens"], "gen_tps": a["gen_tps"], "peak_gb": a["peak_gb"], "answer": a["text"],
             "applied": new is not None, "why_not": why}
        if new is not None:
            open(os.path.join(wt, c["file"]), "w").write(new)
            r["same_as_commit"] = [l.rstrip() for l in new.splitlines()] == [l.rstrip() for l in want.splitlines()]
            r["diff"] = git(wt, "diff", "--", c["file"])
            keep = os.path.join(OUT, "typed", c["commit"])
            os.makedirs(keep, exist_ok=True)
            open(os.path.join(keep, os.path.basename(c["file"])), "w").write(new)
        if new is not None and r["same_as_commit"] and not os.environ.get("OC_LOCALMODEL_CHECK_ALL"):
            r["check"] = "not run: the file is the commit's own, line for line (its check is the commit's)"
            r["check_pass"] = None
        elif new is not None:
            run =subprocess.run(["python3", "tools/check.py", c["check"]], cwd=wt, capture_output=True, text=True,
                                 env=dict(os.environ, OC_SLOT=os.environ.get("OC_SLOT", "6")), timeout=900)
            r["check"] = run.stdout.strip().splitlines()[-1] if run.stdout.strip() else "no output"
            r["check_pass"] = run.returncode == 0
        print("TYPE %s %s: %s; %s; %d prompt tokens at %.0f/s, %d out at %.1f/s, %.0f s" % (
            c["commit"], c["file"], "applied" if new is not None else "NOT APPLIED (%s)" % why,
            r.get("check", "no check run"), a["prompt_tokens"], a["prompt_tps"], a["gen_tokens"], a["gen_tps"], a["secs"]), flush=True)
        res.append(r)
    after = {p: state(p) for p in (ROOT, main)}
    fence = before == after
    print("FENCE: %s (this checkout and the main one: HEAD and tracked files before and after)" % ("held" if fence else "BROKEN"))
    json.dump({"fence_held": fence, "cases": res}, open(os.path.join(OUT, "results-type.json"), "w"), indent=1)
    return res


if __name__ == "__main__":
    job, args = (sys.argv[1] if len(sys.argv) > 1 else ""), sys.argv[2:]
    if job not in ("digest", "type", "all"):
        print(__doc__)
        sys.exit(2)
    t0 = time.time()
    if job in ("type", "all"):
        typing()
    if job in ("digest", "all"):
        digest(args)
    print("BENCH done in %.0f s; model load %.1f s" % (time.time() - t0, _m.get("load_s", 0)))
