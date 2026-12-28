#!/usr/bin/env python3
# instrument.py <tree>: adds the FTLC_MEMSTAT counters to an ftlc source tree (tree/src), in place.
import sys,os,re,shutil
S=sys.argv[1]+'/src/'; H=os.path.dirname(os.path.abspath(__file__))
def sub(f,a,b,n=1):
    t=open(S+f).read(); c=t.count(a)
    if c<1 or (n and c!=n): sys.exit(f'{f}: {c} matches for {a[:60]!r}')
    open(S+f,'w').write(t.replace(a,b))
shutil.copy(H+'/memstat.h',S+'support/memstat.h'); shutil.copy(H+'/memstat.cpp',S+'front/memstat.cpp')
C='support/common.h'
sub(C,'class Arena {\n   public:\n    void* alloc(usize size, usize align = 16) {\n','class Arena {\n   public:\n    void* alloc(usize size, usize align = 16) {\n        if (MemStat::on) [[unlikely]] MemStat::arena_alloc(size, align);\n')
sub(C,'        return new (alloc(sizeof(T), alignof(T))) T(std::forward<A>(args)...);\n','        void* at = alloc(sizeof(T), alignof(T));\n        if (MemStat::on) [[unlikely]] MemStat::made<T>(at);\n        return new (at) T(std::forward<A>(args)...);\n')
sub(C,'class Arena {\n','}\n#include "support/memstat.h"\nnamespace Ftl {\nclass Arena {\n')
sub('front/ast.h','inline void* ast_alloc(usize size, usize align) {\n','inline void* ast_alloc(usize size, usize align) {\n    if (MemStat::on) [[unlikely]] MemStat::ast_note(size);\n')
sub('front/ast.h','    if (p + size > ast_arena.end) return ast_arena.refill(size, align);\n','    if (p + size > ast_arena.end) return MemStat::sampled(ast_arena.refill(size, align));\n    if (MemStat::sample) [[unlikely]] MemStat::sampled(reinterpret_cast<void*>(p));\n')
sub('front/types.cpp','    chunks.push_back({m, chunk});\n    cur','    MemStat::ast_chunk_bytes += chunk;\n    chunks.push_back({m, chunk});\n    cur')
sub('unity.cpp','#include "ir/lower.cpp"\n','#include "ir/lower.cpp"\n#include "front/memstat.cpp"\n')
sub('front/parser.cpp','    return std::move(prog_);\n}','    if (MemStat::on) MemStat::stage("analysis end (parser alive)");\n    return std::move(prog_);\n}')
M='driver/main.cpp'
sub(M,'    mem("lexed");\n','    mem("lexed");\n    if (MemStat::on) MemStat::lex_report(lx), MemStat::stage("lexed");\n')
sub(M,'    mem("parsed");\n','    mem("parsed");\n    if (MemStat::on) MemStat::stage("parsed (parser destroyed)");\n')
sub(M,'    mem("tokens freed");\n','    mem("tokens freed");\n    if (MemStat::on) MemStat::stage("tokens freed");\n')
sub(M,'    mem("lowered");\n','    mem("lowered");\n    if (MemStat::on) MemStat::stage("lowered"), MemStat::walk(prog, mod), MemStat::stage("walked");\n')
sub(M,'    mem("trees freed");\n','    mem("trees freed");\n    if (MemStat::on) MemStat::stage("trees freed");\n')
sub(M,'    mem("optimized");\n','    mem("optimized");\n    if (MemStat::on) MemStat::stage("optimized");\n')
