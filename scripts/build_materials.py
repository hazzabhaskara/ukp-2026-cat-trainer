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
        }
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
