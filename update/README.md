# Repeating this report on a new ftlc release

The main report is pinned to ftlc 0.4.28. This folder is what we run when a new release is out, so that the report
can be updated quickly and so that anyone else can see what a release changed for this workload.

**Done for 0.5.0 on 2026-12-28: [`0.5.0/`](0.5.0/README.md).** What we learned doing it:

- Step 1 took 2 minutes and was right about everything except one issue: it compares the first line of each command's
  output, and #388 has two examples of which 0.5.0 repairs only the second.
- Step 2 could not use the one-patch-per-issue route for most fixes: 10 of the 21 one-issue patches no longer applied. A three-way
  merge of the whole baseline tree (old clean source, old baseline, new clean source) left 11 conflicts to settle by
  hand; the same for the speed and memory changes left 27.
- A new release can need a new fix (#885), and can change where the time goes (#890), so step 3 has to profile again
  before it trusts the old ranking.

**Done for 0.5.4 and 0.5.5 on 2026-12-29: [`0.5.5/`](0.5.5/README.md).** What we learned there:

- Step 1 marked 19 issue examples as changed on 0.5.5. Running each with variations found two only partly fixed (#116, #216) and one
  not fixed at all: the example of #203 used to stop at the error of #202, so "no error" looked like a repair.
- An example that passes does not mean the fix can go. We dropped our part for #169 because its example passes; the application
  still compiled, and 48 of its 189 test programs failed. Qt also still needs our parts for #116 and #119, whose examples pass.
- 0.5.5 rewrote the code most of our patches touch: the three-way merge left 21 conflicts in the baseline and 12 in the speed and
  memory changes. After the merge each baseline part was tested for whether the release still needs it; twelve do not.
- The release added four bugs of its own, one of them a loop that costs the Widgets program 30 s. Step 3 found it only because it
  profiles before it compares.
- A patch can pass every check here and still reject valid programs. Our fix for #119 did, in every release we published for.
  Programs that build are a weak test for a change to name lookup across files: run
  [`0.5.5/fix119/scripts/fuzz_overload_files.py`](0.5.5/fix119/README.md) with the released compiler as the reference, and
  count the programs that the release builds and the patched compiler does not.

## Step 1: what changed (about 2 minutes, no Qt build folders needed)

```sh
update/recheck.py --old-bin <0.4.28 folder with ftlc> --old-src <0.4.28 source> \
                  --new-bin <new folder with ftlc>   --new-src <new source> --out out \
                  --qtbase <qtbase at v6.12.1> --work w
```

It writes `out/RECHECK.md` with five parts:

1. **Issues:** every command of every text in [`../issues/`](../issues/), as written, with both compilers: what it
   printed, time and peak memory. Rows whose result changed, or whose time or memory changed by more than 30%, are marked.
2. **Blockers:** the reproducers in [`../blockers/repros/`](../blockers/repros/) with both compilers.
3. **Patches:** which of our patches still apply to the new source (dry runs only).
4. **Earlier cost issues:** the commands of #493 (operator lookup) and #675 (rebuild with `--cache`), from
   [`earlier/`](earlier/), with both compilers. #391 and #393 are covered in part 1 by the comments on them.
5. **Widgets:** the Widgets program of [`../kit/`](../kit/) with the new released compiler: error count by kind of
   message, or time and peak memory if it builds. This part needs about 8 GB and is capped at 12 GB.

[`ref-0.4.28/RECHECK.md`](ref-0.4.28/RECHECK.md) is the output with 0.4.28 on both sides: nothing is marked, every
patch applies, and the Widgets program stops with 283 errors of four kinds.

## Step 2: a new baseline

- **If the Widgets program builds and prints its two lines with the released compiler,** the six fixes are no longer
  needed and the released compiler is the baseline for it.
- **Otherwise** leave out the patches of fixed issues (parts 1, 2 and 4 show which) and carry the others over:
  [`../blockers/patches/`](../blockers/patches/) has one patch per issue for this. `../kit/build_compilers.sh` builds a
  compiler from a source folder and a list of patches.
- The speed and memory changes ([`../patches/series/`](../patches/series/) 04 to 15, and
  [`../final/patches/`](../final/patches/)) are only worth carrying over where part 1 shows the cost is still there.

## Step 3: measure again

Times are only comparable between runs made close together (see the main report), so the 0.4.28 rows are run again
on the same day as the new ones.

| What | How | Needs |
|---|---|---|
| Widgets program: released, baseline, everything on | `../kit/build_widgets.py`, two runs each | this repository, 8 GB |
| Cost without Qt | `../reproducers/run_all.sh 1` to `4` with `STOCK=<new ftlc>` | this repository |
| Whole application: the rows of the result table | `../final/scripts/run.sh app` | our local build folders, 20 GB |
| Checks: 19 QtCore tests, 189 application tests, start without network, picture of the first window | `../final/scripts/verify.sh` | our local build folders |

## Step 4: update the report

A dated section in the main `README.md` with the old and new result tables side by side, the issues that the release
closed, and what is still open. The 0.4.28 text stays as it is.
