#pragma once
namespace reglib { using Main = int (*)(int); struct Reg { Reg(const char *file, Main m, bool one = false); }; }
