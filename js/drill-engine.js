// Unlimited client-side parametric UKP 2026 calculation drill engine (zero API, offline-ready)
(function (root) {
  function randInt(min, max) {
    return Math.floor(Math.random() * (max - min + 1)) + min;
  }
  function pick(arr) {
    return arr[Math.floor(Math.random() * arr.length)];
  }
  function rp(n) {
    const sign = n < 0 ? '-' : '';
    return sign + 'Rp' + Math.abs(Math.round(n)).toLocaleString('id-ID');
  }
  function pph17(pkp) {
    if (pkp <= 0) return 0;
    const brackets = [
      [60_000_000, 5],
      [250_000_000, 15],
      [500_000_000, 25],
      [5_000_000_000, 30],
      [Infinity, 35],
    ];
    let tax = 0;
    let prev = 0;
    for (const [limit, pct] of brackets) {
      if (pkp <= prev) break;
      const slice = Math.min(pkp, limit) - prev;
      tax += Math.round((slice * pct) / 100);
      prev = limit;
    }
    return tax;
  }

  function finalize(chapter, level, cluster, text, correctVal, wrongVals, explanation, isRawText = false) {
    const formatOpt = (v) => (isRawText ? String(v) : rp(v));
    const seen = new Set();
    const opts = [];
    const candidates = [correctVal, ...wrongVals];
    for (const c of candidates) {
      const s = formatOpt(c);
      if (!seen.has(s)) {
        seen.add(s);
        opts.push({ label: s, isCorrect: opts.length === 0 });
      }
      if (opts.length === 4) break;
    }
    let bump = 1;
    while (opts.length < 4 && !isRawText) {
      const s = rp(Number(correctVal) + bump * 1_000_000);
      if (!seen.has(s)) {
        seen.add(s);
        opts.push({ label: s, isCorrect: false });
      }
      bump++;
    }
    for (let i = opts.length - 1; i > 0; i--) {
      const j = randInt(0, i);
      [opts[i], opts[j]] = [opts[j], opts[i]];
    }
    const answer = opts.findIndex((o) => o.isCorrect);
    return {
      chapter,
      level,
      type: 'hitungan',
      cluster,
      text,
      options: opts.map((o) => o.label),
      answer,
      explanation,
    };
  }

  const COMPANIES = ['PT Nusantara', 'PT Sejahtera', 'PT Karya Mandiri', 'PT Surya Abadi', 'CV Maju Jaya', 'PT Bintang Prima', 'PT Delta Energi'];
  const PERSONS = ['Tuan Andi', 'Tuan Budi', 'Tuan Dimas', 'Tuan Reza', 'Ibu Maya', 'Ibu Ratna', 'Nona Sari'];

  const TEMPLATES = [
    // 1. Bea Meterai Multi Dokumen
    {
      chapter: 'Bea Meterai',
      build() {
        const comp = pick(COMPANIES);
        const pas5 = randInt(1, 3);
        const gt5 = randInt(1, 5);
        const valGt = pick([5_500_000, 7_000_000, 12_000_000, 18_500_000]);
        const perj = randInt(1, 3);
        const rangkap = pick([2, 3]);
        const cek = randInt(1, 2);
        const ans = (gt5 + perj * rangkap + cek) * 10_000;
        return finalize(
          'Bea Meterai',
          'A',
          'Klaster 1: Bea Meterai',
          `${comp} membuat dokumen: (${pas5} kuitansi pas Rp5.000.000), (${gt5} kuitansi masing-masing ${rp(valGt)}), (${perj} perjanjian sewa Rp2.500.000 masing-masing dibuat ${rangkap} rangkap asli), dan (${cek} cek bank senilai Rp4.000.000). Berapa total Bea Meterai terutang?`,
          ans,
          [
            (pas5 + gt5 + perj * rangkap + cek) * 10_000,
            (gt5 + perj + cek) * 10_000,
            (gt5 + perj * rangkap) * 10_000,
            ans + 20_000,
          ],
          `Kuitansi pas Rp5 jt = Rp0 (wajib > Rp5 jt); ${gt5} kuitansi > Rp5 jt = ${rp(gt5 * 10_000)}; perjanjian tanpa batas nilai (${perj} × ${rangkap} rangkap) = ${rp(perj * rangkap * 10_000)}; cek tanpa batas nilai = ${rp(cek * 10_000)}. Total = ${rp(ans)} (UU 10/2020).`
        );
      },
    },
    // 2. Bea Meterai Pemeteraian Kemudian
    {
      chapter: 'Bea Meterai',
      build() {
        const obj = randInt(1, 5);
        const nonObj = randInt(1, 4);
        const ans = obj * 20_000 + nonObj * 10_000;
        return finalize(
          'Bea Meterai',
          'A',
          'Klaster 1: Bea Meterai',
          `Untuk alat bukti di pengadilan pada Oktober 2026, diajukan ${obj} lembar perjanjian lama yang dahulu lupa dimeteraikan dan ${nonObj} lembar tanda terima gaji yang sejak awal bukan objek Bea Meterai. Berapa total biaya pemeteraian kemudian?`,
          ans,
          [(obj + nonObj) * 10_000, (obj + nonObj) * 20_000, obj * 20_000, ans + 10_000],
          `${obj} dokumen objek belum bermeterai = ${obj} × (Rp10.000 + denda 100%) = ${rp(obj * 20_000)}. ${nonObj} dokumen bukan objek sebagai alat bukti di pengadilan = ${nonObj} × Rp10.000 (tanpa sanksi) = ${rp(nonObj * 10_000)}. Total = ${rp(ans)}.`
        );
      },
    },
    // 3. KUP Sanksi Bunga Pasal 8(2a) / 13(2)
    {
      chapter: 'KUP, PPSP & Pengadilan Pajak',
      build() {
        const comp = pick(COMPANIES);
        const tax = pick([80_000_000, 100_000_000, 150_000_000, 200_000_000, 250_000_000]);
        const isSkpkb = Math.random() < 0.5;
        if (isSkpkb) {
          const months = randInt(25, 34);
          const rateBp = pick([180, 184, 188]);
          const ans = 24 * rateBp * (tax / 10_000);
          return finalize(
            'KUP, PPSP & Pengadilan Pajak',
            'A',
            'Klaster 2: Angka Kunci KUP',
            `KPP menerbitkan SKPKB Pasal 13 ayat (2) atas kurang bayar PPh Badan ${comp} sebesar ${rp(tax)} dengan rentang waktu ${months} bulan sejak akhir tahun pajak. Jika tarif bunga KMK awal penghitungan ${(rateBp / 100).toFixed(2).replace('.', ',')}%/bulan, berapa sanksi bunga dalam SKPKB?`,
            ans,
            [months * rateBp * (tax / 10_000), 24 * 200 * (tax / 10_000), 12 * rateBp * (tax / 10_000), ans + rateBp * (tax / 10_000)],
            `Sanksi bunga Pasal 13 ayat (2) UU KUP dibatasi maksimal 24 bulan (meski lewat ${months} bulan): 24 × ${(rateBp / 100).toFixed(2).replace('.', ',')}% × ${rp(tax)} = ${rp(ans)}.`
          );
        } else {
          const fullM = randInt(2, 9);
          const days = randInt(3, 20);
          const m = fullM + 1;
          const rateBp = pick([99, 101, 105, 109]);
          const ans = m * rateBp * (tax / 10_000);
          return finalize(
            'KUP, PPSP & Pengadilan Pajak',
            'A',
            'Klaster 2: Angka Kunci KUP',
            `${comp} melakukan pembetulan SPT Masa dengan kurang bayar ${rp(tax)} dan melunasinya terlambat ${fullM} bulan ${days} hari dari jatuh tempo. Bila tarif bunga KMK awal penghitungan ${(rateBp / 100).toFixed(2).replace('.', ',')}%/bulan, berapa sanksi bunga Pasal 8 ayat (2a)?`,
            ans,
            [fullM * rateBp * (tax / 10_000), m * 200 * (tax / 10_000), (m + 1) * rateBp * (tax / 10_000), ans - rateBp * (tax / 10_000)],
            `${fullM} bulan ${days} hari dihitung ${m} bulan (bagian bulan dihitung penuh 1 bulan): ${m} × ${(rateBp / 100).toFixed(2).replace('.', ',')}% × ${rp(tax)} = ${rp(ans)}.`
          );
        }
      },
    },
    // 4. KUP Keberatan 30% vs Banding 60%
    {
      chapter: 'KUP, PPSP & Pengadilan Pajak',
      build() {
        const comp = pick(COMPANIES);
        const skpkb = pick([500_000_000, 600_000_000, 800_000_000]);
        const paid = pick([100_000_000, 150_000_000, 200_000_000]);
        const decision = skpkb - pick([0, 100_000_000]);
        const isAppeal = Math.random() < 0.5;
        const base = decision - paid;
        if (isAppeal) {
          const ans = Math.round(base * 0.6);
          return finalize(
            'KUP, PPSP & Pengadilan Pajak',
            'A',
            '',
            `${comp} menerima SKPKB ${rp(skpkb)}, hanya menyetujui & melunasi ${rp(paid)} sebelum keberatan. Keberatan ditolak dan pada tingkat banding Pengadilan Pajak menetapkan pajak terutang ${rp(decision)}. Berapa total denda sengketa yang harus dibayar?`,
            ans,
            [base, Math.round(base * 0.3) + Math.round(base * 0.6), Math.round(decision * 0.6), Math.round(base * 0.3)],
            `Pengajuan banding menggugurkan denda keberatan 30% dan menggantinya dengan denda banding 60% (UU HPP): 60% × (${rp(decision)} - ${rp(paid)}) = ${rp(ans)}.`
          );
        } else {
          const ans = Math.round(base * 0.3);
          return finalize(
            'KUP, PPSP & Pengadilan Pajak',
            'A',
            '',
            `${comp} menerima SKPKB ${rp(skpkb)} (menyetujui dan membayar ${rp(paid)} sebelum keberatan). SK Keberatan menetapkan pajak ${rp(decision)} dan ${comp} tidak mengajukan banding. Berapa denda Pasal 25 ayat (9) UU KUP?`,
            ans,
            [Math.round(base * 0.5), Math.round(base * 0.6), Math.round(decision * 0.3), Math.round(base * 0.75)],
            `Denda keberatan tidak banding (UU HPP) = 30% × (SK Keberatan - jumlah dibayar sebelum keberatan) = 30% × (${rp(decision)} - ${rp(paid)}) = ${rp(ans)}.`
          );
        }
      },
    },
    // 5. PBB-P5L
    {
      chapter: 'PBB-P5L',
      build() {
        const comp = pick(COMPANIES);
        const ha = pick([20, 30, 40, 50, 75, 100, 120]);
        const njopM2 = pick([20_000, 30_000, 40_000, 50_000]);
        const bumi = ha * 10_000 * njopM2;
        const bangBase = pick([2_000_000_000, 4_000_000_000, 6_000_000_000]);
        const bang = bangBase + 12_000_000;
        const total = bumi + bang;
        const dasar = total - 12_000_000;
        const ans = Math.round(dasar * 0.002);
        return finalize(
          'PBB-P5L',
          'B',
          'Klaster 3: PBB-P5L',
          `${comp} (sektor perkebunan PBB-P5L) menguasai areal produktif ${ha} hektare dengan NJOP bumi ${rp(njopM2)}/m² dan bangunan pabrik ${rp(bang)}. Jika NJOPTKP Rp12.000.000, berapa PBB-P5L terutang?`,
          ans,
          [Math.round(total * 0.002), Math.round(dasar * 0.005), Math.round(dasar * 0.001), Math.round(dasar * 0.004)],
          `Bumi = ${ha} ha × 10.000 m² × ${rp(njopM2)} = ${rp(bumi)}. Total NJOP = ${rp(total)}. Dikurangi NJOPTKP Rp12 jt = ${rp(dasar)}. Tarif efektif PBB-P5L (0,5% × 40% = 0,2%) × ${rp(dasar)} = ${rp(ans)}.`
        );
      },
    },
    // 6. PPh Final 0.5% OP (PP 20/2026)
    {
      chapter: 'PPh OP & PPh 21',
      build() {
        const person = pick(PERSONS);
        const omzet = pick([650_000_000, 820_000_000, 1_150_000_000, 1_600_000_000, 2_250_000_000, 3_400_000_000]);
        const kena = omzet - 500_000_000;
        const ans = Math.round(kena * 0.005);
        return finalize(
          'PPh OP & PPh 21',
          'A',
          'Klaster 4: PPh OP (PH & Final 0,5%)',
          `${person} adalah usahawan orang pribadi pengguna PPh Final 0,5% (PP 55/2022 s.t.d.d. PP 20/2026) dengan total omzet tahun 2026 sebesar ${rp(omzet)}. Berapa PPh Final terutang Tahun 2026?`,
          ans,
          [Math.round(omzet * 0.005), Math.round(kena * 0.01), Math.round(omzet * 0.01), 0],
          `Wajib Pajak Orang Pribadi mendapat bagian peredaran bruto tidak kena pajak hingga Rp500.000.000: (${rp(omzet)} - Rp500.000.000) × 0,5% = ${rp(ans)} (PP 20/2026).`
        );
      },
    },
    // 7. PPh OP Pisah Harta (PH)
    {
      chapter: 'PPh OP & PPh 21',
      build() {
        const combos = [
          [300_000_000, 100_000_000],
          [350_000_000, 150_000_000],
          [400_000_000, 200_000_000],
          [600_000_000, 200_000_000],
          [500_000_000, 300_000_000],
        ];
        const [ns, ni] = pick(combos);
        const deps = randInt(0, 3);
        const ptkp = 54_000_000 + 4_500_000 + 54_000_000 + deps * 4_500_000;
        const tot = ns + ni;
        const pkp = tot - ptkp;
        const pphTot = pph17(pkp);
        const ans = Math.round((pphTot * ni) / tot);
        const wrongSep = pph17(ni - 54_000_000);
        const wrongNoWifePtkp = Math.round((pph17(tot - (58_500_000 + deps * 4_500_000)) * ni) / tot);
        return finalize(
          'PPh OP & PPh 21',
          'A',
          'Klaster 4: PPh OP (PH & Final 0,5%)',
          `Suami (neto usaha ${rp(ns)}) dan istri (neto kerja ${rp(ni)}) berstatus Pisah Harta (PH) dengan ${deps} anak tanggungan per 1 Januari 2026. Berapa PPh terutang yang menjadi bagian istri?`,
          ans,
          [wrongSep, pphTot, wrongNoWifePtkp, pphTot - ans],
          `Status PH digabung dahulu: Neto = ${rp(tot)}. PTKP K/I/${deps} = ${rp(ptkp)}. PKP = ${rp(pkp)}. PPh gabungan Pasal 17 = ${rp(pphTot)}. Bagian istri = (${rp(ni)} / ${rp(tot)}) × ${rp(pphTot)} = ${rp(ans)}.`
        );
      },
    },
    // 8. PPh 21 Bukan Pegawai
    {
      chapter: 'PPh OP & PPh 21',
      build() {
        const bruto = pick([40_000_000, 60_000_000, 90_000_000, 120_000_000, 150_000_000, 200_000_000]);
        const hasNpwp = Math.random() < 0.7;
        const dpp = bruto / 2;
        const base = pph17(dpp);
        const ans = hasNpwp ? base : Math.round(base * 1.2);
        return finalize(
          'PPh OP & PPh 21',
          'A',
          '',
          `${pick(COMPANIES)} membayar honorarium sekali bayar sebesar ${rp(bruto)} kepada ${pick(PERSONS)} (bukan pegawai, ${hasNpwp ? 'memiliki NPWP' : 'tanpa NPWP'}). Berapa PPh Pasal 21 yang wajib dipotong?`,
          ans,
          [pph17(bruto), Math.round(bruto * 0.02), hasNpwp ? Math.round(base * 1.2) : base, Math.round(base * 2)],
          `PPh 21 bukan pegawai (PMK 168/2023) = Tarif Pasal 17 × (50% × bruto ${rp(bruto)} = ${rp(dpp)}) = ${rp(base)}${hasNpwp ? '.' : `, ditambah +20% (tanpa NPWP) = ${rp(ans)}.`}`
        );
      },
    },
    // 9. PPh Badan Pasal 31E
    {
      chapter: 'PPh Badan & Akuntansi Pajak',
      build() {
        const comp = pick(COMPANIES);
        const [omzet, pkp] = pick([
          [8_000_000_000, 1_000_000_000],
          [12_000_000_000, 1_500_000_000],
          [16_000_000_000, 2_000_000_000],
          [24_000_000_000, 3_000_000_000],
          [32_000_000_000, 4_000_000_000],
          [48_000_000_000, 5_000_000_000],
        ]);
        const pkpFas = Math.round((4_800_000_000 / omzet) * pkp);
        const pkpNon = pkp - pkpFas;
        const ans = Math.round(pkpFas * 0.11 + pkpNon * 0.22);
        return finalize(
          'PPh Badan & Akuntansi Pajak',
          'B',
          '',
          `${comp} pada Tahun 2026 mencatat peredaran bruto ${rp(omzet)} dan PKP sebesar ${rp(pkp)}. Berapa PPh Badan terutang dengan fasilitas Pasal 31E UU PPh?`,
          ans,
          [Math.round(pkp * 0.22), Math.round(pkp * 0.11), Math.round(pkpFas * 0.22 + pkpNon * 0.11), ans + 33_000_000],
          `PKP fasilitas 11% = (4,8 M / ${omzet / 1_000_000_000} M) × ${rp(pkp)} = ${rp(pkpFas)} (PPh ${rp(pkpFas * 0.11)}). Sisa PKP ${rp(pkpNon)} kena 22% (${rp(pkpNon * 0.22)}). Total = ${rp(ans)}.`
        );
      },
    },
    // 10. PPh 22 BBM & Impor
    {
      chapter: 'PPh Potong/Pungut',
      build() {
        const pert = pick([2_000_000_000, 4_000_000_000, 6_000_000_000]);
        const nonPert = pick([1_000_000_000, 2_000_000_000, 3_000_000_000]);
        const ans = Math.round(pert * 0.0025 + nonPert * 0.003);
        return finalize(
          'PPh Potong/Pungut',
          'A',
          'Klaster 5: PPN KMS & PPh 22',
          `Sesuai PMK 51/2025, produsen/importir BBM menjual BBM ke SPBU Pertamina ${rp(pert)} dan ke SPBU swasta non-Pertamina ${rp(nonPert)} (belum PPN). Berapa total PPh Pasal 22 final yang dipungut?`,
          ans,
          [Math.round((pert + nonPert) * 0.003), Math.round((pert + nonPert) * 0.0025), Math.round(pert * 0.003 + nonPert * 0.0025), Math.round((pert + nonPert) * 0.015)],
          `PMK 51/2025: SPBU Pertamina 0,25% final (${rp(pert * 0.0025)}) + SPBU non-Pertamina 0,3% final (${rp(nonPert * 0.003)}) = ${rp(ans)}.`
        );
      },
    },
    // 11. PPN KMS (2.2% tanpa tanah)
    {
      chapter: 'PPN & SPT PPN',
      build() {
        const person = pick(PERSONS);
        const luas = pick([210, 240, 280, 320, 400]);
        const tanah = pick([400_000_000, 600_000_000, 800_000_000]);
        const konst = pick([250_000_000, 350_000_000, 450_000_000, 600_000_000]);
        const ans = Math.round(konst * 0.022);
        return finalize(
          'PPN & SPT PPN',
          'A',
          'Klaster 5: PPN KMS & PPh 22',
          `${person} membangun sendiri rumah tinggal seluas ${luas} m² di luar kegiatan usaha. Bulan ini ia membeli tanah ${rp(tanah)} dan mengeluarkan biaya material serta upah tukang ${rp(konst)}. Berapa PPN KMS yang terutang (PMK 11/2025)?`,
          ans,
          [Math.round((tanah + konst) * 0.022), Math.round(konst * 0.11), Math.round(konst * 0.12), Math.round((tanah + konst) * 0.11)],
          `PPN KMS = 2,2% × biaya konstruksi TANPA harga perolehan tanah (syarat luas >= 200 m²): 2,2% × ${rp(konst)} = ${rp(ans)}.`
        );
      },
    },
    // 12. PPN PMK 131/2024 Non-mewah (11%) vs Barang Mewah (12%)
    {
      chapter: 'PPN & SPT PPN',
      build() {
        const comp = pick(COMPANIES);
        const nm = pick([200_000_000, 300_000_000, 400_000_000, 500_000_000]);
        const mw = pick([100_000_000, 150_000_000, 250_000_000]);
        const ans = Math.round(nm * 0.11 + mw * 0.12);
        return finalize(
          'PPN & SPT PPN',
          'A',
          '',
          `${comp} (PKP) menjual barang bukan mewah senilai ${rp(nm)} dan barang mewah (objek PPnBM) senilai ${rp(mw)} (belum PPN/PPnBM). Sesuai PMK 131/2024, berapa total PPN yang dipungut?`,
          ans,
          [Math.round((nm + mw) * 0.11), Math.round((nm + mw) * 0.12), Math.round(nm * 0.12 + mw * 0.11), ans + 10_000_000],
          `Bukan mewah = 12% × 11/12 × ${rp(nm)} = efektif 11% (${rp(nm * 0.11)}). Barang mewah = 12% penuh × ${rp(mw)} = ${rp(mw * 0.12)}. Total = ${rp(ans)}.`
        );
      },
    },
  ];

  function generate(chapterFilter = 'ALL') {
    const pool = chapterFilter === 'ALL' ? TEMPLATES : TEMPLATES.filter((t) => t.chapter === chapterFilter);
    const chosen = pick(pool.length ? pool : TEMPLATES);
    return chosen.build();
  }

  function getChapters() {
    return Array.from(new Set(TEMPLATES.map((t) => t.chapter)));
  }

  const api = { generate, getChapters, pph17, rp };
  if (typeof module !== 'undefined' && module.exports) {
    module.exports = api;
  } else {
    root.DrillEngine = api;
  }
})(typeof window !== 'undefined' ? window : globalThis);
