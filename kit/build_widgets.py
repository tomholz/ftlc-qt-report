#!/usr/bin/env python3
"""Build a Qt Widgets program and the parts of Qt it needs from source with one ftlc command, run it, print time and memory.

  build_widgets.py --ftlc FTLC --qtbase QTBASE --work DIR [options]

FTLC    the compiler to measure (see build_compilers.sh; released 0.5.10 stops with 3 errors)
QTBASE  a checkout of Qt's qtbase at tag v6.12.1. It is only read: the script works on a patched copy in DIR.
DIR     work folder, created if missing. Steps already done there are not repeated, so several compilers can share it.

Needs Linux x86-64, Python 3.8 or later, g++ (C++17) and `patch`. No CMake, no network.
"""
import argparse, concurrent.futures, gzip, hashlib, json, os, re, shutil, struct, subprocess, sys, time, zlib

KIT = os.path.dirname(os.path.abspath(__file__))
VERSION = '6.12.1'


def say(*a): print(*a, flush=True)


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f: f.write(data if isinstance(data, bytes) else data.encode())


def run(cmd, **kw):
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace', **kw)
    if r.returncode: sys.exit(f'FAILED ({r.returncode}): {" ".join(cmd)[:1500]}\n{r.stdout[-4000:]}')
    return r.stdout


def parallel(jobs, n):
    """Run (function, arguments...) tuples on n threads; the first failure ends the program."""
    with concurrent.futures.ThreadPoolExecutor(n) as ex:
        for f in [ex.submit(j[0], *j[1:]) for j in jobs]: f.result()


# ---- Qt's generated files ------------------------------------------------------------------------------------------

def copy_qtbase(src, dst, fewer_rereads):
    """Copy the parts of qtbase that are used and apply our changes (with fewer_rereads also the optional patch)."""
    with open(src + '/.cmake.conf') as f:
        if f'"{VERSION}"' not in f.read(): sys.exit(f'{src} is not qtbase {VERSION}')
    tmp = dst + '.tmp'
    if os.path.exists(tmp): sys.exit(f'{tmp} is left from an interrupted run: use a new --work folder')
    os.makedirs(tmp)
    for d in ('src', 'mkspecs', 'cmake'): shutil.copytree(f'{src}/{d}', f'{tmp}/{d}', symlinks=True)
    for x in ['ftlc'] + ['fewer-rereads'] * fewer_rereads:
        say(run(['patch', '-p1', '-F0', '--no-backup-if-mismatch', '-s', '-i', f'{KIT}/patches/qtbase-6.12.1-{x}.patch'], cwd=tmp).strip() or f'patch {x} applied to the copy without fuzz')
    if fewer_rereads: write(tmp + '/fewer-rereads', '')
    os.rename(tmp, dst)


def host_tool(name, groups, m, p, jobs):
    """Compile one of Qt's own tools with g++ (moc and syncqt, both plain C++ programs)."""
    out = p('@build/host/bin/' + name); os.makedirs(p('@build/host/bin'), exist_ok=True)
    if os.path.exists(out): return out
    todo = []; link = []
    for g in reversed(groups):  # the tool itself, then the library it uses
        objs = []
        for f in m['host'][g]['files']:
            o = p(f'@build/host/{g}/') + re.sub(r'\W', '_', f) + '.o'; objs.append(o)
            opt = [p(x) for x in m['host'][g]['options'] if not (f.endswith('.c') and x.startswith('-std='))]
            todo.append((run, ['g++' if not f.endswith('.c') else 'gcc', *opt, '-w', '-c', p(f), '-o', o]))
        os.makedirs(p(f'@build/host/{g}'), exist_ok=True)
        if g == name: link += objs
        else: library = p(f'@build/host/{g}/lib{g}.a'); link.append(library); members = objs
    parallel(todo, jobs)
    if len(groups) > 1: run(['ar', 'rcs', library, *members])
    run(['g++', '-o', out + '.tmp', *link, '-pthread']); os.rename(out + '.tmp', out)
    return out


def forward_headers(tool, module, p, sub, extra):
    inc = p(f'@build/include/{module}'); priv = f'{inc}/{VERSION}/{module}'
    a = ['-module', module, '-moduleVersion', VERSION, '-sourceDir', p('@qtbase/' + sub), '-binaryDir', p('@build/' + sub),
         '-privateHeadersFilter', r'.+_p(ch)?\.h', '-includeDir', inc]
    for k in ('private', 'qpa', 'rhi', 'ssg', 'spi'): a += [f'-{k}IncludeDir', f'{priv}/{k}']
    run([tool, *a, *extra])


def qt_hash(s):
    h = 0
    for c in map(ord, s):
        h = ((h << 4) + c) & 0xffffffff; h ^= (h & 0xf0000000) >> 23
    return h & 0x0fffffff


def resource_file(r, p):
    """What `rcc --no-zstd` does (format version 3). Qt's rcc needs a complete g++ build of QtCore, so it is replaced here."""
    root = {}
    for alias, f in r['files']:
        d = root; parts = [x for x in (r['prefix'] + '/' + alias).split('/') if x]
        for x in parts[:-1]: d = d.setdefault(x, {})
        d[parts[-1]] = p(f)
    data = bytearray(); names = bytearray(); where = {}; seen = {}; flags_all = 0; blobs = {}
    def walk():  # folders in the order rcc visits them: a stack
        todo = [root]
        while todo:
            d = todo.pop(); kids = sorted(d.items(), key=lambda x: qt_hash(x[0])); yield d, kids
            todo += [v for _, v in kids if isinstance(v, dict)]
    for _, kids in walk():
        for n, v in kids:
            if n not in where:
                where[n] = len(names); names += struct.pack('>HI', len(n), qt_hash(n)) + n.encode('utf-16-be')
            if isinstance(v, dict): continue
            with open(v, 'rb') as f: raw = f.read()
            if raw not in seen:
                z = struct.pack('>I', len(raw)) + zlib.compress(raw, 9); flag = 0
                if raw and int(100.0 * (len(raw) - len(z)) / len(raw)) >= 70: flag = 1
                seen[raw] = (len(data), flag); flags_all |= flag
                body = z if flag else raw; data += struct.pack('>I', len(body)) + body
            blobs[v] = seen[raw]
    first = {}; n = 1
    for d, kids in walk(): first[id(d)] = n; n += len(kids)
    stamp = 1000 * 1700000000  # rcc stores the file's date here; a fixed one makes the program the same everywhere
    tree = bytearray(struct.pack('>IHII', 0, 2, len(root), 1) + struct.pack('>Q', 0))
    for d, kids in walk():
        for name, v in kids:
            if isinstance(v, dict): tree += struct.pack('>IHII', where[name], 2, len(v), first[id(v)]) + struct.pack('>Q', 0)
            else: tree += struct.pack('>IHHHI', where[name], blobs[v][1], 0, 1, blobs[v][0]) + struct.pack('>Q', stamp)
    def array(name, b):
        rows = [','.join(hex(x) for x in b[i:i + 16]) for i in range(0, len(b), 16)]
        return f'static const unsigned char {name}[] = {{\n' + ',\n'.join(rows) + '\n};\n\n'
    z = 'version += ::qResourceFeatureZlib();' if flags_all & 1 else ''
    n = r['name']
    return ('// Made by build_widgets.py in place of rcc\n' + array('qt_resource_data', data) + array('qt_resource_name', names) + array('qt_resource_struct', tree)
        + 'bool qRegisterResourceData(int, const unsigned char *, const unsigned char *, const unsigned char *);\n'
        + 'bool qUnregisterResourceData(int, const unsigned char *, const unsigned char *, const unsigned char *);\n'
        + ('static inline unsigned char qResourceFeatureZlib()\n{\n    extern const unsigned char qt_resourceFeatureZlib;\n    return qt_resourceFeatureZlib;\n}\n' if z else '')
        + f'int qInitResources_{n}();\nint qInitResources_{n}()\n{{\n    int version = 3;\n    qRegisterResourceData(version, qt_resource_struct, qt_resource_name, qt_resource_data);\n    return 1;\n}}\n'
        + f'int qCleanupResources_{n}();\nint qCleanupResources_{n}()\n{{\n    int version = 3;\n    {z}\n    qUnregisterResourceData(version, qt_resource_struct, qt_resource_name, qt_resource_data);\n    return 1;\n}}\n'
        + f'namespace {{\n   struct initializer {{\n       initializer() {{ qInitResources_{n}(); }}\n       ~initializer() {{ qCleanupResources_{n}(); }}\n   }} dummy;\n}}\n')


def mime_database(p):
    """What QtCompressMimeDatabase.cmake does."""
    with open(p('@qtbase/src/corelib/mimetypes/3rdparty/tika-mimetypes.xml'), 'rb') as f: raw = f.read()
    z = gzip.compress(raw, 9, mtime=0)
    rows = ',\n'.join(','.join(hex(x) for x in z[i:i + 12]) for i in range(0, len(z), 12))
    return ('#define MIME_DATABASE_IS_GZIP\nstatic const unsigned char mimetype_database[] = {\n' + rows
        + f'\n}};\nstatic constexpr size_t MimeTypeDatabaseOriginalSize = {len(raw)};\n')


def generate(m, p, ftlc, jobs):
    shutil.copytree(KIT + '/data/generated', p('@build'), dirs_exist_ok=True)
    syncqt = host_tool('syncqt', ['syncqt'], m, p, jobs)
    for mod, sub, extra in (
            ('QtCore', 'src/corelib', ['global/qconfig.h', 'global/qconfig_p.h', 'global/qtdeprecationdefinitions.h', 'qtcore-config.h', 'qtcore-config_p.h']),
            ('QtGui', 'src/gui', ['qtgui-config.h', 'qtgui-config_p.h']),
            ('QtWidgets', 'src/widgets', ['qtwidgets-config.h', 'qtwidgets-config_p.h'])):
        flt = ['-qpaHeadersFilter', r'(^|/)qplatform.+\.h$|(^|/)qwindowsystem.+\.h$', '-rhiHeadersFilter',
               r'(^|/)qrhi\.h$|(^|/)qrhi_platform\.h$|(^|/)qshader\.h$|(^|/)qshaderdescription\.h$'] if mod == 'QtGui' else []
        forward_headers(syncqt, mod, p, sub, [*flt, '-all', '-generatedHeaders', *(p(f'@build/{sub}/{x}') for x in extra), p(f'@build/include/{mod}/{mod}Depends')])
        # Without CMake's header lists, syncqt also puts headers for other systems and switched-off features into <QtCore/QtCore>.
        write(f := p(f'@build/include/{mod}/{mod}'), re.sub(r'#include <\w+/(qconfig-bootstrapped|qharmony\w+|qjni\w+|qrangemodel\w*|qutimimeconverter|qwindowsmimeconverter)\.h>\n', '', open(f).read()))
    for x in ('zlib.h', 'zconf.h'): write(p('@build/include/QtZlib/' + x), f'#include "{p("@qtbase/src/3rdparty/zlib/src/" + x)}"\n')
    moc = host_tool('moc', ['Bootstrap', 'moc'], m, p, jobs)
    write(p('@build/host/empty.cpp'), '')
    predefs = p('@build/host/moc_predefs.h')
    write(predefs, run([ftlc, '-std=gnu++17', '-w', '-dM', '-E', p('@build/host/empty.cpp')]))
    os.makedirs(p('@build/src/corelib/kernel'), exist_ok=True)
    run([moc, '-o', p('@build/src/corelib/kernel/moc_qobject.cpp'), 'kernel/qobject.h'], cwd=p('@qtbase/src/corelib'))
    todo = []
    for t in m['moc']:
        opt = ['-D' + x for x in t['defines']] + ['-I' + p(x) for x in t['includes']] + ['--include', predefs]
        for o, f in t['jobs']:
            o = p(t['dir'] + '/' + o); os.makedirs(os.path.dirname(o), exist_ok=True); todo.append((run, [moc, *opt, '-o', o, p(f)]))
        write(p(t['dir'] + '/mocs_compilation.cpp'), '// This file is autogenerated. Changes will be overwritten.\n' + ''.join(f'#include "{x}"\n' for x in t['compilation']))
    parallel(todo, jobs)
    for r in m['resources']: write(p(r['out']), resource_file(r, p))
    write(p('@build/src/corelib/.rcc/qmimeprovider_database.cpp'), mime_database(p))


# ---- The build -----------------------------------------------------------------------------------------------------

def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('--ftlc', required=True); a.add_argument('--qtbase', required=True); a.add_argument('--work', required=True)
    a.add_argument('--name', help='name for the output files (default: from the compiler\'s contents)')
    a.add_argument('--jobs', type=int, default=6, help='threads for ftlc\'s back end (FTLC_JOBS), default 6 as in the report')
    a.add_argument('--prepare-jobs', type=int, default=os.cpu_count(), help='parallel processes while preparing (default: all CPUs)')
    a.add_argument('--wrap', default='', help='put this in front of the measured command, for example "taskset -c 0-7"')
    a.add_argument('--prepare-only', action='store_true', help='stop before the measured command')
    a.add_argument('--qt-fewer-rereads', action='store_true', help='also change six Qt headers so that ftlc reads them once instead of once per file (faster; needs its own --work folder)')
    o = a.parse_args(); t0 = time.time()
    ftlc = os.path.abspath(o.ftlc); W = os.path.abspath(o.work); os.makedirs(W, exist_ok=True)
    if re.search(r'\s', W): sys.exit('--work must not contain spaces')
    p = lambda x: x.replace('@qtbase', W + '/qtbase').replace('@build', W + '/build').replace('@kit', KIT)
    with open(KIT + '/data/manifest.json') as f: m = json.load(f)
    with open(ftlc, 'rb') as f: tag = hashlib.sha256(f.read()).hexdigest()[:12]
    name = o.name or tag
    if not os.path.exists(W + '/qtbase'): copy_qtbase(os.path.abspath(o.qtbase), W + '/qtbase', o.qt_fewer_rereads)
    if os.path.exists(W + '/qtbase/fewer-rereads') != o.qt_fewer_rereads: sys.exit(f'{W} was prepared {"without" if o.qt_fewer_rereads else "with"} --qt-fewer-rereads: use another --work folder')
    done = W + '/build/prepared'
    if not os.path.exists(done):
        generate(m, p, ftlc, o.prepare_jobs)
        for f in m['sources']:
            if isinstance(f, dict): write(p('@build/wrap/') + '_'.join(f['wrap'].split('/')[-2:]), f'#define QT_USE_QSTRINGBUILDER\n#include "{p(f["wrap"])}"\n')
        write(done, '')
        say(f'generated files ready after {time.time() - t0:.0f} s')
    src = [p('@build/wrap/') + '_'.join(f['wrap'].split('/')[-2:]) if isinstance(f, dict) else p(f) for f in m['sources']]
    lost = [f for f in src if not os.path.exists(f)]
    if lost: sys.exit('missing source files: ' + ' '.join(lost[:5]))
    env = {**os.environ, 'FTLC_NOCACHE': '1'}

    # 144 files are compiled on their own first, because their options differ (see README.md).
    t1 = time.time(); objs = []; todo = []
    for g in m['object_groups']:
        for f in g['files']:
            x = f'{W}/objects-{tag}/' + f.replace('@qtbase/src/', '').replace('/', '_') + '.o'; objs.append(x)
            if not os.path.exists(x): todo.append((compile_object, [ftlc, *map(p, g['options']), '-c', p(f)], x, {**env, 'FTLC_JOBS': '1'}))
    os.makedirs(f'{W}/objects-{tag}', exist_ok=True); parallel(todo, min(12, o.prepare_jobs))
    say(f'{len(objs)} object files ready ({len(todo)} compiled in {time.time() - t1:.0f} s)')
    if o.prepare_only: return

    out = f'{W}/widgets-{name}'; log = out + '.log'
    cmd = [*o.wrap.split(), ftlc, '--time', *map(p, m['options']), '-idirafter', KIT + '/shim/third-party', *src, *objs, '-o', out]
    write(out + '.cmd.json', json.dumps(cmd, indent=0))
    say(f'one command: {len(src)} C++ files + {len(objs)} objects')
    t1 = time.time()
    with open(log, 'wb') as l:
        q = subprocess.Popen(cmd, cwd=W + '/build', stdout=l, stderr=l, env={**env, 'FTLC_JOBS': str(o.jobs)})
        _, status, use = os.wait4(q.pid, 0); q.returncode = -(status & 127) or status >> 8
    wall = time.time() - t1
    with open(log, errors='replace') as l: text = l.read()
    errors = len(re.findall(r'\berror: ', text))
    for x in re.findall(r'^  (?:lex \+|parse \+|lower|optimize|write|total).*? us.*$', text, re.M):
        k = re.match(r'  (.*?)\s+([\d.]+) us', x); say(f'  {k[1]:20} {float(k[2]) / 1e6:7.1f} s')
    if q.returncode == -9 or q.returncode == 137 or 'Terminated' in text[-200:]: say('killed: out of memory?')
    say(f'exit code {q.returncode}, {errors} errors, wall {wall:.1f} s, CPU {use.ru_utime:.1f} user + {use.ru_stime:.1f} system s, {use.ru_minflt / 1e6:.2f} million page faults, peak memory {use.ru_maxrss / 1048576:.2f} GiB\nfull output: {log}')
    if q.returncode:
        for x in [x for x in text.splitlines() if 'error: ' in x][:3]: say('  ' + x.replace(W + '/', '')[:200])
        sys.exit(1)
    say(f'program: {out}, {os.path.getsize(out)} bytes')
    r = subprocess.run([out], env={**os.environ, 'QT_QPA_PLATFORM': 'offscreen'}, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=60)
    good = r.returncode == 0 and r.stdout == 'label 1\ncolor #223344\n'
    say(f'it prints: {r.stdout!r}, exit code {r.returncode}: {"as expected" if good else "NOT as expected"}')
    if not good: say(r.stderr[-2000:])
    sys.exit(not good)


def compile_object(cmd, out, env):
    run([*cmd, '-o', out + '.tmp.o'], env=env); os.rename(out + '.tmp.o', out)


main()
