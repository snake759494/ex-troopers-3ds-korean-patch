# 재빌드

## 준비물

- Python 3.11 이상, `pip install pillow numpy opencv-python scipy numba`
- Git for Windows의 bash
- [3dstool](https://github.com/dnasdw/3dstool)의 `3dstool.exe` (`tools/3dstool/`에 둡니다)
- 원본 일본판 `.3ds`. MD5가 README 표의 값이어야 합니다.
- 글꼴(`docs/FONT_CREDITS.md`)
- (배포 파일을 만들 때) xdelta3

## 폴더 배치

```
상위 폴더/
  E.X. Troopers (Japan).3ds
  NanumSquareNeo-*.ttf
  _work/
    scripts/ (= tools/py)
    tr/ (= text 를 pNN_ko.json 이름으로)
```

`make_rom.sh`·`launch.sh`·`fit.py`·`imgpatch.py` 안의 절대 경로는 자기 환경에 맞게 고칩니다.

## 순서

```bash
mkdir -p scripts tr && cp tools/py/* scripts/
for f in text/ko_*.json; do n=$(basename $f .json); cp $f tr/p${n#ko_}_ko.json; done
T=tools/3dstool/3dstool.exe
# 1) 원본 풀기
$T -xvt017f cci p0.cxi p1.cfa p7.cfa "../E.X. Troopers (Japan).3ds" --header ncsdheader.bin
$T -xvtf cxi p0.cxi --header ncchheader.bin --exh exh.bin --plain plain.bin --exefs exefs.bin --romfs romfs.bin
$T -xvtf romfs romfs.bin --romfs-dir romfs && rm p0.cxi romfs.bin
# 2) 일본어 대조표·색인
python scripts/scan.py > scan.txt
python scripts/dump_text.py && python scripts/make_chunks.py   # tr/pNN_jp.json
python scripts/dump_font.py          # fontdump/
python scripts/scan_tex.py && python scripts/scan_tex2.py
python scripts/dump_all_tex.py       # _allimg/ (그림 글자 원본)
# 3) 빌드
python scripts/check_tr.py           # 번역 검사(오류 0)
python scripts/build.py              # 텍스트·글꼴·그림 → out_romfs/
python scripts/glyphcheck.py -a      # 패치본 전체 문자열 ↔ 글꼴 대조(빈칸 검사)
# 영상 자막: text/movie/*.json 을 mv/subs/ 에 두고 실행 → out_movie2/ (out_movie/ 로 옮김)
python scripts/mvsub2.py ev0001 ev0002 ...
bash scripts/make_rom.sh             # → ../E.X. Troopers (Korean).3ds
```

## 배포 파일 만들기

```bash
xdelta3 -e -0 -B 1073741824 -s "../E.X. Troopers (Japan).3ds" "../E.X. Troopers (Korean).3ds" EXTroopers_3DS_KO_v1.3.xdelta
```

결과 `.3ds`의 MD5가 README 표의 값과 같으면 배포판과 같은 결과입니다.
