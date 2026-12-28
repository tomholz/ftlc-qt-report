#include <QtCore/qstring.h>
#include <algorithm>
#include <QtCore/qthread.h>
#include <cstdio>
#define P(n, x) std::printf("%-10s %s\n", n, qPrintable(QString(x))), std::fflush(stdout)
int main(int argc, char **argv) {
    int tv = 0; QThread *th = QThread::create([&] { tv = 7; }); th->start(); th->wait(); delete th; P("thread", QString::number(tv));
}
