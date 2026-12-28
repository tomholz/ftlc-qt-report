// qtmoc: Q_OBJECT handled inside the compiler. Q_OBJECT also expands to `[[qtmoc::object]] static int qt_derive_marker();`; the derive hook, which runs
// when the class is complete, runs Qt's own moc (environment QT_MOC) on the file of the class once and puts the part for this class after it.
#include "plugin/plugin.h"
#include <cstdio>
#include <cstdlib>
#include <unistd.h>
namespace Ftl::Plugins::QtMoc {
namespace FP = Ftl::Plugin;
struct File { bool ok = false; UnorderedMap<String, String> per_class; };
static UnorderedMap<String, File> files;           // state between classes and between source files: the compiler is one process and derive runs on its main thread
static String args() {                             // the hook is not told the -I and -D options; the process can look at its own command line
    String r, s; char b[1 << 16]; bool take = false;
    if (FILE* f = std::fopen("/proc/self/cmdline", "rb")) { for (usize k; (k = std::fread(b, 1, sizeof b, f)) > 0;) s.append(b, k); std::fclose(f); }
    for (usize a = 0, e; a < s.size(); a = e + 1) { e = s.find('\0', a); if (e == String::npos) break; StringView x = StringView(s).substr(a, e - a);
        if (x.starts_with("-I") || x.starts_with("-D")) { r += " '"; r += x; r += "'"; } }
    return r;
}
static File& read(const String& path) {
    auto [it, fresh] = files.try_emplace(path);
    File& f = it->second;
    if (!fresh) return f;
    const char* moc = std::getenv("QT_MOC");
    String cmd = String(moc ? moc : "moc") + args() + " -i '" + path + "' 2>&1", t; char b[1 << 14];
    FILE* p = popen(cmd.c_str(), "r"); if (!p) return f;
    for (usize k; (k = std::fread(b, 1, sizeof b, p)) > 0;) t.append(b, k);
    f.ok = pclose(p) == 0;
    String cur, *to = nullptr;                      // no preprocessor runs on what a hook writes: directives and Qt's macros go
    for (usize a = 0, e; a < t.size(); a = e + 1) { e = t.find('\n', a); if (e == String::npos) e = t.size(); String l = t.substr(a, e - a);
        if (l.starts_with("#") || l.starts_with("QT_WARNING")) continue;
        if (l.starts_with("Q_CONSTINIT ")) l = "constinit " + l.substr(12);
        if (l == "namespace {") { to = nullptr; cur = l + "\n"; continue; }
        if (!to && l.starts_with("struct qt_meta_tag_")) { String key = l.substr(19, l.rfind("_t") - 19); to = &f.per_class[key]; *to = cur; }
        if (to) *to += l + "\n"; }
    return f;
}
void derive(const FP::DeriveIn& in, FP::Out& out) {
    const FP::Decl* c = in.decl.parent;
    if (!c) return out.error(in.attr.pos, "Q_OBJECT outside a class");
    File& f = read(String(c->pos.file.empty() ? in.decl.pos.file : c->pos.file));
    String key = "ZN", q = c->qualified; usize n = 0;   // the mangled name moc uses
    for (usize a = 0;;) { usize e = q.find("::", a); String p = q.substr(a, e == String::npos ? e : e - a); key += std::to_string(p.size()) + p; ++n; if (e == String::npos) break; a = e + 2; }
    if (n == 1) key = "ZN" + key.substr(2);
    auto it = f.per_class.find(key + "E");
    if (!f.ok || it == f.per_class.end()) return out.error(in.attr.pos, "moc wrote nothing for " + q);
    out.code(it->second, 0);
}
}
FTLC_PLUGIN({.name = "qtmoc", .derives = {"object"}, .derive = Ftl::Plugins::QtMoc::derive});
