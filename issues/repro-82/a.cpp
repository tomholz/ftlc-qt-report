// a.cpp
template <int I, class... T> struct nth { using type = T...[I]; };
int main() { return sizeof(nth<0, char>::type) == 1 ? 0 : 1; }
