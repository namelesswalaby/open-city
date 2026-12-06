#!/usr/bin/env python3
"""Roles and usage for the watchers (tools/watch.sh, tools/watch.ps1).

  watch_role.py resolve "<queue line>"   one tab-separated line: role model effort minutes brief
  watch_role.py name <role>                its name (Bea for builder)
  watch_role.py tools <role>             the --allowedTools entries of the role, one a line
  watch_role.py digest <machine> <role> <model> <effort> <label>
                                         reads `claude -p --output-format json` on stdin; prints the
                                         session's text, then one line `STATUS: ok|login|error`;
                                         appends a line to .test/usage.csv (cost, tokens, turns)
Ends with WATCHROLE: PASS|FAIL when run as `watch_role.py selftest`."""
import csv, json, os, re, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CFG = json.load(open(os.path.join(HERE, "roles.json"), encoding="utf-8"))
MAC_GODOT = "/Applications/Godot.app/Contents/MacOS/Godot"


def resolve(text):
    role, effort, model = CFG["default"], None, None
    for m in re.finditer(r"\[([A-Za-z]+)(?: ([A-Za-z]+))?\]", text):
        a, b = m.group(1).lower(), (m.group(2) or "").lower()
        byname = {v.get("name", "").lower(): k for k, v in CFG["roles"].items()}
        if a in byname:
            a = byname[a]
        if a in CFG["roles"] or a in CFG["models"]:
            if a in CFG["roles"]:
                role = a
            else:
                role, model = "builder", a
            effort = b if b in CFG["efforts"] else None
            break
    r = CFG["roles"][role]
    return role, model or r["model"], effort or r["effort"], int(os.environ.get("OC_WATCH_MINUTES") or r["minutes"]), r["brief"]


def tools(role):
    godot = os.environ.get("OC_GODOT") or MAC_GODOT
    return [t.replace("{godot}", godot) for t in CFG["tool_sets"][CFG["roles"][role]["tools"]]]


def digest(machine, role, model, effort, label, raw):
    status, text = "error", raw.strip()
    try:
        d = json.loads(raw)
        text = str(d.get("result", ""))
        status = "error" if d.get("is_error") else "ok"
        u = d.get("usage", {}) or {}
        path = os.path.join(ROOT, ".test", "usage.csv")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        new = not os.path.exists(path)
        with open(path, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["time", "machine", "role", "model", "effort", "cost_usd", "turns", "seconds", "input", "output", "cache_read", "cache_write", "status", "label"])
            w.writerow([time.strftime("%F %T"), machine, role, model, effort, d.get("total_cost_usd"), d.get("num_turns"),
                        round((d.get("duration_ms") or 0) / 1000), u.get("input_tokens"), u.get("output_tokens"),
                        u.get("cache_read_input_tokens"), u.get("cache_creation_input_tokens"), d.get("subtype"), label[:60]])
    except ValueError:
        # no JSON: a session killed by the time limit, or not signed in. It still gets its row.
        path = os.path.join(ROOT, ".test", "usage.csv")
        os.makedirs(os.path.dirname(path), exist_ok=True)
        new = not os.path.exists(path)
        with open(path, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["time", "machine", "role", "model", "effort", "cost_usd", "turns", "seconds", "input", "output", "cache_read", "cache_write", "status", "label"])
            w.writerow([time.strftime("%F %T"), machine, role, model, effort, "", "", "", "", "", "", "", "nojson", label[:60]])
    if any(t in raw for t in ("Not logged in", "OAuth access token has expired", "Failed to authenticate", "Please run /login")):
        status = "login"
    return text, status


def note(inbox, line, path="NOW.md"):
    """Append one line to the end of an inbox section of NOW.md (in the current folder)."""
    text = open(path, encoding="utf-8").read()
    head = "## " + inbox + "\n"
    i = text.index(head)
    j = text.find("\n## ", i + len(head))
    j = len(text) if j < 0 else j
    text = text[:j].rstrip("\n") + "\n\n" + line.strip() + "\n" + text[j:]
    open(path, "w", encoding="utf-8").write(text)


def main(argv):
    cmd = argv[1] if len(argv) > 1 else ""
    if cmd == "resolve":
        print("\t".join(str(x) for x in resolve(argv[2] if len(argv) > 2 else "")))
    elif cmd == "name":
        print(CFG["roles"].get(argv[2], {}).get("name", argv[2]))
    elif cmd == "tools":
        print("\n".join(tools(argv[2])))
    elif cmd == "digest":
        text, status = digest(argv[2], argv[3], argv[4], argv[5], argv[6] if len(argv) > 6 else "", sys.stdin.read())
        print(text[:4000])
        print("STATUS: " + status)
    elif cmd == "note":
        note(argv[2], argv[3])
    elif cmd == "selftest":
        bad = []
        def check(name, ok):
            if not ok:
                bad.append(name)
        check("untagged is the default role", resolve("1. **x**")[0] == "builder")
        check("role tag", resolve("1. [architect] x")[:3] == ("architect", "fable", "high"))
        check("role and effort", resolve("1. [builder high] x")[:3] == ("builder", "opus", "high"))
        check("a model alone", resolve("1. [fable] x")[:3] == ("builder", "fable", "medium"))
        check("model and effort", resolve("1. [fable high] x")[:3] == ("builder", "fable", "high"))
        check("a name stands for its role", resolve("1. [bea high] x")[:3] == ("builder", "opus", "high") and resolve("1. [vera] x")[0] == "verifier")
        check("every name begins with its department's letter", all(v["name"][0] == v["dept"][0] for v in CFG["roles"].values()))
        check("other brackets are skipped", resolve("1. [ask] y [verifier] x")[0] == "verifier")
        check("bad effort is ignored", resolve("1. [opus banana] x")[2] == "medium")
        check("every role has real tools", all(tools(r) for r in CFG["roles"]))
        check("an expired sign-in is seen", digest("t", "builder", "opus", "medium", "", "Failed to authenticate. API Error: 401 OAuth access token has expired")[1] == "login")
        check("login is seen", digest("t", "builder", "opus", "medium", "", "Not logged in · Please run /login")[1] == "login")
        import tempfile
        d = tempfile.mkdtemp(); f = os.path.join(d, "NOW.md")
        open(f, "w").write("# x\n\n## Back to Claudia\n\n- a\n\n## Next\n\n- b\n")
        note("Back to Claudia", "- new", f)
        got = open(f).read()
        check("a note goes at the end of its own section", got.index("- new") > got.index("- a") and got.index("- new") < got.index("## Next"))
        check("the verifier has no Edit", "Edit" not in tools("verifier") and "Write" not in tools("verifier"))
        print("WATCHROLE: " + ("PASS" if not bad else "FAIL: " + "; ".join(bad)))
        return 0 if not bad else 1
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
