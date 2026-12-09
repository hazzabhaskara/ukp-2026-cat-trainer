"""Append 200 high-difficulty UKP 2026 trap ('Ranjau') questions (ID 1001..1200).

Guarantees 100% preservation of existing IDs 1..1000 (verified via SHA-256 before/after write)
so all user localStorage progress and question history remain untouched.

Packet 11 (ID 1001..1100):
  - 50 Jurnal Kombinasi PPh Potput + PPN (Bolak-Balik Pembeli vs Penjual) & Jurnal Pajak Lain
  - 50 PPh 21 Semua Tipe Penerima & Variasi (PMK 168/2023 & PP 58/2023)

Packet 12 (ID 1101..1200):
  - 30 PPN & SPT PPN (PMK 131/2024, Kode Faktur 01-09, KMS, Retur, Coretax NITKU)
  - 25 PBB-P5L (NJKP 40% vs 20%, Areal Perkebunan/Tambang/Lainnya, PMK 129/2023, PMK 71/2026)
  - 25 PPh Badan & Koreksi Fiskal (Rekonsiliasi Fiskal, PER-8/PJ/2025, PMK 72/2023, 31E, PPh 24, PPh 25)
  - 20 PPh OP (KK vs PH vs MT vs HB, PP 20/2026 UMKM 0,5%, NPPN, Dividen OP)
"""
import hashlib
import json
import random
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QUESTIONS_PATH = ROOT / "data" / "questions.json"


def rp(n: int) -> str:
    sign = "-" if n < 0 else ""
    return f"{sign}Rp{abs(int(round(n))):,}".replace(",", ".")


def pph17(pkp: int) -> int:
    if pkp <= 0:
        return 0
    brackets = [
        (60_000_000, 5),
        (250_000_000, 15),
        (500_000_000, 25),
        (5_000_000_000, 30),
        (10**15, 35),
    ]
    tax = 0
    prev = 0
    for limit, pct in brackets:
        if pkp <= prev:
            break
        amt = min(pkp, limit) - prev
        tax += round(amt * pct / 100)
        prev = limit
    return tax


def canonical_sha256(items: list[dict]) -> str:
    payload = json.dumps(items, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def build_item(
    spec: tuple[str, str, str, str, str, str, list[str], str],
    rng: random.Random,
) -> dict:
    ch, lvl, qtype, cluster, text, correct, distractors, exp = spec
    opts = [correct.strip()]
    seen = {opts[0]}
    for d in distractors:
        s = d.strip()
        if s and s not in seen:
            seen.add(s)
            opts.append(s)
    if len(opts) != 4:
        raise ValueError(f"Expected 4 distinct options, got {len(opts)} for: {text[:80]}")
    indexed = list(enumerate(opts))
    rng.shuffle(indexed)
    ans = next(i for i, (orig, _) in enumerate(indexed) if orig == 0)
    return {
        "chapter": ch,
        "level": lvl,
        "type": qtype,
        "cluster": cluster,
        "text": re.sub(r"\s+", " ", text.strip()),
        "options": [o for _, o in indexed],
        "answer": ans,
        "explanation": re.sub(r"\s+", " ", exp.strip()),
    }


def section_1_jurnal() -> list[tuple]:
    """50 questions: Jurnal Kombinasi PPh Potput + PPN (Pembeli vs Penjual) & Jurnal Pajak Lain."""
    CH_BADAN = "PPh Badan & Akuntansi Pajak"
    CH_POT = "PPh Potong/Pungut"
    items: list[tuple] = []

    # ------------------------------------------------------------------
    # 1A. PPh 23 + PPN 11% (PMK 131/2024) — 12 soal (Bolak-balik & variasi)
    # ------------------------------------------------------------------
    items.append((
        CH_BADAN, "B", "kasus", "",
        "PT Nusa (PKP) membayar tunai jasa konsultan manajemen kepada PT Prima (PKP, ber-NPWP) dengan DPP Rp100.000.000 (belum termasuk PPN PMK 131/2024). Bagaimana jurnal pencatatan yang benar di pembukuan PT Nusa selaku PEMOTONG/PEMBELI?",
        "Dr Beban Jasa Konsultan Rp100.000.000; Dr PPN Masukan Rp11.000.000 / Cr Utang PPh Pasal 23 Rp2.000.000; Cr Kas/Bank Rp109.000.000",
        [
            "Dr Beban Jasa Konsultan Rp100.000.000; Dr PPN Masukan Rp11.000.000 / Cr PPh 23 Dibayar Dimuka Rp2.000.000; Cr Kas/Bank Rp109.000.000",
            "Dr Beban Jasa Konsultan Rp100.000.000; Dr PPN Masukan Rp12.000.000 / Cr Utang PPh Pasal 23 Rp2.240.000; Cr Kas/Bank Rp109.760.000",
            "Dr Beban Jasa Konsultan Rp111.000.000 / Cr Utang PPh Pasal 23 Rp2.220.000; Cr Kas/Bank Rp108.780.000",
        ],
        "Sesuai PMK 131/2024 jasa umum memakai DPP Nilai Lain 11/12 sehingga PPN efektif 11% (Rp11 jt). Pembeli memotong PPh 23 sebesar 2% dari DPP sebelum PPN (Rp2 jt) sebagai Utang PPh 23 dan membayar bersih Rp100 jt + Rp11 jt - Rp2 jt = Rp109 jt.",
    ))
    items.append((
        CH_BADAN, "B", "kasus", "",
        "Pada transaksi jasa konsultan DPP Rp100.000.000 ditambah PPN 11% (Rp11.000.000) yang dipotong PPh Pasal 23 (2%), bagaimana jurnal pencatatan tunai di sisi PT Prima selaku PENJUAL/PENERIMA JASA?",
        "Dr Kas/Bank Rp109.000.000; Dr PPh Pasal 23 Dibayar Dimuka Rp2.000.000 / Cr Pendapatan Jasa Rp100.000.000; Cr PPN Keluaran Rp11.000.000",
        [
            "Dr Kas/Bank Rp109.000.000; Dr Beban PPh Final Pasal 23 Rp2.000.000 / Cr Pendapatan Jasa Rp100.000.000; Cr PPN Keluaran Rp11.000.000",
            "Dr Kas/Bank Rp111.000.000 / Cr Pendapatan Jasa Rp100.000.000; Cr PPN Keluaran Rp11.000.000",
            "Dr Kas/Bank Rp109.000.000; Dr Utang PPh Pasal 23 Rp2.000.000 / Cr Pendapatan Jasa Rp100.000.000; Cr PPN Masukan Rp11.000.000",
        ],
        "Di sisi penjual/penerima jasa, PPh Pasal 23 yang dipotong lawan transaksi bersifat tidak final dan dapat dikreditkan pada akhir tahun sehingga dicatat sebagai Aset (PPh Pasal 23 Dibayar Dimuka Rp2 jt), bukan beban final.",
    ))
    items.append((
        CH_BADAN, "B", "hitungan", "",
        "PT Karya (PKP) menerima invoice jasa perawatan mesin senilai Rp55.500.000 yang dinyatakan SUDAH TERMASUK PPN (non-mewah PMK 131/2024) dari CV Teknik (PKP, ber-NPWP). Berapa kas bersih yang dibayarkan PT Karya jika pembayaran dilakukan tunai dan PPh 23 dipotong sesuai ketentuan?",
        "Rp54.500.000",
        ["Rp54.390.000", "Rp55.000.000", "Rp53.945.000"],
        "Harga termasuk PPN 11%: DPP = Rp55.500.000 × 100/111 = Rp50.000.000 dan PPN Masukan = Rp5.500.000. PPh 23 dipotong dari DPP sebelum PPN = 2% × Rp50.000.000 = Rp1.000.000. Kas dibayar = Rp55.500.000 - Rp1.000.000 = Rp54.500.000.",
    ))
    items.append((
        CH_BADAN, "B", "kasus", "",
        "Berdasarkan kasus tagihan jasa perawatan mesin sebesar Rp55.500.000 (SUDAH TERMASUK PPN 11%) dari CV Teknik (PKP, ber-NPWP), jurnal mana yang benar dicatat CV Teknik selaku PENJUAL saat pelunasan tunai diterima?",
        "Dr Kas/Bank Rp54.500.000; Dr PPh Pasal 23 Dibayar Dimuka Rp1.000.000 / Cr Pendapatan Jasa Rp50.000.000; Cr PPN Keluaran Rp5.500.000",
        [
            "Dr Kas/Bank Rp54.390.000; Dr PPh Pasal 23 Dibayar Dimuka Rp1.110.000 / Cr Pendapatan Jasa Rp50.000.000; Cr PPN Keluaran Rp5.500.000",
            "Dr Kas/Bank Rp54.500.000; Dr PPh Pasal 23 Dibayar Dimuka Rp1.000.000 / Cr Pendapatan Jasa Rp55.500.000",
            "Dr Kas/Bank Rp55.500.000 / Cr Pendapatan Jasa Rp50.000.000; Cr PPN Keluaran Rp5.500.000",
        ],
        "Total tagihan Rp55.500.000 dipecah menjadi DPP Pendapatan Rp50.000.000 (100/111) dan PPN Keluaran Rp5.500.000. PPh 23 sebesar 2% × Rp50 jt = Rp1.000.000 dicatat sebagai PPh 23 Dibayar Dimuka.",
    ))
    items.append((
        CH_BADAN, "B", "jebakan", "",
        "PT Indo (PKP) menyewa alat berat (bukan tanah/bangunan) dari CV Mesin (PKP, TIDAK memiliki NPWP) dengan nilai sewa Rp80.000.000 + PPN 11% (Rp8.800.000). Bagaimana jurnal pencatatan PT Indo selaku PEMBELI/PEMOTONG saat dibayar tunai?",
        "Dr Beban Sewa Alat Rp80.000.000; Dr PPN Masukan Rp8.800.000 / Cr Utang PPh Pasal 23 Rp3.200.000; Cr Kas/Bank Rp85.600.000",
        [
            "Dr Beban Sewa Alat Rp80.000.000; Dr PPN Masukan Rp8.800.000 / Cr Utang PPh Pasal 23 Rp1.600.000; Cr Kas/Bank Rp87.200.000",
            "Dr Beban Sewa Alat Rp80.000.000; Dr PPN Masukan Rp8.800.000 / Cr Utang PPh Pasal 23 Rp1.920.000; Cr Kas/Bank Rp86.880.000",
            "Dr Beban Sewa Alat Rp88.800.000 / Cr Utang PPh Pasal 23 Rp3.200.000; Cr Kas/Bank Rp85.600.000",
        ],
        "Karena penerima penghasilan (CV Mesin) tidak ber-NPWP, tarif PPh 23 sewa harta 2% dikenakan sanksi kenaikan 100% menjadi 4% × Rp80.000.000 = Rp3.200.000 (Pasal 23 ayat (1a) UU PPh). Kas dibayar = Rp88.800.000 - Rp3.200.000 = Rp85.600.000.",
    ))
    items.append((
        CH_BADAN, "B", "kasus", "",
        "Pada tanggal 20 November 2026 PT Maju (PKP) menerima Faktur Pajak dan mengakui secara AKRUAL beban jasa teknik dari PT Rancang (PKP, ber-NPWP) senilai Rp150.000.000 + PPN Rp16.500.000 yang jatuh tempo pembayarannya baru pada 15 Desember 2026. Bagaimana jurnal akrual saat pembebanan pada 20 November 2026 di PT Maju?",
        "Dr Beban Jasa Teknik Rp150.000.000; Dr PPN Masukan Rp16.500.000 / Cr Utang PPh Pasal 23 Rp3.000.000; Cr Utang Usaha Rp163.500.000",
        [
            "Dr Beban Jasa Teknik Rp150.000.000; Dr PPN Masukan Rp16.500.000 / Cr Utang Usaha Rp166.500.000 (PPh 23 baru dijurnal saat kas dibayar 15 Desember)",
            "Dr Beban Jasa Teknik Rp150.000.000 / Cr Utang Usaha Rp147.000.000; Cr Utang PPh 23 Rp3.000.000 (PPN dijurnal saat bayar)",
            "Dr Beban Jasa Teknik Rp150.000.000; Dr PPh 23 Dibayar Dimuka Rp3.000.000 / Cr Utang Usaha Rp153.000.000",
        ],
        "Menurut PP 94/2010, saat terutang pemotongan PPh 23 adalah mana yang lebih dulu antara pembayaran, disediakan untuk dibayar (pembebanan biaya/akrual), atau jatuh tempo pembayaran. Oleh karena itu pada 20 Nov 2026 Utang PPh 23 Rp3 jt sudah harus diakui mengurangi Utang Usaha.",
    ))
    items.append((
        CH_BADAN, "B", "kasus", "",
        "Melanjutkan pembukuan akrual 20 November 2026 atas jasa teknik Rp150.000.000 + PPN Rp16.500.000, pada saat PT Rancang (PENJUAL) menerbitkan tagihan dan Faktur Pajak (kredit), apa jurnal akrual yang dicatat PT Rancang?",
        "Dr Piutang Usaha Rp163.500.000; Dr PPh Pasal 23 Dibayar Dimuka Rp3.000.000 / Cr Pendapatan Jasa Rp150.000.000; Cr PPN Keluaran Rp16.500.000",
        [
            "Dr Piutang Usaha Rp166.500.000 / Cr Pendapatan Jasa Rp150.000.000; Cr PPN Keluaran Rp16.500.000; Cr Utang PPh 23 Rp3.000.000",
            "Dr Piutang Usaha Rp163.500.000; Dr Beban PPh 23 Rp3.000.000 / Cr Pendapatan Jasa Rp150.000.000; Cr PPN Keluaran Rp16.500.000",
            "Dr Kas Rp163.500.000; Dr PPh Pasal 23 Dibayar Dimuka Rp3.000.000 / Cr Pendapatan Jasa Rp150.000.000; Cr PPN Keluaran Rp16.500.000",
        ],
        "Saat mengakui pendapatan jasa secara akrual dengan lawan pemotong badan, PT Rancang mencatat Piutang Usaha neto Rp163.500.000, PPh 23 Dibayar Dimuka (aset pajak) Rp3.000.000, Pendapatan Jasa Rp150.000.000, dan PPN Keluaran Rp16.500.000.",
    ))
    items.append((
        CH_BADAN, "B", "kasus", "",
        "PT Pilar (PKP) membeli lisensi paten/royalti perangkat lunak dari PT Cipta Karya (PKP DN, ber-NPWP) senilai Rp200.000.000 + PPN 11% (Rp22.000.000) secara tunai. Bagaimana jurnal di pembukuan PT Pilar selaku PEMBELI?",
        "Dr Beban/Aset Royalti Rp200.000.000; Dr PPN Masukan Rp22.000.000 / Cr Utang PPh Pasal 23 Rp30.000.000; Cr Kas/Bank Rp192.000.000",
        [
            "Dr Beban Royalti Rp200.000.000; Dr PPN Masukan Rp22.000.000 / Cr Utang PPh Pasal 23 Rp4.000.000; Cr Kas/Bank Rp218.000.000",
            "Dr Beban Royalti Rp200.000.000; Dr PPN Masukan Rp22.000.000 / Cr Utang PPh Final 4(2) Rp20.000.000; Cr Kas/Bank Rp202.000.000",
            "Dr Kas/Bank Rp192.000.000; Dr PPh 23 Dibayar Dimuka Rp30.000.000 / Cr Pendapatan Royalti Rp200.000.000; Cr PPN Keluaran Rp22.000.000",
        ],
        "Royalti kepada Wajib Pajak Dalam Negeri dipotong PPh Pasal 23 tarif 15% (bukan 2%) dari DPP Rp200 jt = Rp30.000.000. Pembeli PKP mencatat Beban/Aset Rp200 jt, PPN Masukan Rp22 jt, Utang PPh 23 Rp30 jt, Kas Rp192 jt.",
    ))
    items.append((
        CH_BADAN, "B", "kasus", "",
        "Dari transaksi royalti perangkat lunak Rp200.000.000 + PPN Rp22.000.000 dengan pemotongan PPh 23 15% tersebut, bagaimana jurnal di pembukuan PT Cipta Karya selaku PENERIMA ROYALTI/PENJUAL?",
        "Dr Kas/Bank Rp192.000.000; Dr PPh Pasal 23 Dibayar Dimuka Rp30.000.000 / Cr Pendapatan Royalti Rp200.000.000; Cr PPN Keluaran Rp22.000.000",
        [
            "Dr Kas/Bank Rp192.000.000; Dr Beban PPh Final Royalti Rp30.000.000 / Cr Pendapatan Royalti Rp200.000.000; Cr PPN Keluaran Rp22.000.000",
            "Dr Kas/Bank Rp218.000.000; Dr PPh Pasal 23 Dibayar Dimuka Rp4.000.000 / Cr Pendapatan Royalti Rp200.000.000; Cr PPN Keluaran Rp22.000.000",
            "Dr Pendapatan Royalti Rp200.000.000; Dr PPN Keluaran Rp22.000.000 / Cr Kas/Bank Rp192.000.000; Cr PPh 23 Dibayar Dimuka Rp30.000.000",
        ],
        "Royalti merupakan objek PPh 23 (kredit pajak 15%) sehingga dicatat penerima di debit sebagai PPh Pasal 23 Dibayar Dimuka Rp30.000.000 bersama Kas Rp192.000.000, lawan Pendapatan Royalti Rp200.000.000 dan PPN Keluaran Rp22.000.000.",
    ))
    items.append((
        CH_BADAN, "B", "kasus", "",
        "PT Logistik (PKP) menyewa gudang? Bukan — PT Logistik menyewa TRUK KONTAINER (jasa sewa harta selain tanah/bangunan) milik Bapak Hadi (Orang Pribadi Non-PKP, ber-NPWP) senilai Rp40.000.000 untuk 2 bulan secara tunai. Bagaimana jurnal yang benar di PT Logistik?",
        "Dr Beban Sewa Kendaraan Rp40.000.000 / Cr Utang PPh Pasal 23 Rp800.000; Cr Kas/Bank Rp39.200.000 (tanpa PPN Masukan)",
        [
            "Dr Beban Sewa Kendaraan Rp40.000.000; Dr PPN Masukan Rp4.400.000 / Cr Utang PPh 23 Rp800.000; Cr Kas/Bank Rp43.600.000",
            "Dr Beban Sewa Kendaraan Rp40.000.000 / Cr Utang PPh Final 4(2) Rp4.000.000; Cr Kas/Bank Rp36.000.000",
            "Dr Beban Sewa Kendaraan Rp40.000.000 / Cr Utang PPh Pasal 21 Rp1.000.000; Cr Kas/Bank Rp39.000.000",
        ],
        "Jebakan ganda: (1) Sewa truk/kendaraan adalah sewa harta selain tanah/bangunan → objek PPh 23 2% (bukan PPh 4(2) dan bukan PPh 21 meski disewa dari Orang Pribadi); (2) Bapak Hadi Non-PKP sehingga tidak boleh menerbitkan Faktur Pajak PPN.",
    ))
    items.append((
        CH_BADAN, "B", "hitungan", "",
        "PT Berkah (PKP) menerima jasa periklanan dari Agency Media (PKP, ber-NPWP) dengan total tagihan di invoice Rp88.800.000 (sudah termasuk PPN 11% PMK 131/2024). Bila PT Berkah menyetor utang PPh 23 ke kas negara pada tanggal 15 bulan berikutnya, berapa Utang PPh 23 yang harus disetor dan nilai PPN Masukan yang dapat dikreditkan?",
        "Utang PPh 23 Rp1.600.000 dan PPN Masukan Rp8.800.000",
        [
            "Utang PPh 23 Rp1.776.000 dan PPN Masukan Rp8.800.000",
            "Utang PPh 23 Rp1.600.000 dan PPN Masukan Rp9.600.000",
            "Utang PPh 23 Rp1.585.714 dan PPN Masukan Rp9.514.286",
        ],
        "DPP dari Rp88.800.000 = 100/111 × Rp88.800.000 = Rp80.000.000. PPN Masukan = Rp88.800.000 - Rp80.000.000 = Rp8.800.000. Utang PPh 23 = 2% × Rp80.000.000 = Rp1.600.000.",
    ))
    items.append((
        CH_BADAN, "B", "kasus", "",
        "Sebelumnya PT A mengakui Piutang Usaha Rp109.000.000 dan PPh 23 Dibayar Dimuka Rp2.000.000 saat menyerahkan jasa Rp100.000.000 + PPN Rp11.000.000 kepada PT B. Saat PT B melunasi invoice via transfer bank dan menyerahkan bukti potong PPh 23, jurnal apa yang dicatat PT A?",
        "Dr Kas/Bank Rp109.000.000 / Cr Piutang Usaha Rp109.000.000",
        [
            "Dr Kas/Bank Rp109.000.000; Dr PPh 23 Dibayar Dimuka Rp2.000.000 / Cr Piutang Usaha Rp111.000.000",
            "Dr Kas/Bank Rp111.000.000 / Cr Piutang Usaha Rp109.000.000; Cr Utang PPh 23 Rp2.000.000",
            "Dr Kas/Bank Rp109.000.000 / Cr Pendapatan Jasa Rp100.000.000; Cr PPN Keluaran Rp9.000.000",
        ],
        "Karena PPh 23 Dibayar Dimuka Rp2 jt dan Piutang Usaha neto Rp109 jt sudah dicatat pada saat akrual/tagihan, maka saat pelunasan PT A cukup menjurnal Dr Kas/Bank Rp109 jt / Cr Piutang Usaha Rp109 jt (agar PPh 23 tidak tercatat dua kali).",
    ))

    # ------------------------------------------------------------------
    # 1B. PPh 4(2) Final (Sewa Tanah/Bangunan & Konstruksi) + PPN — 10 soal
    # ------------------------------------------------------------------
    items.append((
        CH_BADAN, "B", "jebakan", "",
        "PT Graha (PKP) menyewakan ruang kantor (aset properti investasi) kepada PT Niaga (PKP) selama 1 tahun senilai Rp300.000.000 + PPN 11% (Rp33.000.000) dibayar penuh di awal tahun (langsung diakui sebagai pendapatan tahun berjalan). Bagaimana jurnal yang BENAR di PT Graha selaku PEMILIK/PENJUAL?",
        "Dr Kas/Bank Rp303.000.000; Dr Beban PPh Final Pasal 4(2) Rp30.000.000 / Cr Pendapatan Sewa Rp300.000.000; Cr PPN Keluaran Rp33.000.000",
        [
            "Dr Kas/Bank Rp303.000.000; Dr PPh Pasal 4(2) Dibayar Dimuka (Kredit Pajak) Rp30.000.000 / Cr Pendapatan Sewa Rp300.000.000; Cr PPN Keluaran Rp33.000.000",
            "Dr Kas/Bank Rp327.000.000; Dr PPh 23 Dibayar Dimuka Rp6.000.000 / Cr Pendapatan Sewa Rp300.000.000; Cr PPN Keluaran Rp33.000.000",
            "Dr Beban Sewa Rp300.000.000; Dr PPN Masukan Rp33.000.000 / Cr Utang PPh 4(2) Rp30.000.000; Cr Kas/Bank Rp303.000.000",
        ],
        "Jebakan klasik jurnal sisi penjual PPh Final 4(2): PPh 4(2) sewa tanah/bangunan (10% × Rp300 jt = Rp30 jt) bersifat FINAL dan TIDAK dapat dikreditkan pada SPT Tahunan, sehingga dicatat sebagai Dr Beban PPh Final Pasal 4(2) (atau pengurang pendapatan/beban pajak final), BUKAN Aset/PPh Dibayar Dimuka!",
    ))
    items.append((
        CH_BADAN, "B", "kasus", "",
        "Dari transaksi sewa ruang kantor 1 tahun Rp300.000.000 + PPN Rp33.000.000 pada awal tahun berjalan (PT Niaga sebagai PENYEWA/PEMOTONG menggunakan pendekatan aset saat pembayaran awal), bagaimana jurnal PT Niaga?",
        "Dr Sewa Dibayar Dimuka Rp300.000.000; Dr PPN Masukan Rp33.000.000 / Cr Utang PPh Final Pasal 4(2) Rp30.000.000; Cr Kas/Bank Rp303.000.000",
        [
            "Dr Sewa Dibayar Dimuka Rp300.000.000; Dr PPN Masukan Rp33.000.000 / Cr Utang PPh Pasal 23 Rp6.000.000; Cr Kas/Bank Rp327.000.000",
            "Dr Sewa Dibayar Dimuka Rp333.000.000 / Cr Utang PPh Final Pasal 4(2) Rp33.300.000; Cr Kas/Bank Rp299.700.000",
            "Dr Beban Sewa Rp300.000.000 / Cr PPh Final Dibayar Dimuka Rp30.000.000; Cr Kas/Bank Rp270.000.000",
        ],
        "Penyewa badan wajib memotong PPh Final Pasal 4(2) sebesar 10% dari DPP sewa sebelum PPN (Rp30 jt) sebagai Utang PPh Final Pasal 4(2), mengkredit Kas Rp303 jt (300 + 33 - 30), serta mengakui Sewa Dibayar Dimuka Rp300 jt dan PPN Masukan Rp33 jt.",
    ))
    items.append((
        CH_BADAN, "B", "kasus", "",
        "Pada 1 Juli 2026 PT Niaga membayar tunai sewa ruko untuk masa 2 tahun (Juli 2026–Juni 2028) kepada pemilik berstatus Orang Pribadi (bukan PKP) senilai Rp240.000.000. Selain mencatat transaksi 1 Juli 2026, bagaimana jurnal penyesuaian di sisi PT Niaga pada 31 Desember 2026?",
        "Tanggal 1 Juli potong Utang PPh 4(2) Rp24.000.000 & Kas Rp216.000.000 terhadap Sewa Dibayar Dimuka Rp240.000.000; tanggal 31 Des jurnal Dr Beban Sewa Rp60.000.000 / Cr Sewa Dibayar Dimuka Rp60.000.000",
        [
            "Tanggal 1 Juli bayar penuh Rp240.000.000 (karena pemilik Orang Pribadi tidak wajib potong pajak); tanggal 31 Des amortisasi Rp60.000.000",
            "Tanggal 1 Juli potong Utang PPh 23 Rp4.800.000 & Kas Rp235.200.000; tanggal 31 Des amortisasi Rp120.000.000",
            "Tanggal 1 Juli catat Beban Sewa penuh Rp240.000.000 di tahun 2026 karena menganut kas stelsel pemotongan PPh",
        ],
        "Pemotong badan wajib memotong PPh Final 4(2) 10% (Rp24 jt) saat pembayaran meski pemiliknya OP (tanpa PPN karena Non-PKP). Secara akuntansi & fiskal Pasal 6 UU PPh, sewa 24 bulan harus diamortisasi proporsional: 6/24 × Rp240 jt = Rp60.000.000 pada tahun 2026.",
    ))
    items.append((
        CH_BADAN, "B", "kasus", "",
        "PT Karya Konstruksi (PKP, memiliki SBU kualifikasi KECIL) menagih termin pembangunan gedung kepada PT Sentra (PKP) sebesar Rp500.000.000 + PPN 11% (Rp55.000.000) pada 2026 (PP 9/2022). Bagaimana jurnal yang benar dicatat PT Sentra selaku PEMILIK PROYEK?",
        "Dr Bangunan Dalam Pengerjaan Rp500.000.000; Dr PPN Masukan Rp55.000.000 / Cr Utang PPh Final Pasal 4(2) Rp8.750.000; Cr Kas/Bank Rp546.250.000",
        [
            "Dr Bangunan Dalam Pengerjaan Rp500.000.000; Dr PPN Masukan Rp55.000.000 / Cr Utang PPh Final Pasal 4(2) Rp13.250.000; Cr Kas/Bank Rp541.750.000",
            "Dr Bangunan Dalam Pengerjaan Rp500.000.000; Dr PPN Masukan Rp55.000.000 / Cr Utang PPh Pasal 23 Rp10.000.000; Cr Kas/Bank Rp545.000.000",
            "Dr Beban Konstruksi Rp500.000.000; Dr PPN Masukan Rp55.000.000 / Cr Utang PPh Final 4(2) Rp20.000.000; Cr Kas/Bank Rp535.000.000",
        ],
        "Sesuai PP 9/2022, tarif PPh Final jasa pelaksanaan konstruksi dengan SBU kualifikasi Kecil adalah 1,75% (Rp8.750.000). Karena pembangunan aset, DPP Rp500 jt dikapitalisasi ke Bangunan Dalam Pengerjaan dan PPN Masukan Rp55 jt dikreditkan.",
    ))
    items.append((
        CH_BADAN, "B", "kasus", "",
        "Melanjutkan kasus PT Karya Konstruksi (pelaksana ber-SBU Kecil, tarif PPh Final 1,75%) atas termin Rp500.000.000 + PPN Rp55.000.000 tersebut, bagaimana jurnal yang dicatat di sisi PT Karya Konstruksi selaku KONTRAKTOR?",
        "Dr Kas/Bank Rp546.250.000; Dr Beban PPh Final Pasal 4(2) Rp8.750.000 / Cr Pendapatan Konstruksi Rp500.000.000; Cr PPN Keluaran Rp55.000.000",
        [
            "Dr Kas/Bank Rp546.250.000; Dr PPh 4(2) Dibayar Dimuka Rp8.750.000 / Cr Pendapatan Konstruksi Rp500.000.000; Cr PPN Keluaran Rp55.000.000",
            "Dr Kas/Bank Rp541.750.000; Dr Beban PPh Final Pasal 4(2) Rp13.250.000 / Cr Pendapatan Konstruksi Rp500.000.000; Cr PPN Keluaran Rp55.000.000",
            "Dr Kas/Bank Rp545.000.000; Dr PPh 23 Dibayar Dimuka Rp10.000.000 / Cr Pendapatan Konstruksi Rp500.000.000; Cr PPN Keluaran Rp55.000.000",
        ],
        "Sisi kontraktor (SBU Kecil 1,75% = Rp8.750.000) mengakui Pendapatan Rp500 jt, PPN Keluaran Rp55 jt, Kas diterima Rp546.250.000, dan Beban PPh Final Pasal 4(2) Rp8.750.000 (tidak boleh dicatat sebagai kredit pajak PPh Dibayar Dimuka).",
    ))
    items.append((
        CH_BADAN, "B", "jebakan", "",
        "PT Mega (PKP) memakai jasa pelaksanaan konstruksi CV Polos (PKP) yang TIDAK memiliki Sertifikat Badan Usaha (SBU) senilai DPP Rp200.000.000 + PPN Rp22.000.000 untuk renovasi kantor. Berapa tarif PPh dan jurnal sisi PT Mega selaku PENGGUNA JASA?",
        "Dr Aset/Beban Renovasi Rp200.000.000; Dr PPN Masukan Rp22.000.000 / Cr Utang PPh Final Pasal 4(2) Rp8.000.000; Cr Kas/Bank Rp214.000.000",
        [
            "Dr Aset/Beban Renovasi Rp200.000.000; Dr PPN Masukan Rp22.000.000 / Cr Utang PPh Final Pasal 4(2) Rp5.300.000; Cr Kas/Bank Rp216.700.000",
            "Dr Aset/Beban Renovasi Rp200.000.000; Dr PPN Masukan Rp22.000.000 / Cr Utang PPh Pasal 23 Rp4.000.000; Cr Kas/Bank Rp218.000.000",
            "Dr Aset/Beban Renovasi Rp200.000.000; Dr PPN Masukan Rp22.000.000 / Cr Utang PPh Final Pasal 4(2) Rp12.000.000; Cr Kas/Bank Rp210.000.000",
        ],
        "Menurut PP 9/2022, jasa pelaksanaan konstruksi oleh penyedia yang TIDAK memiliki SBU dikenai PPh Final 4(2) tarif 4% (bukan 2,65% ataupun PPh 23 2%). 4% × Rp200 jt = Rp8.000.000.",
    ))
    items.append((
        CH_BADAN, "B", "kasus", "",
        "PT Arsitek (PKP, memiliki SBU) memberikan jasa perencanaan/pengawasan konstruksi kepada PT Developer (PKP) senilai Rp100.000.000 + PPN Rp11.000.000 (PP 9/2022). Bagaimana jurnal pencatatan tunai di sisi PT Arsitek selaku PENJUAL?",
        "Dr Kas/Bank Rp107.500.000; Dr Beban PPh Final Pasal 4(2) Rp3.500.000 / Cr Pendapatan Jasa Konstruksi Rp100.000.000; Cr PPN Keluaran Rp11.000.000",
        [
            "Dr Kas/Bank Rp107.500.000; Dr PPh 23 Dibayar Dimuka Rp3.500.000 / Cr Pendapatan Jasa Konstruksi Rp100.000.000; Cr PPN Keluaran Rp11.000.000",
            "Dr Kas/Bank Rp105.000.000; Dr Beban PPh Final Pasal 4(2) Rp6.000.000 / Cr Pendapatan Jasa Konstruksi Rp100.000.000; Cr PPN Keluaran Rp11.000.000",
            "Dr Kas/Bank Rp108.350.000; Dr Beban PPh Final Pasal 4(2) Rp2.650.000 / Cr Pendapatan Jasa Konstruksi Rp100.000.000; Cr PPN Keluaran Rp11.000.000",
        ],
        "Sesuai PP 9/2022, tarif jasa konsultansi (perencanaan/pengawasan) konstruksi bagi penyedia ber-SBU adalah 3,5% final (Rp3,5 jt; bila tidak punya SBU 6%). Dicatat sebagai Beban PPh Final Pasal 4(2) di sisi penjual.",
    ))
    items.append((
        CH_BADAN, "B", "kasus", "",
        "PT Properti (PKP) menyewakan gudang selama 1 tahun senilai total faktur Rp222.000.000 (SUDAH TERMASUK PPN 11%) dibayar penuh pada 1 Januari 2026 kepada PT Kargo (PKP). Jika PT Properti mengakui pendapatan secara bulanan, bagaimana jurnal yang dicatat pada 1 Januari 2026?",
        "Dr Kas/Bank Rp202.000.000; Dr PPh Final Pasal 4(2) Dibayar Dimuka/Tangguhan Sewa Rp20.000.000 / Cr Pendapatan Sewa Diterima Dimuka Rp200.000.000; Cr PPN Keluaran Rp22.000.000",
        [
            "Dr Kas/Bank Rp199.800.000; Dr Beban PPh Final 4(2) Rp22.200.000 / Cr Pendapatan Sewa Diterima Dimuka Rp200.000.000; Cr PPN Keluaran Rp22.000.000",
            "Dr Kas/Bank Rp218.000.000; Dr PPh 23 Dibayar Dimuka Rp4.000.000 / Cr Pendapatan Sewa Diterima Dimuka Rp200.000.000; Cr PPN Keluaran Rp22.000.000",
            "Dr Kas/Bank Rp222.000.000 / Cr Pendapatan Sewa Diterima Dimuka Rp200.000.000; Cr PPN Keluaran Rp22.000.000",
        ],
        "DPP = 100/111 × Rp222 jt = Rp200 jt, PPN Keluaran = Rp22 jt. PPh 4(2) 10% = Rp20 jt, sehingga kas diterima Rp222 jt - Rp20 jt = Rp202 jt. Karena diakui sebagai Pendapatan Diterima Dimuka saat awal sewa, PPh final dialokasikan sejalan amortisasi (atau dibebankan proporsional setiap bulan).",
    ))
    items.append((
        CH_BADAN, "B", "hitungan", "",
        "PT Mall (PKP) menagih sewa tenant + service charge + penggantian listrik/air (digabungkan dalam kontrak sewa ruangan) senilai Rp120.000.000 + PPN 11% (Rp13.200.000) kepada PT Butik (PKP). Berapa Utang PPh Final Pasal 4(2) yang harus dipotong PT Butik saat menjurnal transaksi tersebut?",
        "Rp12.000.000",
        ["Rp13.320.000", "Rp2.400.000", "Rp10.000.000"],
        "Berdasarkan PP 34/2017, jumlah bruto nilai persewaan tanah dan/atau bangunan meliputi seluruh biaya perawatan, pemeliharaan, keamanan, fasilitas lain, maupun service charge yang dibayarkan penyewa, sehingga 10% × Rp120.000.000 = Rp12.000.000.",
    ))
    items.append((
        CH_BADAN, "B", "konsep", "",
        "Pada akhir tahun pajak, dalam pembukuan PT Sukses terdapat akun 'Pendapatan Sewa Gudang (Final)' Rp200.000.000 dan 'Beban PPh Final Pasal 4(2)' Rp20.000.000. Bagaimana perlakuan rekonsiliasi fiskal keduanya pada SPT Tahunan PPh Badan Form 1771?",
        "Pendapatan Sewa Gudang dikoreksi fiskal NEGATIF Rp200.000.000 dan Beban PPh Final dikoreksi fiskal POSITIF Rp20.000.000",
        [
            "Keduanya dikoreksi fiskal NEGATIF karena merupakan penghasilan final",
            "Pendapatan dikoreksi NEGATIF Rp200.000.000, sedangkan Beban PPh Final Rp20.000.000 boleh dibiayakan (deductible)",
            "Pendapatan tetap kena PPh Badan 22% dan PPh Final Rp20.000.000 dijadikan kredit pajak Pasal 28A",
        ],
        "Sesuai PP 94/2010 dan PSAK/fiskal, penghasilan dikenai PPh Final dikeluarkan lewat koreksi fiskal NEGATIF, dan biaya terkait penghasilan final (termasuk Beban PPh Final) tidak dapat dikurangkan sehingga dikoreksi fiskal POSITIF.",
    ))

    # ------------------------------------------------------------------
    # 1C. Gross-Up vs Net (Ditanggung Pembeli) + PPN — 8 soal
    # ------------------------------------------------------------------
    items.append((
        CH_BADAN, "B", "hitungan", "",
        "PT Vendor (PKP, ber-NPWP) menginginkan nilai jasa konsultansi (DPP) bersih setelah dipotong PPh 23 (2%) tetap sebesar Rp98.000.000 sehingga disepakati skema GROSS-UP dengan PT Klien (PKP). Sesuai PMK 131/2024 (PPN 11%), berapa nilai PPN Keluaran dan Kas bersih yang diterima PT Vendor?",
        "DPP Gross-Up Rp100.000.000; PPN Keluaran Rp11.000.000; Kas diterima PT Vendor Rp109.000.000",
        [
            "DPP Rp98.000.000; PPN Keluaran Rp10.780.000; Kas diterima Rp108.780.000",
            "DPP Gross-Up Rp100.000.000; PPN Keluaran Rp10.780.000; Kas diterima Rp108.780.000",
            "DPP Gross-Up Rp99.960.000; PPN Keluaran Rp10.995.600; Kas diterima Rp108.955.600",
        ],
        "Rumus Gross-Up: DPP = Rp98.000.000 / (1 - 0,02) = Rp100.000.000. PPh 23 = 2% × Rp100 jt = Rp2.000.000. PPN (11% PMK 131/2024) dihitung dari DPP di faktur pajak (Rp100 jt) = Rp11.000.000. Kas diterima vendor = Rp100 jt + Rp11 jt - Rp2 jt = Rp109.000.000 (neto DPP Rp98 jt + PPN Rp11 jt).",
    ))
    items.append((
        CH_BADAN, "B", "kasus", "",
        "Pada transaksi skema GROSS-UP di atas (nilai DPP bersih Rp98.000.000 di-gross-up menjadi DPP kontrak Rp100.000.000, PPN 11% = Rp11.000.000, PPh 23 = Rp2.000.000), bagaimana jurnal lengkap di pembukuan PT Klien selaku PEMBELI?",
        "Dr Beban Jasa Konsultan Rp100.000.000; Dr PPN Masukan Rp11.000.000 / Cr Utang PPh Pasal 23 Rp2.000.000; Cr Kas/Bank Rp109.000.000",
        [
            "Dr Beban Jasa Konsultan Rp98.000.000; Dr PPN Masukan Rp10.780.000; Dr Beban Pajak PPh 23 Rp2.000.000 / Cr Utang PPh 23 Rp2.000.000; Cr Kas Rp108.780.000",
            "Dr Beban Jasa Konsultan Rp100.000.000; Dr PPN Masukan Rp11.000.000 / Cr Kas/Bank Rp111.000.000",
            "Dr Beban Jasa Konsultan Rp98.000.000; Dr Tunjangan Pajak Rp2.000.000; Dr PPN Masukan Rp10.780.000 / Cr Kas Rp108.780.000; Cr Utang PPh 23 Rp2.000.000",
        ],
        "Dalam metode Gross-Up, nilai kontrak/imbalan jasa dinaikkan sehingga seluruh Rp100 jt dicatat sebagai Beban Jasa (deductible sepanjang memenuhi 3M & harga wajar), PPN Masukan 11% × Rp100 jt = Rp11 jt, dan PPh 23 dipotong Rp2 jt.",
    ))
    items.append((
        CH_BADAN, "B", "jebakan", "",
        "PT Klien (PKP) memakai jasa perbaikan mesin Rp100.000.000 + PPN 11% (Rp11.000.000) dengan kontrak NET (tanpa gross-up), namun PT Klien MENANGGUNG SENDIRI PPh 23 sebesar Rp2.000.000 dengan membayar penuh Rp111.000.000 kepada vendor dan menyetor Rp2.000.000 ke kas negara. Bagaimana jurnal PT Klien dan dampak fiskalnya?",
        "Dr Beban Jasa Rp100.000.000; Dr PPN Masukan Rp11.000.000; Dr Beban PPh 23 Ditanggung Rp2.000.000 / Cr Kas Rp111.000.000; Cr Utang PPh 23 Rp2.000.000 (Beban PPh 23 Rp2 jt dikoreksi fiskal POSITIF)",
        [
            "Dr Beban Jasa Rp102.000.000; Dr PPN Masukan Rp11.000.000 / Cr Kas Rp111.000.000; Cr Utang PPh 23 Rp2.000.000 (seluruh Rp102 jt deductible)",
            "Dr Beban Jasa Rp100.000.000; Dr PPN Masukan Rp11.000.000 / Cr Kas Rp109.000.000; Cr Utang PPh 23 Rp2.000.000",
            "Dr Beban Jasa Rp100.000.000; Dr PPN Masukan Rp11.000.000; Dr PPh 23 Dibayar Dimuka Rp2.000.000 / Cr Kas Rp113.000.000",
        ],
        "Pajak Penghasilan yang ditanggung pemberi/pembeli tanpa masuk sebagai tambahan nilai imbalan kontrak (tidak di-gross-up) merupakan Beban Pajak yang tidak boleh dikurangkan sesuai Pasal 9 ayat (1) huruf h UU PPh (koreksi fiskal POSITIF).",
    ))
    items.append((
        CH_BADAN, "B", "hitungan", "",
        "Pemilik gedung (PKP) mensyaratkan uang sewa ruangan bersih (setelah potong PPh Final 4(2) 10%, sebelum PPN) yang harus diterimanya adalah Rp180.000.000 dengan skema GROSS-UP oleh penyewa PT Mapan (PKP). Berapa DPP Sewa pada Faktur Pajak, PPN 11%, Utang PPh 4(2), dan total Kas dibayar PT Mapan?",
        "DPP Rp200.000.000; PPN Rp22.000.000; PPh 4(2) Rp20.000.000; Kas dibayar Rp202.000.000",
        [
            "DPP Rp198.000.000; PPN Rp21.780.000; PPh 4(2) Rp19.800.000; Kas dibayar Rp199.980.000",
            "DPP Rp200.000.000; PPN Rp19.800.000; PPh 4(2) Rp20.000.000; Kas dibayar Rp199.800.000",
            "DPP Rp180.000.000; PPN Rp19.800.000; PPh 4(2) Rp18.000.000; Kas dibayar Rp181.800.000",
        ],
        "Gross-Up PPh Final 10%: DPP = Rp180.000.000 / (1 - 0,10) = Rp200.000.000. PPh 4(2) = 10% × Rp200 jt = Rp20 jt. PPN 11% × Rp200 jt = Rp22 jt. Kas diterima pemilik = Rp200 jt - Rp20 jt + Rp22 jt = Rp202.000.000 (bersih Rp180 jt + PPN Rp22 jt).",
    ))
    items.append((
        CH_BADAN, "B", "kasus", "",
        "Dari sewa gedung skema GROSS-UP di atas (DPP Rp200.000.000, PPN 11% = Rp22.000.000, PPh 4(2) 10% = Rp20.000.000), bagaimana jurnal yang benar dicatat di sisi PEMILIK GEDUNG selaku PENJUAL?",
        "Dr Kas/Bank Rp202.000.000; Dr Beban PPh Final Pasal 4(2) Rp20.000.000 / Cr Pendapatan Sewa Rp200.000.000; Cr PPN Keluaran Rp22.000.000",
        [
            "Dr Kas/Bank Rp202.000.000 / Cr Pendapatan Sewa Rp180.000.000; Cr PPN Keluaran Rp22.000.000 (tanpa mencatat PPh Final)",
            "Dr Kas/Bank Rp202.000.000; Dr PPh 4(2) Dibayar Dimuka Rp20.000.000 / Cr Pendapatan Sewa Rp200.000.000; Cr PPN Keluaran Rp22.000.000",
            "Dr Kas/Bank Rp199.800.000; Dr Beban PPh Final 4(2) Rp20.000.000 / Cr Pendapatan Sewa Rp198.000.000; Cr PPN Keluaran Rp21.800.000",
        ],
        "Pemilik mencatat Pendapatan Sewa sesuai DPP faktur pajak setelah gross-up (Rp200 jt), PPN Keluaran Rp22 jt, Kas masuk Rp202 jt, dan Beban PPh Final 4(2) Rp20 jt.",
    ))
    items.append((
        CH_BADAN, "B", "hitungan", "",
        "Sebuah perusahaan memakai jasa arsitek ber-NPWP berbentuk badan dengan SBU (PPh Final 4(2) jasa konsultansi konstruksi 3,5%). Jika disepakati nilai bersih setelah potong PPh (sebelum PPN) adalah Rp193.000.000 secara Gross-Up, berapa DPP kontrak bruto setelah di-gross-up?",
        "Rp200.000.000",
        ["Rp199.755.000", "Rp196.500.000", "Rp212.300.000"],
        "DPP Gross-Up = Rp193.000.000 / (1 - 0,035) = Rp193.000.000 / 0,965 = Rp200.000.000. Bukti potong PPh 4(2) 3,5% × Rp200 jt = Rp7.000.000, sehingga neto yang diterima arsitek tepat Rp193.000.000.",
    ))
    items.append((
        CH_BADAN, "B", "konsep", "",
        "Mengapa pada pembukuan pembeli, skema pembayaran PPh 23 secara GROSS-UP lebih menguntungkan secara fiskal dibandingkan skema PPh 23 DITANGGUNG pembeli (Net)?",
        "Karena pada Gross-Up, selisih kenaikan nilai jasa menjadi bagian dari harga perolehan jasa (deductible expense sepanjang terkait 3M), sedangkan PPh ditanggung langsung dikoreksi positif (non-deductible)",
        [
            "Karena pada Gross-Up pembeli tidak perlu menyetorkan PPh 23 ke kas negara",
            "Karena pada Gross-Up PPN Masukan tidak perlu dipungut atas selisih gross-up",
            "Karena PPh 23 yang ditanggung pembeli boleh dijadikan kredit pajak di SPT Tahunan Pembeli",
        ],
        "Pasal 9 ayat (1) huruf h UU PPh melarang pembebanan PPh yang ditanggung perusahaan, sedangkan tambahan nilai kontrak melalui mekanisme gross-up merupakan imbalan jasa yang sah sehingga dapat dibiayakan (selama wajar dan berhubungan dengan 3M).",
    ))
    items.append((
        CH_BADAN, "B", "kasus", "",
        "PT Elang (PKP) menyewa ruang pameran kepada PT Gedung (PKP) dengan kontrak neto Rp90.000.000 (sewa) dan PPN Rp9.900.000; PT Elang membayar Rp99.900.000 penuh dan MENANGGUNG PPh 4(2) Rp9.000.000 (tanpa gross-up). Bagaimana jurnal PT Elang?",
        "Dr Beban Sewa Rp90.000.000; Dr PPN Masukan Rp9.900.000; Dr Beban Pajak PPh 4(2) Ditanggung Rp9.000.000 / Cr Kas Rp99.900.000; Cr Utang PPh 4(2) Rp9.000.000",
        [
            "Dr Beban Sewa Rp99.000.000; Dr PPN Masukan Rp9.900.000 / Cr Kas Rp99.900.000; Cr Utang PPh 4(2) Rp9.000.000",
            "Dr Beban Sewa Rp90.000.000; Dr PPN Masukan Rp9.900.000 / Cr Kas Rp90.900.000; Cr Utang PPh 4(2) Rp9.000.000",
            "Dr Beban Sewa Rp99.900.000; Dr PPh 4(2) Dibayar Dimuka Rp9.000.000 / Cr Kas Rp108.900.000",
        ],
        "Karena PPh 4(2) Rp9 jt (10% × Rp90 jt) ditanggung tanpa menaikkan kontrak gross-up, pembeli mencatatnya terpisah di akun Beban Pajak PPh 4(2) Ditanggung (dikoreksi positif di SPT Badan) dan membayar Rp99,9 jt ke pemilik serta menyetor Rp9 jt ke negara.",
    ))

    # ------------------------------------------------------------------
    # 1D. Pembeli Non-PKP / PM Tidak Dapat Dikreditkan — 6 soal
    # ------------------------------------------------------------------
    items.append((
        CH_BADAN, "B", "jebakan", "",
        "PT Dagang (BELUM dikukuhkan sebagai PKP, atau bergerak di bidang penyerahan dibebaskan PPN) membeli jasa konsultan pajak dari KAP Sejahtera (PKP) senilai DPP Rp50.000.000 + PPN Rp5.500.000 secara tunai. Bagaimana jurnal PT Dagang selaku PEMBELI?",
        "Dr Beban Jasa Konsultan Rp55.500.000 / Cr Utang PPh Pasal 23 Rp1.000.000; Cr Kas/Bank Rp54.500.000",
        [
            "Dr Beban Jasa Konsultan Rp50.000.000; Dr PPN Masukan Rp5.500.000 / Cr Utang PPh 23 Rp1.000.000; Cr Kas/Bank Rp54.500.000",
            "Dr Beban Jasa Konsultan Rp55.500.000 / Cr Utang PPh 23 Rp1.110.000; Cr Kas/Bank Rp54.390.000",
            "Dr Beban Jasa Konsultan Rp50.000.000 / Cr Utang PPh 23 Rp1.000.000; Cr Kas/Bank Rp49.000.000",
        ],
        "Karena PT Dagang Non-PKP, PPN Masukan Rp5,5 jt TIDAK dapat dikreditkan sehingga dikapitalisasi menjadi beban (total Beban Jasa Rp55,5 jt) dan boleh dibiayakan (PM 9 ayat 9a). Namun dasar pemotongan PPh 23 tetap DPP murni Rp50 jt × 2% = Rp1.000.000!",
    ))
    items.append((
        CH_BADAN, "B", "jebakan", "",
        "PT Surya (PKP) membeli 1 unit SEDAN untuk kendaraan dinas Direktur Utama (dibawa pulang untuk keperluan operasional & pribadi, kelompok 2) seharga DPP Rp600.000.000 + PPN 11% (Rp66.000.000) secara tunai dari dealer PKP. Bagaimana perlakuan akuntansi PPN Masukan Rp66.000.000?",
        "Dikapitalisasi ke harga perolehan kendaraan: Dr Kendaraan Rp666.000.000 / Cr Kas/Bank Rp666.000.000 (dan disusutkan 100% sesuai PMK 72/2023)",
        [
            "Dicatat ke Dr Kendaraan Rp600.000.000; Dr PPN Masukan Dapat Dikreditkan Rp66.000.000 / Cr Kas Rp666.000.000",
            "Dicatat Dr Kendaraan Rp600.000.000; Dr Beban PPN Rp66.000.000 (koreksi positif 50% sesuai KEP-220/PJ/2002)",
            "Dicatat Dr Kendaraan Rp300.000.000; Dr PPN Masukan Rp33.000.000 karena hanya boleh diakui 50%",
        ],
        "Pasal 9 ayat (8) huruf c UU PPN melarang pengkreditan Pajak Masukan atas perolehan & pemeliharaan kendaraan bermotor berupa sedan dan station wagon (kecuali barang dagangan/disewakan), sehingga PPN Masukan dikapitalisasi ke harga perolehan aset (Rp666 jt). Ingat pula KEP-220 sudah dicabut PER-8/PJ/2025.",
    ))
    items.append((
        CH_BADAN, "B", "kasus", "",
        "PT Karya menyerahkan jasa konsultansi kepada Bank Aman (PKP yang mayoritas penyerahannya dibebaskan dari PPN) dengan DPP Rp100.000.000 + PPN 11% (Rp11.000.000). Jika atas transaksi Bank Aman PPN Masukan tidak dapat dikreditkan, bagaimana jurnal di sisi BANK AMAN?",
        "Dr Beban Jasa Konsultan Rp111.000.000 / Cr Utang PPh Pasal 23 Rp2.000.000; Cr Kas/Bank Rp109.000.000",
        [
            "Dr Beban Jasa Konsultan Rp100.000.000; Dr PPN Masukan Rp11.000.000 / Cr Utang PPh 23 Rp2.220.000; Cr Kas Rp108.780.000",
            "Dr Beban Jasa Konsultan Rp100.000.000 / Cr Utang PPh 23 Rp2.000.000; Cr Kas Rp98.000.000 (bank dibebaskan membayar PPN)",
            "Dr Beban Jasa Konsultan Rp111.000.000 / Cr Utang PPh 23 Rp2.220.000; Cr Kas Rp108.780.000",
        ],
        "Bank tetap wajib membayar PPN kepada vendor PKP karena jasa konsultan terutang PPN, lalu karena PM tidak dapat dikreditkan di usaha jasa keuangan yang dibebaskan PPN, PPN Rp11 jt dikapitalisasi ke Beban Jasa (Rp111 jt). PPh 23 tetap 2% × DPP murni = Rp2 jt.",
    ))
    items.append((
        CH_BADAN, "B", "jebakan", "",
        "PT Mitra (PKP) mengkreditkan Faktur Pajak Masukan Rp22.000.000 pada Masa Januari 2026 atas pembelian bahan baku Rp200.000.000, namun ternyata Faktur Pajak tersebut CACAT formal (tidak mencantumkan identitas pembeli yang benar) sehingga tidak dapat dikreditkan secara fiskal. Bagaimana jurnal reklasifikasi atas PPN Masukan yang tidak dapat dikreditkan karena kelalaian formal ini?",
        "Dr Beban Pajak / HPP (PPN Tak Dapat Dikreditkan) Rp22.000.000 / Cr PPN Masukan Rp22.000.000 — dan secara fiskal dikoreksi POSITIF jika akibat Faktur Pajak cacat/tidak sah",
        [
            "Dr PPN Keluaran Rp22.000.000 / Cr PPN Masukan Rp22.000.000",
            "Dr Kas Rp22.000.000 / Cr PPN Masukan Rp22.000.000",
            "Tidak perlu dijurnal karena seluruh PPN Masukan otomatis menjadi deductible expense tanpa syarat",
        ],
        "Berdasarkan PP 94/2010 Pasal 10, PPN Masukan yang tidak dapat dikreditkan boleh dibebankan KECUALI untuk pengeluaran yang termasuk Pasal 9 ayat (1) atau jika Faktur Pajaknya cacat/tidak memenuhi syarat formal yang tidak dapat dibuktikan kebenaran transaksinya.",
    ))
    items.append((
        CH_BADAN, "B", "kasus", "",
        "PT Jasa (PKP) melakukan perbaikan gedung kantor milik Yayasan Pendidikan Sosial (Non-PKP, sudah punya NPWP) senilai Rp100.000.000 + PPN Rp11.000.000 (kualifikasi SBU Menengah, tarif PPh Final 2,65%). Bagaimana jurnal di sisi PT JASA selaku KONTRAKTOR?",
        "Dr Kas/Bank Rp108.350.000; Dr Beban PPh Final Pasal 4(2) Rp2.650.000 / Cr Pendapatan Jasa Konstruksi Rp100.000.000; Cr PPN Keluaran Rp11.000.000",
        [
            "Dr Kas/Bank Rp111.000.000 / Cr Pendapatan Konstruksi Rp100.000.000; Cr PPN Keluaran Rp11.000.000 (PT Jasa setor sendiri PPh 4(2) sehingga perlu jurnal Dr Beban PPh Final Rp2.650.000 / Cr Utang PPh 4(2) Rp2.650.000 juga)",
            "Dr Kas/Bank Rp109.000.000; Dr Beban PPh 23 Rp2.000.000 / Cr Pendapatan Konstruksi Rp100.000.000; Cr PPN Keluaran Rp11.000.000",
            "Dr Kas/Bank Rp98.250.000; Dr PPh 4(2) Dibayar Dimuka Rp1.750.000 / Cr Pendapatan Konstruksi Rp100.000.000",
        ],
        "Yayasan sebagai badan merupakan pemotong PPh Pasal 4(2) atas jasa konstruksi (2,65% × Rp100 jt = Rp2.650.000) dan tetap membayar PPN 11% (Rp11 jt) meski Yayasan Non-PKP. Sisi PT Jasa mengakui Kas Rp108.350.000 dan Beban PPh Final Rp2.650.000.",
    ))
    items.append((
        CH_BADAN, "B", "kasus", "",
        "Koperasi Simpan Pinjam Non-PKP menyewa mobil boks dari PT Rental (PKP, ber-NPWP) seharga Rp30.000.000 + PPN 11% (Rp3.300.000) untuk operasional. Bagaimana jurnal Koperasi Non-PKP selaku PENYEWA/PEMOTONG?",
        "Dr Beban Sewa Kendaraan Rp33.300.000 / Cr Utang PPh Pasal 23 Rp600.000; Cr Kas/Bank Rp32.700.000",
        [
            "Dr Beban Sewa Kendaraan Rp30.000.000; Dr PPN Masukan Rp3.300.000 / Cr Utang PPh 23 Rp600.000; Cr Kas/Bank Rp32.700.000",
            "Dr Beban Sewa Kendaraan Rp33.300.000 / Cr Utang PPh 23 Rp666.000; Cr Kas/Bank Rp32.634.000",
            "Dr Beban Sewa Kendaraan Rp30.000.000 / Cr Utang PPh 4(2) Rp3.000.000; Cr Kas/Bank Rp27.000.000",
        ],
        "Koperasi sebagai Wajib Pajak Badan tetap wajib memotong PPh 23 (2% × Rp30 jt = Rp600 rb). Karena Koperasi Non-PKP, PPN Rp3,3 jt ditambahkan langsung ke Beban Sewa sehingga Beban Rp33,3 jt, Utang PPh 23 Rp600 rb, dan Kas Rp32,7 jt.",
    ))

    # ------------------------------------------------------------------
    # 1E. Transaksi WAPU (Instansi Pemerintah Kode 02 / BUMN Kode 03) — 5 soal
    # ------------------------------------------------------------------
    items.append((
        CH_POT, "B", "jebakan", "",
        "PT Suplai (PKP) menjual perlengkapan kantor senilai DPP Rp100.000.000 (Faktur Pajak Kode 02 — Instansi Pemerintah sebagai WAPU PPN, PPN 11% = Rp11.000.000) yang dibayar lewat bendahara pemerintah. PPh 22 dipungut 1,5% oleh bendahara. Berapa kas yang ditransfer ke PT Suplai?",
        "Rp98.500.000 (DPP Rp100.000.000 dikurangi PPh Pasal 22 sebesar Rp1.500.000; PPN Rp11.000.000 disetor langsung oleh Bendahara WAPU)",
        [
            "Rp109.500.000 (DPP + PPN - PPh Pasal 22 Rp1.500.000)",
            "Rp111.000.000 (karena instansi pemerintah tidak memungut PPh 22 atas ATK)",
            "Rp89.000.000 (DPP dikurangi PPN Rp11.000.000)",
        ],
        "Pada penyerahan kepada Instansi Pemerintah (Kode 02) di atas Rp2 juta (PMK 58/2022 & PMK 51/2025), Bendahara memungut PPh 22 1,5% (Rp1,5 jt) DAN memungut serta menyetor sendiri PPN 11% (Rp11 jt). Rekanan hanya menerima transfer Rp100 jt - Rp1,5 jt = Rp98.500.000.",
    ))
    items.append((
        CH_BADAN, "B", "kasus", "",
        "Berdasarkan penjualan BKP senilai DPP Rp100.000.000 ke Instansi Pemerintah WAPU (Kode 02, PPN Rp11.000.000 dipungut WAPU, PPh 22 dipungut 1,5% = Rp1.500.000) dengan kas diterima Rp98.500.000, bagaimana jurnal yang tepat dicatat di sisi PT Suplai selaku PENJUAL?",
        "Dr Kas/Bank Rp98.500.000; Dr PPh Pasal 22 Dibayar Dimuka Rp1.500.000; Dr PPN Keluaran - Dipungut WAPU Rp11.000.000 / Cr Penjualan Rp100.000.000; Cr PPN Keluaran Rp11.000.000",
        [
            "Dr Kas/Bank Rp109.500.000; Dr PPh 22 Dibayar Dimuka Rp1.500.000 / Cr Penjualan Rp100.000.000; Cr PPN Keluaran Rp11.000.000",
            "Dr Kas/Bank Rp98.500.000; Dr Beban PPh Final 22 Rp1.500.000 / Cr Penjualan Rp100.000.000",
            "Dr Kas/Bank Rp98.500.000; Dr Utang PPh 22 Rp1.500.000 / Cr Penjualan Rp89.000.000; Cr PPN Keluaran Rp11.000.000",
        ],
        "Karena PPN Rp11 jt disetor oleh WAPU (tidak mengurangi kewajiban pelaporan SPT PPN rekanan), pembukuan penjual menihilkan PPN Keluaran melalui akun kontra PPN Keluaran Dipungut WAPU, mencatat PPh 22 Dibayar Dimuka Rp1,5 jt (bukan final!), dan Kas Rp98,5 jt.",
    ))
    items.append((
        CH_BADAN, "B", "kasus", "",
        "PT Jasa Konsultan (PKP) menyerahkan jasa konsultansi bisnis kepada sebuah BUMN (WAPU Kode 03, transaksi > Rp10 juta) dengan DPP Rp200.000.000 + PPN 11% (Rp22.000.000). BUMN memotong PPh Pasal 23 sebesar 2%. Bagaimana jurnal saat pelunasan diterima PT Jasa Konsultan?",
        "Dr Kas/Bank Rp196.000.000; Dr PPh Pasal 23 Dibayar Dimuka Rp4.000.000; Dr PPN Keluaran - Dipungut WAPU Rp22.000.000 / Cr Pendapatan Jasa Rp200.000.000; Cr PPN Keluaran Rp22.000.000",
        [
            "Dr Kas/Bank Rp218.000.000; Dr PPh 23 Dibayar Dimuka Rp4.000.000 / Cr Pendapatan Jasa Rp200.000.000; Cr PPN Keluaran Rp22.000.000",
            "Dr Kas/Bank Rp197.000.000; Dr PPh 22 Dibayar Dimuka Rp3.000.000 / Cr Pendapatan Jasa Rp200.000.000",
            "Dr Kas/Bank Rp196.000.000; Dr Beban PPh 23 Rp4.000.000 / Cr Pendapatan Jasa Rp178.000.000; Cr PPN Keluaran Rp22.000.000",
        ],
        "Untuk BUMN WAPU (Kode 03 > Rp10 jt), BUMN memungut & menyetor PPN Rp22 jt sendiri sekaligus memotong PPh 23 (2% × Rp200 jt = Rp4 jt) atas jasa konsultansi, sehingga kas masuk ke penjual Rp200 jt - Rp4 jt = Rp196 jt.",
    ))
    items.append((
        CH_POT, "B", "jebakan", "",
        "PT Kertas (PKP) menjual alat tulis kantor kepada PT PLN (BUMN WAPU Kode 03) dengan DPP Rp8.000.000 (SUDAH termasuk keuntungan, belum PPN). Karena total termasuk PPN Rp8.880.000 TIDAK melebihi Rp10.000.000, bagaimana kewajiban pemungutan PPN dan PPh 22?",
        "BUMN TIDAK memungut PPN & PPh 22; PT Kertas menerbitkan Faktur Pajak Kode 01 dan menerima penuh Rp8.880.000 (menyetor PPN Keluaran Rp880.000 sendiri)",
        [
            "BUMN wajib memungut PPN (Kode 03) dan PPh 22 (1,5%) karena berlaku untuk semua nilai penyerahan ke BUMN",
            "PT Kertas memotong PPh 23 atas tagihan tersebut dan menerbitkan Faktur Pajak Kode 02",
            "Penyerahan di bawah Rp10.000.000 kepada BUMN dibebaskan dari pengenaan PPN (Kode 08)",
        ],
        "Menurut PMK 8/PMK.03/2021 jo. PMK 51/2025, batas pengecualian pemungutan PPN & PPh 22 oleh BUMN adalah jumlah pembayaran <= Rp10.000.000 termasuk PPN (tidak dipecah-pecah). Maka PKP penjual wajib memungut PPN sendiri pakai Kode 01.",
    ))
    items.append((
        CH_BADAN, "B", "kasus", "",
        "Di sisi BUMN (WAPU Kode 03) yang menerima jasa pemeliharaan gedung senilai DPP Rp100.000.000 + PPN Rp11.000.000 dari vendor PKP dan membayar tunai, bagaimana jurnal pembukuan BUMN tersebut?",
        "Dr Beban Pemeliharaan Rp100.000.000; Dr PPN Masukan Rp11.000.000 / Cr Utang PPh Pasal 23 Rp2.000.000; Cr Utang PPN WAPU Rp11.000.000; Cr Kas/Bank Rp98.000.000",
        [
            "Dr Beban Pemeliharaan Rp100.000.000; Dr PPN Masukan Rp11.000.000 / Cr Utang PPh 23 Rp2.000.000; Cr Kas/Bank Rp109.000.000",
            "Dr Beban Pemeliharaan Rp111.000.000 / Cr Utang PPh 23 Rp2.220.000; Cr Kas/Bank Rp108.780.000",
            "Dr Beban Pemeliharaan Rp100.000.000 / Cr Utang PPN WAPU Rp11.000.000; Cr Kas/Bank Rp89.000.000",
        ],
        "Sebagai WAPU Kode 03, BUMN memotong PPh 23 Rp2 jt sekaligus menahan & menyetor PPN Rp11 jt (Utang PPN WAPU) sehingga Kas keluar ke vendor hanya Rp98 jt, sementara faktur pajak tetap dapat dikreditkan ke PPN Masukan Rp11 jt.",
    ))

    # ------------------------------------------------------------------
    # 1F. Jurnal Impor BKP (CIF + Bea Masuk + PPN Impor + PPh 22) — 4 soal
    # ------------------------------------------------------------------
    items.append((
        CH_BADAN, "B", "hitungan", "",
        "PT Importir (PKP, memiliki API) mengimpor barang dagangan bukan barang mewah dengan CIF Rp500.000.000 dan Bea Masuk 10% (Rp50.000.000). Jika PPN Impor 11% dan PPh 22 Impor API 2,5%, berapakah nilai PERSEDIAAN dan total KAS keluar di pelabuhan?",
        "Persediaan Rp550.000.000; PPN Masukan Rp60.500.000; PPh 22 Dibayar Dimuka Rp13.750.000; Total Kas keluar Rp624.250.000",
        [
            "Persediaan Rp610.500.000; PPh 22 Dibayar Dimuka Rp13.750.000; Kas keluar Rp624.250.000",
            "Persediaan Rp550.000.000; PPN Masukan Rp55.000.000; PPh 22 Dibayar Dimuka Rp12.500.000; Kas keluar Rp617.500.000",
            "Persediaan Rp500.000.000; Beban Bea Masuk Rp50.000.000; PPN Masukan Rp60.500.000; PPh 22 Rp41.250.000",
        ],
        "Nilai Impor = CIF Rp500 jt + Bea Masuk Rp50 jt = Rp550.000.000 (masuk ke harga perolehan Persediaan bagi PKP). PPN Masukan Impor = 11% × Rp550 jt = Rp60.500.000. PPh 22 Impor (API) = 2,5% × Rp550 jt = Rp13.750.000 (kredit pajak).",
    ))
    items.append((
        CH_BADAN, "B", "kasus", "",
        "PT Pabrik (PKP, TIDAK memiliki API) mengimpor mesin produksi (bukan barang mewah) dengan CIF Rp1.000.000.000 dan Bea Masuk Rp100.000.000. Bagaimana jurnal pembukuan pajak & aset yang benar saat pelunasan PIB (PMK 131/2024 & PMK 51/2025)?",
        "Dr Mesin Rp1.100.000.000; Dr PPN Masukan Rp121.000.000; Dr PPh Pasal 22 Dibayar Dimuka Rp82.500.000 / Cr Kas/Bank Rp1.303.500.000",
        [
            "Dr Mesin Rp1.100.000.000; Dr PPN Masukan Rp121.000.000; Dr PPh 22 Dibayar Dimuka Rp27.500.000 / Cr Kas/Bank Rp1.248.500.000",
            "Dr Mesin Rp1.000.000.000; Dr Beban Bea Masuk Rp100.000.000; Dr PPN Masukan Rp132.000.000; Dr PPh 22 Rp82.500.000 / Cr Kas Rp1.314.500.000",
            "Dr Mesin Rp1.221.000.000; Dr Beban PPh 22 Impor Rp82.500.000 / Cr Kas/Bank Rp1.303.500.000",
        ],
        "Nilai Impor = Rp1.000 jt + Rp100 jt = Rp1.100 jt (Harga perolehan Mesin). Non-API kena PPh 22 Impor 7,5% × Rp1.100 jt = Rp82.500.000 (PPh 22 Dibayar Dimuka, tetap kredit pajak!) dan PPN Masukan 11% × Rp1.100 jt = Rp121.000.000.",
    ))
    items.append((
        CH_BADAN, "B", "jebakan", "",
        "PT Non-PKP (memiliki API) mengimpor barang elektronik bukan barang mewah dengan Nilai Impor (CIF + BM) Rp400.000.000. Bagaimana perlakuan PPN Impor Rp44.000.000 dan PPh 22 Impor Rp10.000.000 di pembukuannya?",
        "PPN Impor Rp44.000.000 dikapitalisasi ke Persediaan (Persediaan = Rp444.000.000), sedangkan PPh 22 Rp10.000.000 dicatat sebagai PPh Pasal 22 Dibayar Dimuka",
        [
            "Keduanya (PPN Rp44 jt dan PPh 22 Rp10 jt) dikapitalisasi ke Persediaan menjadi Rp454.000.000",
            "Keduanya dicatat sebagai aset Pajak Dibayar Dimuka untuk dikreditkan pada SPT Badan",
            "Non-PKP dibebaskan dari pembayaran PPN Impor saat mengeluarkan barang di pelabuhan",
        ],
        "Non-PKP tetap wajib melunasi PPN Impor saat impor namun tidak dapat mengkreditkannya di SPT PPN sehingga masuk ke harga perolehan persediaan (Rp444 jt). Sementara PPh 22 Impor Rp10 jt tetap menjadi kredit pajak PPh Badan (PPh 22 Dibayar Dimuka).",
    ))
    items.append((
        CH_BADAN, "B", "jebakan", "",
        "PT Kaya (PKP) mengimpor barang TERGOLONG MEWAH (objek PPnBM 20%) dengan Nilai Impor (CIF + Bea Masuk) Rp800.000.000 memakai API. Sesuai PMK 131/2024 dan PMK 51/2025, berapa PPN Impor, PPnBM, dan PPh 22 Impor yang harus dibayar dan dijurnal?",
        "PPN Impor 12% penuh = Rp96.000.000 (PPN Masukan); PPnBM 20% = Rp160.000.000 (dikapitalisasi ke nilai perolehan); PPh 22 Impor 2,5% = Rp20.000.000 (PPh 22 Dibayar Dimuka)",
        [
            "PPN Impor efektif 11% = Rp88.000.000; PPnBM 20% = Rp160.000.000; PPh 22 Impor 2,5% = Rp20.000.000",
            "PPN Impor 12% = Rp115.200.000 (dihitung dari Nilai Impor + PPnBM); PPh 22 = Rp24.000.000",
            "PPN Masukan dan PPnBM kedua-duanya dapat dikreditkan pada SPT Masa PPN sebagai Pajak Masukan",
        ],
        "Menurut PMK 131/2024, impor BKP yang tergolong mewah tidak memakai DPP Nilai Lain 11/12 melainkan tarif 12% penuh dari Nilai Impor (Rp96 jt). PPnBM tidak dapat dikreditkan sehingga masuk harga perolehan aset/barang, sedangkan PPh 22 tetap 2,5% × Nilai Impor = Rp20 jt.",
    ))

    # ------------------------------------------------------------------
    # 1G. Material vs Jasa, Katering, Gaji+BPJS, Retur, PPh Badan Kini — 5 soal
    # ------------------------------------------------------------------
    items.append((
        CH_BADAN, "B", "jebakan", "",
        "CV Bengkel (PKP, ber-NPWP) memperbaiki mesin pabrik PT Manufaktur (PKP) dengan tagihan total DPP Rp100.000.000 (PPN 11% = Rp11.000.000). Kontrak & faktur melampirkan rincian bukti pembelian suku cadang material Rp70.000.000 dan jasa perbaikan Rp30.000.000. Bagaimana jurnal pembukuan PT Manufaktur saat bayar tunai?",
        "Dr Beban Pemeliharaan Mesin Rp100.000.000; Dr PPN Masukan Rp11.000.000 / Cr Utang PPh Pasal 23 Rp600.000; Cr Kas/Bank Rp110.400.000",
        [
            "Dr Beban Pemeliharaan Mesin Rp100.000.000; Dr PPN Masukan Rp11.000.000 / Cr Utang PPh Pasal 23 Rp2.000.000; Cr Kas/Bank Rp109.000.000",
            "Dr Beban Pemeliharaan Mesin Rp100.000.000; Dr PPN Masukan Rp3.300.000 / Cr Utang PPh Pasal 23 Rp600.000; Cr Kas/Bank Rp102.700.000",
            "Dr Beban Material Rp70.000.000; Dr Beban Jasa Rp30.000.000; Dr PPN Masukan Rp7.700.000 / Cr Utang PPh 23 Rp600.000; Cr Kas Rp107.100.000",
        ],
        "Sesuai PMK 141/PMK.03/2015, jika terdapat rincian pembelian material yang dibuktikan faktur/kontrak, PPh 23 2% hanya dipotong dari imbalan jasanya (2% × Rp30 jt = Rp600.000). Sedangkan PPN 11% tetap dihitung atas seluruh penyerahan BKP+JKP (Rp100 jt × 11% = Rp11 jt).",
    ))
    items.append((
        CH_BADAN, "B", "jebakan", "",
        "PT Karya memesan makanan rapat (jasa boga/katering) dari CV Sedap (PKP/perusahaan ber-NPWP) senilai Rp25.000.000 dengan rincian bahan makanan Rp18.000.000 dan jasa masak Rp7.000.000. Bagaimana perlakuan PPN dan PPh 23 dalam jurnal PT Karya?",
        "Dr Beban Konsumsi Rapat Rp25.000.000 / Cr Utang PPh Pasal 23 Rp500.000; Cr Kas/Bank Rp24.500.000 (TANPA PPN, dan PPh 23 2% dari total Rp25 jt)",
        [
            "Dr Beban Konsumsi Rp25.000.000; Dr PPN Masukan Rp2.750.000 / Cr Utang PPh 23 Rp500.000; Cr Kas Rp27.250.000",
            "Dr Beban Konsumsi Rp25.000.000 / Cr Utang PPh Pasal 23 Rp140.000 (2% dari jasa Rp7 jt); Cr Kas Rp24.860.000",
            "Dr Beban Konsumsi Rp25.000.000 / Cr Kas Rp25.000.000 (jasa katering dibebaskan dari PPh 23 maupun PPN)",
        ],
        "Jebakan ganda jasa boga/katering: (1) Berdasarkan UU HPP, makanan/jasa katering BUKAN objek PPN (objek PBJT Daerah) sehingga tanpa PPN; (2) Berdasarkan PMK 141/2015, khusus jasa katering PPh 23 2% dipotong dari SELURUH jumlah bruto termasuk bahan makanan (2% × Rp25 jt = Rp500.000).",
    ))
    items.append((
        CH_BADAN, "B", "kasus", "",
        "Penggajian bulanan seorang pegawai tetap: Gaji Pokok Rp10.000.000; perusahaan menanggung premi JKK+JKM 0,84% (Rp84.000), BPJS Kesehatan perusahaan 4% (Rp400.000), JHT perusahaan 3,7% (Rp370.000), JP perusahaan 2% (Rp200.000); dipotong dari gaji: JHT karyawan 2% (Rp200.000), JP karyawan 1% (Rp100.000), BPJS Kesehatan karyawan 1% (Rp100.000), dan PPh 21 TER Rp200.000. Berapa total Beban Gaji & Tunjangan yang diakui perusahaan dan Kas bersih ke pegawai?",
        "Beban Gaji & Premi Perusahaan Rp11.054.000; Kas ke Pegawai Rp9.400.000 (selisihnya Utang PPh 21 Rp200.000 + Utang Iuran BPJS Rp1.454.000)",
        [
            "Beban Gaji Rp10.484.000 (JHT/JP perusahaan bukan beban deductible); Kas ke Pegawai Rp9.400.000",
            "Beban Gaji Rp11.054.000; Kas ke Pegawai Rp9.800.000",
            "Beban Gaji Rp10.000.000; Kas ke Pegawai Rp9.400.000; Utang Pajak & BPJS Rp600.000",
        ],
        "Seluruh kontribusi BPJS yang dibayar perusahaan (JKK+JKM Rp84 rb + Kes Rp400 rb + JHT Rp370 rb + JP Rp200 rb = Rp1.054.000) masuk Beban Gaji/Tunjangan (deductible, total beban Rp11.054.000), meski JHT 3,7% & JP 2% bukan penambah bruto PPh 21 karyawan. Gaji bersih diterima = Rp10 jt - (200+100+100+200 rb) = Rp9.400.000.",
    ))
    items.append((
        CH_BADAN, "B", "kasus", "",
        "PT Penjual (PKP) mengembalikan/menerima retur barang dagangan dari pembeli (PKP) yang sebelumnya dijual kredit senilai DPP Rp20.000.000 + PPN 11% (Rp2.200.000) dengan diterbitkannya Nota Retur resmi. Bagaimana jurnal retur yang dicatat PT Penjual?",
        "Dr Retur Penjualan Rp20.000.000; Dr PPN Keluaran Rp2.200.000 / Cr Piutang Usaha Rp22.200.000",
        [
            "Dr Retur Penjualan Rp20.000.000; Dr PPN Masukan Rp2.200.000 / Cr Piutang Usaha Rp22.200.000",
            "Dr Retur Penjualan Rp22.200.000 / Cr Piutang Usaha Rp22.200.000 (PPN Keluaran tidak dapat dikurangi saat retur)",
            "Dr Piutang Usaha Rp22.200.000 / Cr Retur Penjualan Rp20.000.000; Cr PPN Keluaran Rp2.200.000",
        ],
        "Dengan Nota Retur dari pembeli PKP, penjual dapat mengurangi PPN Keluaran (Dr PPN Keluaran Rp2,2 jt) pada masa pajak diterimanya Nota Retur, bersamaan dengan mendebit Retur Penjualan Rp20 jt dan mengkredit Piutang Usaha Rp22,2 jt.",
    ))
    items.append((
        CH_BADAN, "B", "kasus", "",
        "Pada akhir tahun buku 2026, PT Maju mencatat Beban Pajak Kini (PPh Badan terutang sesuai SPT 1771) sebesar Rp440.000.000. Saldo kredit pajak di neraca terdiri dari PPh Pasal 22 Dibayar Dimuka Rp40.000.000, PPh Pasal 23 Dibayar Dimuka Rp60.000.000, dan Angsuran PPh Pasal 25 Dibayar Dimuka Rp250.000.000. Bagaimana jurnal penyesuaian PPh Badan akhir tahun (tanpa pos pajak tangguhan)?",
        "Dr Beban PPh Badan Kini Rp440.000.000 / Cr PPh 22 Dibayar Dimuka Rp40.000.000; Cr PPh 23 Dibayar Dimuka Rp60.000.000; Cr PPh 25 Dibayar Dimuka Rp250.000.000; Cr Utang PPh Pasal 29 Rp90.000.000",
        [
            "Dr Beban PPh Badan Kini Rp90.000.000 / Cr Utang PPh Pasal 29 Rp90.000.000 (kredit pajak dibiarkan tetap sebagai aset selamanya)",
            "Dr PPh 29 Dibayar Dimuka Rp90.000.000; Dr Beban PPh Kini Rp350.000.000 / Cr Kas Rp440.000.000",
            "Dr Beban PPh Badan Kini Rp440.000.000 / Cr Utang PPh Pasal 29 Rp440.000.000 (kredit pajak dihapus melalui pendapatan lain-lain)",
        ],
        "Pada jurnal penyesuaian PPh Badan akhir tahun, akun Pajak Dibayar Dimuka (PPh 22 + 23 + 25 = Rp350 jt) dikredit untuk menutup saldo kredit pajak dan selisih kurangnya Rp440 jt - Rp350 jt = Rp90.000.000 diakui sebagai Utang PPh Pasal 29.",
    ))

    # ------------------------------------------------------------------
    # SECTION 2 (50 soal): PPh 21 Semua Tipe & Variasi (PMK 168/2023)
    # ------------------------------------------------------------------
    CH_21 = "PPh OP & PPh 21"
    s2: list[tuple] = []

    # 2A. Pegawai Tetap TER A/B/C, THR, BPJS, Natura (15 soal)
    s2.append((
        CH_21, "A", "konsep", "",
        "Berdasarkan PP 58/2023 dan PMK 168/2023, pembagian kategori Tarif Efektif Rata-rata (TER) Bulanan yang tepat berdasarkan status PTKP awal tahun pajak adalah...",
        "Kategori A: TK/0, TK/1, K/0; Kategori B: TK/2, TK/3, K/1, K/2; Kategori C: K/3",
        [
            "Kategori A: TK/0 saja; Kategori B: TK/1, TK/2, TK/3; Kategori C: seluruh status K/0 s.d. K/3",
            "Kategori A: TK/0, K/0; Kategori B: TK/1, K/1; Kategori C: TK/2, TK/3, K/2, K/3",
            "Kategori A: TK/0, TK/1, TK/2; Kategori B: TK/3, K/0, K/1; Kategori C: K/2, K/3",
        ],
        "PP 58/2023 mengelompokkan kategori TER berdasarkan nominal PTKP yang sama/berdekatan: A (54 jt & 58,5 jt → TK/0, TK/1, K/0), B (63 jt & 67,5 jt → TK/2, TK/3, K/1, K/2), dan C (72 jt → K/3).",
    ))
    s2.append((
        CH_21, "A", "hitungan", "",
        "Pada Maret 2026, Budi (pegawai tetap, status K/1 = TER Kategori B) memperoleh gaji Rp9.000.000, tunjangan transpor Rp1.000.000, premi JKK+JKM perusahaan Rp100.000, dan premi BPJS Kesehatan perusahaan Rp400.000 (serta perusahaan membayar JHT 3,7% = Rp333.000). Jika pada lapisan bruto Rp10.050.001–Rp11.350.000 tarif TER Kategori B adalah 1,75%, berapa PPh 21 bulan Maret?",
        rp(round(10_500_000 * 0.0175)),
        [rp(round(10_833_000 * 0.0175)), rp(round(10_000_000 * 0.0175)), rp(round(9_000_000 * 0.0175))],
        "Penghasilan bruto TER PMK 168/2023 mencakup gaji, tunjangan, premi JKK/JKM/Kesehatan dibayar pemberi kerja = Rp9 jt + Rp1 jt + Rp100 rb + Rp400 rb = Rp10.500.000 (JHT 3,7% & JP 2% perusahaan BUKAN penambah bruto!). Tanpa biaya jabatan: Rp10.500.000 × 1,75% = Rp183.750.",
    ))
    s2.append((
        CH_21, "A", "jebakan", "",
        "Rani (TK/0, TER Kategori A) menerima gaji rutin bulanan Rp8.000.000 (TER 1,5%), lalu pada April 2026 ia mendapat bonus dan THR sebesar Rp16.000.000 sehingga total bruto bulan April Rp24.000.000 (lapisan TER Kategori A = 10%). Bagaimana cara menghitung PPh 21 bulan April 2026 menurut PMK 168/2023?",
        "Rp24.000.000 × 10% = Rp2.400.000 (gaji + THR digabung menjadi bruto April dikalikan TER tanpa pengurangan biaya jabatan maupun PTKP)",
        [
            "Hitung TER atas gaji Rp8.000.000 saja lalu THR Rp16.000.000 dikalikan langsung tarif Pasal 17 (5%)",
            "(Rp24.000.000 - biaya jabatan Rp500.000) × 10% = Rp2.350.000",
            "Gaji dan THR disetahunkan pada April untuk mencari selisih pajak bonus seperti PER-16/PJ/2016",
        ],
        "PMK 168/2023 menghapus perhitungan disetahunkan bulanan atas bonus/THR pada Jan–Nov. Seluruh penghasilan teratur & tidak teratur pada bulan tersebut (gaji + bonus + THR) dijumlahkan menjadi penghasilan bruto bulan April lalu langsung dikali TER bulan April.",
    ))
    s2.append((
        CH_21, "A", "jebakan", "",
        "PT Sejahtera membayarkan biaya iuran kepada lembaga jaminan/asuransi untuk pegawai tetapnya: (1) JKK & JKM 0,84%, (2) BPJS Kesehatan 4%, (3) JHT 3,7%, dan (4) Jaminan Pensiun (JP) 2%. Manakah komponen yang WAJIB ditambahkan ke Penghasilan Bruto PPh Pasal 21 setiap bulan menurut PMK 168/2023?",
        "JKK, JKM, dan BPJS Kesehatan yang dibayar perusahaan (sedangkan JHT 3,7% dan JP 2% dibayar perusahaan BUKAN objek penambah bruto PPh 21)",
        [
            "Hanya JKK & JKM, sedangkan BPJS Kesehatan, JHT, dan JP dikecualikan",
            "Seluruh keempat komponen (JKK, JKM, Kesehatan, JHT, dan JP) wajib masuk ke bruto PPh 21 bulanan",
            "Hanya BPJS Kesehatan 4% dan JHT 3,7%, sedangkan JKK & JKM bukan objek",
        ],
        "Berdasarkan Pasal 5 PMK 168/2023, premi asuransi kesehatan (BPJS Kesehatan) dan JKK/JKM yang dibayar pemberi kerja menambah bruto pegawai, sedangkan iuran pensiun/JHT/JP yang dibayar pemberi kerja kepada badan resmi BUKAN penghasilan pegawai.",
    ))
    s2.append((
        CH_21, "A", "jebakan", "",
        "Sari adalah pegawai tetap (K/0) yang pada Juni 2026 membayar iuran pensiun Rp200.000/bulan yang dipotong dari gaji bruto Rp10.000.000, serta menanggung sendiri angsuran koperasi Rp500.000. Dalam menghitung PPh Pasal 21 bulan Juni 2026 (Masa selain Desember), manakah angka Dasar Pengenaan Pajak TER-nya?",
        "Rp10.000.000 penuh (iuran pensiun & biaya jabatan TIDAK mengurangi bruto saat menghitung TER Jan–Nov)",
        [
            "Rp9.800.000 (setelah dikurangi iuran pensiun Rp200.000)",
            "Rp9.300.000 (setelah dikurangi biaya jabatan 5% dan iuran pensiun Rp200.000)",
            "Rp9.500.000 (setelah dikurangi angsuran koperasi Rp500.000)",
        ],
        "Pada Masa Pajak Jan–Nov (TER Bulanan), biaya jabatan 5% dan iuran pensiun/JHT yang dibayar pegawai TIDAK dikurangkan karena tabel TER sudah memperhitungkan rata-rata pengurang dan PTKP. Pengurang baru dihitung di Masa Pajak Terakhir (Desember).",
    ))
    s2.append((
        CH_21, "A", "kasus", "",
        "Pada 2026, PT Indah memberi natura kepada pegawai tetap non-pemegang saham: (1) Bingkisan Lebaran sembako Rp2.500.000, (2) Bingkisan Ulang Tahun perusahaan senilai Rp4.200.000, dan (3) Voucher makan di luar kantor senilai Rp2.800.000/bulan. Sesuai PMK 66/2023 jo. PMK 168/2023, nilai manakah yang menjadi OBJEK PPh Pasal 21?",
        "Selisih bingkisan non-hari raya di atas Rp3.000.000/tahun (Rp1.200.000) dan selisih kupon makan di atas Rp2.000.000/bulan (Rp800.000/bulan), sedangkan bingkisan Lebaran dibebaskan penuh",
        [
            "Seluruh natura baik bingkisan Lebaran, ulang tahun, maupun kupon makan 100% bukan objek pajak",
            "Seluruh Rp2.500.000 + Rp4.200.000 + Rp2.800.000 menjadi objek penuh tanpa batas pengecualian",
            "Hanya bingkisan Lebaran Rp2.500.000 yang dikenai pajak karena nilainya melebihi Rp2.000.000",
        ],
        "Sesuai PMK 66/2023: bingkisan hari raya keagamaan bagi seluruh pegawai dikecualikan tanpa batas nilai; bingkisan selain hari raya batasnya Rp3 jt/tahun (selisih Rp1,2 jt kena PPh 21); kupon makanan bagi pegawai dinas luar batasnya Rp2 jt/bulan (selisih Rp800 rb/bln kena).",
    ))
    s2.append((
        CH_21, "B", "jebakan", "",
        "Direktur Keuangan (pegawai tetap yang JUGA memegang 15% saham di PT Maju) memperoleh fasilitas kendaraan dinas sedan mewah dengan rata-rata nilai penyusutan/biaya sewa Rp12.000.000 per bulan pada 2026. Bagaimana perlakuan PPh Pasal 21 atas fasilitas mobil dinas tersebut menurut PMK 66/2023?",
        "Seluruh Rp12.000.000/bulan merupakan OBJEK PPh Pasal 21 karena pegawai tersebut berstatus pemegang saham/pemilik modal",
        [
            "Dikecualikan seluruhnya dari PPh 21 karena nilainya masih di bawah Rp100.000.000 per bulan",
            "Hanya dikenai PPh Pasal 21 sebesar 50% (Rp6.000.000/bulan) merujuk ketentuan KEP-220",
            "Bukan objek PPh 21 dan perusahaan cukup mengoreksi fiskal positif 50%",
        ],
        "Syarat dikecualikannya kenikmatan fasilitas kendaraan dinas (batas <= Rp100 jt/bulan) di PMK 66/2023 hanya berlaku bagi pegawai yang TIDAK memiliki penyertaan modal pada pemberi kerja! Jika pemegang saham, kenikmatan tersebut menjadi objek PPh 21 penuh (100%).",
    ))
    s2.append((
        CH_21, "A", "jebakan", "",
        "PT Arena memberikan fasilitas keanggotaan fitness/gym umum kepada manajernya senilai Rp2.400.000/tahun dan keanggotaan klub GOLF pribadi senilai Rp24.000.000/tahun pada 2026. Manakah bagian yang menjadi objek PPh Pasal 21 menurut PMK 66/2023?",
        "Selisih fitness umum di atas Rp1.500.000/tahun (Rp900.000) DITAMBAH seluruh biaya keanggotaan golf Rp24.000.000 = Rp24.900.000",
        [
            "Seluruh biaya olahraga golf dan gym Rp26.400.000 dikecualikan selama dipakai menjaga kesehatan kerja",
            "Hanya kelebihannya di atas Rp3.000.000/tahun yaitu Rp23.400.000 yang kena PPh 21",
            "Hanya biaya gym Rp2.400.000 yang kena PPh 21, sedangkan golf dikecualikan",
        ],
        "Menurut PMK 66/2023, fasilitas olahraga selain 5 olahraga eksklusif (golf, pacuan kuda, balap perahu bermotor, terbang layang, otomotif) dikecualikan hingga Rp1.500.000/tahun. Golf dikecualikan 0% (kena penuh Rp24 jt).",
    ))
    s2.append((
        CH_21, "A", "jebakan", "",
        "Status pernikahan Dimas berubah pada 5 Februari 2026 dari K/0 menjadi K/1 karena anaknya lahir pada tanggal tersebut. Untuk pemotongan PPh Pasal 21 sepanjang Tahun Pajak 2026, kategori TER mana yang wajib diterapkan perusahaan?",
        "Tetap Kategori A (K/0) sepanjang Tahun 2026 karena perubahan tanggungan per 5 Februari 2026 baru berlaku mulai 1 Januari 2027",
        [
            "Langsung beralih ke Kategori B (K/1) mulai masa pajak Februari 2026 dan direkonsiliasi K/1 di Desember 2026",
            "Kategori A untuk Januari dan Kategori B untuk Februari–Desember tanpa perubahan PTKP tahunan",
            "Kategori C agar memperoleh pengurang pajak yang lebih besar sejak kelahiran anak",
        ],
        "Sesuai Pasal 7 ayat (2) UU PPh dan PMK 168/2023, PTKP dan kategori TER sepanjang suatu Tahun Pajak ditentukan menurut keadaan awal tahun pajak (1 Januari). Perubahan status pada 5 Februari baru berlaku untuk tahun pajak berikutnya (2027).",
    ))
    s2.append((
        CH_21, "A", "kasus", "",
        "Pada 2026, seorang karyawan tetap mendapat pinjaman tanpa bunga dari perusahaan atau fasilitas rumah dinas di lokasi BUKAN daerah tertentu (daerah perkotaan Jakarta) sebagai pegawai bukan pemegang saham senilai sewa wajar Rp6.000.000/bulan. Apakah fasilitas rumah dinas tersebut objek PPh 21?",
        "Ya, menjadi objek PPh 21 karena fasilitas tempat tinggal komunal/individual non-pemegang saham batas bebasnya Rp2.000.000/bulan (selisih Rp4.000.000/bln terutang), atau penuh jika berbentuk tunjangan sewa rumah",
        [
            "Bukan objek PPh 21 berapa pun nilainya selama surat penugasan diterbitkan di Jakarta",
            "Seluruh rumah dinas di perkotaan maupun daerah terpencil selalu bebas PPh 21 tanpa batas nilai",
            "Dikenai PPh Final 10% oleh karyawan karena dianggap menyewa rumah perusahaan",
        ],
        "PMK 66/2023 menetapkan tempat tinggal komunal (asrama) dikecualikan penuh, sedangkan fasilitas tinggal untuk pegawai individual bukan pemegang saham (di luar daerah tertentu) dikecualikan maksimal Rp2.000.000/bulan per pegawai (kelebihannya objek PPh 21).",
    ))
    s2.append((
        CH_21, "A", "hitungan", "",
        "Pada bulan April 2026, Tuan Rio (TK/0, Kategori A) bekerja sebagai pegawai tetap dan TIDAK memiliki NPWP serta NIK-nya belum berstatus valid/padan sebagai NPWP sesuai ketentuan transisi, sementara aturan tanpa NPWP PPh 21 adalah +20%. Jika gaji brutonya Rp10.000.000 (TER A = 2%), berapa PPh 21 yang dipotong bila dikenai sanksi tanpa NPWP?",
        rp(round(10_000_000 * 0.02 * 1.2)),
        [rp(round(10_000_000 * 0.02)), rp(round(10_000_000 * 0.02 * 2)), rp(round(10_000_000 * 0.02 * 1.5))],
        "Sesuai Pasal 21 ayat (5a) UU PPh dan Pasal 20 PMK 168/2023, penerima penghasilan PPh 21 yang tidak memiliki NPWP (atau NIK belum tervalidasi sesuai aturan berlaku) dikenai tarif 20% lebih tinggi: 120% × (2% × Rp10.000.000) = Rp240.000.",
    ))
    s2.append((
        CH_21, "A", "kasus", "",
        "Bapak Anton bekerja sebagai pegawai tetap di PT X (gaji Rp9 jt/bln) DAN sekaligus bekerja sebagai pegawai tetap di PT Y (gaji Rp7 jt/bln). Bagaimana penerapan TER Bulanan yang dilakukan PT X dan PT Y pada Masa Pajak Januari–November 2026?",
        "PT X dan PT Y masing-masing menghitung TER secara terpisah berdasarkan penghasilan yang dibayarkan oleh masing-masing perusahaan sesuai status PTKP Anton",
        [
            "PT Y wajib menggabungkan gaji dari PT X ke bruto PT Y tiap bulan dalam menghitung TER",
            "PT Y memotong dengan tarif Pasal 17 × 50% karena dianggap sebagai pemberi kerja kedua",
            "Anton dibebaskan dari potongan PPh 21 di PT Y hingga akhir tahun",
        ],
        "Setiap pemberi kerja menghitung & memotong PPh 21 TER hanya atas penghasilan yang dibayarkannya sendiri; penggabungan kedua penghasilan tetap dilakukan sendiri oleh Anton pada SPT Tahunan OP 1770S (yang berpotensi menimbulkan kurang bayar PPh Pasal 29).",
    ))
    s2.append((
        CH_21, "A", "konsep", "",
        "Pada Masa Pajak Januari–November menurut PMK 168/2023, bila seorang pegawai tetap (TK/0) hanya menerima gaji bruto Rp5.400.000 (masuk lapisan TER 0%), apakah pemberi kerja tetap wajib membuat Bukti Potong PPh Pasal 21 bulanan?",
        "Ya, tetap wajib menerbitkan bukti potong dan melaporkan pemotongan nihil (tarif 0%) dalam SPT Masa PPh 21 setiap masa pajak",
        [
            "Tidak perlu membuat bukti potong maupun melaporkan SPT Masa jika tarif TER-nya 0%",
            "Cukup dibuat 1 kali saja di bulan Desember melalui Form 1721-A1",
            "Wajib melaporkan jika nilai gaji lebih dari Rp4.500.000 saja",
        ],
        "Berdasarkan PMK 168/2023, pemotong pajak tetap wajib menghitung, membuat bukti potong bulanan (BPA1/MP), dan melaporkan SPT Masa PPh 21 termasuk apabila penghasilan karyawan berada pada lapisan TER 0%.",
    ))
    s2.append((
        CH_21, "A", "jebakan", "",
        "PT Maju memberikan tunjangan PPh Pasal 21 kepada pegawainya (atau metode Gross-Up tunjangan pajak) versus PPh Pasal 21 yang DITANGGUNG perusahaan (Net). Apa perbedaan dampak PPh 21 dan PPh Badan-nya?",
        "Tunjangan PPh 21 menambah penghasilan bruto pegawai & dapat dibiayakan perusahaan (deductible); PPh 21 ditanggung perusahaan tidak menambah bruto pegawai & dikoreksi positif (non-deductible)",
        [
            "Tunjangan PPh 21 dikoreksi positif oleh perusahaan dan bukan objek PPh 21 pegawai",
            "PPh 21 ditanggung perusahaan boleh dikurangkan di SPT Badan tanpa menambah bruto pegawai",
            "Keduanya menghasilkan jumlah PPh 21 karyawan yang sama persis tiap bulannya",
        ],
        "Tunjangan PPh 21 (termasuk skema Gross-Up) merupakan tunjangan tunai yang menambah bruto PPh 21 karyawan dan deductible di PPh Badan (Pasal 6), sedangkan PPh 21 ditanggung adalah pembebanan pajak penghasilan milik pegawai sehingga menjadi kenikmatan pajak atau non-deductible menurut Pasal 9(1)h.",
    ))
    s2.append((
        CH_21, "A", "kasus", "",
        "Pada bulan Juni 2026 seorang pegawai tetap (TK/0) mengalami sakit dan tidak menerima gaji penuh maupun tunjangan apa pun di atas Rp5.400.000 (hanya menerima Rp5.000.000, TER = 0%), namun ia juga dibayarkan rapel kekurangan gaji masa Januari–Maret 2026 sebesar Rp4.500.000 pada Juni tersebut. Bagaimana perlakuan rapel?",
        "Rapel Rp4.500.000 digabungkan dengan penghasilan bruto bulan Juni 2026 (menjadi Rp9.500.000) dan dikenai TER bulan Juni 2026 tanpa pembetulan SPT Januari–Maret",
        [
            "Perusahaan wajib membetulkan SPT Masa Januari, Februari, dan Maret untuk membagi rapel ke tiap bulan lalu",
            "Rapel tidak dikenai TER dan langsung dikali tarif 5% Pasal 17",
            "Rapel baru dihitung pada saat Desember melalui pembetulan masa lalu",
        ],
        "Dalam skema TER PMK 168/2023, penghasilan termasuk rapel/tunjangan yang dibayarkan pada suatu masa pajak langsung digabung menjadi penghasilan bruto pada bulan diterimanya penghasilan (Juni 2026) tanpa perlu pembetulan SPT masa sebelumnya.",
    ))

    # 2B. Pegawai Tetap Masa Terakhir, Resign, Meninggal, Ekspatriat, Pensiunan (12 soal)
    neto_d = 120_000_000 - 6_000_000 - 2_400_000  # 111.600.000
    pkp_d = neto_d - 54_000_000  # 57.600.000
    pph_thn_d = pph17(pkp_d)  # 5% * 57.600.000 = 2.880.000
    des_d = pph_thn_d - 3_300_000  # -420.000
    s2.append((
        CH_21, "A", "hitungan", "",
        "Selama Jan–Des 2026, Bagus (pegawai tetap, TK/0, ber-NPWP) mendapat gaji bruto total Rp120.000.000 dan membayar iuran pensiun sendiri total Rp2.400.000 setahun. Total PPh 21 TER yang sudah dipotong pada Jan–Nov 2026 mencapai Rp3.300.000 (karena bulan THR TER-nya tinggi). Berapa PPh 21 pada Masa Pajak Desember 2026?",
        f"Lebih potong {rp(abs(des_d))} — perusahaan WAJIB mengembalikan Rp420.000 tersebut kepada Bagus paling lambat akhir bulan berikutnya setelah Masa Terakhir",
        [
            "Rp0 dan lebih potong Rp420.000 otomatis hangus menjadi penerimaan negara",
            f"Kurang potong {rp(pph_thn_d)} karena TER Jan–Nov diabaikan pada perhitungan Desember",
            f"Lebih potong {rp(abs(des_d))} yang hanya bisa diminta Bagus lewat restitusi SPT Tahunan OP, bukan oleh perusahaan",
        ],
        f"Neto = Rp120 jt - Biaya Jabatan maks Rp6 jt - Iuran Pensiun Rp2,4 jt = Rp111.600.000. PKP (TK/0 Rp54 jt) = Rp57.600.000 → PPh Pasal 17 setahun = 5% × Rp57,6 jt = {rp(pph_thn_d)}. Karena Jan–Nov sudah dipotong Rp3.300.000, Masa Desember LEBIH POTONG {rp(abs(des_d))} yang menurut PMK 168/2023 wajib dikembalikan pemotong kepada pegawai (disertai bukti potong lebih potong).",
    ))
    neto_r = 90_000_000 - 3_000_000 - 1_200_000  # 85.800.000 (6 bln, bj 5% * 90jt = 4,5jt -> max 6*500rb = 3jt)
    pkp_r = neto_r - 54_000_000  # 31.800.000
    pph_r = pph17(pkp_r)  # 5% * 31.800.000 = 1.590.000
    neto_r_dis = neto_r * 2  # 171.600.000
    wrong_dis = round(pph17(neto_r_dis - 54_000_000) / 2)
    s2.append((
        CH_21, "A", "jebakan", "",
        "Sinta (TK/0, pegawai tetap WNI di PT Jaya) mendapat gaji Rp15.000.000/bulan serta membayar iuran pensiun Rp200.000/bulan, lalu RESIGN karena pindah kerja ke perusahaan lain di Jakarta per 30 Juni 2026 (bekerja penuh 6 bulan Jan–Jun). Jika PPh 21 TER Jan–Mei sudah dipotong Rp1.500.000, berapa PPh 21 terutang untuk periode 6 bulan Jan–Jun 2026 dan masa Juni?",
        f"PPh 21 masa kerja Jan–Jun {rp(pph_r)} (TIDAK disetahunkan), sehingga kurang potong Juni {rp(pph_r - 1_500_000)}",
        [
            f"Penghasilan neto disetahunkan lalu dibagi dua sehingga terutang {rp(wrong_dis)}",
            f"Biaya jabatan boleh dikurangkan penuh Rp6.000.000 (setahun) meski hanya bekerja 6 bulan",
            "Masa Juni tetap memakai tarif TER Bulanan dan tidak ada penghitungan Pasal 17",
        ],
        f"Jebakan resign dalam negeri: untuk pegawai tetap WNI yang berhenti kerja biasa (pindah kerja dalam negeri), penghasilan neto 6 bulan TIDAK disetahunkan dan Biaya Jabatan dibatasi Rp500.000 × 6 bln = Rp3.000.000. Neto = 90 jt - 3 jt - 1,2 jt = Rp85,8 jt; PKP = Rp31,8 jt → PPh = {rp(pph_r)}, dikurangi Jan–Mei Rp1,5 jt = Rp90.000.",
    ))
    neto_m = 60_000_000 - 2_000_000  # 58 jt (4 bln: 15jt/bln, bj max 4*500rb = 2jt)
    neto_m_ann = neto_m * 3  # 174 jt
    pkp_m_ann = neto_m_ann - 54_000_000  # 120 jt
    pph_m_ann = pph17(pkp_m_ann)  # 60*5% + 60*15% = 3jt + 9jt = 12 jt
    pph_m_prop = round(pph_m_ann * 4 / 12)  # 4.000.000
    wrong_no_ann = pph17(neto_m - 54_000_000)  # 200.000
    s2.append((
        CH_21, "B", "jebakan", "",
        "Bapak Teguh (pegawai tetap TK/0 di PT Abadi, gaji Rp15.000.000/bulan tanpa iuran pensiun) MENINGGAL DUNIA pada akhir April 2026 (bekerja 4 bulan Jan–Apr 2026). Sesuai PMK 168/2023 Pasal 15 ayat (3), berapakah PPh Pasal 21 terutang atas penghasilan Januari–April 2026?",
        f"{rp(pph_m_prop)} (penghasilan neto 4 bulan disetahunkan 12/4 dulu baru PPh-nya diproporsionalkan 4/12)",
        [
            f"{rp(wrong_no_ann)} (penghasilan neto 4 bulan langsung dikurangi PTKP penuh Rp54.000.000 tanpa disetahunkan)",
            f"{rp(pph_m_ann)} (pajak disetahunkan tidak perlu diproporsionalkan lagi)",
            f"{rp(pph17(60_000_000 - 54_000_000))} (tanpa biaya jabatan dan tanpa disetahunkan)",
        ],
        f"Berbeda dari resign biasa, pegawai yang meninggal dunia atau meninggalkan Indonesia untuk selama-lamanya kehilangan kewajiban pajak subjektif sehingga neto WAJIB disetahunkan: Neto 4 bln = 60 jt - (4×500 rb) = 58 jt → Disetahunkan ×12/4 = Rp174 jt; PKP = Rp120 jt → PPh setahun = Rp12 jt → Proporsional 4/12 = {rp(pph_m_prop)}.",
    ))
    s2.append((
        CH_21, "B", "jebakan", "",
        "Mr. Kenji (WNA ekspatriat, berstatus TK/0) mulai datang ke Indonesia dan langsung menjadi pegawai tetap PT Nippon sejak 1 September 2026 sampai 31 Desember 2026 (4 bulan masa pajak). Bagaimana tata cara penghitungan PPh Pasal 21 Masa Desember 2026 menurut PMK 168/2023?",
        "Penghasilan neto Sept–Des (4 bulan) DISETAHUNKAN (× 12/4), dikurangi PTKP setahun, dihitung PPh Pasal 17, lalu diproporsionalkan 4/12",
        [
            "Penghasilan neto 4 bulan langsung dikurangi PTKP penuh Rp54.000.000 tanpa disetahunkan",
            "Langsung dikenai PPh Pasal 26 sebesar 20% final pada bulan Desember karena kurang dari 183 hari",
            "Biaya jabatan boleh dikurangi penuh Rp6.000.000 dari penghasilan 4 bulan",
        ],
        "Pegawai tetap yang baru memiliki kewajiban pajak subjektif di pertengahan tahun (ekspatriat datang bekerja >183 hari/niat tinggal) dihitung neto DISETAHUNKAN pada Masa Pajak Terakhir Desember lalu diproporsionalkan sesuai bulan kerja (4/12), sesuai PMK 168/2023.",
    ))
    s2.append((
        CH_21, "A", "jebakan", "",
        "Ibu Ratna (TK/0, ber-NPWP) baru masuk bekerja sebagai pegawai tetap WNI (lulusan baru, belum punya penghasilan sebelumnya) di PT Cemerlang mulai 1 Oktober 2026 (bekerja 3 bulan Okt–Des) dengan gaji Rp20.000.000/bulan. Pada Masa Pajak Terakhir Desember 2026, bagaimana perlakuan penyetahunan dan biaya jabatan-nya?",
        "Neto 3 bulan TIDAK disetahunkan (dikurangi PTKP penuh Rp54.000.000) dan Biaya Jabatan maksimal hanya 3 × Rp500.000 = Rp1.500.000",
        [
            "Neto 3 bulan wajib disetahunkan × 12/3 seperti halnya pegawai meninggal dunia",
            "Biaya Jabatan dapat dikurangkan penuh Rp6.000.000 karena PTKP-nya juga penuh Rp54.000.000",
            "Dikenai tarif TER Desember penuh karena belum bekerja 1 tahun penuh",
        ],
        "Karena kewajiban pajak subjektif WNI tersebut sudah ada sejak awal tahun (1 Jan), pada saat baru bekerja per 1 Oktober 2026 penghasilannya TIDAK disetahunkan (PTKP penuh Rp54 jt), tetapi Biaya Jabatan tetap dihitung maks Rp500 rb × jumlah bulan bekerja = Rp1,5 jt.",
    ))
    neto_p = 72_000_000 - 2_400_000  # 69.600.000 (biaya pensiun 5% = 3,6jt -> max 2,4jt)
    pkp_p = neto_p - 54_000_000  # 15.600.000
    pph_p = pph17(pkp_p)  # 5% * 15.600.000 = 780.000
    s2.append((
        CH_21, "A", "hitungan", "",
        "Dana Pensiun Pemberi Kerja membayar uang pensiun berkala kepada Pak Karno (TK/0, penerima pensiun penuh Jan–Des 2026) sebesar Rp6.000.000 per bulan (Rp72.000.000 setahun). Berapakah Penghasilan Neto dan PPh Pasal 21 terutang setahun Pak Karno pada perhitungan Masa Desember 2026?",
        f"Neto {rp(neto_p)} dan PPh Pasal 21 setahun {rp(pph_p)}",
        [
            f"Neto {rp(72_000_000 - 3_600_000)} (pakai biaya jabatan maks Rp6 jt) dan PPh {rp(pph17(72_000_000 - 3_600_000 - 54_000_000))}",
            f"Neto {rp(72_000_000)} (tanpa pengurang biaya pensiun) dan PPh {rp(pph17(72_000_000 - 54_000_000))}",
            "Rp0 karena penerima uang pensiun berkala diperlakukan final seperti pesangon",
        ],
        f"Bagi penerima pensiun berkala (Jan–Nov memakai TER Bulanan, Des memakai Pasal 17), pengurang di Masa Terakhir adalah Biaya Pensiun sebesar 5% dari bruto pensiun maksimal Rp200.000/bulan atau Rp2.400.000/tahun (bukan Rp6 jt!). Neto = 72 jt - 2,4 jt = {rp(neto_p)}; PKP = 15,6 jt → PPh = {rp(pph_p)}.",
    ))
    s2.append((
        CH_21, "B", "kasus", "",
        "PT Karya menanggung karyawan yang dipindahtugaskan dari Cabang Surabaya ke Cabang Medan mulai 1 Agustus 2026 (masih dalam 1 perusahaan yang sama). Bagaimana pelaporan Masa Pajak Terakhir cabang Surabaya dan perhitungan cabang Medan?",
        "Cabang Surabaya membuat Form 1721-A1/BPA1 untuk Jan–Jul; cabang Medan menerbitkan TER Ags–Nov dan di Desember menggabung neto Jan–Jul Surabaya (sesuai BPA1) dengan neto Ags–Des Medan untuk menghitung PPh setahun",
        [
            "Keduanya wajib menyetahunkan penghasilan masing-masing seolah-olah karyawan meninggal dunia",
            "Cabang Surabaya tidak perlu membuat bukti potong karena masih dalam satu NPWP pusat",
            "Cabang Medan dilarang memperhitungkan penghasilan & PPh 21 yang dipotong cabang Surabaya",
        ],
        "Dalam pemindahan pegawai dalam satu perusahaan (cabang/NITKU berbeda) atau antara kantor pusat dan cabang menurut PMK 168/2023, cabang lama membuat bukti potong Masa Terakhir Jan–Jul tanpa menyetahunkan, dan cabang baru memperhitungkan penghasilan neto & PPh yang telah dipotong cabang lama di Masa Desember.",
    ))
    s2.append((
        CH_21, "A", "konsep", "",
        "Dalam perhitungan Masa Pajak Terakhir Desember pegawai tetap (PMK 168/2023), berapa batas maksimal Biaya Jabatan dan Iuran Pensiun/JHT/JP yang dibayar sendiri oleh karyawan?",
        "Biaya Jabatan: 5% × bruto maks. Rp500.000/bln (Rp6.000.000/thn); Iuran Pensiun/JHT/JP yang dibayar pegawai: sebesar yang nyata dibayar pegawai (tidak digabung dalam plafon Rp500 rb)",
        [
            "Biaya Jabatan digabung dengan iuran pensiun maksimal Rp6.000.000 setahun",
            "Iuran BPJS Kesehatan 1% yang dibayar karyawan ikut dikurangkan sebagai pengurang bruto PPh 21",
            "Biaya Jabatan berlaku baik untuk Pegawai Tetap maupun Pegawai Tidak Tetap dan Bukan Pegawai",
        ],
        "Biaya Jabatan 5% (maks Rp500 rb/bln) hanya bagi pegawai tetap; iuran pensiun/JHT/JP yang dibayar pegawai sendiri dikurangkan terpisah sesuai realisasi; sedangkan iuran BPJS Kesehatan 1% yang dibayar pegawai TIDAK boleh dikurangkan.",
    ))
    s2.append((
        CH_21, "A", "jebakan", "",
        "Tuan Andi (berstatus K/0) resmi bercerai/meninggal pasangannya pada bulan Agustus 2026 dan menanggung 1 orang tua pensiunan yang tinggal bersamanya. Selain itu, anak kandungnya baru lahir Desember 2026. Untuk PTKP Tahun Pajak 2026 dan Tahun Pajak 2027, mana yang tepat?",
        "Tahun 2026 tetap memakai PTKP 1 Jan 2026 (K/0 atau plus tanggungan yg sudah ada 1 Jan 2026); perubahan status akibat peristiwa di pertengahan 2026 baru memengaruhi PTKP Tahun 2027",
        [
            "Tahun 2026 otomatis langsung berubah menjadi TK/2 per Desember 2026",
            "Kelahiran anak Desember 2026 langsung menambah PTKP Tahun 2026 menjadi K/1",
            "Orang tua pensiunan tidak pernah boleh menjadi tanggungan PTKP karena batasnya hanya anak",
        ],
        "Pasal 7 ayat (2) UU PPh menegaskan besarnya PTKP ditentukan oleh keadaan pada awal tahun pajak (1 Januari). Catatan tambahan: keluarga sedarah lurus (orang tua/mertua/anak) yang menjadi tanggungan sepenuhnya dapat masuk PTKP (maks. 3 orang) mulai tahun pajak berikutnya.",
    ))
    s2.append((
        CH_21, "A", "kasus", "",
        "Pada Desember 2026, PT Maju menemukan telah memotong PPh 21 karyawannya terlalu kecil pada Januari–November karena kesalahan input kategori PTKP (TER). Pada perhitungan Desember, total PPh setahun Rp12.000.000 dan total TER Jan–Nov Rp4.000.000. Berapa PPh 21 Masa Desember yang wajib dipotong & disetor?",
        "Rp8.000.000 (selisih PPh terutang setahun dikurangi PPh 21 TER yang telah dipotong pada Masa Jan–Nov)",
        [
            "Rp1.000.000 (1/12 dari PPh setahun) dan perusahaan menanggung sisanya Rp7.000.000",
            "Wajib membetulkan SPT Masa Jan–Nov terlebih dahulu karena Desember tidak boleh menampung kekurangan TER",
            "Rp12.000.000 dibayar ulang oleh karyawan lalu Jan–Nov direstitusi karyawan sendiri",
        ],
        "Berdasarkan mekanisme rekonsiliasi Masa Pajak Terakhir PMK 168/2023, PPh 21 Masa Desember adalah PPh Pasal 17 setahun dikurangi total PPh 21 TER yang telah dipotong Jan–Nov (Rp12 jt - Rp4 jt = Rp8 jt).",
    ))
    s2.append((
        CH_21, "B", "kasus", "",
        "Seorang ekspatriat berstatus Subjek Pajak Dalam Negeri meninggalkan Indonesia untuk SELAMA-LAMANYA pada akhir September 2026 (bekerja 9 bulan Jan–Sep) dengan penghasilan neto 9 bulan Rp270.000.000 dan PTKP K/1 (Rp63.000.000). Berapakah PPh Pasal 21 terutang untuk masa Jan–Sep 2026?",
        f"{rp(round(pph17(360_000_000 - 63_000_000) * 9 / 12))} (neto 9 bln disetahunkan jadi Rp360 jt → PPh setahun Rp42.250.000 × 9/12)",
        [
            f"{rp(pph17(270_000_000 - 63_000_000))} (langsung dikurangi PTKP tanpa disetahunkan)",
            f"{rp(pph17(360_000_000 - 63_000_000))} (PPh setahun penuh tanpa dikali 9/12)",
            f"{rp(round(270_000_000 * 0.2))} (langsung dipotong PPh 26 20%)",
        ],
        "Meninggalkan Indonesia untuk selama-lamanya mengakhiri kewajiban pajak subjektif SPDN, sehingga neto 9 bulan disetahunkan: Rp270 jt × 12/9 = Rp360 jt; PKP = Rp360 jt - Rp63 jt = Rp297 jt; PPh setahun = 60 jt×5% + 190 jt×15% + 47 jt×25% = Rp3 jt + Rp28,5 jt + Rp11,75 jt = Rp43.250.000? Sebentar: 3 jt + 28,5 jt + 11,75 jt = Rp43.250.000! Wait — check calculation!",
    ))
    # WAIT! Good catch reading the explanation inline — let's compute exact values using Python!
    neto_exp = 270_000_000
    ann_exp = round(neto_exp * 12 / 9)  # 360.000.000
    pkp_exp = ann_exp - 63_000_000      # 297.000.000
    pph_ann_exp = pph17(pkp_exp)        # 3jt + 28.5jt + 11.75jt = 43.250.000
    pph_prop_exp = round(pph_ann_exp * 9 / 12)  # 32.437.500
    # Replace the last tuple cleanly using Python computed constants!
    s2[-1] = (
        CH_21, "B", "kasus", "",
        "Seorang ekspatriat berstatus Subjek Pajak Dalam Negeri meninggalkan Indonesia untuk SELAMA-LAMANYA pada akhir September 2026 (bekerja 9 bulan Jan–Sep) dengan penghasilan neto 9 bulan Rp270.000.000 dan PTKP K/1 (Rp63.000.000). Berapakah PPh Pasal 21 terutang untuk masa Jan–Sep 2026?",
        f"{rp(pph_prop_exp)} (neto 9 bln disetahunkan jadi {rp(ann_exp)} → PPh setahun {rp(pph_ann_exp)} × 9/12)",
        [
            f"{rp(pph17(neto_exp - 63_000_000))} (langsung dikurangi PTKP tanpa disetahunkan)",
            f"{rp(pph_ann_exp)} (PPh setahun penuh tanpa dikali 9/12)",
            f"{rp(round(neto_exp * 0.20))} (langsung dipotong PPh Pasal 26 20%)",
        ],
        f"Meninggalkan Indonesia untuk selama-lamanya mengakhiri kewajiban pajak subjektif SPDN, sehingga neto 9 bulan disetahunkan: Rp270 jt × 12/9 = Rp360 jt; PKP = Rp297 jt; PPh setahun = 60 jt×5% + 190 jt×15% + 47 jt×25% = {rp(pph_ann_exp)}; proporsional 9/12 = {rp(pph_prop_exp)}.",
    )
    s2.append((
        CH_21, "A", "konsep", "",
        "Apabila penerima pensiun berkala pada tahun pertama pensiunnya sebelumnya bekerja sebagai pegawai tetap di perusahaan lain dalam tahun berjalan yang sama, bagaimana pengurangan biaya jabatan vs biaya pensiun dihitung pada SPT Tahunan OP-nya?",
        "Masing-masing bukti potong (pegawai tetap vs penerima pensiun) menghitung Biaya Jabatan dan Biaya Pensiunnya, dan di SPT Tahunan pengurang kumulatif keduanya dibatasi ketentuan masing-masing sesuai masa perolehan",
        [
            "Penerima pensiun tetap boleh mengurangi Biaya Jabatan 5% maks. Rp6.000.000 atas uang pensiun bulanan",
            "Uang pensiun berkala dipotong final 0%/5% sehingga tidak digabung di SPT Tahunan OP",
            "Biaya pensiun bagi pensiunan berkala adalah 10% maksimal Rp500.000/bulan",
        ],
        "Sesuai PMK 168/2023, atas gaji pegawai tetap dipakai Biaya Jabatan (5% maks Rp500 rb/bln) sedangkan atas uang pensiun berkala dipakai Biaya Pensiun (5% maks Rp200 rb/bln); berbeda dari manfaat pensiun sekaligus yang bersifat final.",
    ))

    # 2C. Pegawai Tidak Tetap Harian/Mingguan/Satuan/Borongan/Bulanan (8 soal)
    s2.append((
        CH_21, "A", "jebakan", "",
        "PT Bangun mempekerjakan pekerja lepas harian (Pegawai Tidak Tetap, ber-NPWP) dengan upah harian sebesar Rp450.000 per hari pada hari ke-1 sampai ke-10 di Oktober 2026 (tidak dibayar bulanan). Berapa PPh Pasal 21 yang dipotong setiap harinya menurut PMK 168/2023?",
        "Rp0 (tarif TER Harian 0% untuk penghasilan bruto harian sampai dengan Rp450.000)",
        [
            "Rp2.250/hari (TER harian 0,5% × Rp450.000)",
            "Rp11.250/hari (Pasal 17 5% × 50% × Rp450.000)",
            "Rp0 sampai hari ke-9 lalu mulai dipotong pada hari ke-10 karena melewati PTKP bulanan Rp4,5 jt",
        ],
        "Batas ambang TER Harian (PP 58/2023 & PMK 168/2023): bruto s.d. Rp450.000/hari = 0%; > Rp450.000 s.d. Rp2.500.000/hari = 0,5% (aturan batas kumulatif Rp4,5 jt/Rp450 rb aturan lama sudah dihapus!).",
    ))
    s2.append((
        CH_21, "A", "hitungan", "",
        "Seorang tenaga kerja lepas harian (Pegawai Tidak Tetap, ber-NPWP) dibayar harian sebesar Rp1.200.000 per hari (bekerja 5 hari dan dibayar tiap hari). Berapa PPh Pasal 21 yang dipotong per hari menurut PMK 168/2023?",
        rp(round(1_200_000 * 0.005)),
        [rp(round((1_200_000 - 450_000) * 0.005)), rp(pph17(600_000)), rp(round(1_200_000 * 0.05))],
        "Untuk Pegawai Tidak Tetap yang tidak dibayar bulanan dengan bruto sehari > Rp450.000 s.d. Rp2.500.000 berlaku TER Harian 0,5% langsung atas seluruh bruto harian (tanpa dikurangi Rp450.000 terlebih dahulu!): 0,5% × Rp1.200.000 = Rp6.000/hari.",
    ))
    pph_ptt_hi = pph17(round(4_000_000 * 0.50))  # 5% * 2.000.000 = 100.000
    s2.append((
        CH_21, "B", "jebakan", "",
        "Seorang tenaga teknis lepas (Pegawai Tidak Tetap, ber-NPWP) dibayar upah harian sebesar Rp4.000.000 per hari (melebihi Rp2.500.000/hari). Berapa PPh Pasal 21 yang dipotong untuk 1 hari kerja menurut PMK 168/2023?",
        f"{rp(pph_ptt_hi)} (Tarif Pasal 17 5% × 50% × Rp4.000.000)",
        [
            rp(round(4_000_000 * 0.005)),
            rp(pph17(4_000_000)),
            rp(pph17(4_000_000 - 2_500_000)),
        ],
        f"Jebakan Pegawai Tidak Tetap berpenghasilan tinggi: apabila penghasilan bruto sehari (atau rata-rata sehari) LEBIH dari Rp2.500.000, TER Harian 0,5% tidak berlaku lagi; diganti Tarif Pasal 17 × (50% × penghasilan bruto sehari) = 5% × Rp2.000.000 = {rp(pph_ptt_hi)} (PMK 168/2023 Pasal 12).",
    ))
    avg_bor = 9_600_000 // 8  # 1.200.000 / hari
    pph_bor = round(9_600_000 * 0.005)  # 48.000 (0,5% * 1,2jt * 8)
    s2.append((
        CH_21, "B", "hitungan", "",
        "Pak Dani (Pegawai Tidak Tetap, ber-NPWP) menerima upah BORONGAN sebesar Rp9.600.000 untuk pekerjaan yang diselesaikan dalam 8 hari kerja (dibayar sekaligus setelah selesai, bukan dibayar bulanan). Berapa PPh Pasal 21 yang wajib dipotong pemberi kerja?",
        f"{rp(pph_bor)} (rata-rata sehari Rp1.200.000 kena TER Harian 0,5% × total Rp9.600.000)",
        [
            "Rp0 karena upah borongan tidak dibayar secara harian",
            rp(pph17(round(9_600_000 * 0.5))),
            rp(round((1_200_000 - 450_000) * 0.005 * 8)),
        ],
        f"Untuk upah mingguan/satuan/borongan yang tidak dibayar bulanan, tentukan dahulu rata-rata bruto sehari = Rp9.600.000 / 8 hari = Rp1.200.000. Karena berada pada rentang > Rp450 rb s.d. Rp2,5 jt, tarifnya 0,5% × Rp1.200.000 × 8 hari = {rp(pph_bor)}.",
    ))
    s2.append((
        CH_21, "A", "jebakan", "",
        "Tuan Eko (Pegawai Tidak Tetap, berstatus K/0 = Kategori A) dipekerjakan PT Karya dan menerima upah secara BULANAN tetap sebesar Rp6.500.000 pada November 2026 (bukan harian/mingguan). Jika lapisan bruto Rp6.300.001–Rp6.750.000 pada tabel TER Kategori A bertarif 1%, berapa PPh 21 Tuan Eko?",
        rp(round(6_500_000 * 0.01)),
        [rp(round(6_500_000 * 0.005)), "Rp0 karena upah pegawai tidak tetap selalu pakai TER harian batas Rp450 rb/hari", rp(pph17(round(6_500_000 * 0.5)))],
        "Sesuai Pasal 12 ayat (1) huruf b PMK 168/2023, Pegawai Tidak Tetap yang menerima penghasilan secara BULANAN dipotong menggunakan TER BULANAN (Kategori A/B/C), bukan TER Harian! 1% × Rp6.500.000 = Rp65.000.",
    ))
    avg_hi = 18_000_000 // 5  # 3.600.000 / hari (> 2,5 jt)
    pph_hi_w = pph17(round(avg_hi * 0.5)) * 5  # 5% * 1.800.000 = 90.000 * 5 = 450.000
    s2.append((
        CH_21, "B", "hitungan", "",
        "Seorang pekerja lepas ahli (Pegawai Tidak Tetap, ber-NPWP) menerima upah mingguan sebesar Rp18.000.000 untuk 5 hari kerja. Berapa total PPh Pasal 21 yang harus dipotong atas upah mingguan tersebut?",
        f"{rp(pph_hi_w)} (rata-rata Rp3.600.000/hari > Rp2,5 jt → 5 hari × 5% × 50% × Rp3.600.000)",
        [
            rp(round(18_000_000 * 0.005)),
            rp(pph17(round(18_000_000 * 0.5))),
            rp(pph17(18_000_000)),
        ],
        f"Rata-rata bruto sehari = Rp18.000.000 / 5 = Rp3.600.000 (melebihi Rp2.500.000/hari). Per hari dipotong Pasal 17 × (50% × Rp3.600.000) = 5% × Rp1.800.000 = Rp90.000; untuk 5 hari = {rp(pph_hi_w)}.",
    ))
    s2.append((
        CH_21, "A", "jebakan", "",
        "Ibu Lita adalah Pegawai Tidak Tetap harian tanpa NPWP yang menerima upah Rp1.000.000 dalam 1 hari kerja (TER Harian 0,5%). Jika ketentuan sanksi tanpa NPWP +20% diterapkan (NIK belum dipadankan), berapa PPh Pasal 21 yang dipotong?",
        rp(round(1_000_000 * 0.005 * 1.2)),
        [rp(round(1_000_000 * 0.005)), rp(round(1_000_000 * 0.005 * 2)), rp(round(1_000_000 * 0.025))],
        "Tarif PPh 21 bagi penerima yang tidak ber-NPWP adalah 120% (lebih tinggi 20%) dari tarif normal: 120% × (0,5% × Rp1.000.000) = Rp6.000.",
    ))
    s2.append((
        CH_21, "A", "konsep", "",
        "Apa perbedaan mendasar pemotongan Pegawai Tidak Tetap yang dibayar HARIAN antara aturan lama (PER-16/PJ/2016) dengan aturan berlaku PMK 168/2023?",
        "PMK 168/2023 menghapus ketentuan batas kumulatif bulanan Rp4.500.000 dan Rp10.200.000 serta menggantinya dengan TER Harian 0% (<=Rp450 rb), 0,5% (>Rp450 rb–Rp2,5 jt), dan Pasal 17 × 50% (>Rp2,5 jt)",
        [
            "PMK 168/2023 mempertahankan batas tidak kena pajak harian Rp450.000 hanya untuk 10 hari kerja pertama",
            "Pegawai tidak tetap dibebaskan dari PPh Pasal 21 sepenuhnya sejak 2024",
            "Semua pegawai tidak tetap kini wajib dikurangi PTKP 1/360 per hari",
        ],
        "PMK 168/2023 menyederhanakan perhitungan Pegawai Tidak Tetap dengan menghapus mekanisme batas kumulatif Rp4,5 jt/Rp10,2 jt dan langsung memakai TER Harian 0% / 0,5% atau Pasal 17 × 50% bruto.",
    ))

    # 2D. Bukan Pegawai (6 soal)
    bp1 = pph17(round(150_000_000 * 0.5))  # 5%*60jt + 15%*15jt = 3jt + 2.25jt = 5.250.000
    s2.append((
        CH_21, "A", "hitungan", "",
        "PT Maju membayar fee jasa arsitektur (Bukan Pegawai, ber-NPWP, melakukan penyerahan jasa berkesinambungan maupun tidak berkesinambungan) sebesar Rp150.000.000 pada Mei 2026 dan Rp150.000.000 lagi pada Agustus 2026. Berapakah PPh 21 yang dipotong pada bulan AGUSTUS 2026 menurut PMK 168/2023?",
        f"{rp(bp1)} (tidak bersifat kumulatif, sehingga Agustus tetap dihitung terpisah 50% × Rp150 jt × Pasal 17)",
        [
            f"{rp(pph17(150_000_000) - bp1)} (dihitung secara kumulatif dengan Mei dalam satu tahun kalender)",
            rp(pph17(150_000_000)),
            rp(round(150_000_000 * 0.02)),
        ],
        f"Salah satu perubahan paling krusial di PMK 168/2023: PPh 21 Bukan Pegawai tidak lagi memakai DPP kumulatif maupun PTKP meski berkesinambungan! Tiap bulan dihitung mandiri: 50% × Rp150 jt = Rp75 jt → 60 jt×5% + 15 jt×15% = {rp(bp1)}.",
    ))
    dok_pph = pph17(round(200_000_000 * 0.5))  # 5%*60jt + 15%*40jt = 9.000.000
    s2.append((
        CH_21, "B", "jebakan", "",
        "Pasien membayar biaya tindakan operasi ke RS Harapan total jasa dokter Rp200.000.000 dalam satu bulan, di mana RS memotong jasa manajemen rumah sakit 20% (Rp40.000.000) sehingga dokter menerima bersih Rp160.000.000 (ber-NPWP). Berapakah PPh Pasal 21 atas dr. Hendra menurut PMK 168/2023?",
        f"{rp(dok_pph)} (DPP 50% tetap dihitung dari jasa dokter BRUTO Rp200.000.000 yang dibayar pasien sebelum bagi hasil RS)",
        [
            f"{rp(pph17(round(160_000_000 * 0.5)))} (DPP 50% dihitung dari neto setelah dipotong manajemen RS Rp160 jt)",
            f"{rp(pph17(200_000_000))} (100% dari Rp200 jt tanpa pengali 50%)",
            rp(round(160_000_000 * 0.02)),
        ],
        f"Pasal 5 ayat (2) & lampiran PMK 168/2023 menegaskan bahwa dasar penghitungan PPh 21 dokter yang praktik di rumah sakit adalah seluruh jumlah penghasilan jasa dokter yang dibayarkan oleh PASIEN sebelum dipotong bagian/bagi hasil rumah sakit (Rp200 jt → 50% = Rp100 jt → PPh = {rp(dok_pph)}).",
    ))
    kons_mat = pph17(round((120_000_000 - 40_000_000) * 0.5))  # 40jt * 5% = 2.000.000
    s2.append((
        CH_21, "B", "kasus", "",
        "PT Mandiri mempekerjakan desainer interior perorangan (Bukan Pegawai, ber-NPWP) dengan kontrak total Rp120.000.000. Desainer melampirkan faktur pembelian material kayu/kain resmi sebesar Rp40.000.000 yang diserahkan terpisah sesuai kontrak. Berapa PPh 21 yang dipotong PT Mandiri?",
        f"{rp(kons_mat)} (material Rp40 jt dikeluarkan dari bruto bila ada dokumen faktur, lalu 5% × 50% × Rp80 jt)",
        [
            f"{rp(pph17(round(120_000_000 * 0.5)))} (material tidak pernah boleh dikecualikan pada PPh 21 Bukan Pegawai)",
            rp(pph17(80_000_000)),
            rp(round(80_000_000 * 0.02)),
        ],
        f"Menurut PMK 168/2023, jika imbalan kepada Bukan Pegawai mencakup penyerahan material/barang yang dibuktikan dengan faktur/kontrak tersendiri, bagian material (Rp40 jt) dikeluarkan dari penghasilan bruto sehingga DPP PPh 21 = 50% × (Rp120 jt - Rp40 jt) = Rp40 jt → PPh = {rp(kons_mat)}.",
    ))
    agen_npwp = pph17(round(80_000_000 * 0.5))  # 5%*40jt = 2.000.000
    s2.append((
        CH_21, "A", "hitungan", "",
        "Nona Maya bekerja sebagai agen asuransi paruh waktu (Bukan Pegawai, TIDAK memiliki NPWP dan NIK belum padan) dan menerima komisi Rp80.000.000 dalam satu bulan pada 2026. Berapa PPh Pasal 21 yang dipotong perusahaan asuransi?",
        f"{rp(round(agen_npwp * 1.2))} (5% × 50% × Rp80 jt = Rp2.000.000, lalu dinaikkan +20% menjadi Rp2.400.000)",
        [
            rp(agen_npwp),
            rp(round(pph17(80_000_000) * 1.2)),
            rp(round(80_000_000 * 0.02 * 2)),
        ],
        f"Bukan Pegawai dikenai Pasal 17 × (50% × bruto) = 5% × Rp40 jt = {rp(agen_npwp)}. Karena tanpa NPWP, PPh 21 dinaikkan +20% (bukan +100% seperti PPh 23!) menjadi {rp(round(agen_npwp * 1.2))}.",
    ))
    s2.append((
        CH_21, "A", "konsep", "",
        "Manakah kelompok profesi berikut yang seluruhnya masuk kategori pemotongan PPh Pasal 21 'Bukan Pegawai' (Pasal 17 × 50% × penghasilan bruto) di PMK 168/2023?",
        "Tenaga ahli (pengacara, akuntan, dokter, konsultan), seniman/olahragawan, penasihat, peneliti, pembawa iklan, pengedar iklan, agen asuransi, dan distributor MLM",
        [
            "Dewan komisaris, peserta seminar/lomba, dan mantan pegawai penerima bonus",
            "Pegawai tetap yang mendapat THR dan anggota direksi yang menerima gaji bulanan",
            "Buruh harian lepas dengan upah di bawah Rp450.000 per hari",
        ],
        "Pasal 3 & Pasal 12 PMK 168/2023 membedakan Bukan Pegawai (tarif Ps 17 × 50% bruto) dari Dewan Komisaris tidak teratur (TER Bulanan), Peserta Kegiatan & Mantan Pegawai (Ps 17 × 100% bruto), serta Pegawai Tidak Tetap harian.",
    ))
    s2.append((
        CH_21, "A", "jebakan", "",
        "Tuan Bima adalah KONSULTAN PAJAK ber-NPWP dengan status K/3 yang memberikan jasa review SPT kepada PT X (Bukan Pegawai, sekali bayar Rp100.000.000). Bolehkah Tuan Bima mengajukan pengurangan PTKP Rp72.000.000 pada pemotongan PPh 21 oleh PT X seperti aturan lama?",
        "Tidak boleh; dalam PMK 168/2023 pemotongan Bukan Pegawai tidak lagi memperhitungkan PTKP maupun akumulasi bulanan",
        [
            "Boleh, sepanjang Tuan Bima menyerahkan fotokopi NPWP dan kartu keluarga setiap bulan",
            "Boleh hanya untuk konsultan yang berpenghasilan dari satu perusahaan pemberi kerja",
            "Diganti dengan pengurangan Biaya Jabatan 5% maksimal Rp500.000 sebelum dikali 50%",
        ],
        "Salah satu pembaruan penting PMK 168/2023 adalah penghapusan syarat pengurang PTKP pada pemotongan Bukan Pegawai berkesinambungan maupun non-berkesinambungan; PT X selalu memotong Pasal 17 × (50% × bruto).",
    ))

    # 2E. Dewan Komisaris, Peserta Kegiatan, Mantan Pegawai, Penarikan Dana Pensiun (5 soal)
    s2.append((
        CH_21, "B", "jebakan", "",
        "Bapak Hendro (status K/0 = Kategori A) menjabat sebagai Komisaris Independen (TIDAK merangkap pegawai tetap) pada PT Delta. Pada Oktober 2026 ia menerima honorarium tidak teratur sebesar Rp20.000.000 (jika tarif TER Kategori A lapisan Rp20 jt adalah 8%). Berapakah PPh 21 yang dipotong PT Delta menurut PMK 168/2023?",
        f"{rp(round(20_000_000 * 0.08))} (menggunakan TER Bulanan × penghasilan bruto Rp20.000.000, bukan Pasal 17 kumulatif!)",
        [
            f"{rp(pph17(20_000_000))} (menggunakan Tarif Pasal 17 × Rp20.000.000 secara kumulatif)",
            f"{rp(pph17(10_000_000))} (diperlakukan sebagai Bukan Pegawai 50% × Rp20.000.000)",
            "Rp0 sampai honorarium melebihi PTKP Rp58.500.000",
        ],
        f"Jebakan khas PMK 168/2023: Anggota Dewan Komisaris/Dewan Pengawas yang menerima penghasilan TIDAK teratur (tidak merangkap pegawai tetap) kini dipotong menggunakan TER BULANAN × bruto tiap masa pajak, yaitu 8% × Rp20.000.000 = {rp(round(20_000_000 * 0.08))}!",
    ))
    pes_pph = pph17(120_000_000)  # 60*5% + 60*15% = 3jt + 9jt = 12.000.000
    s2.append((
        CH_21, "A", "jebakan", "",
        "Tuan Farhan (ber-NPWP, bukan karyawan penyelenggara) memenangkan hadiah perlombaan desain arsitektur tingkat nasional senilai Rp120.000.000 yang diselenggarakan oleh PT Properti. Bagaimana perhitungan pemotongan PPh atas hadiah lomba tersebut menurut PMK 168/2023?",
        f"Dipotong PPh 21 PESERTA KEGIATAN = {rp(pes_pph)} (Tarif Pasal 17 × 100% bruto Rp120.000.000, BUKAN 50% dan BUKAN PPh Final 25%!)",
        [
            f"{rp(pph17(60_000_000))} (Tarif Pasal 17 × 50% × Rp120.000.000 karena dianggap Bukan Pegawai)",
            f"{rp(round(120_000_000 * 0.25))} (dipotong PPh Final Pasal 4(2) hadiah undian 25%)",
            f"{rp(round(120_000_000 * 0.15))} (dipotong PPh Pasal 23 tarif 15%)",
        ],
        f"Hadiah perlombaan/penghargaan kepada Orang Pribadi merupakan objek PPh Pasal 21 Peserta Kegiatan (bukan hadiah undian 25% final dan bukan PPh 23 15% milik badan/bukan 50% bukan pegawai). Tarif = Pasal 17 × 100% bruto = 5%×60 jt + 15%×60 jt = {rp(pes_pph)}.",
    ))
    mp_pph = pph17(100_000_000)  # 3jt + 6jt = 9.000.000
    s2.append((
        CH_21, "A", "jebakan", "",
        "Ibu Dewi yang sudah RESIGN tahun lalu (berstatus MANTAN PEGAWAI, ber-NPWP) menerima pembayaran tantiem/jasa produksi tahun lalu dari bekas perusahaannya PT Angkasa sebesar Rp100.000.000 di bulan Juni 2026. Berapa PPh 21 yang wajib dipotong PT Angkasa?",
        f"{rp(mp_pph)} (Tarif Pasal 17 × 100% bruto Rp100.000.000 = Rp9.000.000)",
        [
            f"{rp(pph17(50_000_000))} (Tarif Pasal 17 × 50% × Rp100.000.000 = Rp2.500.000)",
            f"{rp(round(50_000_000 * 0.05))} (tarif final UMP/pesangon 0% & 5%)",
            "Rp0 karena status hubungan kerja sudah berakhir sehingga bukan objek PPh 21",
        ],
        f"Menurut PMK 168/2023 Pasal 14 & Lampiran, pembayaran jasa produksi, tantiem, gratifikasi, bonus, atau imbalan sejenis kepada MANTAN PEGAWAI dikenai Tarif Pasal 17 × 100% penghasilan bruto (non-kumulatif) = 5%×60 jt + 15%×40 jt = {rp(mp_pph)}.",
    ))
    dp_pph = pph17(80_000_000)  # 3jt + 3jt = 6.000.000
    s2.append((
        CH_21, "B", "jebakan", "",
        "Pak Yoga masih AKTIF bekerja sebagai pegawai tetap di PT X, namun ia melakukan penarikan uang manfaat pensiun dari Dana Pensiun (DPLK) sebesar Rp80.000.000 (ber-NPWP) pada Oktober 2026 (bukan penarikan setelah pensiun sekaligus). Bagaimana pemotongan PPh 21 oleh DPLK menurut PMK 168/2023?",
        f"{rp(dp_pph)} (bersifat TIDAK FINAL, Tarif Pasal 17 × 100% bruto Rp80.000.000 tanpa pengurangan PTKP maupun 50%)",
        [
            rp(round((80_000_000 - 50_000_000) * 0.05)),
            rp(pph17(40_000_000)),
            "Rp0 karena dana pensiun sampai Rp100.000.000 selalu dibebaskan dari pajak",
        ],
        f"Penarikan dana pensiun oleh peserta program pensiun yang MASIH BERSTATUS PEGAWAI (PMK 168/2023 Pasal 13) tidak mendapat fasilitas final 0%/5% melainkan dipotong PPh 21 tidak final = Tarif Pasal 17 × 100% bruto = 5%×60 jt + 15%×20 jt = {rp(dp_pph)}.",
    ))
    s2.append((
        CH_21, "A", "kasus", "",
        "Karyawan tetap PT Bintang ditunjuk perusahaan menjadi anggota panitia penyelenggara seminar internal perusahaan dan menerima honorarium kepanitiaan Rp5.000.000 pada Mei 2026 di luar gaji bulanannya Rp12.000.000. Bagaimana cara PT Bintang memotong PPh 21 honorarium tersebut?",
        "Digabungkan langsung dengan gaji Mei menjadi penghasilan bruto Rp17.000.000 lalu dikalikan TER Bulanan pegawai tetap bulan Mei (tidak dipotong terpisah sebagai Peserta Kegiatan)",
        [
            "Dipotong terpisah menggunakan Pasal 17 × 100% × Rp5.000.000 = Rp250.000",
            "Dipotong terpisah sebagai Bukan Pegawai = 5% × 50% × Rp5.000.000 = Rp125.000",
            "Dibebaskan dari PPh 21 karena diterima untuk kegiatan internal kantor",
        ],
        "Menurut PMK 168/2023, apabila peserta kegiatan atau panitia adalah PEGAWAI TETAP pada pemberi kerja yang sama, imbalan tersebut digabung ke bruto penghasilan Pegawai Tetap pada bulan bersangkutan (TER Bulanan).",
    ))

    # 2F. Pesangon & UMP/THT/JHT Sekaligus (4 soal)
    pes_sec = round(50_000_000 * 0 + 50_000_000 * 0.05 + 400_000_000 * 0.15 + 100_000_000 * 0.25)  # 0 + 2.5jt + 60jt + 25jt = 87.500.000
    s2.append((
        CH_21, "A", "hitungan", "",
        "Akibat efisiensi perusahaan pada November 2026, Bapak Joko mendapat Uang Pesangon yang dibayarkan SEKALIGUS sebesar Rp600.000.000 (ber-NPWP). Berapa total PPh Pasal 21 Final atas pesangon tersebut (PP 68/2009)?",
        f"{rp(pes_sec)} (0% s.d. 50 jt; 5% untuk >50–100 jt; 15% untuk >100–500 jt; 25% untuk >500 jt)",
        [
            f"{rp(pph17(600_000_000))} (menggunakan tarif progresif umum Pasal 17 UU PPh)",
            f"{rp(round(50_000_000 * 0 + 550_000_000 * 0.05))} (tarif sekaligus THT/JHT 0% & 5%)",
            f"{rp(round(600_000_000 * 0.25))} (flat 25% karena melebihi Rp500 juta)",
        ],
        f"Tarif PPh 21 Final Uang Pesangon Sekaligus (PP 68/2009): 0–50 jt (0% = Rp0) + 50–100 jt (5% = Rp2,5 jt) + 100–500 jt (15% × 400 jt = Rp60 jt) + >500 jt (25% × 100 jt = Rp25 jt) = {rp(pes_sec)}.",
    ))
    s2.append((
        CH_21, "B", "jebakan", "",
        "PT Ritel sepakat mencicil uang pesangon Pak Rudi senilai total Rp300.000.000 dalam 3 tahap: Rp100.000.000 di Desember 2024, Rp100.000.000 di Desember 2025, dan tahap terakhir Rp100.000.000 di Februari 2026 (TAHUN KALENDER KETIGA). Bagaimana perlakuan PPh 21 tahap ketiga di Februari 2026?",
        f"TIDAK bersifat final; dipotong Tarif Pasal 17 × Rp100.000.000 = {rp(pph17(100_000_000))} dan menjadi kredit pajak di SPT Tahunan OP Pak Rudi tahun 2026",
        [
            "Tetap bersifat final dengan melanjutkan lapisan tarif 15% × Rp100.000.000 = Rp15.000.000",
            "Dihitung ulang dari lapisan 0% dan 5% final seolah-olah pembayaran terpisah",
            "Dibebaskan seluruhnya karena bagian dari sisa pesangon tahun sebelumnya",
        ],
        f"Berdasarkan PP 68/2009 jo. PMK 168/2023, pembayaran pesangon secara bertahap hanya dianggap sekaligus (tarif final) selama selesai dalam maksimal 2 tahun kalender (2024–2025). Pembayaran memasuki tahun kalender ke-3 (2026) TIDAK final dan dikenai Pasal 17 umum ({rp(pph17(100_000_000))}).",
    ))
    jht_tax = round((180_000_000 - 50_000_000) * 0.05)  # 6.500.000
    s2.append((
        CH_21, "A", "jebakan", "",
        "Setelah pensiun penuh, Ibu Sari mencairkan seluruh saldo Uang Manfaat Pensiun / JHT BPJS Ketenagakerjaan sekaligus sebesar Rp180.000.000. Berapa PPh Pasal 21 Final yang dipotong atas pencairan tersebut?",
        f"{rp(jht_tax)} (0% s.d. Rp50.000.000, lalu 5% atas seluruh selisih Rp130.000.000 = Rp6.500.000)",
        [
            f"{rp(round(50_000_000 * 0.05 + 80_000_000 * 0.15))} (menggunakan lapisan tarif pesangon 0%/5%/15%)",
            f"{rp(pph17(180_000_000))} (menggunakan tarif Pasal 17 umum 5% dan 15%)",
            "Rp0 karena JHT yang dicairkan saat pensiun selalu bebas pajak seluruhnya",
        ],
        f"Bedakan tarif Pesangon vs Manfaat Pensiun/THT/JHT Sekaligus di PP 68/2009! Untuk UMP/THT/JHT sekaligus hanya ada DUA lapisan final: 0% s.d. Rp50 jt dan 5% untuk seluruh bagian di atas Rp50 jt (tidak ada 15%/25%): 5% × Rp130 jt = {rp(jht_tax)}.",
    ))
    s2.append((
        CH_21, "B", "kasus", "",
        "PT Sejati ber-NPWP memotong PPh 21 Final pesangon Rp200.000.000 milik pegawai yang TIDAK memiliki NPWP dan NIK belum tervalidasi. Apakah atas pemotongan PPh 21 Final uang pesangon dikenakan tarif lebih tinggi +20%?",
        "Tidak; sanksi tarif +20% karena tanpa NPWP hanya berlaku untuk pemotongan PPh Pasal 21 yang bersifat TIDAK FINAL",
        [
            "Ya, PPh 21 pesangon dinaikkan +20% apabila penerima belum memiliki NPWP",
            "Ya, dinaikkan +100% sama seperti sanksi tanpa NPWP di PPh Pasal 23",
            "Tidak, justru dipotong 5% flat tanpa menikmati lapisan 0% dan 5%",
        ],
        "Berdasarkan Pasal 21 ayat (5a) UU PPh dan PP 68/2009, kenaikan tarif 20% lebih tinggi karena tidak ber-NPWP tidak berlaku atas pemotongan PPh Pasal 21 yang bersifat FINAL (pesangon, UMP/THT/JHT sekaligus, honorarium PNS/TNI/Polri sumber APBN/APBD).",
    ))

    # ------------------------------------------------------------------
    # SECTION 3 (30 soal): PPN & SPT PPN (PMK 131/2024, Kode 01-09, dll.)
    # ------------------------------------------------------------------
    CH_PPN = "PPN & SPT PPN"
    s3: list[tuple] = []

    s3.append((
        CH_PPN, "A", "jebakan", "",
        "Pada Oktober 2026, PT Dagang (PKP) menjual 1 batch lemari pendingin standar (bukan barang mewah) dengan harga faktur DPP Rp300.000.000 dan 1 unit mobil sport mewah (objek PPnBM) dengan harga DPP Rp1.000.000.000. Sesuai PMK 131/2024, berapa PPN masing-masing pada Faktur Pajak?",
        "Lemari pendingin memakai DPP Nilai Lain (11/12 × Rp300 jt) × 12% = efektif 11% (Rp33.000.000); mobil sport mewah memakai tarif penuh 12% × Rp1.000 jt = Rp120.000.000",
        [
            "Keduanya memakai DPP Nilai Lain 11/12 sehingga efektif sama-sama 11%",
            "Keduanya dikenai PPN penuh 12% tanpa DPP Nilai Lain sejak 2025",
            "Mobil sport mewah memakai DPP Nilai Lain 11/12 (Rp110 jt) dan lemari pendingin 12% (Rp36 jt)",
        ],
        "PMK 131/2024 membedakan BKP/JKP non-mewah (memakai DPP Nilai Lain 11/12 → efektif 11%, Kode Faktur 04) dari BKP tergolong mewah/objek PPnBM (tarif penuh 12% × Harga Jual sejak 1 Jan 2025 untuk non-eceran/atau sesuai PMK 131/2024, Kode Faktur 01).",
    ))
    s3.append((
        CH_PPN, "A", "konsep", "",
        "Sejak berlakunya PMK 131/2024 dan Coretax, kode transaksi Faktur Pajak untuk penyerahan BKP/JKP umum (bukan barang mewah) kepada bukan pemungut PPN yang memakai DPP Nilai Lain 11/12 adalah kode...",
        "Kode 04 (DPP Nilai Lain)",
        ["Kode 01", "Kode 05", "Kode 07"],
        "Karena BKP/JKP non-mewah di bawah PMK 131/2024 dihitung dengan Dasar Pengenaan Pajak berupa Nilai Lain sebesar 11/12 dari harga jual/penggantian, kode faktur pajak yang digunakan adalah Kode 04 (sedangkan barang mewah menggunakan Kode 01).",
    ))
    s3.append((
        CH_PPN, "A", "jebakan", "",
        "PT Pengiriman Paket (PKP kurir/ekspedisi, memakai skema Besaran Tertentu 1,1% dengan Kode Faktur 05) dan PT Tambang Emas membeli truk operasional seharga Rp500.000.000 + PPN Masukan Rp55.000.000. Dapatkah PT Pengiriman Paket mengkreditkan PPN Masukan Rp55.000.000 tersebut dalam SPT PPN-nya?",
        "Tidak dapat dikreditkan; Pajak Masukan terkait penyerahan yang PPN-nya dipungut dengan Besaran Tertentu (Pasal 9A UU PPN / Kode 05) tidak dapat dikreditkan",
        [
            "Dapat dikreditkan 100% sebesar Rp55.000.000 karena truk merupakan harta berwujud 3M",
            "Dapat dikreditkan sebesar 80% sesuai pedoman penghitungan pengkreditan Pajak Masukan",
            "Dapat dikreditkan hanya jika PT Pengiriman Paket menyetor selisih kurang hingga 11%",
        ],
        "Sesuai Pasal 9A ayat (2) UU PPN dan PMK 71/2022 s.t.d.d. PMK 11/2025, PKP yang memungut & menyetor PPN menggunakan Besaran Tertentu (Kode Faktur 05, seperti jasa kurir 1,1%, agen asuransi 1,1%/2,2%, biro perjalanan 1,1%) TIDAK dapat mengkreditkan Pajak Masukan terkait penyerahan tersebut.",
    ))
    s3.append((
        CH_PPN, "A", "jebakan", "",
        "PT Elektronik (PKP) membagikan 10 unit televisi hasil produksinya secara GRATIS sebagai hadiah promosi (Pemberian Cuma-Cuma). Harga jual di toko per unit adalah Rp5.000.000, sedangkan Harga Pokok Produksi (HPP/laba kotor nol) adalah Rp3.500.000/unit. Berapa total DPP Nilai Lain pemberian cuma-cuma dan PPN Keluaran (PMK 131/2024) yang wajib dipungut PT Elektronik?",
        f"DPP awal = HPP Rp35.000.000; PPN Keluaran (efektif 11% = 12% × 11/12 × Rp35 jt) = {rp(round(35_000_000 * 0.11))}",
        [
            f"DPP = Harga Jual Rp50.000.000; PPN Keluaran = {rp(round(50_000_000 * 0.11))}",
            "Tidak terutang PPN karena tidak ada pembayaran uang dari penerima barang",
            f"DPP = HPP Rp35.000.000; PPN Keluaran 12% penuh = {rp(round(35_000_000 * 0.12))}",
        ],
        f"Pemberian cuma-cuma tetap terutang PPN menggunakan DPP berupa Harga Jual dikurangi Laba Kotor (Harga Pokok = Rp3,5 jt × 10 = Rp35 jt). Dengan PMK 131/2024 (11/12 × 12% = 11%), PPN Keluaran = 11% × Rp35 jt = {rp(round(35_000_000 * 0.11))}.",
    ))
    s3.append((
        CH_PPN, "A", "jebakan", "",
        "Pabrik Garmen PT Indah (PKP) mengambil 200 stel seragam produksinya sendiri (HPP Rp100.000/stel) untuk dipakai seragam karyawan produksi di pabrik (Pemakaian Sendiri untuk TUJUAN PRODUKTIF), dan 50 stel (HPP Rp100.000/stel) untuk sumbangan keluarga karyawan di luar kegiatan usaha (TUJUAN KONSUMTIF). Mana yang wajib menyetor PPN atas pemakaian sendiri?",
        f"Hanya pemakaian sendiri untuk tujuan KONSUMTIF (50 stel × Rp100 rb = Rp5 jt → PPN efektif 11% = {rp(round(5_000_000 * 0.11))}); pemakaian sendiri produktif tidak terutang PPN",
        [
            "Keduanya wajib menyetor PPN sebesar 11% dari HPP dan dikreditkan sebagai Pajak Masukan",
            "Pemakaian sendiri produktif terutang PPN, sedangkan pemakaian konsumtif dibebaskan",
            "Tidak ada yang terutang PPN karena barang tidak dijual ke pihak ketiga",
        ],
        f"Berdasarkan PP 44/2022 Pasal 6: pemakaian sendiri BKP/JKP untuk tujuan PRODUKTIF (langsung dipakai menghasilkan BKP/JKP terutang PPN) tidak dikenai PPN; hanya pemakaian sendiri untuk tujuan KONSUMTIF yang dipungut PPN (DPP HPP = Rp5 jt → PPN 11% = {rp(round(5_000_000 * 0.11))}).",
    ))
    s3.append((
        CH_PPN, "A", "jebakan", "",
        "PT Karya (PKP) melakukan dua penyerahan: (A) Penyerahan ke Kawasan Berikat yang mendapat fasilitas PPN TIDAK DIPUNGUT (Kode 07) senilai Rp400 juta; dan (B) Penyerahan buku pelajaran umum / barang strategis yang mendapat fasilitas DIBEBASKAN dari pengenaan PPN (Kode 08) senilai Rp400 juta. Atas masing-masing penyerahan, bagaimana status Pajak Masukan bahan bakunya?",
        "Pajak Masukan terkait Kode 07 (Tidak Dipungut) DAPAT dikreditkan; sedangkan Pajak Masukan terkait Kode 08 (Dibebaskan) TIDAK dapat dikreditkan",
        [
            "Pajak Masukan Kode 07 tidak dapat dikreditkan, sedangkan Kode 08 dapat dikreditkan",
            "Kedua fasilitas (Kode 07 maupun Kode 08) sama-sama melarang pengkreditan Pajak Masukan",
            "Kedua fasilitas (Kode 07 maupun Kode 08) memperbolehkan pengkreditan Pajak Masukan 100%",
        ],
        "Pasal 16B ayat (2) dan (3) UU PPN: untuk penyerahan PPN Tidak Dipungut (Kode 07), Pajak Masukan tetap DAPAT dikreditkan (bahkan bisa direstitusi tiap masa bagi eksportir/kawasan berikat tertentu); untuk penyerahan Dibebaskan (Kode 08), Pajak Masukan TIDAK dapat dikreditkan.",
    ))
    s3.append((
        CH_PPN, "A", "kasus", "",
        "PT Tekstil (PKP) yang tidak bergerak di bidang penjualan mobil bekas menjual 2 aset perusahaan pada Oktober 2026: (1) Truk angkut barang (dulu PM-nya dikreditkan saat dibeli) seharga Rp150.000.000; dan (2) Sedan direksi (dulu PM-nya TIDAK dapat dikreditkan sesuai Ps 9(8)c) seharga Rp250.000.000. Mana yang terutang PPN Pasal 16D (Kode 09)?",
        "Hanya penjualan Truk angkut barang (Rp150.000.000) yang terutang PPN Pasal 16D; penjualan Sedan direksi TIDAK terutang PPN Pasal 16D",
        [
            "Keduanya terutang PPN Pasal 16D dengan total DPP Rp400.000.000",
            "Hanya penjualan Sedan direksi yang terutang PPN Pasal 16D, sedangkan truk dikecualikan",
            "Keduanya tidak terutang PPN karena PT Tekstil bukan dealer kendaraan",
        ],
        "Pasal 16D UU PPN mengecualikan pengenaan PPN atas pengalihan aktiva yang Pajak Masukannya saat perolehan tidak dapat dikreditkan berdasarkan Pasal 9 ayat (8) huruf b (tidak berhubungan langsung dengan usaha) dan huruf c (perolehan sedan/station wagon).",
    ))
    s3.append((
        CH_PPN, "A", "jebakan", "",
        "Sebuah Faktur Pajak Masukan diterbitkan tertanggal 12 Mei 2026. Paling lambat pada SPT Masa PPN Masa Pajak apa Faktur Pajak Masukan tersebut masih boleh dikreditkan menurut Pasal 9 ayat (9) UU PPN?",
        "Masa Pajak Agustus 2026 (paling lambat 3 masa pajak setelah berakhirnya masa pajak dibuatnya Faktur Pajak)",
        [
            "Masa Pajak Juli 2026 (2 bulan setelah Mei)",
            "Masa Pajak Desember 2026 atau hingga akhir tahun buku 2026",
            "Masa Pajak Mei 2027 (hingga 12 bulan setelah penerbitan faktur pajak)",
        ],
        "Pasal 9 ayat (9) UU PPN: Pajak Masukan yang dapat dikreditkan tetapi belum dikreditkan dengan Pajak Keluaran pada masa pajak yang sama dapat dikreditkan pada masa pajak berikutnya paling lama 3 masa pajak setelah berakhirnya masa pajak saat Faktur Pajak dibuat (Mei → Jun, Jul, Ags).",
    ))
    s3.append((
        CH_PPN, "A", "jebakan", "",
        "Pada era Coretax (PMK 81/2024 jo. PMK 112/2022), PT Nusantara yang berpusat di Jakarta (NPWP 16 digit) mengirim barang dagangan kepada kantor cabangnya di Surabaya yang berstatus NITKU (dalam satu NPWP perusahaan yang sama). Bagaimana status PPN atas pemindahan barang antarcabang ini?",
        "Tidak terutang PPN karena seluruh cabang kini otomatis terpusat di NPWP Pusat dengan NITKU (tidak perlu SK pemusatan dan tidak ada penyerahan antarcabang)",
        [
            "Wajib menerbitkan Faktur Pajak antarcabang dengan DPP sebesar Harga Pokok Penjualan",
            "Terutang PPN hanya apabila cabang Surabaya belum mengajukan surat pemusatan PPN tahunan",
            "Terutang PPN 11% apabila dikirim melewati batas provinsi",
        ],
        "Di era NPWP 16 digit + NITKU (Coretax, PMK 81/2024), tempat pengukuhan PKP dan administrasi PPN secara otomatis menggunakan NPWP Pusat (pemusatan tempat PPN terutang secara sistem), sehingga mutasi barang antar NITKU dalam satu entitas badan bukan lagi penyerahan kena PPN.",
    ))
    s3.append((
        CH_PPN, "A", "hitungan", "Klaster 5: PPN KMS & PPh 22",
        "Tuan Arman (bukan PKP) membangun rumah tinggal pribadi secara swakelola di luar kegiatan usaha seluas 260 m². Pada Oktober 2026 ia membeli lahan tanah Rp700.000.000 dan mengeluarkan biaya material + upah tukang Rp350.000.000 (sudah termasuk PPN bahan material). Sesuai PMK 11/2025, berapa PPN Kegiatan Membangun Sendiri (KMS) Oktober 2026?",
        f"{rp(round(350_000_000 * 0.022))} (2,2% × Rp350.000.000 biaya bangunan saja, tanpa harga tanah)",
        [
            rp(round((700_000_000 + 350_000_000) * 0.022)),
            rp(round(350_000_000 * 0.11)),
            rp(round(350_000_000 * 0.024)),
        ],
        f"Syarat KMS (>= 200 m²): PPN KMS = besaran tertentu 2,2% (20% × efektif 11% menurut PMK 61/2022 & PMK 11/2025) × seluruh biaya pembangunan bulan tsb TIDAK termasuk harga perolehan tanah = 2,2% × Rp350 jt = {rp(round(350_000_000 * 0.022))}.",
    ))
    s3.append((
        CH_PPN, "A", "jebakan", "Klaster 5: PPN KMS & PPh 22",
        "Jika sebuah kantor/rumah dibangun secara bertahap dan selesai dalam 1 tahun seluas total 180 m² (di bawah 200 m²) tanpa menggunakan kontraktor PKP, berapa PPN KMS terutang dan apa batas luas bangunan KMS yang dikenai PPN?",
        "Rp0 (tidak terutang PPN KMS karena luas keseluruhan bangunan kurang dari 200 m²)",
        [
            "Tetap terutang PPN KMS 2,2% karena batas luas KMS adalah minimal 100 m²",
            "Terutang PPN KMS 1,1% (setengah tarif) untuk bangunan 100–199 m²",
            "Terutang PPN 11% atas upah tukang saja apabila luas < 200 m²",
        ],
        "Salah satu syarat kumulatif objek PPN Kegiatan Membangun Sendiri (KMS) adalah luas bangunan paling sedikit 200 m². Bila di bawah 200 m² (dan tidak dikerjakan bertahap dalam tenggang waktu < 2 tahun yang mencapai >= 200 m²), tidak terutang PPN KMS.",
    ))
    s3.append((
        CH_PPN, "A", "jebakan", "",
        "Bank Mandiri/Bank Komersial (PKP) menjual Agunan Yang Diambil Alih (AYDA) berupa tanah/bangunan kredit macet kepada debitur/pembeli baru senilai Rp2.000.000.000 pada 2026. Sesuai PMK 41/2023 s.t.d.d. PMK 11/2025, berapakah PPN besaran tertentu yang wajib dipungut atas penyerahan AYDA?",
        f"{rp(round(2_000_000_000 * 0.011))} (1,1% dari harga jual AYDA, dan PPN Masukan terkaitnya tidak dapat dikreditkan)",
        [
            rp(round(2_000_000_000 * 0.11)),
            rp(round(2_000_000_000 * 0.022)),
            "Rp0 karena seluruh transaksi perbankan dan penjualan jaminan kredit dibebaskan dari PPN",
        ],
        f"Penyerahan agunan yang diambil alih (AYDA) oleh kreditur kepada pembeli agunan merupakan penyerahan BKP yang dikenai PPN besaran tertentu 10% × 11% = 1,1% × Rp2.000.000.000 = {rp(round(2_000_000_000 * 0.011))} (PMK 41/2023 jo. PMK 11/2025).",
    ))
    s3.append((
        CH_PPN, "A", "kasus", "",
        "PT Ritel Elektronik (PKP) menjual HP secara eceran seharga Rp11.100.000 (SUDAH termasuk PPN non-mewah PMK 131/2024) kepada konsumen akhir pada 2026, serta menerbitkan faktur digunggung. Berapakah PPN Keluaran per unit?",
        rp(round(11_100_000 * 11 / 111)),
        [rp(round(11_100_000 * 0.11)), rp(round(11_100_000 * 12 / 112)), rp(round(11_100_000 * 0.12))],
        "Harga eceran sudah termasuk PPN 11%: DPP = Rp11.100.000 × 100/111 = Rp10.000.000, sehingga PPN Keluaran = Rp11.100.000 - Rp10.000.000 = Rp1.100.000 (11/111 × harga jual).",
    ))
    s3.append((
        CH_PPN, "B", "kasus", "",
        "PT Startup baru dikukuhkan sebagai PKP pada Januari 2024 dan sampai Juni 2026 BELUM juga melakukan penyerahan BKP/JKP (belum berproduksi), namun pada 2024–2025 sudah mengkreditkan & merestitusi Pajak Masukan atas pembelian mesin modal (bukan barang modal tertentu yg diberi waktu lebih lama). Batas jangka waktu umum PKP belum berproduksi sesuai UU HPP adalah...",
        "3 tahun sejak masa pajak pengkreditan Pajak Masukan pertama kali (bila melewati jangka waktu dan belum ada penyerahan, PM wajib dibayar kembali)",
        [
            "1 tahun sejak pengukuhan PKP",
            "10 tahun seragam untuk seluruh jenis bidang usaha tanpa pengecualian",
            "5 tahun hanya untuk perusahaan jasa konsultan",
        ],
        "Pasal 9 ayat (6a)–(6f) UU PPN: apabila dalam jangka waktu 3 tahun (atau 5/6 tahun untuk sektor usaha tertentu berdasarkan PMK) sejak masa pengkreditan pertama PKP belum berproduksi/melakukan penyerahan kena pajak, PKP wajib membayar kembali Pajak Masukan atas barang modal yang telah dikreditkan/direstitusi.",
    ))
    s3.append((
        CH_PPN, "B", "kasus", "",
        "Berdasarkan pemeriksaan pajak, KPP mengukuhkan CV Terlambat sebagai PKP SECARA JABATAN pada 2026 karena omzet tahun 2024–2025 ternyata telah melewati Rp4,8 M. Ketika DJP menghitung kurang bayar PPN masa lalu (2025), berapa Pajak Masukan yang dapat diperhitungkan sebagai kredit pajak untuk masa pajak sebelum dikukuhkan?",
        "80% dari Pajak Keluaran yang seharusnya dipungut (Pasal 9 ayat (9a) UU PPN jo. PMK 164/2023)",
        [
            "0% karena seluruh faktur pajak masukan sebelum pengukuhan PKP otomatis hangus",
            "100% sesuai seluruh bukti faktur pembelian yang dimiliki CV Terlambat",
            "50% dari Pajak Keluaran yang seharusnya dipungut",
        ],
        "Pasal 9 ayat (9a) UU PPN (UU Cipta Kerja/HPP): PKP yang dikukuhkan secara jabatan atau terlambat lapor PKP berhak mengkreditkan Pajak Masukan sebelum pengukuhan sebesar pedoman 80% dari Pajak Keluaran yang seharusnya dipungut.",
    ))
    s3.append((
        CH_PPN, "A", "jebakan", "",
        "Perusahaan eksportir tekstil PT Garment (PKP) melakukan ekspor pakaian jadi ke Jepang dengan nilai ekspor FOB Rp2.000.000.000 dan memperoleh Jasa Maklon (Jasa Kena Pajak yang hasilnya diekspor) ke luar negeri senilai Rp500.000.000. Berapa PPN Keluaran dan bagaimana hak atas Pajak Masukan bahan bakunya?",
        "PPN Keluaran Rp0 (tarif ekspor BKP & JKP tertentu 0%) dan Pajak Masukan terkait tetap DAPAT dikreditkan / diajukan restitusi",
        [
            "PPN Keluaran Rp0 dan seluruh Pajak Masukan TIDAK dapat dikreditkan",
            "Ekspor JKP terutang PPN 11%, sedangkan hanya ekspor BKP yang bertarif 0%",
            "Keduanya dikenai PPN Besaran Tertentu 1,1%",
        ],
        "Berdasarkan Pasal 7 ayat (2) UU PPN, ekspor BKP berwujud, ekspor BKP tidak berwujud, dan ekspor JKP tertentu (jasa maklon, perbaikan/perawatan barang bergerak di luar pabean, jasa konstruksi atas barang tidak bergerak di luar pabean, serta jasa lainnya dalam PMK) dikenai PPN 0% dan PM-nya tetap dapat dikreditkan.",
    ))
    s3.append((
        CH_PPN, "A", "konsep", "",
        "Apabila PT A menerima pembayaran UANG MUKA (DP) sebesar Rp100.000.000 pada 20 September 2026 atas kontrak penjualan barang senilai Rp500.000.000 yang baru diserahkan barangnya pada 15 November 2026, kapan saat pembuatan Faktur Pajak atas uang muka tersebut?",
        "Pada tanggal 20 September 2026 (saat penerimaan pembayaran uang muka karena pembayaran terjadi sebelum penyerahan barang)",
        [
            "Pada tanggal 15 November 2026 bersamaan seluruh nilai Rp500.000.000 sekaligus",
            "Pada akhir bulan September 2026 untuk penjualan kredit biasa",
            "Pada saat pelunasan sisa Rp400.000.000 diterima di Desember 2026",
        ],
        "Pasal 13 ayat (1a) UU PPN: Faktur Pajak wajib dibuat pada saat penyerahan BKP/JKP, atau pada SAAT PENERIMAAN PEMBAYARAN dalam hal penerimaan pembayaran (termasuk uang muka/DP) terjadi sebelum penyerahan!",
    ))
    s3.append((
        CH_PPN, "A", "jebakan", "",
        "PT Bintang (PKP) terlambat membuat Faktur Pajak melewati jangka waktu 3 bulan sejak saat Faktur Pajak seharusnya dibuat (bukan digunggung). Apa konsekuensi hukum terhadap Faktur Pajak tersebut bagi penjual (PT Bintang) dan pembelinya menurut Pasal 13 & 14 UU PPN?",
        "Faktur Pajak yang dibuat melewati 3 bulan DIANGGAP TIDAK DIBUAT: Penjual dikenai denda STP 1% dari DPP dan Pembeli TIDAK dapat mengkreditkannya sebagai Pajak Masukan",
        [
            "Tetap sah asalkan penjual melunasi denda bunga KMK + 5% atas keterlambatan setor",
            "Penjual hanya didenda Rp500.000 dan Pembeli tetap dapat mengkreditkan selama masih masa + 3 bulan",
            "Pembeli yang wajib menanggung denda 1% DPP apabila mengunggah faktur tersebut",
        ],
        "Sesuai PER-03/PJ/2022 s.t.d.d. PER-11/PJ/2025: Faktur Pajak yang diunggah/dibuat melewati 3 bulan sejak saat seharusnya dibuat dianggap TIDAK dibuat Faktur Pajak → penjual terkena STP Pasal 14(4) 1% × DPP dan pembelinya dilarang mengkreditkan Pajak Masukan tsb.",
    ))
    s3.append((
        CH_PPN, "A", "konsep", "",
        "Manakah kelompok barang/jasa berikut yang menurut UU HPP sudah resmi DIKELUARKAN menjadi barang/jasa kena PPN atau barang mewah tertentu (BUKAN lagi dikecualikan secara otomatis di Pasal 4A) dan mendapatkan fasilitas PPN Dibebaskan / tarif khusus sesuai PP 49/2022?",
        "Barang kebutuhan pokok (beras, daging, telur, susu, kedelai, garam) serta jasa pendidikan, jasa kesehatan, dan jasa angkutan umum — berpindah dari Non-BKP/JKP Pasal 4A ke BKP/JKP Strategis Fasilitas Dibebaskan Pasal 16B (PP 49/2022)",
        [
            "Jasa katering/restoran dan jasa perhotelan menjadi objek PPN 11% penuh",
            "Air bersih dan listrik rumah tangga > 6.600 VA menjadi dibebaskan sepenuhnya",
            "Aset kripto dan jasa pialang berjangka menjadi barang kena PPN 11% penuh dengan Faktur Pajak",
        ],
        "UU HPP memindahkan barang kebutuhan pokok, jasa pendidikan, kesehatan, sosial, keuangan/asuransi, dan angkutan umum dari Pasal 4A (Non-Objek) menjadi BKP/JKP yang mendapat fasilitas PPN Dibebaskan (PP 49/2022), sedangkan katering/hotel tetap Non-Objek PPN dan kripto di PMK 50/2025 bukan objek PPN (kena PPh 22 final).",
    ))
    s3.append((
        CH_PPN, "B", "hitungan", "",
        "Pada Masa Oktober 2026 PT Campuran (PKP) melakukan dua jenis penyerahan: (1) Penyerahan terutang PPN Rp600.000.000; dan (2) Penyerahan yang DIBEBASKAN PPN Rp400.000.000 (Kode 08). Untuk keperluan bersama (kantor pusat yang dipakai keduanya), PT Campuran membeli komputer kantor dengan Pajak Masukan Rp30.000.000. Berapa PPN Masukan yang dapat dikreditkan?",
        f"{rp(round(30_000_000 * 600 / 1000))} (proporsional 600 jt / 1.000 jt = 60% × Rp30.000.000)",
        [
            "Rp30.000.000 (100% dikreditkan karena pembelian untuk kantor pusat)",
            "Rp12.000.000 (proporsional 40% dari penyerahan yang dibebaskan)",
            "Rp0 (tidak dapat dikreditkan sama sekali jika terdapat penyerahan dibebaskan)",
        ],
        f"Berdasarkan Pasal 9 ayat (5)–(6) UU PPN dan PMK 186/2022, untuk pengeluaran yang digunakan bersama antara penyerahan terutang PPN dan dibebaskan PPN, PM yang dapat dikreditkan dihitung berdasarkan pedoman proporsi penyerahan yang terutang PPN = 600/1.000 × Rp30 jt = {rp(round(30_000_000 * 600 / 1000))}.",
    ))
    s3.append((
        CH_PPN, "A", "konsep", "",
        "PT Mobil Bekas (PKP pedagang kendaraan bermotor bekas) menjual mobil bekas bukan barang mewah kepada konsumen seharga Rp200.000.000 pada 2026. Berdasarkan PMK 11/2025, berapakah tarif PPN besaran tertentu yang harus dipungut PT Mobil Bekas dan apakah PPN Masukannya dapat dikreditkan?",
        f"Tarif besaran tertentu 1,1% = {rp(round(200_000_000 * 0.011))} (10% × 11%); Pajak Masukan atas perolehan & pemeliharaannya TIDAK dapat dikreditkan",
        [
            "Tarif efektif 11% (Rp22.000.000) dan Pajak Masukan dapat dikreditkan 100%",
            "Tarif besaran tertentu 2,2% (Rp4.400.000) dan Pajak Masukan dapat dikreditkan",
            "Tarif besaran tertentu 1,2% dan dikreditkan 80% secara otomatis",
        ],
        f"Sesuai PMK 79/2024 jo. PMK 11/2025, penyerahan kendaraan bermotor bekas oleh PKP pedagang kendaraan bermotor bekas dikenai PPN besaran tertentu 1,1% × harga jual = {rp(round(200_000_000 * 0.011))} (Kode Faktur 05) dan Pajak Masukannya tidak dapat dikreditkan.",
    ))
    s3.append((
        CH_PPN, "A", "kasus", "",
        "Dalam SPT Masa PPN Oktober 2026, PT Maju mencatatkan Pajak Keluaran Rp85.000.000 dan Pajak Masukan Rp110.000.000 (lebih bayar Rp25.000.000). Jika PT Maju TIDAK masuk kategori eksportir/WAPU/risiko rendah yang boleh restitusi tiap masa, kapan kelebihan pajak Rp25.000.000 tersebut boleh dimintakan restitusi (pengembalian)?",
        "Dikompensasikan ke masa pajak berikutnya terlebih dahulu; restitusi bagi PKP umum baru dapat diajukan pada AKHIR TAHUN BUKU (Desember)",
        [
            "Boleh langsung direstitusi setiap akhir masa pajak (bulanan) tanpa syarat apa pun",
            "Hangus apabila tidak habis dikompensasikan dalam 3 masa pajak berikutnya",
            "Dikreditkan sebagai kredit pajak di SPT Tahunan PPh Badan Form 1771",
        ],
        "Pasal 9 ayat (4) dan (4a) UU PPN: kelebihan Pajak Masukan pada suatu masa pajak dikompensasikan ke masa berikutnya dan bagi PKP umum hanya dapat diajukan restitusi pada akhir tahun buku (kecuali kriteria Pasal 9 ayat (4b) seperti ekspor/WAPU/belum berproduksi).",
    ))
    s3.append((
        CH_PPN, "B", "kasus", "",
        "Apabila terjadi pembatalan transaksi jasa atau penjualan setelah Faktur Pajak di-approve dan dilaporkan oleh Penjual dalam SPT Masa PPN (pembeli belum melakukan retur karena belum sempat ada penyerahan nyata), instrumen administrasi yang tepat dibuat Penjual adalah...",
        "Pembatalan Faktur Pajak (oleh PKP Penjual disertai bukti pembatalan transaksi/kontrak, dan Penjual membetulkan SPT Masa PPN terkait)",
        [
            "Nota Retur yang wajib diterbitkan oleh pihak Pembeli",
            "Membiarkan Faktur Pajak aktif dan mengkreditkannya sebagai Pajak Masukan bulan depan",
            "Menerbitkan Faktur Pajak Pengganti dengan nilai DPP Rp0",
        ],
        "Pembatalan transaksi (tidak jadi ada penyerahan) dilakukan lewat Pembatalan Faktur Pajak oleh Penjual (bukan Faktur Pengganti Rp0, dan Nota Retur hanya jika barang sudah diserahkan lalu dikembalikan fisik/batal sebagian jasa).",
    ))
    s3.append((
        CH_PPN, "A", "konsep", "",
        "Kapan batas akhir penyetoran dan pelaporan SPT Masa PPN untuk Masa Pajak Oktober 2026 sesuai Pasal 15A UU PPN dan PMK 81/2024?",
        "Akhir bulan berikutnya setelah berakhirnya masa pajak, yaitu paling lambat 30 November 2026 (sebelum SPT Masa PPN disampaikan)",
        [
            "Setor tanggal 15 November 2026 dan lapor tanggal 20 November 2026",
            "Setor dan lapor bersamaan pada tanggal 15 November 2026",
            "Setor tanggal 20 November 2026 dan lapor paling lambat 31 Desember 2026",
        ],
        "Berbeda dengan PPh Masa (15–20) dan Bea Meterai (15–15), penyetoran PPN kurang bayar maupun pelaporan SPT Masa PPN paling lambat dilakukan pada AKHIR BULAN BERIKUTNYA setelah masa pajak berakhir (Pasal 15A UU PPN & PMK 81/2024).",
    ))
    s3.append((
        CH_PPN, "A", "jebakan", "",
        "PT Karya lupa melaporkan SPT Masa PPN Nihil untuk Masa September 2026 dan baru melaporkannya pada 5 November 2026. Berapa sanksi denda keterlambatan pelaporan SPT Masa PPN menurut Pasal 7 ayat (1) UU KUP?",
        "Rp500.000 (dikenakan tetap per masa pajak meski nilai kurang bayarnya Nihil)",
        [
            "Rp100.000 sama seperti SPT Masa PPh 21 dan PPh 23",
            "Rp1.000.000 karena PT Karya merupakan Wajib Pajak Badan PKP",
            "Rp0 karena SPT Masa PPN berstatus Nihil tidak memiliki pajak terutang",
        ],
        "Pasal 7 ayat (1) UU KUP menetapkan denda keterlambatan lapor SPT Masa PPN sebesar Rp500.000 per SPT Masa (sedangkan SPT Masa lain & SPT Tahunan OP Rp100.000, SPT Tahunan Badan Rp1.000.000), berlaku pula bagi SPT Nihil/Lebih Bayar.",
    ))
    s3.append((
        CH_PPN, "B", "kasus", "",
        "PT Indo (PKP) menerima jasa periklanan daring / platform software dari Google Asia Pacific Pte Ltd (Subjek Pajak Luar Negeri tanpa BUT) senilai Rp100.000.000. Kewajiban PPN atas Pemanfaatan JKP dari Luar Daerah Pabean adalah...",
        "Jika dipungut melalui PMSE oleh Google (bukan PMSE maka disetor sendiri PT Indo memakai SSP sebagai PPN JKP Luar Negeri sebesar efektif 11% = Rp11.000.000 paling lambat tgl 15 bulan berikutnya, dan SSP tersebut DAPAT dikreditkan sebagai PM oleh PT Indo sepanjang memenuhi syarat formal)",
        [
            "Dibebaskan dari PPN karena Google Asia tidak memiliki kantor BUT di Indonesia",
            "Dipungut PPN sebesar 2,2% sama seperti KMS oleh PT Indo tanpa dapat dikreditkan",
            "Hanya terutang PPh Pasal 26 (20%) sedangkan PPN-nya tidak terutang di Indonesia",
        ],
        "Pemanfaatan BKP Tak Berwujud/JKP dari luar daerah pabean di dalam daerah pabean terutang PPN (Pasal 4(1)d/e UU PPN). Jika tidak dipungut pemungut PMSE, pihak yang memanfaatkan wajib menyetor PPN JLN via SSP paling lambat tgl 15 bulan berikutnya dan SSP yang sah dipersamakan dengan Faktur Pajak yang dapat dikreditkan.",
    ))
    s3.append((
        CH_PPN, "A", "konsep", "",
        "Manakah yang merupakan batas kriteria PKP PPN dalam permohonan pengembalian pendahuluan (restitusi cepat) Pasal 17D UU KUP sesuai PMK 28/2026 (berlaku 1 Mei 2026)?",
        "Jumlah lebih bayar paling banyak Rp1.000.000.000 dengan syarat total penyerahan/peredaran bruto setahun sebelumnya paling banyak Rp4.200.000.000 (atau ketentuan pasal terkait; selesai 1 bulan)",
        [
            "Jumlah lebih bayar PPN paling banyak Rp5.000.000.000 tanpa batas penyerahan",
            "Jumlah lebih bayar PPN maksimal Rp100.000.000 dan diproses dalam 15 hari kerja",
            "Berlaku hanya bagi eksportir barang mewah dengan nilai ekspor > Rp10 miliar",
        ],
        "PMK 28/2026 memperbarui batasan restitusi pendahuluan Pasal 17D mulai 1 Mei 2026: PKP yang menyampaikan SPT Masa PPN dengan lebih bayar <= Rp1 miliar dan jumlah penyerahan <= Rp4,2 miliar (diselesaikan maksimal 1 bulan).",
    ))
    s3.append((
        CH_PPN, "B", "kasus", "",
        "PT Logam Mulia (PKP pabrikan/pedagang emas perhiasan) menyerahkan emas perhiasan hasil produksinya kepada pedagang emas perhiasan lainnya (PKP) senilai Rp500.000.000 pada 2026. Berdasarkan PMK 48/2023 jo. PMK 11/2025, berapa tarif PPN besaran tertentu yang dipungut PT Logam Mulia?",
        "1,1% dari harga jual (10% × 11%) karena diserahkan oleh pabrikan kepada pedagang emas lainnya (atau 1,65% jika diserahkan ke konsumen akhir; Pajak Masukan tidak dapat dikreditkan)",
        [
            "0% dibebaskan untuk seluruh emas perhiasan maupun emas batangan",
            "12% penuh dengan pengkreditan Pajak Masukan 100%",
            "2,2% seragam untuk penyerahan ke pedagang maupun konsumen akhir",
        ],
        "PMK 48/2023 jo. PMK 11/2025 menetapkan besaran tertentu PPN emas perhiasan bagi pabrikan/pedagang yang memiliki Faktur Pajak lengkap atas perolehannya: 1,1% (10% × 11%) jika diserahkan oleh pabrikan ke pedagang/pabrikan lain atau antar-pedagang dengan bukti lengkap, dan 1,65% (15% × 11%) ke konsumen akhir.",
    ))
    s3.append((
        CH_PPN, "A", "jebakan", "",
        "PT Jasa (PKP) membuat Faktur Pajak tanggal 10 Oktober 2026, namun karena ada kesalahan penulisan alamat pembeli pada Faktur Pajak, PT Jasa melakukan PERBAIKAN dengan menerbitkan Faktur Pajak Pengganti pada 2 November 2026. Masa Pajak mana pelaporan perubahan Faktur Pajak Pengganti tsb dilakukan?",
        "Di Masa Pajak OKTOBER 2026 (mengikuti tanggal Faktur Pajak awal yang diganti, sehingga SPT Masa Oktober 2026 dibetulkan apabila sudah dilaporkan)",
        [
            "Di Masa Pajak November 2026 sesuai tanggal Faktur Pajak Pengganti diterbitkan",
            "Diperbolehkan memilih antara Oktober atau November 2026 mana yang lebih menguntungkan",
            "Tidak perlu dilaporkan oleh penjual karena nomor seri utamanya tidak berubah",
        ],
        "Faktur Pajak Pengganti tetap mengacu pada Masa Pajak Faktur Pajak yang diganti (Oktober 2026), sehingga baik Penjual maupun Pembeli yang sudah mengkreditkan wajib melakukan pembetulan pada SPT Masa Oktober 2026.",
    ))
    s3.append((
        CH_PPN, "A", "konsep", "",
        "Jika seorang pengusaha non-PKP ternyata menerbitkan dokumen menyerupai Faktur Pajak dan memungut PPN dari pembelinya tanpa memiliki status PKP, sanksi apa yang berlaku menurut Pasal 14 dan Pasal 39A UU KUP?",
        "Melanggar Pasal 39A huruf b UU KUP (menerbitkan faktur pajak tapi belum dikukuhkan sebagai PKP: ancaman pidana penjara 2–6 tahun dan/atau denda 2x–6x jumlah pajak dalam faktur pajak, plus wajib menyetor PPN yang telanjur dipungut)",
        [
            "Cukup dikukuhkan PKP secara jabatan dan didenda administratif Rp500.000",
            "Pembelinya yang didenda 1% karena menerima faktur dari Non-PKP",
            "Tidak dipidana selama uang PPN tersebut tidak disetor dan dikembalikan ke pembeli",
        ],
        "Pasal 39A huruf b UU KUP mengkriminalkan setiap orang yang dengan sengaja menerbitkan faktur pajak tetapi belum dikukuhkan sebagai Pengusaha Kena Pajak (termasuk penyesuaian rumusan 'dan/atau' pada UU 1/2026).",
    ))

    # ------------------------------------------------------------------
    # SECTION 4 (25 soal): PBB-P5L (Klaster 3: PBB-P5L)
    # ------------------------------------------------------------------
    CH_PBB = "PBB-P5L"
    CL_PBB = "Klaster 3: PBB-P5L"
    s4: list[tuple] = []

    pbb_s_lt1m = round((712_000_000 - 12_000_000) * 0.20 * 0.005)  # 700jt * 0.001 = 700.000
    s4.append((
        CH_PBB, "B", "jebakan", CL_PBB,
        "PT Tambak Laut (Sektor Lainnya — perikanan tangkap/budidaya perairan menurut PMK 186/2019 s.t.d.d. PMK 234/2022) memiliki total NJOP Bumi dan Bangunan sebesar Rp712.000.000 dengan NJOPTKP Rp12.000.000. Berapakah PBB-P5L yang terutang?",
        f"{rp(pbb_s_lt1m)} (NJKP 20% karena NJOP Sektor Lainnya < Rp1 miliar → efektif 0,5% × 20% = 0,1%)",
        [
            f"{rp(round(700_000_000 * 0.002))} (memakai NJKP 40% secara seragam untuk seluruh sektor P5L)",
            f"{rp(round(712_000_000 * 0.001))} (NJKP 20% lupa dikurangi NJOPTKP Rp12.000.000)",
            f"{rp(round(700_000_000 * 0.005))} (tarif 0,5% langsung tanpa dikali NJKP 20%)",
        ],
        f"Jebakan super klasik PBB-P5L (PP 25/2002): Perkebunan, Perhutanan, dan Pertambangan SELALU memakai NJKP 40%. Namun SEKTOR LAINNYA dengan total NJOP < Rp1.000.000.000 memakai NJKP 20% (0,5% × 20% = 0,1%): 0,1% × (Rp712 jt - Rp12 jt) = {rp(pbb_s_lt1m)}.",
    ))
    pbb_s_gt1m = round((2_512_000_000 - 12_000_000) * 0.40 * 0.005)  # 2,5M * 0.002 = 5.000.000
    s4.append((
        CH_PBB, "B", "hitungan", CL_PBB,
        "PT Energi Kabel Bawah Laut (PBB-P5L Sektor Lainnya) menguasai jaringan pipa & kabel bawah laut dengan total NJOP Rp2.512.000.000 dan NJOPTKP Rp12.000.000. Berapa PBB-P5L yang terutang?",
        f"{rp(pbb_s_gt1m)} (NJKP 40% karena NJOP Sektor Lainnya >= Rp1 miliar → efektif 0,2%)",
        [
            f"{rp(round(2_500_000_000 * 0.001))} (NJKP 20% karena Sektor Lainnya selalu 20%)",
            f"{rp(round(2_512_000_000 * 0.002))} (lupa dikurangi NJOPTKP Rp12.000.000)",
            f"{rp(round(2_500_000_000 * 0.005))} (tarif 0,5% langsung tanpa NJKP 40%)",
        ],
        f"Karena PT Energi termasuk PBB Sektor Lainnya dan total NJOP-nya Rp2,512 M >= Rp1 miliar, maka NJKP yang berlaku adalah 40% (tarif efektif 0,5% × 40% = 0,2%): 0,2% × (Rp2.512 jt - Rp12 jt) = {rp(pbb_s_gt1m)}.",
    ))
    pbb_k_lt1m = round((812_000_000 - 12_000_000) * 0.40 * 0.005)  # 800jt * 0.002 = 1.600.000
    s4.append((
        CH_PBB, "B", "jebakan", CL_PBB,
        "PT Sawit Kecil menguasai kebun pada SEKTOR PERKEBUNAN dengan total NJOP Rp812.000.000 (kurang dari Rp1 miliar!) dan NJOPTKP Rp12.000.000. Berapakah PBB-P5L yang terutang?",
        f"{rp(pbb_k_lt1m)} (Sektor Perkebunan tetap memakai NJKP 40% meskipun NJOP-nya < Rp1 miliar!)",
        [
            f"{rp(round(800_000_000 * 0.001))} (NJKP 20% karena NJOP-nya kurang dari Rp1 miliar)",
            f"{rp(round(812_000_000 * 0.002))} (NJKP 40% tanpa mengurangi NJOPTKP)",
            "Rp0 karena objek perkebunan di bawah Rp1 miliar dibebaskan oleh PMK 186/2019",
        ],
        f"Jebakan membalik batas Rp1 miliar: ambang Rp1 miliar (NJKP 20% vs 40%) pada PP 25/2002 HANYA berlaku untuk PBB Sektor Lainnya! Sektor Perkebunan, Perhutanan, dan Pertambangan SELALU memakai NJKP 40% berapa pun NJOP-nya: 0,2% × Rp800 jt = {rp(pbb_k_lt1m)}.",
    ))
    s4.append((
        CH_PBB, "B", "konsep", CL_PBB,
        "Berdasarkan PMK 186/PMK.03/2019 jo. PMK 234/PMK.03/2022, manakah yang termasuk objek PBB-P5L yang pengadministrasiannya dikelola DJP Pusat (bukan PBB-P2 Pemda)?",
        "Perkebunan, Perhutanan, Pertambangan Migas, Pertambangan Panas Bumi, Pertambangan Minerba, dan Sektor Lainnya (perikanan/jaringan pipa/kabel di perairan NKRI di luar wilayah pemda)",
        [
            "Tanah dan bangunan mal/hotel di perkotaan yang bernilai NJOP di atas Rp10 miliar",
            "Seluruh lahan sawah irigasi milik petani perorangan di kabupaten",
            "Apartemen dan ruko mewah di kawasan perdagangan kota besar",
        ],
        "PBB-P2 (Perdesaan & Perkotaan) dikelola Pemda sesuai UU HKPD; sedangkan PBB-P5L dikelola Pemerintah Pusat (DJP) mencakup Perkebunan, Perhutanan, Pertambangan (Migas, Panas Bumi, Minerba), serta Sektor Lainnya di perairan/ZEE.",
    ))
    bumi_kebun = 100 * 10_000 * 25_000 + 40 * 10_000 * 10_000 + 20 * 10_000 * 30_000  # 25M + 4M + 6M = 35M
    tot_kebun = bumi_kebun + 5_012_000_000  # 40.012.000.000
    pbb_kebun = round((tot_kebun - 12_000_000) * 0.002)  # 40M * 0.002 = 80.000.000
    s4.append((
        CH_PBB, "B", "hitungan", CL_PBB,
        "Dalam IUP PT Perkebunan (PMK 186/2019) terdapat: (1) Areal produktif 100 ha (NJOP+BIT Rp25.000/m²); (2) Areal belum produktif 40 ha (Rp10.000/m²); (3) Areal emplasemen 20 ha (Rp30.000/m²); (4) Areal tidak produktif 15 ha (NJOP Rp0); serta Bangunan Rp5.012.000.000. Jika NJOPTKP Rp12.000.000, berapa PBB terutangnya?",
        f"{rp(pbb_kebun)} (Areal tidak produktif bernilai NJOP Rp0/tidak dikenakan, sisa NJOP total Rp40.012.000.000 - Rp12 jt × 0,2%)",
        [
            rp(round(tot_kebun * 0.002)),
            rp(round((25_000_000_000 + 5_012_000_000 - 12_000_000) * 0.002)),
            rp(round((tot_kebun - 12_000_000) * 0.005)),
        ],
        f"Bumi Kebun = (100 ha × 10.000 × 25 rb = Rp25 M) + (40 ha × 10.000 × 10 rb = Rp4 M) + (20 ha × 10.000 × 30 rb = Rp6 M) = Rp35 M (areal tidak produktif tidak menambah NJOP). Ditambah bangunan Rp5,012 M = Rp40,012 M; dikurangi NJOPTKP Rp12 jt = Rp40 M × 0,2% = {rp(pbb_kebun)}.",
    ))
    s4.append((
        CH_PBB, "B", "konsep", CL_PBB,
        "Dalam penilaian NJOP Sektor Perkebunan menurut PMK 186/2019, komponen khusus apa yang ditambahkan ke nilai tanah pada Areal Produktif yang sudah menghasilkan tanaman keras?",
        "Biaya Investasi Tanaman (BIT) berdasarkan standar biaya investasi tanaman per hektare yang ditetapkan DJP",
        [
            "Biaya penyusutan traktor dan kendaraan operasional perkebunan",
            "Nilai cadangan batubara yang berada di bawah perkebunan",
            "Estimasi keuntungan penjualan CPO 5 tahun ke depan",
        ],
        "Pasal 7–8 PMK 186/2019 menetapkan NJOP bumi areal produktif Perkebunan (tanaman tahunan/perkebunan) adalah hasil penjumlahan nilai bumi (berdasarkan perbandingan harga/nilai dasar) ditambah Biaya Investasi Tanaman (BIT).",
    ))
    s4.append((
        CH_PBB, "B", "jebakan", CL_PBB,
        "PT Sawit Jaya memiliki TIGA objek pajak PBB Perkebunan yang terpisah dalam satu wilayah KPP dengan NJOP masing-masing: Kebun A (Rp10 miliar), Kebun B (Rp25 miliar), dan Kebun C (Rp4 miliar). Bagaimana cara pemberian NJOPTKP sebesar Rp12.000.000?",
        "NJOPTKP Rp12.000.000 hanya diberikan SATU KALI untuk 1 objek pajak yang memiliki NJOP terbesar (Kebun B Rp25 miliar)",
        [
            "Setiap objek pajak (Kebun A, Kebun B, dan Kebun C) masing-masing mendapat pengurangan Rp12.000.000 (total Rp36 juta)",
            "Diberikan sebesar Rp12.000.000 kepada objek pajak terkecil (Kebun C)",
            "Dibagi proporsional Rp4.000.000 untuk masing-masing kebun",
        ],
        "Berdasarkan Pasal 3 ayat (3) UU PBB jo. PMK 186/2019, setiap Wajib Pajak hanya berhak memperoleh NJOPTKP satu kali dalam satu tahun pajak yang dikenakan atas objek pajak dengan nilai NJOP paling besar.",
    ))
    s4.append((
        CH_PBB, "B", "konsep", CL_PBB,
        "Bagaimana cara menentukan NJOP Tubuh Bumi pada sektor Pertambangan Mineral dan Batubara (Minerba) maupun Migas tahap OPERASI PRODUKSI dalam ketentuan PMK 186/2019?",
        "Diperoleh dari Hasil Bersih (net revenue/hasil produksi bruto dikurangi biaya produksi yang diperkenankan) dikalikan Angka Kapitalisasi (10,04 untuk Migas/Panas Bumi atau sesuai kapitalisasi Minerba)",
        [
            "Menggunakan Nilai Jual Objek Pajak tanah kosong per meter persegi di ibu kota provinsi",
            "Langsung mengalikan harga jual kotor di pelabuhan dengan tarif 2%",
            "Menggunakan harga perolehan historis mesin pengeboran tanpa memperhitungkan hasil tambang",
        ],
        "Pada tahap Operasi Produksi sektor Pertambangan (Migas, Panas Bumi, Minerba), NJOP Tubuh Bumi dihitung melalui pendekatan pendapatan: Hasil Bersih × Angka Kapitalisasi (sedangkan tahap Eksplorasi memakai luas izin × nilai bumi standar per m²).",
    ))
    s4.append((
        CH_PBB, "B", "kasus", CL_PBB,
        "PT Tambang Baru masih berada pada tahap EKSPLORASI IUP (belum ada hasil produksi komersial apa pun). Bagaimana penetapan NJOP Tubuh Bumi Eksplorasi untuk PBB-P5L menurut PMK 186/2019?",
        "Tetap terutang PBB-P5L atas Tubuh Bumi Eksplorasi berdasarkan luas wilayah izin dikalikan Nilai Bumi per m² yang ditetapkan dengan Keputusan Dirjen Pajak",
        [
            "Rp0 (dibebaskan dari PBB-P5L selama masih tahap eksplorasi dan belum berproduksi)",
            "Menggunakan Angka Kapitalisasi 10,04 atas perkiraan cadangan di dalam perut bumi",
            "Dihitung sebesar 0,5% dari total modal investasi eksplorasi perusahaan",
        ],
        "PMK 186/2019 membagi Tubuh Bumi Pertambangan menjadi Tubuh Bumi Eksplorasi (luas izin × nilai bumi/m² sesuai Kepdirjen Pajak) dan Tubuh Bumi Operasi Produksi (Hasil Bersih × Angka Kapitalisasi).",
    ))
    s4.append((
        CH_PBB, "B", "kasus", CL_PBB,
        "Siapakah pihak yang menjadi Subjek Pajak / Wajib Pajak PBB-P5L apabila tanah perkebunan negara (HGU/izin kawasan hutan) disewakan atau dimanfaatkan secara sah oleh perusahaan swasta pengelola perkebunan berdasarkan perjanjian?",
        "Pihak yang memperoleh manfaat atas bumi dan/atau memiliki/menguasai/memanfaatkan objek pajak tersebut (perusahaan pemegang izin/pengelola), atau bila tidak jelas dapat ditetapkan DJP berdasarkan penguasaan/pemanfaatan nyata",
        [
            "Selalu pemilik sertifikat asal saja dan pemegang izin eksploitasi hutan tidak pernah terutang",
            "Kantor Badan Pertanahan Nasional wajib membayar sendiri PBB kawasan HGU",
            "Tidak dikenakan PBB apabila belum berstatus Sertifikat Hak Milik",
        ],
        "Pasal 4 UU PBB menetapkan Subjek Pajak adalah orang/badan yang secara nyata mempunyai hak, memperoleh manfaat atas bumi, dan/atau memiliki, menguasai, dan/atau memperoleh manfaat atas bangunan (termasuk pemegang IUP/HGU/IUPHHK).",
    ))
    s4.append((
        CH_PBB, "B", "konsep", CL_PBB,
        "Kapan saat terutangnya PBB-P5L dalam satu tahun takwim menurut ketentuan Pasal 8 UU PBB?",
        "1 Januari setiap tahun pajak (ditentukan menurut keadaan objek pajak pada tanggal 1 Januari)",
        [
            "31 Desember pada akhir tahun buku perusahaan",
            "1 Juli pada pertengahan tahun takwim",
            "Pada tanggal SPPT PBB diterima oleh Wajib Pajak",
        ],
        "Pasal 8 UU PBB menetapkan bahwa saat yang menentukan pajak terutang PBB adalah keadaan objek pajak pada tanggal 1 Januari tahun pajak bersangkutan.",
    ))
    s4.append((
        CH_PBB, "B", "jebakan", CL_PBB,
        "Kapan batas waktu pelaporan SPOP (Surat Pemberitahuan Objek Pajak) PBB-P5L setiap tahun setelah formulir SPOP diterima/tersedia di portal elektronik DJP, dan berapa batas waktu pembayaran SPPT PBB vs SKP PBB?",
        "SPOP wajib disampaikan paling lambat 30 hari sejak tanggal diterimanya SPOP; pelunasan SPPT PBB paling lambat 6 bulan sejak tanggal diterimanya SPPT, sedangkan SKP PBB paling lambat 1 bulan sejak diterima",
        [
            "SPOP disampaikan 60 hari; pelunasan SPPT maupun SKP PBB seragam 1 bulan",
            "SPOP disampaikan 14 hari; pelunasan SPPT 3 bulan; SKP PBB 6 bulan",
            "SPOP disampaikan bersamaan SPT Tahunan 30 April; pelunasan SPPT PBB 1 tahun",
        ],
        "Jangka waktu kunci UU PBB: SPOP kembali paling lama 30 hari; SPPT dilunasi maksimal 6 bulan sejak diterima; SKP PBB (terbit jika SPOP tidak masuk/data lebih besar + kenaikan 25%) dilunasi maksimal 1 bulan sejak diterima.",
    ))
    s4.append((
        CH_PBB, "B", "hitungan", CL_PBB,
        "PT Tambang menerima SPPT PBB-P5L Tahun 2026 sebesar Rp100.000.000 yang jatuh tempo pada 31 Agustus 2026. Ternyata PT Tambang baru melunasi pokok PBB tersebut pada tanggal 10 November 2026 (terlambat 2 bulan 10 hari). Berapakah sanksi denda administrasi PBB yang ditagih melalui STP PBB (UU PBB)?",
        f"{rp(round(100_000_000 * 0.02 * 3))} (denda 2% per bulan bagian bulan dihitung penuh 3 bulan, maks. 24 bulan)",
        [
            rp(round(100_000_000 * 0.02 * 2)),
            rp(round(100_000_000 * 0.01 * 3)),
            rp(round(100_000_000 * 0.25)),
        ],
        f"Berbeda dengan sanksi bunga KMK di UU KUP, UU PBB masih mengatur sanksi denda keterlambatan pelunasan SPPT/SKP sebesar 2% per bulan (bagian dari bulan dihitung penuh 1 bulan, maksimal 24 bulan = 48%): 3 bulan × 2% × Rp100 jt = {rp(round(100_000_000 * 0.02 * 3))}.",
    ))
    s4.append((
        CH_PBB, "B", "jebakan", CL_PBB,
        "KPP menerbitkan Surat Ketetapan Pajak (SKP) PBB karena ditemukan hasil pemeriksaan data NJOP sebenarnya Rp1.000.000.000 lebih tinggi daripada yang dilaporkan di SPOP (selisih PBB pokok Rp50.000.000). Berapa sanksi kenaikan administratif yang tercantum dalam SKP PBB menurut Pasal 10 ayat (3)/(4) UU PBB?",
        f"Kenaikan 25% dari selisih pajak terutang ({rp(round(50_000_000 * 0.25))}), sehingga total SKP PBB menjadi Rp62.500.000",
        [
            "Kenaikan 75% sama seperti SKPKB PPh Potput/PPN di UU KUP",
            "Kenaikan 100% dari selisih pajak terutang",
            "Bunga KMK bulanan maksimal 24 bulan tanpa kenaikan persentase tetap",
        ],
        "Pasal 10 ayat (3) & (4) UU PBB menetapkan bahwa apabila wajib pajak tidak menyampaikan SPOP setelah ditegur atau data pemeriksaan lebih besar dari SPOP, diterbitkan SKP PBB dengan sanksi denda administrasi sebesar 25% dari pokok/selisih pajak terutang.",
    ))
    s4.append((
        CH_PBB, "B", "kasus", CL_PBB,
        "PT Tambang mengajukan keberatan atas SPPT PBB-P5L yang nilainya dirasa terlalu tinggi. Berapa batas waktu pengajuan keberatan SPPT/SKP PBB dan apakah pengajuan keberatan menunda kewajiban membayar PBB?",
        "Keberatan PBB diajukan dalam jangka waktu 3 bulan sejak tanggal diterimanya SPPT/SKP (diputus DJP maksimal 12 bulan), dan pengajuan keberatan TIDAK menunda kewajiban membayar PBB yang terutang",
        [
            "Keberatan diajukan 1 bulan sejak SPPT diterima dan otomatis menunda pembayaran hingga putusan keluar",
            "Keberatan PBB hanya bisa diajukan setelah wajib pajak melunasi 100% terlebih dahulu",
            "Keberatan diajukan dalam 14 hari ke Bupati/Gubernur setempat",
        ],
        "Pasal 15–16 UU PBB: keberatan PBB diajukan dalam 3 bulan sejak SPPT/SKP diterima, DJP memutus paling lama 12 bulan (bila lewat dianggap dikabulkan), dan pengajuan keberatan TIDAK menunda kewajiban membayar PBB.",
    ))
    s4.append((
        CH_PBB, "B", "jebakan", CL_PBB,
        "Pada Tahun 2026 PT Sawit mengalami kerugian komersial dan kesulitan likuiditas akibat anjloknya harga panen sehingga mengajukan PENGURANGAN PBB-P5L berdasarkan PMK 129/2023. Benarkah PT Sawit wajib melunasi seluruh tunggakan PBB tahun-tahun sebelumnya dulu sebelum dapat mengajukan pengurangan, dan berapa persentase maksimalnya?",
        "Salah: PMK 129/2023 MENGHAPUS syarat 'tidak memiliki tunggakan PBB', dengan pengurangan maksimal 75% (kondisi tertentu/rugi & kesulitan likuiditas) atau maksimal 100% (bencana alam/sebab luar biasa)",
        [
            "Benar: wajib bebas tunggakan 5 tahun sebelumnya dengan maksimal pengurangan 50%",
            "Maksimal pengurangan hanya 25% untuk kerugian operasional perusahaan perkebunan",
            "DJP berwenang menghapuskan 100% PBB bagi setiap perusahaan yang mengalami rugi komersial 1 tahun",
        ],
        "PMK 129/2023 mempermudah pengurangan PBB-P5L dengan menghapus syarat bebas tunggakan PBB tahun-tahun sebelumnya; besaran pengurangan maksimal 75% untuk kondisi tertentu (rugi & likuiditas/hal lain) dan maksimal 100% akibat bencana alam atau sebab lain luar biasa.",
    ))
    s4.append((
        CH_PBB, "B", "konsep", CL_PBB,
        "Berdasarkan PMK 129/2023, paling lama berapa lama DJP harus menerbitkan keputusan atas permohonan Pengurangan PBB-P5L yang diajukan secara lengkap oleh Wajib Pajak?",
        "Paling lama 4 bulan sejak tanggal diterimanya surat permohonan pengurangan PBB (apabila lewat dianggap dikabulkan)",
        [
            "Paling lama 12 bulan sama seperti permohonan keberatan PBB",
            "Paling lama 6 bulan sejak surat permohonan diterima",
            "Paling lama 1 bulan sejak SPPT diterbitkan",
        ],
        "Berdasarkan PMK 129/2023 tentang Pengurangan PBB, DJP wajib menerbitkan keputusan dalam jangka waktu paling lama 4 bulan (lebih cepat dari batas 6 bulan aturan lama PMK 82/2017).",
    ))
    s4.append((
        CH_PBB, "B", "konsep", CL_PBB,
        "Apa perubahan strategis yang dibawa PMK 71/2026 (Pasal 27A s.d. berlaku 1 Oktober 2028) dalam tata cara penghapusan/pengurangan sanksi administrasi pada periode transisi regulasi?",
        "Memberikan kewenangan penghapusan atau pengurangan sanksi administrasi atas ketetapan/STP tanpa harus membuktikan adanya kekhilafan atau bukan kesalahan Wajib Pajak (berlaku s.d. 1 Oktober 2028)",
        [
            "Menghapus kewajiban pelaporan SPOP PBB untuk seluruh sektor migas dan perkebunan",
            "Menurunkan tarif tunggal PBB dari 0,5% menjadi 0,2% tanpa pengali NJKP",
            "Membebaskan wajib pajak badan dari pengenaan sanksi bunga keterlambatan SPT PPh Badan hingga 2028",
        ],
        "PMK 71/2026 menambahkan fasilitas Pasal 27A hingga 1 Oktober 2028 yang memungkinkan pengurangan/penghapusan sanksi administrasi tanpa syarat pembuktian kekhilafan atau bukan karena kesalahan Wajib Pajak.",
    ))
    s4.append((
        CH_PBB, "B", "kasus", CL_PBB,
        "Dalam SPT Tahunan PPh Badan PT Perkebunan Maju, PBB-P5L atas lahan perkebunan aktif (yang berhubungan langsung dengan kegiatan usaha 3M) yang telah dibayar tahun 2026 dicatat sebagai Biaya Pajak dalam Laporan Laba Rugi. Bagaimana perlakuannya secara fiskal?",
        "Boleh dikurangkan sebagai biaya (deductible expense) sesuai Pasal 6 ayat (1) huruf a angka 6 UU PPh — bukan termasuk pajak penghasilan",
        [
            "Dikoreksi fiskal positif 100% karena seluruh jenis pajak dilarang dikurangkan oleh Pasal 9",
            "Menjadi kredit pajak pengurang PPh Badan Terutang pada akhir tahun (seperti PPh 25)",
            "Hanya boleh dibiayakan 50% sedangkan 50% lainnya dikoreksi fiskal positif",
        ],
        "Pasal 6 ayat (1) huruf a angka 6 UU PPh secara eksplisit mengizinkan pembebanan 'pajak kecuali Pajak Penghasilan', sehingga PBB-P5L maupun Pajak Daerah yang terkait kegiatan 3M merupakan deductible expense.",
    ))
    s4.append((
        CH_PBB, "B", "kasus", CL_PBB,
        "PT Hutan Lestari menguasai konsesi Perhutanan Alam dan Hutan Tanaman Industri. Areal apa saja di sektor Perhutanan yang menjadi objek bumi PBB-P5L menurut PMK 186/2019?",
        "Areal produktif (blok tebangan / blok tanaman), areal belum produktif, areal pengaman, dan areal emplasemen (sedangkan areal tidak produktif/lindung mutlak yang tidak menghasilkan bernilai NJOP Rp0 atau dikecualikan sesuai klasifikasi)",
        [
            "Hanya lahan kantor tempat berdirinya gedung perusahaan di pusat kota",
            "Seluruh kayu hasil tebangan yang masih berada di pelabuhan ekspor",
            "Hanya hutan konservasi milik masyarakat adat tanpa izin pengusahaan",
        ],
        "Klasifikasi areal Perhutanan (PMK 186/2019) membagi bumi menjadi areal produktif (hutan alam blok tebangan vs hutan tanaman), belum produktif, tidak produktif, pengaman, dan emplasemen.",
    ))
    s4.append((
        CH_PBB, "B", "kasus", CL_PBB,
        "Sebuah kapal fasilitas penyimpanan & pengolahan terapung (FSO/FPSO) di perairan lepas pantai ZEE Indonesia milik PT Samudra beroperasi di sektor PBB-P5L. Masuk kategori sektor mana fasilitas tersebut dalam PMK 234/2022?",
        "PBB Sektor Lainnya (objek bumi dan/atau bangunan di wilayah perairan NKRI / ZEE di luar wilayah kabupaten/kota pemda)",
        [
            "Objek PBB-P2 Kabupaten terdekat tanpa perlu lapor ke DJP Pusat",
            "Objek PBB Sektor Perkebunan Perairan dengan NJKP khusus 10%",
            "Dikecualikan seluruhnya dari PBB karena berada di atas laut lepas",
        ],
        "PMK 186/2019 jo. PMK 234/2022 memasukkan perairan untuk perikanan tangkap/pembudidayaan ikan, jaringan pipa/kabel bawah laut, ruas jalan tol perairan, serta fasilitas penyimpanan dan pengolahan terapung (FSO/FPSO) di perairan sebagai objek PBB Sektor Lainnya.",
    ))
    s4.append((
        CH_PBB, "B", "kasus", CL_PBB,
        "Bila suatu bangunan gudang di kawasan perkebunan berdiri di atas tanah HGU, bagaimana penilaian NJOP bangunan tersebut menurut PMK 186/2019?",
        "Ditetapkan berdasarkan Biaya Pembangunan Baru dikurangi dengan penyusutan fisik/ekonomis sesuai Daftar Biaya Komponen Bangunan (DBKB) dan kelas bangunan yang ditetapkan DJP",
        [
            "Dihitung dari nilai buku fiskal akuntansi perusahaan menurut tarif Pasal 11 UU PPh",
            "Dihitung sebesar 20% dari total NJOP bumi di bawahnya",
            "Selalu dinilai Rp0 apabila usia bangunan lebih dari 10 tahun",
        ],
        "NJOP Bangunan PBB-P5L dinilai oleh penilai pajak DJP menggunakan pendekatan biaya (Biaya Pembuatan Baru berdasarkan komponen material & fasilitas dikurangi penyusutan bangunan per kelas).",
    ))
    s4.append((
        CH_PBB, "B", "hitungan", CL_PBB,
        "PT Perikanan (Sektor Lainnya PBB-P5L) melaporkan 2 jenis fasilitas perairan dengan total NJOP gabungan sebesar Rp900.000.000 sebelum dikurangi NJOPTKP Rp12.000.000. Jika tahun depan akibat perluasan jaringan NJOP-nya naik menjadi Rp1.212.000.000 (NJOPTKP tetap Rp12.000.000), berapa kenaikan PBB terutangnya?",
        "Naik dari Rp888.000 (NJKP 20% → 0,1%) menjadi Rp2.400.000 (NJKP 40% → 0,2%), naik sebesar Rp1.512.000",
        [
            "Naik dari Rp1.776.000 menjadi Rp2.400.000, naik sebesar Rp624.000",
            "Naik dari Rp888.000 menjadi Rp1.200.000 karena Sektor Lainnya selalu memakai NJKP 20%",
            "Tetap memakai NJKP 40% di kedua tahun sehingga naik dari Rp1.776.000 menjadi Rp2.400.000",
        ],
        "Tahun 1 (NJOP Rp900 jt < Rp1 M): Sektor Lainnya kena NJKP 20% = 0,1% × (900 jt - 12 jt) = Rp888.000. Tahun 2 (NJOP Rp1,212 M >= Rp1 M): melonjak ke NJKP 40% = 0,2% × (1.212 jt - 12 jt) = Rp2.400.000 → kenaikan Rp1.512.000.",
    ))
    s4.append((
        CH_PBB, "B", "konsep", CL_PBB,
        "Manakah daftar objek berikut ini yang dikecualikan dari pengenaan PBB menurut Pasal 3 ayat (1) UU PBB (sepanjang tidak memperoleh keuntungan)?",
        "Tanah/bangunan untuk kepentingan umum di bidang ibadah, sosial, kesehatan, pendidikan, dan kebudayaan nasional; kuburan/peninggalan purbakala; hutan lindung/suaka alam/taman nasional; tanah perwakilan diplomatik (asas timbal balik); serta organisasi internasional yang ditetapkan Menkeu",
        [
            "Seluruh kebun milik BUMN Perkebunan yang belum menghasilkan keuntungan komersial",
            "Fasilitas mess karyawan eksekutif di kawasan pertambangan batu bara swasta",
            "Areal penangkapan ikan komersial yang dikelola perusahaan swasta ber-NPWP",
        ],
        "Pasal 3 ayat (1) UU PBB mengecualikan objek kepentingan umum sosial/ibadah/pendidikan/kesehatan nirlaba, hutan lindung/taman nasional/suaka alam, tanah perwakilan diplomatik (timbal balik), dan organisasi internasional yang ditetapkan Menteri Keuangan.",
    ))
    s4.append((
        CH_PBB, "B", "kasus", CL_PBB,
        "Jika Wajib Pajak PT Perkebunan menerima SKP PBB (bukan SPPT biasa) namun ia merasa penentuan NJOP dalam SKP keliru dan mengajukan banding ke Pengadilan Pajak setelah keberatannya ditolak. Bagaimana status denda tambahan sanksi keberatan/bandingnya?",
        "Ketentuan sanksi denda keberatan 30% atau banding 60% berlaku sesuai ketentuan UU KUP/UU PBB/UU HPP atas pajak yang tidak/kurang dibayar berdasarkan SK Keberatan atau Putusan Banding, dan SKP PBB sebelumnya memuat kenaikan 25%",
        [
            "Banding atas PBB tidak dapat diajukan ke Pengadilan Pajak karena hanya diselesaikan di Pemda",
            "Wajib pajak wajib membayar 100% plus bunga 48% di muka sebelum berkas banding diterima",
            "SPPT PBB juga memuat sanksi kenaikan 25% pada saat pertama kali diterbitkan setiap tahun",
        ],
        "Sengketa keberatan atas SPPT atau SKP PBB-P5L yang dikelola DJP diselesaikan lewat keberatan DJP (3 bln / putus 12 bln) dan tingkat bandingnya tetap bermuara ke Pengadilan Pajak (UU Pengadilan Pajak).",
    ))

    # ------------------------------------------------------------------
    # SECTION 5 (25 soal): PPh Badan & Koreksi Fiskal (NO Deferred Tax!)
    # ------------------------------------------------------------------
    CH_B = "PPh Badan & Akuntansi Pajak"
    s5: list[tuple] = []

    s5.append((
        CH_B, "B", "jebakan", "",
        "Pada Tahun Pajak 2026 PT Sukses mencatat beban kendaraan dinas operasional (sedan/minibus yang dibawa pulang direksi non-pemegang saham) Rp120.000.000 dan biaya pulsa/komunikasi ponsel dinas lapangan manajer Rp30.000.000 di Laporan Laba Rugi. Merujuk PER-8/PJ/2025 (yang mencabut KEP-220/PJ/2002) dan PMK 66/2023, berapa beban yang BOLEH dibiayakan di SPT PPh Badan?",
        "Seluruh Rp150.000.000 (100% deductible!) sepanjang berhubungan dengan 3M (ketentuan pembatasan 50% KEP-220 telah resmi dicabut oleh PER-8/PJ/2025)",
        [
            "Hanya 50% atau Rp75.000.000 karena masih berlaku pembatasan 50% KEP-220/PJ/2002",
            "Rp0 karena seluruh fasilitas kendaraan dan ponsel selalu dikoreksi positif 100%",
            "Mobil dinas deductible 50% (Rp60 jt), sedangkan ponsel deductible 100% (Rp30 jt)",
        ],
        "Poin wajib hafal regulasi Oktober 2026: PER-8/PJ/2025 secara resmi MENCABUT KEP-220/PJ/2002 sehingga pembatasan pembebanan 50% atas biaya ponsel & kendaraan dinas dihapus; kini mengikuti prinsip umum 3M & PMK 66/2023 (100% deductible bila memenuhi 3M).",
    ))
    s5.append((
        CH_B, "B", "jebakan", "",
        "PT Dagang membukukan laba komersial sebelum pajak sebesar Rp2.000.000.000. Di dalamnya terdapat: (1) Beban Cadangan Kerugian Piutang Tak Tertagih Rp150.000.000 (bukan bank/asuransi dan piutang belum dihapus secara nyata); (2) Biaya sanksi bunga STP pajak Rp40.000.000; dan (3) Penghasilan jasa giro bank neto (setelah PPh Final 20%) Rp80.000.000. Berapakah Penghasilan Kena Pajak (PKP) fiskalnya?",
        rp(2_000_000_000 + 150_000_000 + 40_000_000 - 80_000_000),
        [
            rp(2_000_000_000 + 150_000_000 + 40_000_000 - 100_000_000),
            rp(2_000_000_000 + 40_000_000 - 80_000_000),
            rp(2_000_000_000 - 150_000_000 - 40_000_000 + 80_000_000),
        ],
        "Koreksi Positif: Cadangan piutang non-bank Rp150 jt + Sanksi STP Rp40 jt = +Rp190 jt. Koreksi Negatif: Jasa giro (sudah PPh Final 20%) Rp80 jt (hanya sebesar yang tercatat di laba komersial!). Jadi PKP = 2.000 + 190 - 80 = Rp2.110.000.000.",
    ))
    s5.append((
        CH_B, "B", "jebakan", "",
        "PT Nusa (non-bank) mencatat piutang ragu-ragu Rp500.000.000 dan telah melakukan syarat penghapusan nyata piutang tak tertagih menurut Pasal 6 ayat (1) huruf h UU PPh: (1) dibebankan sebagai biaya komersial, (2) daftar piutang diserahkan ke DJP, DAN telah menyerahkan perkara penagihan ke Pengadilan Negeri/PUPN — KECUALI satu bagian senilai Rp40.000.000 dari debitur kecil yang dipublikasikan di penerbitan khusus. Bolehkah keduanya dibiayakan secara fiskal?",
        "Boleh sepanjang telah dibebankan di laba rugi komersial, diserahkan daftar ke DJP, dan salah satu syarat terpenuhi (perkara ke PN/PUPN, perjanjian tertulis penghapusan notaris, dipublikasikan, atau pernyataan debitur dihapuskan; khusus debitur kecil <= jumlah tertentu ada pengecualian publikasi)",
        [
            "Tidak boleh sama sekali karena hanya bank dan leasing yang boleh membebankan piutang tak tertagih nyata",
            "Boleh menggunakan metode estimasi cadangan (% dari saldo piutang) asal diungkapkan di catatan laporan keuangan",
            "Syarat penyerahan daftar piutang ke DJP cukup diganti surat pernyataan direksi saat pemeriksaan",
        ],
        "Pasal 9(1)c melarang pembentukan DANA CADANGAN bagi perusahaan non-bank/asuransi, namun Pasal 6(1)h MEMBOLEHKAN pembebanan piutang yang NYATA-NYATA tidak dapat ditagih apabila 3 syarat kumulatifnya terpenuhi (dibebankan di L/R, daftar diserahkan ke DJP, dan upaya penagihan/publikasi/perjanjian tertulis dilakukan).",
    ))
    s5.append((
        CH_B, "B", "jebakan", "",
        "Pada 2026 PT Karya mencatat di Laporan Laba Rugi: (1) Biaya jamuan tamu (entertainment) dengan daftar nominatif lengkap Rp45.000.000; (2) Biaya entertainment tanpa daftar nominatif Rp35.000.000; (3) Sumbangan bencana nasional lewat BNPB sesuai PP 93/2010 Rp100.000.000 (PKP tahun lalu positif); dan (4) Sumbangan perayaan HUT RW sekitar pabrik tanpa hubungan 3M Rp20.000.000. Berapa total KOREKSI FISKAL POSITIF?",
        "Rp55.000.000 (Entertainment tanpa daftar nominatif Rp35.000.000 + Sumbangan HUT RW Rp20.000.000)",
        [
            "Rp155.000.000 (termasuk sumbangan bencana nasional BNPB Rp100.000.000)",
            "Rp100.000.000 (seluruh biaya entertainment Rp80 jt ditambah sumbangan HUT RW Rp20 jt)",
            "Rp35.000.000 (hanya entertainment tanpa daftar nominatif)",
        ],
        "Berdasarkan SE-27/PJ.22/1986 & PP 93/2010: entertainment dengan daftar nominatif lengkap deductible (Rp45 jt); tanpa daftar nominatif koreksi positif (Rp35 jt); sumbangan bencana nasional via BNPB/lembaga resmi deductible maks 5% PKP tahun sebelumnya; sumbangan HUT RW koreksi positif (Rp20 jt). Total = Rp55 jt.",
    ))
    s5.append((
        CH_B, "B", "kasus", "",
        "PT Investa (Wajib Pajak Badan Dalam Negeri) memiliki kepemilikan saham HANYA sebesar 5% (kurang dari 25%) pada PT Sumber (Badan DN) dan menerima dividen sebesar Rp300.000.000 pada Tahun Pajak 2026. Bagaimana perlakuan PPh Badan atas dividen tersebut sesuai UU HPP / UU Cipta Kerja?",
        "Dikecualikan dari objek PPh (bukan objek pajak) TANPA syarat minimal persentase kepemilikan dan tanpa syarat diinvestasikan kembali, sehingga dikoreksi fiskal NEGATIF Rp300.000.000 di SPT 1771",
        [
            "Tetap menjadi objek PPh Badan 22% (tidak dikoreksi) karena kepemilikan saham di bawah 25%",
            "Dipotong PPh Pasal 23 sebesar 15% saat pembagian dividen oleh PT Sumber",
            "Dikecualikan dari objek PPh hanya apabila PT Investa menginvestasikannya kembali selama minimal 3 tahun",
        ],
        "Salah satu jebakan populer UU PPh sebelum vs sesudah UU Cipta Kerja/HPP: sejak UU Cipta Kerja (Pasal 4 ayat (3) huruf f angka 1), dividen dalam negeri yang diterima WP Badan DN dikecualikan dari objek PPh TANPA syarat kepemilikan 25% dan TANPA syarat reinvestasi (syarat reinvestasi 3 tahun hanya untuk dividen LN dan dividen DN ke WP Orang Pribadi!).",
    ))
    s5.append((
        CH_B, "B", "jebakan", "",
        "Pada 10 Juli 2026 PT Pabrik membeli mesin produksi (Kelompok 2, masa manfaat 8 tahun) seharga Rp800.000.000, lalu baru selesai dirakit/mulai digunakan berproduksi pada 20 Oktober 2026 (izin menteri/khusus tidak ada). Memakai metode Garis Lurus fiskal, berapakah penyusutan fiskal Tahun 2026 menurut Pasal 11 UU PPh?",
        f"{rp(round(800_000_000 * 0.125 * 6 / 12))} (penyusutan dimulai pada bulan dilakukannya pengeluaran Juli 2026 = 6 bulan, tarif Kel. 2 GL 12,5%)",
        [
            f"{rp(round(800_000_000 * 0.125 * 3 / 12))} (mulai disusutkan Oktober saat dipakai = 3 bulan)",
            f"{rp(round(800_000_000 * 0.125))} (disusutkan penuh 1 tahun kalender tanpa proporsional bulan)",
            f"{rp(round(800_000_000 * 0.25 * 6 / 12))} (memakai tarif garis lurus 25% Kelompok 2)",
        ],
        "Pasal 11 ayat (3) UU PPh menetapkan penyusutan dimulai pada bulan dilakukannya pengeluaran (Juli = 6 bln: Jul–Des), KECUALI untuk harta yang masih dalam proses pengerjaan (konstruksi sendiri) dimulai pada bulan selesainya pengerjaan. Tarif Kelompok 2 Garis Lurus = 12,5%/thn × 6/12 = Rp50.000.000.",
    ))
    s5.append((
        CH_B, "B", "jebakan", "",
        "PT Properti memiliki Gedung Pabrik Permanen yang menurut pembukuan komersial disusutkan dengan masa manfaat 25 tahun (lebih dari 20 tahun!) dengan biaya Rp2.500.000.000 sejak Januari 2026. Berdasarkan PMK 72/2023 tentang Penyusutan Fiskal, pilihan mana yang dimiliki PT Properti untuk penyusutan bangunan permanen tersebut?",
        "Dapat memilih menyusutkan sesuai masa manfaat fiskal Kelompok Bangunan Permanen 20 tahun ATAU memilih mengikuti masa manfaat sebenarnya menurut pembukuan (25 tahun) sepanjang disampaikan pemberitahuan ke DJP",
        [
            "Wajib disusutkan 20 tahun dengan metode Saldo Menurun 10%",
            "Wajib disusutkan 10 tahun karena bangunan pabrik masuk kategori tidak permanen",
            "Tidak boleh disusutkan secara fiskal jika masa manfaat komersial melebihi 20 tahun",
        ],
        "Inovasi utama PMK 72/2023: bangunan permanen yang mempunyai masa manfaat > 20 tahun (serta harta tak berwujud masa manfaat > 20 tahun) dapat disusutkan/diamortisasi sesuai masa manfaat 20 tahun atau sesuai pembukuan WP (dengan syarat pemberitahuan ke DJP; bangunan tetap hanya boleh metode Garis Lurus!).",
    ))
    s5.append((
        CH_B, "B", "kasus", "",
        "Pada 2026 PT Armada melakukan perbaikan besar (overhaul) mesin kapal senilai Rp600.000.000 yang MENAMBAH masa manfaat mesin tersebut. Berdasarkan PMK 72/2023, bagaimana perlakuannya untuk tujuan penyusutan fiskal?",
        "Dikapitalisasi menambah nilai sisa buku fiskal mesin dan disusutkan sesuai sisa masa manfaat (atau tambahan masa manfaat baru maksimal sesuai kelompok aset tersebut; dimulai pada bulan pengeluaran/selesai pengerjaan)",
        [
            "Selalu boleh dibebankan sekaligus sebagai biaya pemeliharaan rutin pada tahun 2026",
            "Dikoreksi fiskal positif 100% dan tidak boleh disusutkan kembali",
            "Membentuk aset Kelompok 1 (4 tahun) terpisah apa pun jenis aset induknya",
        ],
        "PMK 72/2023 mengatur secara rinci bahwa biaya perbaikan aset yang menambah masa manfaat dikapitalisasi ke nilai sisa buku fiskal aset tsb dan disusutkan sesuai kelompok/masa manfaat baru (dimulai pada bulan pengeluaran atau bulan selesainya perbaikan).",
    ))
    s5.append((
        CH_B, "B", "kasus", "",
        "Jika dalam suatu pemeriksaan atau pembukuan diketahui PT Niaga pada 2026 menilai persediaan akhir menggunakan metode LIFO (Last In First Out) Rp400.000.000 sementara dengan metode FIFO nilainya adalah Rp480.000.000, apa konsekuensinya pada koreksi fiskal SPT 1771?",
        "LIFO dilarang Pasal 10 ayat (6) UU PPh; pergantian ke FIFO menaikkan persediaan akhir Rp80.000.000 sehingga HPP turun dan timbul KOREKSI FISKAL POSITIF Rp80.000.000",
        [
            "Metode LIFO diperbolehkan secara fiskal selama diterapkan secara taat asas sejak berdiri",
            "Pergantian LIFO ke FIFO menimbulkan koreksi fiskal NEGATIF Rp80.000.000 karena HPP meningkat",
            "Hanya metode Lower of Cost or Market (LOCM) yang diakui dalam Pasal 10 ayat (6) UU PPh",
        ],
        "Pasal 10 ayat (6) UU PPh hanya mengakui metode FIFO dan Rata-rata (Average); LIFO dan LOCM dilarang. Bila persediaan akhir naik Rp80 jt (400 jt → 480 jt), maka HPP turun Rp80 jt sehingga Laba Fiskal naik (koreksi positif +Rp80.000.000).",
    ))
    s5.append((
        CH_B, "B", "hitungan", "",
        "PT Rugi mengalami kerugian fiskal pada Tahun 2020 sebesar Rp1.000.000.000. Riwayat laba/(rugi) fiskal berikutnya adalah: 2021 laba Rp150 jt; 2022 rugi Rp100 jt; 2023 laba Rp200 jt; 2024 laba Rp250 jt; 2025 laba Rp100 jt; dan 2026 laba Rp500 jt. Berapakah PKP Tahun 2026?",
        f"{rp(500_000_000 - 100_000_000)} (sisa rugi 2020 Rp300 jt HANGUS di akhir 2025; hanya rugi 2022 Rp100 jt yang masih bisa dikompensasikan di 2026)",
        [
            "Rp100.000.000 (mengompensasikan seluruh sisa rugi 2020 Rp300 jt dan rugi 2022 Rp100 jt)",
            "Rp500.000.000 (seluruh rugi sebelumnya hangus karena melewati tahun ke-5)",
            "Rp200.000.000 (hanya sisa rugi 2020 yang masih bisa dipakai pada tahun keenam 2026)",
        ],
        "Kompensasi kerugian fiskal maksimal 5 tahun berturut-turut dimulai tahun pajak berikutnya (Pasal 6(2) UU PPh): Rugi 2020 (Rp1.000 jt) hanya berlaku untuk 2021–2025 (terpakai 150 + 200 + 250 + 100 = Rp700 jt; sisa Rp300 jt HANGUS akhir 2025!). Rugi 2022 (Rp100 jt) berlaku 2023–2027, baru bisa dipakai setelah rugi 2020 habis/kadaluarsa → 2026 PKP = Rp500 jt - Rp100 jt = Rp400.000.000.",
    ))
    pph_31e = round(4_800 / 24_000 * 3_000_000_000 * 0.11 + (3_000_000_000 - 600_000_000) * 0.22)  # 600jt*11% + 2.4M*22% = 66jt + 528jt = 594.000.000
    s5.append((
        CH_B, "B", "hitungan", "",
        "PT Sentosa (non-Tbk) Tahun 2026 memperoleh omzet/peredaran bruto usaha Rp24.000.000.000 dan mengalami rugi atau penghasilan kena pajak sebesar Rp3.000.000.000 (di luar penghasilan final/bukan objek). Berapakah PPh Badan Terutang PT Sentosa dengan fasilitas Pasal 31E UU PPh?",
        rp(pph_31e),
        [rp(round(3_000_000_000 * 0.22)), rp(round(3_000_000_000 * 0.11)), rp(round(600_000_000 * 0.22 + 2_400_000_000 * 0.11))],
        f"Karena omzet Rp24 M berada pada rentang > Rp4,8 M s.d. Rp50 M, bagian PKP mendapat fasilitas 50% × 22% (11%) adalah (4,8 M / 24 M) × Rp3.000 jt = Rp600.000.000 → PPh = Rp66 jt. Sisa PKP Rp2.400 jt kena tarif normal 22% = Rp528 jt. Total = {rp(pph_31e)}.",
    ))
    s5.append((
        CH_B, "B", "jebakan", "",
        "PT Makmur memiliki peredaran bruto komersial Rp52.000.000.000 yang terdiri dari: (1) Penjualan barang dagangan Rp46.000.000.000; dan (2) Pendapatan jasa konstruksi (PPh Final Pasal 4(2)) Rp6.000.000.000. Dalam menentukan apakah PT Makmur berhak atas fasilitas Pasal 31E (batas omzet <= Rp50 M), angka peredaran bruto mana yang dijadikan dasar uji?",
        "Rp52.000.000.000 (SELURUH penghasilan usaha termasuk penghasilan dikenai PPh Final & bukan objek), sehingga PT Makmur TIDAK mendapat fasilitas Pasal 31E (semua PKP kena 22%)",
        [
            "Rp46.000.000.000 (pendapatan PPh Final dikeluarkan dulu), sehingga berhak atas fasilitas Pasal 31E",
            "Rp4.800.000.000 pertama tetap mendapat tarif 11% meskipun total omzet melebihi Rp50 miliar",
            "Rp52.000.000.000 mendapat pengurangan tarif 3% seperti emiten Tbk",
        ],
        "Berdasarkan SE-02/PJ/2015, pengertian 'peredaran bruto' dalam Pasal 31E UU PPh adalah SELURUH penghasilan yang diterima/diperoleh dari kegiatan usaha maupun luar usaha (baik yang dikenai PPh Final, tidak final, maupun bukan objek pajak). Total Rp52 M > Rp50 M → tidak dapat Pasal 31E!",
    ))
    s5.append((
        CH_B, "B", "jebakan", "",
        "PT Terbuka Tbk tercatat di Bursa Efek Indonesia dengan 45% saham disetor diperdagangkan di bursa. Jumlah pemilik saham masyarakat sebanyak 250 pihak (masing-masing < 5%), namun syarat pemenuhan minimal 300 pihak dan > 40% saham selama 183 hari TIDAK terpenuhi pada bagian pihak pemegang sahamnya (hanya 250 pihak). Tarif PPh Badan Tbk mana yang berlaku?",
        "Tarif umum 22% (tidak berhak tarif pengurangan 3% menjadi 19% karena syarat kumulatif PP 55/2022 minimal 300 pihak masing-masing < 5% selama paling singkat 183 hari tidak terpenuhi)",
        [
            "Tetap 19% selama persentase saham publik melampaui 40%",
            "20% sebagai tarif tengah antara emiten penuh dan perusahaan tertutup",
            "11% melalui fasilitas Pasal 31E karena saham publik < 50%",
        ],
        "Pasal 17 ayat (2b) UU PPh & Pasal 65 PP 55/2022 mensyaratkan 4 hal KUMULATIF agar WP Tbk mendapat penurunan tarif 3% (menjadi 19%): >= 40% saham diperdagangkan di BEI, dimiliki >= 300 pihak, tiap pihak < 5%, dan terpenuhi minimal 183 hari kalender dalam 1 tahun pajak.",
    ))
    pph_24_dn = 2_000_000_000
    pph_24_ln = 1_000_000_000
    tot_pkp_24 = 3_000_000_000
    tot_pph_24 = round(tot_pkp_24 * 0.22)  # 660.000.000
    max_kln = round(1_000 / 3_000 * tot_pph_24)  # 220.000.000
    s5.append((
        CH_B, "B", "hitungan", "",
        "PT Global pada 2026 mencatat Penghasilan Neto Dalam Negeri Rp2.000.000.000, Laba cabang Singapura Rp1.000.000.000 (dipotong pajak di Singapura 30% = Rp300.000.000), DAN RUGI cabang Malaysia Rp500.000.000 (omzet total > Rp50 M). Berapakah Kredit Pajak Luar Negeri Pasal 24 maksimal yang dapat dikreditkan?",
        f"{rp(max_kln)} (Rugi cabang Malaysia TIDAK boleh digabung; PPh Dunia = 22% × Rp3 M = Rp660 jt; batas maks = 1M/3M × Rp660 jt = Rp220 jt < pajak terbayar Rp300 jt)",
        [
            f"{rp(round((1_000 / 2_500) * round(2_500_000_000 * 0.22)))} (rugi Malaysia digabung dengan laba Singapura sebelum menghitung batas Pasal 24)",
            "Rp300.000.000 (seluruh pajak yang dipotong di Singapura dapat dikreditkan penuh)",
            "Rp0 karena terdapat kerugian usaha di luar negeri sehingga seluruh kredit PPh 24 hangus",
        ],
        f"Prinsip Ordinary Credit Method & per-country limitation PMK 192/2018: Kerugian di luar negeri (Malaysia Rp500 jt) TIDAK boleh digabungkan dalam menghitung Penghasilan Kena Pajak maupun batas PPh 24! Total neto = 2M + 1M = Rp3M; PPh = Rp660 jt; Batas Singapura = (1M/3M)×Rp660 jt = {rp(max_kln)} (pilih terendah vs Rp300 jt).",
    ))
    # Angsuran PPh 25 tahun berikutnya (mengeluarkan penghasilan tidak teratur & kompensasi rugi)
    pkp_25_all = 1_500_000_000
    pkp_25_reg = 1_200_000_000  # 1,5M - 300jt keuntungan jual tanah/aset tetap (tidak teratur)
    pph_25_reg = round(pkp_25_reg * 0.22)  # 264.000.000 (omzet > 50M)
    kredit_25 = 48_000_000  # PPh 22+23+24 tahun lalu (bukan PPh 25!)
    ang_25 = round((pph_25_reg - kredit_25) / 12)  # (264jt - 48jt) / 12 = 216jt / 12 = 18.000.000
    s5.append((
        CH_B, "B", "hitungan", "",
        "Untuk menghitung angsuran PPh Pasal 25 Tahun Pajak 2027, PT Mapan (omzet > Rp50 M) memiliki data SPT Tahun 2026: PKP total Rp1.500.000.000 (sudah termasuk keuntungan penjualan mesin bekas sekali waktu sebesar Rp300.000.000); kredit pajak PPh 22 & 23 sebesar Rp48.000.000; serta angsuran PPh 25 yang dibayar tahun 2026 Rp150.000.000. Berapakah angsuran PPh Pasal 25 per bulan di 2027?",
        f"{rp(ang_25)} (menghilangkan laba tidak teratur Rp300 jt dan TIDAK mengurangi angsuran PPh 25 maupun PPh 29 tahun lalu)",
        [
            rp(round((round(1_500_000_000 * 0.22) - 48_000_000) / 12)),
            rp(round((pph_25_reg - 48_000_000 - 150_000_000) / 12)),
            rp(round(pph_25_reg / 12)),
        ],
        f"Sesuai Pasal 25 ayat (1) & (6) UU PPh / KEP-537: (1) Penghasilan tidak teratur (laba jual aset Rp300 jt) dikeluarkan → Dasar PKP teratur = Rp1,2 M × 22% = Rp264 jt; (2) Hanya kredit PPh 21/22/23/24 (Rp48 jt) yang menjadi pengurang, BUKAN angsuran PPh 25 (Rp150 jt); (3) (264 jt - 48 jt) / 12 = {rp(ang_25)}/bln.",
    ))
    s5.append((
        CH_B, "B", "jebakan", "",
        "PT Karya memperoleh keuntungan dari pembebasan utang oleh kreditur bank sebesar Rp800.000.000 pada Tahun Pajak 2026 (PT Karya bukan debitur kecil yang dikecualikan PP). Bagaimana perlakuan penghasilan pembebasan utang tersebut di SPT PPh Badan?",
        "Merupakan OBJEK PPh Badan (Pasal 4 ayat (1) huruf k UU PPh), kecuali bagi debitur kecil sesuai batas peraturan pemerintah (KUK/KPR tertentu)",
        [
            "Dikecualikan dari objek PPh 100% tanpa syarat nilai dan jenis kreditur",
            "Dikenai PPh Final 0,5% dari nilai utang yang dibebaskan",
            "Dicatat sebagai tambahan modal disetor tanpa memengaruhi Laba Fiskal",
        ],
        "Pasal 4 ayat (1) huruf k UU PPh menyatakan keuntungan karena pembebasan utang merupakan objek pajak, kecuali untuk debitur kecil tertentu sebagaimana ditetapkan Peraturan Pemerintah (PP 130/2000).",
    ))
    s5.append((
        CH_B, "B", "jebakan", "",
        "PT Konstruksi membayar bunga pinjaman bank komersial sebesar Rp200.000.000 pada tahun 2026. Di sisi lain, pada tahun yang sama PT Konstruksi memiliki rata-rata saldo tabungan/deposito berbunga final sebesar Rp1.000.000.000 sementara rata-rata pokok pinjamannya Rp2.000.000.000. Merujuk SE-46/PJ.4/1995, bagaimana koreksi fiskal beban bunga pinjaman tersebut?",
        "Beban bunga atas bagian pinjaman sebesar nilai rata-rata deposito (Rp1 M / Rp2 M = 50% × Rp200 jt = Rp100.000.000) TIDAK dapat dibebankan (koreksi fiskal POSITIF Rp100.000.000)",
        [
            "Seluruh Rp200.000.000 biaya bunga boleh dibiayakan penuh sepanjang pinjaman dari bank resmi Indonesia",
            "Seluruh Rp200.000.000 wajib dikoreksi fiskal positif jika perusahaan memiliki deposito berapa pun saldonya",
            "Bunga pinjaman langsung disalinghapuskan (offset) terhadap PPh Final 20% atas bunga deposito",
        ],
        "Berdasarkan PP 94/2010 dan SE-46/PJ.4/1995, apabila rata-rata pinjaman lebih besar dari rata-rata dana ditempatkan dalam deposito/tabungan berbunga final, biaya bunga yang dapat dibebankan hanya atas selisih pinjaman di atas deposito (sisanya proporsional Rp100 jt dikoreksi positif).",
    ))
    s5.append((
        CH_B, "B", "konsep", "",
        "Berdasarkan PMK 169/PMK.010/2015 tentang Perbandingan Utang dan Modal (Debt to Equity Ratio / DER), berapakah rasio maksimal Utang terhadap Modal yang diperbolehkan agar seluruh biaya pinjaman kepada afiliasi/kreditur dapat dibebankan secara fiskal?",
        "Paling tinggi sebesar 4 : 1 (empat dibanding satu), dengan pengecualian untuk sektor bank, pembiayaan, asuransi, pertambangan migas/kontrak tertentu, dan WP yang seluruh penghasilannya dikenai PPh Final",
        [
            "Paling tinggi sebesar 1 : 1 untuk seluruh wajib pajak tanpa pengecualian",
            "Paling tinggi sebesar 3 : 1 khusus perusahaan dagang dan manufaktur",
            "Tidak dibatasi rasio selama bunganya dilaporkan di SPT Masa PPh 23/26",
        ],
        "PMK 169/PMK.010/2015 menetapkan DER paling tinggi 4:1; biaya pinjaman atas kelebihan utang di atas rasio 4:1 tidak dapat dikurangkan secara fiskal (non-deductible), termasuk kini selaras dengan ketentuan pembatasan EBITDA/Pasal 18 ayat (1) UU HPP.",
    ))
    s5.append((
        CH_B, "B", "kasus", "",
        "PT Karya menjual sebidang tanah hak guna bangunan (aset investasi perusahaan) seharga Rp3.000.000.000 (nilai buku Rp1.800.000.000) kepada pembeli pihak ketiga pada 2026. Jika pembeli memotong/PT Karya menyetor PPh Final Pasal 4(2) atas pengalihan hak atas tanah/bangunan sebesar 2,5% (Rp75.000.000), bagaimana perlakuan keuntungan Rp1.200.000.000 di SPT PPh Badan?",
        "Keuntungan pengalihan tanah/bangunan Rp1.200.000.000 (dan PPh Finalnya Rp75.000.000) dikeluarkan lewat KOREKSI FISKAL (penghasilan final dikoreksi NEGATIF, beban PPh final dikoreksi POSITIF) bagi semua WP Badan sesuai PP 34/2016",
        [
            "Keuntungan Rp1.200.000.000 tetap kena PPh Badan 22% dan PPh 2,5% dijadikan kredit pajak Pasal 28A",
            "Hanya perusahaan pengembang (real estate) yang bersifat final, sedangkan perusahaan dagang tidak final",
            "Dikoreksi positif Rp1.200.000.000 karena dianggap bukan kegiatan operasional utama",
        ],
        "Berdasarkan PP 34/2016, PPh atas penghasilan dari pengalihan hak atas tanah dan/atau bangunan (tarif umum 2,5%) bersifat FINAL baik bagi Orang Pribadi maupun Wajib Pajak Badan (non-real estate sekalipun!), sehingga laba penjualannya dikoreksi negatif dari PKP Badan.",
    ))
    s5.append((
        CH_B, "B", "kasus", "",
        "Pada 2026 PT Jasa membeli saham PT X (tercatat di Bursa Efek Indonesia) sebagai investasi jangka pendek seharga Rp100.000.000 lalu menjualnya di bursa seharga Rp140.000.000 (mendapat capital gain Rp40.000.000 dan dikenai PPh Final 0,1% dari nilai transaksi Rp140.000). Bagaimana perlakuan di SPT Tahunan PPh Badan PT Jasa?",
        "Keuntungan Rp40.000.000 dikoreksi fiskal NEGATIF karena penjualan saham di bursa efek Indonesia sudah dikenai PPh Final 0,1% (bukan saham pendiri)",
        [
            "Capital gain Rp40.000.000 tetap dikenai PPh Badan 22% dan PPh 0,1% menjadi kredit pajak",
            "Dikenai tambahan PPh Final saham pendiri 0,5% pada saat dijual oleh PT Jasa",
            "Kena koreksi positif karena rugi/laba investasi saham di bursa tidak diakui fiskal",
        ],
        "Penjualan saham di Bursa Efek Indonesia (PP 14/1997) dikenai PPh Final 0,1% dari jumlah bruto nilai transaksi penjualan (tambahan 0,5% hanya jika merupakan saham pendiri). Karena final, keuntungan komersial Rp40 jt dikoreksi negatif di Form 1771.",
    ))
    s5.append((
        CH_B, "B", "konsep", "",
        "Manakah urutan lampiran atau pos rekonsiliasi SPT Tahunan PPh Badan yang menyebabkan KOREKSI FISKAL NEGATIF (memperkecil Penghasilan Kena Pajak fiskal dibandingkan laba komersial)?",
        "Penghasilan dikenai PPh Final, penghasilan bukan objek pajak (seperti dividen DN ke WP Badan & hibah Pasal 4(3)), selisih penyusutan fiskal LEBIH BESAR daripada penyusutan komersial, serta penghapusan piutang nyata yang dulunya baru dicadangkan",
        [
            "Biaya sanksi administrasi pajak, natura tidak memenuhi 3M, dan penyusutan komersial lebih besar dari penyusutan fiskal",
            "Pembentukan cadangan kerugian piutang di perusahaan dagang dan biaya entertainment tanpa daftar nominatif",
            "PPh Badan yang ditanggung perusahaan dan pembagian laba/dividen kepada pemegang saham (tantiem dari laba)",
        ],
        "Koreksi fiskal negatif mengurangi Laba Fiskal: terjadi jika penghasilan komersial bukan objek/final atau biaya diakui fiskal lebih besar daripada komersial (misal penyusutan fiskal Saldo Menurun > penyusutan komersial Garis Lurus di awal masa manfaat).",
    ))
    s5.append((
        CH_B, "B", "kasus", "",
        "PT Manufaktur mengalami penurunan nilai (impairment loss) atas nilai aset pabrik di pembukuan akuntansi PSAK sebesar Rp300.000.000 di Tahun Pajak 2026 tanpa terjadinya pengalihan atau penjualan aset tersebut. Bagaimana perlakuan beban penurunan nilai aset secara fiskal?",
        "Dikoreksi fiskal POSITIF Rp300.000.000 (kerugian penurunan nilai aset belum terealisasi tidak diakui sebagai biaya fiskal; pengakuan baru terjadi melalui penyusutan biasa atau saat aset benar-benar dijual/dialihkan)",
        [
            "Boleh dibiayakan penuh Rp300.000.000 sepanjang diaudit oleh Akuntan Publik Independen",
            "Dikoreksi fiskal NEGATIF Rp300.000.000 untuk mengurangi PPh Badan tahun berjalan",
            "Boleh dibebankan sebesar 50% sedangkan sisanya diamortisasi 4 tahun",
        ],
        "Dalam akuntansi pajak Indonesia menganut prinsip realisasi historis (cost/tax supremacy): rugi penurunan nilai wajar/impairment yang belum terealisasi tidak diakui sebagai pengurang penghasilan bruto di Pasal 6 sehingga harus dikoreksi positif.",
    ))
    s5.append((
        CH_B, "B", "jebakan", "",
        "PT Karya menjual barang secara ekspor Rp2.000.000.000 dan secara akuntansi mengalami selisih kurs mata uang asing (Unrealized Foreign Exchange Loss akibat penjabaran kurs tengah BI pada 31 Desember 2026) sebesar Rp75.000.000 (diikuti secara taat asas). Apakah rugi selisih kurs akhir tahun akibat penjabaran neraca ini boleh dibiayakan?",
        "YA, deductible sepanjang pembukuan menganut sistem kurs yang konsisten (taat asas) sesuai Pasal 6 ayat (1) huruf e UU PPh jo. PP 94/2010 — KECUALI selisih kurs terkait penghasilan PPh Final atau non-objek",
        [
            "Tidak boleh; hanya rugi kurs yang sudah terealisasi saat penukaran valas tunai saja yang boleh dibiayakan",
            "Selisih kurs hanya dikoreksi positif apabila menimbulkan kerugian, sedangkan laba kurs tetap dikenai pajak",
            "Harus ditangguhkan sampai 5 tahun sebagai beban ditangguhkan",
        ],
        "Pasal 6(1)e UU PPh & PP 94/2010 mengakui keuntungan/kerugian selisih kurs mata uang asing berdasarkan sistem pembukuan yang taat asas (baik realized maupun unrealized pada akhir tahun buku), kecuali jika berasal dari usaha yang dikenai PPh Final/bukan objek.",
    ))
    s5.append((
        CH_B, "B", "kasus", "",
        "Perusahaan mengeluarkan uang penggantian perawatan kesehatan direksi yang dibayarkan langsung sebagai tunjangan uang tunai bulanan sebesar Rp120.000.000 setahun vs pembayaran langsung ke rumah sakit atas biaya pengobatan di tempat kerja (fasilitas kesehatan dalam PMK 66/2023). Bagaimana perlakuan fiskalnya di PPh Badan PT tersebut pada 2026?",
        "Keduanya (baik tunjangan kesehatan tunai maupun fasilitas pengobatan/natura PMK 66/2023 sepanjang memenuhi 3M) DAPAT dibiayakan (deductible expense) di SPT Tahunan PPh Badan!",
        [
            "Hanya tunjangan uang tunai yang deductible, sedangkan biaya pengobatan langsung di RS wajib dikoreksi positif seperti aturan lama sebelum UU HPP",
            "Keduanya dilarang dibiayakan karena termasuk pengeluaran untuk keperluan pribadi pengurus",
            "Fasilitas kesehatan dikoreksi positif 50% sedangkan tunjangan tunai deductible 100%",
        ],
        "Pasal 6 ayat (1) huruf n UU PPh (setelah UU HPP) & PMK 66/2023 menjadikan penggantian atau imbalan dalam bentuk natura dan/atau kenikmatan (termasuk fasilitas kesehatan/pengobatan pegawai terkait 3M) sebagai DEDUCTIBLE EXPENSE bagi pemberi kerja!",
    ))
    s5.append((
        CH_B, "B", "konsep", "",
        "Kapan batas akhir penyampaian SPT Tahunan PPh Badan Form 1771 dan kapan paling lambat pelunasan kekurangan pembayaran PPh Pasal 29 untuk Tahun Pajak yang berakhir 31 Desember 2026?",
        "PPh Pasal 29 wajib disetor SEBELUM SPT Tahunan PPh Badan disampaikan, dan batas penyampaian SPT paling lambat 4 bulan setelah akhir tahun pajak (30 April 2027), dapat diperpanjang maks. 2 bulan",
        [
            "Setor dan lapor bersamaan paling lambat tanggal 31 Maret 2027 (3 bulan setelah akhir tahun)",
            "Setor PPh 29 tanggal 15 Mei 2027 setelah laporan keuangan diaudit KAP",
            "Batas lapor SPT Badan 30 April 2027 namun pelunasan PPh 29 boleh dicicil otomatis s.d. Desember 2027 tanpa surat",
        ],
        "Pasal 3 ayat (3) & Pasal 9 ayat (2) UU KUP: SPT Tahunan PPh Badan disampaikan paling lama 4 bulan setelah akhir tahun pajak (30 April), dan kekurangan pajak (PPh 29) wajib dilunasi sebelum SPT disampaikan.",
    ))

    # ------------------------------------------------------------------
    # SECTION 6 (20 soal): PPh OP (KK vs PH vs MT vs HB, PP 20/2026, NPPN, Dividen OP)
    # ------------------------------------------------------------------
    s6: list[tuple] = []

    # 1. KK dengan 1 pemberi kerja vs >1 pemberi kerja
    s6.append((
        CH_21, "A", "jebakan", "Klaster 4: PPh OP (PH & Final 0,5%)",
        "Tuan Arman (status K/2, ber-NPWP, neto usaha Rp200.000.000) menikah dengan Ibu Rina yang bekerja sebagai pegawai tetap HANYA pada 1 pemberi kerja dengan gaji neto Rp110.000.000 (telah dipotong PPh 21 dengan BPA1 yang bersifat benar). Mereka memilih status perpajakan KK (Gabung NPWP Suami). Bagaimana cara menghitung PPh Terutang pada SPT Tahunan Tuan Arman?",
        f"Penghasilan istri bersifat FINAL & tidak digabung! Suami cukup menghitung pajak atas neto sendiri (Rp200 jt - PTKP K/2 {rp(54_000_000 + 4_500_000 + 9_000_000)} = Rp132,5 jt → PPh {rp(pph17(200_000_000 - 67_500_000))}) dan lapor penghasilan istri di lampiran penghasilan final",
        [
            f"Wajib digabung (Rp310 jt - PTKP K/I/2 Rp121,5 jt = Rp188,5 jt) dan dibagi proporsional seperti status PH",
            "Digabung ke penghasilan suami memakai PTKP K/2 Rp67.500.000 lalu dikreditkan 1721-A1 istri",
            "Istri wajib melaporkan SPT Tahunan OP terpisah memakai status TK/0",
        ],
        f"Jebakan besar PPh OP: Pada status KK (istri ikut NPWP suami), bila istri bekerja HANYA pada 1 pemberi kerja (dan bukan usaha/pekerja bebas), PPh 21 yang dipotong bersifat FINAL (Pasal 8 ayat (1) UU PPh), sehingga TIDAK digabung ke bruto suami dan PTKP tetap K/2 (Rp67,5 jt → PPh suami = {rp(pph17(200_000_000 - 67_500_000))})!",
    ))
    neto_kk2 = 200_000_000 + 120_000_000  # 320 jt (istri bekerja pada 2 pemberi kerja!)
    ptkp_kk2 = 54_000_000 + 4_500_000 + 54_000_000 + 4_500_000  # K/I/1 = 117.000.000
    pph_kk2 = pph17(neto_kk2 - ptkp_kk2)  # PKP 203 jt -> 60*5% + 143*15% = 3jt + 21.45jt = 24.450.000
    s6.append((
        CH_21, "A", "jebakan", "Klaster 4: PPh OP (PH & Final 0,5%)",
        "Tuan Bayu (K/1, neto Rp200.000.000) memiliki istri (ikut NPWP suami / KK) yang bekerja sebagai dokter/konsultan tetap di DUA rumah sakit berbeda (LEBIH dari 1 pemberi kerja) dengan total penghasilan neto Rp120.000.000. Bagaimana penghitungan PTKP dan PPh terutang pada SPT Tahunan Tuan Bayu?",
        f"Penghasilan istri WAJIB digabung (tidak final!) memakai PTKP K/I/1 ({rp(ptkp_kk2)}), sehingga PKP = {rp(neto_kk2 - ptkp_kk2)} dan PPh Terutang gabungan = {rp(pph_kk2)} (lalu dikurangi kredit bukti potong BPA1 istri dan suami)",
        [
            "Tetap dianggap final seperti satu pemberi kerja karena istri masih berstatus KK dengan suami",
            f"Digabung tetapi PTKP tetap hanya K/1 (Rp63.000.000) tanpa tambahan Rp54.000.000 istri",
            "Istri harus lapor SPT sendiri dengan status PH (Pisah Harta)",
        ],
        f"Jika istri (KK) memperoleh penghasilan dari LEBIH DARI 1 pemberi kerja atau dari usaha/pekerjaan bebas (meski juga kerja di 1 kantor), syarat final Pasal 8 ayat (1) GUGUR! Penghasilan digabung penuh memakai K/I/1 (Rp117 jt), PKP = Rp203 jt → PPh = {rp(pph_kk2)}.",
    ))
    ns_ph = 360_000_000
    ni_ph = 240_000_000
    tot_ph = ns_ph + ni_ph  # 600 jt
    ptkp_ph = 54_000_000 + 4_500_000 + 54_000_000 + 2 * 4_500_000  # K/I/2 = 121.500.000
    pkp_ph = tot_ph - ptkp_ph  # 478.500.000
    pph_ph = pph17(pkp_ph)  # 60*5%(3jt) + 190*15%(28.5jt) + 228.5*25%(57.125jt) = 88.625.000
    suami_ph = round(pph_ph * ns_ph / tot_ph)  # 60% * 88.625.000 = 53.175.000
    istri_ph = round(pph_ph * ni_ph / tot_ph)  # 40% * 88.625.000 = 35.450.000
    s6.append((
        CH_21, "A", "hitungan", "Klaster 4: PPh OP (PH & Final 0,5%)",
        "Suami (neto usaha Rp360.000.000) dan istri (neto pegawai 1 pemberi kerja Rp240.000.000) membuat perjanjian PISAH HARTA (PH) dan memiliki 2 anak tanggungan per 1 Jan 2026. Berapakah bagian PPh terutang masing-masing pada SPT Tahunan Suami dan SPT Tahunan Istri?",
        f"Gabung pakai K/I/2 ({rp(ptkp_ph)}) → PPh gabungan {rp(pph_ph)}; bagian Suami (60%) = {rp(suami_ph)} dan bagian Istri (40%) = {rp(istri_ph)}",
        [
            f"Istri tetap final (Rp0 di SPT gabungan) karena hanya bekerja pada 1 pemberi kerja",
            f"Masing-masing dihitung berdiri sendiri dengan PTKP TK/2 (istri) dan K/0 (suami)",
            f"Gabung pakai K/2 (Rp67.500.000) sehingga PPh lebih tinggi lalu dibagi rata 50:50",
        ],
        f"Jebakan PH & MT: meskipun istri bekerja hanya di 1 pemberi kerja, karena memilih status PH atau MT (NPWP terpisah), ketentuan final GUGUR (Pasal 8 ayat (2) & (3) UU PPh)! Neto digabung = Rp600 jt; PTKP K/I/2 = Rp121,5 jt; PKP = Rp478,5 jt → PPh = {rp(pph_ph)} → Suami (360/600) = {rp(suami_ph)}, Istri (240/600) = {rp(istri_ph)}.",
    ))
    s6.append((
        CH_21, "A", "jebakan", "Klaster 4: PPh OP (PH & Final 0,5%)",
        "Pasangan suami istri memiliki NPWP masing-masing karena istri ingin melaksanakan kewajiban pajaknya sendiri dengan status MT (Memilih Terpisah) meski TIDAK ada perjanjian pisah harta. Bila istri bekerja HANYA di 1 perusahaan dan suami pengusaha, apa konsekuensi hukum status MT bagi mereka?",
        "Sama persis dengan PH (Pisah Harta): penghasilan neto suami dan istri wajib digabung dulu dengan PTKP K/I/..., dihitung PPh gabungan Pasal 17, lalu ditanggung proporsional neto — sehingga umumnya menimbulkan kurang bayar PPh 29 besar bagi kedua pihak!",
        [
            "Sama seperti HB (Hidup Berpisah): masing-masing dihitung seperti WP tidak kawin (TK/tanggungan)",
            "Penghasilan istri tetap final sehingga tidak menimbulkan kurang bayar di SPT Istri",
            "Status MT membebaskan suami dan istri dari kewajiban penyampaian SPT Tahunan OP",
        ],
        "Pasal 8 ayat (2) dan (3) UU PPh menetapkan status PH maupun MT sama-sama dihitung dengan menggabungkan penghasilan neto suami-istri menggunakan K/I/... lalu dibagi sebanding perbandingan penghasilan neto (hanya HB putusan hakim yang berdiri sendiri-sendiri TK/tanggungan).",
    ))
    pph_hb_s = pph17(300_000_000 - 54_000_000)  # TK/0 -> PKP 246 jt -> 3jt + 27.9jt = 30.900.000
    pph_hb_i = pph17(200_000_000 - (54_000_000 + 9_000_000))  # TK/2 (63 jt) -> PKP 137 jt -> 3jt + 11.55jt = 14.550.000
    s6.append((
        CH_21, "A", "kasus", "Klaster 4: PPh OP (PH & Final 0,5%)",
        "Bapak Deni (neto Rp300.000.000) dan Ibu Sari (neto Rp200.000.000) telah resmi Hidup Berpisah berdasarkan PUTUSAN HAKIM (status HB), dan kedua anak menjadi tanggungan penuh Ibu Sari per 1 Jan 2026. Berapa PTKP dan PPh terutang masing-masing di SPT Tahunan?",
        f"Dihitung terpisah penuh (tidak digabung!): Bapak Deni memakai TK/0 ({rp(pph_hb_s)}) dan Ibu Sari memakai TK/2 ({rp(pph_hb_i)})",
        [
            "Tetap digabung menggunakan K/I/2 lalu dibagi proporsional 300:200",
            "Bapak Deni memakai K/2 dan Ibu Sari memakai TK/0",
            "Status HB harus melunasi tambahan denda keluarga 10% karena belum menggabung NPWP",
        ],
        f"Berbeda dari PH dan MT, status HB (Hidup Berpisah berdasarkan putusan hakim) menurut Pasal 8 ayat (2) huruf a UU PPh dikenai pajak secara TERPISAH masing-masing seperti Wajib Pajak Tidak Kawin (TK/tanggungan yang menjadi tanggungan masing-masing): Deni TK/0 ({rp(pph_hb_s)}), Sari TK/2 ({rp(pph_hb_i)}).",
    ))
    # UMKM 0.5% PP 20/2026
    s6.append((
        CH_21, "A", "jebakan", "Klaster 4: PPh OP (PH & Final 0,5%)",
        "Tuan Roni (WP Orang Pribadi pedagang ritel) dan PT Roni Sejahtera Tbk? Bukan — PT Roni Mandiri (Perseroan Perorangan / PT Perorangan) sama-sama menggunakan rezim PPh Final UMKM 0,5% pada Tahun Pajak 2026 (PP 55/2022 s.t.d.d. PP 20/2026) dengan omzet masing-masing Rp1.200.000.000. Berapa PPh Final setahun masing-masing?",
        f"Tuan Roni (OP) mendapat bebas Rp500 jt pertama → PPh = {rp(round(700_000_000 * 0.005))}; PT Perorangan TIDAK mendapat bebas Rp500 jt → PPh = {rp(round(1_200_000_000 * 0.005))}",
        [
            "Keduanya mendapat pembebasan peredaran bruto Rp500.000.000 pertama sehingga sama-sama membayar Rp3.500.000",
            "Keduanya membayar penuh 0,5% × Rp1.200.000.000 = Rp6.000.000 karena batas bebas Rp500 jt berakhir 2025",
            "Tuan Roni bebas batas waktu hanya sampai 7 tahun, sedangkan PT Perorangan hanya 3 tahun",
        ],
        "Berdasarkan PP 55/2022 s.t.d.d. PP 20/2026: (1) Baik WP Orang Pribadi maupun PT Perorangan (yang omzetnya masih di bawah Rp4,8 M) diberikan tarif PPh Final 0,5% TANPA batas jangka waktu; (2) NAMUN fasilitas bagian peredaran bruto tidak kena pajak hingga Rp500.000.000 setahun HANYA berlaku bagi Wajib Pajak Orang Pribadi!",
    ))
    s6.append((
        CH_21, "A", "jebakan", "Klaster 4: PPh OP (PH & Final 0,5%)",
        "Tuan Fajar adalah seorang Dokter Spesialis (PEKERJAAN BEBAS) yang membuka praktik pribadi dengan omzet Rp1.800.000.000 pada Tahun Pajak 2026. Bolehkah Tuan Fajar memilih dikenai PPh Final 0,5% PP 20/2026 atas penghasilan praktik dokternya?",
        "Tidak boleh; jasa sehubungan dengan pekerjaan bebas (dokter, pengacara, akuntan, notaris, konsultan, arsitek, aktuaris, penilai) DIKECUALIKAN dari fasilitas PPh Final 0,5% — wajib menghitung neto via NPPN atau pembukuan lalu tarif Pasal 17",
        [
            "Boleh sepanjang omzet praktik dokter tidak melebihi Rp4.800.000.000 setahun",
            "Boleh khusus untuk penghasilan praktik di atas Rp500.000.000 pertama",
            "Boleh apabila dr. Fajar mengajukan surat pemberitahuan 3 bulan pertama ke KPP",
        ],
        "Pasal 56 PP 55/2022 s.t.d.d. PP 20/2026 mengecualikan penghasilan Wajib Pajak OP dari jasa sehubungan dengan pekerjaan bebas (tenaga ahli seperti dokter, akuntan, konsultan, pengacara, dll.) dari PPh Final 0,5%!",
    ))
    s6.append((
        CH_21, "A", "kasus", "Klaster 4: PPh OP (PH & Final 0,5%)",
        "Tuan Andi menjalankan usaha toko kelontong dengan omzet tahun 2026 berturut-turut setiap bulan sebesar Rp100.000.000 (total omzet Jan–Des = Rp1.200.000.000) memakai PPh Final 0,5% PP 55/2022 jo. PP 20/2026. Pada bulan apa Tuan Andi PERTAMA KALI mulai wajib menyetor PPh Final 0,5%?",
        "Bulan MEI 2026 (Jan–Apr kumulatif Rp400 jt masih <= Rp500 jt sehingga Rp0; pada Mei kumulatif mencapai Rp600 jt? Sebentar: Mei = Rp500 jt pas tetap Rp0, mulai JUNI kumulatif mencapai Rp600 jt → bulan Juni setor 0,5% × Rp100 jt = Rp500.000!)",
        [
            "Bulan Januari 2026 dengan membagi bebas pajak Rp41.666.667 per bulan",
            "Bulan Mei 2026 saat kumulatif omzet menyentuh tepat Rp500.000.000",
            "Pada akhir tahun April 2027 bersamaan penyampaian SPT Tahunan OP 1770",
        ],
        "Jebakan batas tepat Rp500 jt: Jan–Mei omzet kumulatif = 5 × Rp100 jt = Rp500.000.000 (bagian s.d. Rp500 jt bebas pajak!), baru pada bulan JUNI 2026 kumulatif menjadi Rp600 jt sehingga kelebihan Rp100 jt pertama kali disetor 0,5% = Rp500.000 (paling lambat tgl 15 Juli 2026)!",
    ))
    s6[-1] = (
        CH_21, "A", "kasus", "Klaster 4: PPh OP (PH & Final 0,5%)",
        "Tuan Andi menjalankan usaha toko kelontong memakai PPh Final 0,5% (PP 20/2026) dengan omzet stabil Rp100.000.000 setiap bulan mulai Januari 2026. Pada bulan apa Tuan Andi PERTAMA KALI mulai terutang & wajib menyetor PPh Final 0,5%?",
        "Bulan JUNI 2026 (Jan–Mei kumulatif tepat Rp500.000.000 masih bebas PPh; pada Juni kumulatif mencapai Rp600 jt → wajib setor 0,5% × Rp100 jt = Rp500.000 paling lambat 15 Juli 2026)",
        [
            "Bulan Januari 2026 sebesar 0,5% × (Rp100 jt - Rp41,67 jt)",
            "Bulan Mei 2026 saat omzet kumulatif menyentuh tepat Rp500.000.000",
            "Dibayar sekaligus pada 31 Maret 2027 saat pelaporan SPT Tahunan OP",
        ],
        "Sesuai PP 55/2022 s.t.d.d. PP 20/2026, peredaran bruto sampai dengan Rp500.000.000 setahun bagi WP OP tidak dikenai PPh Final 0,5%. Dengan omzet Rp100 jt/bln, Jan–Mei (Rp500 jt) nihil, lalu mulai Juni 2026 wajib setor Rp500.000.",
    )
    s6.append((
        CH_21, "A", "jebakan", "",
        "Pada Tahun Pajak 2026, Tuan Hendra berprofesi sebagai arsitek independen beromzet Rp3.200.000.000 dan ingin menghitung penghasilan neto menggunakan Norma Penghitungan Penghasilan Neto (NPPN). Apa syarat mutlak agar hak memakai NPPN tersebut sah untuk Tahun 2026?",
        "Peredaran bruto 1 tahun di bawah Rp4.800.000.000 DAN wajib memberitahukan penggunaan NPPN kepada Dirjen Pajak dalam jangka waktu 3 bulan pertama (paling lambat 31 Maret 2026) serta menyelenggarakan pencatatan",
        [
            "Tidak perlu pemberitahuan apa pun ke KPP asalkan omzet di bawah Rp4.800.000.000",
            "Batas omzet untuk NPPN adalah di bawah Rp10.000.000.000 dan cukup dicentang di SPT 31 Maret 2027",
            "Hanya boleh digunakan untuk pekerja bebas yang juga berstatus sebagai pengurus PT",
        ],
        "Pasal 14 ayat (2) UU PPh mewajibkan WP OP yang hendak menggunakan NPPN memiliki omzet < Rp4,8 M/tahun dan memberitahukan kepada Dirjen Pajak dalam 3 bulan pertama dari tahun pajak yang bersangkutan (bila terlambat, dianggap memilih menyelenggarakan pembukuan).",
    ))
    s6.append((
        CH_21, "A", "jebakan", "",
        "Pada Mei 2026 Bapak Budi (WP Orang Pribadi Dalam Negeri) menerima dividen tunai dari PT Tbk Dalam Negeri sebesar Rp100.000.000. Dari jumlah itu, Rp70.000.000 diinvestasikan kembali ke obligasi pemerintah/instrumen keuangan PMK 18/2021 paling lambat akhir Maret 2027 (ditahan minimal 3 tahun), sedangkan sisanya Rp30.000.000 langsung dipakai konsumsi pribadi. Bagaimana kewajiban pajaknya?",
        f"Rp70.000.000 yang diinvestasikan DIKECUALIKAN dari objek PPh; atas Rp30.000.000 yang tidak diinvestasikan WAJIB setor sendiri PPh Final 10% = {rp(round(30_000_000 * 0.10))} paling lambat tgl 15 bulan berikutnya setelah diterima",
        [
            "Seluruh Rp100.000.000 tetap dipotong PPh Final 10% oleh PT Tbk lalu direstitusi kemudian",
            "Karena tidak diinvestasikan 100%, seluruh Rp100.000.000 gugur fasilitasnya dan kena PPh Final Rp10.000.000",
            "Rp30.000.000 digabungkan ke penghasilan lain dan dikenai tarif progresif Pasal 17 UU PPh",
        ],
        "Pasal 4 ayat (3) huruf f UU PPh jo. PMK 18/2021: dividen DN kepada WP OP yang diinvestasikan di NKRI minimal 3 tahun dikecualikan dari objek PPh (tanpa pemotongan oleh pembayar dividen!), sedangkan bagian yang TIDAK diinvestasikan (Rp30 jt) wajib disetor sendiri oleh OP bersangkutan PPh Final 10% paling lambat tanggal 15 bulan berikutnya.",
    ))
    s6.append((
        CH_21, "A", "kasus", "",
        "Tuan Riko (WNI, TK/0) menjadi pengusaha toko komputer dengan omzet tahun 2025 sebesar Rp4.600.000.000 (pakai PPh Final 0,5%). Pada pertengahan 2026, ternyata omzet kumulatif Tahun 2026 MELONJAK melewati Rp4,8 M dan mencapai Rp6.500.000.000 per 31 Desember 2026. Mulai kapan Tuan Riko wajib beralih menggunakan tarif umum Pasal 17 (pembukuan) dan keluar dari PPh Final 0,5%?",
        "Sepanjang sisa Tahun 2026 MASIH tetap menggunakan PPh Final 0,5% sampai 31 Des 2026, dan WAJIB beralih ke tarif umum Pasal 17 (pembukuan) mulai Tahun Pajak 2027 (tahun pajak berikutnya!)",
        [
            "Seketika pada bulan saat omzet menembus Rp4,8 M di pertengahan 2026 langsung dihitung dengan tarif Pasal 17",
            "Membetulkan seluruh SPT Masa Jan–Des 2026 agar menggunakan skema Pasal 17 sejak awal 2026",
            "Dikenai tarif khusus PPh Final 1% atas kelebihan omzet di atas Rp4,8 miliar pada 2026",
        ],
        "Pasal 59 ayat (3) & (4) PP 55/2022 s.t.d.d. PP 20/2026 menegaskan apabila peredaran bruto WP melebihi Rp4,8 M pada suatu tahun pajak berjalan, atas penghasilan dari usaha tersebut tetap dikenai PPh Final 0,5% hingga akhir tahun pajak bersangkutan (2026), dan baru beralih ke ketentuan umum mulai tahun pajak berikutnya (2027).",
    ))
    s6.append((
        CH_21, "A", "kasus", "",
        "Suami (karyawan 1 pemberi kerja neto Rp150 jt) dan Istri (karyawan 1 pemberi kerja neto Rp120 jt) memilih status KK (NPWP istri dihapus/mengikuti suami), memiliki 1 anak tanggungan. Apakah pasangan tersebut wajib membayar kurang bayar PPh Pasal 29 pada SPT Tahunan Suami karena kedua-duanya bekerja?",
        "Tidak (SPT Tahunan Suami berstatus NIHIL sepanjang pemotongan BPA1 suami sudah tepat), karena penghasilan istri dari 1 pemberi kerja bersifat PPh Final Pasal 8 ayat (1) yang tidak menambah PPh terutang suami",
        [
            "Ya, wajib digabung menjadi Rp270 juta dan selalu timbul kurang bayar PPh 29 besar akibat kenaikan lapis tarif",
            "Ya, istri tetap wajib menyampaikan SPT Tahunan tersendiri meskipun NPWP-nya sudah digabung",
            "Hanya nihil jika penghasilan istri lebih kecil daripada PTKP Rp54 juta",
        ],
        "Keunggulan utama skema KK ketika istri bekerja pada SATU pemberi kerja adalah penghasilan istri dianggap bersifat final di tingkat SPT Tahunan (tidak memicu kenaikan lapis progresif Pasal 17 bila digabung dengan penghasilan suami).",
    ))
    s6.append((
        CH_21, "A", "jebakan", "",
        "Pada 2026 seorang Wajib Pajak Orang Pribadi (bukan pedagang properti) menjual rumah warisan/tempat tinggal pribadinya senilai Rp2.000.000.000 (harga beli dahulu Rp1.200.000.000). Bagaimana kewajiban PPh pada saat balik nama / pengalihan hak atas tanah & bangunan tersebut?",
        "Terutang PPh Final Pasal 4(2) sebesar 2,5% × nilai pengalihan Rp2.000.000.000 = Rp50.000.000 yang wajib disetor sendiri sebelum akta PPAT ditandatangani (bukan dihitung dari laba Rp800 jt dan dikecualikan hanya untuk hibah garis lurus/warisan saat pewarisan tanpa jual beli)",
        [
            "Terutang tarif Pasal 17 × keuntungan Rp800.000.000 (Rp2 M - Rp1,2 M) pada SPT Tahunan OP",
            "Dibebaskan dari PPh karena merupakan rumah tinggal pribadi satu-satunya",
            "Dikenai tarif khusus rumah sederhana 1% dari nilai jual Rp2.000.000.000",
        ],
        "Berdasarkan PP 34/2016, pengalihan hak atas tanah/bangunan oleh OP/Badan dikenai PPh Final 2,5% dari jumlah bruto nilai pengalihan (bukan dari capital gain!), kecuali rumah sederhana/rusun sederhana bersubsidi (1%) dan pewarisan/hibah garis keturunan lurus satu derajat/badan keagamaan (SKB).",
    ))
    s6.append((
        CH_21, "A", "konsep", "",
        "Berdasarkan PER-3/PJ/2026, Wajib Pajak Orang Pribadi manakah yang masih TETAP WAJIB menyampaikan SPT Tahunan PPh OP meski jumlah penghasilan neto tahunannya ternyata tidak melebihi batas PTKP?",
        "Karyawan yang memperoleh penghasilan dari LEBIH DARI SATU pemberi kerja dalam satu tahun pajak (meski total penghasilannya <= PTKP), atau Orang Pribadi yang menerima penghasilan dari usaha/pekerjaan bebas apabila memenuhi kriteria wajib lapor SPT lainnya atau mempunyai NPWP aktif tidak non-efektif? Bukan — PER-3/PJ/2026 mengecualikan usahawan/pekerja bebas <= PTKP dan karyawan SATU pemberi kerja <= PTKP, sehingga karyawan >1 pemberi kerja tetap WAJIB lapor SPT!",
        [
            "Semua Orang Pribadi yang memiliki NIK berhak langsung tidak melaporkan SPT tanpa batas penghasilan",
            "Hanya Orang Pribadi berstatus PKP yang wajib melaporkan SPT Tahunan OP",
            "Usahawan UMKM <= PTKP wajib lapor SPT Tahunan sementara karyawan >1 pemberi kerja dibebaskan",
        ],
        "PER-3/PJ/2026 menegaskan pengecualian penyampaian SPT Tahunan OP bagi WP berpenghasilan <= PTKP hanya berlaku bagi (a) WP OP yang menjalankan usaha/pekerjaan bebas berpenghasilan <= PTKP dan (b) karyawan yang bekerja hanya pada 1 pemberi kerja <= PTKP (karyawan >1 pemberi kerja tetap wajib lapor!).",
    ))
    # Tighten exact phrasing of that option so it's crisp and clean
    s6[-1] = (
        CH_21, "A", "konsep", "",
        "Berdasarkan PER-3/PJ/2026, siapakah Wajib Pajak Orang Pribadi berpenghasilan di bawah PTKP yang TETAP WAJIB menyampaikan SPT Tahunan PPh Orang Pribadi?",
        "Karyawan yang menerima penghasilan dari LEBIH DARI SATU pemberi kerja dalam tahun pajak yang sama (pengecualian PER-3/PJ/2026 hanya untuk usahawan <= PTKP dan karyawan dari 1 pemberi kerja <= PTKP)",
        [
            "Karyawan dari satu pemberi kerja saja dengan penghasilan setahun di bawah PTKP",
            "Usahawan mikro atau pekerja bebas berpenghasilan neto setahun di bawah PTKP",
            "Seluruh pensiunan tunggal yang penghasilan pensiunnya berada di bawah PTKP",
        ],
        "PER-3/PJ/2026 hanya mengecualikan dari kewajiban lapor SPT Tahunan PPh OP: (1) usahawan/pekerja bebas dengan penghasilan <= PTKP, dan (2) karyawan dari SATU pemberi kerja dengan penghasilan <= PTKP.",
    )
    s6.append((
        CH_21, "B", "jebakan", "Klaster 4: PPh OP (PH & Final 0,5%)",
        "Tuan Andi (TK/0, ber-NPWP) mempunyai 2 sumber penghasilan sekaligus pada 2026: (1) Toko kelontong beromzet Rp1.000.000.000 yang memakai PPh Final 0,5% (PP 20/2026), dan (2) Pekerjaan sebagai karyawan tetap perusahaan dengan gaji neto Rp150.000.000. Bagaimana perlakuan omzet toko & gaji tersebut di SPT Tahunan Tuan Andi 1770?",
        f"PPh Final toko = 0,5% × (Rp1 M - Rp500 jt) = Rp2.500.000 bersifat FINAL (tidak digabung); sementara gaji karyawan Rp150 jt dihitung terpisah memakai PTKP TK/0 ({rp(pph17(150_000_000 - 54_000_000))})!",
        [
            "Omzet toko Rp1 M dan gaji Rp150 jt digabung menjadi penghasilan tidak final lalu dikalikan Pasal 17",
            "Batas bebas Rp500.000.000 juga mengurangi penghasilan neto gaji karyawan Rp150 jt sehingga PPh gaji Rp0",
            "Tuan Andi otomatis gugur fasilitas PPh Final 0,5% karena juga berstatus sebagai karyawan",
        ],
        f"Penghasilan usaha yang dikenai PPh Final 0,5% (PP 55/2022 s.t.d.d. PP 20/2026) tetap dilaporkan sebagai penghasilan final tersendiri (bagian bebas Rp500 jt hanya untuk peredaran bruto usaha, TIDAK mengurangi gaji karyawan). PPh gaji = Pasal 17 × (150 jt - 54 jt) = {rp(pph17(96_000_000))}.",
    ))
    s6.append((
        CH_21, "A", "konsep", "",
        "Berapa tarif pajak penghasilan atas bunga deposito/tabungan di bank Indonesia dan hadiah undian yang diterima oleh Wajib Pajak Orang Pribadi Dalam Negeri menurut Pasal 4 ayat (2) UU PPh?",
        "Bunga deposito/tabungan (> Rp7,5 juta total saldo): 20% final; Hadiah undian: 25% final (dari nilai bruto hadiah)",
        [
            "Bunga deposito 15% tidak final; Hadiah undian 15% PPh Pasal 23",
            "Bunga deposito 10% final; Hadiah undian 20% final",
            "Keduanya dikenai tarif progresif Pasal 17 setelah digabung di SPT Tahunan OP",
        ],
        "Pasal 4 ayat (2) UU PPh jo. PP 123/2015 & PP 132/2000 menetapkan bunga deposito/tabungan di atas ambang saldo Rp7,5 jt dikenai PPh Final 20% dan hadiah undian dikenai PPh Final 25%.",
    ))
    nppn_neto = round(1_000_000_000 * 0.50)  # 500 jt (dokter norma Jakarta 50%)
    nppn_pkp = nppn_neto - 54_000_000  # 446 jt
    nppn_pph = pph17(nppn_pkp)  # 3jt + 28.5jt + 196jt*25% (49jt) = 80.500.000
    s6.append((
        CH_21, "A", "hitungan", "",
        "Dr. Putri (TK/0, memiliki praktik dokter di Jakarta dengan tarif NPPN 50% sesuai PER-17/PJ/2015 dan sudah memberitahukan NPPN) mencatat omzet bruto praktik 2026 Rp1.000.000.000 serta menanggung biaya operasional sewa klinik & perawat nyata sebesar Rp300.000.000. Berapa PPh Terutang pada SPT Tahunan 2026 dr. Putri?",
        f"{rp(nppn_pph)} (dengan NPPN, neto = 50% × Rp1 M = Rp500 jt tanpa boleh mengurangi lagi biaya riil Rp300 jt; PKP = Rp446 jt)",
        [
            f"{rp(pph17(1_000_000_000 - 300_000_000 - 54_000_000))} (memakai biaya riil Rp300 jt walaupun sudah memilih NPPN)",
            "Rp2.500.000 (memakai tarif PPh Final UMKM 0,5% setelah bebas Rp500 jt pertama)",
            f"{rp(pph17(500_000_000 - 300_000_000 - 54_000_000))} (memakai NPPN 50% lalu dikurangi lagi biaya riil klinik)",
        ],
        f"Dengan memilih NPPN, seluruh biaya usaha sudah dianggap terwakili dalam norma (50% × Rp1.000 jt = Rp500 jt penghasilan neto; biaya klinik Rp300 jt tidak dikurangkan lagi). Dikurangi PTKP TK/0 Rp54 jt = PKP Rp446 jt → PPh Pasal 17 = {rp(nppn_pph)}.",
    ))
    s6.append((
        CH_21, "B", "jebakan", "",
        "Tuan Wira adalah WNA yang tinggal di Indonesia > 183 hari pada 2026 dan memenuhi syarat keahlian tertentu menurut PMK 18/PMK.03/2021 (termasuk eks-PP UU Cipta Kerja). Fasilitas khusus apa yang dinikmati Tuan Wira selama 4 tahun pajak pertama menjadi Subjek Pajak Dalam Negeri?",
        "Hanya dikenai PPh atas penghasilan yang diterima atau diperoleh DARI INDONESIA saja (asas teritorial selama 4 tahun sejak pertama kali menjadi SPDN), bukan atas worldwide income",
        [
            "Dibebaskan dari pengenaan PPh atas seluruh gaji yang diterima dari perusahaan di Indonesia selama 4 tahun",
            "Tetap dikenai PPh Pasal 26 tarif tetap 20% dan dibebaskan dari kewajiban ber-NPWP/lapor SPT OP",
            "Mendapatkan fasilitas tarif PPh OP flat 10% untuk semua penghasilan di Indonesia maupun luar negeri",
        ],
        "Pasal 4 ayat (1a)–(1d) UU PPh jo. PMK 18/2021 memberi pengecualian bagi WNA berketerampilan tertentu (telah mengajukan permohonan/disetujui) untuk hanya dikenai PPh atas penghasilan dari Indonesia saja selama 4 tahun pertama (tetapi gugur jika memanfaatkan P3B).",
    ))
    s6.append((
        CH_21, "A", "kasus", "",
        "Pada 2026 Tuan Joko (WP OP pengusaha berstatus K/0) memiliki penghasilan luar negeri dari penyewaan properti di Malaysia Rp200.000.000 (dipotong pajak di Malaysia 25% = Rp50.000.000) dan penghasilan neto usaha dalam negeri Rp300.000.000. Berapa total neto yang menjadi dasar menghitung PKP pada SPT Tahunan Tuan Joko (bila tidak ada fasilitas teritorial WNA)?",
        "Rp500.000.000 (worldwide income = Rp300 jt + Rp200 jt, dikurangi PTKP K/0 Rp58.500.000 → PKP Rp441.500.000; pajak Malaysia Rp50 jt dikreditkan via batas PPh 24)",
        [
            "Rp300.000.000 saja karena penghasilan sewa di luar negeri sudah final di Malaysia",
            "Rp250.000.000 karena pajak Malaysia Rp50 jt langsung menjadi pengurang penghasilan bruto",
            "Rp450.000.000 karena sewa luar negeri dikenai PPh Final 10% di Indonesia",
        ],
        "WP Orang Pribadi Subjek Pajak Dalam Negeri dikenai pajak atas worldwide income (Pasal 4 ayat (1) UU PPh). Pajak luar negeri yang dibayar di Malaysia tidak boleh dikurangkan dari bruto melainkan diperhitungkan sebagai Kredit Pajak PPh Pasal 24 di SPT Tahunan OP.",
    ))
    s6.append((
        CH_21, "B", "konsep", "",
        "Apabila sepasang suami-istri memiliki perjanjian Pisah Harta (PH) pada tahun 2026, namun suami memperoleh penghasilan dari 1 perusahaan dan istri TIDAK berpenghasilan sama sekali di Tahun Pajak 2026, berapakah PTKP yang berlaku bagi suami dan kewajiban SPT istri?",
        "PTKP Suami hanya K/0 (ditambah tanggungan bila ada, TANPA tambahan K/I/.. karena istri tidak berpenghasilan yang digabung), dan istri dengan NPWP PH tetap wajib melaporkan SPT Tahunan Nihil (atau non-efektif/penghapusan)",
        [
            "Suami tetap mendapat tambahan PTKP Rp54.000.000 (K/I/..) meskipun penghasilan istri Rp0",
            "Suami otomatis turun menjadi status PTKP TK/0 dan kehilangan hak tanggungan istri Rp4.500.000",
            "Istri dengan NPWP PH dibebaskan otomatis dari pelaporan SPT tanpa syarat kapan pun penghasilannya nol",
        ],
        "Tambahan PTKP untuk penghasilan istri yang digabung (+Rp54.000.000 untuk K/I/...) HANYA diberikan apabila istri benar-benar memperoleh penghasilan yang digabungkan dengan penghasilan suami (Penjelasan Pasal 7 UU PPh).",
    ))

    assert len(items) == 50, f"Expected 50 Jurnal questions, got {len(items)}"
    assert len(s2) == 50, f"Expected 50 PPh 21 questions, got {len(s2)}"
    assert len(s3) == 30, f"Expected 30 PPN questions, got {len(s3)}"
    assert len(s4) == 25, f"Expected 25 PBB-P5L questions, got {len(s4)}"
    assert len(s5) == 25, f"Expected 25 PPh Badan questions, got {len(s5)}"
    assert len(s6) == 20, f"Expected 20 PPh OP questions, got {len(s6)}"
    return items + s2 + s3 + s4 + s5 + s6


def main() -> int:
    if not QUESTIONS_PATH.exists():
        raise FileNotFoundError(f"Missing {QUESTIONS_PATH}")

    raw_data = json.loads(QUESTIONS_PATH.read_text(encoding="utf-8"))
    if len(raw_data) < 1000:
        raise RuntimeError(f"Expected >= 1000 base questions, found {len(raw_data)}")

    # Strictly freeze first 1000 items to keep user localStorage question IDs untouched
    base_1000 = raw_data[:1000]
    if [q["id"] for q in base_1000] != list(range(1, 1001)):
        raise RuntimeError("First 1000 questions do not have sequential IDs 1..1000")

    before_sha = canonical_sha256(base_1000)

    seen_texts = {re.sub(r"\s+", " ", q["text"].strip().lower()) for q in base_1000}
    specs = section_1_jurnal()
    if len(specs) != 200:
        raise RuntimeError(f"Expected 200 new specs, got {len(specs)}")

    rng = random.Random(20261209)
    new_items: list[dict] = []
    for idx, spec in enumerate(specs, start=1001):
        item = build_item(spec, rng)
        norm = item["text"].lower()
        if norm in seen_texts:
            raise ValueError(f"Duplicate text at ID {idx}: {item['text'][:80]}")
        seen_texts.add(norm)
        item_with_id = {
            "id": idx,
            "chapter": item["chapter"],
            "level": item["level"],
            "type": item["type"],
            "cluster": item["cluster"],
            "text": item["text"],
            "options": item["options"],
            "answer": item["answer"],
            "explanation": item["explanation"],
        }
        new_items.append(item_with_id)

    combined = base_1000 + new_items
    QUESTIONS_PATH.write_text(
        json.dumps(combined, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    reloaded = json.loads(QUESTIONS_PATH.read_text(encoding="utf-8"))
    assert len(reloaded) == 1200, f"Expected 1200 total questions, got {len(reloaded)}"
    after_sha = canonical_sha256(reloaded[:1000])
    assert after_sha == before_sha, "HISTORY SAFETY FAILURE: IDs 1..1000 changed!"

    ans_dist = Counter(q["answer"] for q in reloaded)
    ch_dist = Counter(q["chapter"] for q in reloaded[1000:])
    print(f"OK: Appended 200 Ranjau questions (ID 1001..1200). Total = {len(reloaded)}.")
    print(f"HISTORY SAFETY: IDs 1..1000 SHA-256 unchanged ({before_sha[:16]}...).")
    print("New 200 by chapter:", dict(ch_dist))
    print("Total 1200 answer index distribution:", dict(sorted(ans_dist.items())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
