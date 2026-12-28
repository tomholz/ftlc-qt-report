#pragma once
struct Sh { virtual ~Sh() {} virtual int area() const = 0; }; Sh &shape(); int make(int); int mocmade(); int spy();
inline int hinl(int x) { return x * 2 + 1; } constexpr int hce(int x) { return x * x; }
struct Cn { int n; Cn(int); int get() const; static int total; }; template<class T> struct Tp { T t; Tp(T x) : t(x + make(1)) {} };
