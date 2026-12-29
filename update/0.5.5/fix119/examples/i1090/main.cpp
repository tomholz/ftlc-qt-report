#include "image.h"
int main() { return !(Image{1} == Image{1}) || Image{1} == Image{2}; }
bool operator==(const Image& a, const Image& b) noexcept { return a.value == b.value; }
