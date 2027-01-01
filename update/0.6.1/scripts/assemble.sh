#!/bin/bash
# assemble.sh: copies the 0.6.1 raw outputs into the local copy of the public repository and scrubs local paths
set -e; cd <qt>/scratch/report/stage; V=../v061; U=update/0.6.1
rm -rf $U/raw $U/scripts; mkdir -p $U/raw/widgets $U/raw/app $U/raw/checks $U/scripts
for r in rel61 b511 b61 e511 e61 qpb61 qpe61; do for k in 1 2; do cp $V/raw/kit/$r.$k.txt $U/raw/widgets/; [ $r = rel61 ] || cp $V/raw/app/$r.$k.txt $U/raw/app/; done; done
cp $V/raw/kit/cuda61.s.txt $U/raw/widgets/ftlc-cuda.txt; cp $V/raw/kit/min61.s.txt $U/raw/widgets/four-fixes.txt
cp $V/raw/session.log $U/raw/session.txt; cp $V/raw/tables.md $U/raw/
for f in two-out issues-final issues-final-on blockers-final-base blockers-final-on fuzz-final fuzz-overload-61 fuzz-overload-62-noC bugs-final cases-final include-cycle regs local-types cuda-examples; do cp $V/raw/$f.txt $U/raw/checks/; done
cp $V/raw/after.log $U/raw/checks/after.txt; cp $V/raw/tests.log $U/raw/checks/tests.txt; cp $V/raw/start.log $U/raw/checks/start.txt
for n in b61 e61; do cp $V/raw/core/$n.txt $U/raw/checks/core-$n.txt; done
for n in b61 e61 qpb61 qpe61; do cp $V/raw/tests/$n.result.txt $U/raw/checks/tests-$n.result.txt; cp $V/raw/tests/$n.1.txt $U/raw/checks/tests-$n.build.txt; cp $V/raw/start/$n.iso.txt $U/raw/checks/start-$n.iso.txt; done
cp $V/work/recheck/RECHECK.md $U/RECHECK-0.5.11-to-0.6.1.md; cp $V/raw/issues-all-rel.txt $U/older-issue-texts-0.5.11-0.6.1.txt
for f in strip_cuda.py graft.py resolve_base.py check_plain.sh merge3.sh merge_speed.sh build.sh mk.sh sw.sh session.sh run.sh w.sh wr.sh core.sh wave.sh tests.sh cuda-examples.sh start.sh final.sh checks.sh two-out.sh sum.py tables.py cases.sh regs.sh chk_regs.sh local.sh after.sh assemble.sh fuzz_static.py fuzz_noif0.py fuzz_templates.py; do cp $V/scripts/$f $U/scripts/; done
grep -rlIZ "<home>\|/tmp/claude" $U | xargs -0 -r sed -i 's#<qt>#<qt>#g; s#<home>#<home>#g; s#/tmp/claude-[0-9]*/[^ :"]*#<tmp>#g'
grep -rlIZ " user user " $U | xargs -0 -r sed -i "s/ user user / user user /g"
du -sh $U; find $U -type f | wc -l
