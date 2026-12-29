struct R { int v; };
enum C { X = 1 };
R operator|(C, C) { return {1}; }
namespace Q {
enum K { K1 = 1 };
R operator|(K, K) { return {2}; }
inline namespace L { int z; }
}
using namespace Q::L;
namespace N { enum E { A = 1, B = 2 }; }
R operator|(N::E, N::E) { return {0}; }
int f(R r) { return r.v; }
int f(int) { return 9; }
int main() { return f(N::A | N::B); }
