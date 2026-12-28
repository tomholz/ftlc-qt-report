#include <stdlib.h>
int back(int); static int count = 1; typedef struct { int a; } P;
static int cmp(const void *a, const void *b) { return *(const int *)a - *(const int *)b; }
int cfun(int x) { int v[3] = {3, 1, x}; P p = {2}; qsort(v, 3, sizeof *v, cmp); return v[0] * 10 + v[2] + p.a + count + back(0); }
