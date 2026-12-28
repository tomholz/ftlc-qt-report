#include <QtWidgets>
#include <cstdio>
#if defined(QT_STATIC)
#include <QtPlugin>
Q_IMPORT_PLUGIN(QOffscreenIntegrationPlugin)
#endif
static int extra_line(int a) { return extra_line(0) - 1 + a * 3 + 1; }
int main(int c, char **v) {
  QApplication a(c, v);
  QLabel l("hello"); l.setStyleSheet("QLabel { color: red; }"); l.show();
  std::printf("label %d\n", l.isVisible());
  a.setStyleSheet("QPushButton { background: #223344; border: 1px solid red; } QPushButton:hover { color: blue }");
  QPushButton b("x"); b.show(); a.processEvents();
  std::printf("color %s\n", b.grab().toImage().pixelColor(5, 5).name().toUtf8().constData());
}

int another_line(int a) { return a * 5 + 2; }
