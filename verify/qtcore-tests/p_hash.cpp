#include <QtCore/qstring.h>
#include <algorithm>
#include <QtCore/qhash.h>
#include <cstdio>
#define P(n, x) std::printf("%-10s %s\n", n, qPrintable(QString(x))), std::fflush(stdout)
int main(int argc, char **argv) {
    QHash<QString, int> h; for (int i = 0; i < 1000; ++i) h[QString::number(i)] = i * i; h.remove("7"); P("hash", QString::number(h.value("999")) + " " + QString::number(h.size()) + " " + QString::number(h.contains("7")));
}
