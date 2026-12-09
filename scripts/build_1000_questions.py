"""Build 1,000 verified UKP 2026 (Tingkat A & B) questions into data/questions.json."""
import json
import random
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE_HTML = Path(r"D:\Hazza\ARSIP_UKP\02_Simulasi_dan_Bank_Soal\simulasi_cat_ukp_2026_100_soal_interaktif.html")
OUT_JSON = ROOT / "data" / "questions.json"

CHAPTER_TARGETS = {
    "KUP, PPSP & Pengadilan Pajak": 200,
    "PPh OP & PPh 21": 180,
    "PPN & SPT PPN": 160,
    "PPh Badan & Akuntansi Pajak": 160,
    "PPh Potong/Pungut": 130,
    "Bea Meterai": 90,
    "PBB-P5L": 80,
}

# Format helpers
def rp(n: int) -> str:
    sign = "-" if n < 0 else ""
    s = f"{abs(int(n)):,}".replace(",", ".")
    return f"{sign}Rp{s}"

def fmt_num(n: int) -> str:
    return f"{int(n):,}".replace(",", ".")

def make_q(chapter: str, level: str, qtype: str, cluster: str, text: str,
           correct_opt: str, distractors: list[str], explanation: str,
           rng: random.Random) -> dict | None:
    opts_raw = [correct_opt] + distractors
    # Deduplicate while preserving order
    seen = set()
    unique_opts = []
    for o in opts_raw:
        k = o.strip()
        if k and k not in seen:
            seen.add(k)
            unique_opts.append(k)
    if len(unique_opts) < 4:
        return None
    unique_opts = unique_opts[:4]
    indexed = list(enumerate(unique_opts))
    rng.shuffle(indexed)
    new_answer = next(i for i, (orig_i, _) in enumerate(indexed) if orig_i == 0)
    return {
        "chapter": chapter,
        "level": level,
        "type": qtype,
        "cluster": cluster,
        "text": text.strip(),
        "options": [opt for _, opt in indexed],
        "answer": new_answer,
        "explanation": explanation.strip(),
    }

def extract_curated_100() -> list[dict]:
    html = SOURCE_HTML.read_text(encoding="utf-8")
    m = re.search(r"const RAW_QUESTIONS = `([\s\S]*?)`(?:\.trim\(\))?;", html)
    if not m:
        raise RuntimeError("RAW_QUESTIONS block not found in source HTML")
    block = m.group(1)
    curated = []
    level_b_chapters = {"PBB-P5L", "PPh Badan & Akuntansi Pajak"}
    for raw_line in block.splitlines():
        line = raw_line.strip()
        if not re.match(r"^\d+\|", line):
            continue
        parts = line.split("|")
        if len(parts) != 10:
            raise RuntimeError(f"Expected 10 pipe parts, got {len(parts)}: {line[:80]}")
        qid = int(parts[0])
        chapter = parts[1].strip()
        cluster = parts[2].strip()
        text = parts[3].strip()
        options = [parts[4].strip(), parts[5].strip(), parts[6].strip(), parts[7].strip()]
        answer = int(parts[8].strip())
        explanation = parts[9].strip()
        level = "B" if chapter in level_b_chapters else "A"
        qtype = "hitungan" if re.search(r"(Berapa|total|besar)", text, re.I) else "kasus"
        curated.append({
            "id": qid,
            "chapter": chapter,
            "level": level,
            "type": qtype,
            "cluster": cluster,
            "text": text,
            "options": options,
            "answer": answer,
            "explanation": explanation,
        })
    if len(curated) != 100 or [q["id"] for q in curated] != list(range(1, 101)):
        raise RuntimeError(f"Expected exactly 100 curated questions (1..100), got {len(curated)}")
    return curated

# =============================================================================
# AUTHORED CONCEPTUAL & REGULATORY TRAP QUESTIONS (OCT 2026)
# =============================================================================
def build_authored_questions(rng: random.Random) -> list[dict]:
    # Tuple: (chapter, level, qtype, cluster, text, correct, [d1, d2, d3], explanation)
    specs = [
        # --- BEA METERAI (12 authored) ---
        ("Bea Meterai", "A", "konsep", "Klaster 1: Bea Meterai",
         "Dokumen akta notaris pendirian firma yang dibuat dalam 3 rangkap asli ditandatangani oleh para pihak pada Oktober 2026 dengan nilai modal awal hanya Rp2.000.000. Berapa rangkap yang terutang Bea Meterai?",
         "Ketiga rangkap terutang Bea Meterai masing-masing Rp10.000 saat ditandatangani",
         ["Tidak terutang karena nilai modal di bawah Rp5.000.000", "Hanya 1 rangkap asli pertama yang terutang Bea Meterai", "Terutang 1 rangkap saja jika dibulatkan dalam satu bendel"],
         "Akta notaris beserta salinan/kutipannya dan surat perjanjian tidak mengenal batas nilai uang Rp5 juta; setiap rangkap yang ditandatangani terutang Bea Meterai Rp10.000 (UU 10/2020)."),
        ("Bea Meterai", "A", "jebakan", "Klaster 1: Bea Meterai",
         "Sebuah koperasi mencetak kuitansi pelunasan barang dengan nilai tercantum tepat Rp5.000.000 lalu membubuhi e-Meterai, sementara transaksi lain memiliki kuitansi Rp5.000.001. Bagaimana kewajiban Bea Meterai keduanya menurut UU 10/2020?",
         "Kuitansi Rp5.000.000 tidak terutang, sedangkan kuitansi Rp5.000.001 terutang Rp10.000",
         ["Keduanya terutang Bea Meterai karena mencapai batas Rp5.000.000", "Keduanya tidak terutang karena batas baru adalah lebih dari Rp10.000.000", "Hanya kuitansi Rp5.000.000 yang bebas jika dibuat secara elektronik"],
         "Pasal 3 ayat (2) huruf g UU 10/2020 menetapkan dokumen jumlah uang terutang apabila nominalnya LEBIH dari Rp5.000.000. Nilai pas Rp5.000.000 belum terutang."),
        ("Bea Meterai", "A", "konsep", "",
         "Pemungut Bea Meterai menerima penetapan sebagai pemungut elektronik, lalu lalai tidak memungut Bea Meterai dari nasabahnya pada suatu masa pajak. Tindakan penagihan apa yang diterbitkan DJP atas kelalaian tersebut?",
         "SKP sebesar Bea Meterai tidak dipungut ditambah sanksi administratif 100%",
         ["STP sebesar pokok Bea Meterai ditambah bunga 2% per bulan", "SKPKB sebesar Bea Meterai ditambah kenaikan 75% sesuai Pasal 13 ayat (3) KUP", "Denda administratif tetap sebesar Rp500.000 per masa pajak"],
         "Berdasarkan Pasal 11 UU 10/2020, pemungut yang tidak memungut atau tidak menyetor Bea Meterai diterbitkan SKP sebesar Bea Meterai yang tidak/kurang dipungut ditambah sanksi administratif 100%."),
        ("Bea Meterai", "A", "kasus", "",
         "Sebuah perusahaan ekspedisi menerbitkan 50 lembar surat muatan angkutan barang bernilai masing-masing Rp12.000.000 pada November 2026. Bagaimana perlakuan Bea Meterai atas dokumen tersebut?",
         "Tidak dikenai Bea Meterai karena termasuk dokumen lalu lintas orang dan barang",
         ["Terutang Rp10.000 per lembar karena nilainya lebih dari Rp5.000.000", "Terutang Rp10.000 secara kolektif per bulan", "Terutang Bea Meterai hanya jika dikirim ke luar negeri"],
         "Pasal 7 huruf a UU 10/2020 mengecualikan dokumen terkait lalu lintas orang dan barang (seperti konosemen, surat angkutan barang/penumpang) dari pengenaan Bea Meterai."),
        ("Bea Meterai", "A", "konsep", "",
         "Dalam transaksi efek di bursa, broker menerbitkan dokumen konfirmasi transaksi surat berharga senilai Rp25.000.000 kepada nasabah. Kapan saat terutang dan siapa pihak terutangnya?",
         "Saat dokumen selesai dibuat dan ditanggung oleh penerima dokumen (nasabah)",
         ["Saat dokumen diserahkan dan ditanggung oleh broker penerbit", "Saat dana ditransfer dan ditanggung bersama", "Dikecualikan dari Bea Meterai karena transaksi bursa efek"],
         "Dokumen transaksi surat berharga (termasuk kontrak berjangka) terutang saat selesai dibuat dan ditanggung oleh penerima dokumen (Pasal 8 & 9 UU 10/2020)."),
        ("Bea Meterai", "A", "jebakan", "",
         "Untuk mengefisienkan dokumen PDF kontrak kerja sama, staf administrasi menempelkan meterai tempel Rp10.000 di kertas kosong lalu memindainya menjadi gambar dan menempelkannya di file PDF. Apakah pelunasan ini sah?",
         "Tidak sah, karena dokumen elektronik wajib dilunasi dengan e-Meterai, meterai percetakan/teraan digital resmi, atau SSP",
         ["Sah sepanjang tanda tangan digital menyentuh gambar meterai", "Sah jika nomor seri meterai tempel difoto secara jelas", "Sah hanya untuk dokumen dengan nilai di bawah Rp50.000.000"],
         "Pemindaian meterai tempel fisik pada dokumen elektronik tidak sah secara hukum; dokumen elektronik wajib memakai meterai elektronik (e-Meterai), meterai dalam bentuk lain yang disetujui DJP, atau SSP (UU 10/2020 & PMK 78/2024)."),
        ("Bea Meterai", "A", "kasus", "",
         "Pada November 2026, PT Lestari menyalurkan bantuan sosial nonkomersial untuk korban banjir melalui organisasi kemanusiaan resmi dan membuat tanda terima bantuan Rp80.000.000. Apakah tanda terima tersebut mendapat pembebasan Bea Meterai?",
         "Ya, dokumen terkait penanganan bencana alam dan kegiatan sosial nonkomersial dapat memperoleh pembebasan Bea Meterai",
         ["Tidak, pembebasan hanya berlaku untuk akta kelahiran dan ijazah", "Tidak, karena nilainya melebihi Rp5.000.000", "Ya, tetapi tetap harus dilunasi dengan e-Meterai terlebih dahulu lalu direstitusi"],
         "Pasal 22 UU 10/2020 memberikan fasilitas pembebasan Bea Meterai antara lain untuk dokumen penanganan bencana alam serta kegiatan keagamaan/sosial yang bersifat nonkomersial."),
        ("Bea Meterai", "A", "konsep", "",
         "Bagaimana kedudukan tanda bukti penerimaan uang negara (seperti SSP/NTPN) dan surat gadai menurut UU Nomor 10 Tahun 2020?",
         "Keduanya termasuk dokumen yang dikecualikan (bukan objek) dari pengenaan Bea Meterai",
         ["Keduanya dikenai Bea Meterai apabila nilainya di atas Rp5.000.000", "Hanya surat gadai yang dibebaskan, sedangkan SSP terutang Rp10.000", "Terutang Bea Meterai Rp10.000 hanya apabila digunakan sebagai lampiran SPT"],
         "Pasal 7 UU 10/2020 mengecualikan ijazah, tanda terima gaji/pensiun, tanda bukti penerimaan uang negara (kuitansi pajak), dokumen simpanan uang, surat gadai, dan tanda pembagian keuntungan/bunga efek."),
        ("Bea Meterai", "A", "konsep", "Klaster 1: Bea Meterai",
         "PT Bank Digital ditunjuk sebagai Pemungut Bea Meterai atas dokumen elektronik cek dan bilyet giro. Apabila pada tanggal 15 bulan berikutnya jatuh pada hari libur nasional, apa sifat umum batas setor dan lapor Pemungut Bea Meterai di PMK 78/2024 jo. PMK 81/2024?",
         "Pola batas setor adalah tanggal 15 dan batas lapor SPT Masa Bea Meterai tanggal 15 bulan berikutnya (hari kerja berikutnya jika jatuh hari libur)",
         ["Setor tanggal 10 dan lapor tanggal 20 bulan berikutnya", "Setor tanggal 15 dan lapor tanggal 20 bulan berikutnya", "Setor akhir bulan berikutnya dan lapor akhir bulan berikutnya"],
         "PMK 78/2024 menetapkan pemungut Bea Meterai menyetor dan melaporkan SPT Masa Bea Meterai paling lambat tanggal 15 bulan berikutnya (pola 15-15)."),
        ("Bea Meterai", "A", "konsep", "",
         "Perbedaan mendasar antara tidak adanya meterai pada perjanjian perdata dengan pemalsuan meterai tempel dalam UU 10/2020 jo. UU 1/2026 adalah...",
         "Ketiadaan meterai hanya mewajibkan pemeteraian kemudian untuk alat bukti pengadilan, sedangkan pemalsuan diancam pidana Pasal 24 (maks. 7 tahun dan/atau denda kategori V)",
         ["Ketiadaan meterai membatalkan kontrak perdata, sedangkan pemalsuan cukup didenda 100%", "Keduanya sama-sama membatalkan perjanjian perdata demi hukum", "Pemalsuan hanya dikenai sanksi STP 100% tanpa pidana penjara"],
         "Tidak bermeterai tidak membatalkan keabsahan perdata kontrak (cukup pemeteraian kemudian jika dijadikan bukti di pengadilan), sedangkan memalsukan/mengedarkan meterai palsu adalah tindak pidana Pasal 24–25 UU 10/2020 jo. UU 1/2026."),
        ("Bea Meterai", "B", "kasus", "Klaster 1: Bea Meterai",
         "Seorang nasabah menerbitkan cek sebesar Rp120.000.000 kepada supplier pada 20 Oktober 2026, namun cek tersebut baru diserahkan pada 2 November 2026 dan dicairkan pada 5 November 2026. Kapan saat terutang Bea Meterai cek tersebut?",
         "Pada 20 Oktober 2026 saat cek selesai dibuat",
         ["Pada 2 November 2026 saat cek diserahkan kepada supplier", "Pada 5 November 2026 saat cek dicairkan di bank", "Pada akhir Oktober 2026 saat tutup buku"],
         "Surat berharga (cek dan bilyet giro) terutang Bea Meterai pada saat selesai dibuat dan ditanggung oleh pihak penerbit (Pasal 8 & 9 UU 10/2020)."),
        ("Bea Meterai", "A", "konsep", "",
         "Selain menempelkan meterai tempel atau membubuhkan e-Meterai, cara pelunasan Bea Meterai yang sah apabila dokumen yang terutang jumlahnya sangat banyak atau dilakukan pemeteraian kemudian adalah...",
         "Menyetor dengan Surat Setoran Pajak (SSP / kode billing) atau menggunakan meterai dalam bentuk lain (teraan digital/komputerisasi) dengan izin DJP",
         ["Mencantumkan pernyataan tertulis 'Bea Meterai Lunas' di bawah tanda tangan tanpa izin", "Menyerahkan fotokopi meterai tempel yang sudah dicap perusahaan", "Mengakumulasikannya pada SPT Tahunan PPh Badan"],
         "Pasal 12–15 UU 10/2020 dan PMK 78/2024 mengatur pembayaran Bea Meterai melalui meterai tempel, e-Meterai, meterai dalam bentuk lain (teraan/percetakan/komputerisasi berizin), atau SSP."),

        # --- KUP, PPSP & PENGADILAN PAJAK (26 authored) ---
        ("KUP, PPSP & Pengadilan Pajak", "A", "konsep", "",
         "Di era sistem Coretax (PMK 112/2022 s.t.d.d. PMK 136/2023 dan PMK 81/2024), bagaimana format identitas perpajakan untuk Wajib Pajak Badan, Orang Pribadi penduduk, dan kantor cabang usaha?",
         "OP penduduk memakai NIK (16 digit), Badan memakai NPWP 16 digit, dan cabang diberi NITKU (Nomor Identitas Tempat Kegiatan Usaha)",
         ["Semua wajib pajak termasuk cabang tetap diberi NPWP 15 digit terpisah", "Cabang wajib memiliki NPWP 16 digit sendiri berbeda dari pusat", "NIK hanya digunakan oleh pegawai tetap, sedangkan usahawan memakai NPWP 15 digit"],
         "Dalam sistem Coretax, NIK berfungsi sebagai NPWP OP penduduk, WP Badan/Instansi/OP non-penduduk memakai NPWP 16 digit, dan cabang usaha diberi NITKU (PMK 81/2024)."),
        ("KUP, PPSP & Pengadilan Pajak", "A", "jebakan", "",
         "PT Sentosa (tahun buku Januari–Desember) baru melampaui peredaran bruto Rp4,8 miliar pada 18 September 2026. Berdasarkan PMK 164/2023, paling lambat kapan PT Sentosa wajib melaporkan usahanya untuk dikukuhkan sebagai PKP?",
         "31 Desember 2026 (paling lambat akhir tahun buku saat batas Rp4,8 miliar terlampaui)",
         ["31 Oktober 2026 (akhir bulan berikutnya setelah omzet melewati Rp4,8 miliar)", "30 September 2026 (akhir bulan saat batas terlampaui)", "30 April 2027 (bersamaan dengan SPT Tahunan Badan)"],
         "PMK 164/2023 mengubah batas waktu wajib lapor PKP dari akhir bulan berikutnya menjadi paling lambat akhir tahun buku saat omzet > Rp4,8 miliar (pengusaha dapat memilih dikukuhkan lebih awal)."),
        ("KUP, PPSP & Pengadilan Pajak", "A", "konsep", "",
         "Berdasarkan PER-3/PJ/2026, siapakah Wajib Pajak Orang Pribadi yang dikecualikan dari kewajiban menyampaikan SPT Tahunan PPh?",
         "Orang pribadi usahawan/pekerja bebas dengan penghasilan neto tidak melebihi PTKP, serta karyawan dari satu pemberi kerja dengan penghasilan neto tidak melebihi PTKP",
         ["Semua wajib pajak orang pribadi yang berpenghasilan di bawah Rp60.000.000 setahun", "Karyawan yang bekerja pada dua pemberi kerja dengan total neto di bawah PTKP", "Seluruh wajib pajak yang telah dipotong PPh 21 oleh pemberi kerja tanpa memandang jumlah pemberi kerja"],
         "PER-3/PJ/2026 mempertegas pengecualian lapor SPT OP hanya bagi usahawan/pekerja bebas <= PTKP dan karyawan SATU pemberi kerja <= PTKP."),
        ("KUP, PPSP & Pengadilan Pajak", "A", "konsep", "Klaster 2: Angka Kunci KUP",
         "Dalam PMK 15/2025 tentang Pemeriksaan Pajak, berapa jangka waktu pengujian untuk masing-masing jenis pemeriksaan: Lengkap, Terfokus, Spesifik, dan Spesifik Data Konkret?",
         "Lengkap 5 bulan, Terfokus 3 bulan, Spesifik 1 bulan, dan Data Konkret 10 hari kerja",
         ["Lengkap 6 bulan, Terfokus 4 bulan, Spesifik 2 bulan, dan Data Konkret 14 hari kerja", "Lengkap 4 bulan, Terfokus 3 bulan, Spesifik 1 bulan, dan Data Konkret 5 hari kerja", "Lengkap 12 bulan, Terfokus 6 bulan, Spesifik 3 bulan, dan Data Konkret 1 bulan"],
         "PMK 15/2025 menetapkan jangka waktu pengujian: Lengkap 5 bulan, Terfokus 3 bulan, Spesifik 1 bulan, dan pemeriksaan spesifik data konkret 10 hari kerja."),
        ("KUP, PPSP & Pengadilan Pajak", "A", "jebakan", "Klaster 2: Angka Kunci KUP",
         "Wajib Pajak menerima SPHP pada hari Senin tanggal 5 Oktober 2026. Berdasarkan PMK 15/2025, paling lambat berapa lama Wajib Pajak harus menyampaikan tanggapan tertulis atas SPHP (tanpa perpanjangan)?",
         "5 hari kerja sejak SPHP diterima",
         ["7 hari kerja sejak SPHP diterima dan dapat diperpanjang 3 hari kerja", "14 hari kalender sejak SPHP diterima", "30 hari kalender sejak SPHP diterima"],
         "PMK 15/2025 mempersingkat batas waktu tanggapan tertulis SPHP menjadi 5 hari kerja sejak SPHP diterima (aturan lama PMK 17/2013 adalah 7 hari kerja)."),
        ("KUP, PPSP & Pengadilan Pajak", "A", "konsep", "",
         "Apabila terhadap suatu Surat Ketetapan Pajak Kurang Bayar (SKPKB) Wajib Pajak menemukan kesalahan tulis atau hitung oleh DJP (bukan sengketa materi penafsiran hukum), upaya koreksi administratif yang dapat ditempuh adalah...",
         "Permohonan Pembetulan Pasal 16 UU KUP (diputus paling lama 6 bulan sejak permohonan diterima)",
         ["Pengajuan Keberatan Pasal 25 UU KUP dengan syarat membayar 50% terlebih dahulu", "Pengajuan Banding langsung ke Pengadilan Pajak dalam 14 hari", "Permohonan Pengurangan Sanksi Pasal 36 ayat (1) huruf a saja"],
         "Kesalahan tulis, kesalahan hitung, atau kekeliruan penerapan ketentuan tertentu dalam SKP/STP diselesaikan melalui Permohonan Pembetulan Pasal 16 UU KUP, yang wajib diputus DJP paling lama 6 bulan."),
        ("KUP, PPSP & Pengadilan Pajak", "A", "konsep", "",
         "Berapa lama jangka waktu penyelesaian permohonan Pengurangan atau Penghapusan Sanksi Administrasi maupun Pembatalan SKP yang tidak benar menurut Pasal 36 UU KUP, dan apa akibat jika DJP melewati batas waktu tersebut?",
         "Paling lama 6 bulan sejak permohonan diterima; jika lewat dianggap dikabulkan",
         ["Paling lama 12 bulan sejak permohonan diterima; jika lewat dianggap ditolak", "Paling lama 3 bulan; jika lewat Wajib Pajak mengajukan banding", "Paling lama 6 bulan; jika lewat dianggap ditolak sehingga harus digugat"],
         "Permohonan Pasal 36 UU KUP wajib diputus dalam jangka waktu paling lama 6 bulan; apabila lewat dan belum ada keputusan, permohonan dianggap dikabulkan."),
        ("KUP, PPSP & Pengadilan Pajak", "A", "konsep", "",
         "Dalam pelaksanaan penagihan pajak aktif (UU PPSP), barang milik penanggung pajak manakah yang DIKECUALIKAN dari penyitaan?",
         "Pakaian, tempat tidur beserta perlengkapannya, persediaan makan 1 bulan, perlengkapan penyandang cacat, dan alat kerja sederhana",
         ["Seluruh kendaraan bermotor dan saldo rekening bank atas nama pribadi", "Semua barang yang nilai jualnya di bawah Rp50.000.000", "Rumah tinggal pribadi meskipun memiliki nilai tinggi"],
         "Pasal 15 UU PPSP mengecualikan barang kebutuhan pokok tertentu (pakaian, tempat tidur, persediaan makan 1 bulan, perlengkapan dinas/cacat, alat kerja sederhana) dari penyitaan."),
        ("KUP, PPSP & Pengadilan Pajak", "A", "kasus", "",
         "Penanggung pajak terindikasi kuat akan memindahtangankan seluruh aset dan melarikan diri ke luar negeri sebelum jatuh tempo pelunasan SKPKB berakhir. Langkah penagihan apa yang berwenang dilakukan Jurusita Pajak menurut UU PPSP?",
         "Melakukan penagihan seketika dan sekaligus serta menerbitkan Surat Paksa tanpa menunggu Surat Teguran",
         ["Menunggu jatuh tempo 1 bulan selesai baru menerbitkan Surat Teguran 7 hari", "Mengajukan izin penyitaan ke Pengadilan Negeri setempat terlebih dahulu", "Hanya dapat melakukan pencegahan setelah lelang gagal dilaksanakan"],
         "Sesuai Pasal 20 UU KUP & UU PPSP, apabila terdapat indikasi aset akan dialihkan/kabur/bubar/pailit, Jurusita berwenang melakukan penagihan seketika & sekaligus serta langsung menerbitkan Surat Paksa tanpa Surat Teguran."),
        ("KUP, PPSP & Pengadilan Pajak", "A", "konsep", "",
         "Syarat agar DJP dapat melakukan pencegahan bepergian ke luar negeri dan penyanderaan (gijzeling) terhadap penanggung pajak menurut UU PPSP adalah...",
         "Utang pajak paling sedikit Rp100.000.000 dan diragukan itikad baiknya dalam melunasi utang pajak",
         ["Utang pajak paling sedikit Rp50.000.000 dan telah lewat 1 bulan sejak jatuh tempo", "Utang pajak minimal Rp500.000.000 dan harus mendapat putusan pidana pengadilan", "Dapat dilakukan untuk utang pajak berapa pun apabila Surat Teguran diabaikan"],
         "Pencegahan dan penyanderaan (gijzeling) mensyaratkan utang pajak sekurang-kurangnya Rp100 juta dan diragukan itikad baiknya (penyanderaan maks. 6 bulan + perpanjangan 6 bulan dengan izin tertulis Menkeu/Gubernur)."),
        ("KUP, PPSP & Pengadilan Pajak", "B", "konsep", "",
         "Dalam urutan hak mendahulu negara atas barang milik penanggung pajak (Pasal 21 UU KUP), biaya manakah yang kedudukannya LEBIH TINGGI daripada tagihan utang pajak negara?",
         "Biaya perkara karena penghukuman untuk melelang barang, biaya menyelamatkan barang, serta biaya perkara pelelangan dan penyelesaian warisan",
         ["Tagihan kredit perbankan yang diikat dengan hak tanggungan", "Utang dagang kepada supplier utama yang telah jatuh tempo lebih dulu", "Tagihan dividen pemegang saham preferen"],
         "Pasal 21 UU KUP menempatkan hak mendahulu negara di atas semua kreditur lain KECUALI 3 biaya khusus tersebut (dan hak mendahulu hilang setelah 5 tahun)."),
        ("KUP, PPSP & Pengadilan Pajak", "A", "konsep", "",
         "Siapa saja yang bertanggung jawab secara pribadi dan/atau renteng atas pembayaran utang pajak badan apabila perusahaan pailit atau dibubarkan menurut Pasal 32 UU KUP?",
         "Wakil wajib pajak (pengurus/direksi, kurator, likuidator), kecuali dapat membuktikan secara nyata tidak mungkin dimintai pertanggungjawaban",
         ["Hanya staf pajak/akuntansi yang menandatangani faktur pajak", "Seluruh pemegang saham minoritas publik tanpa kecuali", "Wakil wajib pajak hanya bertanggung jawab jika ada putusan pidana"],
         "Pasal 32 ayat (2) UU KUP menetapkan wakil wajib pajak bertanggung jawab secara pribadi dan/atau renteng atas pajak terutang badan, kecuali dapat membuktikan ketidakmungkinan pertanggungjawabannya."),
        ("KUP, PPSP & Pengadilan Pajak", "A", "konsep", "",
         "Dalam proses pengajuan keberatan (Pasal 25 UU KUP), sejak kapan tanggal mulai penghitungan jangka waktu 3 bulan pengajuan keberatan oleh Wajib Pajak?",
         "Sejak tanggal Surat Ketetapan Pajak dikirim (atau tanggal pemotongan/pemungutan oleh pihak ketiga)",
         ["Sejak tanggal wajib pajak membaca Surat Ketetapan Pajak di portal Coretax", "Sejak berakhirnya Tahun Pajak yang diperiksa", "Sejak Surat Pemberitahuan Hasil Pemeriksaan (SPHP) ditandatangani"],
         "Pasal 25 ayat (3) UU KUP: keberatan diajukan dalam jangka waktu 3 bulan sejak tanggal dikirim surat ketetapan pajak (kecuali keadaan di luar kekuasaan wajib pajak)."),
        ("KUP, PPSP & Pengadilan Pajak", "A", "jebakan", "",
         "Pada Tahun Pajak 2026, Tuan Andi mendapat pembetulan SPT dengan sanksi bunga Pasal 8 ayat (2a) UU KUP yang mulai dihitung dari 1 Mei 2026 dan dilunasi pada 10 Agustus 2026. Jika tarif bunga KMK bulan Mei 2026 adalah 1,01% dan Agustus 2026 adalah 1,05%, tarif KMK bulan mana yang dipakai?",
         "Tarif bunga KMK bulan Mei 2026 (1,01%) karena menggunakan tarif pada saat dimulainya penghitungan sanksi",
         ["Tarif bunga KMK bulan Agustus 2026 (1,05%) saat pelunasan dilakukan", "Rata-rata tarif KMK dari bulan Mei hingga Agustus 2026", "Dihitung progresif menggunakan tarif KMK masing-masing bulan berjalan"],
         "Sesuai UU HPP (Pasal 8/9/13 UU KUP), tarif bunga per bulan yang berlaku adalah tarif yang ditetapkan Menteri Keuangan pada saat DIMULAINYA penghitungan sanksi, bukan saat pelunasan."),
        ("KUP, PPSP & Pengadilan Pajak", "A", "konsep", "",
         "Manakah pernyataan yang tepat mengenai syarat pengajuan banding ke Pengadilan Pajak menurut UU KUP dan UU Pengadilan Pajak?",
         "Diajukan dalam 3 bulan sejak SK Keberatan diterima, terhadap 1 keputusan untuk 1 surat banding, dengan Bahasa Indonesia; tidak disyaratkan lagi melunasi 50% sebelum banding",
         ["Wajib melunasi minimal 50% pajak yang disengketakan sebelum berkas banding didaftarkan", "Batas pengajuan banding adalah 30 hari kalender sejak SK Keberatan diterbitkan", "Satu surat banding boleh menggabungkan 3 SK Keberatan untuk efisiensi"],
         "Sejak UU HPP, syarat melunasi 50% untuk mengajukan banding telah dihapus (cukup melunasi jumlah yang disetujui dalam pembahasan akhir pemeriksaan). Banding tetap 3 bulan dan 1 keputusan = 1 surat banding."),
        ("KUP, PPSP & Pengadilan Pajak", "A", "konsep", "Klaster 2: Angka Kunci KUP",
         "Berdasarkan PMK 28/2026 (berlaku mulai 1 Mei 2026), berapa batas maksimal nilai lebih bayar untuk permohonan pengembalian pendahuluan Pasal 17D UU KUP bagi Wajib Pajak Orang Pribadi usahawan, Badan (selain kriteria tertentu), dan PKP berisiko rendah?",
         "OP usaha maks. Rp100 juta; Badan (omzet s.d. Rp50 M) maks. Rp1 miliar; PKP PPN maks. Rp1 miliar dengan penyerahan s.d. Rp4,2 miliar",
         ["OP usaha maks. Rp100 juta; Badan maks. Rp1 miliar; PKP PPN maks. Rp5 miliar", "OP usaha maks. Rp50 juta; Badan maks. Rp500 juta; PKP PPN maks. Rp1 miliar", "Seluruh kategori wajib pajak seragam maksimal Rp1 miliar"],
         "PMK 28/2026 menyesuaikan batas Pasal 17D: OP usahawan Rp100 juta (SKPPKP 15 HK), Badan omzet <=Rp50 M maks Rp1 miliar (1 bulan), dan PPN maks lebih bayar Rp1 miliar dengan jumlah penyerahan <=Rp4,2 miliar (1 bulan)."),
        ("KUP, PPSP & Pengadilan Pajak", "A", "konsep", "",
         "Berapa lama jangka waktu penyelesaian restitusi normal melalui pemeriksaan (Pasal 17B UU KUP) apabila permohonan pengembalian kelebihan pembayaran pajak tidak memenuhi syarat pengembalian pendahuluan?",
         "Paling lama 12 bulan sejak surat permohonan diterima secara lengkap",
         ["Paling lama 6 bulan sejak surat permohonan diterima", "Paling lama 3 bulan sejak surat permohonan diterima", "Paling lama 1 bulan sejak SP2 pemeriksaan diterbitkan"],
         "Pasal 17B UU KUP menetapkan batas waktu penerbitan SKP atas permohonan restitusi normal paling lama 12 bulan; bila terlampaui, permohonan dianggap dikabulkan dan SKPLB terbit paling lambat 1 bulan setelahnya."),
        ("KUP, PPSP & Pengadilan Pajak", "B", "kasus", "",
         "Dalam hasil restitusi pendahuluan Pasal 17C/17D UU KUP (yang telah terbit SKPPKP), di kemudian hari DJP melakukan pemeriksaan dan menerbitkan SKPKB karena ternyata ditemukan kekurangan pajak. Sanksi apa yang dikenakan atas kekurangan pajak tersebut?",
         "Sanksi kenaikan 100% dari jumlah kekurangan pembayaran pajak",
         ["Sanksi kenaikan 75% dari jumlah kekurangan pajak", "Sanksi bunga KMK + 5% per bulan maksimal 24 bulan", "Denda administrasi Rp1.000.000 tanpa sanksi bunga"],
         "Pasal 17C ayat (5) dan 17D ayat (5) UU KUP menetapkan sanksi kenaikan 100% apabila setelah pengembalian pendahuluan ternyata diterbitkan SKPKB hasil pemeriksaan."),
        ("KUP, PPSP & Pengadilan Pajak", "A", "konsep", "",
         "Bagaimana perlakuan terhadap tindak pidana perpajakan berupa kealpaan (Pasal 38 UU KUP) vs kesengajaan (Pasal 39 UU KUP) vs faktur pajak fiktif/tidak berdasarkan transaksi sebenarnya (Pasal 39A) saat penghentian penyidikan Pasal 44B?",
         "Wajib melunasi pokok pajak ditambah sanksi denda: 1x untuk Pasal 38, 3x untuk Pasal 39, dan 4x untuk Pasal 39A",
         ["Denda seragam sebesar 3x dari kerugian pendapatan negara untuk seluruh pasal", "Pasal 38 denda 50%, Pasal 39 denda 100%, dan Pasal 39A tidak dapat dihentikan", "Pokok pajak ditambah denda 150% melalui mekanisme Pasal 8 ayat (3)"],
         "Pasal 44B UU KUP (setelah UU HPP) menetapkan denda penghentian penyidikan atas permintaan Menteri Keuangan kepada Jaksa Agung: 1x (Pasal 38), 3x (Pasal 39), dan 4x (Pasal 39A)."),
        ("KUP, PPSP & Pengadilan Pajak", "A", "konsep", "",
         "Berdasarkan PMK 44/2026 tentang Kuasa Wajib Pajak, pihak manakah yang tetap boleh bertindak sebagai kuasa wajib pajak tanpa harus memiliki sertifikat konsultan pajak atau SKT kompetensi khusus?",
         "Karyawan tetap Wajib Pajak yang bersangkutan atau suami/istri dan keluarga sedarah/semenda sampai derajat kedua",
         ["Semua lulusan S1 Akuntansi dari perguruan tinggi terakreditasi", "Pengacara yang tidak memiliki sertifikat brevet tanpa syarat", "Rekanan kantor akuntan publik secara otomatis tanpa surat kuasa"],
         "PMK 44/2026 mengecualikan karyawan Wajib Pajak serta suami/istri dan keluarga sedarah/semenda sampai derajat kedua dari syarat kompetensi konsultan/SKT; sementara pemegang brevet/D-III perpajakan mendapat masa transisi hingga 31 Desember 2026."),
        ("KUP, PPSP & Pengadilan Pajak", "B", "konsep", "",
         "Sejak berlakunya UU 1/2026 tentang Penyesuaian Pidana pada 2 Januari 2026, perubahan penting apa yang terjadi pada rumusan sanksi pidana di UU KUP?",
         "Pidana minimum penjara dihapus, pidana kurungan diganti pidana denda, dan kumulasi 'penjara dan denda' diubah menjadi 'penjara dan/atau denda'",
         ["Seluruh tindak pidana pajak diubah menjadi sanksi administratif saja", "Denda kelipatan 2x sampai 4x pada Pasal 39 dan 39A dihapus", "Daluwarsa penuntutan pidana diubah menjadi 5 tahun"],
         "UU 1/2026 menyelaraskan UU sektoral dengan KUHP baru: menghapus ancaman minimum, mengganti kurungan menjadi denda, dan mengubah rumusan menjadi 'dan/atau', tanpa mengubah kelipatan denda pajak dan daluwarsa 10 tahun."),
        ("KUP, PPSP & Pengadilan Pajak", "A", "kasus", "",
         "PT Harmoni membetulkan SPT Masa PPN yang menimbulkan tambahan kurang bayar, namun pada saat yang sama KPP baru saja menyampaikan Surat Pemberitahuan Pemeriksaan Lapangan kepada PT Harmoni. Apakah pembetulan SPT tersebut masih sah?",
         "Tidak sah, karena pembetulan SPT sendiri hanya dapat dilakukan sepanjang DJP belum melakukan tindakan pemeriksaan (atau bukti permulaan)",
         ["Sah sepanjang dilakukan sebelum SPHP diterbitkan", "Sah apabila disertai pembayaran denda 100%", "Sah khusus untuk SPT Masa PPN, sedangkan SPT Tahunan dilarang"],
         "Pasal 8 ayat (1) UU KUP: Wajib Pajak dapat membetulkan SPT dengan kemauan sendiri sepanjang Dirjen Pajak belum melakukan tindakan pemeriksaan (setelah pemeriksaan dimulai, yang tersedia adalah pengungkapan ketidakbenaran Pasal 8 ayat (4))."),
        ("KUP, PPSP & Pengadilan Pajak", "A", "kasus", "",
         "Dalam pemeriksaan yang sedang berlangsung dan belum terbit SKP, PT Karya mengungkapkan ketidakbenaran pengisian SPT secara sukarela disertai pelunasan kekurangan pajak (Pasal 8 ayat (4) & (5) UU KUP). Sanksi apa yang berlaku?",
         "Sanksi bunga bulanan dengan uplift factor +10% ((acuan KMK + 10%) / 12, maks. 24 bulan) melalui penagihan atau perhitungan akhir",
         ["Sanksi denda 100% dari pajak kurang dibayar", "Sanksi bunga +5% sama seperti pembetulan SPT sebelum pemeriksaan", "Sanksi kenaikan 75% sama seperti SKPKB"],
         "Pengungkapan ketidakbenaran saat pemeriksaan (sebelum SPHP/SKP) menurut Pasal 8 ayat (5) UU KUP dikenai sanksi bunga bulanan KMK + 10% (berbeda dengan Bukper yang denda 100%)."),
        ("KUP, PPSP & Pengadilan Pajak", "A", "konsep", "",
         "Peninjauan Kembali (PK) atas putusan Pengadilan Pajak diajukan ke Mahkamah Agung. Apakah pengajuan PK menunda atau menghentikan pelaksanaan putusan Pengadilan Pajak?",
         "Tidak; putusan Pengadilan Pajak bersifat final dan langsung dapat dilaksanakan meskipun diajukan PK",
         ["Ya, pelaksanaan putusan otomatis tertunda sampai putusan MA keluar", "Ya, apabila Wajib Pajak menyerahkan bank garansi 100%", "Ya, khusus untuk sengketa dengan nilai di atas Rp1 miliar"],
         "Sesuai UU Pengadilan Pajak, pengajuan Peninjauan Kembali (PK) ke Mahkamah Agung tidak menangguhkan atau menghentikan pelaksanaan putusan Pengadilan Pajak."),
        ("KUP, PPSP & Pengadilan Pajak", "B", "konsep", "",
         "Berdasarkan Pasal 28 UU KUP, dokumen pembukuan Wajib Pajak yang diizinkan diselenggarakan dengan bahasa asing dan mata uang selain Rupiah (misalnya Bahasa Inggris dan Dolar AS) berlaku bagi...",
         "Wajib Pajak tertentu (seperti PMA, Kontrak Karya, KKS Migas, BUT, dan emiten luar negeri) setelah mendapat izin Menteri Keuangan atau pemberitahuan sesuai PMK",
         ["Setiap Wajib Pajak Badan yang memiliki transaksi ekspor minimal 10%", "Hanya perusahaan yang seluruh pemegang sahamnya WNA tanpa perlu izin", "Semua Wajib Pajak di kawasan berikat secara otomatis tanpa pemberitahuan"],
         "Pasal 28 ayat (8) UU KUP: pembukuan dalam bahasa asing dan mata uang selain Rupiah hanya bagi WP tertentu (PMA, Kontrak Karya, KKS, BUT, dll.) sesuai ketentuan Menteri Keuangan."),
        ("KUP, PPSP & Pengadilan Pajak", "A", "jebakan", "",
         "DJP menerbitkan Surat Tagihan Pajak (STP) pada 10 Oktober 2026 atas denda keterlambatan pelaporan SPT. Kapan batas jatuh tempo pelunasan STP tersebut, dan berapa lama daluwarsa penagihannya?",
         "Jatuh tempo pelunasan 1 bulan sejak diterbitkan; daluwarsa penagihan 5 tahun sejak penerbitan STP",
         ["Jatuh tempo 14 hari sejak diterima; daluwarsa penagihan 5 tahun", "Jatuh tempo 1 bulan sejak diterima; daluwarsa penagihan 10 tahun", "Jatuh tempo akhir bulan Oktober 2026; daluwarsa penagihan 5 tahun"],
         "Pasal 9 ayat (3) & Pasal 22 UU KUP: STP, SKPKB, dan SKPKBT harus dilunasi dalam 1 bulan sejak diterbitkan, dan hak untuk melakukan penagihan pajak daluwarsa setelah 5 tahun sejak penerbitan ketetapan."),

        # --- PBB-P5L (12 authored) ---
        ("PBB-P5L", "B", "konsep", "",
         "Sektor manakah yang kewenangan pemungutannya tetap berada di pemerintah pusat (DJP) dengan sebutan PBB-P5L, bukan diserahkan kepada pemerintah daerah (PBB-P2)?",
         "Perkebunan, Perhutanan, Pertambangan (Migas, Panas Bumi, Minerba), serta Sektor Lainnya (perairan, jaringan kabel/pipa di laut)",
         ["Perumahan komersial, hotel berbintang, dan kawasan industri perkotaan", "Tanah pertanian pangan milik perorangan dan gedung perkantoran", "Apartemen mewah, mal, dan perkebunan rakyat non-HGU di bawah 1 hektare"],
         "Berdasarkan UU HKPD dan UU PBB, PBB-P2 (pedesaan & perkotaan) dipungut Pemda, sedangkan PBB-P5L (Perkebunan, Perhutanan, Pertambangan, dan Sektor Lainnya) dipungut DJP."),
        ("PBB-P5L", "B", "konsep", "",
         "Kapan saat yang menentukan keadaan objek PBB-P5L untuk pengenaan satu tahun pajak berjalan?",
         "Keadaan objek pajak pada tanggal 1 Januari tahun pajak yang bersangkutan",
         ["Keadaan objek pajak pada akhir tahun (31 Desember)", "Tanggal diterbitkannya SPPT oleh Kepala KPP", "Tanggal pembayaran PBB dilakukan oleh wajib pajak"],
         "Pasal 8 ayat (2) UU PBB menetapkan bahwa saat yang menentukan pajak terutang adalah keadaan objek pajak pada tanggal 1 Januari."),
        ("PBB-P5L", "B", "kasus", "",
         "Sebuah perusahaan perikanan budidaya laut di luar wilayah kewenangan Pemda yang termasuk PBB Sektor Lainnya memiliki NJOP total Rp850.000.000. Berapa persentase NJKP yang diterapkan atas objek tersebut?",
         "20%, karena untuk sektor lainnya dengan NJOP di bawah Rp1.000.000.000 ditetapkan NJKP 20%",
         ["40%, sama dengan sektor perkebunan dan pertambangan tanpa batas nilai", "10%, khusus untuk sektor perairan laut", "100%, karena tidak diberikan pengurangan NJKP"],
         "Sesuai PP 25/2002, NJKP ditetapkan 40% untuk perkebunan, perhutanan, pertambangan, serta sektor lainnya dengan NJOP >= Rp1 miliar; dan 20% untuk sektor lainnya dengan NJOP < Rp1 miliar."),
        ("PBB-P5L", "B", "konsep", "Klaster 3: PBB-P5L",
         "Wajib Pajak menerima SPPT PBB-P5L tahun 2026 namun merasa luas areal produktif dalam SPPT lebih besar daripada data izin konsesinya, sehingga ingin mengajukan Keberatan PBB. Berapa batas waktu pengajuan keberatan dan berapa batas waktu keputusan DJP?",
         "Diajukan paling lama 3 bulan sejak tanggal diterimanya SPPT/SKP; diputus paling lama 12 bulan sejak surat keberatan diterima",
         ["Diajukan paling lama 1 bulan sejak SPPT diterima; diputus dalam 6 bulan", "Diajukan paling lama 6 bulan sejak SPPT diterima; diputus dalam 12 bulan", "Diajukan paling lama 3 bulan; diputus paling lama 4 bulan"],
         "Pasal 15–16 UU PBB: keberatan PBB diajukan dalam jangka waktu 3 bulan sejak diterima (kecuali force majeure) dan DJP memutus paling lama 12 bulan."),
        ("PBB-P5L", "B", "jebakan", "Klaster 3: PBB-P5L",
         "Apakah pengajuan permohonan Keberatan atas SPPT PBB-P5L menunda kewajiban pembayaran PBB terutang pada saat jatuh tempo 6 bulan?",
         "Tidak menunda kewajiban membayar pajak dan pelaksanaan penagihan PBB",
         ["Ya, pembayaran PBB tertunda otomatis sampai SK Keberatan diterbitkan", "Ya, wajib pajak hanya wajib membayar 50% terlebih dahulu", "Tidak menunda, tetapi apabila ditolak wajib pajak dikenai denda keberatan 30%"],
         "Pasal 15 ayat (5) UU PBB menegaskan pengajuan keberatan tidak menunda kewajiban membayar pajak, dan UU PBB tidak mengenakan denda 30%/60% atas penolakan keberatan/banding."),
        ("PBB-P5L", "B", "konsep", "",
         "Selain jalur Keberatan (Pasal 15 UU PBB), upaya hukum administratif lain apa yang tersedia bagi Wajib Pajak PBB-P5L berdasarkan Pasal 19–20 UU PBB dan PMK 129/2023?",
         "Pengurangan PBB (PMK 129/2023), serta pembetulan SPPT/SKP/STP dan pengurangan/penghapusan sanksi administrasi atau pembatalan ketetapan PBB tidak benar",
         ["Pengajuan permohonan Tax Holiday PBB selama 10 tahun", "Mengajukan gugatan langsung ke Pengadilan Negeri setempat", "Kompensasi PBB dengan lebih bayar PPh Badan pada SPT 1771"],
         "UU PBB dan PMK 129/2023 menyediakan pengurangan PBB (kondisi tertentu maks. 75%, bencana alam maks. 100%) serta pembetulan/pengurangan sanksi/pembatalan ketetapan."),
        ("PBB-P5L", "B", "kasus", "",
         "PT Hutan Lestari memperoleh keringanan/pengurangan PBB-P5L sebesar 50% berdasarkan PMK 129/2023. Atas permohonan pengurangan tersebut, berapa lama batas waktu DJP menerbitkan keputusan sejak permohonan lengkap diterima?",
         "Paling lama 4 bulan sejak tanggal permohonan diterima; bila lewat tanpa keputusan maka permohonan dianggap dikabulkan",
         ["Paling lama 6 bulan; bila lewat dianggap ditolak", "Paling lama 12 bulan; bila lewat dianggap dikabulkan", "Paling lama 3 bulan; bila lewat dianggap ditolak"],
         "Berdasarkan PMK 129/2023, permohonan pengurangan PBB-P5L diputus paling lama 4 bulan sejak permohonan diterima lengkap, dan apabila lewat waktu dianggap dikabulkan."),
        ("PBB-P5L", "B", "konsep", "",
         "Untuk keperluan penetapan NJOP, dalam sektor PBB-P5L seperti perkebunan dan pertambangan, komponen apa saja yang dapat menentukan besarnya NJOP bumi selain nilai tanah dasar?",
         "Standar investasi tanaman (untuk perkebunan) atau nilai hasil produksi/kapitalisasi bersih tambang serta areal belum/tidak produktif sesuai peraturan DJP",
         ["Hanya harga pasar tanah kosong menurut NJOP Pemda PBB-P2", "Total nilai kapitalisasi saham perusahaan di bursa efek", "Nilai perolehan seluruh kendaraan operasional perusahaan tambang"],
         "Dalam PBB-P5L (PER-48/PJ/2015 dan aturan turunannya), NJOP bumi mencakup tanah dan pengembangan spesifik sektor seperti Standar Investasi Tanaman (SIT) pada perkebunan dan kapitalisasi hasil produksi pada pertambangan/migas."),
        ("PBB-P5L", "B", "konsep", "",
         "Apabila wajib pajak terlambat melunasi SPPT PBB-P5L melewati jatuh tempo 6 bulan, sanksi administrasi apa yang dikenakan dalam STP PBB menurut Pasal 11 ayat (3) UU PBB?",
         "Denda administrasi sebesar 2% per bulan dari jumlah pajak yang belum/kurang dibayar, untuk jangka waktu paling lama 24 bulan",
         ["Bunga mengambang sesuai suku bunga acuan KMK + 5% per bulan", "Denda tetap Rp1.000.000 per SPPT tanpa batas bulan", "Kenaikan 75% dari pokok PBB terutang"],
         "UU PBB Pasal 11 ayat (3) tetap mengenakan denda administrasi 2% per bulan (bagian bulan dihitung penuh 1 bulan) untuk paling lama 24 bulan."),
        ("PBB-P5L", "B", "konsep", "",
         "Dalam kasus PBB-P5L terdapat tunggakan pajak dari penyewa atau pemegang izin konsesi lama, siapakah yang menjadi Subjek Pajak PBB menurut Pasal 4 UU PBB?",
         "Orang atau badan yang secara nyata mempunyai hak atas bumi, memperoleh manfaat atas bumi, dan/atau memiliki, menguasai, dan/atau memperoleh manfaat atas bangunan",
         ["Hanya pemilik sertifikat hak milik formal meskipun asetnya dikuasai pihak lain tanpa sewa", "Selalu pihak pembeli dalam transaksi jual beli meski belum ada serah terima manfaat", "Kantor Pelayanan Pajak penerbit SPPT"],
         "Pasal 4 UU PBB menentukan Subjek Pajak berdasarkan hak nyata, penguasaan, atau perolehan manfaat atas bumi dan/atau bangunan; jika belum jelas pemiliknya, DJP dapat menetapkan subjek pajak."),
        ("PBB-P5L", "B", "jebakan", "",
         "Pada November 2026, sebuah perusahaan tambang mengajukan fasilitas pengurangan sanksi administrasi PBB-P5L Pasal 27A PMK 71/2026 atas STP PBB tahun sebelumnya. Apa syarat khusus yang DIHILANGKAN pada fasilitas tersebut hingga 1 Oktober 2028?",
         "Syarat membuktikan adanya kekhilafan wajib pajak atau bukan karena kesalahannya serta syarat bebas tunggakan sebelumnya",
         ["Syarat pembayaran pokok PBB terutang terlebih dahulu", "Syarat pengajuan permohonan secara tertulis/elektronik", "Batasan jangka waktu pengajuan 2 tahun sejak aturan berlaku"],
         "Pasal 27A PMK 118/2024 s.t.d.d. PMK 71/2026 memberi fasilitas pengurangan/penghapusan sanksi PBB-P5L tanpa membuktikan kekhilafan selama 2 tahun sejak 2 Oktober 2026 s.d. 1 Oktober 2028."),
        ("PBB-P5L", "B", "kasus", "",
         "Sebuah perusahaan memiliki tanah perkebunan dengan dua objek terpisah: kebun sawit di Kabupaten A (satu SPPT) dan pabrik pengolahan di Kabupaten B (SPPT berbeda). Berapa kali NJOPTKP diberikan untuk kedua objek tersebut?",
         "Satu kali NJOPTKP (sebesar Rp12.000.000) untuk Wajib Pajak pada objek dengan NJOP terbesar",
         ["Diberikan NJOPTKP Rp12.000.000 untuk setiap SPPT secara terpisah", "Diberikan dua kali karena berbeda kabupaten", "Tidak diberikan NJOPTKP sama sekali untuk Wajib Pajak Badan"],
         "Pasal 3 ayat (3) UU PBB jo. PMK 23/2014: NJOPTKP Rp12.000.000 diberikan untuk setiap Wajib Pajak (bukan per objek/SPPT), dan apabila memiliki beberapa objek, NJOPTKP diberikan hanya untuk satu objek dengan nilai terbesar."),

        # --- PPH OP & PPH 21 (24 authored) ---
        ("PPh OP & PPh 21", "A", "konsep", "",
         "Kapan dimulainya kewajiban pajak subjektif bagi orang pribadi yang lahir di Indonesia vs orang pribadi WNA yang datang ke Indonesia dan berniat bertempat tinggal atau berada lebih dari 183 hari dalam 12 bulan?",
         "Bagi yang lahir di Indonesia dimulai saat dilahirkan; bagi WNA dimulai saat berada di Indonesia atau berniat bertempat tinggal di Indonesia",
         ["Keduanya baru dimulai pada saat mendaftarkan NIK sebagai NPWP", "Bagi WNA dimulai setelah lewat 183 hari terlebih dahulu (hari ke-184)", "Bagi yang lahir di Indonesia dimulai saat berusia 18 tahun atau memiliki penghasilan di atas PTKP"],
         "Pasal 2A UU PPh: kewajiban subjektif OP dalam negeri dimulai saat dilahirkan, berada, atau berniat bertempat tinggal di Indonesia."),
        ("PPh OP & PPh 21", "A", "kasus", "",
         "Tuan Hendro meninggal dunia pada 15 Mei 2026 dengan meninggalkan aset berupa ruko sewaan yang menghasilkan pendapatan sewa setiap bulan dan harta warisan tersebut belum dibagikan kepada ahli warisnya. Bagaimana status perpajakan Warisan Belum Terbagi tersebut?",
         "Merupakan Subjek Pajak Pengganti yang menggantikan posisi almarhum dan tetap memakai NPWP/identitas almarhum sampai warisan terbagi",
         ["Otomatis bukan subjek pajak sehingga penghasilan sewa bebas PPh", "Semua penghasilan langsung dibagi rata ke SPT masing-masing ahli waris sebelum pembagian warisan", "Dikenai tarif PPh Badan 22% sebagai badan usaha baru"],
         "Pasal 2 ayat (1) huruf a angka 2 UU PPh menetapkan Warisan yang Belum Terbagi sebagai satu kesatuan merupakan Subjek Pajak pengganti menggantikan yang berhak."),
        ("PPh OP & PPh 21", "A", "konsep", "",
         "Tuan Anton bekerja di Jakarta, menikah pada tanggal 5 Februari 2026, dan anak pertamanya lahir pada 20 Maret 2026. Untuk Tahun Pajak 2026, berapakah status PTKP Tuan Anton?",
         "TK/0 (karena keadaan penentuan PTKP adalah per awal tahun pajak, yaitu 1 Januari 2026)",
         ["K/1 (mengikuti kondisi akhir tahun 31 Desember 2026)", "K/0 (pernikahan langsung diperhitungkan di tahun berjalan)", "TK/1 (anak kandung langsung menambah tanggungan di tahun kelahiran)"],
         "Pasal 7 ayat (2) UU PPh menegaskan penerapan PTKP ditentukan oleh keadaan Wajib Pajak pada awal tahun pajak atau awal bagian tahun pajak (1 Januari 2026 masih lajang = TK/0)."),
        ("PPh OP & PPh 21", "A", "konsep", "Klaster 4: PPh OP (PH & Final 0,5%)",
         "Dalam keluarga, seorang istri memiliki usaha butik sendiri dan tidak pernah membuat perjanjian Pisah Harta (PH) maupun Memilih Terpisah (MT). Bagaimana pelaporan penghasilan dan kewajiban NPWP istri tersebut?",
         "Penghasilan istri digabungkan dengan penghasilan suami dalam satu SPT Tahunan suami (status K/I/...), tanpa perlu NPWP terpisah bagi istri",
         ["Istri wajib mendaftarkan NPWP sendiri secara terpisah tanpa perjanjian PH/MT", "Usaha butik istri dianggap final dan tidak perlu dilaporkan di SPT suami", "Suami dan istri sama-sama menggunakan status TK/0 pada SPT masing-masing"],
         "Sistem perpajakan Indonesia menempatkan keluarga sebagai satu kesatuan ekonomis (Pasal 8 UU PPh): usaha istri tanpa PH/MT digabung dengan penghasilan suami memakai status PTKP K/I/... dalam SPT suami."),
        ("PPh OP & PPh 21", "A", "jebakan", "",
         "Tuan Dodi (investor orang pribadi) menerima pembagian dividen dari PT TBK dalam negeri pada tahun 2026 sebesar Rp200.000.000, namun uang dividen tersebut langsung dipakai untuk merenovasi rumah pribadi dan tidak diinvestasikan sesuai PMK 18/2021. Apa konsekuensi pajaknya?",
         "Dikenai PPh Final Pasal 17 ayat (2c) sebesar 10% yang wajib disetor sendiri oleh Tuan Dodi (Rp20.000.000)",
         ["Dipotong PPh Pasal 23 sebesar 15% oleh PT TBK", "Tetap dikecualikan dari objek pajak karena berasal dari PT dalam negeri", "Digabungkan ke penghasilan lain dan dikenai tarif progresif Pasal 17 hingga 35%"],
         "Berdasarkan UU HPP / Cipta Kerja & PMK 18/2021, dividen dalam negeri yang diterima OP dikecualikan dari objek PPh HANYA jika diinvestasikan di Indonesia dalam jangka waktu tertentu; jika tidak, terutang PPh Final 10% setor sendiri."),
        ("PPh OP & PPh 21", "A", "konsep", "Klaster 4: PPh OP (PH & Final 0,5%)",
         "Berdasarkan PP 20/2026 (perubahan atas PP 55/2022), bagaimana ketentuan jangka waktu pemanfaatan tarif PPh Final 0,5% bagi Wajib Pajak Orang Pribadi dan PT Perorangan vs CV/Firma/PT biasa?",
         "Orang Pribadi dan PT Perorangan berlaku tanpa batas waktu tertentu; Koperasi 4 tahun; sedangkan PT biasa, CV, dan Firma hanya menyelesaikan sisa jangka waktu yang belum habis",
         ["Semua bentuk wajib pajak dibatasi maksimal 7 tahun sejak terdaftar", "Orang Pribadi dibatasi 7 tahun dan PT Perorangan 4 tahun", "PT biasa dan CV boleh mendaftar ulang untuk 4 tahun baru di tahun 2026"],
         "PP 20/2026 menghapus batas waktu untuk WP OP dan PT Perorangan (namun batas omzet tidak kena pajak Rp500 juta hanya milik OP), Koperasi 4 tahun, dan PT/CV/Firma hanya menghabiskan sisa jangka waktu."),
        ("PPh OP & PPh 21", "A", "konsep", "",
         "Dalam sistem pemotongan PPh Pasal 21 berdasarkan PP 58/2023 dan PMK 168/2023, status PTKP manakah yang termasuk ke dalam Tarif Efektif Bulanan Kategori A, Kategori B, dan Kategori C?",
         "Kategori A: TK/0, TK/1, K/0; Kategori B: TK/2, TK/3, K/1, K/2; Kategori C: K/3",
         ["Kategori A: TK/0 saja; Kategori B: seluruh K; Kategori C: PTKP istri digabung", "Kategori A: TK/0, TK/1, TK/2; Kategori B: K/0, K/1, K/2; Kategori C: K/3 & TK/3", "Kategori A: K/0, K/1, K/2; Kategori B: TK/0, TK/1, TK/2; Kategori C: K/3"],
         "Pembagian TER Bulanan PMK 168/2023: Kategori A (PTKP 54 jt & 58,5 jt: TK/0, TK/1, K/0), Kategori B (PTKP 63 jt & 67,5 jt: TK/2, TK/3, K/1, K/2), dan Kategori C (PTKP 72 jt: K/3)."),
        ("PPh OP & PPh 21", "A", "jebakan", "",
         "Pada Maret 2026, seorang pegawai tetap berpenghasilan bruto Rp12.000.000/bulan menerima Bonus Kinerja sebesar Rp24.000.000 dan membayar zakat melalui perusahaan Rp500.000 serta iuran pensiun sendiri Rp300.000. Bagaimana cara menghitung PPh Pasal 21 bulan Maret 2026?",
         "Seluruh penghasilan bruto bulan Maret (gaji + bonus = Rp36.000.000) langsung dikalikan tarif TER bulanan tanpa mengurangkan biaya jabatan, iuran pensiun, ataupun zakat",
         ["Bonus dihitung terpisah menggunakan tarif Pasal 17 disetahunkan, sedangkan gaji pakai TER", "Bruto Rp36.000.000 dikurangi dulu biaya jabatan 5%, iuran pensiun, dan zakat baru dikalikan TER", "Bonus tidak dikenai PPh 21 bulanan dan baru dihitung pada bulan Desember"],
         "Dalam skema PMK 168/2023, untuk masa Januari–November, gaji dan bonus/THR digabung menjadi total penghasilan bruto bulan tersebut lalu langsung dikalikan tarif TER (pengurang hanya diperhitungkan pada masa pajak terakhir)."),
        ("PPh OP & PPh 21", "A", "konsep", "",
         "Menurut PMK 168/2023, dalam kondisi apakah penghitungan PPh Pasal 21 pegawai tetap pada masa pajak terakhir WAJIB disetahunkan?",
         "Pegawai meninggal dunia atau meninggalkan Indonesia untuk selama-lamanya dalam tahun berjalan (berakhirnya kewajiban pajak subjektif)",
         ["Setiap kali pegawai berhenti bekerja/resign di tengah tahun meskipun tetap tinggal di Indonesia", "Apabila pegawai baru mulai bekerja di bulan Juli dari perusahaan lain di Indonesia", "Hanya apabila gaji pegawai melebihi Rp500.000.000 per tahun"],
         "Penyetahunan hanya dilakukan jika kewajiban pajak subjektif berakhir (meninggal dunia atau pindah ke luar negeri selamanya). Jika resign/pindah kerja biasa di dalam negeri, dipakai penghasilan aktual tanpa disetahunkan (PMK 168/2023)."),
        ("PPh OP & PPh 21", "A", "kasus", "",
         "Budi adalah pegawai harian lepas yang menerima upah harian sebesar Rp350.000/hari selama 10 hari kerja pada Oktober 2026 (upah tidak dibayar bulanan dan tidak melebihi Rp2.500.000/hari). Bagaimana ketentuan TER Harian dalam PP 58/2023 & PMK 168/2023?",
         "Penghasilan bruto harian sampai Rp450.000 dikenai TER harian 0%; di atas Rp450.000 sampai Rp2.500.000 dikenai 0,5% dari bruto harian",
         ["Semua upah harian di atas Rp100.000 langsung dikenai 5% x 50% bruto", "Upah harian hingga Rp450.000 dikenai 0,5%, sedangkan di atas Rp450.000 dikenai 2%", "Pegawai tidak tetap selalu menggunakan TER bulanan Kategori A tanpa batas Rp450.000"],
         "PMK 168/2023 menetapkan TER Harian untuk pegawai tidak tetap dengan penghasilan tidak dibayar bulanan (bruto harian <= Rp2,5 juta): <= Rp450.000 tarif 0%, dan > Rp450.000 s.d. Rp2.500.000 tarif 0,5%."),
        ("PPh OP & PPh 21", "A", "konsep", "",
         "Manakah di antara jenis natura atau kenikmatan berikut yang DIKECUALIKAN dari objek PPh Pasal 21 berdasarkan PMK 66/2023?",
         "Bingkisan hari raya keagamaan (Idulfitri, Natal, Nyepi, Waisak, Imlek) berupa makanan/minuman untuk seluruh pegawai tanpa batasan nilai; dan fasilitas tempat tinggal komunal di daerah tertentu",
         ["Hadiah ulang tahun perusahaan berupa emas batangan senilai Rp5.000.000 untuk manajer", "Voucher belanja supermarket senilai Rp2.000.000 per bulan untuk seluruh staf", "Fasilitas keanggotaan klub olahraga golf untuk direksi"],
         "PMK 66/2023 mengecualikan bingkisan hari raya keagamaan berupa makanan/minuman bagi seluruh pegawai tanpa batasan nilai, fasilitas tempat kerja/olahraga tertentu selain golf/pacuan kuda/powerboating/terbang layang/otomotif, dan fasilitas di daerah tertentu."),
        ("PPh OP & PPh 21", "A", "jebakan", "",
         "Menurut PMK 66/2023, bingkisan SELAIN hari raya keagamaan (misalnya hadiah ulang tahun perusahaan atau penghargaan non-hari raya) yang diberikan dalam bentuk barang kepada pegawai dikecualikan dari objek PPh 21 sepanjang nilainya...",
         "Tidak lebih dari Rp3.000.000 secara keseluruhan per pegawai dalam 1 tahun pajak",
         ["Tidak lebih dari Rp5.000.000 per pemberian tanpa batas tahunan", "Seluruhnya dikecualikan tanpa batasan nilai asal diberikan merata", "Tidak lebih dari Rp1.000.000 per bulan"],
         "PMK 66/2023 membatasi pengecualian bingkisan selain hari raya keagamaan paling banyak Rp3.000.000 per tahun pajak untuk tiap pegawai (kelebihannya menjadi objek PPh 21)."),
        ("PPh OP & PPh 21", "A", "konsep", "",
         "Pegawai perusahaan menerima fasilitas komputer/laptop kerja dan ponsel dinas beserta pulsa yang digunakan untuk menunjang pekerjaan. Bagaimana perlakuan PPh Pasal 21 menurut PMK 66/2023?",
         "Dikecualikan dari objek PPh Pasal 21 seluruhnya (tidak ada batas nominal sepanjang menunjang pekerjaan)",
         ["Menjadi objek PPh 21 sebesar 50% dari nilai pasar perangkat", "Dikecualikan hanya maksimal Rp2.000.000 per bulan", "Dikenai PPh Final 10% oleh pemberi kerja"],
         "PMK 66/2023 mengecualikan fasilitas peralatan kerja (laptop, komputer, ponsel, pulsa, internet) yang diberikan kepada pegawai untuk menunjang pekerjaan."),
        ("PPh OP & PPh 21", "A", "konsep", "",
         "Sumbangan keagamaan (seperti zakat, infak, atau sumbangan keagamaan wajib yang disalurkan ke badan/lembaga resmi yang dibentuk atau disahkan pemerintah) dalam penghitungan PPh OP boleh dikurangkan. Kapan zakat yang dibayarkan karyawan diperhitungkan oleh pemotong PPh 21?",
         "Pada masa pajak terakhir (saat menghitung PPh 21 setahun dengan Pasal 17), apabila dibayarkan melalui pemberi kerja ke lembaga resmi",
         ["Mengurangi penghasilan bruto bulanan pada saat menerapkan tarif TER Januari–November", "Tidak boleh dikurangkan sama sekali oleh karyawan maupun di SPT Tahunan", "Boleh mengurangi bruto TER bulanan meski disalurkan langsung ke individu tanpa bukti lembaga resmi"],
         "Sesuai PMK 168/2023, zakat/sumbangan keagamaan yang dibayarkan melalui pemberi kerja ke lembaga resmi mengurangi penghasilan neto pada penghitungan masa pajak terakhir (Desember/berhenti), bukan saat perhitungan TER Januari–November."),
        ("PPh OP & PPh 21", "A", "kasus", "",
         "Seorang wajib pajak orang pribadi menerima bantuan beasiswa pendidikan S2 di luar negeri dari lembaga nirlaba Indonesia yang tidak memiliki hubungan usaha, pekerjaan, kepemilikan, atau penguasaan dengannya. Bagaimana status pajak beasiswa tersebut?",
         "Dikecualikan dari objek PPh (Pasal 4 ayat (3) huruf l UU PPh & PMK 68/2020)",
         ["Merupakan objek PPh Pasal 21 bukan pegawai (50% x bruto x Pasal 17)", "Dikenai PPh Final 15% karena berasal dari lembaga nirlaba", "Wajib dilaporkan sebagai penghasilan luar negeri dan dikenai PPh 26"],
         "Beasiswa yang memenuhi syarat tertentu (tidak ada hubungan istimewa/pekerjaan dengan pemberi beasiswa) dikecualikan dari objek PPh (Pasal 4 ayat (3) huruf l UU PPh)."),
        ("PPh OP & PPh 21", "A", "konsep", "",
         "Sebuah perusahaan memberikan fasilitas sewa apartemen bagi direkturnya sebesar Rp12.000.000 per bulan, bukan di daerah tertentu. Bagaimana kewajiban PPh 21 dan biaya fiskal bagi perusahaan menurut PMK 66/2023?",
         "Merupakan objek PPh Pasal 21 bagi direktur dan dapat dibiayakan oleh perusahaan sepanjang memenuhi prinsip 3M",
         ["Bukan objek PPh 21 dan tidak dapat dibiayakan oleh perusahaan", "Dikecualikan dari objek PPh 21 hingga batas Rp100 juta per bulan", "Dikenai PPh Final Pasal 4 ayat (2) atas nama direktur"],
         "Fasilitas tempat tinggal individual (selain daerah tertentu) merupakan kenikmatan yang menjadi objek PPh 21 penerima dan deductible bagi pemberi kerja berdasarkan UU HPP & PMK 66/2023."),
        ("PPh OP & PPh 21", "A", "konsep", "",
         "Dalam aturan PPh 21 tanpa NPWP (Pasal 21 ayat (5a) UU PPh), berapa persen tambahan tarif pemotongan PPh Pasal 21 untuk pegawai atau bukan pegawai yang tidak memiliki NPWP/NIK terpadan?",
         "Lebih tinggi 20% dibandingkan tarif yang berlaku bagi pemegang NPWP (120% dari tarif normal)",
         ["Lebih tinggi 100% dibandingkan tarif normal", "Lebih tinggi 50% dibandingkan tarif normal", "Dikenai tarif rata 20% bersifat final"],
         "Tanpa NPWP dikenakan kenaikan tarif: +20% untuk PPh Pasal 21 (menjadi 120% dari tarif normal), sedangkan PPh Pasal 22 dan 23 dikenakan +100%."),
        ("PPh OP & PPh 21", "A", "kasus", "",
         "Karyawan menerima pembayaran uang penghargaan masa kerja / pesangon sebesar Rp75.000.000 secara bertahap yang diselesaikan dalam jangka waktu lebih dari 2 tahun takwim (dibayar Rp40 juta pada tahun ke-1 dan Rp35 juta pada tahun ke-3). Bagaimana perlakuan tahun ke-3?",
         "Pembayaran pada tahun ke-3 tidak lagi menggunakan tarif final pesangon sekaligus, melainkan diperlakukan sebagai penghasilan tidak final dan dikenai tarif Pasal 17",
         ["Tetap menggunakan tarif final pesangon 0% karena di bawah Rp50 juta", "Dikenai PPh Final 5% seluruhnya", "Dikecualikan dari pemotongan PPh 21 karena lanjutan pesangon"],
         "PP 68/2009 menetapkan tarif final pesangon hanya berlaku apabila dibayarkan sekaligus atau paling lama dalam 2 tahun takwim; pembayaran tahun ke-3 ke atas dikenai tarif Pasal 17 tidak final."),
        ("PPh OP & PPh 21", "A", "konsep", "",
         "Dalam sistem Coretax (PER-11/PJ/2025), bukti potong bulanan PPh Pasal 21 untuk pegawai tetap Masa Pajak Januari sampai November menggunakan kode formulir...",
         "BPMP (Bukti Pemotongan PPh Pasal 21 Bulanan Pegawai Tetap) pada Lampiran L-IA",
         ["BPA1 untuk semua bulan Januari hingga Desember", "BP21 pada Lampiran L-III", "BPNR untuk seluruh pegawai swasta"],
         "Sesuai PER-11/PJ/2025 pada Coretax, pemotongan bulanan Jan–Nov memakai BPMP (L-IA), bukti potong akhir tahun pegawai swasta memakai BPA1 (L-IB), dan bukan pegawai memakai BP21 (L-III)."),
        ("PPh OP & PPh 21", "A", "jebakan", "",
         "Tuan Roni (OP) menjalankan usaha toko bangunan (omzet Rp900 juta) sekaligus memiliki usaha jasa konsultansi konstruksi sebagai pekerja bebas (omzet Rp400 juta). Apakah omzet jasa konsultansi pekerja bebasnya boleh memakai tarif PPh Final 0,5% PP 20/2026?",
         "Tidak boleh; jasa sehubungan dengan pekerjaan bebas (dokter, pengacara, akuntan, konsultan, arsitek, dll.) dikecualikan dari PPh Final 0,5% dan dihitung dengan NPPN/pembukuan serta tarif Pasal 17",
         ["Boleh digabungkan karena total omzet keduanya di bawah Rp4,8 miliar", "Boleh memakai PPh Final 0,5% asalkan omzet konsultansi tidak melebihi Rp500 juta", "Seluruh omzet toko bangunan pun ikut kehilangan hak PPh Final 0,5%"],
         "Penghasilan dari jasa sehubungan pekerjaan bebas dikecualikan dari PPh Final 0,5% (PP 55/2022 jo. PP 20/2026), sementara usaha dagangnya tetap dapat memakai 0,5%."),
        ("PPh OP & PPh 21", "A", "kasus", "",
         "Seorang pegawai tetap bekerja mulai 1 September 2026 di PT Maju sebagai pekerjaan pertamanya tahun itu (belum ada penghasilan sebelumnya). Pada Desember 2026 saat menghitung PPh 21 masa pajak terakhir, berapa PTKP yang dikurangkan?",
         "PTKP penuh 1 tahun pajak (tidak diproporsionalkan menjadi 4/12)",
         ["4/12 dari PTKP setahun sesuai masa kerja 4 bulan", "Penghasilan neto 4 bulan disetahunkan dulu sebelum dikurangi PTKP", "Tidak dikurangi PTKP karena masa kerja di bawah 6 bulan"],
         "Untuk pegawai baru masuk di tengah tahun sebagai SPDN, penghasilan neto aktual tidak disetahunkan dan tetap dikurangi PTKP setahun penuh (PMK 168/2023)."),
        ("PPh OP & PPh 21", "A", "konsep", "",
         "Formulir SPT Tahunan PPh Orang Pribadi bagi Wajib Pajak usahawan atau pekerja bebas sebelum/sesudah harmonisasi di Coretax dikelompokkan berdasarkan jenis sumber penghasilan. Pada aturan formulir konvensional, 1770, 1770S, dan 1770SS dibedakan menurut...",
         "1770 untuk usahawan/pekerja bebas (atau penghasilan lain); 1770S untuk karyawan bruto >= Rp60 jt atau >=2 pemberi kerja; 1770SS untuk karyawan 1 pemberi kerja bruto <= Rp60 jt",
         ["1770 untuk karyawan tetap, 1770S untuk usahawan, 1770SS untuk UMKM", "Dibedakan berdasarkan usia wajib pajak", "1770SS berlaku untuk usahawan dengan omzet di bawah Rp500 juta"],
         "Pengelompokan klasik SPT OP (1770 / 1770S / 1770SS) didasarkan pada ada tidaknya usaha/pekerjaan bebas serta jumlah pemberi kerja dan batas penghasilan bruto Rp60 juta."),
        ("PPh OP & PPh 21", "A", "konsep", "",
         "Seorang pensiunan menerima uang pensiun berkala bulanan dari Dana Pensiun sebesar Rp8.000.000/bulan. Pengurang khusus apa yang boleh dikurangkan pada masa pajak terakhir selain iuran pensiun/zakat?",
         "Biaya Pensiun sebesar 5% dari penghasilan bruto, paling banyak Rp200.000/bulan atau Rp2.400.000/tahun",
         ["Biaya Jabatan sebesar 5% paling banyak Rp6.000.000/tahun", "Tidak ada biaya pengurang sama sekali bagi pensiunan", "Biaya Pensiun sebesar 10% tanpa batasan maksimum"],
         "Sesuai PMK 168/2023, penerima pensiun berkala memperoleh pengurangan Biaya Pensiun 5% maks. Rp200.000/bulan (Rp2.400.000/tahun), bukan Biaya Jabatan (maks. Rp6 juta)."),
        ("PPh OP & PPh 21", "B", "kasus", "",
         "Komisaris tidak merangkap sebagai pegawai tetap menerima honorarium sebesar Rp60.000.000 dalam satu bulan di PT Utama pada tahun 2026. Bagaimana mekanisme pemotongan PPh Pasal 21 atas honorarium komisaris tidak merangkap pegawai tetap menurut PMK 168/2023?",
         "Menggunakan Tarif Efektif Bulanan (TER) sesuai status PTKP komisaris dikali penghasilan bruto bulan bersangkutan (termasuk dalam kelompok pegawai tetap/penerima imbalan berkala Dewan Komisaris)",
         ["Menggunakan skema bukan pegawai (50% x bruto x Pasal 17)", "Dipotong PPh Pasal 23 sebesar 15%", "Dipotong PPh Final sebesar 10%"],
         "Dalam PMK 168/2023, dewan pengawas atau komisaris yang menerima penghasilan teratur/tidak teratur dipotong PPh 21 dengan tarif TER bulanan atas penghasilan bruto setiap masa (dan tanpa penghitungan ulang Desember jika bukan pegawai tetap—tergantung klasifikasi; namun di TER PMK 168/2023 dewan komisaris bukan pegawai tetap dikenakan TER bulanan x bruto setiap masa!)."),

        # --- PPH BADAN & AKUNTANSI PAJAK (22 authored) ---
        ("PPh Badan & Akuntansi Pajak", "B", "konsep", "",
         "PT Sentosa (dalam negeri) memiliki 5% saham pada PT Makmur (dalam negeri) dan menerima dividen sebesar Rp500.000.000 pada tahun 2026. Bagaimana perlakuan PPh atas dividen tersebut sejak UU Cipta Kerja/HPP?",
         "Dikecualikan dari objek PPh (bukan objek pajak) tanpa syarat minimal kepemilikan 25% dan tanpa syarat investasi ulang khusus bagi WP Badan DN",
         ["Dipotong PPh Pasal 23 sebesar 15% karena kepemilikan di bawah 25%", "Dikenai PPh Final 10% kecuali diinvestasikan kembali selama 3 tahun", "Menjadi objek PPh Badan dengan tarif normal 22%"],
         "Pasal 4 ayat (3) huruf f UU PPh (setelah UU Cipta Kerja/HPP): dividen dari dalam negeri yang diterima oleh Wajib Pajak Badan dalam negeri dikecualikan dari objek PPh tanpa syarat kepemilikan minimal 25%."),
        ("PPh Badan & Akuntansi Pajak", "B", "konsep", "",
         "Perseroan Terbuka (Tbk) yang memenuhi persyaratan kepemilikan saham publik minimal tertentu berhak memperoleh penurunan tarif PPh Badan sebesar 3% lebih rendah dari tarif umum 22% (menjadi 19%). Apa syarat utamanya?",
         "Paling sedikit 40% dari jumlah keseluruhan saham yang disetor diperdagangkan di bursa efek di Indonesia dan memenuhi syarat tertentu dalam PP 55/2022",
         ["Minimal 25% saham dimiliki oleh publik selama minimal 6 bulan", "Omzet tahunan perusahaan berada di bawah Rp50 miliar", "Minimal 51% saham dimiliki oleh pemegang saham lokal"],
         "Pasal 17 ayat (2b) UU PPh & PP 55/2022: Perseroan Terbuka dengan jumlah keseluruhan saham yang disetor diperdagangkan di bursa efek di Indonesia minimal 40% dan memenuhi syarat tertentu mendapat tarif 19% (22% - 3%)."),
        ("PPh Badan & Akuntansi Pajak", "B", "jebakan", "",
         "PT Jaya mengeluarkan biaya untuk pengobatan karyawan melalui penggantian kuitansi dokter (reimbursement), biaya sewa rumah dinas direksi di Jakarta, dan biaya pemeliharaan mobil dinas yang dibawa pulang manajer. Menurut aturan fiskal per Oktober 2026 (UU HPP, PMK 66/2023, PER-8/PJ/2025), manakah yang dapat dibiayakan penuh?",
         "Ketiganya dapat dibiayakan penuh (100%) sepanjang berkaitan dengan kegiatan usaha 3M",
         ["Hanya reimbursement pengobatan; mobil dinas hanya 50% dan rumah dinas 0%", "Rumah dinas direksi tidak dapat dibiayakan karena merupakan kenikmatan", "Mobil dinas hanya boleh dibiayakan 50% sesuai KEP-220/PJ/2002"],
         "UU HPP membolehkan biaya penggantian/imbalan dalam bentuk natura dan kenikmatan dibiayakan penuh sepanjang 3M (dan menjadi objek pajak penerima jika bukan pengecualian PMK 66/2023), serta PER-8/PJ/2025 resmi mencabut pembatasan 50% pada KEP-220/PJ/2002."),
        ("PPh Badan & Akuntansi Pajak", "B", "konsep", "",
         "Berdasarkan Pasal 10 ayat (6) UU PPh, metode penilaian persediaan mana yang diizinkan untuk tujuan penghitungan harga pokok penjualan secara fiskal di Indonesia?",
         "Metode rata-rata (Average) atau metode masuk pertama keluar pertama (FIFO) secara taat asas",
         ["Metode masuk terakhir keluar pertama (LIFO), FIFO, atau Average", "Hanya metode FIFO, sedangkan Average dilarang oleh fiskal", "Boleh berganti antara LIFO dan FIFO setiap tahun sesuai nilai terendah"],
         "Pasal 10 ayat (6) UU PPh hanya mengizinkan penilaian persediaan berdasarkan harga perolehan dengan metode rata-rata (Average) atau FIFO secara taat asas (LIFO tidak diperkenankan)."),
        ("PPh Badan & Akuntansi Pajak", "B", "konsep", "",
         "Manakah pengelompokan masa manfaat penyusutan fiskal aset tetap berwujud non-bangunan dan bangunan menurut Pasal 11 UU PPh?",
         "Kel. 1 (4 thn), Kel. 2 (8 thn), Kel. 3 (16 thn), Kel. 4 (20 thn); Bangunan Permanen (20 thn), Non-permanen (10 thn)",
         ["Kel. 1 (2 thn), Kel. 2 (4 thn), Kel. 3 (8 thn), Kel. 4 (16 thn); Bangunan Permanen (25 thn)", "Bangunan Permanen boleh memakai metode saldo menurun 10% per tahun", "Kel. 1 sampai Kel. 4 hanya boleh menggunakan metode garis lurus"],
         "Pasal 11 UU PPh menetapkan masa manfaat fiskal Kel 1–4 adalah 4, 8, 16, 20 tahun (boleh Garis Lurus atau Saldo Menurun), sedangkan Bangunan Permanen 20 tahun dan Non-permanen 10 tahun (hanya Garis Lurus)."),
        ("PPh Badan & Akuntansi Pajak", "B", "kasus", "",
         "Sejak UU HPP, bagaimana perlakuan penyusutan fiskal untuk bangunan permanen yang memiliki masa manfaat komersial sebenarnya lebih dari 20 tahun (misalnya 30 tahun)?",
         "Wajib Pajak dapat memilih menyusutkan sesuai masa manfaat 20 tahun atau sesuai masa manfaat yang sebenarnya berdasarkan pembukuan Wajib Pajak dengan menyampaikan pemberitahuan kepada DJP",
         ["Wajib tetap menggunakan 20 tahun tanpa opsi apa pun", "Otomatis mengikuti masa manfaat 40 tahun tanpa pemberitahuan", "Bangunan permanen disusutkan dengan metode saldo menurun 5%"],
         "Pasal 11 ayat (6a) UU PPh (UU HPP) memberi fleksibilitas bagi bangunan permanen yang masa manfaat sebenarnya melebihi 20 tahun untuk disusutkan sesuai masa manfaat pembukuan dengan menyampaikan pemberitahuan kepada DJP."),
        ("PPh Badan & Akuntansi Pajak", "B", "konsep", "",
         "Dalam PSAK 212 (sebelumnya PSAK 46) tentang Pajak Penghasilan, perbedaan komersial dan fiskal manakah yang menimbulkan Aset Pajak Tangguhan (Deferred Tax Asset)?",
         "Penyisihan piutang tak tertagih atau pencadangan imbalan kerja (PSAK 219) yang sudah menjadi beban komersial tetapi belum diakui sebagai biaya secara fiskal",
         ["Beban sanksi administrasi STP pajak yang dikoreksi positif secara permanen", "Pendapatan bunga deposito yang sudah dikenakan PPh Final 20%", "Penyusutan fiskal yang lebih besar dibandingkan penyusutan komersial"],
         "Beda tetap (sanksi pajak, pendapatan final) tidak menimbulkan pajak tangguhan. Beban cadangan piutang/imbalan kerja menunda pengurangan fiskal sehingga pajak dibayar sekarang lebih tinggi -> menimbulkan Aset Pajak Tangguhan."),
        ("PPh Badan & Akuntansi Pajak", "B", "konsep", "",
         "Berdasarkan penomoran standar akuntansi IAI yang berlaku sejak 2024, pasangan nomor PSAK/ISAK yang tepat adalah...",
         "PSAK 212 (Pajak Penghasilan, dulu PSAK 46), PSAK 201 (Penyajian LK, dulu PSAK 1), dan ISAK 123 (Ketidakpastian Perlakuan Pajak Penghasilan, dulu ISAK 34)",
         ["PSAK 112 (Pajak Penghasilan), PSAK 101 (Penyajian LK), ISAK 134", "PSAK 46 tetap berlaku untuk Pajak Penghasilan tanpa perubahan penomoran", "PSAK 215 (Pajak Penghasilan) dan PSAK 216 (Pendapatan Kontrak)"],
         "IAI melakukan penomoran ulang standar per 2024: PSAK 46 -> PSAK 212, PSAK 1 -> PSAK 201, PSAK 72 -> PSAK 115, PSAK 19 -> PSAK 219 (imbalan kerja PSAK 24 -> PSAK 219), ISAK 34 -> ISAK 123, ISAK 35 -> ISAK 335."),
        ("PPh Badan & Akuntansi Pajak", "B", "konsep", "",
         "Menurut ISAK 123 (dulu ISAK 34) mengenai ketidakpastian atas perlakuan pajak penghasilan, apabila entitas menyimpulkan bahwa otoritas pajak KEMUNGKINAN BESAR TIDAK AKAN MENERIMA perlakuan pajak yang tidak pasti, bagaimana pengakuannya?",
         "Entitas merefleksikan dampak ketidakpastian tersebut dalam penentuan laba kena pajak/dasar pengenaan pajak (dengan nilai paling mungkin atau nilai ekspektasian)",
         ["Mengabaikan dampak ketidakpastian sampai Surat Ketetapan Pajak terbit resmi", "Mencatat seluruh pajak terutang di Penghasilan Komprehensif Lain (OCI)", "Mengakui penghematan pajak sebagai aset lancar sejak awal"],
         "ISAK 123 mensyaratkan entitas merefleksikan dampak ketidakpastian dalam akuntansi pajak berjalan dan tangguhan jika otoritas pajak kemungkinan besar tidak menerima perlakuan tersebut."),
        ("PPh Badan & Akuntansi Pajak", "B", "kasus", "",
         "Pada Tahun 2026, PT Mitra mengalami kerugian fiskal Rp500.000.000, sementara di tahun yang sama terdapat laba dari penghasilan yang dikenakan PPh Final sebesar Rp200.000.000. Berapa kerugian fiskal yang dapat dikompensasikan ke tahun berikutnya?",
         "Tetap Rp500.000.000 (kerugian fiskal tidak dikompensasikan dengan penghasilan yang sudah dikenai PPh Final, dan berlaku 5 tahun ke depan)",
         ["Rp300.000.000 karena laba PPh Final menutup sebagian kerugian", "Rp500.000.000 hanya dapat dikompensasikan selama 3 tahun", "Rp0 karena wajib pajak rugi tidak dapat melakukan kompensasi"],
         "Penghasilan yang dikenai PPh Final dikeluarkan dalam rekonsiliasi fiskal negatif sehingga tidak mengurangi rugi fiskal tidak final; kompensasi rugi fiskal berlaku berturut-turut hingga 5 tahun (Pasal 6 ayat (2) UU PPh)."),
        ("PPh Badan & Akuntansi Pajak", "B", "konsep", "",
         "Perusahaan mengeluarkan biaya pengurusan hak paten/merek dagang baru dengan masa manfaat lebih dari 1 tahun. Secara fiskal, bagaimana pembebanan pengeluaran tersebut menurut Pasal 11A UU PPh?",
         "Diamortisasi sesuai pengelompokan harta tak berwujud (Kelompok 1 s.d. 4) atau sesuai metode garis lurus/saldo menurun sejak bulan pengeluaran",
         ["Langsung dibebankan sekaligus pada tahun pengeluaran tanpa memperhatikan masa manfaat", "Tidak dapat diamortisasi secara fiskal karena bukan harta berwujud", "Diamortisasi selama 20 tahun dengan tarif tetap 5% untuk semua jenis izin"],
         "Pasal 11A UU PPh mengatur amortisasi harta tak berwujud dengan masa manfaat > 1 tahun mengikuti kelompok 1 (4 thn), 2 (8 thn), 3 (16 thn), dan 4 (20 thn)."),
        ("PPh Badan & Akuntansi Pajak", "B", "kasus", "",
         "PT Sejahtera meminjamkan dana Rp5.000.000.000 tanpa bunga kepada PT Induk (pemegang saham mayoritas 80%). Di bawah kondisi apakah pinjaman tanpa bunga kepada pemegang saham tersebut TIDAK dikoreksi sebagai bunga wajar oleh DJP (PP 55/2022)?",
         "Apabila dana berasal dari modal sendiri (bukan pinjaman), pemberi pinjaman tidak dalam keadaan rugi, dan penerima pinjaman sedang mengalami kesulitan keuangan untuk kelangsungan usaha",
         ["Seluruh pinjaman kepada pemegang saham bebas bunga tanpa syarat apa pun", "Hanya jika jangka waktu pinjaman kurang dari 6 bulan", "Apabila disetujui dalam RUPS tahunan perusahaan"],
         "Pasal 12 PP 94/2010 jo. PP 55/2022 mengecualikan pengenaan bunga wajar atas pinjaman tanpa bunga dari pemegang saham jika: dana dari modal sendiri, modal disetor penuh, pemberi tidak rugi, dan penerima sedang kesulitan keuangan."),
        ("PPh Badan & Akuntansi Pajak", "B", "konsep", "",
         "Dalam metode penghindaran penyalahgunaan transaksi dengan pihak berelasi (hubungan istimewa, Pasal 18 UU PPh & PMK 172/2023), kapan dua perusahaan dianggap memiliki hubungan istimewa?",
         "Penyertaan modal langsung/tidak langsung minimal 25%, berada di bawah penguasaan yang sama, atau terdapat hubungan keluarga sedarah/semenda dalam garis keturunan lurus dan ke samping satu derajat",
         ["Hanya jika penyertaan modal melebihi 50% secara langsung", "Minimal kepemilikan 10% di bursa efek", "Hanya apabila direktur kedua perusahaan adalah orang yang sama"],
         "Pasal 18 ayat (4) UU PPh menetapkan kriteria hubungan istimewa: penyertaan minimal 25%, penguasaan yang sama baik manajemen maupun teknologi, atau hubungan keluarga 1 derajat lurus/samping."),
        ("PPh Badan & Akuntansi Pajak", "B", "kasus", "",
         "Bagaimana pencatatan jurnal akuntansi perpajakan pada saat PT Maju (PKP) menerima pelunasan tagihan jasa konsultansi sebesar Rp100.000.000 (belum termasuk PPN 11% = Rp11.000.000) yang dipotong PPh Pasal 23 sebesar 2% (Rp2.000.000) oleh kliennya?",
         "Debit Kas/Bank Rp109.000.000, Debit PPh 23 Dibayar di Muka Rp2.000.000; Kredit Piutang Usaha Rp111.000.000",
         ["Debit Kas Rp98.000.000, Debit Beban Pajak Rp2.000.000; Kredit Piutang Rp100.000.000", "Debit Kas Rp109.000.000, Debit Utang PPh 23 Rp2.000.000; Kredit Piutang Rp111.000.000", "Debit Kas Rp111.000.000; Kredit Piutang Rp109.000.000, Kredit PPh 23 Rp2.000.000"],
         "Tagihan piutang = DPP + PPN = Rp111 juta. Klien memotong PPh 23 (Rp2 juta) sehingga kas masuk Rp109 juta dan Rp2 juta dicatat sebagai aset Pajak Dibayar di Muka (kredit pajak akhir tahun)."),
        ("PPh Badan & Akuntansi Pajak", "B", "konsep", "",
         "Jika perusahaan mencatat pembentukan Utang PPh Pasal 21 yang dipotong dari gaji karyawan saat penggajian, akun apa yang dikredit?",
         "Utang PPh Pasal 21 (kewajiban jangka pendek sampai disetorkan paling lambat tanggal 15 bulan berikutnya)",
         ["PPh Pasal 21 Dibayar di Muka (aset lancar)", "Beban Pajak Penghasilan Badan pada Laba Rugi", "Pendapatan Lain-lain"],
         "Pemotongan PPh 21 oleh perusahaan selaku pemotong mengurangi kas yang dibayarkan kepada pegawai dan menimbulkan kewajiban Utang PPh 21 yang harus disetor ke kas negara."),
        ("PPh Badan & Akuntansi Pajak", "B", "kasus", "",
         "PT Karya memiliki cabang di Negara Y yang pada tahun 2026 mengalami kerugian sebesar Rp400.000.000, sementara usaha di Indonesia memperoleh laba fiskal Rp1.200.000.000. Bagaimana perlakuan kerugian cabang luar negeri tersebut dalam penghitungan PKP PT Karya di Indonesia?",
         "Kerugian dari cabang luar negeri tidak boleh digabungkan (tidak dapat mengurangi penghasilan kena pajak di Indonesia), sehingga PKP tetap Rp1.200.000.000",
         ["Digabungkan seluruhnya sehingga PKP PT Karya menjadi Rp800.000.000", "Dapat dikompensasikan maksimal 50% terhadap laba dalam negeri", "Diakui sebagai kredit pajak PPh Pasal 24 tahun berikutnya"],
         "Sesuai Penjelasan Pasal 4 ayat (1) & Pasal 24 UU PPh, dalam menghitung penghasilan kena pajak Wajib Pajak Dalam Negeri, kerugian yang diderita di luar negeri TIDAK boleh digabungkan dengan penghasilan di Indonesia."),
        ("PPh Badan & Akuntansi Pajak", "B", "jebakan", "",
         "Perusahaan memberikan biaya perjalanan dinas yang di dalamnya termasuk uang saku harian karyawan (lump sum) tanpa rincian bukti pengeluaran. Secara fiskal, bagaimana perlakuan uang saku tersebut?",
         "Dapat dibiayakan perusahaan apabila merupakan bagian imbalan kerja karyawan dan diperhitungkan sebagai objek PPh Pasal 21 bagi penerima",
         ["Dikoreksi positif seluruhnya sebagai natura non-deductible", "Dikecualikan dari objek PPh 21 maupun biaya fiskal", "Hanya boleh dibiayakan 50% seperti ketentuan lama"],
         "Uang saku perjalanan dinas yang diberikan secara lump sum (bukan reimbursement atas bukti riil pihak ketiga) merupakan tambahan penghasilan (objek PPh 21) dan dapat dibiayakan oleh perusahaan."),
        ("PPh Badan & Akuntansi Pajak", "B", "konsep", "",
         "Pada SPT Tahunan PPh Badan (Formulir 1771 / SPT Badan di Coretax), lampiran manakah yang digunakan untuk merinci penyusutan dan amortisasi fiskal vs komersial?",
         "Daftar Penyusutan dan Amortisasi Fiskal (Lampiran Khusus 1A pada 1771 / Daftar Penyusutan & Amortisasi di Coretax)",
         ["Lampiran 1771-IV (Penghasilan Final & Non-Objek)", "Lampiran 1771-III (Kredit Pajak Dalam Negeri)", "Lampiran 1771-V (Daftar Pemegang Saham & Pengurus)"],
         "Penyusutan dan amortisasi fiskal serta selisihnya dengan komersial dirinci pada Daftar Penyusutan dan Amortisasi Fiskal (Lampiran Khusus 1A pada struktur 1771)."),
        ("PPh Badan & Akuntansi Pajak", "B", "kasus", "",
         "Pada akhir tahun 2026, PT Indeks mencatat selisih kurs mata uang asing dari transaksi utang dagang yang masih terbuka per tanggal neraca (unrealized foreign exchange loss) berdasarkan kurs tengah BI sesuai SAK. Apakah rugi selisih kurs tersebut dapat dibiayakan secara fiskal?",
         "Ya, dapat dibiayakan secara fiskal (tidak perlu koreksi positif) sepanjang pembukuan mencatatnya secara taat asas sesuai Standar Akuntansi Keuangan",
         ["Tidak, harus dikoreksi positif sampai utang dilunasi secara tunai", "Hanya boleh dibiayakan apabila perusahaan memiliki izin pembukuan USD", "Dikenai PPh Final 10% atas selisih kurs"],
         "Pasal 6 ayat (1) huruf e UU PPh & PP 94/2010 mengakui keuntungan/kerugian selisih kurs mata uang asing (termasuk penjabaran akhir tahun sesuai SAK secara taat asas) sebagai penghasilan/biaya fiskal (kecuali dari penghasilan final/non-objek)."),
        ("PPh Badan & Akuntansi Pajak", "B", "konsep", "",
         "Biaya entertainment atau jamuan makan relasi usaha sebesar Rp45.000.000 dapat menjadi pengurang penghasilan bruto secara fiskal apabila memenuhi syarat...",
         "Berkaitan dengan 3M (mendapatkan, menagih, memelihara penghasilan) DAN dibuatkan Daftar Nominatif yang dilampirkan dalam SPT Tahunan PPh Badan",
         ["Cukup ada kuitansi restoran atau nota debit internal saja", "Nilainya tidak melebihi 5% dari omzet tahun berjalan", "Disahkan oleh akuntan publik pada laporan audit"],
         "SE-27/PJ.22/1986 & PMK 02/2010 mensyaratkan biaya entertainment/promosi disertai Daftar Nominatif pada SPT Tahunan agar dapat dibiayakan secara fiskal."),
        ("PPh Badan & Akuntansi Pajak", "B", "konsep", "",
         "Fasilitas pengurangan penghasilan neto sebesar 30% dari jumlah penanaman modal (dibebankan 5% per tahun selama 6 tahun), penyusutan/amortisasi dipercepat, dan perpanjangan kompensasi rugi hingga 10 tahun merupakan karakteristik dari fasilitas...",
         "Tax Allowance (Pasal 31A UU PPh / PP 78/2019)",
         ["Fasilitas Tarif Pasal 31E UU PPh", "Super Tax Deduction Vokasi (PMK 128/2019)", "PPh Final UMKM PP 20/2026"],
         "Pasal 31A UU PPh (Tax Allowance / PP 78/2019) memberikan pengurangan penghasilan neto sebesar 30% (5% per tahun selama 6 tahun), penyusutan/amortisasi dipercepat, kompensasi rugi s.d. 10 tahun, dan tarif dividen 10% (atau lebih rendah menurut P3B)."),
        ("PPh Badan & Akuntansi Pajak", "B", "konsep", "",
         "Apa perbedaan utama antara fasilitas Tax Holiday dan fasilitas Tax Allowance dalam perpajakan korporasi Indonesia?",
         "Tax Holiday memberikan pembebasan/pengurangan PPh Badan 50%–100% selama 5–20 tahun untuk industri pionir, sedangkan Tax Allowance (Pasal 31A) memberikan pengurangan neto 30% (5% per tahun selama 6 tahun), penyusutan dipercepat, dan kompensasi rugi s.d. 10 tahun",
         ["Tax Holiday berlaku otomatis untuk semua UMKM omzet di bawah Rp50 miliar", "Tax Allowance membebaskan PPh Badan sebesar 100% selama 20 tahun", "Keduanya dapat digunakan secara bersamaan untuk aset penanaman modal yang sama"],
         "Tax Holiday (PMK 130/2020 jo. PMK 69/2024) membebaskan PPh Badan 50%/100% bagi industri pionir, sedangkan Tax Allowance (Pasal 31A UU PPh) memberi pengurangan neto 30% (5%/tahun x 6 tahun), penyusutan/amortisasi dipercepat, dan perpanjangan kompensasi rugi hingga 10 tahun."),

        # --- PPH POTONG/PUNGUT (18 authored) ---
        ("PPh Potong/Pungut", "A", "konsep", "",
         "Berdasarkan PMK 51/2025, transaksi mana di antara penjualan/pembelian berikut yang DIKECUALIKAN dari pemungutan PPh Pasal 22 oleh Instansi Pemerintah maupun BUMN?",
         "Pembelian barang oleh instansi pemerintah paling banyak Rp2.000.000 (tidak dipecah) atau oleh BUMN paling banyak Rp10.000.000 (tidak dipecah), serta pembayaran dengan Kartu Kredit Pemerintah",
         ["Pembelian barang oleh BUMN paling banyak Rp2.000.000 saja", "Seluruh transaksi yang sudah dipungut PPN otomatis bebas PPh Pasal 22", "Pembelian alat tulis oleh instansi pemerintah dengan nilai di bawah Rp20.000.000"],
         "PMK 51/2025 menetapkan batas pengecualian PPh 22: <= Rp2 juta untuk instansi pemerintah, <= Rp10 juta untuk BUMN tertentu (tidak terpecah), dan pembayaran menggunakan Kartu Kredit Pemerintah."),
        ("PPh Potong/Pungut", "A", "jebakan", "",
         "Dalam PMK 51/2025 tentang PPh Pasal 22 atas penjualan barang hasil produksi industri semen, kertas, baja, otomotif, dan farmasi kepada distributor dalam negeri oleh badan usaha produsen yang ditunjuk sebagai pemungut, bagaimana sifat PPh 22 tersebut?",
         "Bersifat TIDAK FINAL (dapat dikreditkan oleh distributor sebagai kredit pajak pada SPT Tahunan), berbeda dengan BBM/BBG/pelumas ke SPBU yang bersifat FINAL",
         ["Seluruhnya bersifat final bagi semua distributor industri", "Semen dan otomotif bersifat final, sedangkan farmasi tidak final", "Bersifat final khusus apabila distributor berbentuk CV"],
         "PMK 51/2025: PPh 22 atas penjualan hasil industri semen (0,25%), kertas (0,1%), baja (0,3%), otomotif (0,45%), dan farmasi (0,3%) bersifat TIDAK FINAL; sedangkan penjualan BBM/BBG/pelumas oleh produsen/importir ke penyalur/agen bersifat FINAL."),
        ("PPh Potong/Pungut", "A", "konsep", "",
         "PT Ekspor Impor membeli emas batangan langsung dari pedagang/produsen emas perhiasan dalam negeri untuk dijual kembali di dalam negeri. Berdasarkan PMK 51/2025, berapa tarif PPh Pasal 22 atas pembelian emas batangan oleh badan usaha tertentu dan bagaimana sifatnya?",
         "Tarif 0,25% dari harga pembelian dan bersifat tidak final (kredit pajak)",
         ["Tarif 1,5% dan bersifat final", "Tarif 0,45% dan bersifat final", "Dikecualikan dari PPh Pasal 22 seluruhnya"],
         "Berdasarkan PMK 51/2025 (mengubah aturan sebelumnya 0,45%/1,5%), pemungutan PPh 22 atas pembelian/penjualan emas batangan oleh lembaga jasa keuangan bullion / badan usaha tertentu memiliki tarif khusus 0,25% tidak final (dan 0% untuk kondisi tertentu seperti ke Bank Indonesia)."),
        ("PPh Potong/Pungut", "A", "konsep", "",
         "Perbedaan pemotongan PPh atas imbalan jasa teknik atau konsultansi yang diterima oleh Orang Pribadi vs Badan Dalam Negeri adalah...",
         "Jika penerima adalah Orang Pribadi dipotong PPh Pasal 21 (bukan pegawai: 50% x bruto x Pasal 17), sedangkan jika penerima adalah Badan Dalam Negeri dipotong PPh Pasal 23 sebesar 2%",
         ["Keduanya sama-sama dipotong PPh Pasal 23 sebesar 2%", "Jika penerima Orang Pribadi dipotong PPh Pasal 23 sebesar 4%", "Keduanya sama-sama dipotong PPh Final Pasal 4 ayat (2) sebesar 2%"],
         "Pemotong wajib membedakan subjek penerima jasa: Orang Pribadi DN -> PPh Pasal 21 (PMK 168/2023); Badan DN/BUT -> PPh Pasal 23 (PMK 141/2015); WPLN -> PPh Pasal 26 (20% / P3B)."),
        ("PPh Potong/Pungut", "A", "kasus", "",
         "PT Pelita (Wajib Pajak Badan) memenangkan hadiah undian berhadiah mobil dari sebuah bank, sementara PT Sinar memenangkan hadiah penghargaan atas pencapaian target penjualan sebagai distributor terbaik. Apa perbedaan pemotongan PPh atas kedua hadiah tersebut?",
         "Hadiah undian dipotong PPh Final Pasal 4 ayat (2) sebesar 25%, sedangkan hadiah penghargaan PT Sinar dipotong PPh Pasal 23 sebesar 15%",
         ["Keduanya dipotong PPh Pasal 23 sebesar 15% karena penerimanya Badan", "Keduanya dipotong PPh Final Pasal 4 ayat (2) sebesar 25%", "Hadiah penghargaan bebas pajak, sedangkan undian dipotong 15%"],
         "Hadiah undian dikenai PPh Final Pasal 4 ayat (2) tarif 25% tanpa memandang penerimanya OP atau Badan; sedangkan hadiah/penghargaan non-undian yang diterima Badan dikenai PPh Pasal 23 tarif 15%."),
        ("PPh Potong/Pungut", "A", "konsep", "",
         "Manakah di antara penghasilan berikut yang DIKECUALIKAN dari pemotongan PPh Pasal 23 menurut Pasal 23 ayat (4) UU PPh?",
         "Penghasilan yang dibayar/terutang kepada bank, sewa sehubungan dengan sewa guna usaha dengan hak opsi (financial lease), dan SHU koperasi yang dibayarkan kepada anggotanya",
         ["Imbalan jasa manajemen yang dibayarkan kepada PT konsultan", "Royalti hak cipta perangkat lunak kepada perusahaan lokal", "Sewa truk operasional tanpa operator kepada CV rental"],
         "Pasal 23 ayat (4) UU PPh mengecualikan penghasilan yang dibayar kepada bank, sewa guna usaha dengan hak opsi, dividen tertentu (bukan objek Ps 4(3)f), bagian laba anggota CV/firma, SHU koperasi ke anggota, dan jasa keuangan lembaga penyalur kredit."),
        ("PPh Potong/Pungut", "A", "jebakan", "",
         "PT Karya menyewa alat berat (excavator) beserta operatornya dari CV Konstruksi selama 1 bulan seharga Rp50.000.000, lalu CV Konstruksi menunjuk surat keterangan PP 55/2022 s.t.d.d. PP 20/2026 (Surat Keterangan UMKM) yang masih berlaku dan terverifikasi. Bagaimana pemotongan pajaknya?",
         "PT Karya tidak memotong PPh Pasal 23 sebesar 2%, melainkan memotong PPh Final sebesar 0,5% dari jumlah bruto (Rp250.000) dan menyerahkan bukti potong PPh Final kepada CV Konstruksi",
         ["PT Karya tetap wajib memotong PPh Pasal 23 sebesar 2% karena Surat Keterangan UMKM tidak berlaku atas sewa alat", "Tidak ada pemotongan pajak sama sekali dan CV menyetor sendiri 0,5%", "Dipotong PPh Pasal 4 ayat (2) sebesar 10%"],
         "Wajib Pajak yang bertransaksi dengan pemotong sambil menyerahkan Surat Keterangan UMKM PP 55/2022 jo. PP 20/2026 yang tervalidasi dipotong PPh Final 0,5% oleh pihak pemotong (bukan 2% PPh 23)."),
        ("PPh Potong/Pungut", "A", "konsep", "",
         "PT Nusa membayar bunga pinjaman kepada perusahaan induk di Singapura (yang menyerahkan Form DGT valid sebelum jatuh tempo/pembayaran). Jika tarif umum PPh Pasal 26 adalah 20% dan tarif bunga menurut P3B Indonesia–Singapura adalah 10%, tarif mana yang dipakai?",
         "Tarif P3B sebesar 10% sepanjang syarat administratif (Form DGT/SKD valid dan memenuhi beneficial owner) terpenuhi sebelum pelaporan/pemotongan",
         ["Tetap harus dipotong 20% dulu lalu perusahaan Singapura mengajukan restitusi", "Bebas pajak (0%) karena sesama negara ASEAN", "Dipotong PPh Pasal 23 sebesar 15%"],
         "Dengan adanya SKD/Form DGT yang sah dan terpenuhinya ketentuan beneficial owner serta substance over form (PER-25/PJ/2018), pemotong langsung menerapkan tarif P3B (10%)."),
        ("PPh Potong/Pungut", "A", "kasus", "",
         "PT Global tidak melakukan pemotongan PPh Pasal 23 atas jasa logistik dari vendor yang tidak ber-NPWP karena menganggap itu tanggung jawab vendor. Jika diperiksa DJP, apakah sanksi atas ketidaksengajaan tidak memotong tersebut hanya denda 2% atau ada konsekuensi lain?",
         "DJP menerbitkan SKPKB atas pokok PPh 23 (termasuk +100% jika vendor tanpa NPWP = 4%) ditambah sanksi bunga SKPKB Pasal 13 ayat (2) maks. 24 bulan",
         ["PT Global bebas dari tagihan pokok karena vendor wajib melaporkan penghasilannya di SPT Tahunan", "DJP hanya mengenakan sanksi denda tetap Rp100.000", "Vendor yang langsung diterbitkan STP tanpa melibatkan PT Global"],
         "Dalam skema withholding tax, kewajiban memotong dan menyetor melekat pada pihak pembayar (pemotong). Jika lalai memotong, pokok dan sanksi bunga SKPKB ditagih kepada pemotong."),
        ("PPh Potong/Pungut", "A", "konsep", "",
         "Berdasarkan PP 9/2022 tentang PPh Final Jasa Konstruksi, berapa tarif yang berlaku bagi penyedia jasa perencanaan/pengawasan (konsultansi konstruksi) yang memiliki SBU vs yang tidak memiliki SBU?",
         "Memiliki SBU/kompetensi kerja dikenai tarif 3,5%, sedangkan yang tidak memiliki sertifikat dikenai tarif 6%",
         ["Memiliki SBU 2,65%, tanpa SBU 4%", "Memiliki SBU 1,75%, tanpa SBU 3,5%", "Seluruh jasa konsultansi konstruksi dikenai PPh Pasal 23 sebesar 2%"],
         "PP 9/2022 menetapkan tarif jasa konsultansi konstruksi: 3,5% jika memiliki sertifikat badan usaha/kompetensi kerja, dan 6% jika tidak memiliki sertifikat."),
        ("PPh Potong/Pungut", "A", "konsep", "",
         "Kapan PPh Pasal 4 ayat (2) atas penghasilan bunga deposito dan tabungan di bank dalam negeri sebesar 20% dikecualikan dari pemotongan?",
         "Apabila jumlah deposito dan tabungan serta SBI tidak melebihi Rp7.500.000 dan bukan merupakan jumlah yang dipecah-pecah",
         ["Apabila deposito ditempatkan lebih dari 12 bulan", "Apabila nilai deposito sampai dengan Rp100.000.000", "Seluruh tabungan milik Wajib Pajak Badan bebas dari PPh Final 20%"],
         "PP 131/2000 jo. PP 123/2015 mengecualikan pemotongan PPh Final 20% atas bunga deposito/tabungan/SBI apabila jumlah keseluruhannya tidak melebihi Rp7.500.000 dan tidak dipecah-pecah."),
        ("PPh Potong/Pungut", "A", "kasus", "",
         "Tuan Jaya menjual rumah tinggal pribadinya kepada pembeli Tuan Dani seharga Rp2.000.000.000. Berapa tarif PPh Final pengalihan hak atas tanah dan/atau bangunan (PP 34/2016) yang berlaku untuk rumah non-subsidi?",
         "2,5% dari jumlah bruto nilai pengalihan (Rp50.000.000), dibayar dan divalidasi sebelum akta PPAT ditandatangani",
         ["1% dari jumlah bruto nilai pengalihan", "5% dari selisih harga jual dikurangi harga beli (capital gain)", "10% dari nilai transaksi, dipotong oleh pembeli"],
         "PP 34/2016 menetapkan tarif PPh Final pengalihan hak atas tanah/bangunan sebesar 2,5% (khusus Rumah Sederhana/RSS oleh pengembang 1%, dan ke pemerintah untuk kepentingan umum 0%)."),
        ("PPh Potong/Pungut", "A", "konsep", "",
         "Apa perbedaan mendasar perlakuan akuntansi pajak atas penghasilan yang dipotong PPh Pasal 23 dibandingkan PPh Pasal 4 ayat (2) Final pada akhir tahun pajak?",
         "PPh Pasal 23 dapat dikreditkan terhadap PPh Badan/OP tahunan (dikurangi dari pajak terutang), sedangkan PPh Pasal 4 ayat (2) bersifat final sehingga penghasilan dan pajaknya dikeluarkan dalam rekonsiliasi fiskal",
         ["Keduanya sama-sama dapat dikreditkan pada SPT Tahunan", "PPh Pasal 4 ayat (2) dapat dibiayakan sebagai pengurang laba fiskal, sedangkan PPh 23 tidak", "PPh 23 bersifat final apabila pemotong adalah BUMN"],
         "PPh 23 merupakan pajak dibayar di muka (kredit pajak Pasal 28 UU PPh), sedangkan PPh Final Pasal 4 ayat (2) telah selesai kewajibannya dan tidak dapat dikreditkan ataupun dibiayakan."),
        ("PPh Potong/Pungut", "A", "jebakan", "",
         "Sebuah perusahaan jasa penyediaan tenaga kerja (outsourcing) menagih PT ABC sebesar Rp100.000.000 yang terdiri atas gaji tenaga kerja Rp85.000.000 dan imbalan jasa manajemen Rp15.000.000, yang dirinci jelas disertai bukti pembayaran gaji kepada tenaga kerja. Berapa DPP PPh Pasal 23-nya?",
         "Rp15.000.000 (hanya atas imbalan jasa manajemen saja, karena penggantian gaji/upah tenaga kerja dikecualikan jika dirinci disertai bukti)",
         ["Rp100.000.000 dari seluruh nilai tagihan kotor", "Rp85.000.000 saja karena komponen terbesar adalah gaji", "Rp50.000.000 (50% dari nilai tagihan)"],
         "Berdasarkan PMK 141/2015, untuk jasa penyedia tenaga kerja/outsourcing, pembayaran gaji/upah/tunjangan tenaga kerja dikecualikan dari DPP PPh 23 apabila terdapat kontrak kerja & rincian daftar pembayaran gaji yang dapat dibuktikan."),
        ("PPh Potong/Pungut", "A", "konsep", "",
         "Menurut PMK 81/2024 tentang Coretax, apabila PT Mitra memotong PPh Pasal 23 atas tagihan masa Oktober 2026 dan memungut PPh Pasal 4 ayat (2) masa Oktober 2026, kapan batas penyetoran dan pelaporan SPT Masa PPh Unifikasi?",
         "Disetor paling lambat 15 November 2026 dan dilaporkan paling lambat 20 November 2026",
         ["PPh 23 disetor tanggal 10 November dan PPh 4(2) disetor tanggal 15 November", "Keduanya disetor dan dilaporkan paling lambat akhir bulan November 2026", "Disetor tanggal 20 November dan dilaporkan tanggal 25 November 2026"],
         "PMK 81/2024 menyeragamkan batas waktu penyetoran PPh Masa (termasuk PPh 21, 22 non-impor, 23, 26, dan 4(2) Unifikasi) paling lambat tanggal 15 bulan berikutnya dan pelaporan tanggal 20 bulan berikutnya."),
        ("PPh Potong/Pungut", "A", "konsep", "",
         "Pembayaran sewa kendaraan operasional tanpa pengemudi dan pembayaran sewa ruko kantor keduanya dibayarkan oleh PT Abadi kepada PT Pemilik. Bagaimana pemotongan PPh-nya?",
         "Sewa kendaraan dipotong PPh Pasal 23 sebesar 2%, sedangkan sewa ruko dipotong PPh Final Pasal 4 ayat (2) sebesar 10%",
         ["Keduanya dipotong PPh Pasal 23 sebesar 2%", "Keduanya dipotong PPh Final Pasal 4 ayat (2) sebesar 10%", "Sewa kendaraan bebas pajak, sewa ruko 10%"],
         "Sewa harta selain tanah dan/atau bangunan (kendaraan, mesin, peralatan) adalah objek PPh Pasal 23 (2%), sedangkan persewaan tanah dan/atau bangunan adalah objek PPh Final Pasal 4 ayat (2) (10%)."),
        ("PPh Potong/Pungut", "B", "kasus", "",
         "PT Asing Co. memperoleh penghasilan royalti dari Indonesia tanpa memiliki Bentuk Usaha Tetap (BUT) di Indonesia. Bagaimana pemotongan pajaknya dan apakah wajib menyampaikan SPT Tahunan di Indonesia?",
         "Dipotong PPh Pasal 26 sebesar 20% (atau tarif P3B dengan Form DGT valid) yang bersifat final, dan karena merupakan SPLN non-BUT maka tidak wajib menyampaikan SPT Tahunan di Indonesia",
         ["Wajib mendaftarkan NPWP dan menyampaikan SPT Tahunan PPh Badan tarif 22%", "Dipotong PPh Pasal 23 sebesar 15% kemudian dikreditkan pada SPT di Indonesia", "Dikenai Branch Profit Tax 20% setelah PPh Badan 22%"],
         "WPLN yang tidak menjalankan usaha melalui BUT di Indonesia dipotong PPh Pasal 26 bersifat final pada saat pembayaran/terutang dan tidak berkewajiban menyampaikan SPT Tahunan Badan di Indonesia."),
        ("PPh Potong/Pungut", "A", "konsep", "",
         "Sebuah BUT perusahaan logistik asing di Indonesia membayar biaya konsultansi manajemen kepada kantor pusatnya di luar negeri atas jasa yang tidak dilakukan oleh kantor pusat secara independen melainkan sekadar alokasi biaya administrasi umum kantor pusat (Pasal 5 ayat (3) huruf b UU PPh). Bagaimana perlakuan pembebanannya?",
         "Pembayaran royalti, bunga, dan imbalan jasa kepada kantor pusat TIDAK boleh dibiayakan (non-deductible) oleh BUT, kecuali bunga dalam usaha perbankan",
         ["Seluruh pembayaran jasa dan royalti ke kantor pusat bebas dibiayakan asalkan dipotong PPh 26", "Boleh dibiayakan maksimal 50% menggunakan rasio DER 4:1", "Dipotong PPh Pasal 23 sebesar 2% lalu menjadi beban fiskal penuh"],
         "Pasal 5 ayat (3) huruf b UU PPh melarang BUT membebankan royalti/imbalan sehubungan penggunaan harta/jasa/bunga yang dibayarkan kepada kantor pusatnya (kecuali bunga usaha perbankan)."),

        # --- PPN & SPT PPN (20 authored) ---
        ("PPN & SPT PPN", "A", "konsep", "",
         "Berdasarkan UU PPN stdtd. UU HPP jo. PMK 131/2024 (berlaku mulai 1 Januari 2025 hingga 2026), bagaimana struktur tarif PPN untuk barang mewah (objek PPnBM), barang/jasa non-mewah, dan ekspor?",
         "Tarif PPN 12%: barang mewah (kena PPnBM) dikenai 12% dari harga jual penuh; barang/jasa bukan mewah memakai DPP Nilai Lain 11/12 sehingga efektif 11%; ekspor BKP/JKP bertarif 0%",
         ["Semua barang dan jasa dikenai tarif tunggal 12% penuh tanpa DPP Nilai Lain", "Tarif resmi tetap 11% untuk seluruh barang kecuali jasa keuangan 12%", "Barang non-mewah dikenai 10% dan barang mewah 12%"],
         "PMK 131/2024 mempertahankan tarif efektif 11% untuk barang/jasa non-mewah melalui DPP Nilai Lain (11/12 x harga jual x 12%), sementara BKP tergolong mewah (PPnBM) dikenai 12% penuh."),
        ("PPN & SPT PPN", "A", "konsep", "",
         "Apa perbedaan perlakuan hak pengkreditan Pajak Masukan antara barang/jasa yang Dikenai PPN tarif 0% (ekspor), Tidak Dipungut (kode 07), dan Dibebaskan dari pengenaan PPN (kode 08)?",
         "Ekspor (0%) dan Tidak Dipungut (kode 07) Pajak Masukannya DAPAT dikreditkan, sedangkan Dibebaskan (kode 08) Pajak Masukannya TIDAK DAPAT dikreditkan",
         ["Ketiganya sama-sama tidak dapat mengkreditkan Pajak Masukan", "Kode 08 dapat dikreditkan sedangkan kode 07 tidak dapat dikreditkan", "Hanya ekspor 0% yang dapat dikreditkan; kode 07 dan 08 tidak dapat dikreditkan"],
         "Pasal 16B UU PPN: fasilitas PPN Tidak Dipungut (kode 07) dan ekspor 0% tetap memperbolehkan pengkreditan Pajak Masukan (berpotensi lebih bayar/restitusi), sedangkan PPN Dibebaskan (kode 08) tidak memperbolehkan pengkreditan Pajak Masukan."),
        ("PPN & SPT PPN", "A", "jebakan", "",
         "Manakah di antara barang/jasa berikut yang termasuk dalam daftar Barang atau Jasa yang TIDAK DIKENAI PPN (Negative List Pasal 4A UU PPN pasca UU HPP)?",
         "Makanan dan minuman yang disajikan di hotel, restoran, rumah makan, warung (objek pajak daerah PBJT), uang, emas batangan untuk cadangan devisa negara, surat berharga, jasa keagamaan, jasa kesenian/hiburan (objek PBJT), jasa perhotelan, jasa parkir, dan jasa katering",
         ["Sembako, jasa pendidikan sekolah, jasa kesehatan medis, dan jasa angkutan umum", "Seluruh barang hasil pertanian dan buku pelajaran umum (keduanya masuk kode 08)", "Alat kesehatan dan peralatan militer"],
         "UU HPP memindahkan kebutuhan pokok, jasa pendidikan, kesehatan, tenaga kerja, angkutan umum, dan jasa keuangan dari Pasal 4A menjadi BKP/JKP Strategis (PPN Dibebaskan Pasal 16B). Yang tetap di Pasal 4A (non-BKP/JKP) antara lain makanan/minuman restoran/katering/hotel/parkir/hiburan (objek pajak daerah), uang, emas cadangan devisa, surat berharga, dan jasa keagamaan/pemerintahan."),
        ("PPN & SPT PPN", "A", "konsep", "",
         "Dalam sistem Coretax dan PER-03/PJ/2022 jo. PER-11/PJ/2022 / PMK 81/2024, kode transaksi Faktur Pajak manakah yang digunakan untuk penyerahan kepada Pemungut PPN Instansi Pemerintah, Pemungut PPN Lainnya (BUMN/KKS), dan penyerahan BKP non-mewah dengan DPP Nilai Lain 11/12?",
         "Kode 02 (Instansi Pemerintah), Kode 03 (Pemungut PPN selain Instansi Pemerintah seperti BUMN), dan Kode 04 (DPP Nilai Lain termasuk 11/12 menurut PMK 131/2024)",
         ["Kode 01 untuk seluruh penyerahan ke Instansi Pemerintah dan BUMN", "Kode 07 untuk Instansi Pemerintah dan Kode 08 untuk BUMN", "Kode 05 untuk barang non-mewah dan Kode 06 untuk ekspor"],
         "Struktur kode transaksi Faktur Pajak: 01 (normal/umum), 02 (Pemungut Instansi Pemerintah), 03 (Pemungut Lainnya seperti BUMN), 04 (DPP Nilai Lain termasuk 11/12), 05 (Besaran Tertentu), 06 (penyerahan lain/turis asing), 07 (Tidak Dipungut), 08 (Dibebaskan), 09 (Penyerahan aktiva Pasal 16D)."),
        ("PPN & SPT PPN", "A", "kasus", "",
         "PKP PT Jaya menerbitkan Faktur Pajak untuk penyerahan barang bukan mewah (PMK 131/2024) senilai Rp100.000.000 kepada pembeli di akhir bulan Oktober 2026. Paling lambat kapan Faktur Pajak wajib diunggah (upload) ke sistem DJP/Coretax agar tidak dianggap terlambat?",
         "Paling lambat tanggal 15 bulan berikutnya setelah tanggal pembuatan Faktur Pajak (15 November 2026)",
         ["Pada hari yang sama saat transaksi terjadi tanpa toleransi keterlambatan", "Paling lambat tanggal 20 bulan berikutnya", "Paling lambat akhir bulan berikutnya (30 November 2026)"],
         "Berdasarkan PER-03/PJ/2022 jo. PER-11/PJ/2022 dan ketentuan Coretax (PMK 81/2024), e-Faktur wajib diunggah dan memperoleh persetujuan DJP paling lambat tanggal 15 bulan berikutnya setelah tanggal pembuatan faktur."),
        ("PPN & SPT PPN", "A", "konsep", "",
         "Pada November 2026, PKP PT Sinar menjual BKP kepada pembeli non-PKP (konsumen akhir pedagang eceran) tanpa mengetahui NIK maupun NPWP pembeli yang menolak memberikannya. Apakah Faktur Pajak yang dibuat oleh PKP pedagang eceran tersebut tetap sah?",
         "Ya, PKP pedagang eceran dapat menerbitkan Faktur Pajak digunggung (faktur eceran) tanpa mencantumkan identitas pembeli maupun nama/tanda tangan penjual, dan Pajak Masukan terkait tetap dapat dikreditkan sesuai aturan",
         ["Tidak sah dan penjual wajib menolak transaksi jika pembeli tidak memiliki NPWP", "Wajib dicantumkan kode faktur 08 agar bebas PPN", "Pembeli non-PKP dilarang membayar PPN"],
         "Pasal 13 ayat (5a) UU PPN & PMK 81/2024 memberi kemudahan bagi PKP Pedagang Eceran yang menyerahkan langsung ke konsumen akhir untuk membuat faktur pajak (bon/struk/invoice eceran) secara digunggung."),
        ("PPN & SPT PPN", "A", "jebakan", "",
         "PT Maju (PKP) membeli 1 unit mobil sedan untuk operasional direksi dan 1 unit mobil pick-up untuk mengangkut barang dagangan. Bagaimana pengkreditan Pajak Masukan atas pembelian dan pemeliharaan mobil sedan direksi tersebut?",
         "Tidak dapat dikreditkan berdasarkan Pasal 9 ayat (8) huruf c UU PPN (kecuali merupakan barang dagangan atau disewakan)",
         ["Dapat dikreditkan 50% sejalan dengan penyusutan komersial", "Dapat dikreditkan penuh 100% selama atas nama perusahaan PT", "Dapat dikreditkan hanya apabila harga mobil di bawah Rp500.000.000"],
         "Pasal 9 ayat (8) huruf c UU PPN tetap melarang pengkreditan Pajak Masukan atas perolehan dan pemeliharaan kendaraan bermotor berupa sedan dan station wagon, kecuali merupakan barang dagangan atau disewakan."),
        ("PPh Potong/Pungut", "A", "konsep", "",
         "Sebuah perusahaan penyedia jasa ekspedisi (kurir/paket) dan showroom mobil bekas berstatus PKP memungut PPN dengan besaran tertentu 1,1% (PMK 11/2025). Bagaimana hak mereka untuk mengkreditkan Pajak Masukan atas pembelian bahan bakar, servis, atau suku cadang terkait penyerahan tersebut?",
         "Pajak Masukan atas perolehan BKP/JKP sehubungan dengan penyerahan yang dikenai PPN Besaran Tertentu Pasal 9A TIDAK DAPAT dikreditkan",
         ["Tetap dapat dikreditkan penuh 100% seperti PKP biasa", "Dapat dikreditkan sebesar 80% dari Pajak Keluaran", "Dapat dikreditkan melalui pedoman sebanding 50%"],
         "Pasal 9A ayat (2) UU PPN dan PMK 11/2025 menegaskan bahwa Pajak Masukan yang berhubungan dengan penyerahan yang menggunakan besaran tertentu tidak dapat dikreditkan."),
        ("PPN & SPT PPN", "A", "kasus", "",
         "Pada Tahun 2026, PKP PT Ekspor Indonesia mencatatkan lebih bayar PPN pada Masa Pajak Maret 2026 sebesar Rp600.000.000 yang berasal dari kegiatan ekspor BKP. Kapan PKP PT Ekspor dapat mengajukan permohonan restitusi (pengembalian) kelebihan Pajak Masukan tersebut?",
         "Dapat diajukan pada setiap masa pajak (tidak perlu menunggu akhir tahun buku) karena termasuk kegiatan ekspor BKP/JKP atau penyerahan kepada Pemungut PPN/Tidak Dipungut",
         ["Harus dikompensasikan terus dan baru boleh direstitusi pada akhir tahun buku (Masa Desember)", "Tidak boleh direstitusi karena ekspor bertarif 0%", "Hanya dapat direstitusi apabila telah berdiri minimal 5 tahun"],
         "Pasal 9 ayat (4b) UU PPN memperbolehkan permohonan restitusi pada setiap masa pajak bagi PKP yang melakukan ekspor BKP/JKP, penyerahan kepada Pemungut PPN, atau penyerahan yang PPN-nya Tidak Dipungut."),
        ("PPN & SPT PPN", "A", "konsep", "",
         "Apa perbedaan antara Nota Retur dan Nota Pembatalan dalam administrasi PPN?",
         "Nota Retur diterbitkan pembeli atas pengembalian BKP yang dibeli, sedangkan Nota Pembatalan diterbitkan penerima jasa atas pembatalan seluruh atau sebagian JKP",
         ["Nota Retur diterbitkan oleh penjual, sedangkan Nota Pembatalan diterbitkan oleh pembeli", "Nota Retur hanya untuk barang mewah, sedangkan Nota Pembatalan untuk jasa konstruksi", "Keduanya diterbitkan oleh KPP tempat PKP terdaftar"],
         "Sesuai PMK 65/2010 jo. PMK 81/2024: Nota Retur dibuat oleh pembeli BKP saat pengembalian BKP, dan Nota Pembatalan dibuat oleh penerima JKP saat pembatalan JKP (mengurangi PK penjual dan PM pembeli pada masa terjadinya pengembalian/pembatalan)."),
        ("PPN & SPT PPN", "A", "jebakan", "Klaster 5: PPN KMS & PPh 22",
         "Tuan Budi membangun rumah tinggal sendiri secara bertahap: tahap 1 bulan Mei 2026 seluas 120 m² dan tahap 2 bulan Oktober 2026 seluas 100 m² pada satu lokasi yang sama (total luas 220 m² dalam kurun waktu < 2 tahun). Apakah pembangunan tersebut terkena PPN KMS?",
         "Ya, terkena PPN KMS sebesar 2,2% dari biaya konstruksi karena pembangunan bertahap dalam jangka waktu tidak lebih dari 2 tahun diperlakukan sebagai satu kesatuan kegiatan dengan total luas >= 200 m²",
         ["Tidak, karena masing-masing tahap luasnya di bawah 200 m²", "Tidak, karena pembangunan rumah tinggal oleh orang pribadi bukan PKP dibebaskan", "Hanya tahap kedua saja yang dihitung, tahap pertama tidak terkena"],
         "Sesuai PMK 61/2022 jo. PMK 11/2025, pembangunan yang dilakukan secara bertahap dianggap merupakan satu kesatuan kegiatan sepanjang tenggang waktu antara tahapan tidak lebih dari 2 tahun (total 220 m² >= 200 m² -> kena KMS)."),
        ("PPN & SPT PPN", "A", "kasus", "",
         "PT Jasa Digital (PKP) di Jakarta memberikan jasa konsultansi teknik pembangunan sistem komputer secara online kepada klien di Jepang, di mana hasilnya dimanfaatkan langsung di luar Daerah Pabean (Jepang) sesuai rincian PMK 81/2024 (dulu PMK 32/2019). Berapa tarif PPN atas ekspor JKP tersebut?",
         "0%, karena termasuk jenis jasa yang atas ekspornya dikenai tarif PPN 0% dan Pajak Masukannya dapat dikreditkan",
         ["11% efektif karena kontrak ditandatangani oleh PT di Indonesia", "12% penuh karena termasuk jasa teknologi informasi", "Dibebaskan PPN kode 08 sehingga Pajak Masukannya hangus"],
         "PMK 81/2024 melanjutkan daftar Ekspor JKP bertarif PPN 0% (jasa maklon, jasa perbaikan/perawatan barang bergerak, jasa konstruksi luar daerah pabean, jasa teknologi informasi, jasa riset/konsultansi tertentu yang dimanfaatkan di luar daerah pabean)."),
        ("PPN & SPT PPN", "A", "konsep", "",
         "Perusahaan marketplace luar negeri (PMSE) yang ditunjuk oleh DJP sebagai Pemungut PPN PMSE wajib memungut, menyetor, dan melaporkan PPN atas pemanfaatan BKP tidak berwujud atau JKP dari luar Daerah Pabean. Berapa tarif PPN PMSE tersebut per 2026?",
         "11% efektif (12% x 11/12 dari nilai berupa uang yang dibayar oleh pembeli di Indonesia) sesuai PMK 131/2024 dan PMK 81/2024",
         ["12% penuh untuk seluruh produk digital dan streaming", "2,2% sebagai besaran tertentu PMSE", "0% karena penjual berada di luar negeri"],
         "Layanan digital PMSE (streaming, cloud, aplikasi luar negeri) bukan barang mewah, sehingga mengikuti DPP Nilai Lain 11/12 x 12% = efektif 11%."),
        ("PPN & SPT PPN", "A", "kasus", "",
         "Sebuah perusahaan menyerahkan barang kepada agen/konsinyasi pada 10 Oktober 2026. Dalam ketentuan UU PPN pasca UU Cipta Kerja (Pasal 1A UU PPN), apakah penyerahan barang secara konsinyasi masih dianggap penyerahan kena pajak saat barang dititipkan?",
         "Tidak; sejak UU Cipta Kerja, penyerahan barang secara konsinyasi tidak lagi terutang PPN saat dititipkan, melainkan baru terutang PPN pada saat barang laku terjual kepada konsumen/pembeli akhir",
         ["Ya, tetap langsung terutang PPN saat barang dikirim ke pihak penerima titipan", "Terutang PPN 50% saat dititipkan dan 50% saat terjual", "Konsinyasi dikecualikan selamanya dari PPN meski barang telah terjual"],
         "UU Cipta Kerja menghapus penyerahan barang secara konsinyasi dari cakupan Pasal 1A ayat (1) huruf g UU PPN, sehingga PPN baru terutang ketika kepemilikan berpindah kepada pembeli."),
        ("PPN & SPT PPN", "A", "konsep", "",
         "PT Konstruksi membeli bahan bangunan dan menerima Faktur Pajak Masukan yang ternyata diisi secara tidak lengkap (nama/NPWP pembeli salah dan tidak mencantumkan kode/nomor seri yang benar) sehingga dikategorikan Faktur Pajak Tidak Lengkap. Apa konsekuensinya bagi PT Konstruksi selaku pembeli?",
         "Pajak Masukan pada Faktur Pajak Tidak Lengkap tersebut TIDAK DAPAT dikreditkan oleh pembeli (Pasal 9 ayat (8) huruf f UU PPN)",
         ["Tetap dapat dikreditkan asal pembeli melampirkan bukti transfer bank", "Dapat dikreditkan sebesar 50% saja", "Pembeli dikenai denda 1% DPP melalui STP"],
         "Faktur Pajak yang tidak memenuhi syarat formal dan material (tidak lengkap/terlambat >3 bulan) tidak dapat dikreditkan Pajak Masukannya oleh pembeli, sedangkan denda 1% DPP dikenakan kepada penjual."),
        ("PPN & SPT PPN", "A", "konsep", "",
         "Dalam pengisian SPT Masa PPN (Coretax / Lampiran SPT Masa PPN), Pajak Keluaran atas transaksi dengan kode 01, 02, 03, dan 04 dilaporkan pada bagian mana dan bagaimana dampaknya pada Pajak Kurang/Lebih Bayar?",
         "Kode 01 dan 04 dihitung sebagai PPN yang harus dipungut sendiri, sedangkan Kode 02 dan 03 PPN-nya dipungut langsung oleh Pemungut PPN sehingga tidak menambah PPN yang disetor sendiri oleh PKP penjual",
         ["Semua kode 01 sampai 04 wajib disetor sendiri oleh PKP penjual lalu diminta kembali ke pemungut", "Kode 02 dan 03 dikecualikan dari pelaporan SPT Masa PPN", "Kode 04 tidak dipungut sama sekali oleh penjual"],
         "Dalam SPT Masa PPN, penyerahan kepada Pemungut PPN (kode 02 Instansi Pemerintah, kode 03 BUMN/Pemungut Lain) tetap dilaporkan di SPT penjual namun PPN-nya dipungut dan disetor langsung oleh pihak Pemungut."),
        ("PPN & SPT PPN", "A", "kasus", "",
         "PT Distributor memberikan bonus barang dagangan (pemberian cuma-cuma) dengan harga jual Rp55.000.000 dan harga pokok perolehan (HPP) sebesar Rp40.000.000. Berapa DPP Nilai Lain dan berapa PPN yang terutang atas pemberian cuma-cuma tersebut?",
         "DPP = harga pokok Rp40.000.000; atau dengan penyesuaian PMK 131/2024 (11/12 dari harga jual tanpa laba yaitu 11/12 x Rp40.000.000 x 12%) sehingga PPN efektif 11% dari harga pokok = Rp4.400.000",
         ["DPP sebesar harga jual Rp55.000.000 sehingga PPN Rp6.600.000", "Bebas PPN karena diberikan secara cuma-cuma tanpa pembayaran uang", "Dikenai tarif 2,2% dari harga jual"],
         "Pemberian cuma-cuma BKP/JKP (Pasal 1A UU PPN) memakai DPP harga jual/penggantian dikurangi laba kotor (harga pokok Rp40 juta), dan dengan skema efektif 11% (PMK 131/2024) PPN terutangnya Rp4.400.000."),
        ("PPN & SPT PPN", "B", "kasus", "",
         "PKP PT Dagang menjual barang kepada PT Pemerintah dengan nilai kontrak Rp5.550.000 SUDAH termasuk PPN (barang bukan mewah, tarif efektif 11%). Berapa DPP Nilai Lain dan PPN yang dipungut?",
         "Harga jual sebelum PPN = Rp5.000.000 (100/111 x Rp5.550.000); PPN terutang = Rp550.000 (dengan DPP Nilai Lain 11/12 x Rp5.000.000 = Rp4.583.333)",
         ["DPP = Rp5.000.000; PPN = 12% x Rp5.000.000 = Rp600.000", "PPN = 11% x Rp5.550.000 = Rp610.500", "Harga jual sebelum PPN = Rp5.550.000 / 1,12 = Rp4.955.357"],
         "Untuk BKP non-mewah, tarif efektifnya 11% sehingga untuk memisahkan PPN dari harga incl. PPN digunakan faktor 11/111 (PPN = 11/111 x Rp5.550.000 = Rp550.000; harga jual excl. PPN = Rp5.000.000)."),
        ("PPN & SPT PPN", "B", "konsep", "",
         "PT Perkebunan (PKP) memiliki penyerahan CPO (terutang PPN) dan penyerahan hasil pertanian tertentu dengan fasilitas PPN Dibebaskan. Apabila PKP menggunakan pedoman pengkreditan Pajak Masukan atas aset tetap barang modal yang digunakan bersama selama 4 tahun masa manfaat, penyesuaian ulang proporsi dilakukan...",
         "Secara tahunan setiap tahun buku selama masa manfaat aset tetap barang modal tersebut (4 tahun untuk non-bangunan atau 10 tahun untuk bangunan) pada SPT Masa paling lambat masa ketiga tahun berikutnya",
         ["Hanya sekali saja pada saat pembelian barang modal tanpa penyesuaian lagi", "Setiap bulan berdasarkan fluktuasi omzet bulanan saja", "Tidak berlaku untuk bangunan pabrik maupun gudang"],
         "Pasal 9 ayat (6) UU PPN & PMK 186/2022: PKP yang mengkreditkan Pajak Masukan barang modal yang digunakan bersama wajib menghitung kembali setiap tahun selama masa manfaat (4 tahun barang modal non-bangunan / 10 tahun tanah & bangunan)."),
        ("PPN & SPT PPN", "A", "konsep", "",
         "Apabila PKP melakukan ekspor Jasa Maklon (jasa pengolahan bahan baku milik pemesan luar negeri lalu hasilnya dikirim kembali ke luar negeri sesuai syarat PMK 81/2024), tarif PPN dan hak pengkreditan Pajak Masukannya adalah...",
         "Tarif PPN 0% dan Pajak Masukan dalam negeri yang berhubungan dengan pengerjaan jasa maklon tersebut tetap dapat dikreditkan",
         ["Tarif efektif 11% karena proses pengerjaan fisiknya berada di wilayah Indonesia", "Dibebaskan PPN (kode 08) dan Pajak Masukan tidak dapat dikreditkan", "Dikenai besaran tertentu 1,1% dari nilai jasa maklon"],
         "Jasa maklon ke luar Daerah Pabean yang memenuhi syarat (spesifikasi & bahan dari penerima di LN, hasil diekspor) termasuk Ekspor JKP tarif 0%, dan Pajak Masukannya dapat dikreditkan (PMK 81/2024)."),
    ]
    out = []
    for ch, lvl, qt, cl, txt, corr, dist, exp in specs:
        q = make_q(ch, lvl, qt, cl, txt, corr, dist, exp, rng)
        if q:
            out.append(q)
    return out


# =============================================================================
# DETERMINISTIC PARAMETRIC GENERATORS (28+ TEMPLATES ACROSS ALL 7 CHAPTERS)
# =============================================================================
COMPANIES = [
    "PT Nusantara Jaya", "PT Mitra Sejahtera", "PT Karya Mandiri", "PT Surya Abadi",
    "PT Bintang Timur", "PT Harapan Baru", "PT Mega Persada", "PT Cipta Utama",
    "PT Prima Logistik", "PT Delta Energi", "PT Bumi Makmur", "PT Sinar Masika",
    "PT Graha Sentosa", "PT Samudra Raya", "PT Lintas Teknologi", "PT Mulia Industri",
    "CV Karya Bersama", "CV Maju Lancar", "CV Teknik Mandiri", "CV Agro Lestari",
    "PT Cahaya Kencana", "PT Garuda Niaga", "PT Puncak Artha", "PT Inti Persada"
]
PERSONS = [
    "Tuan Andi", "Tuan Budi", "Tuan Dimas", "Tuan Reza", "Tuan Fajar", "Tuan Raka",
    "Tuan Hendra", "Tuan Yoga", "Tuan Bagus", "Tuan Arif", "Nona Sari", "Ibu Ratna",
    "Ibu Maya", "Ibu Lina", "Tuan Kevin", "Tuan Wahyu", "Nona Dinda", "Tuan Gilang"
]
MONTHS = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]

def pph17(pkp: int) -> int:
    if pkp <= 0:
        return 0
    tax = 0
    brackets = [
        (60_000_000, 5),
        (250_000_000, 15),
        (500_000_000, 25),
        (5_000_000_000, 30),
        (10**15, 35),
    ]
    prev = 0
    for limit, pct in brackets:
        if pkp <= prev:
            break
        slice_amt = min(pkp, limit) - prev
        tax += slice_amt * pct // 100
        prev = limit
    return tax

def gen_bea_meterai(rng: random.Random, needed: int) -> list[dict]:
    res = []
    seen = set()
    attempts = 0
    while len(res) < needed and attempts < 2000:
        attempts += 1
        mode = attempts % 4
        comp = rng.choice(COMPANIES)
        month = rng.choice(MONTHS[:10])
        if mode == 0:
            # Multi-document Bea Meterai total
            n_pas5 = rng.randint(1, 3)
            n_gt5 = rng.randint(1, 5)
            val_gt = rng.choice([5_100_000, 6_500_000, 8_000_000, 12_500_000, 25_000_000])
            n_perj = rng.randint(1, 3)
            rangkap = rng.choice([2, 3])
            n_cek = rng.randint(0, 2)
            n_gaji = rng.randint(1, 4)
            correct = (n_gt5 + n_perj * rangkap + n_cek) * 10_000
            d1 = (n_pas5 + n_gt5 + n_perj * rangkap + n_cek) * 10_000  # trap: counting Rp5jt
            d2 = (n_gt5 + n_perj + n_cek) * 10_000  # trap: counting perjanjian only 1 rangkap
            d3 = (n_gt5 + n_perj * rangkap + n_cek + n_gaji) * 10_000  # trap: counting tanda terima gaji
            d4 = correct + 10_000
            extra_cek = f", ({n_cek} lembar bilyet giro senilai Rp4.000.000)" if n_cek else ""
            txt = (f"Pada {month} 2026, {comp} membuat dokumen-dokumen berikut: "
                   f"({n_pas5} lembar kuitansi bernilai pas Rp5.000.000), "
                   f"({n_gt5} lembar kuitansi bernilai masing-masing {rp(val_gt)}), "
                   f"({n_perj} perjanjian sewa bernilai Rp3.000.000 yang masing-masing dibuat dalam {rangkap} rangkap asli)"
                   f"{extra_cek}, serta ({n_gaji} tanda terima gaji karyawan Rp9.000.000). "
                   f"Berapa total Bea Meterai yang terutang?")
            exp = (f"Kuitansi pas Rp5.000.000 = Rp0 (harus > Rp5 jt); {n_gt5} kuitansi > Rp5 jt = {rp(n_gt5*10_000)}; "
                   f"{n_perj} perjanjian x {rangkap} rangkap (tanpa batas nilai) = {rp(n_perj*rangkap*10_000)}; "
                   f"bilyet giro {n_cek} x Rp10.000 = {rp(n_cek*10_000)}; tanda terima gaji dikecualikan = Rp0. Total = {rp(correct)} (UU 10/2020).")
            q = make_q("Bea Meterai", "A", "hitungan", "Klaster 1: Bea Meterai", txt, rp(correct),
                       [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        elif mode == 1:
            # Pemeteraian kemudian
            n_obj = rng.randint(1, 6)
            n_non = rng.randint(1, 4)
            correct = n_obj * 20_000 + n_non * 10_000
            d1 = (n_obj + n_non) * 10_000  # trap: lupa denda 100%
            d2 = (n_obj + n_non) * 20_000  # trap: denda 100% ke non-objek
            d3 = n_obj * 20_000  # trap: mengira non-objek tetap Rp0
            d4 = n_obj * 30_000 + n_non * 10_000
            txt = (f"Dalam sidang gugatan perdata pada {month} 2026, {comp} mengajukan alat bukti berupa: "
                   f"(i) {n_obj} dokumen surat perjanjian tahun 2023 yang sejak awal terutang namun belum dibubuhi meterai, dan "
                   f"(ii) {n_non} dokumen surat keterangan kerja yang sejak awal bukan objek Bea Meterai. "
                   f"Berapa total biaya pemeteraian kemudian yang harus dilunasi?")
            exp = (f"{n_obj} dokumen objek belum bermeterai: {n_obj} x (Rp10.000 + denda 100% Rp10.000) = {rp(n_obj*20_000)}. "
                   f"{n_non} dokumen bukan objek dipakai sebagai alat bukti di pengadilan: {n_non} x Rp10.000 (tanpa denda) = {rp(n_non*10_000)}. Total = {rp(correct)} (Pasal 17–18 UU 10/2020).")
            q = make_q("Bea Meterai", "A", "hitungan", "Klaster 1: Bea Meterai", txt, rp(correct),
                       [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        elif mode == 2:
            # SKP Pemungut lalai memungut/menyetor
            n_doc = rng.choice([40, 65, 85, 110, 150, 220, 350, 480, 620, 750])
            pokok = n_doc * 10_000
            correct = pokok * 2
            d1 = pokok
            d2 = pokok + pokok * 75 // 100
            d3 = pokok * 3
            d4 = pokok + 500_000
            txt = (f"Pada {month} 2026, {comp} sebagai Pemungut Bea Meterai elektronik lalai tidak memungut dan tidak menyetor "
                   f"Bea Meterai atas {n_doc} dokumen surat berharga yang difasilitasinya. "
                   f"Berapa total tagihan dalam Surat Ketetapan Pajak (SKP) sesuai Pasal 11 UU 10/2020?")
            exp = f"Pokok = {n_doc} x Rp10.000 = {rp(pokok)}. Sanksi pemungut tidak memungut/menyetor = 100% ({rp(pokok)}). Total tagihan SKP = {rp(correct)}."
            q = make_q("Bea Meterai", "A", "hitungan", "Klaster 1: Bea Meterai", txt, rp(correct),
                       [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        else:
            # Pihak & saat terutang skenario acak
            scenarios = [
                ("cek", "Rp" + fmt_num(rng.choice([15_000_000, 30_000_000, 75_000_000])),
                 f"{comp} sebagai penerbit, pada saat cek selesai dibuat",
                 [f"{rng.choice(PERSONS)} sebagai penerima cek, saat cek dicairkan di bank",
                  f"{comp} sebagai penerbit, pada saat cek diserahkan ke bank",
                  f"Ditanggung bersama 50:50 oleh penerbit dan penerima"]),
                ("bilyet giro", "Rp" + fmt_num(rng.choice([22_000_000, 50_000_000, 95_000_000])),
                 f"{comp} sebagai penerbit, pada saat bilyet giro selesai dibuat",
                 [f"{rng.choice(PERSONS)} sebagai penerima, saat bilyet giro jatuh tempo kliring",
                  f"Bank penerbit, saat dana dipindahbukukan",
                  f"{comp} sebagai penerbit, pada saat ditandatangani penerima"]),
                ("kuitansi pelunasan tunai", "Rp" + fmt_num(rng.choice([6_200_000, 9_500_000, 14_000_000])),
                 f"{rng.choice(PERSONS)} sebagai penerima kuitansi, pada saat kuitansi diserahkan kepadanya",
                 [f"{comp} sebagai pembuat kuitansi, pada saat kuitansi selesai dicetak",
                  f"{comp} sebagai pembuat kuitansi, pada saat uang diterima di kasir",
                  f"{rng.choice(PERSONS)} sebagai pembayar, 15 hari setelah penyerahan"]),
            ]
            doc_t, nom, corr, dist = rng.choice(scenarios)
            txt = f"Pada {month} 2026, {comp} menerbitkan {doc_t} bernilai nominal {nom}. Siapakah pihak yang terutang Bea Meterai dan kapan saat terutangnya?"
            exp = "Berdasarkan Pasal 8 & 9 UU 10/2020: surat berharga (cek/bilyet giro) terutang saat selesai dibuat oleh penerbitnya; sedangkan kuitansi > Rp5 jt terutang saat diserahkan dan ditanggung penerima dokumen."
            q = make_q("Bea Meterai", "A", "kasus", "Klaster 1: Bea Meterai", txt, corr, dist, exp, rng)

        if q and q["text"] not in seen:
            seen.add(q["text"])
            res.append(q)
    return res

def gen_kup(rng: random.Random, needed: int) -> list[dict]:
    res = []
    seen = set()
    attempts = 0
    while len(res) < needed and attempts < 4000:
        attempts += 1
        mode = attempts % 8
        comp = rng.choice(COMPANIES)
        month = rng.choice(MONTHS[:9])
        if mode == 0:
            # Denda terlambat lapor SPT Pasal 7
            n_badan = rng.choice([0, 1])
            n_op = rng.choice([0, 1, 2]) if n_badan == 0 else rng.choice([0, 1])
            n_ppn = rng.randint(1, 3)
            n_pph21 = rng.randint(1, 3)
            if n_badan + n_op == 0:
                n_badan = 1
            correct = n_badan * 1_000_000 + n_op * 100_000 + n_ppn * 500_000 + n_pph21 * 100_000
            d1 = (n_badan + n_op + n_ppn + n_pph21) * 100_000
            d2 = n_badan * 500_000 + n_op * 100_000 + n_ppn * 500_000 + n_pph21 * 100_000
            d3 = n_badan * 1_000_000 + n_op * 500_000 + n_ppn * 500_000 + n_pph21 * 500_000
            d4 = correct + 400_000
            parts_desc = []
            if n_badan: parts_desc.append(f"{n_badan} SPT Tahunan PPh Badan")
            if n_op: parts_desc.append(f"{n_op} SPT Tahunan PPh Orang Pribadi")
            parts_desc.append(f"{n_ppn} SPT Masa PPN")
            parts_desc.append(f"{n_pph21} SPT Masa PPh Pasal 21/23")
            txt = (f"Sepanjang {month} 2026, tercatat keterlambatan penyampaian SPT tanpa izin perpanjangan oleh wajib pajak berikut: "
                   + ", ".join(parts_desc) + f". Berapa total sanksi administrasi berupa denda Pasal 7 UU KUP yang ditagih?")
            exp = (f"Tarif denda Pasal 7 UU KUP: SPT Tahunan Badan Rp1.000.000, SPT Tahunan OP Rp100.000, "
                   f"SPT Masa PPN Rp500.000, dan SPT Masa lainnya Rp100.000. Total = {rp(correct)}.")
            q = make_q("KUP, PPSP & Pengadilan Pajak", "A", "hitungan", "Klaster 2: Angka Kunci KUP", txt, rp(correct),
                       [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        elif mode == 1:
            # Bunga Pembetulan / Telat Bayar (Pasal 8(2a) / 9(2a))
            tax = rng.choice([50_000_000, 80_000_000, 100_000_000, 120_000_000, 150_000_000, 200_000_000, 250_000_000, 300_000_000])
            full_m = rng.randint(2, 10)
            extra_days = rng.randint(3, 18)
            billed_m = min(24, full_m + 1)
            rate_bp = rng.choice([98, 101, 104, 108, 112])  # e.g. 1.01% = 101 bp
            later_bp = rate_bp + rng.choice([8, 12])
            correct = billed_m * rate_bp * (tax // 10_000)
            d1 = full_m * rate_bp * (tax // 10_000)  # trap: tidak membulatkan bagian bulan
            d2 = billed_m * later_bp * (tax // 10_000)  # trap: pakai tarif bulan bayar
            d3 = billed_m * 200 * (tax // 10_000)  # trap: pakai tarif lama 2%
            d4 = correct + rate_bp * (tax // 10_000)
            rate_str = f"{rate_bp/100:.2f}%".replace(".", ",")
            later_str = f"{later_bp/100:.2f}%".replace(".", ",")
            txt = (f"Pada 2026, {comp} melakukan pembetulan sendiri SPT Masa PPh yang menimbulkan kurang bayar sebesar {rp(tax)}. "
                   f"Jangka waktu keterlambatan sejak jatuh tempo penyetoran sampai tanggal pelunasan adalah {full_m} bulan {extra_days} hari. "
                   f"Jika tarif bunga KMK Pasal 8 ayat (2a) pada saat dimulainya penghitungan sebesar {rate_str}/bulan dan pada saat pelunasan sebesar {later_str}/bulan, berapa sanksi bunga dalam STP?")
            exp = (f"{full_m} bulan {extra_days} hari dibulatkan ke atas menjadi {billed_m} bulan (bagian bulan dihitung penuh 1 bulan). "
                   f"Tarif memakai KMK saat awal penghitungan ({rate_str}): {billed_m} x {rate_str} x {rp(tax)} = {rp(correct)}.")
            q = make_q("KUP, PPSP & Pengadilan Pajak", "A", "hitungan", "", txt, rp(correct),
                       [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        elif mode == 2:
            # Bunga SKPKB Pasal 13(2) dengan cap 24 bulan
            tax = rng.choice([100_000_000, 150_000_000, 200_000_000, 250_000_000, 300_000_000, 400_000_000, 500_000_000])
            actual_m = rng.randint(25, 36)
            rate_bp = rng.choice([178, 180, 184, 188, 192])  # ~1.84%
            correct = 24 * rate_bp * (tax // 10_000)
            d1 = actual_m * rate_bp * (tax // 10_000)  # trap: lupa batas maksimal 24 bulan
            d2 = 24 * 200 * (tax // 10_000)  # trap: 2% lama
            d3 = 12 * rate_bp * (tax // 10_000)  # trap: 12 bulan
            d4 = 25 * rate_bp * (tax // 10_000)
            rate_str = f"{rate_bp/100:.2f}%".replace(".", ",")
            txt = (f"KPP menerbitkan SKPKB Pasal 13 ayat (2) atas PPh Badan {comp} dengan pokok pajak kurang bayar sebesar {rp(tax)}. "
                   f"Rentang waktu dari berakhirnya tahun pajak hingga terbitnya SKPKB adalah {actual_m} bulan. "
                   f"Apabila tarif bunga KMK Pasal 13 ayat (2) pada awal penghitungan adalah {rate_str}/bulan, berapa besar sanksi bunga dalam SKPKB?")
            exp = f"Meski keterlambatan mencapai {actual_m} bulan, sanksi bunga Pasal 13 ayat (2) UU KUP dibatasi paling lama 24 bulan: 24 x {rate_str} x {rp(tax)} = {rp(correct)}."
            q = make_q("KUP, PPSP & Pengadilan Pajak", "A", "hitungan", "", txt, rp(correct),
                       [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        elif mode == 3:
            # SKPKB Khusus 75% vs SKPKBT 100%
            pokok = rng.choice([40_000_000, 60_000_000, 80_000_000, 120_000_000, 160_000_000, 240_000_000, 320_000_000])
            sub = attempts % 2
            if sub == 0:
                sanksi = pokok * 75 // 100
                total = pokok + sanksi
                d1 = pokok  # 100% kenaikan (aturan lama)
                d2 = pokok // 2  # 50%
                d3 = pokok * 30 // 100
                d4 = pokok + pokok * 50 // 100
                txt = (f"Dalam pemeriksaan pada {month} 2026, ditemukan bahwa {comp} sudah memungut PPN sebesar {rp(pokok)} dari pembelinya, "
                       f"namun sengaja tidak menyetorkan dan tidak melaporkannya dalam SPT Masa PPN. "
                       f"Berapa sanksi kenaikan Pasal 13 ayat (3) UU KUP (setelah UU HPP) yang dikenakan dalam SKPKB?")
                exp = f"Pasca UU HPP, sanksi kenaikan Pasal 13 ayat (3) UU KUP atas PPN/PPnBM atau PPh Potput yang tidak/kurang disetor adalah 75% (turun dari 100%): 75% x {rp(pokok)} = {rp(sanksi)} (total pokok+sanksi = {rp(total)})."
                q = make_q("KUP, PPSP & Pengadilan Pajak", "A", "hitungan", "", txt, rp(sanksi),
                           [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
            else:
                sanksi = pokok
                total = pokok * 2
                d1 = pokok + pokok * 75 // 100
                d2 = pokok + pokok // 2
                d3 = pokok
                d4 = pokok * 3
                txt = (f"Setelah SKPKB dilunasi, pada {month} 2026 DJP menemukan data baru (novum) yang sebelumnya belum terungkap dalam pemeriksaan {comp}, "
                       f"mengakibatkan tambahan pajak terutang sebesar {rp(pokok)}. Berapa total pokok dan sanksi kenaikan dalam SKPKBT Pasal 15 UU KUP?")
                exp = f"Data baru setelah SKP diterbitkan ditagih menggunakan SKPKBT (Pasal 15 UU KUP) dengan sanksi kenaikan 100%: {rp(pokok)} + {rp(pokok)} = {rp(total)}."
                q = make_q("KUP, PPSP & Pengadilan Pajak", "B", "hitungan", "", txt, rp(total),
                           [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        elif mode == 4:
            # Keberatan 30% vs Banding 60%
            skpkb = rng.choice([400_000_000, 500_000_000, 600_000_000, 800_000_000, 1_000_000_000])
            setuju = rng.choice([50_000_000, 100_000_000, 150_000_000, 200_000_000])
            if setuju >= skpkb:
                setuju = skpkb // 4
            sk_keb = skpkb - rng.choice([0, 50_000_000, 100_000_000])
            if attempts % 2 == 0:
                # Tidak banding -> denda keberatan 30%
                base = sk_keb - setuju
                correct = base * 30 // 100
                d1 = base * 50 // 100  # aturan lama 50%
                d2 = base * 60 // 100  # denda banding
                d3 = sk_keb * 30 // 100  # lupa kurangi yang disetujui/dibayar
                d4 = base * 75 // 100
                txt = (f"{comp} menerima SKPKB sebesar {rp(skpkb)}, hanya menyetujui dan melunasi {rp(setuju)} sebelum mengajukan keberatan. "
                       f"SK Keberatan menetapkan pajak terutang menjadi {rp(sk_keb)}, dan {comp} tidak mengajukan banding. "
                       f"Berapa sanksi denda Pasal 25 ayat (9) UU KUP yang harus dibayar?")
                exp = f"Denda keberatan (UU HPP) = 30% x (SK Keberatan - jumlah dibayar sebelum keberatan) = 30% x ({rp(sk_keb)} - {rp(setuju)}) = {rp(correct)}."
                q = make_q("KUP, PPSP & Pengadilan Pajak", "A", "hitungan", "", txt, rp(correct),
                           [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
            else:
                # Ajukan banding -> gugurkan 30%, kena 60%
                putusan = sk_keb - rng.choice([0, 50_000_000])
                base = putusan - setuju
                correct = base * 60 // 100
                d1 = base  # aturan lama 100%
                d2 = base * 30 // 100 + base * 60 // 100  # salah menjumlah denda keberatan + banding
                d3 = putusan * 60 // 100  # lupa kurangi setuju
                d4 = base * 30 // 100
                txt = (f"{comp} menerima SKPKB sebesar {rp(skpkb)} (menyetujui dan membayar {rp(setuju)} sebelum keberatan). "
                       f"Keberatan menetapkan pajak {rp(sk_keb)}, lalu {comp} mengajukan banding. Putusan Pengadilan Pajak menetapkan pajak menjadi {rp(putusan)}. "
                       f"Berapa total sanksi administrasi denda atas sengketa tersebut?")
                exp = f"Pengajuan banding menggugurkan denda keberatan 30%, sehingga yang dikenakan hanya denda banding Pasal 27 ayat (5d) = 60% x ({rp(putusan)} - {rp(setuju)}) = {rp(correct)}."
                q = make_q("KUP, PPSP & Pengadilan Pajak", "A", "hitungan", "", txt, rp(correct),
                           [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        elif mode == 5:
            # Bukper 100% vs Pasal 44B (1x / 3x / 4x)
            rugi = rng.choice([100_000_000, 150_000_000, 200_000_000, 250_000_000, 300_000_000, 450_000_000, 600_000_000])
            pasal_choice = rng.choice([("Pasal 38 (kealpaan)", 1), ("Pasal 39 (kesengajaan)", 3), ("Pasal 39A (faktur pajak fiktif)", 4), ("Bukti Permulaan Pasal 8 ayat (3)", 1)])
            label, mult = pasal_choice
            if "Bukti Permulaan" in label:
                correct = rugi * 2
                d1 = rugi + rugi * 150 // 100  # lama 150%
                d2 = rugi + rugi * 75 // 100
                d3 = rugi * 4
                d4 = rugi * 3
                txt = (f"Sedang dilakukan Pemeriksaan Bukti Permulaan terhadap {comp} atas dugaan kerugian pendapatan negara sebesar {rp(rugi)}. "
                       f"Sebelum pemberitahuan penyidikan ke Penuntut Umum, {comp} mengungkapkan ketidakbenaran perbuatan (Pasal 8 ayat (3) UU KUP). Berapa total yang harus dilunasi?")
                exp = f"Pasca UU Cipta Kerja/HPP, Pasal 8 ayat (3) dikenai pokok + denda 100% (turun dari 150%): {rp(rugi)} + {rp(rugi)} = {rp(correct)}."
            else:
                correct = rugi * (1 + mult)
                d1 = rugi * mult  # hanya dendanya tanpa pokok
                d2 = rugi * (2 if mult != 1 else 4)
                d3 = rugi * (5 if mult != 4 else 2)
                d4 = rugi + rugi * 75 // 100
                txt = (f"Direktur {comp} ditetapkan sebagai tersangka tindak pidana perpajakan {label} dengan kerugian pendapatan negara sebesar {rp(rugi)}. "
                       f"Untuk menghentikan penyidikan sesuai mekanisme ultimum remedium Pasal 44B UU KUP, berapa total pokok pajak dan sanksi denda yang wajib dilunasi?")
                exp = f"Pasal 44B UU KUP: pelunasan pokok pajak ({rp(rugi)}) ditambah denda {mult}x ({rp(rugi*mult)}) = {rp(correct)}."
            q = make_q("KUP, PPSP & Pengadilan Pajak", "B" if "39A" in label else "A", "hitungan", "", txt, rp(correct),
                       [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        elif mode == 6:
            # PMK 28/2026 Restitusi 17D eligibility
            sub = attempts % 3
            if sub == 0:
                lb = rng.choice([75_000_000, 95_000_000, 115_000_000, 140_000_000])
                p = rng.choice(PERSONS)
                ok = lb <= 100_000_000
                corr = ("Memenuhi syarat Pasal 17D; SKPPKP diterbitkan paling lama 15 hari kerja" if ok
                        else "Tidak memenuhi batas Pasal 17D (maks. Rp100 juta); diproses pemeriksaan normal maksimal 12 bulan")
                dists = [
                    "Memenuhi syarat Pasal 17D dengan batas maksimal Rp500 juta (SKPPKP 1 bulan)" if ok else "Memenuhi syarat Pasal 17D; SKPPKP diterbitkan paling lama 15 hari kerja",
                    "Tidak memenuhi syarat karena usahawan OP dilarang mengajukan Pasal 17D" if ok else "Memenuhi syarat Pasal 17D karena batas OP usahawan adalah Rp200 juta",
                    "Otomatis langsung cair tanpa penelitian dalam 3 hari kerja"
                ]
                txt = f"Pada {month} 2026, {p} (Orang Pribadi usahawan, bukan kriteria tertentu) menyampaikan SPT Tahunan PPh dengan lebih bayar sebesar {rp(lb)} dan memilih pengembalian pendahuluan Pasal 17D. Berdasarkan PMK 28/2026, bagaimana status permohonannya?"
                exp = f"Berdasarkan PMK 28/2026 (berlaku 1 Mei 2026), batas lebih bayar Pasal 17D untuk OP usaha/pekerja bebas adalah maks. Rp100.000.000 dengan penyelesaian SKPPKP 15 hari kerja."
                q = make_q("KUP, PPSP & Pengadilan Pajak", "A", "kasus", "Klaster 2: Angka Kunci KUP", txt, corr, dists, exp, rng)
            elif sub == 1:
                omzet = rng.choice([35, 45, 55])
                lb = rng.choice([800_000_000, 950_000_000, 1_150_000_000])
                ok = (omzet <= 50) and (lb <= 1_000_000_000)
                corr = ("Memenuhi syarat Pasal 17D; SKPPKP diterbitkan paling lama 1 bulan" if ok
                        else "Tidak memenuhi batas Pasal 17D PMK 28/2026 (omzet badan maks. Rp50 M dan lebih bayar maks. Rp1 M)")
                dists = [
                    "Ditolak karena batas lebih bayar Badan hanya Rp100 juta" if ok else "Memenuhi syarat Pasal 17D karena batas lebih bayar Badan adalah Rp5 miliar",
                    "Diproses dalam 15 hari kerja sama seperti Orang Pribadi" if ok else "Tetap cair sebagian Rp1 miliar tanpa pemeriksaan",
                    "Diputus paling lama 4 bulan dengan sanksi bunga 5%"
                ]
                txt = f"{comp} (Wajib Pajak Badan berperedaran bruto Rp{omzet} miliar setahun, bukan kriteria tertentu) mengajukan restitusi pendahuluan Pasal 17D atas lebih bayar SPT Tahunan Badan sebesar {rp(lb)}. Bagaimana statusnya menurut PMK 28/2026?"
                exp = "PMK 28/2026 mensyaratkan Badan dengan peredaran bruto s.d. Rp50 miliar dan jumlah lebih bayar paling banyak Rp1 miliar untuk fasilitas Pasal 17D (SKPPKP maks. 1 bulan)."
                q = make_q("KUP, PPSP & Pengadilan Pajak", "A", "kasus", "Klaster 2: Angka Kunci KUP", txt, corr, dists, exp, rng)
            else:
                penyerahan = rng.choice([3_600_000_000, 4_100_000_000, 4_600_000_000])
                lb = rng.choice([850_000_000, 950_000_000, 1_250_000_000])
                ok = (penyerahan <= 4_200_000_000) and (lb <= 1_000_000_000)
                corr = ("Dapat diproses melalui Pasal 17D (SKPPKP paling lama 1 bulan)" if ok
                        else "Tidak dapat melalui Pasal 17D karena melebihi batas PMK 28/2026 (lebih bayar <= Rp1 M DAN penyerahan <= Rp4,2 M)")
                dists = [
                    "Tidak dapat karena batas lebih bayar PPN hanyalah Rp100 juta" if ok else "Dapat diproses karena batas PPN Pasal 17D adalah Rp5 miliar",
                    "Hanya berlaku bagi PKP eksportir yang memiliki omzet di atas Rp50 miliar",
                    "SKPPKP diterbitkan dalam 15 hari kerja tanpa verifikasi"
                ]
                txt = f"PKP {comp} (berisiko rendah / Pasal 17D, bukan kriteria tertentu) melaporkan SPT Masa PPN pada {month} 2026 dengan jumlah penyerahan {rp(penyerahan)} dan lebih bayar PPN sebesar {rp(lb)}. Berdasarkan PMK 28/2026, apakah permohonan Pasal 17D tersebut memenuhi syarat?"
                exp = "PMK 28/2026 menetapkan batas restitusi pendahuluan PPN Pasal 17D: jumlah lebih bayar maks. Rp1 miliar DAN jumlah penyerahan maks. Rp4,2 miliar per masa."
                q = make_q("KUP, PPSP & Pengadilan Pajak", "A", "kasus", "Klaster 2: Angka Kunci KUP", txt, corr, dists, exp, rng)
        else:
            # Denda Faktur Pajak 1% DPP (Pasal 14 ayat 4) & PPSP timeline
            if attempts % 2 == 0:
                dpp = rng.choice([120_000_000, 180_000_000, 250_000_000, 350_000_000, 420_000_000, 650_000_000, 900_000_000])
                correct = dpp // 100
                d1 = dpp * 2 // 100  # lama 2%
                d2 = dpp * 11 // 100
                d3 = 500_000
                d4 = dpp * 5 // 1000
                txt = (f"Pada {month} 2026, {comp} (PKP) melakukan penyerahan BKP dengan DPP sebesar {rp(dpp)}, namun lalai tidak menerbitkan Faktur Pajak tepat waktu. "
                       f"Berapa sanksi denda Pasal 14 ayat (4) UU KUP yang ditagih melalui STP?")
                exp = f"Sejak UU Cipta Kerja/HPP, denda Pasal 14 ayat (4) UU KUP atas tidak membuat/terlambat membuat Faktur Pajak adalah 1% dari DPP: 1% x {rp(dpp)} = {rp(correct)}."
                q = make_q("KUP, PPSP & Pengadilan Pajak", "A", "hitungan", "", txt, rp(correct),
                           [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
            else:
                tgl_jt = rng.randint(1, 5)
                # Teguran +7d, SP +21d, Sita +2d, Pengumuman +14d, Lelang +14d
                tgl_teg = tgl_jt + 7
                tgl_sp = tgl_teg + 21
                txt = (f"SKPKB {comp} jatuh tempo pada tanggal {tgl_jt} Oktober 2026 (31 hari dalam Oktober) namun belum dilunasi. "
                       f"Paling cepat tanggal berapa Surat Teguran diterbitkan, dan kapan Surat Paksa dapat diterbitkan setelah Surat Teguran (bila bukan penagihan seketika)?")
                corr = f"Surat Teguran {tgl_teg} Oktober 2026 (7 hari setelah JT); Surat Paksa {tgl_sp} Oktober 2026 (21 hari setelah Teguran)"
                d1 = f"Surat Teguran {tgl_jt+14} Oktober 2026; Surat Paksa 7 hari setelah Teguran"
                d2 = f"Surat Teguran {tgl_teg} Oktober 2026; Surat Paksa {tgl_teg+14} Oktober 2026 (14 hari setelah Teguran)"
                d3 = f"Surat Teguran {tgl_jt+21} Oktober 2026; Surat Paksa 2 x 24 jam setelah Teguran"
                exp = f"Pola PPSP (7–21–2x24–14–14): Surat Teguran terbit 7 hari setelah jatuh tempo ({tgl_jt}+7 = {tgl_teg} Okt), lalu Surat Paksa 21 hari setelah Surat Teguran ({tgl_teg}+21 = {tgl_sp} Okt)."
                q = make_q("KUP, PPSP & Pengadilan Pajak", "A", "kasus", "Klaster 2: Angka Kunci KUP", txt, corr, [d1, d2, d3], exp, rng)

        if q and q["text"] not in seen:
            seen.add(q["text"])
            res.append(q)
    return res

def gen_pbb(rng: random.Random, needed: int) -> list[dict]:
    res = []
    seen = set()
    attempts = 0
    while len(res) < needed and attempts < 2000:
        attempts += 1
        mode = attempts % 4
        comp = rng.choice(COMPANIES)
        if mode == 0:
            # PBB-P5L Perkebunan / Pertambangan / Perhutanan (NJOP - 12jt) * 0.2%
            ha = rng.choice([10, 20, 25, 40, 50, 60, 80, 100, 120, 150, 200])
            njop_m2 = rng.choice([20_000, 25_000, 30_000, 40_000, 50_000, 60_000])
            bumi = ha * 10_000 * njop_m2
            bang_base = rng.choice([1_000_000_000, 2_000_000_000, 3_000_000_000, 5_000_000_000, 8_000_000_000])
            bang = bang_base + 12_000_000  # so total - 12jt is super clean!
            total_njop = bumi + bang
            dasar = total_njop - 12_000_000
            correct = dasar * 2 // 1000
            d1 = total_njop * 2 // 1000  # lupa kurangi NJOPTKP
            d2 = dasar * 5 // 1000  # lupa dikali NJKP 40%
            d3 = dasar * 1 // 1000  # pakai NJKP 20%
            d4 = dasar * 4 // 1000
            sektor = rng.choice(["perkebunan", "perhutanan", "pertambangan minerba"])
            txt = (f"{comp} (objek PBB-P5L sektor {sektor}) menguasai areal seluas {ha} hektare dengan NJOP bumi {rp(njop_m2)}/m², "
                   f"serta bangunan operasional dengan NJOP {rp(bang)}. Apabila NJOPTKP sebesar Rp12.000.000, berapa PBB-P5L terutang?")
            exp = (f"Luas = {ha} ha = {fmt_num(ha*10_000)} m² x {rp(njop_m2)} = {rp(bumi)}. "
                   f"Total NJOP = {rp(total_njop)}. Dikurangi NJOPTKP Rp12 jt = {rp(dasar)}. "
                   f"PBB = 0,5% x 40% (0,2%) x {rp(dasar)} = {rp(correct)}.")
            q = make_q("PBB-P5L", "B", "hitungan", "Klaster 3: PBB-P5L", txt, rp(correct),
                       [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        elif mode == 1:
            # Sektor lainnya (< 1 M -> NJKP 20% vs >= 1 M -> NJKP 40%)
            is_small = (attempts % 2 == 0)
            if is_small:
                dasar = rng.choice([200_000_000, 350_000_000, 500_000_000, 750_000_000, 900_000_000])
                total_njop = dasar + 12_000_000
                correct = dasar // 1000  # 0.5% * 20% = 0.1%
                d1 = dasar * 2 // 1000  # salah pakai 40%
                d2 = total_njop // 1000  # lupa NJOPTKP
                d3 = dasar * 5 // 1000
                d4 = dasar // 500 + 100_000
                note = "NJKP 20% karena NJOP sektor lainnya di bawah Rp1 miliar (PP 25/2002)"
            else:
                dasar = rng.choice([1_200_000_000, 1_800_000_000, 2_500_000_000, 4_000_000_000])
                total_njop = dasar + 12_000_000
                correct = dasar * 2 // 1000  # 0.5% * 40% = 0.2%
                d1 = dasar // 1000  # salah pakai 20%
                d2 = total_njop * 2 // 1000
                d3 = dasar * 5 // 1000
                d4 = dasar * 4 // 1000
                note = "NJKP 40% karena NJOP sektor lainnya mencapai >= Rp1 miliar (PP 25/2002)"
            txt = (f"Sebuah fasilitas jaringan pipa/kabel bawah laut milik {comp} (PBB-P5L sektor lainnya) memiliki total NJOP sebesar {rp(total_njop)} "
                   f"dengan NJOPTKP Rp12.000.000. Berapa PBB-P5L terutang?")
            exp = f"Dasar = {rp(total_njop)} - Rp12.000.000 = {rp(dasar)}. Memakai {note}, sehingga PBB = {rp(correct)}."
            q = make_q("PBB-P5L", "B", "hitungan", "Klaster 3: PBB-P5L", txt, rp(correct),
                       [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        elif mode == 2:
            # Denda telat bayar PBB 2%/bln maks 24 bln
            pbb = rng.choice([50_000_000, 80_000_000, 120_000_000, 150_000_000, 200_000_000, 300_000_000, 450_000_000])
            months = rng.choice([3, 5, 8, 12, 18, 24, 28, 32])
            eff_m = min(24, months)
            correct = eff_m * 2 * pbb // 100
            d1 = months * 2 * pbb // 100 if months > 24 else (eff_m + 2) * 2 * pbb // 100
            d2 = eff_m * pbb // 100
            d3 = pbb * 30 // 100
            d4 = pbb * 75 // 100
            txt = (f"{comp} terlambat melunasi SPPT PBB-P5L dengan pokok pajak {rp(pbb)} selama {months} bulan setelah tanggal jatuh tempo. "
                   f"Berapa sanksi denda administrasi Pasal 11 ayat (3) UU PBB yang diterbitkan melalui STP?")
            exp = f"Denda telat bayar PBB = 2% per bulan (maksimal 24 bulan). Efektif {eff_m} bulan x 2% x {rp(pbb)} = {rp(correct)}."
            q = make_q("PBB-P5L", "B", "hitungan", "Klaster 3: PBB-P5L", txt, rp(correct),
                       [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        else:
            # Pengurangan PBB PMK 129/2023 + upayanya
            pbb = rng.choice([100_000_000, 200_000_000, 400_000_000, 600_000_000, 800_000_000])
            is_disaster = (attempts % 2 == 0)
            if is_disaster:
                pct = 100
                reason = "mengalami bencana alam letusan gunung/gempa bumi yang menghancurkan seluruh areal konsesinya"
                bayar = 0
                d1 = pbb * 25 // 100  # salah kira maks 75%
                d2 = pbb * 50 // 100
                d3 = pbb * 75 // 100
                d4 = pbb
            else:
                pct = 75
                reason = "mengalami kerugian komersial dan kesulitan likuiditas berat selama tahun berjalan (masih punya tunggakan tahun lalu)"
                bayar = pbb * 25 // 100
                d1 = 0  # salah kira maks 100%
                d2 = pbb * 50 // 100
                d3 = pbb  # salah kira ditolak karena ada tunggakan
                d4 = pbb * 75 // 100
            txt = (f"{comp} memiliki SPPT PBB-P5L sebesar {rp(pbb)} dan {reason}. "
                   f"Apabila DJP mengabulkan pengurangan maksimal berdasarkan PMK 129/2023, berapa PBB yang masih harus dibayar {comp}?")
            exp = f"PMK 129/2023 (menghapus syarat bebas tunggakan) memberikan pengurangan PBB maks. 75% untuk kondisi rugi/likuiditas dan maks. 100% untuk bencana alam. Pengurangan {pct}% -> sisa dibayar = {rp(bayar)}."
            q = make_q("PBB-P5L", "B", "hitungan", "Klaster 3: PBB-P5L", txt, rp(bayar),
                       [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)

        if q and q["text"] not in seen:
            seen.add(q["text"])
            res.append(q)
    return res

def gen_pph_op_21(rng: random.Random, needed: int) -> list[dict]:
    res = []
    seen = set()
    attempts = 0
    while len(res) < needed and attempts < 4000:
        attempts += 1
        mode = attempts % 8
        person = rng.choice(PERSONS)
        comp = rng.choice(COMPANIES)
        if mode == 0:
            # PPh Final 0.5% OP (PP 20/2026: kurangi 500jt dulu) vs PT Perorangan (tanpa 500jt)
            omzet = rng.choice([480_000_000, 650_000_000, 850_000_000, 1_100_000_000, 1_450_000_000, 1_900_000_000, 2_400_000_000, 3_200_000_000, 4_100_000_000])
            is_op = (attempts % 3 != 0)
            if is_op:
                kena = max(0, omzet - 500_000_000)
                correct = kena * 5 // 1000
                d1 = omzet * 5 // 1000  # trap: lupa kurangi 500jt
                d2 = kena // 100  # 1% lama
                d3 = omzet // 100
                d4 = correct + 1_250_000
                txt = (f"{person} adalah pedagang orang pribadi yang menggunakan skema PPh Final 0,5% (PP 55/2022 s.t.d.d. PP 20/2026). "
                       f"Total peredaran bruto usahanya sepanjang tahun 2026 adalah {rp(omzet)}. Berapa PPh Final terutang Tahun 2026?")
                exp = f"Wajib Pajak OP mendapat bagian bruto tidak kena pajak sampai Rp500.000.000: ({rp(omzet)} - Rp500.000.000) = {rp(kena)} x 0,5% = {rp(correct)} (PP 20/2026)."
                q = make_q("PPh OP & PPh 21", "A", "hitungan", "Klaster 4: PPh OP (PH & Final 0,5%)", txt, rp(correct),
                           [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
            else:
                correct = omzet * 5 // 1000
                d1 = max(0, omzet - 500_000_000) * 5 // 1000  # trap: mengira PT Perorangan dapat bebas 500jt
                d2 = omzet // 100
                d3 = omzet * 11 // 100
                d4 = correct + 1_500_000
                txt = (f"PT {person.split()[-1]} Mandiri (berbentuk Perseroan Perorangan / PT Perorangan) pada tahun 2026 memiliki peredaran bruto {rp(omzet)} dan memilih PPh Final 0,5% (PP 20/2026). "
                       f"Berapa PPh Final terutang Tahun 2026?")
                exp = f"Di PP 20/2026, PT Perorangan boleh memakai PPh Final 0,5% tanpa batas waktu, tetapi batas bebas Rp500 juta HANYA untuk OP: 0,5% x {rp(omzet)} = {rp(correct)}."
                q = make_q("PPh OP & PPh 21", "A", "hitungan", "Klaster 4: PPh OP (PH & Final 0,5%)", txt, rp(correct),
                           [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        elif mode == 1:
            # Pisah Harta (PH / MT) - clean ratios!
            mult = rng.choice([2, 3, 4, 5])  # neto_tot = mult * 100_000_000
            # Pick suami:istri split in 100jt units
            i_unit = rng.randint(1, mult - 1)
            s_unit = mult - i_unit
            neto_s = s_unit * 100_000_000
            neto_i = i_unit * 100_000_000
            neto_tot = neto_s + neto_i
            deps = rng.choice([0, 1, 2, 3])
            ptkp = 54_000_000 + 4_500_000 + 54_000_000 + 4_500_000 * deps
            pkp = neto_tot - ptkp
            pph_tot = pph17(pkp)
            # Ensure pph_tot * i_unit divisible by mult or adjust: pph_tot is multiple of 500, mult in [2,4,5] -> almost always integer!
            if (pph_tot * i_unit) % mult != 0:
                continue
            pph_i = pph_tot * i_unit // mult
            pph_s = pph_tot - pph_i
            d1 = pph17(neto_i - 54_000_000)  # trap: hitung terpisah TK/0
            d2 = pph_tot  # trap: sebut pajak gabungan saja
            d3 = pph_s if pph_s != pph_i else pph_i + 4_500_000
            d4 = pph17(neto_tot - (58_500_000 + 4_500_000 * deps)) * i_unit // mult  # trap: lupa +54jt istri di PTKP K/I
            txt = (f"Suami (penghasilan neto {rp(neto_s)}) dan istri (penghasilan neto {rp(neto_i)}) memiliki perjanjian Pisah Harta (PH) dengan {deps} anak tanggungan per 1 Januari 2026. "
                   f"Berapa PPh terutang yang menjadi bagian istri?")
            exp = (f"Status PH wajib digabung: Neto gabungan = {rp(neto_tot)}. PTKP K/I/{deps} = {rp(ptkp)}. PKP = {rp(pkp)}. "
                   f"PPh gabungan Pasal 17 = {rp(pph_tot)}. Bagian istri = ({i_unit}/{mult}) x {rp(pph_tot)} = {rp(pph_i)} (Pasal 8 UU PPh).")
            q = make_q("PPh OP & PPh 21", "A", "hitungan", "Klaster 4: PPh OP (PH & Final 0,5%)", txt, rp(pph_i),
                       [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        elif mode == 2:
            # PPh OP Pembukuan / NPPN + Tarif 5 Lapis UU HPP
            omzet = rng.choice([600_000_000, 800_000_000, 1_000_000_000, 1_200_000_000, 1_500_000_000, 2_000_000_000])
            norma = rng.choice([30, 40, 50])
            neto = omzet * norma // 100
            status_map = [("TK/0", 54_000_000), ("K/0", 58_500_000), ("K/1", 63_000_000), ("K/2", 67_500_000), ("K/3", 72_000_000)]
            st_lbl, ptkp = rng.choice(status_map)
            pkp = max(0, neto - ptkp)
            correct = pph17(pkp)
            d1 = pph17(neto)  # trap: lupa kurangi PTKP
            d2 = omzet * 5 // 1000  # trap: pekerja bebas malah pakai PPh Final 0,5%
            d3 = pkp * 15 // 100  # trap: flat 15%
            d4 = correct + 3_000_000
            profesi = rng.choice(["dokter praktik mandiri", "notaris", "arsitek independen", "akuntan publik"])
            txt = (f"{person} adalah {profesi} (status {st_lbl}) yang telah memberitahukan penggunaan NPPN tepat waktu pada awal tahun 2026. "
                   f"Peredaran bruto tahun 2026 adalah {rp(omzet)} dengan persentase norma {norma}% (biaya operasional riil tidak diperhitungkan). Berapa PPh terutang Tahun 2026?")
            exp = f"Neto NPPN = {norma}% x {rp(omzet)} = {rp(neto)}. PKP = {rp(neto)} - {rp(ptkp)} ({st_lbl}) = {rp(pkp)}. Tarif Pasal 17 (5%/15%/25%/30%) = {rp(correct)}."
            q = make_q("PPh OP & PPh 21", "A", "hitungan", "", txt, rp(correct),
                       [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        elif mode == 3:
            # Pegawai Tetap rekonsiliasi Masa Pajak Terakhir Desember (PMK 168/2023)
            gaji_bln = rng.choice([8_000_000, 10_000_000, 12_000_000, 15_000_000, 20_000_000, 25_000_000])
            bruto_thn = gaji_bln * 12
            b_jab = min(6_000_000, bruto_thn * 5 // 100)
            jht_bln = rng.choice([200_000, 250_000, 300_000])
            zakat_bln = rng.choice([0, 100_000, 200_000])
            neto = bruto_thn - b_jab - jht_bln * 12 - zakat_bln * 12
            st_lbl, ptkp = rng.choice([("TK/0", 54_000_000), ("K/0", 58_500_000), ("K/1", 63_000_000), ("K/2", 67_500_000)])
            pkp = max(0, (neto - ptkp) // 1000 * 1000)
            pph_thn = pph17(pkp)
            ter_jan_nov = max(500_000, (pph_thn * 80 // 100) // 100_000 * 100_000)
            pph_des = pph_thn - ter_jan_nov
            d1 = pph_thn  # trap: lupa kurangi TER Jan-Nov
            d2 = pph_des + b_jab * 5 // 100
            d3 = pph_des + 1_200_000
            d4 = max(0, pph_des - 800_000)
            zakat_str = f" serta zakat wajib melalui perusahaan {rp(zakat_bln)}/bulan" if zakat_bln else ""
            txt = (f"Seorang pegawai tetap di {comp} (status {st_lbl}) bekerja penuh Jan–Des 2026 dengan bruto {rp(gaji_bln)}/bulan. "
                   f"Ia membayar sendiri iuran JHT & JP {rp(jht_bln)}/bulan{zakat_str}. Total PPh 21 TER yang sudah dipotong Jan–Nov adalah {rp(ter_jan_nov)}. "
                   f"Berapa PPh Pasal 21 pada Masa Pajak Desember 2026?")
            exp = (f"Bruto setahun = {rp(bruto_thn)}. Pengurang: biaya jabatan {rp(b_jab)} + JHT/JP {rp(jht_bln*12)}"
                   + (f" + zakat {rp(zakat_bln*12)}" if zakat_bln else "")
                   + f" -> Neto = {rp(neto)}. PKP ({st_lbl}) = {rp(pkp)}. PPh Pasal 17 setahun = {rp(pph_thn)}. Kurang potong Desember = {rp(pph_thn)} - {rp(ter_jan_nov)} = {rp(pph_des)}.")
            q = make_q("PPh OP & PPh 21", "A", "hitungan", "", txt, rp(pph_des),
                       [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        elif mode == 4:
            # PPh 21 Bukan Pegawai: 50% x bruto x Pasal 17 (dengan/tanpa NPWP +20%)
            bruto = rng.choice([40_000_000, 60_000_000, 80_000_000, 100_000_000, 120_000_000, 160_000_000, 200_000_000])
            has_npwp = (attempts % 2 == 0)
            dpp = bruto // 2
            base_tax = pph17(dpp)
            if has_npwp:
                correct = base_tax
                d1 = pph17(bruto)  # trap: lupa 50%
                d2 = bruto * 2 // 100  # trap: PPh 23 2%
                d3 = base_tax * 120 // 100
                d4 = bruto * 5 // 100
                npwp_str = "memiliki NPWP/NIK terpadan"
            else:
                correct = base_tax * 120 // 100
                d1 = base_tax  # trap: lupa +20%
                d2 = base_tax * 2  # trap: +100% seperti PPh 23
                d3 = pph17(bruto) * 120 // 100
                d4 = bruto * 4 // 100
                npwp_str = "belum memiliki NPWP/NIK terpadan"
            txt = (f"{comp} membayar imbalan jasa profesional sekali bayar sebesar {rp(bruto)} kepada {person} (bukan pegawai, {npwp_str}). "
                   f"Berapa PPh Pasal 21 yang wajib dipotong berdasarkan PMK 168/2023?")
            exp = (f"DPP PPh 21 bukan pegawai = 50% x {rp(bruto)} = {rp(dpp)}. Tarif Pasal 17 x DPP = {rp(base_tax)}. "
                   + ("Karena ber-NPWP maka tidak ada tambahan." if has_npwp else f"Karena tanpa NPWP, ditambah +20% (x120%) = {rp(correct)}."))
            q = make_q("PPh OP & PPh 21", "A", "hitungan", "", txt, rp(correct),
                       [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        elif mode == 5:
            # Pesangon Final (0/5/15/25%) & JHT Sekaligus (0/5%)
            if attempts % 2 == 0:
                pesangon = rng.choice([90_000_000, 140_000_000, 220_000_000, 350_000_000, 480_000_000, 600_000_000])
                p1 = 0
                p2 = max(0, min(pesangon, 100_000_000) - 50_000_000) * 5 // 100
                p3 = max(0, min(pesangon, 500_000_000) - 100_000_000) * 15 // 100
                p4 = max(0, pesangon - 500_000_000) * 25 // 100
                correct = p1 + p2 + p3 + p4
                d1 = max(0, pesangon - 50_000_000) * 5 // 100  # trap: tarif JHT 5% flat
                d2 = pesangon * 15 // 100
                d3 = pph17(pesangon)
                d4 = correct + 2_500_000
                txt = f"Seorang karyawan {comp} menerima uang pesangon dibayarkan sekaligus pada 2026 sebesar {rp(pesangon)}. Berapa PPh Pasal 21 bersifat final (PP 68/2009) yang dipotong?"
                exp = f"Tarif progresif pesangon: 0% s.d. 50 jt + 5% (50–100 jt) + 15% (100–500 jt) + 25% (>500 jt) = {rp(correct)}."
                q = make_q("PPh OP & PPh 21", "A", "hitungan", "", txt, rp(correct),
                           [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
            else:
                jht = rng.choice([120_000_000, 180_000_000, 240_000_000, 320_000_000, 450_000_000, 600_000_000])
                correct = (jht - 50_000_000) * 5 // 100
                d1 = jht * 5 // 100  # trap: lupa bebas 50jt pertama
                d2 = 2_500_000 + (jht - 100_000_000) * 15 // 100  # trap: pakai tarif pesangon!
                d3 = jht * 10 // 100
                d4 = correct + 5_000_000
                txt = f"Seorang pekerja pensiun pada 2026 dan mencairkan manfaat Jaminan Hari Tua (JHT) sekaligus sebesar {rp(jht)}. Berapa PPh Pasal 21 final (PP 68/2009) yang dipotong?"
                exp = f"JHT sekaligus hanya 2 lapis: 0% s.d. Rp50 juta dan 5% datar di atas Rp50 juta -> 5% x ({rp(jht)} - Rp50.000.000) = {rp(correct)}."
                q = make_q("PPh OP & PPh 21", "A", "hitungan", "", txt, rp(correct),
                           [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        elif mode == 6:
            # Penghitungan PPh 29 & PPh 25 OP tahun berikutnya
            pph_thn = rng.choice([60_000_000, 72_000_000, 96_000_000, 120_000_000, 144_000_000, 180_000_000])
            kredit_21_23 = rng.choice([12_000_000, 24_000_000, 36_000_000])
            if kredit_21_23 >= pph_thn:
                kredit_21_23 = pph_thn // 4
            pph25_setor = rng.choice([24_000_000, 36_000_000, 48_000_000])
            if pph25_setor + kredit_21_23 >= pph_thn:
                pph25_setor = (pph_thn - kredit_21_23) // 2
            pph29 = pph_thn - kredit_21_23 - pph25_setor
            pph25_next = (pph_thn - kredit_21_23) // 12
            corr = f"PPh 29 {rp(pph29)}; angsuran PPh 25/bulan {rp(pph25_next)}"
            d1 = f"PPh 29 {rp(pph29)}; angsuran PPh 25/bulan {rp(pph29 // 12)}"  # trap: PPh 29 / 12
            d2 = f"PPh 29 {rp(pph_thn - kredit_21_23)}; angsuran PPh 25/bulan {rp(pph25_next)}"
            d3 = f"PPh 29 {rp(pph29)}; angsuran PPh 25/bulan {rp(pph_thn // 12)}"
            txt = (f"SPT Tahunan PPh OP {person} Tahun 2026 menunjukkan PPh terutang {rp(pph_thn)}, kredit PPh Pasal 21/23 {rp(kredit_21_23)}, "
                   f"dan total angsuran PPh Pasal 25 yang telah disetor sepanjang 2026 sebesar {rp(pph25_setor)}. Berapa PPh Pasal 29 dan angsuran PPh Pasal 25/bulan untuk tahun berikutnya?")
            exp = f"PPh 29 = {rp(pph_thn)} - {rp(kredit_21_23)} - {rp(pph25_setor)} = {rp(pph29)}. Basis PPh 25 tahun berikutnya hanya dikurangi kredit pihak lain: ({rp(pph_thn)} - {rp(kredit_21_23)}) / 12 = {rp(pph25_next)}."
            q = make_q("PPh OP & PPh 21", "A", "hitungan", "", txt, corr, [d1, d2, d3], exp, rng)
        else:
            # Bruto TER komponen (PMK 168/2023 & PMK 66/2023)
            gaji = rng.choice([12_000_000, 14_000_000, 16_000_000, 18_000_000, 22_000_000])
            tunj = rng.choice([2_000_000, 3_000_000, 4_000_000])
            jkk_jkm = rng.choice([120_000, 150_000, 200_000])
            bpjs_kes = rng.choice([400_000, 500_000, 600_000])
            jht_comp = rng.choice([450_000, 550_000])
            jht_emp = rng.choice([250_000, 300_000])
            golf = rng.choice([1_500_000, 2_000_000, 2_500_000])
            correct = gaji + tunj + jkk_jkm + bpjs_kes + golf
            d1 = correct + jht_comp  # trap: masukkan JHT dibayar perusahaan
            d2 = correct - golf  # trap: golf bukan objek
            d3 = correct - jht_emp  # trap: kurangi JHT sendiri dari TER
            d4 = gaji + tunj
            txt = (f"Pada {rng.choice(MONTHS[:10])} 2026, manajer di {comp} (bukan pemegang saham, TK/0) menerima gaji {rp(gaji)}, tunjangan makan {rp(tunj)}, "
                   f"premi JKK/JKM dibayar perusahaan {rp(jkk_jkm)}, BPJS Kesehatan dibayar perusahaan {rp(bpjs_kes)}, iuran JHT dibayar perusahaan {rp(jht_comp)}, "
                   f"dan keanggotaan klub golf {rp(golf)}. Ia membayar sendiri iuran JHT {rp(jht_emp)}. Berapa penghasilan bruto sebagai dasar pengenaan TER bulan tersebut?")
            exp = f"Masuk bruto TER: gaji + tunjangan + JKK/JKM + BPJS Kes + kenikmatan golf (selalu objek di PMK 66/2023) = {rp(correct)}. JHT dibayar perusahaan dikecualikan dan JHT dibayar sendiri tidak mengurangi bruto TER bulanan."
            q = make_q("PPh OP & PPh 21", "A", "hitungan", "", txt, rp(correct),
                       [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)

        if q and q["text"] not in seen:
            seen.add(q["text"])
            res.append(q)
    return res

def gen_pph_badan(rng: random.Random, needed: int) -> list[dict]:
    res = []
    seen = set()
    attempts = 0
    while len(res) < needed and attempts < 4000:
        attempts += 1
        mode = attempts % 6
        comp = rng.choice(COMPANIES)
        if mode == 0:
            # Pasal 31E PPh Badan (3 tiers + Tbk 19%)
            sub = attempts % 4
            if sub == 0:
                omzet = rng.choice([2_500_000_000, 3_600_000_000, 4_200_000_000, 4_800_000_000])
                pkp = rng.choice([400_000_000, 600_000_000, 800_000_000, 1_000_000_000])
                correct = pkp * 11 // 100
                d1 = pkp * 22 // 100
                d2 = pkp * 19 // 100
                d3 = omzet * 5 // 1000
                d4 = correct + 22_000_000
                txt = f"Tahun 2026, {comp} (memakai pembukuan umum) mencatatkan peredaran bruto {rp(omzet)} dan Penghasilan Kena Pajak (PKP) sebesar {rp(pkp)}. Berapa PPh Badan terutang dengan fasilitas Pasal 31E?"
                exp = f"Karena peredaran bruto <= Rp4,8 miliar, seluruh PKP memperoleh pengurangan tarif 50% (11%): 11% x {rp(pkp)} = {rp(correct)}."
            elif sub == 1:
                omzet, pkp = rng.choice([
                    (9_600_000_000, 1_200_000_000),
                    (12_000_000_000, 1_500_000_000),
                    (16_000_000_000, 2_000_000_000),
                    (24_000_000_000, 2_500_000_000),
                    (32_000_000_000, 4_000_000_000),
                    (48_000_000_000, 5_000_000_000),
                ])
                pkp_fas = pkp * 4_800_000_000 // omzet
                pkp_non = pkp - pkp_fas
                correct = pkp_fas * 11 // 100 + pkp_non * 22 // 100
                d1 = pkp * 22 // 100
                d2 = pkp * 11 // 100
                d3 = pkp_fas * 22 // 100 + pkp_non * 11 // 100
                d4 = correct + 44_000_000
                txt = f"Tahun 2026, {comp} membukukan peredaran bruto {rp(omzet)} dengan Penghasilan Kena Pajak (PKP) {rp(pkp)}. Berapa PPh Badan terutang dengan menerapkan Pasal 31E?"
                exp = f"PKP fasilitas (11%) = (4,8 M / {omzet//1_000_000_000} M) x {rp(pkp)} = {rp(pkp_fas)} -> PPh = {rp(pkp_fas*11//100)}. Sisa PKP (22%) = {rp(pkp_non)} -> PPh = {rp(pkp_non*22//100)}. Total = {rp(correct)}."
            elif sub == 2:
                omzet = rng.choice([55_000_000_000, 72_000_000_000, 90_000_000_000, 120_000_000_000])
                pkp = rng.choice([4_000_000_000, 6_000_000_000, 8_000_000_000, 10_000_000_000])
                correct = pkp * 22 // 100
                pkp_fas = pkp * 4_800_000_000 // omzet
                d1 = pkp_fas * 11 // 100 + (pkp - pkp_fas) * 22 // 100  # trap: tetap pakai 31E meski >50M!
                d2 = pkp * 19 // 100
                d3 = pkp * 25 // 100
                d4 = pkp * 11 // 100
                txt = f"Pada Tahun 2026, {comp} (bukan perseroan terbuka) mencatat peredaran bruto {rp(omzet)} dan PKP {rp(pkp)}. Berapa PPh Badan terutang?"
                exp = f"Peredaran bruto sudah melebihi Rp50 miliar sehingga fasilitas Pasal 31E tidak berlaku; seluruh PKP dikenai tarif normal 22%: 22% x {rp(pkp)} = {rp(correct)}."
            else:
                omzet = rng.choice([80_000_000_000, 150_000_000_000, 200_000_000_000])
                pkp = rng.choice([10_000_000_000, 15_000_000_000, 20_000_000_000])
                correct = pkp * 19 // 100
                d1 = pkp * 22 // 100
                d2 = pkp * 11 // 100
                d3 = pkp * 25 // 100
                d4 = correct + 100_000_000
                txt = f"{comp} Tbk (45% saham diperdagangkan di BEI dan memenuhi syarat PP 55/2022) memperoleh peredaran bruto {rp(omzet)} dan PKP {rp(pkp)} pada 2026. Berapa PPh Badan terutang?"
                exp = f"Perseroan Terbuka dengan >=40% saham publik di BEI memperoleh pengurangan tarif 3% dari 22% menjadi 19% (Pasal 17 ayat (2b) UU PPh): 19% x {rp(pkp)} = {rp(correct)}."
            q = make_q("PPh Badan & Akuntansi Pajak", "B", "hitungan", "", txt, rp(correct),
                       [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        elif mode == 1:
            # Rekonsiliasi Fiskal (kombinasi koreksi positif & negatif termasuk PER-8/PJ/2025)
            laba_kom = rng.choice([1_500_000_000, 2_000_000_000, 2_500_000_000, 3_000_000_000, 4_000_000_000])
            denda = rng.choice([40_000_000, 60_000_000, 80_000_000, 100_000_000])
            promosi_non = rng.choice([50_000_000, 90_000_000, 120_000_000])
            cadangan = rng.choice([30_000_000, 70_000_000])
            mobil = rng.choice([60_000_000, 100_000_000])  # PER-8/PJ/2025 -> deductible penuh 100%
            div_dn = rng.choice([150_000_000, 250_000_000, 300_000_000])  # bukan objek tanpa batas 25%
            dep_bunga = rng.choice([50_000_000, 80_000_000])
            koreksi_pos = denda + promosi_non + cadangan
            koreksi_neg = div_dn + dep_bunga
            laba_fiskal = laba_kom + koreksi_pos - koreksi_neg
            d1 = laba_fiskal + mobil // 2  # trap: masih pakai KEP-220 50% mobil dinas
            d2 = laba_fiskal + div_dn  # trap: mengira dividen <25% tetap objek
            d3 = laba_kom + koreksi_pos + koreksi_neg  # trap: salah tanda koreksi negatif
            d4 = laba_fiskal - cadangan
            txt = (f"Dalam laporan laba rugi komersial 2026, {comp} mencatat laba sebelum pajak {rp(laba_kom)}. Di dalamnya terdapat: "
                   f"sanksi pajak {rp(denda)}, biaya promosi tanpa daftar nominatif {rp(promosi_non)}, pembentukan cadangan kerugian piutang (non-bank) {rp(cadangan)}, "
                   f"biaya pemeliharaan mobil dinas manajer non-pemegang saham {rp(mobil)}, pendapatan dividen dari PT dalam negeri (kepemilikan 12%) {rp(div_dn)}, dan bunga deposito {rp(dep_bunga)}. "
                   f"Berapa laba fiskal {comp}?")
            exp = (f"Koreksi positif: sanksi {rp(denda)} + promosi tanpa nominatif {rp(promosi_non)} + cadangan piutang {rp(cadangan)} = {rp(koreksi_pos)} "
                   f"(mobil dinas deductible 100% pasca PER-8/PJ/2025). Koreksi negatif: dividen DN {rp(div_dn)} + deposito final {rp(dep_bunga)} = {rp(koreksi_neg)}. "
                   f"Laba fiskal = {rp(laba_fiskal)}.")
            q = make_q("PPh Badan & Akuntansi Pajak", "B", "hitungan", "", txt, rp(laba_fiskal),
                       [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        elif mode == 2:
            # Penyusutan fiskal tahun pertama (GL & Saldo Menurun)
            kel_info = [
                ("Kelompok 1 (4 tahun)", "Garis Lurus", 25, 1),
                ("Kelompok 1 (4 tahun)", "Saldo Menurun", 50, 1),
                ("Kelompok 2 (8 tahun)", "Garis Lurus", 125, 10),  # 12.5% -> 125 / 1000
                ("Kelompok 2 (8 tahun)", "Saldo Menurun", 25, 1),
                ("Kelompok 3 (16 tahun)", "Saldo Menurun", 125, 10),
                ("Bangunan Permanen (20 tahun)", "Garis Lurus", 5, 1),
            ]
            klbl, met, num, den_scale = rng.choice(kel_info)
            start_m = rng.choice([1, 4, 7, 10])  # 12, 9, 6, 3 months
            months_used = 13 - start_m
            cost = rng.choice([240_000_000, 480_000_000, 720_000_000, 960_000_000, 1_200_000_000])
            correct = cost * num * months_used // (100 * den_scale * 12)
            full_yr = cost * num // (100 * den_scale)
            wrong_m = 12 - start_m if start_m > 1 else 6
            d1 = full_yr  # trap: lupa prorata bulan perolehan
            d2 = cost * num * wrong_m // (100 * den_scale * 12)  # trap: tidak menghitung bulan pembelian
            d3 = correct // 2 if correct % 2 == 0 else correct + 10_000_000
            d4 = correct * 2
            rate_txt = f"{num/den_scale:g}%"
            txt = (f"Pada 12 {MONTHS[start_m-1]} 2026, {comp} membeli aset tetap ({klbl}) seharga {rp(cost)} dan menyusutkannya secara fiskal dengan metode {met} (tarif {rate_txt}/tahun). "
                   f"Berapa beban penyusutan fiskal tahun 2026?")
            exp = f"Penyusutan dimulai pada bulan pengeluaran ({MONTHS[start_m-1]} s.d. Desember = {months_used} bulan): ({months_used}/12) x {rate_txt} x {rp(cost)} = {rp(correct)} (Pasal 11 UU PPh)."
            q = make_q("PPh Badan & Akuntansi Pajak", "B", "hitungan", "", txt, rp(correct),
                       [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        elif mode == 3:
            # Pajak Tangguhan PSAK 212
            diff = rng.choice([40_000_000, 60_000_000, 100_000_000, 150_000_000, 200_000_000, 300_000_000])
            dt_amt = diff * 22 // 100
            is_dta = (attempts % 2 == 0)
            if is_dta:
                corr = f"Aset Pajak Tangguhan sebesar {rp(dt_amt)}"
                dists = [
                    f"Liabilitas Pajak Tangguhan sebesar {rp(dt_amt)}",
                    f"Aset Pajak Tangguhan sebesar {rp(diff)}",
                    f"Beda tetap sehingga tidak menimbulkan pajak tangguhan"
                ]
                txt = (f"Pada akhir 2026, {comp} mencatat cadangan imbalan pascakerja (PSAK 219) sebesar {rp(diff)} yang komersialnya menjadi beban namun fiskalnya belum diakui sampai dibayar. "
                       f"Dengan tarif PPh Badan 22%, bagaimana pengakuan pajak tangguhannya menurut PSAK 212?")
                exp = f"Cadangan imbalan kerja adalah beda temporer yang boleh dikurangkan di masa depan (nilai tercatat liabilitas > DPP fiskal nol), sehingga diakui Aset Pajak Tangguhan = 22% x {rp(diff)} = {rp(dt_amt)} (PSAK 212)."
            else:
                corr = f"Liabilitas Pajak Tangguhan sebesar {rp(dt_amt)}"
                dists = [
                    f"Aset Pajak Tangguhan sebesar {rp(dt_amt)}",
                    f"Liabilitas Pajak Tangguhan sebesar {rp(diff)}",
                    f"Beda tetap sehingga langsung dibebankan seluruhnya di tahun berjalan"
                ]
                txt = (f"Pada akhir 2026, mesin pabrik {comp} memiliki nilai tercatat komersial lebih besar {rp(diff)} dibandingkan dasar pengenaan pajak (DPP fiskal) karena penyusutan fiskal lebih cepat. "
                       f"Dengan tarif PPh Badan 22%, bagaimana pengakuan pajak tangguhan menurut PSAK 212?")
                exp = f"Nilai tercatat aset komersial > DPP fiskal sebesar {rp(diff)} menimbulkan beda temporer kena pajak, sehingga diakui Liabilitas Pajak Tangguhan = 22% x {rp(diff)} = {rp(dt_amt)} (PSAK 212)."
            q = make_q("PPh Badan & Akuntansi Pajak", "B", "hitungan", "", txt, corr, dists, exp, rng)
        elif mode == 4:
            # PPh Pasal 24 Kredit Pajak Luar Negeri
            pkp_dn = rng.choice([600_000_000, 800_000_000, 1_200_000_000, 1_500_000_000, 2_000_000_000])
            pkp_ln = rng.choice([200_000_000, 400_000_000, 500_000_000])
            rate_ln = rng.choice([15, 25, 30, 35])
            pajak_ln = pkp_ln * rate_ln // 100
            pkp_tot = pkp_dn + pkp_ln
            pph_tot = pkp_tot * 22 // 100
            batas = pkp_ln * 22 // 100  # since pph_tot = 22% * pkp_tot
            correct = min(pajak_ln, batas)
            d1 = pajak_ln if pajak_ln != correct else pkp_ln * 25 // 100
            d2 = batas if batas != correct else pkp_ln * 15 // 100
            d3 = pph_tot
            d4 = correct // 2
            txt = (f"{comp} (tarif 22%, tanpa fasilitas 31E) memperoleh laba fiskal dalam negeri {rp(pkp_dn)} dan laba cabang Negara Z {rp(pkp_ln)} "
                   f"yang telah dikenai pajak di Negara Z bertarif {rate_ln}% ({rp(pajak_ln)}). Berapa maksimal kredit pajak luar negeri PPh Pasal 24 yang boleh dikreditkan di Indonesia?")
            exp = f"Total PKP = {rp(pkp_tot)}, PPh Badan = {rp(pph_tot)}. Batas maks. PPh 24 = ({rp(pkp_ln)}/{rp(pkp_tot)}) x {rp(pph_tot)} = {rp(batas)}. Dipilih nilai terendah antara pajak dibayar di LN ({rp(pajak_ln)}) dan batas maks. ({rp(batas)}) = {rp(correct)}."
            q = make_q("PPh Badan & Akuntansi Pajak", "B", "hitungan", "", txt, rp(correct),
                       [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        else:
            # Sumbangan 5% laba fiskal tahun sebelumnya & Kompensasi rugi
            if attempts % 2 == 0:
                neto_prev = rng.choice([1_000_000_000, 2_000_000_000, 3_000_000_000, 4_000_000_000])
                neto_curr = neto_prev + 1_000_000_000
                sumb = neto_prev * 8 // 100
                correct = neto_prev * 5 // 100
                d1 = neto_curr * 5 // 100  # trap: pakai laba tahun berjalan!
                d2 = sumb  # trap: deductible penuh
                d3 = 0  # trap: non-deductible semua
                d4 = neto_prev * 10 // 100
                txt = (f"{comp} pada tahun 2026 menyumbangkan {rp(sumb)} untuk penanggulangan bencana nasional melalui lembaga resmi. "
                       f"Penghasilan neto fiskal tahun pajak sebelumnya (2025) adalah {rp(neto_prev)} dan laba fiskal berjalan sebelum sumbangan (2026) adalah {rp(neto_curr)}. Berapa maksimal biaya sumbangan yang boleh dikurangkan?")
                exp = f"Sesuai PP 93/2010, batas maksimal sumbangan penanggulangan bencana/litbang/pendidikan/olahraga/infrastruktur sosial adalah 5% dari penghasilan neto fiskal tahun pajak SEBELUMNYA: 5% x {rp(neto_prev)} = {rp(correct)}."
                q = make_q("PPh Badan & Akuntansi Pajak", "B", "hitungan", "", txt, rp(correct),
                           [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
            else:
                rugi_base = rng.choice([600_000_000, 800_000_000, 1_000_000_000])
                laba_y1 = 150_000_000
                laba_y2 = 200_000_000
                laba_y3 = 100_000_000
                sisa = rugi_base - (laba_y1 + laba_y2 + laba_y3)
                d1 = rugi_base
                d2 = sisa - 100_000_000
                d3 = 0
                d4 = sisa + 150_000_000
                txt = (f"{comp} menderita kerugian fiskal tahun 2022 sebesar {rp(rugi_base)}. Pada tahun 2023, 2024, dan 2025 perusahaan memperoleh laba fiskal berturut-turut {rp(laba_y1)}, {rp(laba_y2)}, dan {rp(laba_y3)}. "
                       f"Berapa sisa kerugian fiskal yang masih dapat dikompensasikan ke Tahun Pajak 2026?")
                exp = f"Kompensasi kerugian 5 tahun (2023–2027). Akumulasi laba 2023–2025 = {rp(laba_y1+laba_y2+laba_y3)}. Sisa rugi untuk 2026 = {rp(rugi_base)} - {rp(laba_y1+laba_y2+laba_y3)} = {rp(sisa)}."
                q = make_q("PPh Badan & Akuntansi Pajak", "B", "hitungan", "", txt, rp(sisa),
                           [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)

        if q and q["text"] not in seen:
            seen.add(q["text"])
            res.append(q)
    return res

def gen_pph_potput(rng: random.Random, needed: int) -> list[dict]:
    res = []
    seen = set()
    attempts = 0
    while len(res) < needed and attempts < 3000:
        attempts += 1
        mode = attempts % 6
        comp = rng.choice(COMPANIES)
        if mode == 0:
            # PPh 22 Impor (API 2.5% vs Non-API 7.5%)
            cif = rng.choice([400_000_000, 600_000_000, 800_000_000, 1_000_000_000, 1_200_000_000, 1_600_000_000])
            bm = rng.choice([100_000_000, 200_000_000, 400_000_000])
            ni = cif + bm
            has_api = (attempts % 2 == 0)
            if has_api:
                correct = ni * 25 // 1000
                d1 = cif * 25 // 1000  # trap: lupa Bea Masuk
                d2 = ni * 75 // 1000  # trap: tarif non-API
                d3 = ni * 15 // 1000
                d4 = correct + 5_000_000
                api_str = "memiliki Angka Pengenal Importir (API)"
                rate_str = "2,5%"
            else:
                correct = ni * 75 // 1000
                d1 = cif * 75 // 1000
                d2 = ni * 25 // 1000
                d3 = ni * 15 // 1000
                d4 = ni * 10 // 100
                api_str = "tidak memiliki Angka Pengenal Importir (non-API)"
                rate_str = "7,5%"
            txt = f"{comp} ({api_str}) mengimpor barang umum dengan nilai CIF {rp(cif)} dan Bea Masuk {rp(bm)}. Berapa PPh Pasal 22 impor yang dipungut Bea Cukai (PMK 51/2025)?"
            exp = f"Nilai Impor = CIF {rp(cif)} + Bea Masuk {rp(bm)} = {rp(ni)}. Tarif impor = {rate_str} -> {rate_str} x {rp(ni)} = {rp(correct)}."
            q = make_q("PPh Potong/Pungut", "A", "hitungan", "", txt, rp(correct),
                       [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        elif mode == 1:
            # PPh 22 BBM Pertamina 0.25% final vs Non-Pertamina 0.3% final
            pertamina = rng.choice([2_000_000_000, 4_000_000_000, 6_000_000_000, 8_000_000_000])
            non_pert = rng.choice([1_000_000_000, 2_000_000_000, 3_000_000_000, 5_000_000_000])
            t_p = pertamina * 25 // 10_000
            t_np = non_pert * 30 // 10_000
            correct = t_p + t_np
            corr = f"{rp(correct)} dan bersifat final"
            d1 = f"{rp(correct)} dan bersifat tidak final (kredit pajak)"
            d2 = f"{rp((pertamina+non_pert)*30//10_000)} dan bersifat final"
            d3 = f"{rp((pertamina+non_pert)*25//10_000)} dan bersifat final"
            txt = f"Berdasarkan PMK 51/2025, produsen/importir BBM menjual BBM kepada SPBU Pertamina {rp(pertamina)} dan kepada SPBU swasta non-Pertamina {rp(non_pert)} (belum PPN). Berapa total PPh Pasal 22 dan sifatnya?"
            exp = f"SPBU Pertamina: 0,25% x {rp(pertamina)} = {rp(t_p)} (final); SPBU non-Pertamina: 0,3% x {rp(non_pert)} = {rp(t_np)} (final). Total = {rp(correct)} dan bersifat final."
            q = make_q("PPh Potong/Pungut", "A", "hitungan", "Klaster 5: PPN KMS & PPh 22", txt, corr, [d1, d2, d3], exp, rng)
        elif mode == 2:
            # PPh 23 (2% jasa/sewa vs 15% royalti/hadiah; +/- NPWP +100%; +/- suku cadang terpisah)
            sub = attempts % 3
            if sub == 0:
                jasa = rng.choice([15_000_000, 25_000_000, 40_000_000, 60_000_000, 85_000_000])
                mat = rng.choice([20_000_000, 35_000_000, 50_000_000])
                has_npwp = (attempts % 2 == 0)
                rate = 2 if has_npwp else 4
                correct = jasa * rate // 100
                d1 = (jasa + mat) * rate // 100
                d2 = jasa * (4 if has_npwp else 2) // 100
                d3 = jasa * 15 // 100
                d4 = jasa * 24 // 1000
                txt = (f"{comp} membayar tagihan perbaikan mesin kepada CV Teknik ({'punya NPWP' if has_npwp else 'tidak punya NPWP'}) sebesar {rp(jasa+mat)} (belum PPN), "
                       f"yang dalam kontrak & faktur terinci dengan bukti terpisah: jasa perbaikan {rp(jasa)} dan penggantian suku cadang {rp(mat)}. Berapa PPh Pasal 23 yang dipotong?")
                exp = f"DPP PPh 23 tidak memasukkan penggantian material/suku cadang yang ada bukti terpisah ({rp(jasa)}). Tarif = {rate}% {'(tanpa NPWP +100%)' if not has_npwp else ''} x {rp(jasa)} = {rp(correct)}."
                q = make_q("PPh Potong/Pungut", "A", "hitungan", "", txt, rp(correct),
                           [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
            elif sub == 1:
                # Royalti / hadiah ke Badan 15% (atau +100% = 30% non-NPWP)
                bruto = rng.choice([40_000_000, 80_000_000, 120_000_000, 200_000_000, 300_000_000])
                has_npwp = (attempts % 2 == 0)
                rate = 15 if has_npwp else 30
                correct = bruto * rate // 100
                d1 = bruto * (30 if has_npwp else 15) // 100
                d2 = bruto * 2 // 100
                d3 = bruto * 25 // 100
                d4 = bruto * 18 // 100
                txt = f"{comp} membayarkan royalti penggunaan merek dagang kepada PT Pemegang Hak ({'memiliki NPWP' if has_npwp else 'tanpa NPWP'}) sebesar {rp(bruto)}. Berapa PPh Pasal 23 yang wajib dipotong?"
                exp = f"Tarif PPh 23 royalti = 15% (atau 30% bila tanpa NPWP): {rate}% x {rp(bruto)} = {rp(correct)}."
                q = make_q("PPh Potong/Pungut", "A", "hitungan", "", txt, rp(correct),
                           [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
            else:
                # Gross-up PPh 23 (2/98 * net)
                k = rng.choice([1, 2, 3, 4, 5, 8, 10])
                net = k * 49_000_000
                correct = k * 1_000_000
                d1 = net * 2 // 100  # trap: 2% x net
                d2 = k * 2_000_000
                d3 = net * 4 // 96
                d4 = correct + 500_000
                txt = f"{comp} menggunakan jasa konsultan bisnis (ber-NPWP) yang mensyaratkan pembayaran bersih (net) sebesar {rp(net)}, sehingga dilakukan gross-up PPh Pasal 23. Berapa PPh Pasal 23 yang dipotong?"
                exp = f"Rumus gross-up PPh 23 (2%): (2/98) x {rp(net)} = {rp(correct)} (nilai bruto menjadi {rp(net + correct)})."
                q = make_q("PPh Potong/Pungut", "A", "hitungan", "", txt, rp(correct),
                           [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        elif mode == 3:
            # PPh 4(2) Sewa tanah/bangunan (+ service charge) & Pengalihan tanah/bangunan
            if attempts % 2 == 0:
                sewa = rng.choice([60_000_000, 120_000_000, 180_000_000, 240_000_000, 300_000_000])
                sc = rng.choice([10_000_000, 20_000_000, 30_000_000, 40_000_000])
                correct = (sewa + sc) * 10 // 100
                d1 = sewa * 10 // 100  # trap: lupa service charge
                d2 = (sewa + sc) * 2 // 100  # trap: PPh 23 2%
                d3 = sc * 10 // 100
                d4 = correct + 5_000_000
                txt = f"{comp} menyewa ruang kantor dari pengelola gedung dengan tarif sewa {rp(sewa)} ditambah service charge {rp(sc)} (belum PPN). Berapa PPh Pasal 4 ayat (2) final yang wajib dipotong?"
                exp = f"Service charge merupakan bagian dari jumlah bruto nilai persewaan tanah/bangunan: 10% x ({rp(sewa)} + {rp(sc)}) = {rp(correct)} (PP 34/2017)."
                q = make_q("PPh Potong/Pungut", "A", "hitungan", "", txt, rp(correct),
                           [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
            else:
                harga = rng.choice([600_000_000, 900_000_000, 1_200_000_000, 1_800_000_000, 2_400_000_000])
                correct = harga * 25 // 1000
                d1 = harga * 10 // 1000  # 1% (RSS)
                d2 = harga * 5 // 100  # 5%
                d3 = harga * 10 // 100
                d4 = correct + 10_000_000
                txt = f"{rng.choice(PERSONS)} menjual sebidang tanah & bangunan ruko komersial seharga {rp(harga)} kepada pembeli {comp}. Berapa PPh Pasal 4 ayat (2) final yang wajib disetor penjual sebelum akta PPAT ditandatangani?"
                exp = f"Tarif pengalihan hak atas tanah/bangunan non-RSS (PP 34/2016) = 2,5% x {rp(harga)} = {rp(correct)}."
                q = make_q("PPh Potong/Pungut", "A", "hitungan", "", txt, rp(correct),
                           [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        elif mode == 4:
            # Jasa Konstruksi PP 9/2022
            kual = rng.choice([
                ("pekerjaan konstruksi berkualifikasi usaha kecil", 175, 10_000, "1,75%"),
                ("pekerjaan konstruksi berkualifikasi menengah/besar", 265, 10_000, "2,65%"),
                ("pekerjaan konstruksi tidak memiliki sertifikat badan usaha (SBU)", 400, 10_000, "4%"),
                ("jasa konsultansi konstruksi memiliki SBU", 350, 10_000, "3,5%"),
                ("jasa konsultansi konstruksi tidak memiliki SBU", 600, 10_000, "6%"),
            ])
            klbl, num, den, rstr = kual
            nilai = rng.choice([200_000_000, 400_000_000, 600_000_000, 800_000_000, 1_000_000_000, 1_200_000_000])
            correct = nilai * num // den
            alts = {175, 265, 400, 350, 600, 200} - {num}
            d_list = [rp(nilai * a // den) for a in sorted(alts)[:4]]
            txt = f"{comp} menyewa vendor penyedia {klbl} dengan nilai kontrak termin {rp(nilai)} (belum PPN). Berdasarkan PP 9/2022, berapa PPh Pasal 4 ayat (2) final yang dipotong?"
            exp = f"Berdasarkan PP 9/2022, tarif untuk {klbl} adalah {rstr}: {rstr} x {rp(nilai)} = {rp(correct)}."
            q = make_q("PPh Potong/Pungut", "A", "hitungan", "", txt, rp(correct), d_list, exp, rng)
        else:
            # Branch Profit Tax Pasal 26(4) & PPh 22 Bendahara/BUMN
            if attempts % 2 == 0:
                pkp = rng.choice([4_000_000_000, 5_000_000_000, 8_000_000_000, 12_000_000_000])
                pph_b = pkp * 22 // 100
                after_tax = pkp - pph_b
                correct = after_tax * 20 // 100
                d1 = pkp * 20 // 100  # trap: 20% dari PKP sebelum PPh Badan!
                d2 = pph_b  # sebut PPh Badannya
                d3 = after_tax * 15 // 100
                d4 = after_tax * 10 // 100
                txt = f"Bentuk Usaha Tetap (BUT) asing di Indonesia memperoleh PKP {rp(pkp)} (tarif PPh Badan 22%) dan seluruh laba setelah pajak dikirim ke kantor pusat (tanpa P3B & tidak diinvestasikan ulang). Berapa Branch Profit Tax (PPh Pasal 26 ayat (4)) yang terutang?"
                exp = f"PPh Badan = 22% x {rp(pkp)} = {rp(pph_b)}. Laba setelah pajak = {rp(after_tax)}. Branch Profit Tax = 20% x {rp(after_tax)} = {rp(correct)}."
                q = make_q("PPh Potong/Pungut", "B", "hitungan", "", txt, rp(correct),
                           [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
            else:
                nilai_gov = rng.choice([1_500_000, 3_500_000, 8_000_000, 12_000_000])
                nilai_bumn = rng.choice([7_500_000, 9_800_000, 15_000_000, 20_000_000])
                p_gov = (nilai_gov * 15 // 1000) if nilai_gov > 2_000_000 else 0
                p_bumn = (nilai_bumn * 15 // 1000) if nilai_bumn > 10_000_000 else 0
                correct = p_gov + p_bumn
                d1 = (nilai_gov + nilai_bumn) * 15 // 1000
                d2 = nilai_bumn * 15 // 1000 if p_bumn == 0 else p_gov + nilai_bumn * 2 // 100
                d3 = correct + 150_000
                d4 = 0 if correct > 0 else 150_000
                txt = (f"Sebuah instansi pemerintah membeli perlengkapan kantor seharga {rp(nilai_gov)} (belum PPN), dan pada hari yang sama sebuah BUMN membeli peralatan senilai {rp(nilai_bumn)} (belum PPN, tidak terpecah) dari {comp}. "
                       f"Berapa total PPh Pasal 22 yang wajib dipungut oleh kedua pihak menurut PMK 51/2025?")
                exp = f"Batas pengecualian PPh 22: Instansi Pemerintah <= Rp2 jt ({rp(p_gov)}), BUMN <= Rp10 jt ({rp(p_bumn)}). Tarif 1,5% x DPP memenuhi syarat -> total = {rp(correct)}."
                q = make_q("PPh Potong/Pungut", "A", "hitungan", "", txt, rp(correct),
                           [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)

        if q and q["text"] not in seen:
            seen.add(q["text"])
            res.append(q)
    return res

def gen_ppn(rng: random.Random, needed: int) -> list[dict]:
    res = []
    seen = set()
    attempts = 0
    while len(res) < needed and attempts < 3500:
        attempts += 1
        mode = attempts % 6
        comp = rng.choice(COMPANIES)
        person = rng.choice(PERSONS)
        if mode == 0:
            # PPN KMS 2.2% (wajib keluarkan harga tanah!)
            luas = rng.choice([200, 220, 250, 300, 350, 420])
            tanah = rng.choice([400_000_000, 500_000_000, 750_000_000, 900_000_000])
            konstruksi = rng.choice([200_000_000, 300_000_000, 400_000_000, 500_000_000, 600_000_000, 800_000_000])
            correct = konstruksi * 22 // 1000
            d1 = (tanah + konstruksi) * 22 // 1000  # trap: ikutkan harga tanah
            d2 = konstruksi * 11 // 100  # trap: pakai tarif 11%
            d3 = konstruksi * 12 // 100  # trap: pakai tarif 12%
            d4 = (tanah + konstruksi) * 11 // 100
            txt = (f"Pada {rng.choice(MONTHS[:10])} 2026, {person} membangun sendiri rumah tinggal seluas {luas} m² di luar kegiatan usahanya. "
                   f"Pengeluaran bulan tersebut meliputi pembelian tanah {rp(tanah)} dan biaya material/tukang {rp(konstruksi)}. Berapa PPN KMS yang terutang (PMK 11/2025)?")
            exp = f"PPN KMS (luas >= 200 m²) = besaran tertentu 2,2% dari total biaya konstruksi TANPA harga perolehan tanah: 2,2% x {rp(konstruksi)} = {rp(correct)}."
            q = make_q("PPN & SPT PPN", "A", "hitungan", "Klaster 5: PPN KMS & PPh 22", txt, rp(correct),
                       [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        elif mode == 1:
            # PMK 131/2024: Non-mewah (efektif 11%) vs Barang Mewah (12% penuh)
            non_mewah = rng.choice([100_000_000, 200_000_000, 240_000_000, 300_000_000, 450_000_000, 600_000_000])
            mewah = rng.choice([100_000_000, 150_000_000, 200_000_000, 250_000_000])
            p_nm = non_mewah * 11 // 100
            p_mw = mewah * 12 // 100
            correct = p_nm + p_mw
            d1 = (non_mewah + mewah) * 11 // 100  # trap: barang mewah ikut 11%
            d2 = (non_mewah + mewah) * 12 // 100  # trap: non-mewah ikut 12% penuh
            d3 = non_mewah * 12 // 100 + mewah * 11 // 100
            d4 = correct + 10_000_000
            txt = (f"Pada {rng.choice(MONTHS[:10])} 2026, {comp} (PKP) menjual barang bukan mewah seharga {rp(non_mewah)} dan 1 unit barang mewah (objek PPnBM) seharga {rp(mewah)} (keduanya belum termasuk PPN/PPnBM). "
                   f"Berdasarkan PMK 131/2024, berapa total PPN yang wajib dipungut atas kedua penjualan tersebut?")
            exp = f"Bukan mewah = 12% x (11/12 x {rp(non_mewah)}) = efektif 11% ({rp(p_nm)}). Barang mewah = 12% penuh x {rp(mewah)} = {rp(p_mw)}. Total PPN = {rp(correct)}."
            q = make_q("PPN & SPT PPN", "A", "hitungan", "", txt, rp(correct),
                       [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        elif mode == 2:
            # Pedoman Sebanding Pajak Masukan (Pasal 9 ayat 6)
            p_kena = rng.choice([300_000_000, 400_000_000, 600_000_000, 700_000_000, 800_000_000])
            p_tot = 1_000_000_000
            p_bebas = p_tot - p_kena
            pm_kena = rng.choice([20_000_000, 30_000_000, 40_000_000])
            pm_bebas = rng.choice([10_000_000, 15_000_000, 25_000_000])
            pm_bersama = rng.choice([50_000_000, 60_000_000, 80_000_000, 100_000_000])
            pm_prop = pm_bersama * p_kena // p_tot
            correct = pm_kena + pm_prop
            d1 = pm_kena + pm_bersama  # trap: kredit semua PM bersama
            d2 = pm_kena + pm_bebas + pm_prop  # trap: ikutkan PM bebas
            d3 = pm_kena  # trap: lupa PM bersama
            d4 = pm_kena + pm_bebas + pm_bersama
            txt = (f"{comp} (PKP) melakukan penyerahan terutang PPN {rp(p_kena)} dan penyerahan dibebaskan PPN {rp(p_bebas)}. "
                   f"Pajak Masukan khusus penyerahan terutang {rp(pm_kena)}, khusus penyerahan dibebaskan {rp(pm_bebas)}, dan Pajak Masukan bersama {rp(pm_bersama)}. "
                   f"Berapa total Pajak Masukan yang dapat dikreditkan?")
            exp = f"PM khusus terutang ({rp(pm_kena)}) + bagian proporsional PM bersama [({rp(p_kena)}/{rp(p_tot)}) x {rp(pm_bersama)} = {rp(pm_prop)}] = {rp(correct)}. PM khusus dibebaskan ({rp(pm_bebas)}) tidak dapat dikreditkan."
            q = make_q("PPN & SPT PPN", "B", "hitungan", "", txt, rp(correct),
                       [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        elif mode == 3:
            # PMK 11/2025 Besaran Tertentu 1.1% (Mobil bekas, Freight Forwarding, AYDA)
            sub_type = rng.choice([
                "penyerahan kendaraan bermotor bekas",
                "jasa pengurusan transportasi (freight forwarding)",
                "penyerahan agunan yang diambil alih (AYDA)",
                "jasa pengiriman paket pos/ekspres"
            ])
            nilai = rng.choice([100_000_000, 200_000_000, 300_000_000, 500_000_000, 800_000_000])
            correct = nilai * 11 // 1000
            d1 = nilai * 11 // 100  # 11%
            d2 = nilai * 22 // 1000  # 2.2%
            d3 = nilai * 12 // 100  # 12%
            d4 = nilai * 10 // 1000  # 1%
            txt = f"{comp} (PKP) melakukan {sub_type} dengan nilai transaksi {rp(nilai)} (belum PPN). Berdasarkan PMK 11/2025, berapa PPN besaran tertentu yang wajib dipungut?"
            exp = f"PMK 11/2025 menetapkan tarif PPN besaran tertentu sebesar 1,1% (10% x efektif 11%) untuk {sub_type}: 1,1% x {rp(nilai)} = {rp(correct)}."
            q = make_q("PPN & SPT PPN", "A", "hitungan", "", txt, rp(correct),
                       [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
        elif mode == 4:
            # Pengukuhan PKP jabatan (80% dari PK) & Masa pengkreditan faktur (+3 masa)
            if attempts % 2 == 0:
                pk_seharusnya = rng.choice([150_000_000, 200_000_000, 250_000_000, 400_000_000, 500_000_000])
                correct = pk_seharusnya * 80 // 100
                d1 = 0
                d2 = pk_seharusnya * 50 // 100
                d3 = pk_seharusnya
                d4 = pk_seharusnya * 20 // 100
                txt = (f"{comp} terlambat mendaftarkan diri sebagai PKP sehingga dikukuhkan secara jabatan. Untuk masa pajak sebelum pengukuhan, "
                       f"Pajak Keluaran yang seharusnya dipungut sebesar {rp(pk_seharusnya)}. Berapa Pajak Masukan yang dapat dikreditkan menurut Pasal 9 ayat (9a) UU PPN?")
                exp = f"Pasal 9 ayat (9a) UU PPN menetapkan pengkreditan Pajak Masukan sebelum pengukuhan PKP sebesar 80% dari Pajak Keluaran yang seharusnya dipungut: 80% x {rp(pk_seharusnya)} = {rp(correct)}."
                q = make_q("PPN & SPT PPN", "A", "hitungan", "", txt, rp(correct),
                           [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)
            else:
                m_idx = rng.randint(0, 7)  # Jan .. Aug
                max_idx = m_idx + 3
                txt = f"{comp} (PKP) menerima Faktur Pajak Masukan yang sah tertanggal 15 {MONTHS[m_idx]} 2026. Paling lambat pada Masa Pajak apakah Faktur Pajak Masukan tersebut masih dapat dikreditkan dalam SPT Masa PPN?"
                corr = f"Masa Pajak {MONTHS[max_idx]} 2026"
                dists = [
                    f"Masa Pajak {MONTHS[m_idx+2]} 2026",
                    f"Masa Pajak {MONTHS[m_idx+4]} 2026",
                    f"Masa Pajak {MONTHS[m_idx]} 2026 saja"
                ]
                exp = f"Pasal 9 ayat (9) UU PPN: Pajak Masukan dapat dikreditkan pada masa pajak yang sama atau paling lama 3 masa pajak berikutnya ({MONTHS[m_idx]} + 3 = {MONTHS[max_idx]} 2026)."
                q = make_q("PPN & SPT PPN", "A", "kasus", "", txt, corr, dists, exp, rng)
        else:
            # Penghitungan PPN Kurang/Lebih Bayar SPT Masa (PK kode 01 vs kode 02/08, PM valid vs sedan/kode 08)
            pk_01 = rng.choice([55_000_000, 66_000_000, 88_000_000, 110_000_000])
            pk_02 = rng.choice([22_000_000, 33_000_000])  # dipungut bendahara -> bukan PK yang disetor sendiri
            pm_valid = rng.choice([25_000_000, 30_000_000, 40_000_000])
            pm_sedan = rng.choice([15_000_000, 22_000_000])  # sedan direksi -> non-creditable
            correct = pk_01 - pm_valid
            d1 = (pk_01 + pk_02) - pm_valid  # trap: ikutkan kode 02
            d2 = pk_01 - (pm_valid + pm_sedan)  # trap: kreditkan PM sedan
            d3 = (pk_01 + pk_02) - (pm_valid + pm_sedan)
            d4 = pk_01 + pm_valid
            txt = (f"Selama Masa Pajak {rng.choice(MONTHS[:10])} 2026, {comp} (PKP) mencatat: "
                   f"PPN keluaran atas penjualan normal kode 01 sebesar {rp(pk_01)}, PPN atas penjualan ke Instansi Pemerintah kode 02 sebesar {rp(pk_02)}, "
                   f"Pajak Masukan pembelian bahan baku {rp(pm_valid)}, dan Pajak Masukan pembelian mobil sedan direksi {rp(pm_sedan)}. "
                   f"Berapa PPN Kurang Bayar yang wajib disetor sendiri oleh {comp}?")
            exp = f"PK disetor sendiri hanya kode 01 ({rp(pk_01)}) karena kode 02 disetor Instansi Pemerintah. PM yang boleh dikreditkan hanya bahan baku ({rp(pm_valid)}); sedan direksi tidak dapat dikreditkan. Kurang Bayar = {rp(pk_01)} - {rp(pm_valid)} = {rp(correct)}."
            q = make_q("PPN & SPT PPN", "B", "hitungan", "", txt, rp(correct),
                       [rp(d1), rp(d2), rp(d3), rp(d4)], exp, rng)

        if q and q["text"] not in seen:
            seen.add(q["text"])
            res.append(q)
    return res


def main():
    rng = random.Random(20261017)
    curated = extract_curated_100()
    authored = build_authored_questions(rng)

    # Group existing + authored by chapter
    by_ch = {ch: [] for ch in CHAPTER_TARGETS}
    global_seen = set()
    for q in curated:
        by_ch[q["chapter"]].append(q)
        global_seen.add(re.sub(r"\s+", " ", q["text"].strip().lower()))
    for q in authored:
        norm = re.sub(r"\s+", " ", q["text"].strip().lower())
        if norm not in global_seen:
            global_seen.add(norm)
            by_ch[q["chapter"]].append(q)

    generators = {
        "Bea Meterai": gen_bea_meterai,
        "KUP, PPSP & Pengadilan Pajak": gen_kup,
        "PBB-P5L": gen_pbb,
        "PPh OP & PPh 21": gen_pph_op_21,
        "PPh Badan & Akuntansi Pajak": gen_pph_badan,
        "PPh Potong/Pungut": gen_pph_potput,
        "PPN & SPT PPN": gen_ppn,
    }

    for ch, target in CHAPTER_TARGETS.items():
        need = target - len(by_ch[ch])
        if need < 0:
            raise RuntimeError(f"Chapter {ch} exceeded target ({len(by_ch[ch])} > {target})")
        if need > 0:
            # Request surplus and filter against global_seen
            generated = generators[ch](rng, need + 50)
            added = 0
            for q in generated:
                norm = re.sub(r"\s+", " ", q["text"].strip().lower())
                if norm not in global_seen:
                    global_seen.add(norm)
                    by_ch[ch].append(q)
                    added += 1
                    if added == need:
                        break
            if added < need:
                raise RuntimeError(f"Could not generate enough unique questions for {ch}: got {added}/{need}")

    # Combine keeping curated 1..100 first, then remaining 900 interleaved by chapter
    final_list = []
    curated_ids = set(range(1, 101))
    extra_queues = {}
    for ch in CHAPTER_TARGETS:
        for q in by_ch[ch]:
            if q.get("id") in curated_ids:
                final_list.append(q)
        extra_queues[ch] = [q for q in by_ch[ch] if q.get("id") not in curated_ids]

    final_list.sort(key=lambda x: x["id"])
    # Interleave remaining 900 cleanly across chapters
    ch_order = list(CHAPTER_TARGETS.keys())
    idx_map = {ch: 0 for ch in ch_order}
    while any(idx_map[ch] < len(extra_queues[ch]) for ch in ch_order):
        for ch in ch_order:
            i = idx_map[ch]
            if i < len(extra_queues[ch]):
                item = extra_queues[ch][i]
                final_list.append(item)
                idx_map[ch] += 1

    # Assign sequential IDs 1..1000
    for idx, q in enumerate(final_list, start=1):
        q["id"] = idx

    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(final_list, ensure_ascii=False, indent=2), encoding="utf-8")

    counts = Counter(q["chapter"] for q in final_list)
    ans_dist = Counter(q["answer"] for q in final_list)
    print(f"Built {len(final_list)} questions -> {OUT_JSON}")
    print("Chapter distribution:", dict(counts))
    print("Answer index distribution:", dict(sorted(ans_dist.items())))

if __name__ == "__main__":
    main()
