struct U { U(); U(const U &); inline U(U &&) noexcept; int d; };
U::U(U &&o) noexcept : d(o.d) {}
