#pragma once
struct P { virtual ~P() {} virtual int v() = 0; }; inline int hh(int x) { return x + 1; }
P *inst(); const char *meta(); int cobj(int);
template<int N> int sw(int); template<> int sw<2>(int); template<> int sw<4>(int); template<class T> struct Bx { int g(T); }; template<> int Bx<int>::g(int);
