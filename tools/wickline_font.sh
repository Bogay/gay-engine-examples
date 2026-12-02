#!/bin/sh
# Make wickline/assets/code.otf: GNU Unifont 15.1 (Debian/Ubuntu fonts-unifont)
# cut down to ASCII, Latin-1, punctuation, arrows, box drawing, kana, fullwidth
# forms and the Chinese and Japanese characters of GB2312, Big5 level 1 and
# JIS X 0208 level 1 (9,237 of them). Needs fonttools (pip install fonttools).
set -e
SRC=${1:-/usr/share/fonts/opentype/unifont/unifont.otf}
CJK=$(python3 - <<'PY'
cs = set()
for cp in range(0x4E00, 0xA000):
    try:
        chr(cp).encode("gb2312"); cs.add(cp)
    except UnicodeEncodeError:
        pass
for hi in range(0xA4, 0xC7):
    for lo in list(range(0x40, 0x7F)) + list(range(0xA1, 0xFF)):
        if (hi, lo) > (0xC6, 0x7E):
            continue
        try:
            c = bytes([hi, lo]).decode("big5")
            if 0x4E00 <= ord(c) < 0xA000:
                cs.add(ord(c))
        except UnicodeDecodeError:
            pass
for r in range(16, 48):
    for c in range(1, 95):
        try:
            cs.add(ord(bytes([r + 0xA0, c + 0xA0]).decode("euc_jp")))
        except UnicodeDecodeError:
            pass
print(",".join("U+%04X" % c for c in sorted(cs)))
PY
)
pyftsubset "$SRC" --output-file=wickline/assets/code.otf \
  --unicodes="U+0020-007E,U+00A0-00FF,U+2000-206F,U+2190-21FF,U+2500-257F,U+25A0-25FF,U+3000-30FF,U+FF00-FFEF,$CJK"
