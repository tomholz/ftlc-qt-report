struct B{ struct S{ int v; void c(); }; }; struct D:B{};
void D::S::c(){ v=0; }
