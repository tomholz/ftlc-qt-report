// b.cpp
struct A { static constexpr int v = 0; };
template <int I, class... T> struct nth { using type = T...[I]; };
int main() { return nth<0, A>::type::v; }
