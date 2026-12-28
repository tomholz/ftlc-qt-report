#pragma once
#include <chrono>
#include <memory>
namespace sp { using lc = std::chrono::system_clock; struct F { virtual ~F() {} virtual long fmt() = 0; };
namespace det { template<class P, class U> struct El final : F { lc::time_point last = lc::now(); long fmt() override { auto d = (std::max)(last - last, lc::duration::zero()); return std::chrono::duration_cast<U>(d).count() + sizeof(P); } }; } }
