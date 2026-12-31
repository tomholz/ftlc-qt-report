#pragma once
#include <typeinfo>
static inline const std::type_info* ty() { struct L {}; return &typeid(L); }
