#include <QtCore/qstring.h>
#include <algorithm>
#include <QtCore/qvariant.h>
#include <cstdio>
#define P(n, x) std::printf("%-10s %s\n", n, qPrintable(QString(x))), std::fflush(stdout)
int main(int argc, char **argv) {
    P("variant", QVariant(QString("12")).toInt() == 12 ? "ok" : "bad");
}
