# Simulasi TransJakarta Terpadu

Proyek UAS Struktur Data yang menggabungkan hasil kerja Kelompok 1, 2, dan 3 menjadi satu aplikasi simulasi TransJakarta berbasis terminal.

## Deskripsi

Aplikasi menyimulasikan hubungan antara koridor dan halte, pergerakan bus, antrean penumpang, transaksi kartu, pencarian transit, serta jadwal armada. Data rute yang dibaca dari `kel1/data/routes.json` menjadi sumber bersama bagi modul-modul tersebut.

## Struktur data

| Struktur data | Penerapan pada proyek |
|---|---|
| Doubly Linked List (DLL) | Menyimpan urutan halte per arah dan mendukung perpindahan bus |
| Queue (FIFO) | Mengatur antrean penumpang di halte dan urutan naik bus |
| Stack (LIFO) | Mencatat transaksi dan mendukung Undo transaksi terakhir yang masih menunggu |
| Tree | Mengelompokkan zona dan koridor |
| Breadth First Search (BFS) | Mencari hubungan atau pilihan transit melalui halte yang sama |
| Min-Heap | Mengurutkan bus berdasarkan perkiraan waktu tiba |

## Fitur

- Melihat Tree zona, katalog rute dan halte, serta peta rute dinamis
- Dispatch bus, menjalankan STEP, reverse arah di terminal, dan mendeteksi konflik
- Membuat kartu, top-up, tap-in, transit, turun, serta pembayaran
- Memproses antrean FIFO dan menampilkan manifest bus
- Membatalkan transaksi tap-in terakhir yang masih menunggu di antrean
- Melihat jadwal ETA, event log, dan riwayat transaksi
- Mencari koridor atau jalur transit dengan BFS
- Melaporkan keterlambatan bus

## Persyaratan

- Python 3.10 atau lebih baru
- Tidak membutuhkan instalasi paket eksternal; aplikasi menggunakan pustaka standar Python

## Menjalankan program

Buka terminal pada folder utama proyek, yaitu folder yang berisi `main.py`, kemudian jalankan:

```bash
python main.py
```

Pada Windows, perintah ini juga dapat digunakan:

```powershell
py main.py
```

Aplikasi menampilkan menu utama di terminal. Masukkan nomor menu untuk memilih fitur dan pilih `0` untuk keluar.

## Alur penggunaan singkat

1. Pilih menu `2` untuk melihat daftar koridor, halte, dan kode arah.
2. Pilih menu `7`, lalu `K` untuk membuat kartu. Saldo awal minimal Rp10.000.
3. Pilih menu `8` untuk tap-in dengan nomor kartu, kode rute berarah seperti `1-F`, dan halte asal.
4. Pilih menu `3` untuk dispatch bus menggunakan kode koridor dasar seperti `1` serta arah `forward` atau `backward`.
5. Pilih menu `4` untuk menjalankan satu STEP. Bus bergerak satu halte jika tidak tertahan konflik atau delay.
6. Pilih menu `13` untuk melihat jadwal. `Sisa` menunjukkan menit menuju tujuan, sedangkan `ETA` menunjukkan perkiraan jam tiba.
7. Pilih menu `9` untuk menurunkan penumpang dari bus dan memproses pembayaran.

Menu `11` menampilkan antrean halte serta manifest bus. Menu `16` menampilkan event log dan menu `17` menampilkan riwayat transaksi.

## Keterangan ETA dan asumsi simulasi

ETA adalah estimasi model simulasi, bukan jadwal operasional. Sistem menghitung satu halte tersisa sebagai satu menit dan menambahkan delay yang belum dilewati. Karena waktu simulasi maju bersamaan dengan berkurangnya halte tersisa, jam ETA absolut bisa tetap sama ketika bus berjalan sesuai rencana. Kolom `Sisa` menampilkan hitung mundur menitnya.

Kapasitas bus enam penumpang, kapasitas antrean halte delapan orang, serta tarif dalam program adalah parameter simulasi. Semua rute dalam `kel1/data/routes.json` masih berstatus `pending_verification`, sehingga data perlu diverifikasi sebelum dianggap mewakili layanan aktual.

## Struktur folder

```text
.
├── main.py
├── integrated_simulation.py
├── kel1/                         # Rute, halte, DLL, armada, peta
├── kel2/                         # Kartu, tiket, Queue, Stack, transaksi
└── kel3/                         # Tree, BFS, Min-Heap, jadwal
```
