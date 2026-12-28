// c.cpp
template <class... T> int f() { T...[0] x = 0; return x; }
int main() { return f<int>(); }
