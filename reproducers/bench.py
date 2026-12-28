#!/usr/bin/env python3
"""bench.py <label> <compiler|g++|g++N> <dir or file> [options...]: one capped, timed build, one JSON line in raw/results.jsonl.

A directory is compiled as one program from all its .cpp (or .c) files: ftlc in one command, g++ one file at a time (g++N: N at a
time) and then linked. The program is run and its output recorded. Environment: CAP (memory cap, default 4G), TMO
(seconds, default 120), OUT (result file), WRAP (a command prefix, for example a lock)."""
import glob, hashlib, json, os, re, shlex, subprocess, sys, tempfile, time
label, cc, src, opts = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4:]
files = sorted(glob.glob(src + "/*.cpp") + glob.glob(src + "/*.c")) if os.path.isdir(src) else [src]
here = os.path.dirname(os.path.abspath(__file__))
tmp = tempfile.mkdtemp(prefix="bench-", dir=os.environ.get("TMPDIR"))
exe, tf = tmp + "/prog", tmp + "/time"
cap, tmo = os.environ.get("CAP", "4G"), os.environ.get("TMO", "120")
if cc.startswith("g++"):
    j = cc[3:] or "1"
    gx = "gcc" if files[0].endswith(".c") else "g++"
    objs = " ".join(f"{tmp}/{i}.o" for i in range(len(files)))
    q = " ".join(shlex.quote(o) for o in opts if not (gx == "gcc" and o.startswith("-std")))
    if len(files) == 1: cmd = ["g++", *opts, files[0], "-o", exe]
    else:
        lst = tmp + "/list"
        open(lst, "w").write("".join(f"{f}\n{tmp}/{i}.o\n" for i, f in enumerate(files)))
        cmd = ["sh", "-c", f"xargs -P {j} -n 2 sh -c 'exec {gx} {q} -c \"$0\" -o \"$1\"' < {lst} && g++ {objs} -o {exe}"]
else: cmd = [cc, *([o for o in opts if not (files[0].endswith('.c') and o.startswith('-std'))]), *files, "-o", exe]
full = shlex.split(os.environ.get("WRAP", "")) + ["systemd-run", "--user", "--scope", "-q", "-p", f"MemoryMax={cap}",
    "-p", "MemorySwapMax=0", "timeout", tmo, "/usr/bin/time", "-o", tf, "-f", "%e %U %S %M", *cmd]
r = subprocess.run(full, capture_output=True, text=True, env=dict(os.environ, FTLC_NOCACHE="1"))
e, u, s, m = (open(tf).read().strip().split("\n")[-1].split() if os.path.exists(tf) else ["nan"] * 4)
res = dict(label=label, cc=os.path.basename(cc), opts=opts, env={k: v for k, v in os.environ.items() if k.startswith("FTLC_")},
           files=len(files), rc=r.returncode, wall=float(e), cpu=round(float(u) + float(s), 2), mb=round(float(m) / 1024))
if r.returncode == 0:
    res["size"] = os.path.getsize(exe)
    run = subprocess.run([exe], capture_output=True, text=True, timeout=60)
    res["out"] = run.stdout.strip()[:40] + f"/{run.returncode}"
    res["exe"] = hashlib.sha256(open(exe, "rb").read()).hexdigest()[:12]
else: res["err"] = (r.stderr or r.stdout)[-300:]
mem = re.findall(r"MEM (\w+) (\d+) MB", r.stderr)
if mem: res["mem"] = {k: int(v) for k, v in mem}
line = json.dumps(res); print(line)
open(os.environ.get("OUT", here + "/raw/results.jsonl"), "a").write(line + "\n")
for f in glob.glob(tmp + "/*"): os.unlink(f)
os.rmdir(tmp)
