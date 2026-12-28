#include <QtCore/qstring.h>
#include <algorithm>
#include <QtCore/qlist.h>
#include <cstdio>
#define P(n, x) std::printf("%-10s %s\n", n, qPrintable(QString(x))), std::fflush(stdout)
int main(int argc, char **argv) {
    QList<int> l{5, 3, 9, 1}; std::sort(l.begin(), l.end()); QString s; for (int i : l) s += QString::number(i) + ' '; P("list", s);
}
