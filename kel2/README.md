# Proyek UAS Struktur Data - TIM 2 (Queue & Stack) - Studi Kasus TransJakarta

Modul antrean halte (Queue) dan riwayat transaksi kartu (Stack + Undo).
Semua struktur data dibuat **manual** dengan pointer `next` (tanpa deque/queue/stack bawaan).

## Cara menjalankan
    python main.py                                  # maksimalkan terminal (min 100x50)
    python -m unittest discover -s tests -t .       # jalankan pengujian

## Sistem tiket (kartu prabayar, satu tarif per perjalanan, besarnya mengikuti jam & layanan, simulasi)
1. Beli kartu di loket [K] dengan saldo awal  ->  2. Top-up saldo [T]
3. **Tap-in** di halte ([B] / [P]): cukup pilih halte ASAL. Saldo **belum dipotong**,
   tetapi minimal harus Rp3.500. Penumpang mendapat nomor tiket dan masuk **Queue** halte.
4. Bus tiba -> dequeue FIFO sesuai sisa kapasitas, penumpang naik.
5. **[D] Turun dari Bus**: pilih nomor tiket / nomor kartu. Saldo **dipotong otomatis**:

       biaya = 1 x tarif sesuai jam tap-in/layanan (berapa pun halte yang dilewati)

   | Turun di | Biaya |
   |---|---|
   | halte ke-1 | Rp3.500 |
   | halte ke-5 | Rp3.500 |
   | halte ke-10 | Rp3.500 |

   Saldo kurang -> sistem menawarkan TOP-UP. Bila dibatalkan atau nominalnya masih
   kurang, penumpang tetap di dalam bus (nominal yang sudah di-top-up tetap masuk).
   Turun tetap dipilih manual; "otomatis" berlaku untuk pemotongan saldo.
   Jumlah halte yang dilewati hanya ditampilkan sebagai informasi, tidak memengaruhi biaya.
6. **[X] Transit** di halte bertanda `*`: tiket sama, tarif tetap Rp3.500
   (transit tidak menambah biaya), dibayar sekali saat turun/keluar dari halte.
7. [U] Undo: pop Stack dan cabut dari antrean (hanya selama masih MENUNGGU di halte
   tap-in). Tidak ada refund karena saldo belum dipotong.

### Aturan tarif (`src/ticket/tarif.py`, dipanggil dari `pembayaran.py`)
| Kondisi | Tarif |
|---|---|
| Tap-in 05.00 - 06.59 WIB (BRT/koridor) | Rp2.000 |
| Di luar jam itu (siang, malam, dini hari) | Rp3.500 |
| Trans Bandara Blok M - Soekarno Hatta (SH2) | Rp15.000 |
| Royaltrans rute standar / rute khusus (S13, S14, T21) | Rp20.000 / Rp35.000 |
| Integrasi JakLingko | total tarif reguler dalam 3 jam maks Rp10.000 |

Jam yang dipakai = jam tap-in (transit tidak mengubahnya). Halte BRT reguler tidak
dibedakan tarifnya. `tarif.py` tidak meng-import modul jalur halte (Kelompok 3), tetapi
menerima format yang sama: kode rute `1`, `2A`, `6B`, `L13E` (juga `K1`/`KORIDOR 6A`),
objek ber-atribut `.kode_rute` / `.kode` / `.id`, dan jam berupa menit sejak 00:00 atau "HH:MM".
Tarif layanan khusus diatur di tabel `LAYANAN_KHUSUS`.

Aturan: satu kartu = satu perjalanan aktif; antrean maks 8 per halte.
Logika biaya ada di `src/ticket/pembayaran.py` dan `src/ticket/tarif.py`.

## Data rute
`data/rute.json` berisi seluruh rute jalur halte Kelompok 3 (30 koridor) + SH2 (Trans Bandara).
Dibuat dengan `python tools/buat_rute_dari_kel3.py <path>/zone_tree.py data/rute.json`
(hanya membaca `RUTE_BRT`, tidak menggabungkan kode). `data/rute_demo.json` = contoh 2 koridor (K1, K6) yang dipakai tes.
Dashboard menampilkan maksimal 4 koridor (yang aktif lebih dulu). Tabel tarif semua rute:
`AturanTarif().format_tabel(list(s.rute), "06:00")`.

## Struktur data
| Struktur | File | Dipakai untuk |
|---|---|---|
| Node + DaftarTertaut | src/queue/node.py | penumpang di dalam bus (ambil_jika saat turun/transit), registrasi kartu |
| Queue (FIFO) | src/queue/queue.py | antrean halte, event log |
| HalteQueue | src/queue/halte_queue.py | 1 Queue per halte, ditempel di tiap HalteNode |
| Stack (LIFO) | src/stack/stack.py | riwayat transaksi/tiket tap-in (Undo) |

## Pointer diagram
    HalteNode(Tim1) <-prev/next-> HalteNode <-> HalteNode
         |antrean                      |antrean
    HalteQueue                      HalteQueue
     [front]->(Andi)->(Budi)->(Citra)<-[rear]

    Stack riwayat:  top -> TRX-003 -> TRX-002 -> TRX-001 -> None

## Integrasi dengan Tim 1
`src/integration/tim1_stub.py` hanyalah simulasi DLL Tim 1. Saat digabung, ganti dengan modul asli
yang memenuhi kontrak: HalteNode(.nama .indeks .next .prev .antrean), Rute, Bus(.posisi .arah .kapasitas .penumpang .maju()).
Tim 2 hanya perlu memanggil `bus_tiba(bus, catat)` setiap bus sampai di halte.
Halte transit dikenali dari nama halte yang sama di dua Rute (`Sistem.pilihan_transit`).
