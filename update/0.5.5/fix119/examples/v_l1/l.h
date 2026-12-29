#pragma once
template <class T> struct L { T t; };
template <class T> auto operator==(const L<T> &a, const L<T> &b) -> decltype(a.t == b.t) { return a.t == b.t; }
