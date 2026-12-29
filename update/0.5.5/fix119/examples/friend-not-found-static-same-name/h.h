struct A {};
static int eq(A, A) { return 1; }
struct B { friend int eq(B, B) { return 0; } };
