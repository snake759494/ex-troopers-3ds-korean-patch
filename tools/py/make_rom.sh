#!/bin/bash
set -e
cd "D:/3ds/EX트루퍼스/_work"
T=tools/3dstool/3dstool.exe
OUTROM="../E.X. Troopers (Korean).3ds"
rm -rf _rb && mkdir _rb
cp -al romfs _rb/romfs
( cd out_romfs && find . -type f ) | while read f; do rm -f "_rb/romfs/$f"; cp "out_romfs/$f" "_rb/romfs/$f"; done
for f in out_movie/*.moflex; do [ -f "$f" ] && rm -f "_rb/romfs/movie/$(basename $f)" && cp "$f" _rb/romfs/movie/; done
$T -cvtf romfs _rb/romfs.bin --romfs-dir _rb/romfs >/dev/null
$T -cvtf cxi _rb/p0.cxi --not-encrypt --header ncchheader.bin --exh exh.bin --plain plain.bin --exefs exefs.bin --romfs _rb/romfs.bin >/dev/null
$T -cvt017f cci _rb/p0.cxi p1.cfa p7.cfa "$OUTROM" --header ncsdheader.bin >/dev/null
rm -rf _rb
ls -la "$OUTROM"
