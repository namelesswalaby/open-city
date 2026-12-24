#!/usr/bin/env python3
"""A DEVLOG entry's verdicts come from the runs themselves (Emmett, 2026-12-23; Iteration 1099's entry said a check passed that had failed).

  python tools/verdicts.py run <name> [--secs N] [--log F] [--guest-log F] -- <command ...> [++ <the guest's command ...>]
      runs a check and keeps the record: the command, its exit code, the log, the commit, and what this change is made of. The guest starts
      6 s after the host. `--log`: where the log is wanted as well. Refused when Godot's import of a model or a sound is older than its file.
  python tools/verdicts.py entry <body.md> <out.md> [number]     puts the verdicts in; exit 9 and the reasons when one is not so
  python tools/verdicts.py hook                                  git's pre-push lines on stdin: the entries that go to main, checked again
  python tools/verdicts.py --selftest [--break=<hole>]           made runs and entries: VERDICTS: PASS or FAIL
  python tools/verdicts.py --guards                              each guard (BREAKS) taken out alone, four at a time (about 15 minutes):
                                                                 VERDICTS_GUARDS: PASS when the self-test failed every time
  (start <folder> <name>, end <folder> <name> <exit codes> <logs>: the older way, kept until every landing script uses `run`. The hook does
  not take a record made that way, because its exit codes are whatever it was told.)

In a body:
  {{PASS name}}         the run's own last verdict. Refused unless it passed, on the files that land.
  {{RED name | why}}    a check that is red and lands all the same, with the reason. Refused if it passed.
  {{FAIL name | what}}  a made fault, or the old state failing. The fault's switch is put in; without one, `what` says what was broken.
  {{RAN name}}          a run that measures and judges nothing.
Each is written out with its run, "ARREST: PASS (run 3f2a9c1d04)". The load check is a run like the rest.

What is held to it:
  - a run is judged again from its log when it is cited, by the sweep's own judge and patterns when its command is one of the sweep's checks,
    and any other by its last "NAME: PASS" or "NAME: FAIL" line, exit code 0 and no script error. "PASS (0 verdicts)" judged nothing and is no PASS. A guest's log must hold something, and no FAIL;
  - a run with a switch more than the sweep's check has (`--only=...`) is a part of it, or something else beside it: the entry says the switch, and
    the check cannot be named by it. A check that wants a guest is no PASS without one;
  - a name stays with its command, so one check's run cannot be cited as another's; a check or a tag named under Verified must be one that
    a run on that point is of; no word of a verdict (passed, green) stands on such a point beside what the script puts in;
  - what ran elsewhere stands under a heading of its own, "**Run on another machine.**", each line with the machine, the commit and the run's
    number, and how it ended in the writer's plain words. This script has no record of it and says nothing about it;
  - every point under Verified carries a run, or begins with how it is known: "Read:", "Counted:", "Looked at:". Those claim no verdict;
  - the files that land are the bytes that ran. Main may move underneath; the entry then says on which main the run was.
    Left out: DEVLOG.md, NOW.md, docs/, staging/, tools/sweep.json, .import, .uid and .log files, and the version in project.godot.

What a landing needs (Emmett, 2026-12-24: a piece lands when it loads and its own checks pass):
  - the load check, passed on the main it lands on, when the change has a file in core/ or mods/;
  - its own check, passed and still standing there. A part of a larger check counts when it is the part that covers the piece
    (`--oxwater-only=ground`, one square's walk); that it does cover it is the writer's word, this script cannot know. It is asked for when a run
    is kept from an older main; for the game or a piece of the map (MAP_PIECE) it must be a check of the game, not a maker or a self-test.
Any other run from an older main may be cited all the same: a long whole one is history, and the entry says so, on which main it was and what
moved since. Long whole runs are made on main after the landing, and a red there is a job at once.

A run on an older main still stands unless
  - it ended more than KEPT_HOURS ago (so far a warning, WHOLE);
  - the script or the scene it ran changed underneath (a game's switch counts as the script core/main.gd starts for it, and the tools that one names), or a model or a block that this change's own scenes use;
  - this change is a piece of the map (MAP_PIECE), and something that shapes the ground, the water or a cut moved underneath: a file in
    SHAPERS or one of SHAPING_KEYS in region.json, wherever it is; or a square, a street, a home, a cut, a way or a water (PLACED_KEYS)
    within NEAR squares of its own, or one whose place cannot be read. (Until 2026-12-24 a cut counted wherever it was; one kilometres away sent six yards back.)
The makers (tools/make_*.py) are not among the shapers: what they make is region.json and the block scenes, which are compared themselves.

At the push (`hook`, called by tools/hooks/pre-push) these are refused: a verdict that is not the run's own words, a run in which a group says
FAIL, and a run named by its number in the writer's own words whose record says FAIL ({{FAIL}} or {{RED}} is how such a run is cited).
The rest, on which files and which main it ran and how old it is, is printed as a warning there until WHOLE is True (Emmett, 2026-12-24).

A piece of the map writes the files in SHARED again, as every other one does, so they are not compared whole: what counts is what the
piece changes in them, its difference from the main it sits on (Emmett, 2026-12-23 night). region.json must be, byte for byte, what
tools/make_region.py writes in the tree that lands (20 s; at `entry`, not at the push).

What it cannot do:
  - whoever can write files on their own machine can write a false log and cite it. Nobody elsewhere sees the log, only its number;
  - it knows the common words for a verdict, not every way to say one;
  - it asks for one check of the piece that still stands, and takes the writer's word that it covers the piece;
  - on an older main it sees the files named above and no others: a change to another part of core/ underneath is not seen;
  - painted.json's maker cannot write elsewhere, so a hand's edit there is not seen here; its own check is `tools/make_painted_json.py`.

The records are kept in the clone's .git/verdicts (OC_VERDICTS: another folder), never in the repository. The logs are packed, and the
oldest go when they pass KEPT_MB. `python tools/verdicts.py show <run>` prints one with the machine's folders taken out, for a reader
elsewhere who asks for it."""
import sys, subprocess, re, json, os, time, hashlib, collections, difflib, signal, tempfile, gzip

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True

# --- the numbers and the lists (one place, to be read and argued with) ---
KEPT_HOURS = 3                      # a run on an older main counts this long after it ended
WHOLE = False                       # until Oxgate's town core is on main (Emmett, 2026-12-24): at the push, which files a run was made on and how old it is are
                                    # only warned of. True: they refuse. A verdict that is not the run's own words is refused either way
KEPT_MB = 300                       # the logs kept on this machine
LOADS = ('load', 'load_solo')        # they look whether the city stands, and are no check of the game
HOOK_SECONDS = 120                  # a push that takes longer to look at is refused, never passed
MAP_PIECE = re.compile(r'^(mods/base/(maps|blocks|models|ways)/|mods/base/painted\.json$|tools/make_)')
REGION = 'mods/base/maps/region.json'
GAME_FILE = re.compile(r'^(core|mods)/')
SHARED = {REGION: 'json', 'mods/base/painted.json': 'json', 'tools/make_region.py': 'lines'}      # every map piece writes its own part of these
SHAPERS = re.compile(r'^(core/(city|city_shape|square'      # the ground's height, a square's shape, the water over a place
                     r'|earthworks|ways'                    # pits, banks and cuts; a road's cuts, banks and decks
                     r'|held_water|buoyancy'                # water above the map's own; what floats on it
                     r'|baked|bake_ahead)\.gd'              # the stored city: the ground as it was built
                     r'|core/blocks/.*\.gd|mods/base/ways/.*\.json)$')
SHAPING_KEYS = ('cell_size', 'extent', 'water_level', 'seabed', 'country', 'region_rules', 'rivers', 'canals', 'lines', 'heights')
PLACED_KEYS = ('cells', 'roads', 'main_roads', 'homes', 'grid', 'districts', 'junctions', 'earthworks', 'ways', 'waters')      # every map piece adds to these: what changed counts by its place
LOOKS = 'mods/base/ways/ways_look.json'
NEAR = 3                            # squares of 100 m between a change in PLACED_KEYS and this piece's own
# ---
SKIP = re.compile(r'^(DEVLOG\.md|NOW\.md|docs/.*|staging/.*|tools/sweep\.json)$|\.(import|uid|log)$')
VERSION = re.compile(rb'^config/version=.*$', re.M)
KNOWN_BY = re.compile(r'^(Read|Counted|Looked at)\b[^:\n]{0,80}:')
VER = re.compile(r'^([A-Z][A-Za-z0-9_\- ]*?): (PASS|FAIL)\b(.*)$', re.M)
TAG = re.compile(r'\(run ([0-9a-f]{10})[^()]*\)')
BARE = re.compile(r'\brun `?([0-9a-f]{10})\b')     # a run's number in the writer's own words
MARK = re.compile(r'\{\{(PASS|RED|FAIL|RAN) ([^|{}]+?)(?:\|([^{}]*))?\}\}')
RED = '. Red, and landed all the same: '


def git(w, *a):
    return subprocess.run(['git', '-C', w, *a], capture_output=True, check=True).stdout.decode('utf-8', 'replace')


def records(w):
    d = os.environ.get('OC_VERDICTS') or os.path.join(os.path.realpath(os.path.join(w, git(w, 'rev-parse', '--git-common-dir').strip())), 'verdicts')
    os.makedirs(os.path.join(d, 'logs'), exist_ok=True)
    return d


def content(w, rev, name):
    """A file's bytes in a commit, or in the folder when rev is None; None when it is not there."""
    if rev is None:
        p = os.path.join(w, name)
        return open(p, 'rb').read() if os.path.isfile(p) else None
    r = subprocess.run(['git', '-C', w, 'cat-file', 'blob', f'{rev}:{name}'], capture_output=True)
    return r.stdout if r.returncode == 0 else None


def sha(name, b):
    if b is None:
        return 'gone'
    return hashlib.sha1(VERSION.sub(b'', b) if name == 'project.godot' else b).hexdigest()


def canon(x): return json.dumps(x,sort_keys=True,separators=(',',':'))
def differ(a,b,path=''):
    """What b has that a has not, and the other way: the same list for the same edit, whatever else stands in the file."""
    if a==b: return []
    if isinstance(a,dict) and isinstance(b,dict):
        out=[]
        for k in sorted(set(a)|set(b)):
            if k not in a: out.append(f'{path}/{k} new {canon(b[k])}')
            elif k not in b: out.append(f'{path}/{k} gone {canon(a[k])}')
            else: out+=differ(a[k],b[k],f'{path}/{k}')
        return out
    if isinstance(a,str) and isinstance(b,str) and len(a)==len(b)>8: return [f'{path}:{n} {x}>{y}' for n,(x,y) in enumerate(zip(a,b)) if x!=y]     # (a grid's row)
    if isinstance(a,list) and isinstance(b,list):
        if len(a)==len(b) and not any(isinstance(x,dict) for x in a+b):
            return [q for n,(x,y) in enumerate(zip(a,b)) for q in differ(x,y,f'{path}[{n}]')]
        ca,cb=[canon(x) for x in a],[canon(x) for x in b]; na,nb=collections.Counter(ca),collections.Counter(cb); less,more=na-nb,nb-na
        def rest(l,take):
            t=collections.Counter(take); o=[]
            for x in l:
                if t[x]: t[x]-=1
                else: o.append(x)
            return o
        out=[f'{path} - {x}' for x in ca if x in less]+[f'{path} + {x}' for x in cb if x in more]
        if rest(ca,less)!=rest(cb,more): out.append(f'{path} the rest in another order: {hashlib.sha1(canon(b).encode()).hexdigest()}')
        return out
    return [f'{path} {canon(a)} > {canon(b)}']


def own_part(w, rev, base, name):
    """A shared file: what this change does to it."""
    old, new = [(content(w, r, name) or b'').decode('utf-8', 'replace') for r in (base, rev)]
    if SHARED[name] == 'json':
        try:
            d = differ(json.loads(old or 'null'), json.loads(new or 'null'))
        except ValueError:
            d = ['not JSON: ' + new]
    else:
        d = [l for l in difflib.unified_diff(old.splitlines(), new.splitlines(), lineterm='', n=0) if not l.startswith(('---', '+++', '@@'))]
    return hashlib.sha1('\n'.join(d).encode()).hexdigest()


def boxes(key, old, new):
    """Where the map differs in one of PLACED_KEYS, as boxes of squares; None in the list for a place that cannot be read."""
    if old == new:
        return []
    out = []
    try:
        if key in ('grid', 'districts'):
            if {k: v for k, v in old.items() if k != 'rows'} != {k: v for k, v in new.items() if k != 'rows'} or len(old['rows']) != len(new['rows']):
                return [None]
            ox, oz = old['origin']
            for z, (p, q) in enumerate(zip(old['rows'], new['rows'])):
                if len(p) != len(q):
                    return [None]
                out += [(ox + x, oz + z) * 2 for x, (m, n) in enumerate(zip(p, q)) if m != n]
            return out
        if key == 'junctions':
            if {k: v for k, v in old.items() if k != 'corners'} != {k: v for k, v in new.items() if k != 'corners'}:
                return [None]
            old, new = old['corners'], new['corners']
        if key in ('earthworks', 'ways', 'waters'):
            return land_boxes(key, old, new)
        a, b = collections.Counter(map(canon, old)), collections.Counter(map(canon, new))
        for x in map(json.loads, list((a - b) + (b - a))):
            if key == 'junctions':
                out.append(tuple(x[:4]))
                continue
            ps = {'cells': lambda: [x['at']], 'homes': lambda: [[c / 100 for c in x['at']]], 'roads': lambda: x, 'main_roads': lambda: x['run']}[key]()
            out.append((min(p[0] for p in ps), min(p[1] for p in ps), max(p[0] for p in ps), max(p[1] for p in ps)))
    except (KeyError, TypeError, IndexError, ValueError, AttributeError):
        return [None]
    return out


def only_more(old, new):
    """Has the ways' look only been given new looks? A new one is worn only by a way that changed as well, and that one is looked at by its place."""
    try:
        a, b = json.loads(old), json.loads(new)
        return all(k in b and b[k] == a[k] for k in a)
    except (TypeError, ValueError):
        return False


def land_boxes(key, old, new):
    """The same for a cut, a way or a water, whose lines are in metres (a water's own squares are squares): a box for each stretch between two of
    its points, or for the whole of a cut. Of a way that only runs otherwise in places, those places. One without a line cannot be placed."""
    a, b = [canon(x) for x in old], [canon(x) for x in new]
    both = set(a) & set(b)
    if [x for x in a if x in both] != [x for x in b if x in both]:
        return [None]                                   # (the later cut wins: their order is part of the ground)
    def lines(x):
        """Each list of points in it, wherever it stands."""
        if isinstance(x, dict):
            return [l for v in x.values() for l in lines(v)]
        if isinstance(x, list) and x and all(isinstance(p, list) and len(p) in (2, 3) and all(isinstance(c, (int, float)) for c in p) for p in x):
            return [x]
        return [l for v in x for l in lines(v)] if isinstance(x, list) else []
    def box(ps, m=100):
        return (min(p[0] for p in ps) / m, min(p[1] for p in ps) / m, max(p[0] for p in ps) / m, max(p[1] for p in ps) / m)
    def stretches(run):
        return [box(run[i:i + 2]) for i in range(max(1, len(run) - 1))]
    out = []
    was, now = [{x['name']: x for x in map(json.loads, l) if canon(x) not in both} for l in (a, b)]
    for n in sorted(set(was) | set(now)):
        x, y = was.get(n), now.get(n)
        if key == 'ways':
            runs = [stretches(e['run']) for e in (x, y) if e]
            if x and y and {**x, 'run': 0} == {**y, 'run': 0}:
                runs = [[q for q in runs[0] if q not in runs[1]], [q for q in runs[1] if q not in runs[0]]]
            out += [q for l in runs for q in l]
            continue
        for e in filter(None, (x, y)):
            got = [box(e['cells'], 1)] if e.get('cells') else []
            got += [q for l in lines({k: v for k, v in e.items() if k not in ('cells', 'banks', 'ways')}) for q in ([box(l)] if key == 'earthworks' else stretches(l))]
            out += got or [None]
    return out


def moved(w, rev, base, was, files):
    """What makes a run on the main `was` owed again now that the change sits on `base`: [reason]."""
    if was == base:
        return []
    out, now = [], [content(w, rev, n) or b'' for n in files if n.endswith(('.tscn', '.json')) and n not in SHARED]
    under = set(git(w, 'diff', '--name-only', '--no-renames', was, base).splitlines())
    used = {m.decode() for b in now for m in re.findall(rb'res://([^"\']+)', b)}
    out += [f for f in sorted(used & under)]
    if not any(MAP_PIECE.search(f) for f in files):
        return out
    out += [f for f in sorted(under) if SHAPERS.search(f) and not (f == LOOKS and only_more(content(w, was, f), content(w, base, f)))]
    x, y, mine = [json.loads(content(w, r, REGION) or b'{}') for r in (was, base, rev)]
    out += [f'region.json "{k}"' for k in SHAPING_KEYS if x.get(k) != y.get(k)]
    own = [b for k in PLACED_KEYS for b in boxes(k, y.get(k), mine.get(k))]
    blocks = {'base:' + os.path.splitext(os.path.basename(f))[0] for f in files if f.startswith('mods/base/blocks/')}
    own += [tuple(c['at']) * 2 for c in mine.get('cells', []) if c.get('block') in blocks]
    for k in PLACED_KEYS:
        for b in boxes(k, x.get(k), y.get(k)):
            if b is None or not own or None in own:
                out.append(f'region.json "{k}", in a place that cannot be compared')
            elif any(b[0] - NEAR <= o[2] and o[0] <= b[2] + NEAR and b[1] - NEAR <= o[3] and o[1] <= b[3] + NEAR for o in own):
                out.append(f'region.json "{k}" near its own squares, at {list(b[:2])}')
    return list(dict.fromkeys(out))


def remade(w):
    """Is region.json what its maker writes in this tree? Written to another folder; the tree is not touched."""
    with tempfile.TemporaryDirectory() as t:
        code = "import sys; sys.path.insert(0,'tools'); sys.argv=['make_region.py']; import make_region as m; m.OUT=%r; m.PICTURE=%r; m.write()" % (t + '/region.json', t + '/ways.svg')
        r = subprocess.run([sys.executable, '-B', '-c', code], cwd=w, capture_output=True, text=True)
        p = t + '/region.json'
        return r.returncode == 0 and os.path.isfile(p) and open(p, 'rb').read() == content(w, None, REGION)


def change(w, rev=None):
    """What this change is made of: the folder against the main it sits on, or a commit against its parent."""
    base = git(w, 'merge-base', 'HEAD', 'origin/main').strip() if rev is None else git(w, 'rev-parse', rev + '^').strip()
    names = set(git(w, 'diff', '--name-only', '--no-renames', '-z', base, *([rev] if rev else [])).split('\0')) - {''}
    if rev is None:
        names |= set(git(w, 'ls-files', '-o', '--exclude-standard', '-z').split('\0')) - {''}
    files, numbered = {}, {}
    for n in sorted(names):
        if SKIP.search(n):
            continue
        b = content(w, rev, n)
        if n == 'project.godot' and sha(n, b) == sha(n, content(w, base, n)):
            continue                                    # only the version is another
        files[n] = sha(n, b)
        if b and b'@@N@@' in b:                         # (a landing puts its number there)
            numbered[n] = [i for i, l in enumerate(b.split(b'\n')) if b'@@N@@' in l]
    return {'base': base, 'files': files, 'numbered': numbered, 'parts': {n: own_part(w, rev, base, n) for n in files if n in SHARED}}


def old_imports(w):
    """The models, pictures and sounds whose file changed after Godot last imported it: the game would run on the old ones."""
    bad, now = [], {}
    f_known = os.path.join(records(w), 'imports-%s.json' % hashlib.sha1(os.path.realpath(w).encode()).hexdigest()[:10])
    try:
        known = json.load(open(f_known, encoding='utf-8'))
    except (OSError, ValueError):
        known = {}
    def ask(p, how):
        """What `how` says of a file, remembered while the file is untouched (its size and the disk's own time of its last change)."""
        i = os.stat(p)
        k = [i.st_size, i.st_mtime_ns, i.st_ctime_ns, i.st_ino]
        now[p] = known[p] if known.get(p, [0])[0] == k else [k, how(p)]
        return now[p][1]
    def made(p):
        m = re.search(r'path(?:\.[a-z0-9_]+)?="res://(\.godot/imported/[^"]+?-[0-9a-f]{32})[^"]*"', open(p, encoding='utf-8', errors='replace').read())
        return m[1] if m else ''
    def source(p):
        m = re.search(r'source_md5="(\w+)"', open(p).read())
        return m[1] if m else ''
    for d, dirs, fs in os.walk(os.path.join(w, 'mods')):
        for f in fs:
            if not f.endswith('.import'):
                continue
            p = os.path.join(d, f)
            m = ask(p, made)
            md = os.path.join(w, m + '.md5')
            if not m or not os.path.isfile(md) or not os.path.isfile(p[:-7]):
                continue
            was = ask(md, source)
            if was and was != ask(p[:-7], lambda q: hashlib.md5(open(q, 'rb').read()).hexdigest()):
                bad.append(f[:-7])
    if now != known:
        json.dump(now, open(f_known, 'w', encoding='utf-8'))
    return bad


# --- a run and what it said ---
LEFT_OUT = ('--port=', '--bake-dir=')       # out of a run's command, and out of the check's own line in sweep.json too


def plain(tokens):
    """A command without what changes from run to run: the port, the folder, the kept city's own folder, where Godot or Python lives."""
    out, skip = [], False
    for i, x in enumerate(tokens):
        if skip:
            skip = False
        elif x == '--path':
            skip = True
        elif not x.startswith(LEFT_OUT):
            out.append(os.path.basename(x.replace('\\', '/')) if i == 0 or tokens[i - 1] == '++' else x)
    return out


def is_game(cmd):
    return any('godot' in os.path.basename(x.replace('\\', '/')).lower() for x in cmd[:2])


def scripts(cmd):
    """The files of the project a command names: its script, or its scene with the script beside it."""
    out = set()
    for x in cmd:
        x = x.replace('\\', '/').replace('res://', '')
        if re.fullmatch(r'(tools|core|mods)/[\w./-]+\.(py|gd|tscn)', x):
            out |= {x} | ({x[:-5] + '.gd'} if x.endswith('.tscn') else set())
    return out


def switched(w, cmd):
    """The scripts a game's switches start: core/main.gd says which, in `arg == "--arrest"` and the load() under it. With the tools those name."""
    def text(f):                                        # (a tree of tools alone has no core/ in it)
        return (content(w, None, f) or content(w, 'HEAD', f) or b'').decode('utf-8', 'replace')
    on = {x.split('=')[0] for x in cmd if x.startswith('--')}
    out, here = set(), False
    for l in text('core/main.gd').splitlines():
        if re.match(r'\s*(el)?if\b.*\barg\b', l):
            here = bool(on & {x.rstrip('=') for x in re.findall(r'"(--[\w-]+=?)"', l)})
        if here:
            out |= set(re.findall(r'load\("res://(tools/[\w/]+\.gd)"\)', l))
    for f in list(out):
        out |= set(re.findall(r'load\("res://(tools/[\w/]+\.gd)"\)', text(f)))
    return out


def sweep_checks(w):
    b = content(w, None, 'tools/sweep.json')
    return json.loads(b)['checks'] if b else []


def flat(l):
    return [x for a in l for x in (a if isinstance(a, list) else [a])]


def which_check(w, cmd):
    """(the sweep's check this command is, its made faults, what else was asked of it): the check that explains most of the command."""
    t = plain(cmd)
    best = None
    if not t:
        return None, [], []
    for c in sweep_checks(w):
        need = [x for x in (c['cmd'][1:] if 'cmd' in c else c.get('godot', []) + c.get('args', []) + c.get('guest', [])) if not x.startswith(LEFT_OUT)]
        if not need or collections.Counter(need) - collections.Counter(t):
            continue
        if ('cmd' not in c) != is_game(t):
            continue
        if best is None or len(need) > len(best[1]):
            best = (c, need)
    if is_game(t) and '++' not in t:                    # the host's half of a check that wants a guest, run alone, is that check
        for c in sweep_checks(w):
            half = [x for x in c.get('godot', []) + c.get('args', []) if not x.startswith(LEFT_OUT)]
            if c.get('guest') and len(half) > len(best[1] if best else []) and not collections.Counter(half) - collections.Counter(t):
                best = (c, half)
    known = set(flat(best[0].get('break', [])) + flat(best[0].get('guest_break', []))) if best else set()
    faults = [x for x in t if x in known or re.match(r'--[\w-]*break(=|$)', x)]
    if not best:
        return None, faults, []
    rest = collections.Counter(t[1:]) - collections.Counter(best[1]) - collections.Counter(faults)
    second = [t[i + 1] for i, x in enumerate(t[:-1]) if x == '++']                  # the guest's own program
    for x in list(rest):
        if x in second or x in ('--headless', '--', '++', '--join=127.0.0.1') or 'godot' in os.path.basename(x).lower():
            del rest[x]
    return best[0], faults, sorted(rest)


# "PASS (0 verdicts)": the run found nothing to judge (Spare's `bake`, 2026-12-24). "PASS (0 failed)" counts the faults, and is one.
NOTHING = re.compile(r'\s*\(0 (?!(small |new |more )?(fail|fault|error|wrong|bad|red|miss|broken|gap|problem|differ|over|out|left|lost|too|not)\w*)\w')


def last_verdict(logs):
    """The last verdict line of the first log; a FAIL of the same tool, or any in the guest's, wins."""
    v = [x for x in VER.findall(logs[0]) if x[0].split()[0].isupper() and not x[0].endswith((' ok', ' FAIL'))]
    if not v:
        return None
    bad = [x for x in VER.findall(logs[0]) if x[1] == 'FAIL' and x[0].split()[0] == v[-1][0].split()[0]]
    for g in logs[1:]:
        bad += [x for x in VER.findall(g) if x[1] == 'FAIL'] + [(m[0].split(':')[0], 'FAIL', '') for m in re.finditer(r'^[A-Z][A-Z0-9_]+ (guest )?FAIL\b[^\n]*', g, re.M)]
    return bad[-1] if bad else v[-1]


def short(x):
    """What stands behind a verdict, whole up to 240 characters; cut, it says so ("PASS ; KNOWN GAP, not passed: ..." must not lose its second half unseen)."""
    return x if len(x) <= 240 else x[:200].rstrip() + ' [cut: %d characters more in its log]' % (len(x) - 200)


def kept_log(d, f):
    try:
        return gzip.decompress(open(os.path.join(d, 'logs', f), 'rb').read())
    except (OSError, EOFError, ValueError):
        return None


def judged(w, r, d):
    """(passed, what the run said), worked out again from the kept logs."""
    logs = []
    for f, h in r['logs']:
        b = kept_log(d, f)
        if b is None or hashlib.sha1(b).hexdigest() != h:
            return False, 'its kept log is gone or is not the one that ran'
        logs.append(b.decode('utf-8', 'replace').replace('\r\n', '\n'))
    c, faults, extra = which_check(w, r['command'])
    v = last_verdict(logs)
    said = f"{v[0]}: {v[1]}{(' ' + short(v[2].strip())) if v[2].strip() else ''}" if v else None
    if v and v[1] == 'PASS' and NOTHING.match(v[2]):
        return False, said + ', and a run that judged nothing is no PASS'
    if v and is_game(r['command']):                     # a check with several groups: the last one's word is not the first one's
        other = [x for x in VER.findall(logs[0]) if x[1] == 'FAIL' and x[0].split()[0] != v[0].split()[0]]
        if other and v[1] == 'PASS':
            return False, f'{other[0][0]}: FAIL{short(other[0][2])}, beside {v[0]}: PASS'
    if any(not g.strip() for g in logs[1:]):
        return False, (said or 'no verdict') + ', and the guest\'s log is empty'
    if r['cut']:
        return False, 'cut off at its time limit'
    if c and c.get('guest') and len(logs) < 2:
        return False, (said or 'no verdict') + f", and {c['name']} wants a guest: none was started"
    if c:
        if extra:                                       # a part of the check, or more than it: held to the sweep's lines as well, but its own verdict is what counts
            c = {k: x for k, x in c.items() if k not in ('count', 'exit', 'order')}
            c['pass'] = '' if v else c['pass']
        sys.path.insert(0, HERE)
        import sweep
        word, why = sweep.judge(c, logs[0].splitlines(), r['exits'][0], False, logs[1].splitlines() if len(logs) > 1 else None)
        if not v:
            m = [l for l in logs[0].splitlines() if re.search(c['pass'], l)]
            said = f"{(m[-1][:90] if m else c['name']).strip().rstrip(':')}: {word}"
        if word != 'PASS':
            return False, said if ': FAIL' in said else f'{said}, and the sweep\'s judge says FAIL, {why}'
        if 'exit' in c:
            return True, said
    errors = sum(len(re.findall(r'SCRIPT ERROR|Parse Error', x)) for x in logs)
    if not said:
        return False, 'no verdict (exit %s)' % '/'.join(map(str, r['exits']))
    if (v and v[1] == 'FAIL') or any(r['exits']) or errors:
        return False, said if ': FAIL' in said else f"{said}, exit {'/'.join(map(str, r['exits']))}, script errors {errors}"
    return True, said


def hidden(r, d, ok):
    """True when a run may not be cited as if it had only measured: a verdict in its log says FAIL, it was cut off, or it ended with an error."""
    logs = [(kept_log(d, f) or b'').decode('utf-8', 'replace') for f, _ in r['logs']]
    return not ok and bool(r['cut'] or any(r['exits']) or any(x[1] == 'FAIL' for g in logs for x in VER.findall(g)))


def asked(w, r):
    """The switches a run had beyond the sweep's check, as the entry says them; '' for the check itself."""
    c, _, extra = which_check(w, r['command'])
    say = [x if not re.search(r'[()\\/|{}]', x) else x.split('=')[0] + '=...' if re.match(r'--[\w-]+=', x) else '...' for x in extra]
    return f", with {' '.join(say)[:160]}" if c and say else ''


def keep(d, r, name, outs):
    r['logs'], r['clock'] = [], time.time()
    raw = [open(o, 'rb').read() if os.path.isfile(o) else b'' for o in outs]
    r['id'] = hashlib.sha1(json.dumps([name, r['command'], r['at'], [hashlib.sha1(b).hexdigest() for b in raw]]).encode()).hexdigest()[:10]
    for k, b in enumerate(raw):
        f = r['id'] + ('.guest.gz' if k else '.gz')
        open(os.path.join(d, 'logs', f), 'wb').write(gzip.compress(b, 6, mtime=0))
        r['logs'].append([f, hashlib.sha1(b).hexdigest()])
    for f in (r['id'], name):
        with open(os.path.join(d, f + '.json.new'), 'w', encoding='utf-8') as o:
            json.dump(r, o, indent=1)
        os.replace(os.path.join(d, f + '.json.new'), os.path.join(d, f + '.json'))
    logs = sorted(((os.path.getmtime(p), os.path.getsize(p), p) for p in (os.path.join(d, 'logs', f) for f in os.listdir(os.path.join(d, 'logs')))), reverse=True)
    size = 0
    for _, n, p in logs:
        size += n
        if size > KEPT_MB * 1e6:
            os.remove(p)


def stop(p):
    if p.poll() is None:
        try:
            if os.name == 'nt':
                subprocess.run(['taskkill', '/PID', str(p.pid), '/T', '/F'], capture_output=True)      # this one and what it started, by its id
            else:
                os.killpg(p.pid, signal.SIGKILL)
        except OSError:
            pass
        p.wait()


def run(a):
    i = a.index('--')
    opt, cmd = a[:i], a[i + 1:]
    name, opt = opt[0], opt[1:]
    o = dict(zip(opt[::2], opt[1::2]))
    if not re.fullmatch(r'[\w.-]+', name) or set(o) - {'--secs', '--log', '--guest-log'} or not cmd:
        print(__doc__)
        return 2
    w = git(os.getcwd(), 'rev-parse', '--show-toplevel').strip()
    d, secs = records(w), float(o.get('--secs', 1200))
    p = os.path.join(d, name + '.json')
    if os.path.isfile(p):
        had = json.load(open(p, encoding='utf-8'))
        if had.get('command') and plain(had['command']) != plain(cmd):
            print(f'verdicts: not run: the name {name} belongs to another command, {" ".join(plain(had["command"]))[:200]}')
            return 76
    lock = os.path.join(d, name + '.running')
    if os.path.isfile(lock) and time.time() < float(open(lock).read() or 0):
        print(f'verdicts: not run: a run named {name} is under way')
        return 76
    parts = [cmd[:cmd.index('++')], cmd[cmd.index('++') + 1:]] if '++' in cmd else [cmd]
    if any(is_game(c) for c in parts):
        old = old_imports(w)
        if old:
            print(f'verdicts: not run: {len(old)} files are newer than Godot\'s import of them, {", ".join(old[:6])}: import first')
            return 76
    open(lock, 'w').write(str(time.time() + secs + 60))
    ps, fs = [], []
    try:
        outs = [o.get('--log') or os.path.join(d, name + '.log')] + ([o.get('--guest-log') or os.path.join(d, name + '.guest.log')] if len(parts) > 1 else [])
        before, t0 = change(w), time.time()
        r = {'name': name, 'how': 'run', 'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'command': cmd, 'commit': git(w, 'rev-parse', 'HEAD').strip(), 'cut': False}
        for k, c in enumerate(parts):
            if k:
                time.sleep(6)
            fs.append(open(outs[k], 'wb'))
            ps.append(subprocess.Popen(c, cwd=w, stdin=subprocess.DEVNULL, stdout=fs[-1], stderr=subprocess.STDOUT, **({} if os.name == 'nt' else {'start_new_session': True})))
        for q in ps:
            try:
                q.wait(max(0.1, t0 + secs - time.time()))
            except subprocess.TimeoutExpired:
                r['cut'] = True
                stop(q)
        r['exits'] = [q.returncode for q in ps]
        r['secs'] = round(time.time() - t0)
    finally:
        for q in ps:
            stop(q)
        for f in fs:
            f.close()
        os.remove(lock)
    after = change(w)
    r.update(change=after, steady=before == after)
    keep(d, r, name, outs)
    ok, said = judged(w, r, d)
    print(f"{name} exit {'/'.join(map(str, r['exits']))} {r['secs']}s | {said} (run {r['id']})" + ('' if r['steady'] else ' | FILES CHANGED WHILE IT RAN'))
    return 124 if r['cut'] else next((x for x in r['exits'] if x), 0)


def start(w, name):
    json.dump(change(w), open(os.path.join(records(w), name + '.start'), 'w'))


def end(w, name, exits, outs):
    d = records(w)
    f = os.path.join(d, name + '.start')
    st, now = json.load(open(f)) if os.path.exists(f) else None, change(w)
    keep(d, {'name': name, 'how': 'by hand', 'at': time.strftime('%Y-%m-%d %H:%M:%S'), 'command': [], 'commit': git(w, 'rev-parse', 'HEAD').strip(), 'cut': '124' in exits,
             'exits': [int(e) for e in exits], 'change': now, 'steady': st == now}, name, outs)
    if st:
        os.remove(f)


# --- an entry ---
class Landing:
    """What lands: the folder as it stands (rev None), or a commit that is being pushed."""
    def __init__(self, w, rev=None, num='', onto=None, tip=None):
        self.w, self.rev, self.num, self.d, self.tip = w, rev, num.encode(), records(w), tip or rev
        self.whole = change(w, rev)
        self.onto = onto or self.whole['base']          # the main it lands on
        self.bad, self.warned, self.here, self.kept, self.game, self.owes = [], [], [], [], [], False
        self.stands, self.past, self.loaded = [], [], False         # what still counts on the main it lands on; what is history (and why); the load check

    def late(self, say):
        """What `entry` refuses, and the push only from the day WHOLE is True."""
        (self.warned if self.rev and not WHOLE else self.bad).append(say)

    def record(self, n):
        p = os.path.join(self.d, n + '.json')
        r = json.load(open(p, encoding='utf-8')) if os.path.isfile(p) else None
        if r is not None and ('logs' not in r or 'command' not in r):
            self.bad.append(f'{n}: a record of the old kind, without its log or its command: run it again with `verdicts.py run`')
            return None
        if r is None:
            self.bad.append(f'{n}: no record of a run by that name in this clone')
        elif self.rev and r['how'] != 'run':
            self.bad.append(f'{n}: recorded by hand, not by `verdicts.py run`')
        return r

    def same(self, n, r):
        """Did it run on what lands? Says on which main, when that is another."""
        was, a, here = r['change']['base'], r['change'], self.whole
        def alike(k):
            b = content(self.w, self.rev, k)
            if a['files'].get(k) == sha(k, b) or (k not in a['files'] and k not in here['files']):
                return True
            if self.tip != self.rev and k not in here['files'] and a['files'].get(k) == sha(k, content(self.w, self.tip, k)):
                return True                             # (several commits pushed together, the run made on the whole: another commit's file. Its own have to be what ran)
            if b and self.num and k in a.get('numbered', {}):
                l = b.split(b'\n')
                for i in a['numbered'][k]:
                    if i < len(l):
                        l[i] = l[i].replace(self.num, b'@@N@@')
                if sha(k, b'\n'.join(l)) == a['files'][k]:
                    return True
            return k in a['parts'] and a['parts'][k] == here['parts'].get(k)
        if not r['steady']:
            self.late(f'{n}: files changed while it ran')
        d = sorted(k for k in set(a['files']) | set(here['files']) if not SKIP.search(k) and not alike(k))
        if d:
            self.late(f"{n}: it did not run on what lands; these differ: {', '.join(d[:6])}{' ...' if len(d) > 6 else ''}")
        c, ok = which_check(self.w, r['command'])[0], judged(self.w, r, self.d)[0]
        load = bool(c and c['name'] in LOADS)
        own_check = ok and not load
        game = own_check and is_game(r['command']) and '--selftest' not in r['command']
        if was == self.onto:
            self.here.append(n)
            self.loaded = self.loaded or (ok and load)
            self.stands += [n] if own_check else []
            self.game += [n] if game else []
            return ''
        self.kept.append(n)
        self.owes = self.owes or is_game(r['command']) or any(MAP_PIECE.search(f) for f in here['files'])
        under = set(git(self.w, 'diff', '--name-only', '--no-renames', was, self.onto).splitlines())
        if load:                                            # (a minute's run: it stands as long as nothing of the game has moved)
            self.loaded = self.loaded or (ok and not any(GAME_FILE.search(f) for f in under))
            return f', on main {was[:9]}'
        own = scripts(r['command']) | (switched(self.w, r['command']) if is_game(r['command']) else set())
        m = sorted(own & under) + moved(self.w, self.rev, self.onto, was, here['files'])
        old = (time.time() - r.get('clock', 0)) / 3600
        if old > KEPT_HOURS:
            if WHOLE:
                m.append(f'it ran {old:.1f} hours ago, {KEPT_HOURS} are the most')
            else:
                self.warned.append(f'{n}: it ran {old:.1f} hours ago; {KEPT_HOURS} are the most')
        if m:                                               # history: it may be cited, and says so, but does not carry the landing
            self.past.append(f"{n}, on {was[:9]}: {', '.join(m[:6])}")
            return f", history: on main {was[:9]}, and since then: {m[0].replace('(', '').replace(')', '')}"
        self.stands += [n] if own_check else []
        self.game += [n] if game else []
        return f', on main {was[:9]}'

    def on_this_main(self):
        if (self.owes or self.past) and not (self.game if self.owes else self.stands):
            self.late("no check of this piece that passed still stands on the main it lands on" + (' (the load check, a self-test and a maker do not count)' if self.owes else '')
                      + '. Run its own check again, or the part of a larger one that covers it' + (f". History only: {'; '.join(self.past[:6])}" if self.past else ''))
        if (self.here or self.kept) and any(GAME_FILE.search(f) for f in self.whole['files']) and not self.loaded:
            self.late('the load check has to have passed on the main it lands on (or on one since which nothing in core/ or mods/ has moved): cite it')

    def said(self, kind, n, why):
        """What goes into the entry for a run."""
        r = self.record(n)
        if r is None:
            return '?'
        ok, said = judged(self.w, r, self.d)
        faults = which_check(self.w, r['command'])[1]
        if kind == 'RAN':
            if r['cut'] or any(r['exits']):
                self.bad.append(f'{n}: it did not run to its end: {said}')
            elif hidden(r, self.d, ok):
                self.bad.append(f'{n}: cited as a run that measures, and its record says: {said}')
            return f"(run {r['id']}{asked(self.w, r)}{self.same(n, r)})"
        if kind == 'PASS':
            if not ok:
                self.bad.append(f'{n}: not a PASS: {said}')
            if faults:
                self.bad.append(f"{n}: it ran with a made fault, {' '.join(faults)}")
            return f"{said} (run {r['id']}{asked(self.w, r)}{self.same(n, r)})"
        if ok:
            self.bad.append(f'{n}: written as {"red" if kind == "RED" else "a FAIL"}, but it ended: {said}')
        if kind == 'RED':
            if len(why.split()) < 3:
                self.bad.append(f'{n}: red without a reason')
            return f"{said} (run {r['id']}{asked(self.w, r)}{self.same(n, r)}){RED}{why}"
        what = 'made fault ' + ' '.join(faults) if faults else why
        if len(what.split()) < 2:
            self.bad.append(f'{n}: a FAIL with no made fault in its command: say what was broken, {{{{FAIL {n} | what}}}}')
        if ': FAIL' not in said:
            self.bad.append(f'{n}: written as a FAIL, but no check said so: {said}')
        return f"{said} (run {r['id']}{asked(self.w, r)}, {what.replace('(', '').replace(')', '')})"


def points(section):
    """The points of a Verified part: each list line with what hangs under it, each paragraph."""
    out = []
    for l in section.split('\n'):
        if not l.strip():
            out.append('')
        elif re.match(r'^\s*([-*]|\d+[.)])\s', l) or not out or not out[-1]:
            out.append(re.sub(r'^\s*([-*]|\d+[.)])\s+', '', l.strip()))
        else:
            out[-1] += ' ' + l.strip()
    return [p for p in out if p]


ELSEWHERE = re.compile(r'^(?:#{1,6} *)?\**Run on another machine\b.*?(?=^#{1,6} |^\*\*[A-Z]|\Z)', re.M | re.S | re.I)


def elsewhere(land, text):
    """The part "Run on another machine" (Emmett, 2026-12-24): checked, only not here, so it must not read as unchecked. Its words are the writer's and
    this script vouches for none of them; what it holds them to is that a reader can go and look: the machine, the commit, the run's number."""
    for part in ELSEWHERE.findall(text):
        for p in points(re.sub(r'^(?:#{1,6} *)?\**Run on another machine\b[.:]?\**[.:]?', '', part, flags=re.I).strip()):
            run = re.search(r'\brun ([0-9a-f]{10})\b', p)
            gone = [w for w, ok in (('the machine (Mark, Sherry, the PC)', re.search(r'\b(Mark|Sherry|Paul|PC|Windows)\b', p)), ("the run's number (run 0123456789)", run),
                                    ('the commit', [h for h in re.findall(r'\b[0-9a-f]{7,40}\b', p) if re.search(r'\d', h) and not (run and h == run[1])])) if not ok]
            if gone:
                land.bad.append(f'run on another machine, without {", ".join(gone)}: "{p[:80]}"')
            if run and os.path.isfile(os.path.join(land.d, run[1] + '.json')):
                land.bad.append(f'{run[1]} was run on this machine: it goes under Verified, in its own words')
    return ELSEWHERE.sub('', text)


def text_rules(land, text, runs_of):
    """The words of an entry. `runs_of(point)`: (the point without its runs, [record of each run in it])."""
    bad = land.bad
    if re.search(r'\bPASS(ES|ED)?\b', ' '.join(ELSEWHERE.findall(text))):
        bad.append('the word PASS under "Run on another machine": that is this script\'s word for a run it holds; say there in plain words how it ended')
    text = elsewhere(land, text)
    sweep = sweep_checks(land.w)
    names = {c['name'] for c in sweep}
    tags = {m[1] for c in sweep for m in [re.match(r'\^?([A-Z][A-Z0-9_]{3,})', c.get('pass', ''))] if m}
    claim = re.compile(r'\b(pass(es|ed)?|green|all clear|all ok|came out clean)\b|(?-i:\bFAIL\b)', re.I)
    if re.search(r'\bPASS(ES|ED)?\b', runs_of(text)[0]):
        bad.append('the word PASS is written by hand: write {{PASS <run>}} and the script puts in what the run said')
    parts = re.split(r'^(?=#{1,6} |\*\*[A-Z])|^(?=Verified\b)', text, flags=re.M)
    seen = False
    for part in parts:
        m = re.match(r'(?:#{1,6} *)?\**Verified\b[.:]?\**[.:]?(?: *\([^\n]*?\)[.:]?(?=\s))?', part)
        if not m:
            if not re.match(r'(?:#{1,6} *)?\**Not verified', part, re.I):
                q = re.search(r'\b(checks?|tests?)\b[^.\n]{0,40}\b(pass(es|ed)?|green)\b', runs_of(part)[0])
                if q:
                    bad.append(f'a verdict by hand outside Verified: "{q[0][:80]}"')
            continue
        seen = True
        for p in points(part[m.end():].strip()):
            rest, rs = runs_of(p)
            if not rs and not KNOWN_BY.match(p):
                land.late(f'a point under Verified with no run, and not "Read:", "Counted:" or "Looked at:": "{p[:80]}"')
            if claim.search(rest):
                bad.append(f'a verdict by hand: "{claim.search(rest)[0]}" in "{p[:80]}"')
            of = [which_check(land.w, r['command'])[::2] for r in rs]
            of_names = {c['name'] for c, extra in of if c and not extra}
            of_tags = {x for r, (c, extra) in zip(rs, of) if not (c and extra) for x in r.get('tags', [])}
            for q in re.findall(r'`([^`]+)`', rest):
                if q in names and q not in of_names and any(r['command'] for r in rs) + (not rs):
                    (bad.append if rs else land.late)(f'`{q}` is named under Verified, and no run on that point is of that check: "{p[:80]}"')
            for q in tags & set(re.findall(r'[A-Z][A-Z0-9_]{3,}', rest)) - of_tags:
                if re.search(rf'\b{q}\b(?!\.md)', rest):
                    (bad.append if rs else land.late)(f'{q} is named under Verified, and no run on that point is of that check: "{p[:80]}"')
    if land.whole['files'] and not seen:
        land.late('the entry has no Verified part')


def with_tags(r, d):
    b = kept_log(d, r['logs'][0][0]) if r.get('logs') else None
    r['tags'] = sorted({x[0].split()[0] for x in VER.findall((b or b'').decode('utf-8', 'replace'))})
    return r


def refuse(what, bad):
    print(what)
    for b in dict.fromkeys(bad):
        print('  -', b)
    return 9


def entry(src, dst, num=''):
    land = Landing(git(os.getcwd(), 'rev-parse', '--show-toplevel').strip(), None, num)
    s = open(src, encoding='utf-8').read()
    out = MARK.sub(lambda m: land.said(m[1], m[2].strip(), (m[3] or '').strip()), s)
    def runs_of(p):
        why = [m[3].strip() for m in MARK.finditer(p) if m[1] == 'RED' and m[3]]
        ps = [os.path.join(land.d, m[2].strip() + '.json') for m in MARK.finditer(p)]
        return ' '.join([MARK.sub('', p), *why]), [with_tags({'command': [], **json.load(open(x, encoding='utf-8'))}, land.d) if os.path.isfile(x) else {'command': []} for x in ps]
    text_rules(land, s, runs_of)
    land.on_this_main()
    if REGION in land.whole['files']:
        if not remade(land.w):
            land.bad.append('region.json is not what tools/make_region.py writes in this tree: a hand has been in it, or the maker was not run')
    if land.bad:
        return refuse('ENTRY REFUSED: nothing is pushed', land.bad)
    open(dst, 'w', encoding='utf-8').write(out)
    for x in dict.fromkeys(land.warned):
        print('  warning, not held to yet:', x)
    print('entry: every verdict in it is its run\'s own' + (f"; run on this main: {', '.join(land.here) or 'none'}; kept from an earlier one: {', '.join(land.kept)}" if land.kept else ''))
    return 0


def pushed(w, c, onto, tip):
    """What is wrong with the DEVLOG lines a commit adds."""
    land = Landing(w, c, '', onto, tip)
    d = git(w, 'diff', '--no-renames', '-U0', c + '^', c, '--', 'DEVLOG.md').splitlines()
    more, gone = [l[1:] for l in d if l[:1] == '+' and l[:3] != '+++'], {l[1:] for l in d if l[:1] == '-' and l[:3] != '---'}
    log = (content(w, c, 'DEVLOG.md') or b'').decode('utf-8', 'replace')
    entries = ['## ' + e for e in re.split(r'^## ', log, flags=re.M)[1:]]
    new = [e for e in entries if re.match(r'## (Iteration|Windows) \d+', e) and e.split('\n')[0] in more and e.split('\n')[0] not in gone]
    def runs_of(p):
        rs = []
        for m in reversed(list(TAG.finditer(p))):
            f = os.path.join(land.d, m[1] + '.json')
            r = json.load(open(f, encoding='utf-8')) if os.path.isfile(f) else None
            rs.append(with_tags(r, land.d) if r and 'logs' in r else {'command': []})
            said = judged(w, r, land.d)[1] if r and 'logs' in r else ''
            i = m.start() - 1 - len(said)
            p = p[:i if said and p[i:m.start() - 1] == said else m.start()] + p[m.end():]
        return p, rs
    for e in new:
        num = re.match(r'## \w+ (\d+)', e)[1]
        land.num, body = num.encode(), e.split('\n', 1)[1]
        for m in TAG.finditer(ELSEWHERE.sub(lambda q: ' ' * len(q[0]), body)):
            r = land.record(m[1])
            if r is None:
                continue
            ok, said = judged(w, r, land.d)
            before, after = body[:m.start()].rstrip(), body[m.end():]
            if before.endswith(said):
                if ok or after.startswith(RED):
                    land.same(m[1], r)
                if not ok and not after.startswith(RED) and 'made fault' not in m[0] and len(m[0].split(',', 1)[-1].split()) < 2:
                    land.bad.append(f'{m[1]}: a FAIL, and nothing says what was broken')
                if asked(w, r) not in m[0] and 'made fault' not in m[0]:
                    land.bad.append(f"{m[1]}: the entry leaves out what else was asked of the run{asked(w, r)}")
                if ok and which_check(w, r['command'])[1]:
                    land.bad.append(f'{m[1]}: it ran with a made fault')
            elif VER.search(before.split('\n')[-1].split('. ')[-1].lstrip('-* `')) or re.search(r'(PASS|FAIL)\S*( \(\d+\))?$', before):
                land.bad.append(f'{m[1]}: the entry does not say what the run said: {said}')
            else:
                land.same(m[1], r)                      # (a run that only measures)
                if hidden(r, land.d, ok):
                    land.bad.append(f'{m[1]}: cited in the writer\'s own words, and its record says: {said}. Cite it as {{{{FAIL <run> | what was broken}}}}')
        for m in BARE.finditer(TAG.sub(lambda q: ' ' * len(q[0]), ELSEWHERE.sub(lambda q: ' ' * len(q[0]), body))):      # (a number without its brackets)
            f = os.path.join(land.d, m[1] + '.json')
            r = json.load(open(f, encoding='utf-8')) if os.path.isfile(f) else None
            if r is None or 'logs' not in r:
                land.warned.append(f'{m[1]}: a run named by its number, and this clone has no record of it')
            elif hidden(r, land.d, judged(w, r, land.d)[0]):
                land.bad.append(f'{m[1]}: named by its number, and its record says: {judged(w, r, land.d)[1]}. Cite it as {{{{FAIL <run> | what was broken}}}}')
        text_rules(land, body, runs_of)
        more = [l for l in more if l not in set(e.split('\n'))]
    land.on_this_main()
    for l in more:                                      # lines put into older entries
        if l not in gone and re.search(r'\bPASS\b', runs_of(l)[0]):
            land.bad.append(f'a PASS by hand in an older part of the DEVLOG: "{l[:80]}"')
    return land.bad, land.warned, (len(new), sum(len(TAG.findall(e)) for e in new))


def hook(stdin):
    """0 when every DEVLOG entry that is pushed to main holds; only main, a branch is anybody's draft."""
    w = git(os.getcwd(), 'rev-parse', '--show-toplevel').strip()
    bad, warned, read, t0 = [], [], [0, 0], time.time()
    for l in stdin.splitlines():
        p = l.split()
        if len(p) != 4 or p[2] != 'refs/heads/main' or '0' * 40 in (p[1], p[3]):
            continue
        for c in git(w, 'rev-list', '--reverse', '--first-parent', f'{p[3]}..{p[1]}').split():
            b, n, k = pushed(w, c, p[3], p[1])
            read = [read[0] + k[0], read[1] + k[1]]
            bad += [f'commit {c[:9]}: {x}' for x in b]
            warned += [f'commit {c[:9]}: {x}' for x in n]
            if time.time() - t0 > HOOK_SECONDS:
                (bad if WHOLE else warned).append(f'the look took more than {HOOK_SECONDS} s and was stopped')
                break
    if warned:
        refuse('VERDICTS: a warning, not a refusal (until the town core is on main):', warned)
    if bad:
        return refuse('VERDICTS: the push is refused. Mend the unpushed commit and push again; never --no-verify.', bad)
    if read[0]:
        print(f"VERDICTS: {read[0]} {'entry' if read[0] == 1 else 'entries'} and {read[1]} {'run' if read[1] == 1 else 'runs'} read, nothing to refuse")
    return 0


def show(n):
    w = git(os.getcwd(), 'rev-parse', '--show-toplevel').strip()
    d = records(w)
    r = json.load(open(os.path.join(d, n + '.json'), encoding='utf-8'))
    t = json.dumps({k: r[k] for k in ('id', 'name', 'how', 'at', 'command', 'commit', 'exits', 'logs')}, indent=1)
    for f, _ in r['logs']:
        t += f'\n--- {f}\n' + (kept_log(d, f) or b'(gone)').decode('utf-8', 'replace')
    for x in sorted({w, os.path.realpath(w), d, os.path.expanduser('~')}, key=len, reverse=True):
        t = t.replace(x, '<folder>')
    print(re.sub(r'(/Users|/Volumes|/home|/private|[A-Z]:\\Users)[/\\][^\s"\']*', '<folder>', t))


# --- the self-test ---
# each hole: a guard taken out of a copy of this file; the self-test must then fail
BREAKS = {
    'smallpass': ('claim.search(rest):', 'False:'),
    'besiderun': ('            if claim.search(rest):', '            if not rs and claim.search(rest):'),
    'elsewhere': ('            if gone:\n', '            if False:\n'),
    'elsehere': ("if run and os.path.isfile(", "if False and os.path.isfile("),
    'elsepass': ("if re.search(r'\\bPASS(ES|ED)?\\b', ' '.join(ELSEWHERE", "if False and re.search(r'', ' '.join(ELSEWHERE"),
    'hidden': ("                if hidden(r, land.d, ok):\n", "                if False:\n"),
    'barefail': ("            elif hidden(r, land.d, judged(w, r, land.d)[0]):\n", "            elif False:\n"),
    'ranfail': ("            elif hidden(r, self.d, ok):\n", "            elif False:\n"),
    'says': ('    if read[0]:\n', '    if False:\n'),
    'failextra': ("{r['id']}{asked(self.w, r)}, {what", "{r['id']}, {what"),
    'logs': ('|uid|log)', '|uid)'),
    'part': ("        if extra:                                       #", "        if extra: c = {'name': c['name'], 'pass': '' if v else c['pass']}\n        if extra:   #"),
    'parttag': ('if not (c and extra) for x in', 'for x in'),
    'partsaid': ("if asked(w, r) not in m[0] and", 'if False and'),
    'alone': ("if c and c.get('guest') and len(logs) < 2:", 'if False:'),
    'half': ("if c.get('guest') and len(half) >", "if False and len(half) >"),
    'switch': (" | (switched(self.w, r['command']) if is_game(r['command']) else set())", ''),
    'oldkind': ("if r is not None and ('logs' not in r or 'command' not in r):", 'if False:'),
    'cutsaid': ("' [cut: %d characters more in its log]' % (len(x) - 200)", "''"),
    'solo': ("LOADS = ('load', 'load_solo')", "LOADS = ('load',)"),
    'tipown': ("k not in here['files'] and a['files'].get(k) == sha(k, content(self.w, self.tip", "a['files'].get(k) == sha(k, content(self.w, self.tip"),
    'noverified': ("if land.whole['files'] and not seen:", 'if False:'),
    'norun': ('if not rs and not KNOWN_BY.match(p):', 'if False:'),
    'othercheck': ('if q in names and q not in of_names', 'if False'),
    'othertag': ("(?!\\.md)', rest):", "(?!\\.md)', rest) and False:"),
    'outside': ('                if q:\n', '                if False:\n'),
    'reuse': ("if had.get('command') and plain", 'if False and plain'),
    'guestlog': ('if any(not g.strip() for g in logs[1:]):', 'if False:'),
    'bakedir': ("LEFT_OUT = ('--port=', '--bake-dir=')", "LEFT_OUT = ('--port=',)"),
    'bakeown': ("c.get('guest', [])) if not x.startswith(LEFT_OUT)]", "c.get('guest', []))]"),
    'nothing': ("v[1] == 'PASS' and NOTHING", "False and NOTHING"),
    'guestfail': ('for g in logs[1:]:', 'for g in []:'),
    'sweepjudge': ("if word != 'PASS':", 'if False:'),
    'exit': ("(v and v[1] == 'FAIL') or any(r['exits']) or errors", "(v and v[1] == 'FAIL')"),
    'cut': ("    if r['cut']:\n        return False", "    if False:\n        return False"),
    'forged': ('if b is None or hashlib.sha1(b).hexdigest() != h:', 'if b is None:'),
    'faultpass': ("            if faults:\n                self.bad", "            if False:\n                self.bad"),
    'nofault': ('if len(what.split()) < 2:', 'if False:'),
    'oldimport': ('        if old:\n            print', '        if False:\n            print'),
    'steady': ("if not r['steady']:", 'if False:'),
    'files': ("        if d:\n            self.late", "        if False:\n            self.late"),
    'number': ('self.num and k in', 'False and k in'),
    'together': ('if self.tip != self.rev and k', 'if False and k'),
    'expiry': ('if old > KEPT_HOURS:', 'if False:'),
    'groups': ("if other and v[1] == 'PASS':", 'if False:'),
    'looks': ('return all(k in b and b[k] == a[k] for k in a)', 'return True'),
    'landorder': ('if [x for x in a if x in both] != [x for x in b if x in both]:', 'if False:'),
    'noplace': ('            out += got or [None]', '            out += got'),
    'warns': ("(self.warned if self.rev and not WHOLE else self.bad).append(say)", 'self.warned.append(say)'),
    'ownscript': ('m = sorted(own & under) + moved', 'm = moved'),
    'models': ('out += [f for f in sorted(used & under)]', 'pass'),
    'mapblock': ('if not any(MAP_PIECE.search(f) for f in files):', 'if REGION not in files:'),
    'shapers': ('if SHAPERS.search(f) and not (f == LOOKS', 'if False and not (f == LOOKS'),
    'keys': ('for k in SHAPING_KEYS if x.get(k)', 'for k in () if x.get(k)'),
    'near': ("                out.append(f'region.json \"{k}\" near", "                (f'region.json \"{k}\" near"),
    'thismain': ('        if (self.owes or self.past) and not (self.game if self.owes else self.stands):', '        if False:'),
    'needload': ("for f in self.whole['files']) and not self.loaded:", "for f in self.whole['files']) and False:"),
    'loadown': ('own_check = ok and not load', 'own_check = ok'),
    'history': ('        if m:                                               #', '        if False:   #'),
    'selftest': ("game = own_check and is_game(r['command']) and '--selftest' not in r['command']", "game = own_check and is_game(r['command'])"),
    'byhand': ('if not remade(land.w):', 'if False:'),
    'hookhand': ("elif self.rev and r['how'] != 'run':", 'elif False:'),
    'hooksaid': ("""                land.bad.append(f'{m[1]}: the entry does not say""", """                (f'{m[1]}: the entry does not say"""),
    'hookold': ("if l not in gone and re.search", 'if False and re.search'),
}
MAKER = '''import json
OUT = "mods/base/maps/region.json"
PICTURE = ""
CELLS = [
%s]
ROW = list("gggggggggggg")
%sLAND = json.loads(%r)
def write():
    open(OUT, "w").write(json.dumps({**LAND, "cells": [{"at": c, "block": "base:b"} for c in CELLS], "districts": {"origin": [0, 0], "rows": ["".join(ROW), "wwwwwwwwwwww"]}}))
if __name__ == "__main__":
    write()
'''
SAY = '''import sys, time
a = sys.argv[1:]
if "--wait" in a: print("ZED part: PASS", flush=True); time.sleep(30)
print({"good": "ZED ok: one: PASS\\nZED: PASS (3)", "bad": "ZED part: PASS\\nZED FAIL: W5 is dark\\nZED: FAIL (1)", "other": "OTHER: PASS", "err": "ERROR: a thing\\nZED: PASS",
       "load": "LOAD fixed=311 roaming=70 x", "badload": "LOAD fixed=310 roaming=70 x", "guest": "ZED guest: done", "badguest": "ZED guest FAIL: not seen", "none": "", "zero": "ZED: PASS (0 verdicts)", "clean": "ZED: PASS (0 failed)", "num": "ran 12", "groups": "FIRST: FAIL (2)\\nZED: PASS (3)", "gap": "ZED: PASS ; KNOWN GAP, not passed: the left hand", "long": "ZED: PASS (" + "x" * 300 + ") KNOWN GAP"}[a[-1][7:]])
sys.exit(1 if "--one" in a else 0)
'''


def cut(name, deep, at):
    """A made cut, about one square wide; without `at` it says nowhere where it is."""
    return {'name': name, 'levels': [{'y': deep, **({'line': [[at[0] * 100 - 40, at[1] * 100], [at[0] * 100 + 40, at[1] * 100]]} if at else {})}]}


class Made:
    """A made repository with a made game, and what lands in it."""
    count = 0

    def __init__(self, t, me):
        Made.count += 1
        self.t, self.me, self.w = t, me, os.path.join(t, f'repo{Made.count}')
        self.env = dict(os.environ, OC_VERDICTS=os.path.join(t, f'rec{Made.count}'))
        for d in ('tools', 'core', 'mods/base/ways', 'mods/base/maps', 'mods/base/blocks', 'mods/base/models', '.godot/imported'):
            os.makedirs(os.path.join(self.w, d))
        self.put('.gitignore', '.godot/\n')
        self.put('fake_godot.py', SAY)
        self.put('tools/x.py', SAY)
        self.put('a.gd', 'one\n')
        self.put('core/city.gd', 'one\n')
        self.put('core/main.gd', 'for arg in args:\n\tif arg == "--other":\n\t\tload("res://tools/other.gd").new()\n\telif arg == "--zed":\n\t\tvar z = load("res://tools/zed.gd").new()\n\t\tz.run()\n')
        self.put('tools/zed.gd', 'const M := load("res://tools/zed_more.gd")\n')
        self.put('tools/zed_more.gd', 'one\n')
        self.put('tools/other.gd', 'one\n')
        self.put('core/square.gd', 'one\n')
        self.put('mods/base/models/m.glb', 'one')
        self.put('mods/base/models/m.glb.import', 'path="res://.godot/imported/m.glb-%s.scn"\n' % ('0' * 32))
        self.put('.godot/imported/m.glb-%s.md5' % ('0' * 32), 'source_md5="%s"\n' % hashlib.md5(b'one').hexdigest())
        self.put('mods/base/blocks/b.tscn', 'one\n')
        self.put('DEVLOG.md', '# Log\n\n## Iteration 1 (then): old\n\nold words\n')
        self.put('project.godot', 'config/version="0.1.1"\n')
        self.put('tools/sweep.json', json.dumps({'checks': [{'name': 'flight', 'args': ['--host', '--zed'], 'pass': '^ZED: PASS', 'fail': '^ERROR', 'break': ['--zed-off']},
            {'name': 'other_check', 'args': ['--host', '--other'], 'pass': '^OTHER: PASS'}, {'name': 'load', 'args': ['--host', '--dump=8'], 'pass': '^LOAD fixed=311 ', 'exit0': True},
            {'name': 'load_solo', 'args': ['--host', '--dump=8', '--solo'], 'pass': '^LOAD fixed=311 ', 'exit0': True},
            {'name': 'twoguest', 'args': ['--host', '--zed', '--zed-guest'], 'guest': ['--zed'], 'pass': '^ZED: PASS'},
            {'name': 'kept_city', 'args': ['--host', '--kept', '--bake-dir=kept_city'], 'pass': '^ZED: PASS'},
            {'name': 'x', 'cmd': ['python3', 'tools/x.py', '--selftest'], 'pass': '^ZED: PASS'}]}))
        self.cells, self.row = [[1, 1], [2, 1]], {}
        self.land = {'earthworks': [cut('old', 5, [60, 60]), cut('other', 5, [70, 70])], 'ways': [{'name': 'long', 'lanes': 2, 'run': [[0, 9000], [3000, 9000], [3000, 200], [3000, 0]]}], 'waters': [{'name': 'lake', 'level': 1, 'cells': [[80, 80]]}], 'rivers': []}
        self.put(LOOKS, '{"road": 1}')
        self.map()
        self.git('init', '-q')
        self.git('add', '.')
        self.commit('base')
        self.git('update-ref', 'refs/remotes/origin/main', 'HEAD')

    def put(self, p, x):
        with open(os.path.join(self.w, p), 'w', encoding='utf-8', newline='\n') as f:
            f.write(x)

    def git(self, *a):
        return subprocess.run(['git', '-C', self.w, '-c', 'user.name=t', '-c', 'user.email=t@example.invalid', *a], check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, m):
        self.git('add', '.')
        self.git('commit', '-qm', m)

    def map(self, cells=None):
        self.put('tools/make_region.py', MAKER % (''.join(f'    {c},\n' for c in cells or self.cells), ''.join(f'ROW[{n}] = "{x}"\n' for n, x in sorted(self.row.items())), json.dumps(self.land)))
        subprocess.run([sys.executable, '-B', 'tools/make_region.py'], cwd=self.w, check=True)

    def under(self, f, times=1):
        """Another piece lands on main; this one is put on top of it again."""
        mine = {p: open(os.path.join(self.w, p), encoding='utf-8').read() for p in self.git('diff', '--name-only').splitlines() + self.git('ls-files', '-o', '--exclude-standard').splitlines()}
        self.git('checkout', '-q', '.')
        for p in self.git('ls-files', '-o', '--exclude-standard').splitlines():
            os.remove(os.path.join(self.w, p))
        f()
        self.commit('another piece')
        for i in range(abs(times) - 1):
            self.put('core/more.gd' if times > 0 else 'mods/base/models/more.glb', str(i))
            self.commit('more')
        self.git('update-ref', 'refs/remotes/origin/main', 'HEAD')
        for p, x in mine.items():
            if p not in SHARED:
                self.put(p, x)

    def tool(self, *a, say=None):
        return subprocess.run([sys.executable, '-B', self.me, *a], cwd=self.w, env=self.env, capture_output=True, text=True, input=say)

    def run(self, name, what, *flags, guest=None, game=True, secs='20', check=('--host', '--zed')):
        c = [sys.executable, 'fake_godot.py' if game else 'tools/x.py', *(check if game else ('--selftest',)), *flags, '--port=' + what]
        return self.tool('run', name, '--secs', secs, '--', *c, *(['++', sys.executable, 'fake_godot.py', '--join=127.0.0.1', '--port=' + guest] if guest else []))

    def entry(self, body, num='12'):
        self.put('../body.md', body)
        r = self.tool('entry', '../body.md', '../out.md', num)
        return r.returncode, r.stdout + r.stderr[-300:]

    def push(self, body, spoil=None, how='run'):
        """The entry put in and committed as a landing does it, spoiled if asked, and the hook's word on it."""
        code, out = self.entry(body)
        if code:
            return 99, 'the entry itself: ' + out
        t = open(os.path.join(self.t, 'out.md'), encoding='utf-8').read()
        s = open(os.path.join(self.w, 'DEVLOG.md'), encoding='utf-8').read()
        self.put('DEVLOG.md', (spoil or (lambda x: x))(s + '\n## Iteration 12 (now): new\n\n' + t + '\n'))
        old = self.git('rev-parse', 'HEAD')
        self.commit('Iteration 12')
        r = self.tool('hook', say=f"refs/heads/x {self.git('rev-parse', 'HEAD')} refs/heads/main {old}\n")
        return r.returncode, r.stdout + r.stderr[-300:]


def selftest(brk=None):
    me, wrong = os.path.abspath(__file__), 0
    if brk:
        src = open(me, encoding='utf-8').read()
        i = src.index('# --- the self-test ---')
        a, b = BREAKS[brk]
        assert src[:i].count(a) == 1, f'{brk}: its guard is there {src[:i].count(a)} times'
    with tempfile.TemporaryDirectory() as t:
        t = os.path.realpath(t)
        src = open(me, encoding='utf-8').read()
        i, me = src.index('# --- the self-test ---'), os.path.join(t, 'verdicts.py')
        head = src[:i].replace(a, b) if brk else src[:i]
        open(me, 'w', encoding='utf-8').write(re.sub(r'^WHOLE = \w+', 'WHOLE = True', head, flags=re.M) + src[i:])
        soft = os.path.join(t, 'verdicts_soft.py')      # as it stands until the town core is on main
        open(soft, 'w', encoding='utf-8').write(re.sub(r'^WHOLE = \w+', 'WHOLE = False', head, flags=re.M) + src[i:])
        open(os.path.join(t, 'sweep.py'), 'w', encoding='utf-8').write(open(os.path.join(HERE, 'sweep.py'), encoding='utf-8').read())

        def want(name, got, go, why=''):
            nonlocal wrong
            code, out = got
            ok = (code == 0 if go else code in (9, 76)) and why in out
            wrong += not ok
            print(f"VERDICTS {'ok' if ok else 'FAIL'}: {name}: {'goes through' if code == 0 else 'refused' if code in (9, 76) else f'broke ({code})'}" + ('' if ok else ' | ' + out[-500:].replace('\n', ' / ')))
        V = '**Verified.**\n- '
        m = Made(t, me)
        m.put('a.gd', 'two\n')
        m.run('good', 'good'); m.run('bad', 'bad'); m.run('off', 'bad', '--zed-off'); m.run('offgood', 'good', '--zed-off'); m.run('one', 'good', '--one', '--more'); m.run('err', 'err')
        m.run('cut', 'good', '--wait', secs='1'); m.run('pair', 'good', guest='guest'); m.run('pairbad', 'good', guest='badguest'); m.run('pairown', 'good', guest='badguest', check=('--host', '--unlisted')); m.run('pairnone', 'good', guest='none'); m.run('num', 'num', '--time')
        m.run('load', 'load', check=('--host', '--dump=8')); m.run('badload', 'badload', check=('--host', '--dump=8')); m.run('oth', 'other', check=('--host', '--other'))
        m.run('part', 'good', '--of=two'); m.run('parterr', 'err', '--of=two'); m.run('partoth', 'other', '--of=two', check=('--host', '--other')); m.run('alone', 'good', '--zed-guest'); m.run('alone2', 'good', '--zed-guest', '--zed')
        m.tool('run', 'both', '--secs', '30', '--', sys.executable, 'fake_godot.py', '--host', '--zed', '--zed-guest', '--port=good', '++', sys.executable, 'fake_godot.py', '--join=127.0.0.1', '--zed', '--port=guest')
        m.run('load2', 'load', check=('--host', '--dump=8', '--bake-dir=other')); m.run('zero', 'zero', '--of-none'); m.run('clean', 'clean', '--of-all')
        for name, body, go, why in (
                ('a true PASS', V + '`flight`: {{PASS good}}', 1, ''),
                ('a host and a guest', V + '{{PASS pair}}', 1, ''),
                ('the load check with a kept city of its own', V + '`load`: {{PASS load2}}', 1, ''),
                ('no fault counted', V + '{{PASS clean}}', 1, ''),
                ('a PASS over no verdicts', V + '{{PASS zero}}', 0, 'judged nothing'),
                ('the load check', V + 'The load check: {{PASS load}}', 1, ''),
                ('a red named as red', V + '{{RED bad | the furnaces do not glow yet}}', 1, ''),
                ('a made fault', V + 'With the wing off: {{FAIL off}}', 1, ''),
                ('a run that only measures', V + '12 ms a step {{RAN num}}', 1, ''),
                ('a failed run cited as one that measures', V + '`flight`: {{PASS good}}\n- 12 ms a step {{RAN bad}}', 0, 'its record says'),
                ('a point that was read', V + 'Read: the two lists hold the same names.', 1, ''),
                ('Verified with a note behind it', '**Verified** (Mark, one game at a time).\n- {{PASS good}}', 1, ''),
                ('a FAIL written as a PASS (Iteration 1099)', V + '{{PASS bad}}', 0, 'not a PASS'),
                ('PASS typed by hand', V + '{{PASS good}}\n\n**What changed.** ZED: PASS', 0, 'written by hand'),
                ('"passed" in small letters', V + 'Read: the flight check passed.', 0, 'a verdict by hand'),
                ('"green" in small letters', V + 'Counted: all three are green', 0, 'a verdict by hand'),
                ('a verdict outside Verified', '**What changed.** The checks are all green.\n\n' + V + '{{PASS good}}', 0, 'outside Verified'),
                ('a point with no run', V + '{{PASS good}}\n- The flight is fine.', 0, 'with no run'),
                ('a heading written another way', '### Verified\n\nThe flight is fine.', 0, 'with no run'),
                ('no Verified part', 'It is done.', 0, 'no Verified part'),
                ('a second check beside a run', V + '{{PASS good}}; `other_check` too', 0, '`other_check` is named'),
                ("a check's tag beside another's run", V + '{{PASS good}}, OTHER as well', 0, 'OTHER is named'),
                ("another check's run", V + '`flight`: {{PASS oth}}', 0, '`flight` is named'),
                ('cut off after a middle PASS', V + '{{PASS cut}}', 0, 'cut off'),
                ('PASS, but exit 1', V + '{{PASS one}}', 0, 'printed PASS but exited 1'),
                ('a line the sweep does not allow', V + '{{PASS err}}', 0, "the sweep's judge"),
                ('a wrong load line', V + '{{PASS badload}}', 0, 'not a PASS'),
                ('the guest failed', V + '{{PASS pairbad}}', 0, 'not a PASS'),
                ('the guest failed, in a run that is none of the sweep\'s', V + '{{PASS pairown}}', 0, 'not a PASS'),
                ("the guest's log is empty", V + '{{PASS pairnone}}', 0, "guest's log is empty"),
                ('a PASS with a made fault in it', V + '{{PASS offgood}}', 0, 'made fault'),
                ('a FAIL that does not say what was broken', V + '{{FAIL bad}}', 0, 'say what was broken'),
                ('red with no reason', V + '{{RED bad | x}}', 0, 'without a reason'),
                ('"passed" beside a run that measured', V + 'The flight check passed; 12 ms {{RAN num}}', 0, 'a verdict by hand'),
                ('"green" beside a true PASS', V + '{{PASS good}}, and the rest are green', 0, 'a verdict by hand'),
                ('a verdict in the reason of a red', V + '{{RED bad | the others are all green}}', 0, 'a verdict by hand'),
                ('a part of a check', V + 'Two of them: {{PASS part}}', 1, ''),
                ('a part of a check, named as the whole', V + 'OTHER on two of them: {{PASS partoth}}', 0, 'OTHER is named'),
                ('a part that prints a line the sweep does not allow', V + '{{PASS parterr}}', 0, "the sweep's judge"),
                ('a check with its guest', V + '`twoguest`: {{PASS both}}', 1, ''),
                ("a check that wants a guest, the host's half alone", V + '{{PASS alone}}', 0, 'none was started'),
                ('the same, with the guest\'s switches put on the host', V + '{{PASS alone2}}', 0, 'none was started'),
                ('no such run', V + '{{PASS none}}', 0, 'no record')):
            want(name, m.entry(body), go, why)
        r = m.run('good', 'other', check=('--host', '--other'))
        want("another check under a name that is taken", (r.returncode, r.stdout), 0, 'belongs to another command')
        m.run('gap', 'gap', '--of-gap'); m.run('longsaid', 'long', '--of-long')
        for name, run, part in (('a gap named behind a PASS stands in the entry', 'gap', 'KNOWN GAP, not passed: the left hand'), ('a verdict too long for the entry says that it is cut', 'longsaid', 'characters more in its log]')):
            code, out = m.entry(V + '{{PASS %s}}' % run)
            text = open(os.path.join(m.t, 'out.md'), encoding='utf-8').read() if code == 0 else out
            want(name, (code if part in text else 1, text), 1)
        json.dump({'name': 'oldkind', 'exits': [0], 'at': 'then', 'how': 'run'}, open(os.path.join(m.env['OC_VERDICTS'], 'oldkind.json'), 'w'))
        want('a record of the old kind', m.entry(V + '{{PASS oldkind}}'), 0, 'a record of the old kind')
        f = [os.path.join(m.env['OC_VERDICTS'], 'logs', x[0]) for x in json.load(open(os.path.join(m.env['OC_VERDICTS'], 'bad.json')))['logs']][0]
        open(f, 'wb').write(gzip.compress(b'ZED: PASS\n'))
        want('a log changed afterwards', m.entry(V + '{{PASS bad}}'), 0, 'not the one that ran')
        m.put('mods/base/models/m.glb', 'two')
        r = m.run('stale', 'good')
        want('a model newer than its import', (r.returncode, r.stdout), 0, 'import first')
        m.put('mods/base/models/m.glb', 'one')
        m.put('a.gd', 'three\n')
        want('ran on other files', m.entry(V + '{{PASS good}}'), 0, 'did not run on what lands')
        m.put('a.gd', 'two @@N@@\n')
        m.run('num1', 'good')
        m.put('a.gd', 'two 12\n')
        want("the landing's number put in", m.entry(V + '{{PASS num1}}'), 1)
        q = subprocess.Popen([sys.executable, '-B', me, 'run', 'mv', '--secs', '4', '--', sys.executable, 'fake_godot.py', '--host', '--wait', '--port=good'], cwd=m.w, env=m.env, stdout=subprocess.DEVNULL)
        time.sleep(2)
        m.put('a.gd', 'four\n')
        q.wait()
        want('files changed while it ran', m.entry(V + '{{PASS mv}}'), 0, 'files changed while it ran')

        # an older main
        m.run('kept', 'good', '--bake-dir=kept_city', check=('--host', '--kept'))
        want('a check with a kept city in its own line, by its name', m.entry(V + '`kept_city`: {{PASS kept}}'), 1)
        m.run('oneown', 'good', '--one', check=('--host', '--unlisted'))
        want('PASS, but exit 1, of a run that is not in the list', m.entry(V + '{{PASS oneown}}'), 0, 'exit 1')
        m.run('groups', 'groups'); m.run('groupsown', 'groups', check=('--host', '--unlisted'))
        want('an early group that fails, of a check in the list', m.entry(V + '{{PASS groups}}'), 0, 'FIRST: FAIL')
        want('an early group that fails, of a run that is not', m.entry(V + '{{PASS groupsown}}'), 0, 'FIRST: FAIL')
        want('and named as red', m.entry(V + '{{RED groups | the first group is not built yet}}'), 1)

        def later(name, go, why='', do=lambda x: None, times=1, mine=lambda x: x.put('a.gd', 'two\n'), short='load', part=False, age=0, again=lambda x: None, fix=lambda x: None):
            """`long` ran on an older main; `short` is what ran on this one: the load check, unless said; `part`: and a part of the piece's own check."""
            x = Made(t, me)
            mine(x)
            x.run('long', 'good')
            if age:
                p = os.path.join(x.env['OC_VERDICTS'], 'long.json')
                r = json.load(open(p)); r['clock'] -= age * 3600; json.dump(r, open(p, 'w'))
            x.under(lambda: do(x), times)
            again(x)
            fix(x)
            b = V + '{{PASS long}}'
            for n in filter(None, (short, 'part' if part else None)):
                a = {'load': ('load', (), dict(check=('--host', '--dump=8'))), 'load_solo': ('load', (), dict(check=('--host', '--dump=8', '--solo'))), 'self': ('good', (), dict(game=False)),
                     'gameself': ('good', ('--selftest',), {}), 'part': ('good', ('--of=two',), {})}[n]
                x.run(n, a[0], *a[1], **a[2])
                b += ', {{PASS %s}}' % n
            code, out = x.entry(b)
            want('older main: ' + name, (code, out + (open(os.path.join(x.t, 'out.md'), encoding='utf-8').read() if code == 0 else '')), go, why)

        def square(x):
            x.cells = [[1, 1], [60, 60], [2, 1]]; x.row[10] = 'N'; x.map()

        def mine(x, own=[30, 1]):
            x.map(x.cells[:1] + [own] + x.cells[1:])
        elsewhere = lambda x: x.put('core/other.gd', 'x\n')
        far = lambda x: (setattr(x, 'cells', [[1, 1], [60, 60], [2, 1]]), x.map())
        later('nothing near it changed', 1, do=elsewhere)
        later('many commits that touch none of its files', 1, do=elsewhere, times=25)
        later('too many hours ago', 0, 'hours ago', do=elsewhere, age=KEPT_HOURS + 1)
        later("the check's own script changed", 0, 'tools/x.py', do=lambda x: x.put('tools/x.py', SAY + '# more\n'), mine=lambda x: (x.put('a.gd', 'two\n'), x.run('own', 'good', game=False)),
              fix=lambda x: os.replace(os.path.join(x.env['OC_VERDICTS'], 'own.json'), os.path.join(x.env['OC_VERDICTS'], 'long.json')))
        later("the script behind the game's switch changed", 0, 'tools/zed.gd', do=lambda x: x.put('tools/zed.gd', 'two\n'))
        later('a script that one names changed', 0, 'tools/zed_more.gd', do=lambda x: x.put('tools/zed_more.gd', 'two\n'))
        later("another switch's script changed", 1, do=lambda x: x.put('tools/other.gd', 'two\n'))
        later('nothing ran on this main, and the older run stands', 1, do=elsewhere, short=None)
        city = lambda x: x.put('core/city.gd', 'two\n')
        block = lambda x: x.put('mods/base/blocks/b.tscn', 'two\n')
        later('a whole run that no longer stands is history beside a part on this main', 1, 'history: on main', do=lambda x: x.put('tools/zed.gd', 'two\n'), part=True)
        later('map: the same, a ground script moved', 1, 'and since then: core/city.gd', do=city, mine=block, part=True)
        later('map: the part, and no load check on this main', 0, 'the load check has to have passed', do=city, mine=block, short=None, part=True)
        own = dict(mine=lambda x: (mine(x), x.run('own', 'good', game=False)), again=mine, fix=lambda x: os.replace(os.path.join(x.env['OC_VERDICTS'], 'own.json'), os.path.join(x.env['OC_VERDICTS'], 'long.json')), do=elsewhere)
        for name, short in (('only the quick load check is of the game', 'load_solo'), ('only the load check is of the game', 'load'), ('only a self-test', 'self'), ("only the game's own self-test", 'gameself'), ('no run of the game at all', None)):
            later('map: ' + name, 0, 'no check of this piece', short=short, **own)
        later('map: with a part of its own check beside it', 1, part=True, **own)
        later('map: another square in, far away, the same difference', 1, do=far, mine=mine, again=mine)
        later('map: another square in, near', 0, 'near its own squares', do=lambda x: (setattr(x, 'cells', [[1, 1], [31, 2], [2, 1]]), x.map()), mine=mine, again=mine)
        later('map: a district painted near', 0, 'near its own squares', do=lambda x: (x.row.update({10: 'N'}), x.map()), mine=lambda x: mine(x, [9, 1]), again=lambda x: mine(x, [9, 1]))
        later('map: this piece is not the same any more', 0, 'did not run on what lands', do=far, mine=mine, again=lambda x: mine(x, [30, 6]))
        later('map: a pit was dug underneath', 0, 'region.json "earthworks"', do=lambda x: (x.land['earthworks'].append(cut('new', 8, [32, 1])), x.map()), mine=mine, again=mine)
        def land(key, f):
            return dict(do=lambda x: (x.land.update({key: f(x.land[key])}), x.map()), mine=mine, again=mine)
        near, away = 'near its own squares', 1
        later('map: a pit four squares off', away, **land('earthworks', lambda l: l + [cut('new', 8, [35, 1])]))
        later('map: a pit that does not say where it is', 0, 'cannot be compared', **land('earthworks', lambda l: l + [cut('new', 8, None)]))
        later('map: two cuts in another order', 0, 'cannot be compared', **land('earthworks', lambda l: l[::-1]))
        later('map: a long way bent far off', away, **land('ways', lambda l: [{**l[0], 'run': [[0, 9100]] + l[0]['run'][1:]}]))
        later('map: a long way bent near', 0, near, **land('ways', lambda l: [{**l[0], 'run': l[0]['run'][:-1] + [[3050, 0]]}]))
        later('map: a long way that passes near given more lanes', 0, near, **land('ways', lambda l: [{**l[0], 'lanes': 4}]))
        later('map: a lake raised far off', away, **land('waters', lambda l: [{**l[0], 'level': 2}]))
        later('map: a lake let in near', 0, near, **land('waters', lambda l: l + [{'name': 'pond', 'level': 1, 'cells': [[29, 2]]}]))
        later('map: a river, wherever it is', 0, 'region.json "rivers"', **land('rivers', lambda l: [{'name': 'r', 'run': [[9000, 9000], [9100, 9000]]}]))
        later('map: a new look for a way', away, do=lambda x: x.put(LOOKS, '{"road": 1, "bridge": 2}'), mine=mine, again=mine)
        later('map: a look that ways wear changed', 0, 'ways_look.json', do=lambda x: x.put(LOOKS, '{"road": 3}'), mine=mine, again=mine)
        later('map: core/city.gd moved', 0, 'core/city.gd', do=lambda x: x.put('core/city.gd', 'two\n'), mine=mine, again=mine)
        later('map: core/square.gd moved', 0, 'core/square.gd', do=lambda x: x.put('core/square.gd', 'two\n'), mine=mine, again=mine)
        later('map: a block alone, and core/square.gd moved', 0, 'core/square.gd', do=lambda x: x.put('core/square.gd', 'two\n'), mine=lambda x: x.put('mods/base/blocks/b.tscn', 'two\n'))
        later('map: a model its block uses changed', 0, 'mods/base/models/n.glb', do=lambda x: x.put('mods/base/models/n.glb', 'two'), mine=lambda x: x.put('mods/base/blocks/b.tscn', 'path="res://mods/base/models/n.glb"\n'))
        x = Made(t, me)
        mine(x)
        r = json.load(open(os.path.join(x.w, REGION))); r['cells'].append({'at': [9, 9]}); x.put(REGION, json.dumps(r))
        x.run('long', 'good')
        want('map: region.json edited by hand', x.entry(V + '{{PASS long}}'), 0, 'is not what tools/make_region.py writes')

        # what is pushed
        def pushing(name, go, why='', body=V + '`flight`: {{PASS good}}\n- With the wing off: {{FAIL off}}\n- 12 ms {{RAN num}}', spoil=None, late=None, tool=None):
            x = Made(t, tool or me)
            x.put('a.gd', 'two\n')
            x.run('good', 'good'); x.run('bad', 'bad'); x.run('off', 'bad', '--zed-off'); x.run('num', 'num', '--time'); x.run('part', 'good', '--of=two')
            if late:
                late(x)
            want('push: ' + name, x.push(body, spoil), go, why)
            return x
        pushing('a true entry', 1, '1 entry and 3 runs read, nothing to refuse')
        pushing('a red named as red', 1, body=V + '{{RED bad | the furnaces do not glow yet}}')
        pushing('a part of a check', 1, body=V + 'Two of them: {{PASS part}}')
        idof = lambda x, n: json.load(open(os.path.join(x.env['OC_VERDICTS'], n + '.json'), encoding='utf-8'))['id']
        for name, words, go in (('a FAIL behind the writer\'s own words', 'the wing holds now, on the guest too (run %s)', 0), ('a FAIL by its bare number', 'the wing holds now, see run %s', 0)):
            for n in ('bad', 'groups', 'good'):
                x = Made(t, me); x.put('a.gd', 'two\n'); x.run('good', 'good'); x.run('bad', 'bad'); x.run('groups', 'groups'); x.run('num', 'num', '--time')
                want(f'push: {name}, {n}', x.push(V + '`flight`: {{PASS good}}\n\n**What a player sees.** The plane: WORDS.\n', lambda s: s.replace('WORDS', words % idof(x, n))), n == 'good', '' if n == 'good' else 'its record says')
        extra = lambda x: (x.run('badmore', 'bad', '--of=two'), x.run('groups', 'groups'))
        pushing('a FAIL with a switch the check has not', 1, body=V + 'Shown failing first: {{FAIL badmore | the lamp taken out}}', late=extra)
        pushing('a FAIL of an early group, exit 0', 1, body=V + 'Shown failing first: {{FAIL groups | the left hand taken off}}', late=extra)
        pushing('a part of a check, the note taken out', 0, 'leaves out what else was asked', body=V + 'Two of them: {{PASS part}}', spoil=lambda s: s.replace(', with --of=two', ''))
        pushing('"green" written in afterwards, beside a run', 0, 'a verdict by hand', spoil=lambda s: s.replace('- 12 ms', '- All green, 12 ms'))
        pushing('a run number that is not there', 0, 'no record', spoil=lambda s: re.sub(r'\(run [0-9a-f]{10}', '(run 0123456789', s, count=1))
        pushing('the verdict changed after it was put in', 0, 'does not say what the run said', spoil=lambda s: s.replace('ZED: FAIL (1) (run', 'ZED: FAIL (0) (run'))
        pushing('a PASS put in by hand afterwards', 0, 'written by hand', spoil=lambda s: s + '\nZED: PASS\n')
        pushing('a PASS put into an older entry', 0, 'an older part of the DEVLOG', spoil=lambda s: s.replace('old words', 'old words, ZED: PASS'))
        pushing('a file changed after the entry was made', 0, 'did not run on what lands', spoil=lambda s: (open(os.path.join(t, f'repo{Made.count}', 'a.gd'), 'w').write('five\n'), s)[1])

        five = lambda s: (open(os.path.join(t, f'repo{Made.count}', 'a.gd'), 'w').write('five\n'), s)[1]
        def said_soft(x, words):
            """The push went through; was the warning printed?"""
            old = x.git('rev-parse', 'HEAD~1')
            r = x.tool('hook', say=f"refs/heads/x {x.git('rev-parse', 'HEAD')} refs/heads/main {old}\n")
            out = r.stdout + r.stderr
            want('the warning is printed: ' + words, (r.returncode if words in out and 'a warning, not a refusal' in out else 1, out), 1)
        said_soft(pushing('until the core is in: a file changed after the entry was made', 1, spoil=five, tool=soft), 'did not run on what lands')
        pushing('until the core is in: a verdict changed by hand is refused all the same', 0, 'does not say what the run said', spoil=lambda s: s.replace('ZED: FAIL (1) (run', 'ZED: FAIL (0) (run'), tool=soft)
        pushing('until the core is in: a PASS put in by hand is refused all the same', 0, 'written by hand', spoil=lambda s: s + '\nZED: PASS\n', tool=soft)
        other = '\n\n**Run on another machine.**\n- `other_check` on Mark: passed (run 0123abcdef, commit 5f6d32e73).\n- Windows, commit 5f6d32e73: 36 ms the longest frame (run 0123abcde0).\n\n**Not verified.** Windows by day.'
        base = V + '`flight`: {{PASS good}}'
        pushing('what ran on another machine, under its own heading', 1, body=base + other)
        pushing('the same, without the commit', 0, 'without the commit', body=base + other, spoil=lambda s: s.replace(', commit 5f6d32e73)', ')'))
        pushing('the same, without the run', 0, "without the run's number", body=base + other, spoil=lambda s: s.replace('(run 0123abcde0)', ''))
        pushing('the same, without the machine', 0, 'without the machine', body=base + other, spoil=lambda s: s.replace(' on Mark', ''))
        pushing('the same, with PASS', 0, 'plain words how it ended', body=base + other, spoil=lambda s: s.replace(': passed (', ': PASS ('))
        pushing('a run of this machine under that heading', 0, 'was run on this machine', body=base + other, spoil=lambda s: s.replace('0123abcdef', re.search(r'run ([0-9a-f]{10})', s)[1]))
        pushing('a verdict by hand in the heading after it', 0, 'written by hand', body=base + other, spoil=lambda s: s + ' ZED: PASS\n')
        plainly = lambda words: (lambda s: s.replace('**Verified.**', '**Verified.**\n- ' + words))
        said_soft(pushing('until the core is in: a point with no run that claims no verdict', 1, spoil=plainly('The file parses as Python 3.9.'), tool=soft), 'a point under Verified with no run')
        pushing('until the core is in: a verdict with no run is refused all the same', 0, 'a verdict by hand', spoil=plainly('`flight` passed on the other machine.'), tool=soft)
        x = Made(t, soft)
        x.put('a.gd', 'two\n'); x.run('good', 'good'); x.put('r1.log', 'x'); x.git('add', '-f', 'r1.log')
        want('a stray log beside the change', x.entry(V + '{{PASS good}}'), 1)
        x = Made(t, soft)
        x.put('a.gd', 'two\n'); x.run('good', 'good'); x.put('a.gd', 'four\n')
        want('until the core is in, the entry itself: a file changed after the run', x.entry(V + '{{PASS good}}'), 0, 'did not run on what lands')

        x = Made(t, me)
        x.put('a.gd', 'three\n')
        x.run('good', 'good')
        old, tag = x.git('rev-parse', 'HEAD'), json.load(open(os.path.join(x.env['OC_VERDICTS'], 'good.json')))['id']
        x.put('a.gd', 'two\n')
        x.put('DEVLOG.md', open(os.path.join(x.w, 'DEVLOG.md'), encoding='utf-8').read() + f'\n## Iteration 2 (now): new\n\n{V}ZED: PASS (3) (run {tag})\n')
        x.commit('Iteration 2')
        x.put('a.gd', 'three\n')
        x.commit('more of it')
        r = x.tool('hook', say=f"refs/heads/x {x.git('rev-parse', 'HEAD')} refs/heads/main {old}\n")
        want("push: an earlier commit with the run of a later one's file", (r.returncode, r.stdout + r.stderr[-300:]), 0, 'did not run on what lands')
        x = Made(t, me)
        x.put('a.gd', 'two\n'); x.put('b.gd', 'two\n')
        x.run('good', 'good')
        old, tag = x.git('rev-parse', 'HEAD'), json.load(open(os.path.join(x.env['OC_VERDICTS'], 'good.json')))['id']
        log = open(os.path.join(x.w, 'DEVLOG.md'), encoding='utf-8').read()
        for n, f in ((2, 'b.gd'), (3, 'a.gd')):
            log += f'\n## Iteration {n} (now): new\n\n{V}ZED: PASS (3) (run {tag})\n'
            x.put('DEVLOG.md', log)
            x.git('add', 'DEVLOG.md', f)
            x.git('commit', '-qm', f'Iteration {n}')
        r = x.tool('hook', say=f"refs/heads/x {x.git('rev-parse', 'HEAD')} refs/heads/main {old}\n")
        want('push: two commits together, one run on the whole', (r.returncode, r.stdout + r.stderr[-300:]), 1)

        def hand(x):
            x.tool('start', x.w, 'byhand')
            x.put('../h.txt', 'ZED: PASS\n')
            x.tool('end', x.w, 'byhand', '0', os.path.join(t, 'h.txt'))
        pushing('a record made by hand', 0, 'recorded by hand', body=V + '{{PASS byhand}}', late=hand)
    print('VERDICTS: PASS' if not wrong else f'VERDICTS: FAIL ({wrong})')
    return 1 if wrong else 0


def guards():
    """Every guard taken out alone: the self-test has to end in its own FAIL line, not in a crash."""
    from concurrent.futures import ThreadPoolExecutor
    def one(b):
        r = subprocess.run([sys.executable, '-B', os.path.abspath(__file__), '--selftest', '--break=' + b], capture_output=True, text=True)
        end = (r.stdout.strip().splitlines() or ['nothing'])[-1]
        return b, r.returncode == 1 and end.startswith('VERDICTS: FAIL ('), end
    kept = []
    with ThreadPoolExecutor(4) as pool:
        for b, ok, end in pool.map(one, BREAKS):
            print(f"VERDICTS_GUARDS {'ok' if ok else 'FAIL'}: without '{b}' the self-test says {end}", flush=True)
            kept += [] if ok else [b]
    print(f'VERDICTS_GUARDS: PASS ({len(BREAKS)} guards, each missed when it was taken out)' if not kept else f'VERDICTS_GUARDS: FAIL ({len(kept)}: {", ".join(kept)})')
    return 1 if kept else 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['--guards']:
        sys.exit(guards())
    if a[:1] == ['--selftest']:
        sys.exit(selftest(a[1].split('=', 1)[1] if len(a) > 1 else None))
    if a[:1] == ['run'] and '--' in a and len(a) > 3:
        sys.exit(run(a[1:]))
    if a[:1] == ['entry'] and len(a) in (3, 4):
        sys.exit(entry(*a[1:]))
    if a == ['hook']:
        sys.exit(hook(sys.stdin.read()))
    if a[:1] == ['show'] and len(a) == 2:
        sys.exit(show(a[1]))
    if a[:1] == ['start'] and len(a) == 3:
        sys.exit(start(*a[1:]))
    if a[:1] == ['end'] and len(a) > 4:
        sys.exit(end(a[1], a[2], a[3].split(','), a[4:]))
    print(__doc__)
    sys.exit(2)
