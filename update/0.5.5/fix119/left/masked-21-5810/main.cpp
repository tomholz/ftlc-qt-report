struct L20 { friend int operator+(L20, L20) { return 10; } };
#include "h0.h"
template <class T> struct L21 {};
template <class T> static int operator+(L21<T>, L21<T>) { return 11; }
int main() {
}
