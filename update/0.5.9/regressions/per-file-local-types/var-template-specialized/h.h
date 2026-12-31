#pragma once
template <class T> static int v = 1;
template <> inline int v<char> = 4;
static int unused;
