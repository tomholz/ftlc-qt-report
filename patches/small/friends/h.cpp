#include <stdio.h>
struct S {};
struct A { A(const S&) {} friend const char* operator+(const A&, int) { return "friend of A"; } };
const char* operator+(const S&, long) { return "S + long"; }
int main() { S s; printf("%s\n", s + 1); }
