#include <QtCore/qstring.h>
#include <algorithm>
#include <QtCore/qstringlist.h>
#include <cstdio>
#define P(n, x) std::printf("%-10s %s\n", n, qPrintable(QString(x))), std::fflush(stdout)
int main(int argc, char **argv) {
    P("split", QString("a,b,,c").split(',').join('|') + QString(" x-y").replace("-", "=="));
}
