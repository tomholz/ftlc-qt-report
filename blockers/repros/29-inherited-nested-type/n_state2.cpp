struct B{ struct S{ S(int); }; enum F{X}; }; struct D:B{};
int main(){ D::S s(D::F::X); }
