#!/bin/bash
# cases.sh <compiler>: order-sensitive cases for the member-body fix; prints compiler result | gcc result
X=$1; D=$(mktemp -d -p ${TMPDIR:-/tmp}); cd $D
t(){ n=$1; shift; rm -f p; r=$($X "$@" -o p 2>&1 | sed 's/\x1b\[[0-9;]*m//g' | grep -m1 error | cut -c1-70); [ -z "$r" ] && { ./p; r="ok, exit $?"; }; rm -f p; g=$(g++ "$@" -o p 2>&1 | grep -m1 error | cut -c1-50); [ -z "$g" ] && { ./p; g="ok, exit $?"; }; [ "${r%%,*}${r##*exit}" = "${g%%,*}${g##*exit}" ] && m=same || m=DIFF; case "$r$g" in *error*error*) m=same;; esac; echo "$m | $n | $r | gcc: $g"; }
NS='#pragma once\nnamespace {\nint twice(int v) { return v + v; }\n}\n'; HS='#pragma once\nstruct S {\n    static int four() { return twice(2); }\n};\n'
printf "$NS" > n.h; printf '#pragma once\n#include "n.h"\nstruct S {\n    static int four() { return twice(2); }\n};\n' > h.h
printf '#include "h.h"\n' > a.cpp; printf '#include "h.h"\nint main() { return S::four(); }\n' > b.cpp; t "1 nested header" a.cpp b.cpp
printf '#pragma once\nnamespace {\ntemplate <typename T> T twice(T v) { return v + v; }\n}\n' > n.h; t "2 template, nested header" a.cpp b.cpp
printf "$NS" > n.h; printf "$HS" > h.h
printf '#include "n.h"\n#include "h.h"\n' > a.cpp; printf '#include "h.h"\n#include "n.h"\nint main() { return S::four(); }\n' > b.cpp; t "3 second file declares it after the class" a.cpp b.cpp
printf '#include "n.h"\n#include "h.h"\n' > a.cpp; printf '#include "n.h"\n#include "h.h"\nint main() { return S::four(); }\n' > b.cpp; t "4 sibling header before, both files" a.cpp b.cpp
printf 'int z;\n#include "n.h"\nint y;\n#include "h.h"\nint main() { return S::four(); }\n' > b.cpp; t "4b with tokens before" a.cpp b.cpp
printf 'int z;\n#include "h.h"\nint y;\n#include "n.h"\nint main() { return S::four(); }\n' > b.cpp; t "3b after, with tokens before" a.cpp b.cpp
printf 'namespace { int twice(int v) { return v + v + 1; } }\n#include "h.h"\nint main() { return S::four(); }\n' > b.cpp; t "9 declared in the second file itself, before" a.cpp b.cpp
printf '#include "h.h"\nnamespace { int twice(int v) { return v + v + 1; } }\nint main() { return S::four(); }\n' > b.cpp; t "10 declared in the second file itself, after" a.cpp b.cpp
printf '#pragma once\nnamespace {\nint pick(long) { return 1; }\n}\n' > n.h; printf '#pragma once\n#include "n.h"\nstruct S {\n    static int four() { return pick(2); }\n};\n' > h.h; printf '#pragma once\nnamespace {\nint pick(int) { return 2; }\n}\n' > m.h
printf '#include "h.h"\n' > a.cpp; printf '#include "h.h"\n#include "m.h"\nint main() { return S::four(); }\n' > b.cpp; t "5 a better overload after the class in the second file" a.cpp b.cpp
printf '#include "h.h"\n' > a.cpp; printf '#include "m.h"\n#include "h.h"\nint main() { return S::four(); }\n' > b.cpp; t "5b a better overload before the class in the second file" a.cpp b.cpp
printf "$NS" > n.h; printf '#pragma once\n#include "n.h"\nnamespace Q { struct S {\n    struct I { static int four() { return twice(2); } };\n}; }\n' > h.h; printf '#include "h.h"\n' > a.cpp; printf '#include "h.h"\nint main() { return Q::S::I::four(); }\n' > b.cpp; t "6 member of a nested class in a namespace" a.cpp b.cpp
printf '#pragma once\n#include "n.h"\nstruct S {\n    static int four() { return twice(2); }\n int five() const { return twice(2) + 1; }\n};\n' > h.h; printf '#include "h.h"\n' > a.cpp; printf '#include "h.h"\nint b() { return S::four(); }\n' > b.cpp; printf '#include "h.h"\nint b();\nint main() { return b() + S().five(); }\n' > c.cpp; t "7 three files" a.cpp b.cpp c.cpp
printf '#pragma once\n#include "n.h"\nstruct S {\n    static int four();\n};\ninline int S::four() { return twice(2); }\n' > h.h; printf '#include "h.h"\n' > a.cpp; printf '#include "h.h"\nint main() { return S::four(); }\n' > b.cpp; t "12 member defined outside the class" a.cpp b.cpp
printf '#pragma once\n#include "n.h"\ntemplate <class T> struct S {\n    static T four() { return twice(2); }\n};\n' > h.h; printf '#include "h.h"\nint a() { return S<int>::four(); }\n' > a.cpp; printf '#include "h.h"\nint main() { return S<long>::four(); }\n' > b.cpp; t "13 member of a class template" a.cpp b.cpp
printf '#pragma once\n#include "n.h"\nstruct S {\n    int v = twice(2);\n    S() {}\n};\n' > h.h; printf '#include "h.h"\n' > a.cpp; printf '#include "h.h"\nint main() { return S().v; }\n' > b.cpp; t "14 default member initializer" a.cpp b.cpp
printf "#include \"h.h\"\nint main() { return S::four(); }\n" > b.cpp; printf '#pragma once\nstatic int twice(int v) { return v + v; }\nnamespace { const int k = 3; }\n' > n.h; printf '#pragma once\n#include "n.h"\nstruct S {\n    static int four() { return twice(2) + k; }\n};\n' > h.h; t "15 static function and a constant of an unnamed namespace" a.cpp b.cpp
cd /; rm -rf $D
