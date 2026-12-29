#include "image.h"
struct Extra {
    friend bool operator==(const Extra&, const Extra&) noexcept { return true; }
};
