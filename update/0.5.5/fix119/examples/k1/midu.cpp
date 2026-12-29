template <class T> struct E {};
template <class T> static bool operator==(E<T>, E<T>) { return true; }
int m() { return 0; }
