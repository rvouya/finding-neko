# Finding Neko (ネコ探し)

Game detektif 3D: cari kucing calico gendut yang hilang di sebuah jalan di Jepang, lalu dapatkan kepercayaannya.
Final Project mata kuliah **3D Modelling**, Institut Teknologi Sepuluh Nopember. Opsi 1: Aplikasi Interaktif 3D.

**Anggota kelompok:**
- Kayla Riza Putri Irjayanto (5054241028)
- Jylan Annisa Mumtaza Syidana (5054241031)
- Ahmad Naufal Farras (5054241038)

![Menu](Dokumen/menu.jpg)

| Petunjuk | Toko | Memasang umpan |
|---|---|---|
| ![](Dokumen/petunjuk.jpg) | ![](Dokumen/toko.jpg) | ![](Dokumen/umpan.jpg) |

## Main

Unduh `FindingNeko.zip` di halaman **Releases**, ekstrak, lalu buka `FindingNeko.exe` (Windows 64-bit).

1. Kumpulkan koin dan periksa petunjuk untuk menebak letak kucing dan makanan kesukaannya.
2. Beli umpan di Lawson: ikan, susu, atau onigiri. Kesukaannya acak setiap permainan.
3. Pasang umpan di dekat kucing, lalu jaga jarak. Jangan lari.
4. Tiga kali berhasil, dia percaya padamu.

| Tombol | Guna |
|---|---|
| WASD / Mouse | jalan / lihat |
| Shift / Ctrl | lari / mengendap |
| Spasi | lompat (kucing di dekatmu bisa kaget) |
| E | periksa, belanja, ambil umpan |
| F | pasang umpan |
| H | panah petunjuk arah |
| V | ganti sudut pandang orang ketiga dan pertama |
| Esc | jeda dan catatan petunjuk |

## Yang diterapkan

- **AI sederhana:** kucing berpindah keadaan (tidur, mendekat, makan, kabur, percaya) dan mencari jalan dengan NavMesh. `Assets/Skrip/Kucing.cs`
- **Rigging dan animasi:** tokoh dirangka dengan Mixamo, kucing dirangka dan dianimasikan lewat skrip Blender.
- **Physics:** kardus dan kaleng bisa didorong. `Assets/Skrip/Pemain.cs`
- **Particle:** kelopak sakura dan debu.
- **Procedural:** kota, isi toko, adegan Unity, gambar antarmuka, dan suara dibuat lewat skrip.

## Buka proyeknya

Perlu [Git LFS](https://git-lfs.com) sebelum clone, karena berkas `.blend` besar. Unity **6000.6.10f1** (URP), Blender **4.4**.

- Buka folder ini lewat Unity Hub, lalu buka `Assets/Adegan/Main.unity`.
- Menu **Neko > Buat exe** membuat game ke `Build/FindingNeko`.

| Folder | Isi |
|---|---|
| `Assets/Skrip` | kode game |
| `Assets/Editor` | perakit adegan, pembuat exe, uji otomatis |
| `Assets/Model`, `Gambar`, `Suara` | aset |
| `Blender` | `jalan_jepang_v3.blend` (kota), `tokoh_rig.blend` (tokoh berangka) |
| `Blender/skrip` | skrip Python pembuat dan pengekspor model |
| `Alat` | pembuat gambar dan suara, serta skrip bantu |

`Blender/skrip` dan `Alat` disalin dari komputer pengembangan dan memakai alamat folder di sana, jadi perlu disesuaikan sebelum dijalankan di komputer lain.

## Sumber dan kredit

- Model kucing: ["Munchkin Cat"](https://sketchfab.com) oleh Nyilonelycompany (Sketchfab), [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). Diubah: dirangka dan dianimasikan ulang.
- Gerakan dan rangka tokoh: [Mixamo](https://www.mixamo.com) (Adobe).
- Model tokoh dibuat dengan bantuan Hunyuan 3D.
- Kode dan skrip pembuat model dikerjakan dengan bantuan AI (Claude Code).
- Nama dan logo Lawson milik pemiliknya, dipakai untuk tugas kuliah nonkomersial.

Jangan jadikan repo ini publik tanpa mengeluarkan `tokoh.fbx` dan `tokoh_rig.blend`: gerakan Mixamo tidak boleh dibagikan sebagai berkas terpisah.
