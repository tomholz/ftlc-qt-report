exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
sub('support/common.h','''    void release_before(usize mark) {''','''    const Vec<Pair<usize, usize>>& chunks_before(usize mark) const { return (void)before(mark, nullptr), sorted_; }
    void release_before(usize mark) {''')
sub('ir/kept.h','''    const Tree* tree(''','''    Vec<Pair<usize, usize>> memory;  // the original's objects lie in these chunks (each thread has its own arena)
    bool old(const void* p) const {
        auto at = reinterpret_cast<usize>(p);
        usize lo = 0, hi = memory.size();
        while (lo < hi)
            if (usize mid = (lo + hi) / 2; memory[mid].first <= at) lo = mid + 1;
            else hi = mid;
        return lo && at < memory[lo - 1].first + memory[lo - 1].second;
    }
    const Tree* tree(''')
sub('ir/kept.h','''    usize mark = 0, strings''','''    usize strings''')
sub('front/parser.cpp','kept.mark = fork_mark_,','kept.memory = arena().chunks_before(fork_mark_),')
f='arch/x64/codegen.cpp'
sub(f,'!arena().before(kept.mark, kept.globals[r.index])','!kept.old(kept.globals[r.index])')
sub(f,'!arena().before(kept.mark, c.target->src)','!kept.old(c.target->src)')
sub(f,'''    (void)arena().before(kept.mark, nullptr);
''','')
