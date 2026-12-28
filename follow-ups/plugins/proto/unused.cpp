// unused: a whole-program check. One file that says [[unused::report]] turns it on (the technique of krampus' on.cpp).
// It writes <output>.out/unused.txt: functions with a body that no call site, reached from main or from an initialiser, leads to; and header declarations that stop ftlc's reuse of the header.
#include "plugin/plugin.h"
#include <time.h>
namespace Ftl::Plugins::Unused {
namespace FP = Ftl::Plugin;
using K = FP::Decl::Kind;
static double now() { timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + t.tv_nsec / 1e9; }
void emit(const FP::Program& p, FP::Files& f) {
    double t0 = now();
    usize fn = 0, body = 0, live = 0, sites = 0, virt = 0;
    UnorderedSet<const FP::Decl*> seen;
    Vec<const FP::Decl*> work;
    auto push = [&](const FP::Decl* d) { if (d && seen.insert(d).second) work.push_back(d); };
    for (const FP::Decl* d : p.decls) {
        if (!d->is(K::Function)) { push(d); continue; }        // initialisers of variables hang on their namespace
        ++fn, body += d->has_body, sites += d->calls.size();
        if (d->qualified == "main") push(d);
        if (d->is_virtual || d->is_dtor) push(d), ++virt;       // may be called through a table: always kept
    }
    push(p.global);
    while (!work.empty()) { const FP::Decl* d = work.back(); work.pop_back(); for (const FP::CallSite& c : d->calls) push(c.callee); }
    String out; UnorderedMap<String, usize> per;
    for (const FP::Decl* d : p.decls)
        if (d->is(K::Function) && d->has_body) {
            if (seen.contains(d)) { ++live; continue; }
            ++per[String(d->pos.file)];
        }
    out += std::to_string(p.decls.size()) + " declarations, " + std::to_string(fn) + " functions, " + std::to_string(body) + " with a body, " + std::to_string(live) + " of them reached (" + std::to_string(virt) + " virtual or destructors taken as reached), " + std::to_string(sites) + " call sites\n\nheader declarations with internal linkage and state (each stops the reuse of its header):\n";
    for (const FP::Decl* d : p.decls) {
        bool h = d->pos.file.ends_with(".h") || d->pos.file.ends_with(".hh") || d->pos.file.ends_with(".hpp");
        if (h && d->is_internal && ((d->is(K::Function) && !d->has_body) || (d->is(K::Variable) && d->type && !d->type->is_const && !d->is_constexpr)))
            out += String(d->pos.file) + ":" + std::to_string(d->pos.line) + " " + d->qualified + "\n";
        if (h && d->is(K::Namespace) && d->name.empty() && d->parent) out += String(d->pos.file) + ":" + std::to_string(d->pos.line) + " unnamed namespace\n";
    }
    Vec<Pair<usize, String>> v;
    for (auto& [k, n] : per) v.push_back({n, k});
    std::sort(v.begin(), v.end(), [](auto& a, auto& b) { return a.first > b.first; });
    out += "\nfunctions with a body and no path from main, per file:\n";
    for (auto& [n, k] : v) out += std::to_string(n) + " " + k + "\n";
    out += "\nemit hook: " + std::to_string(now() - t0) + " s\n";
    f.write("unused.txt", out);
}
}
FTLC_PLUGIN({.name = "unused", .emit = Ftl::Plugins::Unused::emit, .attributes = {"report"}});
