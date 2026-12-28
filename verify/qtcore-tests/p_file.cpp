#include <QtCore/qstring.h>
#include <algorithm>
#include <QtCore/qtemporarydir.h>
#include <QtCore/qfile.h>
#include <QtCore/qdir.h>
#include <cstdio>
#define P(n, x) std::printf("%-10s %s\n", n, qPrintable(QString(x))), std::fflush(stdout)
int main(int argc, char **argv) {
    { QTemporaryDir d; QFile f(d.filePath("t")); bool w = f.open(QIODevice::WriteOnly) && f.write("one\ntwo\n") == 8; f.close(); bool r = f.open(QIODevice::ReadOnly); QByteArray a = f.readLine(), b = f.readLine(); P("file", QString("%1 %2 %3").arg(w).arg(r).arg(QString(b.trimmed())) + " " + QDir(d.path()).entryList(QDir::Files).join(',')); }
}
