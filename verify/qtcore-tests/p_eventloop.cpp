#include <QtCore/qstring.h>
#include <algorithm>
#include <QtCore/qcoreapplication.h>
#include <QtCore/qtimer.h>
#include <cstdio>
#define P(n, x) std::printf("%-10s %s\n", n, qPrintable(QString(x))), std::fflush(stdout)
int main(int argc, char **argv) {
    QCoreApplication app(argc, argv); int n = 0; QTimer t; QObject::connect(&t, &QTimer::timeout, [&] { if (++n == 3) app.quit(); }); t.start(5); int rc = app.exec(); P("eventloop", QString("%1 %2").arg(rc).arg(n));
}
