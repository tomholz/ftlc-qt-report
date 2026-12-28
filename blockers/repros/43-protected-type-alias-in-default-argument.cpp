template<class T> struct S { protected: typedef int Int; int i = 0; };
template<class T> struct H : S<T> { protected: int g() { return 0; } };
template<class T> struct F : H<T> { using B = H<T>; using Int = typename B::Int; };
namespace N { enum E { a }; using Fs = F<E>; }
void f(int, N::Fs x = N::Fs()) {}
int main() { f(1); }
