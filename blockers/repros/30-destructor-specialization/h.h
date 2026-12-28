template<class T> struct D { T *d; ~D() { delete d; } };
struct Pr;
template<> D<Pr>::~D();
struct K { D<Pr> p; K(); };
