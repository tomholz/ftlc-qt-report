#include <QtCore/qstring.h>
#include <algorithm>
#include <QtCore/qdatetime.h>
#include <QtCore/qtimezone.h>
#include <cstdio>
#define P(n, x) std::printf("%-10s %s\n", n, qPrintable(QString(x))), std::fflush(stdout)
int main(int argc, char **argv) {
    P("date", QDate(2024, 2, 28).addDays(2).toString(Qt::ISODate) + " " + QDateTime::fromSecsSinceEpoch(0, QTimeZone::UTC).toString(Qt::ISODateWithMs));
}
