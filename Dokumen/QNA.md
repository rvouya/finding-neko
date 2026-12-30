# Antisipasi QnA: Finding Neko

Angka dan nama di dokumen ini diambil dari file Blender (`Blender/aset_sederhana.blend`) dan kode Unity di repo ini.

**Isi**
1. [Gambaran proyek](#1-gambaran-proyek)
2. [Asal aset dan peran AI](#2-asal-aset-dan-peran-ai)
3. [Cara membuat model di Blender](#3-cara-membuat-model-di-blender)
4. [Konsep modelling, UV, dan shader](#4-konsep-modelling-uv-dan-shader)
5. [Rigging dan animasi](#5-rigging-dan-animasi)
6. [Memindahkan aset dari Blender ke Unity](#6-memindahkan-aset-dari-blender-ke-unity)
7. [Kendala Blender ke Unity](#7-kendala-blender-ke-unity)
8. [Particle, cahaya, dan fisika di Unity](#8-particle-cahaya-dan-fisika-di-unity)
9. [AI kucing dan alur game](#9-ai-kucing-dan-alur-game)
10. [Pertanyaan penutup](#10-pertanyaan-penutup)

---

## 1. Gambaran proyek

**Apa itu Finding Neko?**
Game detektif 3D. Pemain mencari kucing calico yang hilang di sebuah jalan di Jepang, lalu mendapatkan kepercayaannya dengan umpan.

**Bagaimana cara menang?**
Kumpulkan koin, periksa petunjuk, beli umpan di Lawson, pasang di dekat kucing, lalu jaga jarak. Setelah tiga kali berhasil, kucingnya percaya dan melompat ke kepala pemain.

**Bagaimana syarat tugas dipenuhi?**

| Syarat | Penerapan |
|---|---|
| Objek 3D | bangunan, pohon sakura, pintu, jendela, kardus, koin, dan properti jalan |
| Material dan tekstur | shader node di Blender, di-bake menjadi tekstur untuk Unity |
| Animasi | karakter, kucing, koin berputar, dan particle |
| Navigasi | WASD, mouse, lari, mengendap, lompat, sudut pandang orang pertama dan ketiga |
| UI | menu, tujuan, uang, tas umpan, toko, jeda, dan layar menang |

**Kenapa memakai Unity, bukan hanya Blender?**
Blender dipakai untuk membuat aset. Unity dipakai karena game butuh input pemain, fisika, AI, UI, dan file exe.

---

## 2. Asal aset dan peran AI

**Mana yang dibuat sendiri, mana yang bukan?**

| Aset | Asal |
|---|---|
| Bangunan, sakura, pintu, jendela, kardus, koin, properti, van, Lawson | skrip Blender Python yang dikerjakan dengan bantuan AI (Claude Code) |
| Model kucing | "Munchkin Cat" oleh Nyilonelycompany, Sketchfab, CC BY-NC-SA 4.0 |
| Model karakter | dibuat dengan bantuan Hunyuan 3D |
| Rangka dan gerakan karakter | Mixamo |
| Tekstur tembok, bata, kayu, aspal, kulit pohon | Poly Haven |
| Kode game | dikerjakan dengan bantuan AI (Claude Code) |

**Referensi teknik prosedural:** Olivier Pinon (pohon) dan Kammerbild (bangunan), keduanya di YouTube. Tautannya ada di `KREDIT.txt`.

**Kalau memakai AI, apa yang kalian kerjakan?**
> Isi sesuai kenyataan sebelum presentasi: siapa mengerjakan apa, dan bagian mana yang dibuat ulang sendiri. Bagian yang sudah pasti: ide cerita, pilihan gaya visual, arahan desain, serta pengujian dan perbaikan game.

**Apakah model kucing boleh dipakai?**
Boleh untuk tugas nonkomersial. Lisensinya mewajibkan kredit, melarang penggunaan komersial, dan mengharuskan karya turunannya memakai lisensi yang sama.

---

## 3. Cara membuat model di Blender

Geometry Nodes: pilih objek > tab **Geometry Nodes** > **New**. Shader: tab **Shading** > **New**. Tambah node dengan **Shift+A**.

Pintu dan kardus tidak memakai Geometry Nodes. Keduanya mesh biasa dengan shader.

### Kardus (mesh + shader)
- **Mesh:** Add > Cube, kecilkan, lalu Ctrl+A > Scale.
- **Serat:** Texture Coordinate (UV) → Mapping (Scale 4, 130, 1) → Noise → Color Ramp 3 cokelat.
- **Garis tepi:** Separate XYZ → Color Ramp untuk X dan Y (putih di 0–0.02 dan 0.98–1) → Math **Maximum** → Factor di Mix, warna B cokelat tua.
- **Lakban:** Y → Color Ramp **Constant**, putih di 0.44–0.56 → Factor di Mix, warna B krem.
- **Label:** Image Texture, **Alpha** ke Factor dan **Color** ke B.
- Hasil Mix → **Base Color**, Roughness 0.85.

### Jendela (Geometry Nodes)
- **Input:** Lebar, Tinggi, Petak samping, Petak atas, Bingkai.
- **Tirai dan kaca:** Cube tipis → Transform, ditarik sesuai Lebar dan Tinggi.
- **Bingkai:** Quadrilateral → **Curve to Mesh**, profil Quadrilateral kecil (0.055 × 0.07).
- **Palang:** Mesh Line (Count = Petak + 1) → **Instance on Points** dengan Cube tipis. Sekali untuk palang tegak, sekali untuk mendatar.
- **Ambang:** Cube selebar Lebar + 0.18 di bawah.
- Semua → **Join Geometry**.
- **Shader kaca:** Transparent + Glossy (Roughness 0.04) → Mix Shader, Factor dari **Layer Weight > Fresnel** + 0.05.

### Pintu (mesh + shader)
- **Mesh:** Cube tipis untuk daun pintu, balok untuk kusen dan palang silang, lalu gagang kecil. Gabungkan dengan Ctrl+J.
- **Kayu:** Texture Coordinate (Object) → Mapping (0.71) → gambar papan kayu → Mix **Multiply** cokelat → Base Color.
- **Kesan kusam:** Noise (Scale 1.5) → Map Range → Factor Mix ke cokelat gelap.
- **Gagang:** Metallic 1, warna kuningan.

### Rumah dan atap (Geometry Nodes)
- **Input:** Lebar, Tinggi, Dinding, Atap.
- **Dinding:** Cube (Lebar × 4 × Tinggi), naik setengah Tinggi.
- **Segitiga samping atap:** Cylinder **3 sisi**, direbahkan, sepanjang Lebar.
- **Papan atap:** Cube tipis, miring 0.46 rad (±26°).
- **Satu jalur genteng:** Curve Line miring → Curve to Mesh, profil Curve Circle 0.05.
- **Ulangi genteng:** Mesh Line berjarak 0.24, Count = (Lebar + 0.3) ÷ 0.24, dibulatkan ke bawah + 1 → Instance on Points.
- **Sisi belakang:** Transform, putar 180° di Z.
- **Bubungan:** Cylinder mendatar di puncak.
- **Isi:** grup Jendela, pintu, AC, dan pot (lewat **Object Info**). Posisinya dikali Lebar supaya ikut bergeser.
- **Shader atap:** warna → Mix dengan Noise dan **Ambient Occlusion** supaya sela-selanya gelap.

### Gedung bertingkat (Geometry Nodes)
- **Input:** Lebar, Tinggi, Kedalaman, Kolom, Lantai, Balkon, Seed, Dinding, Tenda.
- **Dinding:** Cube + tepi atap + garis beton.
- **Titik jendela:** Mesh Line sebanyak Kolom → Instance on Points di Mesh Line sebanyak Lantai → **Realize Instances**.
- **Jendela dan AC:** Instance on Points. AC muncul acak 45% lewat **Random Value** (Boolean).
- **Balkon:** Curve Line jadi teralis, diulang, lalu dipasang di lantai ganjil.
- **Jemuran:** 4 warna kain, dipilih acak dengan **Pick Instance**.
- **Lantai toko:** jendela besar, pintu, tenda.
- **Atap datar:** antena, tangki air, talang.
- **Shader bata:** seperti kayu pintu, gambarnya diganti bata.

### Pohon sakura (Geometry Nodes)
- **Satu batang:** Curve Line → Resample (5) → Set Position + Random Value supaya bengkok → Set Curve Radius (mengecil ke ujung) → Curve to Mesh.
- **Percabangan:** dijadikan grup **Cabang**, lalu dipakai 4 kali: batang (2 anak) → cabang besar (3) → cabang kecil (2) → ranting (1).
- **Gumpalan bunga:** Ico Sphere di tiap ujung ranting. Ini hanya cetakan, tidak ikut tampil.
- **Sebar:** **Distribute Points on Faces**, Density = Bunga ÷ luas permukaan.
- **Kelopak:** Instance on Points, rotasi acak, ukuran 0.049–0.094.
- **Shader:** angka acak `rnd` (**Store Named Attribute**) → node **Attribute** → Mix dua warna pink → Principled + **Translucent** (0.4).

---

## 4. Konsep modelling, UV, dan shader

**Apa itu Geometry Nodes?**
Cara membentuk model dengan rangkaian node, bukan mengedit titik satu per satu. Bentuknya bisa diubah lewat angka, misalnya jumlah lantai.

**Kenapa memakai cara prosedural?**
Satu node bisa menghasilkan banyak bangunan berbeda. Mengubah lebar rumah otomatis menambah jumlah genteng dan menggeser jendela.

**Apa fungsi Seed?**
Angka awal untuk hasil acak. Seed berbeda menghasilkan bentuk berbeda, sedangkan seed yang sama selalu memberi hasil yang sama.

**Apa itu Instance, dan kenapa dipakai?**
Salinan yang memakai data mesh yang sama, jadi lebih hemat memori. Dipakai untuk genteng, jendela, dan kelopak. **Realize Instances** mengubahnya menjadi mesh asli.

**Kenapa slot material rumah tidak berpengaruh saat diganti?**
Materialnya dipasang di dalam Geometry Nodes dengan **Set Material**. Untuk menggantinya, ubah input **Dinding** atau **Atap** di tab Modifiers.

**Apa beda material, tekstur, dan shader?**
Tekstur adalah gambar. Shader menghitung bagaimana permukaan bereaksi terhadap cahaya. Material adalah shader beserta tekstur dan pengaturannya yang dipasang ke objek.

**Apa itu UV?**
Peta 2D dari permukaan 3D, seperti kardus yang dibuka menjadi lembaran. UV menentukan bagian gambar mana yang menempel di tiap sisi.

**Kenapa sebagian shader memakai koordinat Object, bukan UV?**
Tekstur menempel berdasarkan posisi benda, jadi ukuran bata tetap sama walau bangunannya dilebarkan. UV baru diperlukan saat bake.

**Apa itu PBR?**
Material yang meniru sifat fisik permukaan, terutama lewat Base Color, Roughness (kasar atau halus), dan Metallic (logam atau bukan).

**Kenapa memakai Ambient Occlusion?**
Untuk menggelapkan sela dan sudut, sehingga permukaan tampak kusam alami dan tidak seperti plastik.

---

## 5. Rigging dan animasi

**Bagaimana karakter di-rig dengan Mixamo?**
1. **Blender:** karakter berpose A (lengan terbuka ±45°), Ctrl+A > All Transforms, lalu ekspor FBX.
2. **Mixamo:** Upload Character > letakkan penanda di dagu, pergelangan, siku, lutut, dan selangkangan. Mixamo membuat tulang dan bobotnya.
3. **Unduh:** pilih gerakan > Download > FBX, With Skin.
4. **Impor:** Blender > File > Import > FBX.
5. **Gerakan tambahan:** impor FBX lainnya, simpan action-nya dengan ikon perisai, lalu hapus rangka duplikatnya. Tulangnya sama, jadi action bisa dipakai di rangka pertama.
6. **Ganti gerakan:** Dope Sheet > **Action Editor**.
7. **Ke Unity:** ekspor FBX dengan animasi, lalu atur Rig **Generic** dan Animator.

**Apa itu rigging dan weight painting?**
Rigging adalah memasang rangka tulang ke model. Bobot (*weight*) menentukan seberapa kuat tiap tulang menarik bagian kulit di sekitarnya.

**Kenapa pose A?**
Lengan terpisah dari badan, sehingga bobot lengan tidak tercampur dengan jaket. Pada model kami, lengan yang menempel ke jaket dipisahkan dulu lewat skrip.

**Kenapa kucing tidak memakai Mixamo?**
Auto-rigger Mixamo dibuat untuk karakter berkaki dua. Rangka kucing berisi 20 tulang, dihitung skrip dari animasi bawaan model Sketchfab.

**Berapa animasinya?**
Di file Blender ada 14 gerakan karakter (25 tulang) dan 6 gerakan kucing: Diam, Duduk, Jalan, Lari, Makan, Tidur.

**Kenapa Rig Generic, bukan Humanoid?**
Humanoid berguna untuk memindahkan animasi antar-karakter manusia. Gerakan kami sudah dibuat untuk rangka yang sama, dan kucing bukan manusia.

**Bagaimana supaya kaki tidak terlihat meluncur?**
Kecepatan animasi disesuaikan dengan kecepatan gerak: laju pemain dibagi laju asli klipnya.

**Bagaimana perpindahan animasi dibuat halus?**
Dengan **CrossFade**: klip lama dan baru dicampur, umumnya sekitar 0.25–0.35 detik.

---

## 6. Memindahkan aset dari Blender ke Unity

> **Model → UV → Bake tekstur → Ekspor FBX → Impor ke Unity → Pasang material → Masuk ke scene**

Contoh manual dengan traffic cone:
1. **Blender:** Ctrl+A > Rotation & Scale.
2. **File > Export > FBX:** Selected Objects, Object Types **Mesh**, Apply Scalings **FBX All**, Bake Animation mati untuk benda diam.
3. **Unity:** masukkan FBX dan PNG ke folder `Assets`.
4. **Inspector > Model:** aktifkan **Bake Axis Conversion** > Apply.
5. **Material:** Create > Material, isi **Base Map** dengan tekstur hasil bake.
6. **Scene:** seret model, pasang material, lalu tambahkan **Mesh Collider** (Convex) dan **Rigidbody**.

**Apakah semua aset dipindahkan manual?**
Tidak. Bake dan ekspor memakai skrip Python. Aturan impor ada di `Impor.cs`, dan adegan dirakit oleh `Rakit.cs`. Prinsipnya sama dengan langkah manual.

**Kenapa FBX?**
FBX membawa mesh, UV, rangka, dan animasi sekaligus, serta didukung langsung oleh Unity.

**Apa itu bake?**
Menyimpan hasil shader menjadi gambar. Unity tinggal membaca gambarnya tanpa perlu menghitung node Blender.

---

## 7. Kendala Blender ke Unity

Kendala utamanya: **Unity tidak membaca node Blender**, baik shader maupun Geometry Nodes. FBX hanya membawa bentuk, UV, rangka, dan animasi.

### Yang ditangani di proyek ini

| Kendala | Penyebab | Solusi |
|---|---|---|
| **Warna dan tekstur hilang** | Node shader (Noise, Color Ramp, Mix) tidak ikut di FBX | Di-**bake** jadi gambar `_warna.png`, lalu dipasang di Base Map material URP |
| **Bangunan dan pohon tidak bisa diatur lagi** | Geometry Nodes tidak ikut ke Unity | Diubah jadi mesh biasa. Untuk mengganti jumlah lantai, ubah di Blender lalu ekspor ulang |
| **Arah model berbeda** | Sumbu atas Blender itu Z, sedangkan Unity Y | **Bake Axis Conversion** untuk benda diam |
| **Ukuran bisa berbeda** | Satuan FBX berbeda, misalnya rangka Mixamo berskala 0.01 | Apply Scale, lalu ekspor dengan **FBX All** |
| **Bagian menyala tidak ikut** | Efek menyala dibuat di node Blender | Di-bake terpisah jadi `_nyala.png`, lalu dipasang di Emission |
| **Benda bisa ditembus** | FBX tidak membawa pengaturan fisika | Tambah **Collider**, dan **Rigidbody** untuk benda yang bisa jatuh |
| **Animasi tidak otomatis jalan** | Unity menerima klipnya, tapi tidak tahu kapan memutarnya | Rig **Generic**, Loop Time aktif, lalu diatur di **Animator** |
| **Sebagian bangunan melayang** | Tinggi alasnya tidak sama dengan jalan | Diturunkan otomatis saat adegan dirakit |

### Masalah umum yang bisa muncul saat demo
Ini masalah umum Blender ke Unity, bukan daftar pengalaman kami.
- **Material pink:** shader tidak cocok dengan URP. Ganti ke **Universal Render Pipeline > Lit**.
- **Permukaan terlihat bolong:** arah normal terbalik. Di Blender, masuk Edit Mode, tekan A, lalu **Shift+N**.
- **Tekstur berantakan:** UV belum dibuat atau bertumpuk. Rapikan sebelum bake.
- **Kaca tidak tembus pandang:** ubah **Surface Type** ke **Transparent**.
- **Game berat:** poligon terlalu banyak. Kelopak sakura paling rawan karena jumlahnya ribuan per pohon.

### Versi singkat
- Shader dan Geometry Nodes tidak terbaca Unity → di-bake jadi tekstur dan diubah jadi mesh
- Sumbu dan skala berbeda → Bake Axis Conversion dan Apply Scale
- Collider, fisika, dan kontrol animasi tidak ikut → diatur ulang di Unity

> *"Kendala terbesarnya, tampilan di Blender tidak otomatis sama di Unity. Shader kami berupa node, jadi harus di-bake menjadi gambar dulu. Risikonya, setiap ada perubahan di Blender, kami harus bake dan ekspor ulang."*

---

## 8. Particle, cahaya, dan fisika di Unity

**Particle apa saja yang dipakai?**
Kelopak sakura yang jatuh terus-menerus, dan debu saat kucing kabur atau pemain mendarat.

| Pengaturan | Kelopak | Debu kucing |
|---|---|---|
| Emission | 30 per detik | Burst 14 |
| Lifetime | 7 detik | 0.7 detik |
| Shape | Box 60 × 16 × 1, tinggi 7.5 m | Hemisphere 0.1 |
| Khusus | Gravity 0.035, Noise 0.45, berputar | memudar lewat Color over Lifetime |

**Kenapa kelopaknya tampak melayang?**
Gravitasinya kecil dan modul **Noise** membelokkan arahnya secara acak.

**Bagaimana pencahayaannya?**
Satu Directional Light hangat sebagai matahari dengan bayangan lembut, warna ambient, dan kabut. Ditambah Bloom, Tonemapping, Color Adjustments, dan Vignette.

**Apa beda Collider dan Rigidbody?**
Collider adalah bentuk untuk tabrakan. Rigidbody membuat benda punya massa dan terpengaruh gravitasi.

**Benda apa yang memakai fisika?**
Kardus (massa 0.8), kaleng (0.15), dan traffic cone (1.2) bisa didorong. Bangunan hanya memakai collider karena tidak bergerak.

**Apakah kardus di game sama dengan yang di Blender?**
Tampilannya sama-sama kardus, tetapi yang bisa didorong di game adalah kubus Unity dengan tekstur `kardus.png`, supaya tabrakannya ringan.

**Kenapa pemain tidak memakai Rigidbody?**
Pemain memakai **CharacterController**, supaya geraknya mudah dikendalikan dan bisa naik trotoar. Dorongan ke kardus ditambahkan lewat kode.

**Bagaimana kamera tidak menembus tembok?**
Kode memakai **SphereCast** dari kepala ke kamera. Kalau ada dinding, kameranya maju dengan halus.

**Kenapa pemain tidak bisa keluar dari kota?**
Ada dinding tak terlihat (Box Collider) di tepi area. Kotanya disalin ke luar batas dan tertutup kabut, sehingga ujungnya tidak terlihat.

---

## 9. AI kucing dan alur game

**Apakah kucingnya memakai AI seperti ChatGPT?**
Tidak. Kucing memakai **state machine**, yaitu aturan perpindahan keadaan yang ditulis di `Kucing.cs`. Tidak ada machine learning.

**Apa saja keadaannya?**
Tidur → Mendekat → Makan → Pergi atau Kabur → Percaya → Jinak.

**Bagaimana kucing mencari jalan?**
Dengan **NavMesh**: Unity memetakan area yang bisa dilewati, lalu NavMeshAgent mencari rutenya.

**Bagaimana kucing tahu ada umpan?**
Kode menghitung panjang rute dari kucing ke umpan. Kalau kurang dari 18 meter, kucing dianggap menciumnya.

**Kapan kucing kabur?**
- Saat pemain berlari atau melompat dalam jarak 8 meter.
- Saat pemain terlalu dekat. Batasnya makin longgar setiap kucing makin percaya.
- Gangguannya harus berlangsung lebih dari 0.3 detik, supaya salah pencet sebentar tidak langsung menggagalkan.

**Apa yang acak di setiap permainan?**
Makanan kesukaan kucing (ikan, susu, atau onigiri), tempat tidurnya, dan arah kaburnya. Kucing juga pindah sendiri setelah 25–55 detik.

**Apa yang terjadi kalau umpannya salah?**
Kucing mengendus lalu pergi, dan umpannya habis. Karena itu petunjuk di jalan perlu diperiksa dulu.

**Bagaimana kalau pemain kehabisan uang?**
Koin muncul lagi setelah 45 detik. Satu koin bernilai ¥100, sama dengan harga satu umpan.

**Bagaimana kalau pemain bingung?**
Tujuan tampil di kiri atas. Tombol **H** menampilkan panah ke langkah berikutnya selama 5 detik.

---

## 10. Pertanyaan penutup

**Apa kekurangan game ini?**
- Hanya ada satu area dan satu kucing.
- Perubahan bentuk bangunan harus dilakukan di Blender, lalu di-bake dan diekspor ulang.
- Exe yang disediakan hanya untuk Windows 64-bit.

**Kalau ada waktu lebih, apa yang akan dikembangkan?**
Area baru, kucing dengan sifat berbeda, siklus siang dan malam, serta interior bangunan lain.

**Apa pelajaran terpentingnya?**
Aset harus direncanakan sejak awal untuk game engine. Model yang bagus di Blender belum tentu langsung bisa dipakai di Unity.

**Bisa tunjukkan proses pembuatannya?**
Buka `Blender/aset_sederhana.blend`, pilih **Rumah hijau**, lalu ubah **Lebar** di tab Modifiers. Genteng, jendela, dan pintunya ikut menyesuaikan.

**Perangkat lunak apa yang dipakai?**
Blender 4.4, Unity 6000.6.10f1 (URP), Python, Mixamo, dan Hunyuan 3D.
