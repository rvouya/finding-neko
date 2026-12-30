# AGENTS.md

Panduan untuk agen AI yang bekerja di proyek **Finding Neko** (game detektif 3D, Final Project 3D Modelling ITS). Gambaran game, tombol, dan kredit ada di `README.md`.

## Komunikasi

- Jawab dalam bahasa Indonesia yang sederhana. Pengguna masih pemula di Blender dan Unity.
- Untuk pilihan desain yang belum jelas, tanya dulu sebelum membuat.
- Sebelum render panjang, tunjukkan gambar PNG dulu.
- Tutorial aset harus sama persis dengan model di game.
- Bilang terus terang mana yang sudah diuji dan mana yang belum.

## Teknologi

- Unity **6000.6.10f1**, URP, Input System, Direct3D 11. Jangan ganti ke DirectX 12: tekstur antar-benda tertukar di komputer ini (lihat `Uji.cs`).
- Blender **4.4** (`D:/Program-Files/blender.exe`), Python untuk `Alat/`.
- `.blend` dan `.mp4` disimpan lewat Git LFS.

## Peta proyek

| Lokasi | Isi |
|---|---|
| `Assets/Skrip` | kode game: `Permainan` (alur), `Pemain`, `Kucing` (AI + NavMesh), `Lompatan`, `Petunjuk`, `Suara` |
| `Assets/Editor/Rakit.cs` | merakit seluruh adegan, material, collider, particle, dan UI |
| `Assets/Editor/Impor.cs` | aturan impor otomatis untuk `Assets/Model` dan `Assets/Gambar` |
| `Assets/Editor/Buat.cs` | membuat exe |
| `Assets/Editor/Uji*.cs` | uji otomatis |
| `Assets/Model` | FBX dan tekstur hasil bake (`*_warna.png`, `*_nyala.png`) |
| `Blender/` | sumber aset. `kota_asli.blend` = kota lengkap, `aset_sederhana.blend` = versi untuk belajar dan presentasi |
| `Blender/skrip` | skrip bake dan ekspor. Alamat foldernya mengikuti `D:\Program-Files\jalan_jepang` |
| `Alat/` | pembuat gambar dan suara, serta `unity.sh` |

## Aturan penting

1. **Jangan edit `Main.unity` dengan tangan.** Adegan dibuat ulang oleh `Rakit.cs`, jadi ubah di sana lalu jalankan **Neko > Rakit ulang adegan**. Perubahan manual akan hilang.
2. **Jangan edit file `.cs` saat pengguna sedang Play.** Skrip dimuat ulang dan memunculkan NullReferenceException.
3. **Kalau aturan di `Impor.cs` berubah, naikkan angka `GetVersion()`**, supaya model diimpor ulang.
4. **Jangan jalankan `unity.sh` saat Unity Editor terbuka** di proyek ini. Minta pengguna menutupnya dulu.
5. **Exe diuji oleh pengguna sendiri.** Jangan mengambil alih mouse atau keyboard. Minta game ditutup sebelum exe diganti.
6. **Hentikan hanya program yang kamu jalankan sendiri**, jangan Unity, Blender, atau game milik pengguna.

## Perintah

Jalankan lewat Git Bash dari folder proyek, dengan Unity Editor tertutup:

```bash
Alat/unity.sh Rakit.Otomatis      # rakit ulang adegan
Alat/unity.sh UjiMesh.Cek         # jumlah bagian mesh = jumlah material
Alat/unity.sh UjiLayang.Cek       # bangunan melayang; hasilnya harus dibaca, exit code selalu 0
Alat/unity.sh UjiMain.Jalan       # main otomatis dari menu sampai menang
Alat/unity.sh Buat.Otomatis 900   # buat exe ke Build/FindingNeko
```

Angka terakhir adalah batas waktu dalam detik (bawaan 300). Log ada di `D:\Program-Files\unity_cache\<Kelas.Metode>.log`; baris hasil diawali `UKUR` atau `GAGAL`.

Setelah mengubah kode game atau adegan, jalankan minimal `Rakit.Otomatis`, `UjiMesh.Cek`, dan `UjiMain.Jalan`.

## Blender ke Unity

- Node shader dan Geometry Nodes tidak terbaca Unity: bake warna ke PNG dan ubah node menjadi mesh, lalu ekspor FBX ke `Assets/Model`.
- Benda diam memakai Bake Axis Conversion tanpa rig. Kucing dan tokoh memakai rig **Generic**.
- Material bangunan dipasang lewat **Set Material** di Geometry Nodes. Mengganti slot material tidak berpengaruh; ubah input modifier-nya.
- Di Blender yang sedang dibuka pengguna: jangan pakai `scene.ray_cast` (pernah crash), panggil `bpy.ops.ed.undo_push` sebelum dan sesudah mengubah, dan jangan menyimpan file tanpa izin.

## Gaya

- Visual: jalan Jepang, UI bergaya Persona, petunjuk kecil di kiri atas.
- Gerakan dan perpindahan harus halus, tidak melompat tiba-tiba (*snap*).
- Tata letak alami, tidak berjajar rapi dari rumus. Jangan pakai bentuk dasar polos tanpa tekstur.
- Nama objek, file, dan kode dalam bahasa Indonesia yang wajar. Ikuti gaya kode yang sudah ada dan ubah seperlunya.

## Keterbatasan komputer

- Drive C: hampir penuh. Simpan file kerja, `TEMP`, dan cache di D:.
- RAM terbatas. Untuk render Blender di latar belakang, pakai Cycles CPU, tekstur maksimal 512, sampel sedikit, dan satu proses kecil per tahap.

## Git

- Commit dan push hanya kalau diminta. Jangan menambahkan Claude atau AI lain sebagai co-author.
- Membuka Unity bisa mengubah banyak `.mat`, `.controller`, dan `.asset` tanpa sengaja. Periksa `git status` dan jangan ikutkan yang tidak terkait.
- Tanya dulu sebelum menghapus file yang bukan buatanmu.

## Kredit dan kejujuran tugas

- Kredit di `KREDIT.txt`, `README.md`, dan `Buat.cs` tidak boleh dihapus. Model kucing berlisensi CC BY-NC-SA 4.0 dan mewajibkan atribusi.
- `Buat.cs` menulis `KREDIT.txt` ke folder build. Kalau kredit berubah, perbarui keduanya.
- Jangan menulis bahwa kelompok memodelkan sendiri aset yang dibuat dengan bantuan AI. Asal aset: kucing dari Sketchfab, tokoh dari Hunyuan 3D, rangka dan gerakan tokoh dari Mixamo, tekstur dari Poly Haven, sisanya skrip berbantuan AI.
- Gerakan Mixamo tidak boleh dibagikan sebagai berkas terpisah. `tokoh.fbx` dan `tokoh_rig.blend` seharusnya tidak ada di repo publik.
