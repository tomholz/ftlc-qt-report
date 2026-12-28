struct T { long v; };
struct Order { signed char m; };
static volatile unsigned char table[3] = {255, 0, 1}; // -1, 0, 1
Order cmp(const T& a, const T& b) { unsigned char c = table[a.v < b.v ? 0 : a.v == b.v ? 1 : 2]; return __builtin_bit_cast(Order, c); }
