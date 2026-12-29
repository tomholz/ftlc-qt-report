template<class T> struct Box { T value; };
template<class T> static bool operator==(const Box<T>& a, const Box<T>& b) { return a.value == b.value; }
