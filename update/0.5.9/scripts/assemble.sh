#!/bin/bash
# assemble.sh: copies the 0.5.9 raw outputs into the local copy of the public repository and scrubs local paths
set -e; cd <qt>/scratch/report/stage; V=../v059; U=update/0.5.9
rm -rf $U/raw $U/scripts; mkdir -p $U/raw/widgets $U/raw/app $U/raw/checks $U/raw/port $U/scripts
for r in rel59 min59 b59 off59 e59 b57 e57 fix57 dead59 qtb59 qt59; do for k in 1 2; do cp $V/raw/kit/$r.$k.txt $U/raw/widgets/; done; done
for r in e59 b59 e57 b57 qt59; do for k in 1 2; do cp $V/raw/app/$r.$k.txt $U/raw/app/; done; done
for r in e59.x1 e59.x2; do cp $V/raw/app/$r.txt $U/raw/app/; done
cp $V/raw/session.log $U/raw/session.txt; cp $V/raw/tables.md $U/raw/
for f in two-out issues-final issues-final-on blockers-final-base blockers-final-on fuzz-final fuzz-overload-61 fuzz-overload-62-noC bugs-final cases-final include-cycle regs-0.5.9 local-types; do cp $V/raw/$f.txt $U/raw/checks/; done; cp $V/raw/checks.log $U/raw/checks/checks.txt; cp $V/raw/after.log $U/raw/checks/after.txt; cp $V/raw/tests/qt59.result.txt $U/raw/checks/tests-qt59.result.txt
for n in b59 e59; do cp $V/raw/core/$n.txt $U/raw/checks/core-$n.txt; cp $V/raw/tests/$n.result.txt $U/raw/checks/tests-$n.result.txt; cp $V/raw/tests/$n.1.txt $U/raw/checks/tests-$n.build.txt; cp $V/raw/start/$n.iso.txt $U/raw/checks/start-$n.iso.txt; cp $V/raw/start/$n.shot.txt $U/raw/checks/start-$n.shot.txt; done
cp $V/raw/loose-rule.txt $V/raw/rule-headers.txt $U/raw/port/
cp $V/raw/RECHECK.md $U/RECHECK-0.5.7-to-0.5.9.md; cp $V/raw/issues-all-rel.txt $U/older-issue-texts-0.5.7-0.5.9.txt
for f in merge3.sh merge_speed.sh build.sh mk.sh sw.sh run.sh w.sh w2.sh wr.sh core.sh verify.sh start.sh final.sh checks.sh session.sh two-out.sh sum.py tables.py cases.sh regs.sh chk_regs.sh local.sh sub.py qt-row.sh after.sh assemble.sh fuzz_static.py fuzz_noif0.py fuzz_templates.py; do cp $V/scripts/$f $U/scripts/; done
# scrub: local paths, user and host names
grep -rlIZ "<home>\|/tmp/claude" $U | xargs -0 -r sed -i 's#<qt>#<qt>#g; s#<home>#<home>#g; s#/tmp/claude-[0-9]*/[^ :"]*#<tmp>#g'
grep -rlIZ " user user " $U | xargs -0 -r sed -i "s/ user user / user user /g"
du -sh $U; find $U -type f | wc -l
