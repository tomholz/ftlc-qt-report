#pragma once
template <class T> struct S02 { T t; };
template <class T> int operator==(S02<T>, S02<T>) { return 3; }
