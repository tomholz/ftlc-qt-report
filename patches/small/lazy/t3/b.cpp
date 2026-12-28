#include "inl.h"
#include "h.h"
int alias() { std::unique_ptr<sp::F> f = std::make_unique<sp::det::El<int, std::chrono::seconds>>(); return int(f->fmt()) + tail(); }
