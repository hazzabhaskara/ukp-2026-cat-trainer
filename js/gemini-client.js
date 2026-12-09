// Client-side Google Gemini API integration (BYOK, default free gemini-4-hydrogen + Google Search Grounding)
(function (root) {
  const GEMINI_KEY_STORAGE = 'ukp_2026_gemini_api_key_v1';
  const GEMINI_PREF_STORAGE = 'ukp_2026_gemini_prefs_v1';

  const MODELS = [
    { id: 'gemini-4-hydrogen', label: 'Gemini 4 Hydrogen (Gratis — Rekomendasi)', tier: 'free' },
    { id: 'gemini-3.8-flash', label: 'Gemini 3.8 Flash (Gratis)', tier: 'free' },
    { id: 'gemini-3.5-flash-lite', label: 'Gemini 3.5 Flash-Lite (Gratis & Cepat)', tier: 'free' },
    { id: 'gemini-4-neon', label: 'Gemini 4 Neon (Perlu API Billing / Antigravity Remote)', tier: 'paid' },
    { id: 'gemini-4-carbon', label: 'Gemini 4 Carbon (Perlu API Billing / Antigravity Remote)', tier: 'paid' },
  ];

  const UKP_TAX_CONTEXT = `Kamu adalah tutor dan pembuat soal Uji Kompetensi Perpajakan (UKP) Kemenkeu RI (Tingkat A & B) standar regulasi per Oktober 2026.
WAJIB gunakan ketentuan terbaru per Oktober 2026 berikut:
1. PPN (PMK 131/2024, PMK 11/2025, PMK 50/2025, PMK 81/2024): Tarif 12%; barang/jasa bukan mewah memakai DPP Nilai Lain 11/12 (efektif 11%); barang mewah PPnBM tarif 12% penuh; ekspor BKP/JKP 0%; KMS 2,2% (tanpa harga tanah, luas >=200 m2); mobil bekas/freight forwarding/AYDA 1,1%; aset kripto bukan objek PPN; kode 07 (tidak dipungut) PM dapat dikreditkan vs kode 08 (dibebaskan) PM tidak dapat dikreditkan; denda faktur 1% DPP.
2. KUP/PPSP (UU HPP, UU 1/2026, PMK 81/2024, PMK 164/2023, PMK 15/2025, PMK 28/2026, PMK 44/2026, PER-3/PJ/2026): OP pakai NIK, Badan NPWP 16 digit, cabang NITKU; setor PPh Masa tgl 15, lapor tgl 20; PPN akhir bulan berikutnya; lapor PKP akhir tahun buku saat omzet > Rp4,8 M; denda SPT OP/Masa lain Rp100 rb, PPN Rp500 rb, Badan Rp1 jt; bunga KUP maks 24 bln (tarif saat mulai hitung); SKPKB potput/PPN kenaikan 75%; SKPKBT 100%; keberatan denda 30% (12 bln), banding 60% (menggugurkan 30%, tanpa wajib bayar 50%), gugatan penagihan 14 hr vs lain 30 hr; Pasal 16/36 6 bln; pemeriksaan PMK 15/2025 (lengkap 5 bln, terfokus 3 bln, spesifik 1 bln, data konkret 10 HK, tanggapan SPHP 5 HK); restitusi 17D PMK 28/2026 (OP usaha <=100 jt / 15 HK; Badan omzet <=50 M & LB <=1 M / 1 bln; PPN LB <=1 M & penyerahan <=4,2 M); PPSP 7-21-2x24-14-14; Bukper Ps 8(3) 100%; Ps 44B 1x/3x/4x; UU 1/2026 hapus pidana minimum & "dan/atau"; PMK 44/2026 transisi brevet/D-III s.d. 31 Des 2026.
3. Bea Meterai (UU 10/2020, PMK 78/2024, UU 1/2026): Rp10.000; kuitansi > Rp5.000.000 (pas Rp5 jt bebas), ditanggung penerima saat diserahkan; perjanjian tiap rangkap tanpa batas nilai; cek/BG penerbit saat selesai dibuat; pemeteraian kemudian objek Rp20.000 / non-objek pengadilan Rp10.000; pemungut pola 15-15; pidana Ps 24-25 kategori V, Ps 26 kategori III.
4. PPh OP & 21 (UU HPP, PP 20/2026, PP 58/2023, PMK 168/2023, PMK 66/2023): Tarif Ps 17: 5%(<=60jt)/15%(>60-250jt)/25%(>250-500jt)/30%(>500jt-5M)/35%(>5M); PTKP 54jt/+4,5jt/+4,5jt(maks 3)/+54jt(K/I); biaya jabatan 5% maks 6jt/thn; PPh Final 0,5% OP bebas Rp500 jt & tanpa batas waktu (PT Perorangan tanpa batas waktu tapi tanpa bebas 500jt); PH digabung lalu proporsional neto; TER Jan-Nov & Ps 17 Desember; bukan pegawai 50% x bruto x Ps 17; tanpa NPWP PPh 21 +20%; pesangon 0/5/15/25%; JHT 0/5%.
5. PPh Badan & Akuntansi (UU HPP, PER-8/PJ/2025, PSAK 212/201/ISAK 123): Tarif 22% (Tbk 19%); Pasal 31E <=4,8M (11%), 4,8M-50M proporsional, >50M (22%); biaya kendaraan pegawai deductible 100% (KEP-220 dicabut); dividen DN ke badan non-objek tanpa syarat 25%; kompensasi rugi 5 thn; penyusutan Kel 1-4 (4/8/16/20 thn) & bangunan (20/10 thn); pajak tangguhan PSAK 212.
6. PPh Pot/Put (PMK 51/2025, PP 9/2022, PP 34/2016/2017): PPh 22 impor API 2,5% / non-API 7,5%, bendahara/BUMN 1,5% (>2jt / >10jt), BBM Pertamina 0,25% final vs non-Pertamina 0,3% final; PPh 23 15%/2% (tanpa NPWP +100% PPh 22/23); PPh 26 20% atau P3B; PPh 4(2) sewa tanah/bangunan 10% (+service charge), pengalihan 2,5%, konstruksi kecil 1,75%/menengah-besar 2,65%/non-SBU 4%/konsultansi 3,5%-6%.
7. PBB-P5L (UU PBB, PMK 129/2023, PMK 71/2026): 0,5% x 40% x (NJOP - 12jt) = 0,2%; sektor lainnya <1M NJKP 20%; SPPT 6 bln, SKP 1 bln, keberatan 3 bln tanpa denda; denda telat 2%/bln maks 24 bln; PMK 129/2023 75%/100% tanpa bebas tunggakan; Ps 27A s.d. 1 Okt 2028.`;

  function getApiKey() {
    try {
      return localStorage.getItem(GEMINI_KEY_STORAGE) || '';
    } catch (e) {
      return '';
    }
  }

  function setApiKey(key) {
    try {
      if (!key) localStorage.removeItem(GEMINI_KEY_STORAGE);
      else localStorage.setItem(GEMINI_KEY_STORAGE, key.trim());
    } catch (e) {}
  }

  function getPrefs() {
    try {
      const raw = localStorage.getItem(GEMINI_PREF_STORAGE);
      return raw ? JSON.parse(raw) : { model: 'gemini-4-hydrogen', useSearch: true };
    } catch (e) {
      return { model: 'gemini-4-hydrogen', useSearch: true };
    }
  }

  function savePrefs(prefs) {
    try {
      localStorage.setItem(GEMINI_PREF_STORAGE, JSON.stringify(prefs));
    } catch (e) {}
  }

  function parseJsonLoose(text) {
    const cleaned = (text || '').trim();
    const fence = cleaned.match(/```(?:json)?\s*([\s\S]*?)```/i);
    const candidate = fence ? fence[1].trim() : cleaned;
    try {
      return JSON.parse(candidate);
    } catch (e) {
      const arrStart = candidate.indexOf('[');
      const arrEnd = candidate.lastIndexOf(']');
      if (arrStart !== -1 && arrEnd > arrStart) {
        return JSON.parse(candidate.slice(arrStart, arrEnd + 1));
      }
      const objStart = candidate.indexOf('{');
      const objEnd = candidate.lastIndexOf('}');
      if (objStart !== -1 && objEnd > objStart) {
        return JSON.parse(candidate.slice(objStart, objEnd + 1));
      }
      throw new Error('Format JSON dari respons AI tidak valid. Coba ulangi atau matikan sementara opsi JSON ketat.');
    }
  }

  function formatApiError(status, bodyText, model) {
    let detail = bodyText || '';
    try {
      const parsed = JSON.parse(bodyText);
      detail = parsed?.error?.message || detail;
    } catch (e) {}
    if (status === 400 && /API key/i.test(detail)) {
      return 'API Key Gemini tidak valid. Periksa kembali API Key Anda dari Google AI Studio.';
    }
    if (status === 401 || status === 403) {
      return `Akses ditolak (${status}) untuk model ${model}. ${model.includes('neon') || model.includes('carbon') ? 'Model Neon/Carbon memerlukan Gemini API key berbayar (Billing aktif). Untuk jalur gratis, gunakan Gemini 4 Hydrogen atau pakai Antigravity Remote.' : detail}`;
    }
    if (status === 429) {
      return `Batas kuota permintaan (${model}) tercapai sementara (HTTP 429). ${model.includes('neon') || model.includes('carbon') ? 'Model Neon/Carbon tidak masuk kuota gratis Gemini API — silakan ganti ke Gemini 4 Hydrogen (Gratis).' : 'Tunggu ~1 menit lalu coba lagi.'}`;
    }
    return `Permintaan Gemini API gagal (HTTP ${status}): ${detail || 'Kesalahan tidak diketahui'}`;
  }

  async function callGemini({ apiKey, model, prompt, useSearch = true, jsonMode = false }) {
    if (!apiKey || !apiKey.trim()) {
      throw new Error('API Key Gemini belum diisi. Masukkan API Key gratis dari aistudio.google.com/apikey terlebih dahulu.');
    }
    const url = `https://generativelanguage.googleapis.com/v1beta/models/${encodeURIComponent(model)}:generateContent?key=${encodeURIComponent(apiKey.trim())}`;
    const body = {
      systemInstruction: {
        parts: [{ text: UKP_TAX_CONTEXT }],
      },
      contents: [
        {
          role: 'user',
          parts: [{ text: prompt }],
        },
      ],
      generationConfig: {
        temperature: jsonMode ? 0.5 : 0.4,
      },
    };

    if (useSearch) {
      // Do NOT force responseMimeType when Google Search tool is enabled
      body.tools = [{ google_search: {} }];
    } else if (jsonMode) {
      body.generationConfig.responseMimeType = 'application/json';
    }

    const resp = await fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    });

    const rawText = await resp.text();
    if (!resp.ok) {
      throw new Error(formatApiError(resp.status, rawText, model));
    }

    const data = JSON.parse(rawText);
    const candidate = data?.candidates?.[0];
    if (!candidate) {
      throw new Error('Model tidak mengembalikan jawaban. Coba ulangi dengan prompt lebih spesifik.');
    }
    const text = (candidate.content?.parts || [])
      .map((p) => p.text || '')
      .join('\n')
      .trim();

    const chunks = candidate.groundingMetadata?.groundingChunks || [];
    const citations = [];
    const seenUrls = new Set();
    for (const c of chunks) {
      const uri = c?.web?.uri;
      const title = c?.web?.title || uri;
      if (uri && !seenUrls.has(uri)) {
        seenUrls.add(uri);
        citations.push({ title, uri });
      }
    }

    return { text, citations, model };
  }

  async function generateQuestions({ apiKey, model, useSearch, chapter, level, count, focusTopic }) {
    const chInstruction = chapter === 'Campuran Semua Bab'
      ? 'campuran merata dari seluruh 7 bab UKP (Bea Meterai; KUP, PPSP & Pengadilan Pajak; PBB-P5L; PPh OP & PPh 21; PPh Badan & Akuntansi Pajak; PPh Potong/Pungut; PPN & SPT PPN)'
      : `khusus bab "${chapter}"`;
    const lvlInstruction = level === 'A & B' ? 'campuran Tingkat A dan Tingkat B' : `Tingkat ${level}`;
    const focusLine = focusTopic ? `Fokuskan khususnya pada topik/jebakan: ${focusTopic}.` : 'Utamakan soal kasus hitungan presisi & jebakan regulasi terbaru 2026.';

    const prompt = `Buat tepat ${count} soal latihan CAT UKP Kemenkeu 2026 (${chInstruction}, ${lvlInstruction}).
${focusLine}

Kembalikan HANYA JSON array (di dalam blok \`\`\`json ... \`\`\`) berisi tepat ${count} objek dengan skema PERSIS berikut:
[
  {
    "chapter": "salah satu dari: Bea Meterai | KUP, PPSP & Pengadilan Pajak | PBB-P5L | PPh OP & PPh 21 | PPh Badan & Akuntansi Pajak | PPh Potong/Pungut | PPN & SPT PPN",
    "level": "A atau B",
    "type": "konsep | kasus | hitungan | jebakan",
    "cluster": "",
    "text": "Teks soal lengkap dan jelas...",
    "options": ["Opsi A", "Opsi B", "Opsi C", "Opsi D"],
    "answer": 0,
    "explanation": "Pembahasan langkah hitung dan dasar hukum 2026."
  }
]
Pastikan:
- Setiap soal punya 4 pilihan unik, hanya 1 jawaban benar, dan index "answer" antara 0 sampai 3.
- Semua hitungan matematis dihitung ulang secara teliti agar 100% akurat.`;

    const res = await callGemini({ apiKey, model, prompt, useSearch, jsonMode: true });
    const parsed = parseJsonLoose(res.text);
    const arr = Array.isArray(parsed) ? parsed : parsed?.questions;
    if (!Array.isArray(arr) || arr.length === 0) {
      throw new Error('Respons AI tidak berisi array soal yang valid.');
    }

    const validChapters = new Set([
      'Bea Meterai',
      'KUP, PPSP & Pengadilan Pajak',
      'PBB-P5L',
      'PPh OP & PPh 21',
      'PPh Badan & Akuntansi Pajak',
      'PPh Potong/Pungut',
      'PPN & SPT PPN',
    ]);

    const normalized = [];
    for (const item of arr) {
      if (!item || !item.text || !Array.isArray(item.options) || item.options.length !== 4) continue;
      const ans = Number(item.answer);
      if (!Number.isInteger(ans) || ans < 0 || ans > 3) continue;
      const ch = validChapters.has(item.chapter) ? item.chapter : (chapter !== 'Campuran Semua Bab' ? chapter : 'KUP, PPSP & Pengadilan Pajak');
      normalized.push({
        chapter: ch,
        level: item.level === 'B' ? 'B' : 'A',
        type: ['konsep', 'kasus', 'hitungan', 'jebakan'].includes(item.type) ? item.type : 'kasus',
        cluster: String(item.cluster || ''),
        text: String(item.text).trim(),
        options: item.options.map((o) => String(o).trim()),
        answer: ans,
        explanation: String(item.explanation || 'Sesuai regulasi perpajakan Indonesia per Oktober 2026.').trim(),
        source: 'ai',
        modelUsed: model,
      });
    }
    if (normalized.length === 0) {
      throw new Error('Tidak ada soal valid yang berhasil diproses dari respons AI.');
    }
    return { questions: normalized, citations: res.citations };
  }

  async function askTutor({ apiKey, model, useSearch, question }) {
    const prompt = `Pertanyaan peserta UKP 2026:\n${question}\n\nJawab secara terstruktur dalam Bahasa Indonesia: (1) Jawaban inti, (2) Dasar hukum & aturan terbaru per Oktober 2026, (3) Contoh hitung singkat atau jebakan ujian yang sering keluar.`;
    return callGemini({ apiKey, model, prompt, useSearch, jsonMode: false });
  }

  const api = {
    MODELS,
    getApiKey,
    setApiKey,
    getPrefs,
    savePrefs,
    generateQuestions,
    askTutor,
  };
  if (typeof module !== 'undefined' && module.exports) {
    module.exports = api;
  } else {
    root.GeminiClient = api;
  }
})(typeof window !== 'undefined' ? window : globalThis);
