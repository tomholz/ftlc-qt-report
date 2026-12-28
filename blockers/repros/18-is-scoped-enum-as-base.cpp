#include <type_traits>
struct S : std::is_scoped_enum<int> {};
int main() { return S::value; }
