# What the compilers are made of, in order

All start from the clean 0.4.28 source. `scripts/mktrees.sh <new folder>` repeats this with `patch -F0` (no fuzz); `scripts/build.sh <tree>...` builds.
Ready-made single files: `baseline-0.4.28.patch`, then `everything-on-baseline.patch`, then `pack-element-on-everything.patch`. Applied in that order to the clean source they give exactly the measured source (checked).

**Baseline**
1. `../../patches/series/01-correctness-fixes.patch`
2. `../../patches/series/02-array-parameter-const.patch`
3. `../../blockers/patches/issue-190-correction.patch`
4. `b4-scratch-release-always.patch`: patch 07 of the series with its switch taken out, so always on

**Everything**, on top of the baseline
5. series 03, 04, 05, 06, 08, 09, 10, 11, 12, 13
6. `14-delayed-bodies.rebased.patch`: series 14 with the one conflict resolved
7. series 15, 16, 17
8. `../../memory/patches/three-prototypes.diff`
9. `coawait-one-pass.patch`: the repair of `../../profile/repro/coawait.diff`, put behind the new switch `FTLC_FAST_COAWAIT=1`
10. `../../reproducers/2-auto-variable-template/auto-memo.patch`
11. `../../reproducers/2-auto-variable-template/pack-element.patch`: no switch (it changes library source), so it is in a second compiler that differs only in this

**The only conflict:** in `src/front/sema_templates.cpp:Parser::deduce` patch 14 adds `!inst_view_` and the #190 correction adds `!reads_partial` to the same condition. Both are kept.
Everything else applied without fuzz, some with line offsets.
