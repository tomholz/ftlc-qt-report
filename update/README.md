# Repeating this report on a new ftlc release

The [original report](../history/0.4.28.md) is pinned to ftlc 0.4.28; the [front page](../README.md) describes the latest release we measured. This folder is what we run when a new release is out, so that the report
can be updated quickly and so that anyone else can see what a release changed for this workload.

**Only the latest release is maintained (since 2026-12-29).** ftlc releases come several a day and none is long-term. Our
patches are carried forward to the newest release we measured, now 0.6.3, and not ported back. The kit and step 1 below work
with that release's patches. The kit patches for 0.4.28 to 0.5.4 are in the tag
[`with-older-releases`](https://github.com/tomholz/ftlc-qt-report/tree/with-older-releases/kit/patches), those for 0.5.5 in the tag
[`with-0.5.5`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.5.5/kit/patches), those for 0.5.6 in
[`with-0.5.6`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.5.6/kit/patches), those for 0.5.7 in
[`with-0.5.7`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.5.7/kit/patches), those for 0.5.9 in
[`with-0.5.9`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.5.9/kit/patches), those for 0.5.10 in
[`with-0.5.10`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.5.10/kit/patches), those for 0.6.1 in
[`with-0.6.1`](https://github.com/tomholz/ftlc-qt-report/tree/with-0.6.1/kit/patches); the pages about those releases stay here as a record.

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

**Done for 0.5.6 on 2026-12-30: [`0.5.6/`](0.5.6/README.md).** What we learned there:

- A small release is a small port: 0.5.6 changes about 3,700 lines, the three-way merge left two conflicts in each tree, and one of them was the
  release adopting our change for #1040. Steps 1 and 2 took minutes.
- The Widgets program is not enough to find what a release breaks. It built at once with the merged patches; the application's
  test programs did not, because Qt's test library uses a form that 0.5.6 newly rejects (#1660). Build the tests before measuring.
- Step 1's section 4 earns its place: the commands of #675 took 2.5 times as long on 0.5.6, which led to a new quadratic loop
  (#1661) that neither Qt build shows.

**Done for 0.5.7 on 2026-12-30: [`0.5.7/`](0.5.7/README.md).** What we learned there:

- A release can make most of our fixes unnecessary for the Widgets program and still stop it somewhere new. 0.5.7 reworked how
  files are kept apart: the Widgets program went from 402 errors to 3, and the three were new. The fixes of the release before
  did not help with them; each had to be reduced from Qt's sources.
- Reduce the command first, then think. For each of the three errors a reducer over the command's inputs ([`0.5.7/scripts/reduce.py`](0.5.7/scripts/reduce.py))
  found the two source files that are enough, in minutes. The small examples were then written from the cause, which a print in the
  compiler showed. Our own two losses were small generated programs, and for those a line reducer that keeps "our baseline fails and
  the release builds" was enough.
- Small examples of a fault must be run with the switches on too. The four examples of the 0.5.5 regressions had only been run with
  the everything compiler's switches off; with them on, one fails (0.5.6 too). Step 3's checks now run them both ways.
- When the release adopts a change of ours, take the release's code, and then test that our switch for it is really gone: two switches
  of the everything patch (`FTLC_X_ARMS`, `FTLC_LATE_WIDE`) no longer exist because 0.5.7 does what they did.
- The generators are worth running on the released compiler alone. `fuzz_static.py` went from 99 programs with wrong output on 0.5.6
  to 3 on 0.5.7, and showed a new error message in 117 programs that no Qt build meets (#1673).

**Done for 0.5.8 and 0.5.9 on 2026-12-30: [`0.5.9/`](0.5.9/README.md).** What we learned there:

- A merge without conflicts is not a finished port. The baseline merged cleanly and then stopped on the Widgets program, because the release
  itself has a new fault (#1999) that the re-check had not shown: the released compiler stops at other errors before it.
- Read the merged function, not only the conflict. In the one conflict, a line of ours stood behind a branch of the release that
  always takes the case first, so it never ran. The same was true in the 0.5.7 patch we had published. Every check passed, because the line only saves time.
- When a build gets slower, ask which files a new rule applies to before looking for a repair in the compiler. Printing the headers that
  0.5.8's new rule picks out led to one word in one Qt header.
- Write small programs for a shortcut before keeping it. Ignoring the new rule gave the time back and passed the Widgets program, and gave wrong
  results in three of seven small programs.

**Done for 0.5.10 on 2026-12-31: [`0.5.10/`](0.5.10/README.md).** What we learned there:

- Measure a small difference in both orders. Everything on looked 5 to 8 s slower than on 0.5.9 while it always ran right after the 0.5.9 build,
  at the same number of instructions; in the other order the two overlap.
- A release can change thousands of lines without touching what these builds depend on. A diff of the front end's folder showed that in a minute.

**Done for 0.6.1 on 2027-01-01: [`0.6.1/`](0.6.1/README.md).** What we learned there:

- Strip what the normal compiler never sees before judging a diff. 131,000 new lines and 23 conflicts in the baseline came down to about 250 lines in the front end and no conflict once the `#if FTLC_CUDA` parts
  were taken out. [`0.6.1/scripts/graft.py`](0.6.1/scripts/graft.py) then carries the merged text back into the full source, and stripping the result must give the merge again, which proves the port.
- Run the previous release on the same day, always. Everything was 25 to 45% faster than the day before, and so was 0.5.11: the machine had been restarted. The page faults showed it.
- Two rounds in opposite orders in one session replace the extra runs in the other order.
- If a release has a second build of the compiler, run the examples on it too. `ftlc-cuda` accepts four examples that the normal compiler rejects.

**Done for 0.6.3 on 2027-01-02: [`0.6.3/`](0.6.3/README.md).** What we learned there:

- A release that leaves the compiler's own code alone is done in about two hours, nearly all of it machine time: the merge had no conflict and the old patches applied as they were.
- The times moved again without the compiler: a day and a half after the restart the same 0.6.1 builds were 10 to 20% slower than a few hours after it. User CPU time and instruction counts stayed.
- A change in the runtime can change what the compiler does under a memory limit: one generated program that ended with `std::bad_alloc` on 0.6.1 and 0.6.2 gets a false error on 0.6.3.

## Step 1: what changed (about 2 minutes, no Qt build folders needed)

```sh
update/recheck.py --old-bin <0.6.3 folder with ftlc> --old-src <0.6.3 source> \
                  --new-bin <new folder with ftlc>   --new-src <new source> --out out \
                  --qtbase <qtbase at v6.12.1> --work w
```

It writes `out/RECHECK.md` with five parts:

1. **Issues:** every command of every text in [`../issues/`](../issues/), as written, with both compilers: what it
   printed, time and peak memory. Rows whose result changed, or whose time or memory changed by more than 30%, are marked.
2. **Blockers:** the reproducers in [`../blockers/repros/`](../blockers/repros/) with both compilers.
3. **Patches:** which of our patches for 0.6.3 still apply to the new source (dry runs only): the one-part patches of
   [`0.6.3/patches/`](0.6.3/patches/) one by one, then the kit's patches.
4. **Earlier cost issues:** the commands of #493 (operator lookup) and #675 (rebuild with `--cache`), from
   [`earlier/`](earlier/), with both compilers. #391 and #393 are covered in part 1 by the comments on them.
5. **Widgets:** the Widgets program of [`../kit/`](../kit/) with the new released compiler: error count by kind of
   message, or time and peak memory if it builds. This part needs about 8 GB and is capped at 12 GB.

[`ref-0.4.28/RECHECK.md`](ref-0.4.28/RECHECK.md) is the output of the first version of this script with 0.4.28 on both sides:
nothing is marked, every patch of that time applies, and the Widgets program stops with 283 errors of four kinds. The outputs for
0.5.4 and 0.5.5 are in [`0.5.5/`](0.5.5/), the one for 0.5.6 in [`0.5.6/`](0.5.6/), those for 0.5.7 and 0.5.8 in [`0.5.7/`](0.5.7/), the one for 0.5.9 in [`0.5.9/`](0.5.9/), the one for 0.5.10 in [`0.5.10/`](0.5.10/), the one for 0.6.1 in [`0.6.1/`](0.6.1/), the one for 0.6.3 in [`0.6.3/`](0.6.3/).

## Step 2: a new baseline

- **If the Widgets program builds and prints its two lines with the released compiler,** the Widgets fixes are no longer
  needed and the released compiler is the baseline for it.
- **Otherwise** leave out the patches of fixed issues (parts 1, 2 and 4 show which) and carry the others over:
  [`0.6.3/patches/`](0.6.3/patches/) has the four newest fixes one by one; the baseline exists as one patch only, so a
  three-way merge of the whole tree is the practical route (see the lessons above; [`0.6.3/scripts/merge3.sh`](0.6.3/scripts/merge3.sh)
  does it per file, and [`0.6.3/scripts/merge_speed.sh`](0.6.3/scripts/merge_speed.sh) does the speed changes).
  `../kit/build_compilers.sh` builds the compilers from a source folder; it accepts one release, so change `pv` there and add the
  new patch files.
- The speed and memory changes (`../kit/patches/everything-on-baseline-0.6.3.patch`; one change per file, against 0.4.28,
  in [`../patches/series/`](../patches/series/) 04 to 15) are only worth carrying over where part 1 shows the cost is still there.

## Step 3: measure again

Times are only comparable between runs made close together (see the main report), so the previous release's rows are run again
on the same day as the new ones.

| What | How | Needs |
|---|---|---|
| Widgets program: released, baseline, everything on | `../kit/build_widgets.py`, two runs each | this repository, 8 GB |
| Cost without Qt | `../reproducers/run_all.sh 1` to `4` with `STOCK=<new ftlc>` | this repository |
| Whole application: the rows of the result table | `../final/scripts/run.sh app` | our local build folders, 20 GB |
| Checks: 19 QtCore tests, 189 application tests, start without network, picture of the first window | `../final/scripts/verify.sh` | our local build folders |

## Step 4: update the report

The front page describes the latest measured release only: change its numbers and issue states in place. The release before becomes a row in [`../history/README.md`](../history/README.md),
and the new release gets a folder here. The 0.4.28 text stays as it is.
