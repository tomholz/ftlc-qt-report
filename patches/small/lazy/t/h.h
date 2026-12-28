#pragma once
#include <cstdio>
static int percopy = 0;
static inline int bump() { static int n = 0; return ++n; }
struct Base { virtual ~Base(); virtual int id() const { return 0; } virtual int unused() const; };
Base *makeA(); Base *makeB();
int fromA(); int fromB(); int lateA(); int percopyA(); int percopyB(); int bumpA(); int bumpB();
extern int (*table[])(int);
int twice(int); template<class T> int viaT(T t) { return pick(t); }
int trace(const char *, int);
struct S { int v; S(int); int m() const; friend int fr(const S &); };
int fr(const S &);
inline int hdr(int x);
int order();
