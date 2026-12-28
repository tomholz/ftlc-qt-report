// Memory counters, active only with FTLC_MEMSTAT set. Counts what each arena hands out, by C++ type, and (in a build whose
// std::allocator reports to heap_note, see shim/) live heap bytes by element type.
#pragma once
namespace Ftl { struct LexResult; struct Program; namespace IR { struct Module; } }
namespace Ftl::MemStat {
inline const bool on = std::getenv("FTLC_MEMSTAT") != nullptr;
struct Kind { const char* name; usize size; usize n; Kind* next; };
inline Kind* kinds = nullptr;
struct Ptrs { void** at = nullptr; usize n = 0, cap = 0;
    void add(void* p) { if (n == cap) at = static_cast<void**>(std::realloc(at, (cap = cap ? cap * 2 : 1 << 16) * sizeof(void*))); at[n++] = p; } };
template <class T> struct Of { static inline Kind kind{nullptr, sizeof(T), 0, nullptr}; static inline Ptrs all; };
inline std::mutex mu;
inline usize arena_all, arena_inst, arena_block, arena_text, ast_chunk_bytes, ast_n[4], ast_b[4];
inline void add(usize& c, usize n) { __atomic_fetch_add(&c, n, __ATOMIC_RELAXED); }
inline void arena_alloc(usize size, usize align) {
    add(arena_all, size);
    if (align == 1) add(arena_text, size);
    else if (align == 64) add(size == 64 ? arena_inst : arena_block, size);
}
inline const char what = on ? std::getenv("FTLC_MEMSTAT")[0] : 0;  // 2, 3, 4, 5: also sample who creates expressions, variables, types, functions
inline const bool sample = what == '2';
struct Sample { usize at; int n; void* pc[40]; };
inline Sample* samples = nullptr; inline usize n_samples = 0, cap_samples = 0; inline u32 tick = 0;
[[gnu::noinline]] inline void take_sample() {  // needs a build with frame pointers (build.sh with DBG=1)
    if (n_samples == cap_samples) samples = static_cast<Sample*>(std::realloc(samples, (cap_samples = cap_samples ? cap_samples * 2 : 4096) * sizeof(Sample)));
    Sample& s = samples[n_samples++]; s.n = 0, s.at = 0;
    void** fp = static_cast<void**>(__builtin_frame_address(0));
    while (fp && s.n < 40) { void** up = static_cast<void**>(fp[0]); s.pc[s.n++] = fp[1]; if (up <= fp || usize(up) - usize(fp) > (1 << 20)) break; fp = up; }
}
inline void ast_note(usize size) {
    if (sample && size == 64 && ++tick == 997) tick = 0, take_sample(); int k = size == 64 ? 0 : size == 56 ? 1 : size == 24 ? 2 : 3; ast_n[k]++, ast_b[k] += size; }
inline usize sizeof_var, sizeof_type, sizeof_func;
template <class T> void made(void* p) {
    std::lock_guard<std::mutex> g(mu);
    Kind& k = Of<T>::kind;
    if (!k.name) k.name = __PRETTY_FUNCTION__, k.next = kinds, kinds = &k;
    k.n++;
    Of<T>::all.add(p);
    if (what == (sizeof(T) == sizeof_var ? '3' : sizeof(T) == sizeof_type ? '4' : sizeof(T) == sizeof_func ? '5' : '-') && ++tick == 997) tick = 0, take_sample(), samples[n_samples - 1].at = usize(p);
}
inline void* sampled(void* p) { if (n_samples && !samples[n_samples - 1].at) samples[n_samples - 1].at = usize(p); return p; }
void stage(const char* what);
void lex_report(const LexResult& lx);
void walk(const Program& prog, const IR::Module& mod);
}
