exec(open('<qt>/scratch/report/warm/scripts/port1.py').read().split("sub('front")[0])
sub('front/ast.h','''    u32 kept_at = 0;  // compile server: 1 + the function's place in Kept::trees
''','''    // Compile server: 1 + the function's place in Kept::trees. A function made as a copy of another one is not that function.
    struct KeptAt {
        u32 at = 0;
        KeptAt() = default;
        KeptAt(const KeptAt&) {}
        KeptAt& operator=(const KeptAt&) { return *this; }
        void set(usize k) { at = u32(k); }
        operator u32() const { return at; }
    } kept_at;
''')
sub('front/parser.cpp','f->kept_at = u32(kept.trees.size());','f->kept_at.set(kept.trees.size());')
