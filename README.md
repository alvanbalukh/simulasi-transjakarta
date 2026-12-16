# Simulasi TransJakarta Terpadu

Proyek UAS Struktur Data yang menggabungkan hasil kerja Kelompok 1, 2, dan 3 menjadi satu program simulasi TransJakarta berbasis terminal.

## Tentang proyek

Program menggabungkan katalog koridor dan halte, pergerakan armada, layanan penumpang, serta pencarian jaringan. Data rute dibaca dari `kel1/data/routes.json` dan dipakai bersama oleh modul armada, tiket, Tree, BFS, dan jadwal.

### Struktur data yang digunakan

| Bagian | Struktur data | Kegunaan |
|---|---|---|
| Kelompok 1 | Doubly Linked List | Menyimpan urutan halte dua arah dan menggerakkan bus |
| Kelompok 2 | Queue (FIFO) | Mengatur antrean penumpang di halte |
| Kelompok 2 | Stack (LIFO) | Menyimpan riwayat transaksi dan mendukung Undo transaksi terakhir yang masih menunggu |
| Kelompok 3 | Tree | Mengelompokkan zona dan koridor |
| Kelompok 3 | BFS | Mencari koneksi/transit antarkoridor melalui halte yang sama |
| Kelompok 3 | Min-Heap | Mengurutkan bus menurut perkiraan jam tiba |

### Fitur program

- Melihat Tree zona, katalog rute, halte, dan peta rute
- Dispatch bus, menjalankan STEP, membalik arah di terminal, dan mendeteksi konflik
- Membuat kartu, top-up, tap-in, transit, turun, serta pembayaran
- Memproses antrean FIFO dan melihat manifest bus
- Meng-Undo transaksi terakhir yang masih berada di antrean
- Melihat event log dan riwayat transaksi
- Mencari koridor/transit menggunakan BFS dan melihat jadwal ETA dengan Min-Heap
- Mencatat keterlambatan bus

## Persyaratan

- Python 3.10 atau lebih baru
- Tidak memerlukan paket eksternal. Program menggunakan pustaka standar Python.

## Cara menjalankan

Jalankan dari folder utama repository, yaitu folder yang berisi `main.py` dan folder kelompok:

```bash
python main.py
```

Pada Windows, perintah berikut juga dapat digunakan:

```powershell
py main.py
```

Pilih nomor menu yang ditampilkan di terminal. Pilih `0` untuk keluar.

## Alur demo singkat

1. Pilih menu `2` untuk mencari koridor, halte, dan kode arah.
2. Pilih menu `7`, lalu `K` untuk membuat kartu. Saldo awal minimal Rp10.000.
3. Pilih menu `8` untuk tap-in. Masukkan nomor kartu lengkap, alias arah seperti `1-F`, dan halte asal.
4. Pilih menu `3` untuk dispatch. Masukkan ID bus, kode koridor dasar seperti `1`, dan arah `forward` atau `backward`.
5. Pilih menu `4` untuk menjalankan satu STEP. Bus bergerak satu halte jika tidak tertahan delay atau konflik.
6. Pilih menu `13` untuk jadwal. Kolom `Sisa` adalah hitung mundur menit, sedangkan `ETA` adalah perkiraan jam tiba.
7. Pilih menu `9` untuk menurunkan penumpang dan membayar tarif.

Menu `11` menampilkan antrean dan manifest bus. Menu `16` menampilkan event log. Menu `17` menampilkan riwayat transaksi.

## Catatan tentang ETA dan data

ETA merupakan estimasi dalam model simulasi, bukan waktu perjalanan resmi. Program menghitung satu halte tersisa sebagai satu menit dan menambahkan delay yang masih tertunda. Karena waktu simulasi maju bersamaan dengan berkurangnya halte tersisa, jam ETA absolut dapat tetap sama saat bus berjalan sesuai rencana. Kolom `Sisa` menunjukkan hitung mundurnya. Data pada `kel1/data/routes.json` berstatus `pending_verification`, sehingga rute dan halte perlu diverifikasi sebelum dianggap mewakili layanan aktual.

Tarif, kapasitas bus enam penumpang, dan kapasitas antrean delapan orang adalah parameter program untuk demonstrasi.

## Struktur repository

```text
.
├── main.py                       # Pintu masuk program
├── integrated_simulation.py      # Integrasi tiga kelompok dan menu aplikasi
├── kel1/                         # Rute, halte, DLL, armada, peta
├── kel2/                         # Kartu, tiket, Queue, Stack, transaksi
├── kel3/                         # Tree, BFS, Min-Heap, jadwal
├── PANDUAN_INTEGRASI.md          # Catatan desain integrasi
├── PANDUAN_PENGGUNA.md           # Panduan fitur
├── PANDUAN_MENJALANKAN.md        # Langkah menjalankan dan demo
└── NASKAH_PRESENTASI.md          # Naskah pendamping presentasi
```

## Kontribusi dan alur unggah GitHub

Repository ini dikerjakan oleh 17 anggota dari tiga kelompok. Agar pekerjaan tiap anggota tercatat melalui akun GitHub masing-masing, gunakan branch dan Pull Request (PR):

1. Pemilik repository membuat repository GitHub dan mengunggah `README.md` serta `.gitignore` sebagai commit awal.
2. Pemilik mengundang 16 anggota lain sebagai collaborator.
3. Setiap anggota mengambil branch terbaru, membuat branch dengan nama yang menjelaskan tugasnya, lalu mengunggah file yang memang menjadi tanggung jawabnya.
4. Setiap anggota membuat commit dengan akun dan email GitHub miliknya sendiri, lalu membuka PR ke `main`.
5. Pemilik/peninjau memeriksa PR dan menggabungkannya setelah sesuai.
6. Setelah folder `kel1`, `kel2`, dan `kel3` masuk, pemilik mengunggah `main.py`, `integrated_simulation.py`, dan dokumentasi integrasi yang menjadi bagian integrasi.
7. Setelah semua folder dan file terkumpul, jalankan program dari root repository dan periksa alur demo.

**Penting:** jika seluruh proyek diunggah oleh pemilik dalam satu commit awal, GitHub akan mengaitkan commit unggahan itu dengan pemilik akun. Menambahkan anggota sebagai collaborator saja tidak membuat mereka tercatat sebagai kontributor. Tiap orang perlu membuat commit sendiri, memakai email yang terhubung ke akun GitHub, dan perubahan perlu masuk ke branch default (umumnya `main`) agar terlihat di halaman kontribusi proyek. Mengunggah ulang file yang sama hanya untuk membuat commit tambahan tidak disarankan; bagi file berdasarkan kepemilikan kerja yang nyata.

### Format nama branch

```text
kelompok-1/nama-tugas
kelompok-2/nama-tugas
kelompok-3/nama-tugas
integrasi/nama-tugas
```

### Contoh pesan commit

```text
Kelompok 1: rapikan validasi data halte
Kelompok 2: perbaiki penanganan antrean tiket
Kelompok 3: tambahkan pencarian koridor BFS
Integrasi: hubungkan posisi bus dengan antrean halte
Dokumentasi: tambahkan panduan demo
```

Untuk langkah GitHub pemilik repository dan anggota, lihat bagian **Langkah push ke GitHub** di bawah.

## Langkah push ke GitHub

### A. Pemilik repository: buat repository dan push awal

Buat repository baru di GitHub. Jika ingin memakai alur kontribusi di atas, buat repository kosong tanpa mencentang opsi untuk membuat README, `.gitignore`, atau license di GitHub. Tambahkan README dan `.gitignore` dari komputer agar tidak muncul konflik awal.

Buka PowerShell di folder proyek. Buat `.gitignore` jika belum tersedia, lalu isi dengan:

```gitignore
__pycache__/
*.py[cod]
.venv/
venv/
.env
.vscode/
.idea/
.DS_Store
Thumbs.db
```

Inisialisasi Git dan push commit awal:

```powershell
git init -b main
git add README.md .gitignore
git commit -m "Dokumentasi awal proyek simulasi TransJakarta"
git remote add origin https://github.com/USERNAME/NAMA-REPOSITORY.git
git push -u origin main
```

Ganti `USERNAME` dan `NAMA-REPOSITORY` dengan alamat repository GitHub Anda. Jika Git meminta identitas, atur sekali dengan nama dan email yang terhubung ke akun GitHub:

```powershell
git config --global user.name "Nama Anda"
git config --global user.email "EMAIL_GITHUB_ANDA"
```

Lalu buka **Settings → Collaborators** pada repository dan undang 16 anggota menggunakan username atau email GitHub mereka. Minta mereka menerima undangan.

### B. Anda sebagai anggota Kelompok 1: unggah bagian Kelompok 1

Setelah commit awal berada di GitHub, buat branch Kelompok 1 dan unggah folder yang menjadi tanggung jawab Kelompok 1. Karena komputer Anda sudah menyimpan seluruh proyek, file kelompok lain mungkin terlihat sebagai file belum terlacak; jangan masukkan semuanya ke PR Kelompok 1.

```powershell
git switch main
git pull origin main
git switch -c kelompok-1/unggah-modul
```

Untuk menjaga atribusi anggota lain, stage **hanya file yang memang Anda
kerjakan sendiri**. Ganti contoh path di bawah dengan file Kelompok 1 milik
Anda. Hindari `git add kel1/` jika seluruh folder berisi pekerjaan anggota
lain juga.

```powershell
git add kel1/path/file-yang-anda-kerjakan.py
git commit -m "Kelompok 1: unggah rute dan modul armada"
git push -u origin kelompok-1/unggah-modul
```

Di GitHub, buka PR dari `kelompok-1/unggah-modul` ke `main`. Minta satu anggota meninjau, lalu merge setelah disetujui. Anggota Kelompok 1 lain mengunggah file yang menjadi tanggung jawab masing-masing lewat branch dan PR sendiri. Tentukan pembagian file terlebih dahulu agar satu file tidak diunggah oleh dua orang. Jangan mengklaim pekerjaan orang lain sebagai commit Anda.

### C. Anggota kelompok lain mengunggah bagiannya

Setiap anggota melakukan clone satu kali, lalu membuat branch khusus:

```powershell
git clone https://github.com/USERNAME/NAMA-REPOSITORY.git
cd NAMA-REPOSITORY
git switch -c kelompok-2/unggah-modul
```

Salin file yang menjadi tanggung jawabnya ke folder `kel2/` atau `kel3/`, kemudian:

```powershell
git add kel2/
git commit -m "Kelompok 2: unggah modul tiket"
git push -u origin kelompok-2/unggah-modul
```

Anggota Kelompok 3 menggunakan folder `kel3/` dan nama branch `kelompok-3/unggah-modul`. Bila beberapa anggota berada dalam kelompok yang sama, pecah unggahan berdasarkan file atau modul yang benar-benar dikerjakan masing-masing. Jangan semua orang mengunggah ulang seluruh folder yang sama.

### D. Anda sebagai pemilik: unggah integrasi setelah modul masuk

Folder Kelompok 2 dan 3 pada salinan proyek awal Anda masih berupa file lokal
belum terlacak. Setelah folder bernama sama masuk dari PR anggota lain, lakukan
integrasi di clone baru yang bersih agar Git tidak menemukan file lokal yang
bertabrakan.

```powershell
cd ..
git clone https://github.com/USERNAME/NAMA-REPOSITORY.git simulasi-transjakarta-integrasi
cd simulasi-transjakarta-integrasi
git switch -c integrasi/simulator-terpadu
```

Salin file integrasi dari folder proyek awal ke clone baru. Ganti nilai `$sumber`
dengan path lengkap folder proyek awal Anda:

```powershell
$sumber = "D:\Kuliah\Ilkom\S3\Struktur Data\Proyek uas"
Copy-Item "$sumber\main.py" .
Copy-Item "$sumber\integrated_simulation.py" .
Copy-Item "$sumber\PANDUAN_INTEGRASI.md" .
Copy-Item "$sumber\PANDUAN_PENGGUNA.md" .
Copy-Item "$sumber\PANDUAN_MENJALANKAN.md" .
Copy-Item "$sumber\NASKAH_PRESENTASI.md" .
```

Lalu commit, push, dan buka PR:

```powershell
git add main.py integrated_simulation.py PANDUAN_INTEGRASI.md PANDUAN_PENGGUNA.md PANDUAN_MENJALANKAN.md NASKAH_PRESENTASI.md
git commit -m "Integrasi: satukan modul simulasi TransJakarta"
git push -u origin integrasi/simulator-terpadu
```

Buka PR ke `main`, tinjau, lalu merge. Setelah merge, pastikan seluruh struktur proyek lengkap. Untuk mengunggah file PDF tugas atau arsip, tambahkan secara eksplisit hanya bila memang diminta dosen dan ukuran/isinya sesuai.

### E. Sinkronkan dan jalankan proyek final

Clone ulang atau perbarui repository setelah semua PR masuk:

```powershell
git switch main
git pull origin main
python main.py
```

Jika Python di Windows dipanggil dengan launcher `py`, gunakan:

```powershell
py main.py
```

Periksa bahwa folder `kel1`, `kel2`, dan `kel3` berada di sebelah `main.py`, bukan tersarang satu tingkat lebih dalam. Jalankan alur demo singkat di atas sebelum menandai versi final.

## Lisensi

Belum ada lisensi open-source yang ditetapkan. Tambahkan file `LICENSE` hanya setelah kelompok menyepakati lisensi yang akan digunakan.
