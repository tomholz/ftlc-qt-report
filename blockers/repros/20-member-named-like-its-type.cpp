#include <utility>
template<class K> struct H {
    struct iterator { int *p = nullptr; };
    struct V { explicit V(iterator) {} };
    struct R {
        typename H::iterator iterator;
        operator std::pair<V, bool>() { return { V(iterator), false }; }
    };
};
int main() { H<int>::R r{}; std::pair<H<int>::V, bool> p = r; return p.second; }
