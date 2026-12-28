// probe: a plugin that reports when each hook runs, on which thread, what it sees, and whether state survives between files
#include "plugin/plugin.h"
#include <sys/syscall.h>
#include <unistd.h>
namespace Ftl::Plugins::Probe {
namespace FP = Ftl::Plugin;
static std::atomic<int> calls{0};
static double now() { timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1e3 + t.tv_nsec / 1e6; }
static double t0 = now();
static void say(const char* hook, StringView what) {
    std::fprintf(stderr, "[probe] %7.2f ms call %d tid %ld %s: %s\n", now() - t0, ++calls, long(syscall(SYS_gettid)), hook, String(what).c_str());
}
void literal(const FP::LiteralIn& in, FP::Out& out) { say("literal", in.text); out.code("42", 0); }
void provide(const FP::FileIn& in, FP::Out& out) { say("provide", in.path); out.code(in.bytes, 0); }
void derive(const FP::DeriveIn& in, FP::Out& out) {
    const FP::Decl& d = in.decl;
    String s = d.qualified + " kind " + std::to_string(int(d.kind)) + " members " + std::to_string(d.members.size()) + " fields " + std::to_string(d.fields.size()) + " parent " + (d.parent ? d.parent->qualified : "-") + (d.parent ? " parent members " + std::to_string(d.parent->members.size()) : "") + " at " + String(d.pos.file) + ":" + std::to_string(d.pos.line);
    say("derive", s);
    const FP::Decl* c = d.is(FP::Decl::Kind::Class) ? &d : d.parent;
    if (c) for (const FP::Decl* m : c->members) {
        String p; for (auto& q : m->params) p += (p.empty() ? "" : ", ") + (q.type ? q.type->name : String("?")) + " " + String(q.name);
        std::fprintf(stderr, "        member %s(%s) kind %d virtual %d attrs %zu line %u\n", String(m->name).c_str(), p.c_str(), int(m->kind), m->is_virtual, m->attrs.size(), m->pos.line);
    }
}
void check(const FP::Program& p, FP::Diags&) {
    usize fn = 0, body = 0, calls = 0;
    for (const FP::Decl* d : p.decls) if (d->is(FP::Decl::Kind::Function)) ++fn, body += d->has_body, calls += d->calls.size();
    say("check", std::to_string(p.decls.size()) + " decls, " + std::to_string(fn) + " functions, " + std::to_string(body) + " with body, " + std::to_string(calls) + " calls");
}
void emit(const FP::Program& p, FP::Files& f) { say("emit", std::to_string(p.decls.size()) + " decls"); f.write("probe.txt", "x\n"); }
}
FTLC_PLUGIN({.name = "probe", .literals = {"prb"}, .literal = Ftl::Plugins::Probe::literal, .providers = {".prb"}, .provide = Ftl::Plugins::Probe::provide,
             .derives = {"d"}, .derive = Ftl::Plugins::Probe::derive, .check = Ftl::Plugins::Probe::check, .emit = Ftl::Plugins::Probe::emit, .attributes = {"on"}});
