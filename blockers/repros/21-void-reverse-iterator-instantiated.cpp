#include <iterator>
template<class T> struct L {
    struct it {
        using iterator_category = std::random_access_iterator_tag;
        using value_type = T; using difference_type = long; using pointer = T *; using reference = T &;
        T *i;
        T &operator*() const { return *i; }
    };
    using rev = std::reverse_iterator<it>;
};
void f(const L<void> &) {}
int main() {}
