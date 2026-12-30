#ifdef FOO
#endif
template <class T> struct S10 { T t; };
template <class T> int eq(S10<T>, S10<T>) { return 7; }