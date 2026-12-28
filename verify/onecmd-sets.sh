# Target lists for onecmd.py
CORE="Core BundledZLIB BundledPcre2"
WIDGETS="Widgets Gui Core Widgets_resources_1 Widgets_resources_2 Widgets_resources_3 Widgets_resources_4 Gui_resources_1 Gui_resources_2 BundledZLIB BundledPcre2 BundledHarfbuzz BundledFreetype BundledLibpng"
WINDOW="$WIDGETS +QWaylandIntegrationPlugin +QWaylandXdgShellIntegrationPlugin +QWaylandBradientDecorationPlugin +WaylandClient"
HTTPS="QTlsBackendOpenSSLPlugin Network Core BundledZLIB BundledPcre2" # program needs Q_IMPORT_PLUGIN(QTlsBackendOpenSSL), see tests/modules/link_tls.sh
WL="${QT_ROOT:?}/wayland-src/b-fix4/libwayland-cursor.a ${QT_ROOT:?}/wayland-src/b-fix4/libwayland-client.a ${QT_ROOT:?}/xkb-src/b-fix4/libxkbcommon.a"
SSL="${QT_ROOT:?}/openssl-src/build-fix3/libssl.a ${QT_ROOT:?}/openssl-src/build-fix3/libcrypto.a"
# acquisition-qt: TREES="build-ftlc24 na/ftlc app/ftlc3" STD=c++23, program app/src/src/main.cpp
export APPTREES="build-ftlc24 na/ftlc app/ftlc3"
INITS="QSQLiteDriverPlugin_init QTlsBackendOpenSSLPlugin_init QOffscreenIntegrationPlugin_init QWaylandIntegrationPlugin_init QWaylandXdgShellIntegrationPlugin_init QWaylandBradientDecorationPlugin_init QGifPlugin_init QICOPlugin_init QJpegPlugin_init"
PLUGINS="QSQLiteDriverPlugin QTlsBackendOpenSSLPlugin QOffscreenIntegrationPlugin QGifPlugin QICOPlugin QJpegPlugin +QWaylandIntegrationPlugin +QWaylandXdgShellIntegrationPlugin +QWaylandBradientDecorationPlugin +WaylandClient"
APPLIB="acquisition_gui acquisition_legacy acquisition_core acquisition_filters acquisition_core_resources_1 acquisition_core_resources_2 qdarkstyle"
APPDEPS="QXlsx QCoro6Network QCoro6Core spdlog sentry NetworkAuth"
APPQT="$INITS $PLUGINS Widgets Gui Network Sql Core Widgets_resources_1 Widgets_resources_2 Widgets_resources_3 Widgets_resources_4 Gui_resources_1 Gui_resources_2 BundledZLIB BundledPcre2 BundledHarfbuzz BundledFreetype BundledLibpng BundledLibjpeg12bits BundledLibjpeg16bits BundledLibjpeg"
APP="acquisition $APPLIB $APPDEPS $APPQT"
export APPDROP='-DQT_LEAN_HEADERS|-DQT_USE_(QSTRINGBUILDER|STRINGBUILDER|FAST_OPERATOR_PLUS)|-DQT_NO_(KEYWORDS|SIGNALS_SLOTS_KEYWORDS)|-DQT_STRICT_ITERATORS|-DQT_DISABLE_DEPRECATED|-DNDEBUG|-DQT_NO_QPAIR'
# Qt files that only compile with QT_USE_QSTRINGBUILDER
export WRAP="sqlite/qsql_sqlite.cpp widgets/qlineedit_p.cpp painting/qcolor.cpp text/qtextmarkdownwriter.cpp access/qhttpheaderparser.cpp kernel/qauthenticator.cpp access/qhttpnetworkconnection.cpp ipc/qtipccommon.cpp io/qresource.cpp serialization/qxmlstream.cpp tools/qcommandlineparser.cpp text/qlocale_unix.cpp time/qdatetimeparser.cpp mimetypes/qmimeprovider.cpp"
# the app's tests: program app/src/tests/testrunner.cpp
TESTPLUGINS="QSQLiteDriverPlugin QTlsBackendOpenSSLPlugin QOffscreenIntegrationPlugin QGifPlugin QICOPlugin QJpegPlugin"
TESTINITS="QSQLiteDriverPlugin_init QTlsBackendOpenSSLPlugin_init QOffscreenIntegrationPlugin_init QGifPlugin_init QICOPlugin_init QJpegPlugin_init"
APPTESTS="acq_tests acq_tests_guiless acq_testsupport acq_testsupport_core $APPLIB $APPDEPS Test $TESTINITS $TESTPLUGINS ${APPQT#*WaylandClient }"
