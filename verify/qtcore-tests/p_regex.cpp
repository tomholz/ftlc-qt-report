#include <QtCore/qstring.h>
#include <algorithm>
#include <QtCore/qregularexpression.h>
#include <cstdio>
#define P(n, x) std::printf("%-10s %s\n", n, qPrintable(QString(x))), std::fflush(stdout)
int main(int argc, char **argv) {
    P("regex", QRegularExpression("(\\d+)-(\\w+)").match("id 17-abc").captured(2));
}
