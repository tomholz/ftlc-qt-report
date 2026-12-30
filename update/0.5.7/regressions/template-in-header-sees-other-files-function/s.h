#ifndef S_H
#define S_H
struct L { const char* p; };
struct C { C(char16_t); int c; };
struct Str { Str(L); Str(C); int n; };
struct Var { Var(L); Var(char16_t); Var(const Str&); int n; };
inline Str operator+(const Str& a, C b) { return a; }
inline Str operator+(const Str& a, const Str& b) { return a; }
#endif
