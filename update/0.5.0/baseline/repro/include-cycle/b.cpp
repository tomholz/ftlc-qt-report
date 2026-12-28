#include "outer.h"
#include <stdio.h>
int a();
int main() { a(); a(); printf("%d\n", next()); }
