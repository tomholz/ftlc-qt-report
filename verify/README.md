# How programs were run and compared, and the layout our scripts expect

**Never run the application (acquisition-qt) with network access.** It reports errors to its project's real error-reporting service, so a program built by an experimental compiler would send false reports there. Use `iso.sh` or `shot.sh` for the application and its tests. You need no account for the game service: without network the application stops at its login window with "Host ... not found", and that is as far as we checked it by hand.

## Running without network
| File | What it does |
|---|---|
| `iso.sh <program> <home> <seconds> [args]` | Runs a program in its own network namespace (`unshare -rn`) that has only loopback, with a cleared environment, an empty home folder and Qt's offscreen display, and stops it after the given time. Exit code 124 means that it was still running then. |
| `tests.py <test runner> <outdir>` | Runs the application's 189 test commands from `tests.txt` through `iso.sh`, ten at a time. Prints how many programs and checks passed and names those that failed. |
| `tests.txt` | One line per test program: a name for its output folder, then the arguments for the test runner. |
| `shot.sh <program> <dir> <seconds>` | Starts the application on a hidden KWin desktop with its own D-Bus session, also without network, and saves a picture of its first window. Needs `kwin_wayland` and `spectacle`. |

**What the isolation does and does not stop.** Inside the namespace there is no route out, so no connection can be made and no report can be sent. Name lookups are a small gap: a program that asks the host's resolver through its Unix socket (`systemd-resolved` on our machine) can still get an address, although it cannot connect to it. The ftlc-built application does not do that; it reported "Host ... not found". `/sys/class/net` still lists the host's interfaces, which is only the view of the host's `/sys`; `ip link` shows loopback alone.

These four need nothing from our build folders, only a Linux with user namespaces. Font paths in them are those of Fedora.

## The 19 QtCore tests
`core19.sh <outdir>` builds each program of `qtcore-tests/` together with QtCore's sources in one ftlc command, runs it, and compares its output with that of the same program built by GCC. It prints `SAME` or `DIFF` per test. The compiler is taken from `FTLC`.

- `onecmd.py` makes the ftlc command: it takes the options and sources of the wanted Qt libraries from Qt's CMake build and merges them. `onecmd-sets.sh` lists the libraries.
- `core19.sh` and `onecmd.py` do not run from this repository alone. They need our Qt build folder and the GCC-built reference programs (layout below).

## `measuring/`: the scripts behind the measured builds
| File | What it does |
|---|---|
| `apprun.py <compiler> <cmd.json> <out>` | Runs one large build from a stored command under a memory cap without swap (`systemd-run`), pinned to CPUs (`PIN`), with `--time`, `FTLC_MEMLOG=1` and no ftlc cache; optionally counts instructions (`STAT=1`). |
| `app.sh`, `appsum.py` | The same for the whole application, and one line per result. |
| `levers.sh` | The switch sets `OPS`, `NOLAZY` and `ALL` that the chapters name. |
| `slot` | Lets at most two large builds run at once. |

## Layout that the local scripts expect
Scripts marked "Local script" at the top need our build folders. They are published to show exactly what was run. They read the root of our working folder from `QT_ROOT`; in the documents and logs that folder is written `<qt>`.

| Below `QT_ROOT` | Contents |
|---|---|
| `ftlc-0.4.28/ftlc` | the released compiler |
| `scratch/src28-clean/` | its clean source |
| `scratch/ftlcfix28/` | that source with our correctness fixes, and the compiler built from it ("fixed") |
| `scratch/bc/re28/tree/` | "fixed" plus our speed changes, and the compiler ("levers") |
| `scratch/bc/`, `scratch/bc/integrate/` | the files of `measuring/` |
| `scratch/cache/w6.json`, `scratch/app-cmd.json` | the full commands for the Widgets program and for the application. Not published as files; a raw log such as `final/raw/app/base.1.txt` shows the full application command |
| `scratch/run2/`, `ftlc-shim/wayland/`, `ftlc-shim/tests/`, `ftlc-shim/tools/` | the files of this folder |
| `scratch/coreref/` | the QtCore tests built with GCC |
| `qtbase/`, `build-ftlc24/`, `app/`, `app-libs/`, `na/`, `openssl-src/` | Qt, the application, its libraries and their build folders |

The chapter folders had other names while they were written: `memory` was `mem`, `profile` was `prof`, `reproducers` was `repros`.
