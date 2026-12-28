template <class E> struct Flags { Flags(E) {} };
namespace P { template <class T> char meta(const T &) { return 1; } }
struct C {
  enum E { A };
  friend int *meta(Flags<E>) { static int k = 0; return &k; }
};
template <class T> int show(T t) { int *p = meta(t); return *p; }
using namespace P;
int main() { return show(C::A); }
