#include <QtCore/qstring.h>
#include <algorithm>
#include <QtCore/quuid.h>
#include <cstdio>
#define P(n, x) std::printf("%-10s %s\n", n, qPrintable(QString(x))), std::fflush(stdout)
int main(int argc, char **argv) {
    P("uuid", QUuid::createUuidV5(QUuid("6ba7b810-9dad-11d1-80b4-00c04fd430c8"), QByteArray("qt.io")).toString());
}
