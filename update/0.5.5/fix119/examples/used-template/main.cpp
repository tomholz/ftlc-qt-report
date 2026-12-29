namespace q { struct T {}; inline bool operator==(T, T) { return true; } }
using q::operator==;
template <class T> struct L {};
template <class T> bool operator==(L<T>, L<T>) { return true; }
struct M {};
bool operator==(M, M) { return true; }
int main() { return L<int>() == L<int>() && M() == M() && q::T() == q::T() ? 0 : 1; }
