int unused() { return nope; }
int S;
int used(int);
int main() { return used(1); }
int used(int x) { return x - 1; }
