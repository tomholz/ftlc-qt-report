#pragma once
template <class T> int& counter() { static int n; return n; }
static inline int bump() { struct Tag {}; return ++counter<Tag>(); }
