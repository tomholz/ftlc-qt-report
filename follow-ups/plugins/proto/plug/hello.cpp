#include <QtWidgets>
#include <cstdio>
#if defined(QT_STATIC)
#include <QtPlugin>
Q_IMPORT_PLUGIN(QOffscreenIntegrationPlugin)
#endif
#include <QtCore/qtmochelpers.h>
__import("demo.qrc");
#undef Q_OBJECT
#define Q_OBJECT public: static const QMetaObject staticMetaObject; const QMetaObject *metaObject() const override; void *qt_metacast(const char *) override; \
  int qt_metacall(QMetaObject::Call, int, void **) override; QT_TR_FUNCTIONS private: QT_OBJECT_GADGET_COMMON struct QPrivateSignal { explicit QPrivateSignal() = default; }; [[qtmoc::object]] static int qt_derive_marker();
namespace app { class Counter : public QObject {
  Q_OBJECT
  Q_PROPERTY(int value READ value WRITE setValue NOTIFY valueChanged)
public:
  int value() const { return v; }
public Q_SLOTS:
  void setValue(int n) { if (n != v) { v = n; Q_EMIT valueChanged(n); } }
Q_SIGNALS:
  void valueChanged(int now);
private:
  int v = 0;
}; }
static int extra_line(int a) { return extra_line(0) - 1 + a * 3 + 1; }
int main(int c, char **v) {
  QApplication a(c, v);
  QLabel l("hello"); l.setStyleSheet("QLabel { color: red; }"); l.show();
  std::printf("label %d\n", l.isVisible());
  a.setStyleSheet("QPushButton { background: #223344; border: 1px solid red; } QPushButton:hover { color: blue }");
  QPushButton b("x"); b.show(); a.processEvents();
  std::printf("color %s\n", b.grab().toImage().pixelColor(5, 5).name().toUtf8().constData());
  app::Counter p, q; QObject::connect(&p, &app::Counter::valueChanged, &q, &app::Counter::setValue); QObject::connect(&p, SIGNAL(valueChanged(int)), &b, SLOT(setFocus()));
  p.setProperty("value", 42); std::printf("moc %s %d %d %d\n", q.metaObject()->className(), q.value(), q.metaObject()->propertyCount(), q.metaObject()->methodCount());
  QFile f(QStringLiteral(":/demo/r.bin")), g(QStringLiteral(":/demo/res/one.txt")); f.open(QIODevice::ReadOnly); g.open(QIODevice::ReadOnly);
  std::printf("qrc %s %s", QCryptographicHash::hash(f.readAll(), QCryptographicHash::Sha256).toHex().constData(), g.readAll().constData());
}

int another_line(int a) { return a * 5 + 2; }
