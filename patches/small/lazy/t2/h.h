#pragma once
#include <cstdio>
#include <string>
#include <map>
extern "C" int cfun(int); extern "C" int back(int);
struct P { int v; friend bool operator==(const P &a, const P &b) { return a.v == b.v; } };
struct Q { int v; };
struct Shape { static int count; Shape() { ++count; } virtual ~Shape() { --count; } virtual int area() const = 0; virtual const char *name() const { return "shape"; } };
int run1(); int run2(); int run3(); Shape *mk(int);
namespace lib { int g(int); struct X { int h() const; template<class T> int t(T) const; }; }
inline int inl(int x) { static int calls = 0; return x + ++calls; }
