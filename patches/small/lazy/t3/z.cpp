struct Sing { int a, b; }; static int part() { return 9; } namespace { int an() { return part(); } }
int tail() { static constexpr Sing s[] = {{1, 2}, {3, 4}}; return s[1].b + an(); }
