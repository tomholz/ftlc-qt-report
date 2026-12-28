#include <cstdio>
template<int I, class... T> struct nth { using type = T...[I]; };
template<class T> struct box { T* p; };
int main() { printf("%d\n", int(sizeof(nth<0, char>::type)));  }
