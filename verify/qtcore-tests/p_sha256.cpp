#include <QtCore/qstring.h>
#include <algorithm>
#include <QtCore/qcryptographichash.h>
#include <cstdio>
#define P(n, x) std::printf("%-10s %s\n", n, qPrintable(QString(x))), std::fflush(stdout)
int main(int argc, char **argv) {
    P("sha256", QCryptographicHash::hash("abc", QCryptographicHash::Sha256).toHex());
}
