#pragma once
static inline int bump() { auto l = [] { static int n; return ++n; }; return l(); }
