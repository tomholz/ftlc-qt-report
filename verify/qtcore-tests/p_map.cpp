#include <QtCore/qstring.h>
#include <algorithm>
#include <QtCore/qmap.h>
#include <cstdio>
#define P(n, x) std::printf("%-10s %s\n", n, qPrintable(QString(x))), std::fflush(stdout)
int main(int argc, char **argv) {
    QMap<int, QString> m{{2, "b"}, {1, "a"}}; P("map", m.first() + m.last());
}
