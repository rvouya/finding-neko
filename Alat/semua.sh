#!/bin/bash
# Rakit adegan, uji penuh, lalu buat exe hanya kalau uji lulus
cd "$(dirname "$0")/.."; export GRAFIS=-force-d3d11
bash Alat/unity.sh Rakit.Otomatis 400 | /usr/bin/grep -a "error\|GAGAL\|keluar"
bash Alat/unity.sh UjiMain.Jalan 400 >/dev/null; L=../unity_cache/UjiMain.Jalan.log
/usr/bin/grep -a "^UKUR hasil\|^GAGAL\|Exception:\|error CS\|bunyi\|pernah\|menapak saat Makan" $L | sort -u
/usr/bin/grep -aq "hasil uji: LULUS" $L && bash Alat/unity.sh Buat.Otomatis 400 | tail -2
