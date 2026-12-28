#include <QtCore/qstring.h>
#include <algorithm>
#include <QtCore/qeasingcurve.h>
#include <cstdio>
#define P(n, x) std::printf("%-10s %s\n", n, qPrintable(QString(x))), std::fflush(stdout)
int main(int argc, char **argv) {
P("easing", QString::number(QEasingCurve(QEasingCurve::InQuad).valueForProgress(0.5)));
}
