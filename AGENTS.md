# AGENTS.md — UKP 2026 CAT Trainer

Panduan untuk agent (lokal maupun Antigravity Remote di `antigravity.google.com`) yang bekerja pada repository ini.

## 1. Struktur Project
- `index.html` — Antarmuka PWA mobile-first (Beranda, Drill Hitungan, AI Gemini, Materi, Kuis & Hasil)
- `js/app.js` — State utama, loader JSON, manajemen kuis & riwayat di `localStorage`
- `js/drill-engine.js` — Mesin generator soal hitungan pajak unlimited di browser (tanpa API)
- `js/gemini-client.js` — Klien REST Gemini API (BYOK, default `gemini-4-hydrogen` + Google Search Grounding)
- `js/markdown-render.js` — Renderer Markdown aman (HTML-escaped) untuk pembaca materi
- `data/questions.json` — Bank soal resmi repo (target minimal 1.000 soal unik tervalidasi)
- `data/materials.json` — Kumpulan modul belajar, Cheat Sheet Tingkat B, dan tabel perubahan regulasi
- `scripts/build_1000_questions.py` — Script pembuat `data/questions.json`
- `scripts/validate_questions.py` — Script validator integritas `data/questions.json`
- `scripts/build_materials.py` — Script pembuat `data/materials.json`

## 2. Skema `data/questions.json`
Setiap elemen array JSON wajib memiliki field:
```json
{
  "id": 1,
  "chapter": "Bea Meterai",
  "level": "A",
  "type": "kasus",
  "cluster": "Klaster 1: Bea Meterai",
  "text": "Pertanyaan lengkap...",
  "options": ["Opsi A", "Opsi B", "Opsi C", "Opsi D"],
  "answer": 0,
  "explanation": "Pembahasan singkat beserta dasar hukum."
}
```
Nilai `chapter` yang valid (harus persis salah satu dari 7 bab berikut):
1. `Bea Meterai`
2. `KUP, PPSP & Pengadilan Pajak`
3. `PBB-P5L`
4. `PPh OP & PPh 21`
5. `PPh Badan & Akuntansi Pajak`
6. `PPh Potong/Pungut`
7. `PPN & SPT PPN`

Nilai `level`: `"A"` atau `"B"`.  
Nilai `type`: `"konsep"`, `"kasus"`, `"hitungan"`, atau `"jebakan"`.  
Nilai `answer`: integer `0..3`.  
Nilai `cluster`: salah satu dari `"Klaster 1: Bea Meterai"`, `"Klaster 2: Angka Kunci KUP"`, `"Klaster 3: PBB-P5L"`, `"Klaster 4: PPh OP (PH & Final 0,5%)"`, `"Klaster 5: PPN KMS & PPh 22"`, atau `""`.

## 3. Aturan Regulasi Wajib (Standar UKP Per Oktober 2026)
- **PPN (`PMK 131/2024`, `PMK 81/2024`)**: Tarif umum 12%; barang/jasa bukan mewah memakai DPP Nilai Lain `11/12` → efektif **11%**; barang mewah (PPnBM) **12% penuh**; ekspor BKP/JKP **0%**; KMS **2,2%** (tanpa harga tanah); AYDA **1,1%**; PM kredit maks. masa + 3 bulan; PKP belum berproduksi 3 tahun; pengukuhan jabatan PM 80% PK; kode 07 (PM dapat dikreditkan) vs kode 08 (PM tidak dapat dikreditkan); denda faktur pajak **1% DPP**.
- **KUP/PPSP (`UU HPP`, `UU 1/2026`, `PMK 81/2024`, `PMK 164/2023`, `PMK 15/2025`, `PMK 28/2026`, `PMK 44/2026`, `PER-3/PJ/2026`)**: NIK=NPWP OP, NPWP 16 digit badan, cabang NITKU; batas setor PPh Masa tgl **15**, lapor **20**; PPN akhir bulan berikutnya; PKP lapor akhir tahun buku saat omzet > Rp4,8 M; denda telat SPT OP/Masa lain Rp100 rb, PPN Rp500 rb, Badan Rp1 jt; bunga KUP maks. 24 bln (uplift +5%/+10%/+15%/+20%); SKPKB potput/PPN kenaikan **75%**; SKPKBT **100%**; keberatan **30%** (12 bln), banding **60%** (menggugurkan 30%), gugatan penagihan **14 hari** vs keputusan lain **30 hari**; Pasal 16/36 diputus **6 bln**; pemeriksaan PMK 15/2025 lengkap 5 bln / terfokus 3 bln / spesifik 1 bln (data konkret 10 HK), SPHP **5 hari kerja**; restitusi 17D PMK 28/2026 OP usaha maks Rp100 jt (15 HK), Badan omzet <=Rp50 M maks Rp1 M (1 bln), PPN lebih bayar maks Rp1 M & penyerahan <=Rp4,2 M; PPSP **7-21-2x24-14-14**; Bukper Pasal 8(3) **100%**; Pasal 44B denda 1x/3x/4x; UU 1/2026 hapus minimum pidana & ubah "dan" jadi "dan/atau"; PMK 44/2026 transisi brevet/D-III s.d. 31 Des 2026.
- **Bea Meterai (`UU 10/2020`, `PMK 78/2024`, `UU 1/2026`)**: Tarif Rp10.000; kuitansi **> Rp5.000.000** (pas Rp5 jt tidak terutang), ditanggung penerima saat diserahkan; perjanjian tanpa batas nilai tiap rangkap saat ditandatangani; cek/BG saat selesai dibuat ditanggung penerbit; pemeteraian kemudian Rp20.000 (objek) / Rp10.000 (non-objek di pengadilan); pemungut setor **15** & lapor **15**; pidana Ps 24–25 kategori V, Ps 26 kategori III.
- **PPh OP & PPh 21 (`UU HPP`, `PP 55/2022 s.t.d.d. PP 20/2026`, `PP 58/2023`, `PMK 168/2023`, `PMK 66/2023`, `PER-8/PJ/2025`)**: Tarif Pasal 17: 5% (<=60jt), 15% (>60–250jt), 25% (>250–500jt), 30% (>500jt–5M), 35% (>5M); PTKP TK/0 Rp54 jt, +4,5 jt kawin, +4,5 jt tanggungan (maks 3), +54 jt K/I; biaya jabatan 5% maks Rp6 jt/thn, pensiun 5% maks Rp2,4 jt/thn; PPh Final 0,5% OP bebas bagian bruto <=Rp500 jt & tanpa batas waktu (PP 20/2026); PH/MT digabung dulu lalu proporsional neto; bukan pegawai 50% x bruto x Ps 17; pesangon 0/5/15/25%; JHT sekaligus 0/5%; PER-8/PJ/2025 mencabut KEP-220; tanpa NPWP PPh 21 +20%.
- **PPh Badan & Akuntansi Pajak (`UU HPP`, `PP 20/2026`, `PSAK 212/201/ISAK 123`)**: Tarif 22% (Tbk 19%); Pasal 31E omzet <=Rp4,8 M semua 11%, Rp4,8 M–Rp50 M fasilitas `(4,8M/Omzet)*PKP` 11% sisanya 22%, >Rp50 M semua 22%; dividen DN ke badan bukan objek tanpa syarat kepemilikan; kompensasi rugi 5 thn; penyusutan Kel 1–4 & bangunan; pajak tangguhan PSAK 212; FIFO/Average (LIFO dilarang).
- **PPh Pot/Put (`PMK 51/2025`, `PP 9/2022`)**: PPh 22 impor 2,5% API / 7,5% non-API, bendahara/BUMN 1,5%, BBM Pertamina 0,25% final vs Non-Pertamina 0,3% final; PPh 23 15% / 2% (tanpa NPWP +100% untuk PPh 22 & 23); PPh 26 20% / P3B; PPh 4(2) sewa tanah/bangunan 10%, pengalihan 2,5%, deposito 20%, undian 25%, konstruksi 1,75%–6%.
- **PBB-P5L (`UU PBB`, `PMK 129/2023`, `PMK 71/2026`)**: `PBB = 0,2% x (NJOP - Rp12.000.000)`; SPPT 6 bln, SKP 1 bln, keberatan 3 bln; denda 2%/bln maks 24 bln; PMK 129/2023 maks 75%/100% tanpa syarat bebas tunggakan; PMK 71/2026 Ps 27A s.d. 1 Okt 2028.

## 4. Validasi Sebelum Commit / Push
Saat menambah atau mengubah soal lewat Antigravity Remote:
1. Pastikan **tidak pernah** menambahkan file PDF booklet berhak cipta, `.seb`, `.exe`, atau `.zip`.
2. Jalankan:
   ```bash
   python3 scripts/validate_questions.py
   ```
3. Pastikan seluruh jalur (`./data/...`, `./js/...`) tetap relatif untuk GitHub Pages.
