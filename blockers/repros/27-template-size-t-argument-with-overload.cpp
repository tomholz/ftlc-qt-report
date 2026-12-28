template<class T> T f(T s) { return s; }
template<int N> int f(int);
template<> int f<2>(int) { return 0; }
int main() { return f<sizeof(short)>(1); }
