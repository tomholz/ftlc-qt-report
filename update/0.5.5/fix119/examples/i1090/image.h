#pragma once
struct Image { int value; };
bool operator==(const Image&, const Image&) noexcept;
