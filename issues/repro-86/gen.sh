# gen.sh: one header with 4000 structs and functions, 80 small files that include it
for i in $(seq 4000); do echo "struct s$i { int a, b; }; int f$i(struct s$i *p, int q);"; done > body.h
{ echo '#pragma once'; cat body.h; } > h.h
for i in $(seq 80); do echo "#include \"h.h\"
int g$i(void) { return $i; }" | tee u$i.c > u$i.cpp; done
echo 'int main(void) { return 0; }' | tee u1.c > u1.cpp
