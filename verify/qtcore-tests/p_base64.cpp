#include <QtCore/qstring.h>
#include <algorithm>
#include <QtCore/qbytearray.h>
#include <cstdio>
#define P(n, x) std::printf("%-10s %s\n", n, qPrintable(QString(x))), std::fflush(stdout)
int main(int argc, char **argv) {
    P("base64", QByteArray("qt core").toBase64()); P("zlib", qUncompress(qCompress(QByteArray(5000, 'q'))) == QByteArray(5000, 'q') ? "ok" : "bad");
}
