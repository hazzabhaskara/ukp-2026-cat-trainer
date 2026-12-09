"""Compile UKP study modules, Cheat Sheet B, and October 2026 statutory summary into data/materials.json."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODUL_DIR = Path(r"D:\Hazza\ARSIP_UKP\01_Modul_dan_Materi\MODUL_UKP_KEMENKEU")
CHEAT_SHEET_PATH = Path(r"D:\Hazza\ARSIP_UKP\01_Modul_dan_Materi\CHEAT_SHEET_UKP_TINGKAT_B.md")
OUT_JSON = ROOT / "data" / "materials.json"

OCT_2026_SUMMARY = """# Ringkasan Perubahan Regulasi & Angka Kunci UKP (Per Oktober 2026)

> Rangkuman pembaruan aturan perpajakan Indonesia per Oktober 2026 yang sering dijadikan soal jebakan pada ujian CAT UKP Tingkat A & B.

## 1. Perbandingan Aturan Lama vs Aturan Berlaku (Oktober 2026)

| Topik | Aturan Lama | Aturan Berlaku (Okt 2026) | Dasar Hukum |
| :--- | :--- | :--- | :--- |
| **Identitas WP & Cabang** | NPWP 15 digit | OP penduduk pakai **NIK**; Badan/OP non-penduduk **NPWP 16 digit**; Cabang pakai **NITKU** | PMK 112/2022 jo. PMK 136/2023, PMK 81/2024 |
| **Batas Lapor Pengukuhan PKP** | Akhir bulan berikutnya setelah omzet > Rp4,8 M | Paling lambat **akhir tahun buku** saat omzet > Rp4,8 M | PMK 164/2023 |
| **Batas Setor PPh Masa** | Tgl 10 atau 15 (beragam) | Seragam **tanggal 15** bulan berikutnya (lapor tetap tgl 20) | PMK 81/2024 |
| **Pengecualian Lapor SPT Tahunan OP** | Semua OP berpenghasilan <= PTKP | Hanya **usahawan/pekerja bebas <= PTKP** & **karyawan 1 pemberi kerja <= PTKP** | PER-3/PJ/2026 |
| **Pemeriksaan Pajak** | PMK 17/2013 (12 bln, SPHP 7 HK) | Lengkap **5 bln**, Terfokus **3 bln**, Spesifik **1 bln** (Data Konkret **10 HK**); tanggapan SPHP **5 hari kerja** | PMK 15/2025 |
| **Restitusi Pendahuluan 17D** | PPN maks. Rp5 M | **OP usaha** maks. Rp100 jt (15 HK); **Badan** (omzet <= Rp50 M) maks. Rp1 M (1 bln); **PPN** lebih bayar maks. **Rp1 M** & penyerahan <= **Rp4,2 M** | PMK 28/2026 |
| **Kuasa Wajib Pajak** | PMK 229/2014 | Konsultan berizin atau pihak lain ber-**SKT** (keluarga/karyawan dikecualikan); masa transisi brevet/D-III s.d. **31 Des 2026** | PMK 44/2026 |
| **Denda Keberatan / Banding / PK** | 50% / 100% / 100% | **30%** (keberatan) / **60%** (banding/PK; banding menggugurkan 30%; tidak wajib setor 50% sebelum banding) | UU HPP |
| **Kenaikan SKPKB Potput / PPN** | Kenaikan 100% | Kenaikan **75%** (SKPKBT tetap **100%**) | UU HPP |
| **Pengungkapan Bukti Permulaan** | Pokok + 150% | Pokok + **100%** (Ps 8 ayat 3) | UU Cipta Kerja / HPP |
| **Denda Faktur Pajak (Ps 14(4))** | 2% dari DPP | **1% dari DPP** | UU Cipta Kerja / HPP |
| **Ketentuan Pidana Pajak & Meterai** | Minimum penjara; kumulatif "dan"; nominal Rp200 jt / Rp500 jt | Minimum penjara dihapus, kurungan diganti denda, "dan/atau"; Bea Meterai Ps 24–25 **Kategori V**, Ps 26 **Kategori III** | UU 1/2026 (Penyesuaian Pidana) |
| **PPh Final 0,5% (UMKM)** | OP maks. 7 tahun | **OP & PT Perorangan tanpa batas waktu** (bebas Rp500 jt pertama **hanya OP**); Koperasi 4 thn; PT/CV/Firma sisa jangka waktu | PP 55/2022 s.t.d.d. PP 20/2026 |
| **Natura & Biaya Kendaraan Pegawai** | Non-objek & non-deductible; KEP-220 50% | Objek PPh 21 (kecuali pengecualian PMK 66/2023) & **deductible 100%**; KEP-220 dicabut | UU HPP, PMK 66/2023, PER-8/PJ/2025 |
| **PPh 21 Pegawai Tetap** | Pasal 17 disetahunkan tiap bulan | **TER Bulanan** (Jan–Nov) & rekonsiliasi **Pasal 17** di masa pajak terakhir (Des/berhenti) | PP 58/2023, PMK 168/2023 |
| **Tarif PPN** | 11% | **12%**; bukan barang mewah memakai DPP Nilai Lain **11/12** (efektif **11%**); barang mewah **12% penuh**; KMS **2,2%**; mobil bekas/FF/AYDA **1,1%**; kripto bukan objek PPN | PMK 131/2024, PMK 11/2025, PMK 50/2025 |
| **PPh Pasal 22** | PMK 34/2017 | Impor API **2,5%** / non-API **7,5%**; Bendahara/BUMN **1,5%** (batas <=Rp2 jt / <=Rp10 jt); BBM Pertamina **0,25%** final vs non-Pertamina **0,3%** final | PMK 51/2025 |
| **Pengurangan PBB-P5L & Sanksi** | Syarat bebas tunggakan; bukti kekhilafan | Maks **75%** (kondisi tertentu) / **100%** (bencana) tanpa bebas tunggakan (4 bln); Ps 27A hapus sanksi tanpa bukti kekhilafan s.d. **1 Okt 2028** | PMK 129/2023, PMK 71/2026 |
| **Penomoran PSAK** | PSAK 46, PSAK 1, ISAK 34 | **PSAK 212** (Pajak Penghasilan), **PSAK 201** (Penyajian LK), **ISAK 123** (Ketidakpastian Pajak) | Standar IAI 2024+ |

---

## 2. Tabel Jangka Waktu & Angka Kunci Wajib Hafal

- **Setor & Lapor PPh Masa**: Setor tgl **15**, lapor tgl **20** bulan berikutnya.
- **Setor & Lapor Pemungut Bea Meterai**: Setor tgl **15**, lapor tgl **15** bulan berikutnya (`15–15`).
- **Setor & Lapor SPT Masa PPN**: Akhir bulan berikutnya.
- **SPT Tahunan OP / Badan**: 3 bulan (31 Mar) / 4 bulan (30 Apr); perpanjangan maks. **2 bulan** (PPh 29 sementara wajib lunas sebelum perpanjangan).
- **Denda Telat Lapor SPT (Pasal 7)**: OP **Rp100 rb**, Masa lain **Rp100 rb**, PPN **Rp500 rb**, Badan **Rp1 jt**.
- **Pelunasan Ketetapan**: SKPKB/SKPKBT/STP **1 bulan**; SPPT PBB **6 bulan**; SKP PBB **1 bulan**.
- **PPSP (Penagihan Aktif)**: JT -> **7 hr** Teguran -> **21 hr** Surat Paksa -> **2×24 jam** Sita -> **14 hr** Pengumuman Lelang -> **14 hr** Lelang.
- **Sengketa & Upaya Hukum**: Keberatan ajukan **3 bln** / diputus **12 bln**; Banding ajukan **3 bln** / diputus **12 bln**; Gugatan penagihan **14 hr** / keputusan lain **30 hr** (diputus **6 bln**); Permohonan Ps 16/36 diputus **6 bln**.
- **Daluwarsa & Penyimpanan**: Daluwarsa penetapan & penagihan **5 thn**; daluwarsa penuntutan pidana **10 thn**; simpan dokumen pembukuan **10 thn**; kompensasi rugi fiskal **5 thn**; kredit Pajak Masukan **masa faktur + 3 masa pajak**.
- **Tarif PPh OP Pasal 17**: **5%** (<=60 jt), **15%** (>60–250 jt), **25%** (>250–500 jt), **30%** (>500 jt–5 M), **35%** (>5 M).
- **PTKP**: WP **Rp54 jt**, Kawin **+Rp4,5 jt**, Tanggungan **+Rp4,5 jt/org (maks. 3)**, Istri digabung (K/I/...) **+Rp54 jt**.
- **PPh Badan**: Umum **22%**, Tbk (>=40% saham publik) **19%**, Pasal 31E fasilitas **11%** untuk bagian PKP dari omzet s.d. Rp4,8 M (selama total omzet <= Rp50 M).
- **PBB-P5L**: `0,5% × 40% × (NJOP - Rp12.000.000) = 0,2% × (NJOP - NJOPTKP)` (Sektor lainnya < Rp1 M memakai NJKP 20% = 0,1%); denda telat PBB **2%/bln maks. 24 bln**.
- **Bea Meterai**: **Rp10.000/dokumen**; kuitansi batas **> Rp5.000.000** (pas Rp5 jt tidak kena); pemeteraian kemudian objek **Rp20.000** (pokok+100%), non-objek di pengadilan **Rp10.000**.
"""


MASTER_JURNAL_SUMMARY = """# Master Jurnal Pajak: Kombinasi PPh Potput + PPN (Pembeli vs Penjual)

> **Fokus Utama Ujian:** Soal transaksi PPh Pot/Put + PPN yang dibolak-balik — terkadang ditanya jurnal sisi **Pembeli/Pemotong**, terkadang sisi **Penjual/Penerima**, skema **Gross-Up vs Net**, **Inclusive PPN (`100/111`)**, **Non-PKP**, **WAPU (`02`/`03`)**, maupun **Impor**.

---

## 1. Aturan Emas Sebelum Menjurnal
1. **Tarif PPN PMK 131/2024**: Non-mewah memakai DPP Nilai Lain `11/12` → efektif **11%** (Kode `04`). Barang mewah (PPnBM) memakai **12% penuh** (Kode `01`).
2. **Dasar Pemotongan PPh 22 / 23 / 4(2)**: Selalu dari **DPP murni sebelum PPN** (`100/111` bila tagihan sudah termasuk PPN), **tidak pernah** dari `DPP + PPN`.
3. **Kredit Pajak vs Beban Final (Sisi Penjual/Penerima)**:
   - **PPh 22 / 23** (Tidak Final) → sisi Penjual dicatat sebagai **Aset** (`Dr PPh Pasal 22/23 Dibayar Dimuka`).
   - **PPh 4(2)** (Final: sewa tanah/bangunan 10%, konstruksi 1,75%–6%) → sisi Penjual dicatat sebagai **Beban** (`Dr Beban PPh Final Pasal 4(2)`), **BUKAN** PPh Dibayar Dimuka!
4. **Tanpa NPWP**: PPh 22 dan PPh 23 naik **+100%** (misal PPh 23 2% → **4%**, 15% → **30%**). PPh Final 4(2) tidak naik +100%.

---

## 2. Matriks Jurnal Bolak-Balik: Pembeli (Pemotong) vs Penjual (Penerima)

| Skema Transaksi (Contoh DPP Rp100 jt, PPN 11% = Rp11 jt) | Jurnal Sisi PEMBELI / PEMOTONG | Jurnal Sisi PENJUAL / PENERIMA |
| :--- | :--- | :--- |
| **PPh 23 (2% = Rp2 jt) + PPN 11% (Tunai)** | `(D) Beban Jasa 100 jt`, `(D) PPN Masukan 11 jt` / `(K) Utang PPh 23 2 jt`, `(K) Kas/Bank 109 jt` | `(D) Kas/Bank 109 jt`, `(D) PPh 23 Dibayar Dimuka 2 jt` / `(K) Pendapatan Jasa 100 jt`, `(K) PPN Keluaran 11 jt` |
| **PPh 23 (2%) + PPN 11% (Akrual/Kredit saat tagihan)** | `(D) Beban Jasa 100 jt`, `(D) PPN Masukan 11 jt` / `(K) Utang PPh 23 2 jt`, `(K) Utang Usaha 109 jt` | `(D) Piutang Usaha 109 jt`, `(D) PPh 23 Dibayar Dimuka 2 jt` / `(K) Pendapatan Jasa 100 jt`, `(K) PPN Keluaran 11 jt` |
| **PPh 23 Tanpa NPWP (+100% → 4% = Rp4 jt) + PPN 11%** | `(D) Beban Jasa 100 jt`, `(D) PPN Masukan 11 jt` / `(K) Utang PPh 23 4 jt`, `(K) Kas/Bank 107 jt` | `(D) Kas/Bank 107 jt`, `(D) PPh 23 Dibayar Dimuka 4 jt` / `(K) Pendapatan Jasa 100 jt`, `(K) PPN Keluaran 11 jt` |
| **PPh 4(2) Final Sewa Bangunan (10% = Rp10 jt) + PPN 11%** | `(D) Beban/Sewa Dibayar Dimuka 100 jt`, `(D) PPN Masukan 11 jt` / `(K) Utang PPh 4(2) 10 jt`, `(K) Kas/Bank 101 jt` | `(D) Kas/Bank 101 jt`, `(D) Beban PPh Final 4(2) 10 jt` / `(K) Pendapatan Sewa 100 jt`, `(K) PPN Keluaran 11 jt` |
| **Pembeli Non-PKP / PM Tidak Dapat Dikreditkan (misal Sedan/Bank)** | `(D) Beban/Aset 111 jt` *(PPN dikapitalisasi)* / `(K) Utang PPh 23 2 jt` *(tetap 2% × 100 jt)*, `(K) Kas/Bank 109 jt` | Sama seperti PKP biasa jika Penjualnya PKP |
| **Skema Gross-Up (Bersih DPP Rp98 jt → Gross-Up Rp100 jt, PPN 11%)** | `(D) Beban Jasa 100 jt` *(deductible)*, `(D) PPN Masukan 11 jt` *(11% × 100 jt!)* / `(K) Utang PPh 23 2 jt`, `(K) Kas/Bank 109 jt` | `(D) Kas/Bank 109 jt`, `(D) PPh 23 Dibayar Dimuka 2 jt` / `(K) Pendapatan Jasa 100 jt`, `(K) PPN Keluaran 11 jt` |
| **Skema Net / PPh Ditanggung Pembeli (DPP Rp100 jt, PPh Rp2 jt)** | `(D) Beban Jasa 100 jt`, `(D) PPN Masukan 11 jt`, `(D) Beban PPh 23 Ditanggung 2 jt` *(NDE/Koreksi +)* / `(K) Kas 111 jt`, `(K) Utang PPh 23 2 jt` | `(D) Kas/Bank 111 jt` / `(K) Pendapatan Jasa 100 jt`, `(K) PPN Keluaran 11 jt` *(tidak ada bukti potong dikreditkan)* |
| **Transaksi WAPU (Pemda 02 / BUMN 03 > Rp10 jt; PPh 22 1,5% / PPh 23 2%)** | `(D) Beban/Aset 100 jt`, `(D) PPN Masukan 11 jt` *(jika BUMN PKP)* / `(K) Utang PPh 1,5/2 jt`, `(K) Utang PPN WAPU 11 jt`, `(K) Kas 98,5/98 jt` | `(D) Kas/Bank 98,5 jt` *(atau 98 jt)*, `(D) PPh 22/23 Dibayar Dimuka 1,5/2 jt`, `(D) PPN Keluaran Dipungut WAPU 11 jt` / `(K) Penjualan 100 jt`, `(K) PPN Keluaran 11 jt` |

---

## 3. Jurnal Khusus: Impor, Material vs Jasa, Katering, Retur & PPh Kini

### A. Impor BKP (CIF + Bea Masuk = Nilai Impor)
Misal Nilai Impor = `Rp550 jt` (`CIF 500 jt + BM 50 jt`), Non-Mewah (`PPN 11% = 60,5 jt`), PPh 22 Impor API `2,5% = 13,75 jt` (Non-API `7,5%`):
- **PKP Importir:**
  `(D) Persediaan / Mesin Impor Rp550 jt` | `(D) PPN Masukan Rp60,5 jt` | `(D) PPh 22 Dibayar Dimuka Rp13,75 jt` / `(K) Kas/Bank Rp624,25 jt`
- **Non-PKP Importir:** PPN Impor `Rp60,5 jt` dikapitalisasi ke Persediaan (`Rp610,5 jt`), sedangkan PPh 22 `Rp13,75 jt` **tetap** dicatat `PPh 22 Dibayar Dimuka`.

### B. Rincian Material vs Jasa (PMK 141/2015) & Jasa Katering
- **Pemisahan Material + Jasa ada bukti faktur/kontrak:** `PPh 23 2%` hanya dari **Jasa saja**, namun `PPN 11%` tetap dari **Total (Material + Jasa)**. Tanpa rincian → `PPh 23 2%` dari seluruh tagihan!
- **Jasa Katering/Boga:** **BUKAN objek PPN** (objek PBJT Daerah → tanpa PPN), namun pemotong badan wajib memotong `PPh 23 2%` dari **seluruh bruto** termasuk bahan makanan!

### C. Gaji + PPh 21 + BPJS & Jurnal Penutup PPh Badan Kini
- **BPJS dalam Beban Gaji Perusahaan (deductible 100%):** `JKK + JKM + BPJS Kes 4% + JHT 3,7% + JP 2%` semua menjadi `Beban Gaji/Tunjangan` perusahaan, **meskipun** JHT 3,7% & JP 2% bukan penambah penghasilan bruto PPh 21 karyawan.
- **Retur Penjualan (dengan Nota Retur):** `(D) Retur Penjualan` & `(D) PPN Keluaran` / `(K) Piutang Usaha`.
- **PPh Badan Kini Akhir Tahun:** `(D) Beban PPh Badan Kini` / `(K) PPh 22 Dibayar Dimuka`, `(K) PPh 23 Dibayar Dimuka`, `(K) PPh 25 Dibayar Dimuka`, `(K) Utang PPh Pasal 29` (atau `(D) Piutang PPh Pasal 28A` jika lebih bayar).
"""


BUKU_RANJAU_SUMMARY = """# Buku Ranjau UKP 2026: PPh 21 Semua Tipe, PPN, PBB-P5L, Badan & OP

> Kumpulan aturan jebakan paling sering keluar di CAT UKP 2026 lengkap dengan pembaruan `PMK 168/2023`, `PMK 131/2024`, `PER-8/PJ/2025`, `PMK 72/2023`, `PMK 186/2019 jo. PMK 234/2022`, `PMK 129/2023`, `PMK 71/2026`, dan `PP 20/2026`.

---

## 1. Matriks Lengkap PPh Pasal 21 Semua Tipe (PMK 168/2023 & PP 58/2023)

| Jenis Penerima | Masa Jan–Nov / Transaksi | Masa Terakhir (Des / Berhenti) / Keterangan Kunci |
| :--- | :--- | :--- |
| **Pegawai Tetap** | `Bruto Bulan × TER (A/B/C)` *(gaji + THR/bonus/rapel + JKK/JKM/Kes + natura kena pajak; TANPA biaya jabatan & iuran pensiun)* | `Pasal 17 × (Neto Setahun - PTKP)` minus total TER Jan–Nov. **Lebih potong wajib dikembalikan perusahaan** maks akhir bulan berikutnya. |
| **Pegawai Tetap Resign vs Meninggal / Pergi Selamanya** | `TER Bulanan` s.d. bulan sebelum terakhir | **Resign biasa:** neto **TIDAK disetahunkan** (Biaya Jabatan maks `Rp500 rb × bln kerja`). **Meninggal / tinggalkan RI selamanya:** neto **DISETAHUNKAN** (`×12/bln`), hitung Ps 17, lalu proporsional (`×bln/12`)! |
| **Pensiunan Berkala** | `TER Bulanan (A/B/C)` | `Pasal 17 × (Neto - PTKP)` dengan **Biaya Pensiun 5% maks Rp200 rb/bln (Rp2,4 jt/thn)** — bukan Rp6 jt! |
| **Pegawai Tidak Tetap (Harian / Mingguan / Borongan)** | `<= Rp450 rb/hari`: **0%**; `> Rp450 rb–Rp2,5 jt/hari`: **0,5% TER Harian** × bruto; `> Rp2,5 jt/hari`: **Ps 17 × (50% × bruto)** | Aturan batas kumulatif `Rp4,5 jt`/`Rp10,2 jt` sudah **dihapus**. Jika dibayar **bulanan**, langsung pakai **TER Bulanan**. |
| **Bukan Pegawai** *(dokter, konsultan, artis, agen)* | `Pasal 17 × (50% × Bruto)` per transaksi/bulan | **Tidak kumulatif & tanpa PTKP!** Dokter RS memakai **bruto pasien** sebelum dipotong bagian RS. |
| **Dewan Komisaris / Pengawas** *(tidak merangkap pegawai tetap, tidak teratur)* | **`TER Bulanan × Bruto`** tiap terima honor | Tidak lagi memakai Pasal 17 kumulatif! |
| **Peserta Kegiatan** *(lomba, seminar, panitia luar)* | **`Pasal 17 × 100% Bruto`** | Tidak dikali 50%! Jika panitia adalah pegawai tetap pemberi kerja, digabung ke gaji `TER Bulanan`. |
| **Mantan Pegawai** *(tantiem/bonus/jasa produksi)* | **`Pasal 17 × 100% Bruto`** (non-kumulatif) | Bukan 50% dan bukan final. |
| **Penarikan Dana Pensiun oleh Pegawai Aktif** | **`Pasal 17 × 100% Bruto`** (tidak kumulatif) | **Tidak final!** Wajib dilaporkan sebagai kredit pajak di SPT OP. |
| **Uang Pesangon Sekaligus** | `0–50 jt`: **0%**, `50–100 jt`: **5%**, `100–500 jt`: **15%**, `>500 jt`: **25%** | Bertahap s.d. **2 tahun kalender** = Final. Memasuki **tahun kalender ke-3** = **Tidak Final** (`Pasal 17 × Bruto`). |
| **UMP / THT / JHT Sekaligus** | `0–50 jt`: **0%**, **`> 50 jt`: 5%** | Hanya 2 lapisan final (tanpa 15% & 25%). Tidak kena sanksi tanpa NPWP +20%. |

- **Kategori TER:** `A` (`TK/0, TK/1, K/0`), `B` (`TK/2, TK/3, K/1, K/2`), `C` (`K/3`).
- **Plafon Natura PMK 66/2023:** Bingkisan hari raya (bebas penuh); bingkisan non-hari raya maks **Rp3 jt/thn**; kupon makan dinas luar maks **Rp2 jt/bln**; fasilitas olahraga non-eksklusif (bukan golf/kuda/perahu/terbang layang/otomotif) maks **Rp1,5 jt/thn**; rumah dinas individual non-pemegang saham maks **Rp2 jt/bln**; kendaraan dinas maks **Rp100 jt/bln** (syarat **bukan pemegang saham**!).

---

## 2. Ranjau PPh OP (`KK` vs `PH` vs `MT` vs `HB` & `PP 20/2026`)
- **`KK` Istri 1 Pemberi Kerja (bukan usaha):** PPh 21 istri **FINAL** (`K/x`), TIDAK digabung.
- **`KK` Istri >1 Pemberi Kerja / Usaha:** **WAJIB DIGABUNG**, pakai PTKP `K/I/x`, kreditkan seluruh BPA1.
- **`PH` (Pisah Harta) & `MT` (Memilih Terpisah):** Meskipun istri hanya 1 pemberi kerja, sifat final **GUGUR** → gabung neto dengan `K/I/x`, hitung Ps 17 gabungan, bagi **proporsional neto**!
- **`HB` (Hidup Berpisah putusan hakim):** Dihitung **terpisah penuh** masing-masing `TK/tanggungan`.
- **PPh Final 0,5% (`PP 55/2022 s.t.d.d. PP 20/2026`):** **OP & PT Perorangan tanpa batas waktu**; bebas omzet `Rp500 jt` pertama **HANYA berlaku untuk OP** (tidak untuk PT Perorangan!). **Pekerjaan bebas (dokter, akuntan, konsultan, pengacara, arsitek, notaris)** dilarang memakai 0,5%! Jika omzet menembus `Rp4,8 M` di tahun berjalan, tetap pakai 0,5% s.d. akhir tahun tsb dan baru pindah ke Ps 17 **tahun pajak berikutnya**.
- **Dividen DN ke OP (UU HPP):** **Bebas PPh** jika diinvestasikan di NKRI min. **3 tahun**; bagian tidak diinvestasikan wajib disetor sendiri **PPh Final 10%** maks tgl **15** bulan berikutnya.

---

## 3. Ranjau PPN, PBB-P5L & Koreksi Fiskal Badan
- **PPN (`PMK 131/2024` & Coretax):** Kode `04` (non-mewah efektif **11%**), `01` (barang mewah **12%**), `02/03` (WAPU > Rp2 jt Pemda / > Rp10 jt BUMN), `05` (besaran tertentu: kurir/AYDA/mobil bekas `1,1%`, emas `1,1%/1,65%` — **PM tidak bisa dikreditkan**), `07` (Tidak Dipungut → **PM bisa dikreditkan**), `08` (Dibebaskan → **PM tidak bisa dikreditkan**), `09` (Aktiva Ps 16D, kec. sedan/non-3M), KMS **2,2%** (tanpa tanah, >= 200 m²), mutasi antarcabang NITKU **bukan objek PPN**, Faktur Pajak > 3 bulan dianggap **tidak dibuat** (denda `1% DPP`, PM gagal kredit).
- **PBB-P5L (`PMK 186/2019 jo. PMK 234/2022`):**
  - Perkebunan / Perhutanan / Pertambangan: **NJKP SELALU 40%** (`0,2%` efektif) tanpa batas Rp1 M!
  - **Sektor Lainnya** (perikanan/pipa/kabel/FSO perairan): `NJOP >= Rp1 M` → **NJKP 40% (`0,2%`)**; `NJOP < Rp1 M` → **NJKP 20% (`0,1%`)**!
  - NJOPTKP `Rp12 jt` hanya **1× untuk objek terbesar**; denda **2%/bln maks 24 bln**; Pengurangan `PMK 129/2023` maks **75%/100%** (putus 4 bln, **tanpa syarat bebas tunggakan**); `PMK 71/2026` Ps 27A s.d. **1 Okt 2028**.
- **PPh Badan & Koreksi Fiskal:** `PER-8/PJ/2025` mencabut `KEP-220` (mobil dinas & HP 3M **deductible 100%**); Dividen DN ke Badan DN **non-objek tanpa syarat kepemilikan 25%**; Penyusutan mulai **bulan pengeluaran** (`PMK 72/2023`: bangunan >20 thn boleh pakai masa manfaat pembukuan dgn pemberitahuan); Rugi fiskal **5 thn**; `31E` batas omzet `<= Rp50 M` menghitung **seluruh** omzet (termasuk final!); `Tbk 19%` wajib `>=40%`, `>=300` pihak, `<5%`, `>=183` hari; `PPh 24` **rugi LN tidak digabung**; `PPh 25` keluarkan penghasilan tidak teratur & angsuran PPh 25/29 tahun lalu.

> **Tips Teknis CAT Hari-H:** Kalkulator bawaan aplikasi CAT sering kali berhitung secara sekuensial (tidak memprioritaskan `×` / `÷` dibanding `+` / `-`). Saat menghitung soal kombinasi `DPP + PPN - PPh` atau Gross-Up, hitung tiap langkah terpisah (`=` dulu sebelum lanjut operasi berikutnya)!
"""


def extract_title(md_text: str, fallback: str) -> str:
    for line in md_text.splitlines():
        s = line.strip()
        if s.startswith("# "):
            return re.sub(r"^[#\s📖📚🏛️🟢🟡🔴📝]+", "", s).strip() or fallback
    return fallback


def main():
    materials = [
        {
            "id": "regulasi-okt-2026",
            "category": "Ringkasan 2026",
            "level": "A & B",
            "title": "Ringkasan Perubahan Regulasi & Angka Kunci (Okt 2026)",
            "content": OCT_2026_SUMMARY.strip(),
        },
        {
            "id": "master-jurnal-potput-ppn",
            "category": "Master Jurnal",
            "level": "A & B",
            "title": "Master Jurnal Pajak: Kombinasi PPh Potput + PPN (Pembeli vs Penjual)",
            "content": MASTER_JURNAL_SUMMARY.strip(),
        },
        {
            "id": "buku-ranjau-ukp-2026",
            "category": "Buku Ranjau",
            "level": "A & B",
            "title": "Buku Ranjau UKP 2026: PPh 21 Semua Tipe, PPN, PBB-P5L, Badan & OP",
            "content": BUKU_RANJAU_SUMMARY.strip(),
        },
    ]

    if CHEAT_SHEET_PATH.exists():
        cs_text = CHEAT_SHEET_PATH.read_text(encoding="utf-8")
        materials.append({
            "id": "cheat-sheet-b",
            "category": "Cheat Sheet",
            "level": "B",
            "title": "Cheat Sheet Lengkap UKP Tingkat B",
            "content": cs_text.strip(),
        })

    ordered_files = [
        ("Tingkat A", "A", MODUL_DIR / "01_Tingkat_A" / "01_KUP_PPSP_Pengadilan_Pajak.md"),
        ("Tingkat A", "A", MODUL_DIR / "01_Tingkat_A" / "02_PPh_Orang_Pribadi_SPT_OP.md"),
        ("Tingkat A", "A", MODUL_DIR / "01_Tingkat_A" / "03_PPh_Pemotongan_Pemungutan_PotPut.md"),
        ("Tingkat A", "A", MODUL_DIR / "01_Tingkat_A" / "04_PPN_dan_PPnBM_SPT_Masa.md"),
        ("Tingkat A", "A", MODUL_DIR / "01_Tingkat_A" / "05_Bea_Meterai.md"),
        ("Tingkat B", "B", MODUL_DIR / "02_Tingkat_B" / "01_PPh_Badan_dan_SPT_1771.md"),
        ("Tingkat B", "B", MODUL_DIR / "02_Tingkat_B" / "02_Akuntansi_Perpajakan.md"),
        ("Tingkat B", "B", MODUL_DIR / "02_Tingkat_B" / "03_PBB_P5L_dan_BPHTB.md"),
        ("Tingkat C", "C", MODUL_DIR / "03_Tingkat_C" / "01_Pajak_Internasional_dan_P3B.md"),
        ("Tingkat C", "C", MODUL_DIR / "03_Tingkat_C" / "02_Transfer_Pricing_dan_Anti_Penghindaran.md"),
        ("Silabus", "A/B/C", MODUL_DIR / "README.md"),
    ]

    for cat, lvl, path in ordered_files:
        if not path.exists():
            raise FileNotFoundError(f"Missing material source: {path}")
        txt = path.read_text(encoding="utf-8")
        title = extract_title(txt, path.stem.replace("_", " "))
        materials.append({
            "id": path.stem.lower(),
            "category": cat,
            "level": lvl,
            "title": title,
            "content": txt.strip(),
        })

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(materials, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Built {len(materials)} study materials -> {OUT_JSON} ({OUT_JSON.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
