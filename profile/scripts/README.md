The compilers are called `fixed` (the "baseline" of `../README.md`), `levers` ("changed") and `coaw` (baseline + one-pass `co_await` repair). `ftlc.m28r` is the changed compiler with a timer around each function body (`FTLC_REACH=2a`). The folder `out/` (samples) and the compilers are not published.

Run order: `build.sh` (compilers with symbols and frame pointers) -> `phases.sh`, `phases2.sh` -> `record.sh` -> `agg.py` -> `flat.py`, `groups.py`, `lexkernel.py`, `threads.py`.
Place and owner: `apply_tags.py` on a copy of the source -> `record_tag.sh` -> `where.py`. Counts: `apply_counts.py` on a copy -> `counts.sh`. Body clock: `bodies.sh`. Whole-app bodies: `owners_app.py`.
`env.sh` holds the paths. All outputs are in `../raw/`; `../repro/` needs no Qt.
Whole application: `apply_tags.py <copy> glaze` (owner 1 becomes glaze instead of system headers) -> `build.sh` -> `record_app.sh <fixed|levers|coaw>` (needs 20 GB available, caps at 19,500 MB) -> `OWN1=glaze where.py`, `flat.py`, `groups.py`. `coaw` is the baseline plus `../repro/coawait.diff`.
In `raw/app-where-*.txt` "other" is the application, its other libraries and system headers.
