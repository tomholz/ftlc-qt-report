#include <QtCore/qstring.h>
#include <algorithm>
#include <QtCore/qstring.h>
#include <cstdio>
#define P(n, x) std::printf("%-10s %s\n", n, qPrintable(QString(x))), std::fflush(stdout)
int main(int argc, char **argv) {
    P("number", QString::number(1234567890123LL, 16) + " " + QString::number(0.1, 'g', 17) + " " + QString::number(QByteArray("2.75e3").toDouble()));
}
