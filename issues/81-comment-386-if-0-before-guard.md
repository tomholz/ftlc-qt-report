<!-- comment on #386 (the macros of a header are missing in the second file if there is an #if block before its include guard). posted on 2026-12-28: https://github.com/rysana-os/ftlc/issues/386#issuecomment-8150605636 -->
A smaller case of this on 0.4.28 (x64-linux). It needs no macro with a different value, and a valid program is rejected. Both headers have an empty `#if 0` group before the include guard.

```cpp
// h0.h
#if 0
#endif
#ifndef H0_H
#define H0_H
#define ZERO 0
#endif
```

```cpp
// h1.h
#if 0
#endif
#ifndef H1_H
#define H1_H
#include "h0.h"
#endif
```

```cpp
// a.cpp
#include "h1.h"
#include "h0.h"
```

```cpp
// b.cpp
#include "h0.h"
int main() { return ZERO; }
```

```
ftlc a.cpp b.cpp -o a && ./a; echo $?
```

Expected: 0, as with GCC 16.2.1 (`-std=c++23 -pedantic-errors`). Got:

```
b.cpp:3:21: error: use of undeclared identifier 'ZERO'
  3 │ int main() { return ZERO; }
    │                     ^^^^

1 error
```

It works with `b.cpp` first, or without the `#if 0` group in `h1.h`. Here too, the second include of `h0.h` in `a.cpp` is stored as a read without content, and `b.cpp` gets that one.

If such a macro is used inside a class of a header, the message is `redefinition of 'C'`, which does not point to the cause.

The one-line change from the issue also repairs this case. With it, a compiler built from the 0.4.28 source writes the same bytes as before for ftlc's own source and for the 51 programs in `src/tools/train`. It is not enough for every case: of 1,000 generated valid programs with such headers, 3 were still rejected (measured with a compiler that also has other local fixes). I have not reduced those.

Qt's headers use this pattern: `#if 0`, a `#pragma` for a Qt tool, `#endif`, and then the include guard.
