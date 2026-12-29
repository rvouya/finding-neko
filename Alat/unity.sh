#!/bin/bash
# Jalankan satu metode editor: Alat/unity.sh Kelas.Metode [detik]   (metode harus memanggil EditorApplication.Exit)
cd "$(dirname "$0")/.."; export UPM_CACHE_ROOT='D:\Program-Files\unity_cache'; L="../unity_cache/$1.log"
timeout ${2:-300} "D:/Program-Files/Unity/Editor/6000.6.10f1/Editor/Unity.exe" -batchmode $GRAFIS -projectPath 'D:\Program-Files\neko_detektif' -executeMethod $1 -logFile "$(cygpath -w "$L")"; echo "keluar $? detik $SECONDS"
command grep -aE "^UKUR|error CS|Exception:|GAGAL" "$L" | sort -u | cut -c1-300 | head -80
