#!/bin/bash
# configure-trim.sh <new folder> [feature...]: the options of ftlc-shim/configure-full.sh plus -DFEATURE_<x>=OFF for each feature named; everything but the new folder is read-only, no network
Q=<qt>; N=$Q/ftlc-0.4.24/ftlc; D=$(realpath -m $1); shift; [ -e $D ] && { echo "$D exists"; exit 1; }; mkdir -p $D
O="-G Ninja -DCMAKE_BUILD_TYPE=Release -DBUILD_SHARED_LIBS=OFF -DQT_BUILD_TESTS=OFF -DQT_BUILD_EXAMPLES=OFF -DCMAKE_DISABLE_PRECOMPILE_HEADERS=ON"
for f in dbus printsupport glib icu system_zlib system_pcre2 system_doubleconversion system_libb2 system_freetype system_harfbuzz system_png system_jpeg system_sqlite reduce_relocations zstd opengl vulkan androiddeployqt androidtestrunner brotli gssapi openssl_hash rangemodel "$@"; do O+=" -DFEATURE_$f=OFF"; done
O+=" -DINPUT_openssl=linked -DFEATURE_openssl_linked=ON -DTEST_opensslv30=ON -DTEST_opensslv11=ON -DHAVE_opensslv30=ON -DHAVE_opensslv11=ON -DFEATURE_opensslv11=OFF -DOPENSSL_ROOT_DIR=$Q/openssl-src/inst-ftlc"
F="-include $Q/ftlc-shim/shim.h -ferror-limit=0 -idirafter $Q/ftlc-shim/sysinclude"
exec bwrap --unshare-net --die-with-parent --ro-bind / / --dev /dev --proc /proc --tmpfs /tmp --bind $D $D --setenv HOME $D --setenv FTLC_NOCACHE 1 --chdir $D \
 cmake -S $Q/qtbase -B $D $O -DCMAKE_C_COMPILER=$N -DCMAKE_CXX_COMPILER=$N "-DCMAKE_CXX_FLAGS=$F" "-DCMAKE_C_FLAGS=$F" -DQT_HOST_PATH=$Q/host-gcc -DQT_FORCE_FIND_TOOLS=ON
