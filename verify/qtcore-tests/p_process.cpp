#include <QtCore/qstring.h>
#include <algorithm>
#include <QtCore/qprocess.h>
#include <QtCore/qcoreapplication.h>
#include <cstdio>
#define P(n, x) std::printf("%-10s %s\n", n, qPrintable(QString(x))), std::fflush(stdout)
int main(int argc, char **argv) {
    QCoreApplication app(argc, argv);    QProcess p; p.start("/bin/echo", {"hi"}); p.waitForFinished(5000); P("process", p.readAllStandardOutput().trimmed());
}
