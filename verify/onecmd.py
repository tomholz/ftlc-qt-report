#!/usr/bin/env python3
# Local script: it needs our build folders and does not run from this repository alone; QT_ROOT = root of the working folder (layout: verify/README.md).
"""onecmd.py [-p] <program.cpp> <output> <CMake target>...  Build a program and Qt targets from source with one ftlc command.

Options come from Qt's CMake build (build-ftlc24, `ninja -t compdb`) and are merged. Kept as precompiled objects:
C files, third-party targets (Bundled*), and targets whose generated .moc files share a name with another target's.
List targets with dependents first (Widgets, Gui, Core). A + before a target keeps it precompiled. Everything precompiled goes in
a list from which only the needed files are linked, as a linker does with archives. ftlc does not do that itself when a source
file is on the command line. The names come from object files, compiled once per compiler into scratch/onecmd-cache.
TREES: build folders to read, separated by spaces (default build-ftlc24; the app also needs na/ftlc and app/ftlc3). STD: default c++20.
Environment: FTLC (compiler), EXTRA (more options, objects or archives), CAP (memory limit, default 13G). -p only prints the plan."""
import collections, concurrent.futures, glob, hashlib, json, os, re, shlex, subprocess, sys
Q = os.environ['QT_ROOT']; B = Q + '/build-ftlc24'
# Options that only restrict what a library's own code may use, or that differ between libraries on purpose.
DROP = re.compile(r'-DQT_NO_(CAST_\w+|SCOPED_POINTER|DATASTREAM|MESSAGELOGCONTEXT|EXCEPTIONS|FOREACH|URL_CAST\w*|NARROWING\w*|CONTEXTLESS\w*|QASCONST|QSNPRINTF|JAVA\w*|AS_CONST)\b|-DQT_ENABLE_STRICT_MODE|-DQT_PLUGIN$|-fno-exceptions|-fno-lto|-std=|-W|-O|-g$')
MORE = os.environ.get('DROPX', '')  # more options to leave out (regular expression)

def targets():
    T = collections.defaultdict(list)
    for tree in os.environ.get('TREES', 'build-ftlc24').split():
        b = os.path.join(Q, tree)
        out = subprocess.run(['ninja', '-t', 'compdb'], cwd=b, capture_output=True, text=True, check=True).stdout
        for e in json.loads(out):
            m = re.search(r'\s-o (\S*CMakeFiles/([^/]+)\.dir/\S+)', e['command'])
            if not m or ' -c ' not in e['command']: continue
            a = shlex.split(e['command'])[1:]
            a = ['-I' + os.path.join(b, x[2:]) if x.startswith('-I') and not os.path.isabs(x[2:]) else x for x in a]
            T[m[2]].append((os.path.join(b, e['file']), os.path.join(b, m[1]), a))
    return T

def options(a):
    i = 0
    while i < len(a):
        if a[i] in ('-o', '-MF', '-MT', '-c'): i += 2; continue
        if a[i] in ('-include', '-idirafter', '-isystem', '-x'): yield tuple(a[i:i + 2]); i += 2; continue
        if not a[i].startswith('-M') and not DROP.match(a[i]) and not (MORE and re.match(MORE, a[i])): yield (a[i],)
        i += 1

def names(o):
    """The names an ftlc object file defines and needs."""
    d = open(o, 'rb').read(); r = []
    for k in (b'defs', b'undefs'):
        m = re.search(rb'\n' + k + rb' (\d+)\n', d)
        r.append(set(d[m.end():m.end() + int(m[1])].split(b'\n')) - {b''} if m else set())
    return r

def members(archive, to):
    """Unpack an archive (names may repeat, so files are numbered)."""
    d = open(archive, 'rb').read(); i = 8; table = b''; out = []; os.makedirs(to, exist_ok=True)
    if not d.startswith(b'!<arch>\n'): sys.exit(f'not a plain archive: {archive}')
    while i + 60 <= len(d):
        n = d[i:i + 16].rstrip(); size = int(d[i + 48:i + 58]); body = d[i + 60:i + 60 + size]; i += 60 + size + (size & 1)
        if n == b'//': table = body; continue
        if n in (b'/', b'/SYM64/'): continue
        n = table[int(n[1:]):].split(b'/\n')[0] if n[:1] == b'/' else n.rstrip(b'/')
        f = f'{to}/{len(out)}_{n.decode()}'; out.append(f)
        if not os.path.exists(f) or os.path.getmtime(f) < os.path.getmtime(archive): open(f, 'wb').write(body)
    return out

def main():
    plan = sys.argv[1] == '-p'; prog, out, *want = sys.argv[1 + plan:]
    T = targets(); flags = []; seen = set(); src = []; obj = []; values = {}; mocs = {}; whole = []
    for t in want:
        keep = t.startswith('+'); t = t.lstrip('+')
        if t not in T: sys.exit(f'no such target: {t}')
        gen = {os.path.basename(m) for d in {a[2:] for _, _, x in T[t] for a in x if a.startswith('-I') and a.endswith(f'/{t}_autogen/include')} for m in glob.glob(d + '/**/*.moc', recursive=True)}
        clash = sorted(gen & set(mocs))
        if keep or t.startswith('Bundled') or clash:
            whole.append(t + (f" (same {clash[0]} as {mocs[clash[0]]})" if clash else "")); obj += [o for _, o, _ in T[t]]; continue
        mocs.update((m, t) for m in gen)
        for f, o, a in T[t]:
            if f.endswith('.c'): obj.append(o); continue
            if f != os.path.abspath(prog): src.append(f)
            for x in options(a):
                if x in seen: continue
                seen.add(x); flags.append(x)
                if x[0].startswith('-D'):
                    k, _, v = x[0][2:].partition('=')
                    if values.setdefault(k, v) != v: sys.exit(f'conflicting -D{k}: {values[k]!r} and {v!r} (target {t})')
    print(f'{len(src)} sources, {len(obj)} objects; precompiled targets: {", ".join(whole) or "none"}', flush=True)
    if plan: return
    cc = os.environ.get('FTLC', Q + '/scratch/ftlcfix5/build/ftlc')
    log = os.path.abspath(out) + '.log'
    cache = Q + '/scratch/onecmd-cache/' + hashlib.sha256(open(cc, 'rb').read()).hexdigest()[:12]
    cached = lambda o: cache + '/' + (os.path.relpath(o, B) if o.startswith(B + '/') else os.path.relpath(o, Q))
    def build(x):
        f, o, a = x; c = cached(o)
        if os.path.exists(c) and os.path.getmtime(c) > os.path.getmtime(f): return
        os.makedirs(os.path.dirname(c), exist_ok=True); b = [cc]; i = 0
        while i < len(a):
            if a[i] in ('-MF', '-MT', '-o'): i += 2; continue
            if a[i] != '-MD': b.append(a[i])
            i += 1
        r = subprocess.run([*b, '-w', '-o', c], cwd=B, capture_output=True, text=True, env={**os.environ, 'FTLC_JOBS': '1'})
        if r.returncode: raise SystemExit(f'{f}: {r.stderr[:600]}')
    every = [x for t in want for x in T[t.lstrip('+')]]; made = {x[1] for x in every}
    with concurrent.futures.ThreadPoolExecutor(12) as ex: list(ex.map(build, every))
    extra = shlex.split(os.environ.get('EXTRA', '')); lib = [cached(o) for o in obj]
    for x in extra:
        if x.endswith('.a'): lib += members(x, cache + '/ar' + x)
    base = [y for x in flags for y in x] + ['-std=' + os.environ.get('STD', 'c++20'), os.environ.get('OPT', '-O3'), '-DQT_STATICPLUGIN', '-w', '--color=never', '-ferror-limit=0']
    # WRAP: files that need QT_USE_QSTRINGBUILDER although the program does not use it. They get it from a wrapper.
    for w in os.environ.get('WRAP', '').split():
        hit = [i for i, f in enumerate(src) if f.endswith('/' + w)]
        if len(hit) != 1: continue
        os.makedirs(cache + '/wrap', exist_ok=True); f = cache + '/wrap/' + w.replace('/', '_')
        open(f, 'w').write(f'#define QT_USE_QSTRINGBUILDER\n#include "{src[hit[0]]}"\n'); src[hit[0]] = f
    if os.environ.get('CHECK'):  # only check each source on its own with the shared options
        def check(f):
            r = subprocess.run([cc, *base, '-fsyntax-only', f], cwd=B, capture_output=True, text=True, env={**os.environ, 'FTLC_JOBS': '1'})
            return f, r.returncode, [x for x in r.stderr.split('\n') if 'error:' in x]
        with concurrent.futures.ThreadPoolExecutor(10) as ex:
            for f, rc, e in ex.map(check, [os.path.abspath(prog), *src]):
                if rc: print(f.replace(Q + '/', ''), rc, *[x.replace(Q + '/', '')[:200] for x in e[:3]], sep='\n  ')
        return
    app = os.path.abspath(out) + '.app.o'
    r = subprocess.run([cc, *base, '-c', os.path.abspath(prog), '-o', app], cwd=B, capture_output=True, text=True)
    if r.returncode: sys.exit(r.stderr[:3000])
    have = set(); need = set(); kept = set(obj)
    for o in [app] + [cached(o) for _, o, _ in every if o not in kept]:
        d, u = names(o); have |= d; need |= u
    by = {}; summ = [names(o) for o in lib]; pick = set(); work = list(need - have)
    for i, (d, _) in enumerate(summ):
        for n in d: by.setdefault(n, i)
    while work:
        n = work.pop()
        if n in have or n not in by or by[n] in pick: continue
        i = by[n]; pick.add(i); have |= summ[i][0]; work += summ[i][1] - have
    print(f'using {len(pick)} of {len(lib)} precompiled files', flush=True); obj = [lib[i] for i in sorted(pick)]
    first = {cached(o) for t in want if t.startswith('+') for _, o, _ in T[t[1:]]}  # plugins, then Qt, then third party
    cmd = [os.environ.get('RUNCC', cc), *base, os.path.abspath(prog), *(o for o in obj if o in first), *src, *(o for o in obj if o not in first), *(x for x in extra if not x.endswith('.a')), '-o', os.path.abspath(out)]
    if os.environ.get('DUMP'):  # save the command instead of running it
        import json; json.dump({'cwd': B, 'base': base, 'src': [os.path.abspath(prog), *src], 'cmd': cmd}, open(os.environ['DUMP'], 'w')); return
    with open(log, 'w') as l:
        r = subprocess.run(['systemd-run', '--user', '--scope', '-q', '-p', 'MemoryMax=' + os.environ.get('CAP', '13G'), '-p', 'MemorySwapMax=0', '/usr/bin/time', '-f', 'peak %M KB, %e s', *cmd], cwd=B, stdout=l, stderr=l)
    text = open(log).read(); err = [x for x in text.split('\n') if 'error:' in x]
    print(f'rc {r.returncode}, {len(err)} errors, {(re.findall("peak .*", text) or ["no time"])[-1]}')
    for x in err[:15]: print(x.replace(Q + '/', '')[:230])
    sys.exit(r.returncode != 0)
main()
