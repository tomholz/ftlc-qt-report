int g(char) { return 1; }
namespace Q {
int g(long) { return 2; }
inline namespace L { }
}
using namespace Q::L;
namespace N { struct E { operator long() const { return 0; } }; }
int g(N::E) { return 0; }
int main() { return g(N::E()); }
