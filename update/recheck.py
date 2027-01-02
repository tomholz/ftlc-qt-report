#!/usr/bin/env python3
# recheck.py: what a new ftlc release changes for this report. Writes OUT/RECHECK.md and the raw output beside it.
#
#   recheck.py --old-bin DIR --old-src DIR --new-bin DIR --new-src DIR --out OUT [--qtbase DIR --work DIR]
#
# BIN  folder that holds the released `ftlc` binary;  SRC  folder that holds its `src` folder.
# 1. issues     every command of every text in ../issues, run as written with both compilers: result, time, peak memory
# 2. blockers   the numbered reproducers in ../blockers/repros with both compilers
# 3. patches    which of our patches for the latest release we measured (LATEST below) still apply to the new source
#               (dry run; nothing is built)
# 4. earlier    the commands of two earlier cost issues (#493 operator lookup, #675 rebuild with --cache), from update/earlier
# 5. widgets    with --qtbase and --work: the Widgets program of ../kit with the new released compiler (about 8 GB)
# Steps 1 and 2 run small programs only (up to 1 GB). Nothing here needs our local build folders.
import argparse, glob, os, re, shutil, subprocess, sys, tempfile

LATEST = "0.6.3"  # the release our current patches are for: kit/patches/*-LATEST.patch, update/LATEST/patches
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
ap = argparse.ArgumentParser()
for a in ("old-bin", "old-src", "new-bin", "new-src", "out"):
    ap.add_argument("--" + a, required=True)
ap.add_argument("--qtbase")
ap.add_argument("--work")
ap.add_argument("--steps", default="issues,blockers,patches,earlier,widgets")
A = ap.parse_args()
OUT = os.path.abspath(A.out)
os.makedirs(OUT + "/tmp", exist_ok=True)
BIN = {"old": os.path.abspath(A.old_bin), "new": os.path.abspath(A.new_bin)}
SRC = {"old": os.path.abspath(A.old_src), "new": os.path.abspath(A.new_src)}
md = []


def version(which):
    return subprocess.run([BIN[which] + "/ftlc", "--version"], capture_output=True, text=True).stdout.strip()


def changed(a, b):  # the two results of one command
    if a is None or b is None or a["out"] != b["out"] or a["rc"] != b["rc"]:
        return True
    dt, dm = abs(a["s"] - b["s"]), abs(a["mb"] - b["mb"])
    return (dt > 0.05 and dt > 0.3 * max(a["s"], b["s"])) or (dm > 20 and dm > 0.3 * max(a["mb"], b["mb"]))


def cell(r):
    if r is None:
        return "not run"
    return f"{r['out'] or 'ok'}; {r['s']:.2f} s, {r['mb']} MB"


# ---- 1. issues: ../issues/scripts/verify.py does the running; here its output is read
def issues():
    res, patch = {}, {}
    for which in ("old", "new"):
        env = {**os.environ, "FTLC": BIN[which], "FTLC_SRC": SRC[which], "TMPDIR": OUT + "/tmp"}
        p = subprocess.run([sys.executable, REPO + "/issues/scripts/verify.py"], env=env, capture_output=True, text=True, timeout=3600)
        open(f"{OUT}/issues-{which}.txt", "w").write(p.stdout + p.stderr)
        draft = cur = None
        seen = {}
        for line in p.stdout.split("\n"):
            if line.startswith("===== "):
                draft, cur = line[6:], None
            elif m := re.match(r"\$ (.*) -> (\d+) \[([\d.]+) s, (\d+) KB\]$", line):
                k = seen[draft, m[1]] = seen.get((draft, m[1]), 0) + 1  # a text may run the same command twice
                cur = res.setdefault((draft, m[1], k), {})[which] = {"rc": int(m[2]), "s": float(m[3]), "mb": int(m[4]) // 1024, "out": ""}
            elif m := re.match(r"patch (\d+)", line):
                patch.setdefault(draft, {})[which] = "applies" if m[1] == "0" else "DOES NOT APPLY"
            elif line.startswith(("$ ", "quoted:")):
                cur = None if line.startswith("$ ") else cur
            elif cur is not None and line.strip() and not cur["out"]:  # first line the command printed
                cur["out"] = re.sub(r"\x1b\[[0-9;]*m", "", line.strip())[:70].replace("|", "\\|")
        if p.returncode:
            md.append(f"**verify.py stopped with the {which} compiler (exit {p.returncode}); see `issues-{which}.txt`.**\n")
    md.append("## 1. Issues\n\nFirst line printed, time and peak memory of each compiler command, as written in the issue text. "
              "A row is marked when the result differs, or time or memory differ by more than 30%.\n")
    md.append("| Text | Issue | Command | Old | New | |\n|---|---|---|---|---|---|")
    for (draft, cmd, _), r in res.items():
        head = open(glob.glob(f"{REPO}/issues/{draft}")[0]).read(600)
        m = re.search(r"posted as (#\d+)|comment on (#\d+)", head)
        o, n = r.get("old"), r.get("new")
        md.append(f"| {draft[:2]} | {(m[1] or 'on ' + m[2]) if m else ''} | `{cmd[:60]}` | {cell(o)} | {cell(n)} | {'**CHANGED**' if changed(o, n) else ''} |")
    md.append("\nReference patches against the new source: " + ", ".join(f"{d[:2]} {v.get('new', '?')}" for d, v in patch.items()) + "\n")


# ---- 2. blockers
def blockers():
    R = REPO + "/blockers/repros"
    md.append("## 2. Reproducers for what Qt needs (`blockers/repros`)\n\n| Reproducer | Old | New | |\n|---|---|---|---|")
    for name in sorted(os.listdir(R)):
        if name == "README.md":
            continue
        row = {}
        for which in ("old", "new"):
            d = tempfile.mkdtemp(dir=OUT + "/tmp")
            if os.path.isdir(f"{R}/{name}"):
                files = sorted(f for f in os.listdir(f"{R}/{name}") if f.endswith((".c", ".cpp", ".h", ".hpp")))
                for f in files:
                    shutil.copy(f"{R}/{name}/{f}", d)
            else:
                files = [name]
                shutil.copy(f"{R}/{name}", d)
            srcs = [f for f in files if f.endswith((".c", ".cpp"))]
            std = "" if all(f.endswith(".c") for f in srcs) else "-std=c++23"
            if name[:2] in ("51", "53"):  # these fail only when linked from objects
                cmd = f"ftlc -w -DFOO -c a.cpp && ftlc -w -c b.cpp && ftlc -w -c c.c && ftlc a.o b.o c.o -o a && ./a"
            elif name[:2] == "29":  # no complete program
                cmd = f"ftlc -w {std} -c {' '.join(srcs)}"
            else:
                cmd = f"ftlc -w {std} {' '.join(srcs)} -o a && ./a"
            env = {**os.environ, "PATH": BIN[which] + ":" + os.environ["PATH"], "FTLC_NOCACHE": "1"}
            try:
                p = subprocess.run(["bash", "-c", cmd], cwd=d, env=env, capture_output=True, text=True, errors="replace", timeout=120)
                e = [re.sub(r"\x1b\[[0-9;]*m", "", x) for x in p.stderr.split("\n") if "error" in x]
                row[which] = f"exit {p.returncode}" + (": " + re.sub(r"^.*?error: ", "", e[0])[:70].replace("|", "\\|") if e else "")
            except subprocess.TimeoutExpired:
                row[which] = "timeout"
        md.append(f"| `{name}` | {row['old']} | {row['new']} | {'**CHANGED**' if row['old'] != row['new'] else ''} |")
    md.append("")


# ---- 3. patches
def patches():
    def tree():
        d = tempfile.mkdtemp(dir=OUT + "/tmp")
        shutil.copytree(SRC["new"] + "/src", d + "/src")
        return d

    def apply(d, f, level, keep):
        a = ["patch", f"-p{level}", "-F0", "--no-backup-if-mismatch", "-d", d, "-i", f] + ([] if keep else ["--dry-run"])
        p = subprocess.run(a, capture_output=True, text=True)
        bad = len(re.findall(r"FAILED|can't find file", p.stdout + p.stderr))
        return "applies" if p.returncode == 0 else f"**fails** ({bad} hunks or files)"

    md.append("## 3. Our patches against the new source\n\nDry runs with `patch -F0`. A patch for a fixed issue is expected to fail, "
              "or to apply although it is no longer needed: compare with sections 1 and 2.\n")
    md.append(f"**One by one on the clean new source** (the one-part patches in `update/{LATEST}/patches`, then the whole patches):\n\n| Patch | |\n|---|---|")
    d = tree()
    kit = REPO + "/kit/patches/"
    parts = [f for f in sorted(glob.glob(f"{REPO}/update/{LATEST}/patches/*.patch")) if "first-version" not in f]
    for f in parts + [kit + f"widgets-fixes-{LATEST}.patch", kit + f"baseline-{LATEST}.patch"]:
        md.append(f"| `{os.path.relpath(f, REPO)}` | {apply(d, f, 1, False)} |")
    md.append("\n**In order, each on top of the one before** (a failed patch is left out and the next one is still tried):\n\n| Patch | |\n|---|---|")
    d = tree()
    for f in (kit + f"baseline-{LATEST}.patch", kit + f"everything-on-baseline-{LATEST}.patch"):
        r = apply(d, f, 1, False)
        if r == "applies":
            apply(d, f, 1, True)
        md.append(f"| `{os.path.relpath(f, REPO)}` | {r} |")
    md.append("")


# ---- 5. widgets
def widgets():
    md.append("## 5. The Widgets program with the new released compiler (`kit/`)\n")
    if not (A.qtbase and A.work):
        md.append("Not run: give `--qtbase` and `--work`.\n")
        return
    p = subprocess.run([REPO + "/kit/build_widgets.py", "--ftlc", BIN["new"] + "/ftlc", "--qtbase", A.qtbase, "--work", A.work, "--name", "new-release",
                        "--wrap", "systemd-run --user --scope -q -p MemoryMax=12G -p MemorySwapMax=0 taskset -c 0-7"], capture_output=True, text=True)
    open(OUT + "/widgets-new.txt", "w").write(p.stdout + p.stderr)
    md.append("```\n" + "\n".join(x for x in p.stdout.split("\n") if re.match(r"exit code|label|color", x)) + "\n```\n")
    log = A.work + "/widgets-new-release.log"
    if os.path.exists(log):
        kinds = {}
        for line in open(log, errors="replace"):
            if m := re.search(r"error: (.*)", re.sub(r"\x1b\[[0-9;]*m", "", line)):
                k = re.sub(r"'[^']*'", "'…'", m[1])[:90]
                kinds[k] = kinds.get(k, 0) + 1
        if kinds:
            md.append("| Errors | Message (names left out) |\n|---|---|")
            md.extend(f"| {n} | {k.replace('|', chr(92) + '|')} |" for k, n in sorted(kinds.items(), key=lambda x: -x[1]))
        md.append("\nWith 0.6.3, 0.6.1, 0.5.11, 0.5.10 and 0.5.9 this was: exit code 1, 3 errors (`update/0.6.3/`, `update/0.6.1/`, `update/0.5.10/`, `update/0.5.9/`); with 0.5.7: 3 (other ones); with 0.5.6: 402; with 0.5.5: 459; with 0.4.28: 283 errors.\n")


# ---- 4. earlier cost issues: each folder of update/earlier has the issue's generator and its commands, one per line
def earlier():
    md.append("## 4. Earlier cost issues\n\n| Issue | Command | Old | New | |\n|---|---|---|---|---|")
    for name in sorted(os.listdir(HERE + "/earlier")):
        rows = {}
        for which in ("old", "new"):
            d = tempfile.mkdtemp(dir=OUT + "/tmp")
            shutil.copy(f"{HERE}/earlier/{name}/gen.py", d)
            env = {**os.environ, "PATH": BIN[which] + ":" + os.environ["PATH"], "FTLC_CACHE_DIR": d + "/cache"}
            for line in open(f"{HERE}/earlier/{name}/cmds.txt").read().strip().split("\n"):
                p = subprocess.run(["/usr/bin/time", "-f", "[%e s, %M KB]", "bash", "-c", line], cwd=d, env=env, capture_output=True, text=True, errors="replace", timeout=600)
                if "ftlc" not in line:
                    continue
                e = [x for x in (p.stdout + p.stderr).strip().split("\n") if x.strip() and not x.startswith("Command exited")]
                m = re.match(r"\[([\d.]+) s, (\d+) KB\]", e[-1])
                out = re.sub(r"\x1b\[[0-9;]*m", "", e[0].strip())[:70].replace("|", "\\|") if len(e) > 1 else ""
                rows.setdefault(line, {})[which] = {"rc": p.returncode, "s": float(m[1]), "mb": int(m[2]) // 1024, "out": out}
        for line, r in rows.items():
            md.append(f"| #{name.split('-')[0]} | `{' '.join(line.split())[:75]}` | {cell(r['old'])} | {cell(r['new'])} | {'**CHANGED**' if changed(r['old'], r['new']) else ''} |")
    md.append("")


md.append(f"# Re-check on a new release\n\nOld: `{version('old')}`. New: `{version('new')}`.\n")
for step in A.steps.split(","):
    {"issues": issues, "blockers": blockers, "patches": patches, "widgets": widgets, "earlier": earlier}[step]()
    open(OUT + "/RECHECK.md", "w").write("\n".join(md) + "\n")
print(OUT + "/RECHECK.md")
