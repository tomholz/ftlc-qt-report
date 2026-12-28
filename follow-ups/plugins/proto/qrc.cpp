// qrc: __import("x.qrc") puts Qt resources into the program without rcc (format version 3, nothing compressed, no file dates)
#include "plugin/plugin.h"
#include <cstdio>
namespace Ftl::Plugins::Qrc {
namespace FP = Ftl::Plugin;
struct Node { String name; u32 hash = 0; bool dir = true; String bytes; Vec<Unique<Node>> kids; u32 first = 0, data = 0; };
static u32 qt_hash(StringView s) { u32 h = 0; for (char c : s) { h = (h << 4) + u8(c); h ^= (h & 0xf0000000) >> 23; h &= 0x0fffffff; } return h; }   // ASCII names only
static void be(String& s, u64 v, int n) { while (n--) s += char(v >> (8 * n)); }
void provide(const FP::FileIn& in, FP::Out& out) {
    StringView s = in.bytes; Node root; String dir(in.path.substr(0, in.path.rfind('/') == StringView::npos ? 0 : in.path.rfind('/') + 1)), prefix;
    auto attr = [](StringView tag, StringView n) -> String { usize a = tag.find(String(n) + "=\""); if (a == StringView::npos) return {}; a += n.size() + 2; return String(tag.substr(a, tag.find('"', a) - a)); };
    for (usize a = 0; (a = s.find('<', a)) != StringView::npos;) {
        usize e = s.find('>', a); if (e == StringView::npos) return out.error(u32(a), "unfinished tag");
        StringView tag = s.substr(a, e - a);
        if (tag.starts_with("<qresource")) prefix = attr(tag, "prefix");
        if (tag.starts_with("<file")) {
            usize z = s.find("</file>", e); if (z == StringView::npos) return out.error(u32(a), "<file> without </file>");
            String rel(s.substr(e + 1, z - e - 1)), alias = attr(tag, "alias"), path = prefix + "/" + (alias.empty() ? rel : alias);
            Node* d = &root;
            for (usize b = 0; b <= path.size();) { usize q = min(path.find('/', b), path.size()); String part = path.substr(b, q - b); b = q + 1; if (part.empty()) continue;
                Node* k = nullptr; for (auto& x : d->kids) if (x->name == part) k = x.get();
                if (!k) { d->kids.push_back(std::make_unique<Node>()); k = d->kids.back().get(); k->name = part; k->hash = qt_hash(part); }
                d = k; }
            d->dir = false;
            String full = rel.starts_with("/") ? rel : dir + rel;
            FILE* f = std::fopen(full.c_str(), "rb"); if (!f) return out.error(u32(e + 1), "'" + full + "' not found", u32(rel.size()));
            char buf[1 << 14]; for (usize k; (k = std::fread(buf, 1, sizeof buf, f)) > 0;) d->bytes.append(buf, k); std::fclose(f);
        }
        a = e;
    }
    String data, names, tree; UnorderedMap<String, u32> name_at; Vec<Node*> order{&root}; u32 n = 1;
    for (usize i = 0; i < order.size(); ++i) { Node* d = order[i]; if (!d->dir) continue;
        std::stable_sort(d->kids.begin(), d->kids.end(), [](auto& x, auto& y) { return x->hash < y->hash; });
        d->first = n; n += u32(d->kids.size()); for (auto& k : d->kids) order.push_back(k.get()); }
    for (Node* d : order) { u32 at = 0;
        if (d != &root) { auto [it, fresh] = name_at.try_emplace(d->name, u32(names.size())); at = it->second;
            if (fresh) { be(names, d->name.size(), 2); be(names, d->hash, 4); for (char c : d->name) be(names, u8(c), 2); } }
        be(tree, at, 4);
        if (d->dir) be(tree, 2, 2), be(tree, d->kids.size(), 4), be(tree, d->first, 4);
        else { u32 o = u32(data.size()); be(data, d->bytes.size(), 4); data += d->bytes; be(tree, 0, 2); be(tree, 0, 2); be(tree, 1, 2); be(tree, o, 4); }
        be(tree, 0, 8); }
    String id; StringView base = in.path.substr(dir.size()); for (char c : base.substr(0, base.rfind('.'))) id += std::isalnum(u8(c)) ? c : '_';
    out.code("bool qRegisterResourceData(int, const unsigned char*, const unsigned char*, const unsigned char*); namespace qrc_" + id + " { static const char tree[] = ", 0); out.string(tree, 0);
    out.code("; static const char names[] = ", 0); out.string(names, 0); out.code("; static const char data[] = ", 0); out.string(data, 0);
    out.code("; static const bool on = ::qRegisterResourceData(3, reinterpret_cast<const unsigned char*>(tree), reinterpret_cast<const unsigned char*>(names), reinterpret_cast<const unsigned char*>(data)); }", 0);
}
}
FTLC_PLUGIN({.name = "qrc", .providers = {".qrc"}, .provide = Ftl::Plugins::Qrc::provide});
