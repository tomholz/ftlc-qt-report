#include "h.h"
struct Pr { int x; };
template<> D<Pr>::~D() { delete d; }
K::K() : p{new Pr} {}
