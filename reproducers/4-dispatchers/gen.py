# gen.py <dir> <virtual|pointer|direct> <targets> <files>
# virtual: an interface with 10 virtual functions and <targets>/10 classes that override all of them.
# pointer: <targets> functions of 10 signatures, all stored in tables and called through pointers.
# direct:  the same functions as "pointer", called by name (the reference without dispatch).
# The classes or functions are spread over <files> source files.
import os, sys
d, mode, n, nf = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
os.makedirs(d, exist_ok=True)
K = 10
sig = ["int", "int, int", "long", "long, int", "unsigned", "unsigned, int", "short", "short, int", "char", "char, int"]
def params(s): return ", ".join(f"{t.strip()} p{i}" for i, t in enumerate(sig[s].split(",")))
def total(s): return " + ".join(f"p{i}" for i in range(len(sig[s].split(","))))
def args(s, x): return ", ".join([x] + ["k"] * (len(sig[s].split(",")) - 1))
h = ["#pragma once"]
if mode == "virtual":
    h += ["struct Base {"] + [f"    virtual int f{s}({params(s)}) = 0;" for s in range(K)] + ["};"]
    h += ["int use(Base& b, int k);"]
else:
    h += [f"typedef int (*Fn{s})({sig[s]});" for s in range(K)]
    h += [f"int g{i}({sig[i % K]});" for i in range(n)]
h += [f"int unit{f}(int k);" for f in range(nf)]
open(f"{d}/all.h", "w").write("\n".join(h) + "\n")
for f in range(nf):
    o = ['#include "all.h"']
    if mode == "virtual":
        own = range(f, n // K, nf)
        for c in own:
            o += [f"struct D{c} : Base {{", f"    int m = {c};"]
            o += [f"    int f{s}({params(s)}) override {{ return m * {s + 2} + int({total(s)}); }}" for s in range(K)] + ["};"]
        o += [f"int unit{f}(int k) {{", "    int r = 0;"] + [f"    {{ D{c} d; r += use(d, k); }}" for c in own] + ["    return r;", "}"]
    else:
        own = range(f, n, nf)
        o += [f"int g{i}({params(i % K)}) {{ return {i} + int({total(i % K)}) * {i % 97 + 2}; }}" for i in own]
        if mode == "pointer":
            for s in range(K):
                mine = [i for i in own if i % K == s]
                if mine: o += [f"static Fn{s} table{s}[] = {{ " + ", ".join(f"g{i}" for i in mine) + " };"]
            o += [f"int unit{f}(int k) {{", "    int r = 0;"]
            for s in range(K):
                if any(i % K == s for i in own):
                    o += [f"    for (Fn{s} p : table{s}) r += p({args(s, 'k')});"]
        else:
            o += [f"int unit{f}(int k) {{", "    int r = 0;"] + [f"    r += g{i}({args(i % K, 'k')});" for i in own]
        o += ["    return r;", "}"]
    open(f"{d}/unit{f}.cpp", "w").write("\n".join(o) + "\n")
m = ["#include <stdio.h>", '#include "all.h"']
if mode == "virtual":
    m += ["int use(Base& b, int k) { return " + " + ".join(f"b.f{s}({args(s, 'k')})" for s in range(K)) + "; }"]
m += ["int main(int argc, char**) {", "    unsigned r = 0;"] + [f"    r = r * 31 + unit{f}(argc);" for f in range(nf)]
open(f"{d}/main.cpp", "w").write("\n".join(m + ['    printf("%u\\n", r);', "}"]) + "\n")
