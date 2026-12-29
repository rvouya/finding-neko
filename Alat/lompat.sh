#!/bin/bash
# Deretan foto lompat dari samping: Logs/lompat.jpg (dua lompatan diam, lalu dua sambil lari)
cd "$(dirname "$0")/.."; export GRAFIS=-force-d3d11 BAGIAN=lompat; bash Alat/unity.sh UjiMain.Jalan 200 | /usr/bin/grep -v "ok "
python - <<'P'
from PIL import Image
o=Image.new('RGB',(1840,2080))
for l in range(4):
    for i in range(14):
        o.paste(Image.open(f'Logs/main_l{l}_{i}.jpg').crop((350,0,1250,900)).resize((262,260)),(i%7*263,(l*2+i//7)*260))
o.save('Logs/lompat.jpg')
P
