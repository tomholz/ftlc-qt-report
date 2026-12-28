# source sw.sh: the compilers that run.sh measures. row <name>: sets F (compiler) and E (environment)
V=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
row(){ case $1 in
  old) F=$V/../final/work/t/base/build/ftlc E="X=1";;  # 0.4.28 baseline of the published report
  new) F=$V/work/base/build/ftlc E="X=1";;             # 0.5.0 baseline
  *) echo "no row $1"; exit 1;; esac; }
