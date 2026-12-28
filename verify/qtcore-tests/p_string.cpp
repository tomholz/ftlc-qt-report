#include <QtCore/qstring.h>
#include <algorithm>
#include <QtCore/qstring.h>
#include <cstdio>
#define P(n, x) std::printf("%-10s %s\n", n, qPrintable(QString(x))), std::fflush(stdout)
int main(int argc, char **argv) {
    P("string", QString("Hello %1 %2").arg(42).arg(3.5) + QString::fromUtf8(" gr\xc3\xbc\xc3\x9f").toUpper());
}
