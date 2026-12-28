#include <QtCore/qstring.h>
#include <algorithm>
#include <QtCore/qcborvalue.h>
#include <QtCore/qjsonobject.h>
#include <QtCore/qjsonarray.h>
#include <cstdio>
#define P(n, x) std::printf("%-10s %s\n", n, qPrintable(QString(x))), std::fflush(stdout)
int main(int argc, char **argv) {
    QJsonObject o{{"n", 1.5}, {"a", QJsonArray{1, true, "x"}}};    P("cbor", QCborValue::fromJsonValue(o).toDiagnosticNotation());
}
