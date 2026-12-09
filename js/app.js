// Main Application Controller for UKP 2026 CAT Trainer PWA
(() => {
  const STORAGE_SESSION = 'ukp_2026_session_v2';
  const STORAGE_HISTORY = 'ukp_2026_history_v1';
  const STORAGE_AI_BANK = 'ukp_2026_ai_questions_v1';
  const STORAGE_BOOKMARKS = 'ukp_2026_bookmarks_v1';

  const CHAPTERS = [
    'Bea Meterai',
    'KUP, PPSP & Pengadilan Pajak',
    'PBB-P5L',
    'PPh OP & PPh 21',
    'PPh Badan & Akuntansi Pajak',
    'PPh Potong/Pungut',
    'PPN & SPT PPN',
  ];

  const CLUSTERS = [
    'Klaster 1: Bea Meterai',
    'Klaster 2: Angka Kunci KUP',
    'Klaster 3: PBB-P5L',
    'Klaster 4: PPh OP (PH & Final 0,5%)',
    'Klaster 5: PPN KMS & PPh 22',
  ];

  let baseQuestions = [];
  let aiQuestions = [];
  let allQuestions = [];
  let materials = [];
  let historyMap = {};
  let bookmarks = [];

  let activeTab = 'home'; // 'home' | 'drill' | 'ai' | 'materi'
  let activeMaterialId = null;

  // Quiz state
  let quizState = {
    mode: 'cat',
    title: 'Simulasi CAT Penuh (100 Soal)',
    instantFeedback: false,
    questionIds: [],
    currentIndex: 0,
    answers: {},
    flags: {},
    totalSeconds: 180 * 60,
    remainingSeconds: 180 * 60,
    paused: false,
    finished: false,
  };
  let timerInterval = null;
  let confirmCallback = null;

  // Drill state
  let drillState = {
    current: null,
    selected: null,
    total: 0,
    correct: 0,
    streak: 0,
  };

  // Calculator buffer
  let calcBuffer = '';

  function $(id) {
    return document.getElementById(id);
  }

  function esc(str) {
    return window.MarkdownRender.escHtml(str);
  }

  function loadJsonStorage(key, fallback) {
    try {
      const raw = localStorage.getItem(key);
      return raw ? JSON.parse(raw) : fallback;
    } catch (e) {
      return fallback;
    }
  }

  function saveJsonStorage(key, val) {
    try {
      localStorage.setItem(key, JSON.stringify(val));
    } catch (e) {}
  }

  function rebuildPool() {
    allQuestions = [...baseQuestions, ...aiQuestions];
  }

  function getQuestionById(id) {
    return allQuestions.find((q) => q.id === id);
  }

  function shuffleArray(arr) {
    const copy = [...arr];
    for (let i = copy.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [copy[i], copy[j]] = [copy[j], copy[i]];
    }
    return copy;
  }

  // =========================================================================
  // INITIALIZATION
  // =========================================================================
  async function init() {
    registerServiceWorker();
    historyMap = loadJsonStorage(STORAGE_HISTORY, {});
    aiQuestions = loadJsonStorage(STORAGE_AI_BANK, []);
    bookmarks = loadJsonStorage(STORAGE_BOOKMARKS, []);

    try {
      const [qResp, mResp] = await Promise.all([
        fetch('./data/questions.json'),
        fetch('./data/materials.json'),
      ]);
      if (!qResp.ok) throw new Error('Gagal memuat bank soal');
      baseQuestions = await qResp.json();
      if (mResp.ok) {
        materials = await mResp.json();
      }
    } catch (err) {
      $('load-error-banner').classList.remove('hidden');
      $('load-error-text').textContent = 'Sebagian data gagal dimuat (' + err.message + '). Pastikan diakses lewat web server / GitHub Pages.';
    }

    rebuildPool();
    initHomeUI();
    initDrillUI();
    initAiUI();
    initMateriUI();
    switchTab('home');
  }

  function registerServiceWorker() {
    if ('serviceWorker' in navigator) {
      navigator.serviceWorker.register('./sw.js').catch(() => {});
    }
  }

  // =========================================================================
  // NAVIGATION & VIEW SWITCHING
  // =========================================================================
  function showOnlyView(viewId, showNav) {
    const views = ['view-home', 'view-drill', 'view-ai', 'view-materi', 'view-quiz', 'view-result'];
    for (const v of views) {
      const el = $(v);
      if (el) el.classList.toggle('hidden', v !== viewId);
    }
    const topNav = $('top-nav');
    const bottomNav = $('bottom-nav');
    if (topNav) topNav.classList.toggle('hidden', !showNav);
    if (bottomNav) bottomNav.classList.toggle('hidden', !showNav);
    window.scrollTo({ top: 0, behavior: 'instant' });
  }

  function switchTab(tab) {
    activeTab = tab;
    const map = {
      home: 'view-home',
      drill: 'view-drill',
      ai: 'view-ai',
      materi: 'view-materi',
    };
    showOnlyView(map[tab] || 'view-home', true);

    document.querySelectorAll('[data-nav-tab]').forEach((btn) => {
      const isActive = btn.getAttribute('data-nav-tab') === tab;
      btn.classList.toggle('nav-tab-active', isActive);
      btn.classList.toggle('text-[#1e3a8a]', isActive);
      btn.classList.toggle('bg-indigo-50', isActive && btn.dataset.navKind === 'top');
      btn.classList.toggle('font-bold', isActive);
      btn.classList.toggle('text-slate-500', !isActive);
    });

    if (tab === 'home') refreshHomeStats();
    if (tab === 'ai') renderAiBankList();
  }

  // =========================================================================
  // HOME DASHBOARD
  // =========================================================================
  function initHomeUI() {
    // Populate CAT package selector (10 packets of 100 + Random 100)
    const packSel = $('cat-packet-select');
    if (packSel) {
      const opts = ['<option value="random">100 Soal Acak (Campuran 1.000+ Soal)</option>'];
      const totalPacks = Math.max(1, Math.floor(baseQuestions.length / 100));
      for (let i = 0; i < totalPacks; i++) {
        const startId = i * 100 + 1;
        const endId = (i + 1) * 100;
        const label = i === 0 ? `Paket ${i + 1} (Soal ${startId}–${endId} · Kurasi Awal)` : `Paket ${i + 1} (Soal ${startId}–${endId})`;
        opts.push(`<option value="${i}">${label}</option>`);
      }
      packSel.innerHTML = opts.join('');
    }

    // Populate custom filter chapters
    const chSel = $('custom-chapter-select');
    if (chSel) {
      chSel.innerHTML = '<option value="ALL">Semua 7 Bab</option>' +
        CHAPTERS.map((c) => `<option value="${esc(c)}">${esc(c)}</option>`).join('');
    }

    refreshHomeStats();
  }

  function refreshHomeStats() {
    const totalBase = baseQuestions.length;
    const totalAi = aiQuestions.length;
    const attemptedIds = Object.keys(historyMap);
    let totalAttempts = 0;
    let totalCorrect = 0;
    let wrongCount = 0;
    for (const id of attemptedIds) {
      const h = historyMap[id];
      totalAttempts += h.attempts || 0;
      totalCorrect += h.correct || 0;
      if (h.lastWrong) wrongCount++;
    }
    const accuracy = totalAttempts ? Math.round((totalCorrect / totalAttempts) * 100) : 0;

    $('stat-total-questions').textContent = (totalBase + totalAi).toLocaleString('id-ID');
    $('stat-ai-questions').textContent = totalAi.toLocaleString('id-ID');
    $('stat-attempted').textContent = `${attemptedIds.length}/${totalBase + totalAi}`;
    $('stat-accuracy').textContent = totalAttempts ? `${accuracy}%` : '—';
    $('stat-wrong-pool').textContent = wrongCount.toLocaleString('id-ID');

    const weakCount = allQuestions.filter((q) => q.cluster && q.cluster !== '').length;
    $('weakness-count').textContent = weakCount;

    // Chapter buttons
    const chContainer = $('chapter-buttons');
    if (chContainer) {
      chContainer.innerHTML = CHAPTERS.map((ch, idx) => {
        const chQs = allQuestions.filter((q) => q.chapter === ch);
        const wrongInCh = chQs.filter((q) => historyMap[q.id]?.lastWrong).length;
        return `
          <button onclick="App.startChapterQuiz('${ch.replace(/'/g, "\\'")}')" class="text-left p-3.5 rounded-xl border border-slate-200 bg-white hover:border-[#1e3a8a] hover:bg-indigo-50/40 transition flex items-center justify-between gap-2">
            <div>
              <div class="text-[11px] font-bold text-indigo-700">Bab ${idx + 1}</div>
              <div class="text-xs sm:text-sm font-semibold text-slate-800">${esc(ch)}</div>
              ${wrongInCh > 0 ? `<div class="text-[11px] text-rose-600 mt-0.5">${wrongInCh} pernah salah</div>` : ''}
            </div>
            <span class="px-2.5 py-1 rounded-lg bg-slate-100 text-slate-700 text-xs font-bold shrink-0">${chQs.length} soal</span>
          </button>
        `;
      }).join('');
    }

    checkSavedSession();
  }

  function checkSavedSession() {
    const saved = loadJsonStorage(STORAGE_SESSION, null);
    const banner = $('resume-banner');
    if (!banner) return;
    if (saved && Array.isArray(saved.questionIds) && saved.questionIds.length > 0 && !saved.finished) {
      const answeredCount = Object.keys(saved.answers || {}).length;
      $('resume-info').textContent = `${saved.title} · Terjawab ${answeredCount}/${saved.questionIds.length} soal`;
      banner.classList.remove('hidden');
    } else {
      banner.classList.add('hidden');
    }
  }

  function saveQuizSession() {
    saveJsonStorage(STORAGE_SESSION, quizState);
  }

  function resumeSavedSession() {
    const saved = loadJsonStorage(STORAGE_SESSION, null);
    if (!saved || !saved.questionIds?.length) return;
    quizState = saved;
    launchQuizUI();
  }

  function startCatMode() {
    const packVal = $('cat-packet-select').value;
    const shuffle = $('toggle-shuffle').checked;
    let pool = [];
    let title = '';

    if (packVal === 'random') {
      const picked = shuffleArray(allQuestions).slice(0, Math.min(100, allQuestions.length));
      pool = picked;
      title = 'Simulasi CAT Acak (100 Soal)';
    } else {
      const idx = Number(packVal);
      const start = idx * 100;
      pool = baseQuestions.slice(start, start + 100);
      title = `Simulasi CAT Paket ${idx + 1} (${pool.length} Soal)`;
    }

    let ids = pool.map((q) => q.id);
    if (shuffle) ids = shuffleArray(ids);
    beginQuiz({
      mode: 'cat',
      title,
      instantFeedback: false,
      questionIds: ids,
      minutes: 180,
    });
  }

  function startCustomPractice() {
    const ch = $('custom-chapter-select').value;
    const lvl = $('custom-level-select').value;
    const qtype = $('custom-type-select').value;
    const focus = $('custom-focus-select').value;
    const count = Number($('custom-count-select').value) || 20;
    const shuffle = $('toggle-shuffle').checked;

    let pool = allQuestions.filter((q) => {
      if (ch !== 'ALL' && q.chapter !== ch) return false;
      if (lvl !== 'ALL' && q.level !== lvl) return false;
      if (qtype !== 'ALL' && q.type !== qtype) return false;
      if (focus === 'unseen' && historyMap[q.id]?.attempts) return false;
      if (focus === 'wrong' && !historyMap[q.id]?.lastWrong) return false;
      if (focus === 'ai' && q.source !== 'ai') return false;
      return true;
    });

    if (pool.length === 0) {
      alert('Tidak ada soal yang cocok dengan kombinasi filter tersebut. Coba ubah filter fokus atau bab.');
      return;
    }

    if (shuffle || focus === 'unseen') {
      pool = shuffleArray(pool);
    }
    const chosen = pool.slice(0, Math.min(count, pool.length));
    beginQuiz({
      mode: 'practice',
      title: `Latihan Kustom (${chosen.length} Soal${ch !== 'ALL' ? ' · ' + ch : ''})`,
      instantFeedback: true,
      questionIds: chosen.map((q) => q.id),
      minutes: Math.max(20, Math.round(chosen.length * 1.8)),
    });
  }

  function startWeaknessMode() {
    const shuffle = $('toggle-shuffle').checked;
    let ids = allQuestions.filter((q) => q.cluster && q.cluster !== '').map((q) => q.id);
    if (shuffle || ids.length > 40) ids = shuffleArray(ids).slice(0, Math.min(40, ids.length));
    beginQuiz({
      mode: 'weakness',
      title: `Fokus 5 Klaster Kelemahan (${ids.length} Soal)`,
      instantFeedback: true,
      questionIds: ids,
      minutes: Math.max(30, Math.round(ids.length * 1.8)),
    });
  }

  function startChapterQuiz(chapter) {
    const shuffle = $('toggle-shuffle').checked;
    let pool = allQuestions.filter((q) => q.chapter === chapter);
    if (shuffle) pool = shuffleArray(pool);
    const chosen = pool.slice(0, Math.min(30, pool.length));
    beginQuiz({
      mode: 'chapter',
      title: `${chapter} (${chosen.length} Soal)`,
      instantFeedback: true,
      questionIds: chosen.map((q) => q.id),
      minutes: Math.max(25, chosen.length * 2),
    });
  }

  function startWrongReviewQuiz() {
    const wrongIds = Object.keys(historyMap)
      .filter((id) => historyMap[id]?.lastWrong)
      .map(Number)
      .filter((id) => Boolean(getQuestionById(id)));
    if (!wrongIds.length) {
      alert('Belum ada catatan soal salah di riwayat latihan Anda.');
      return;
    }
    const chosen = shuffleArray(wrongIds).slice(0, 50);
    beginQuiz({
      mode: 'retry',
      title: `Ulangi Soal Pernah Salah (${chosen.length} Soal)`,
      instantFeedback: true,
      questionIds: chosen,
      minutes: Math.max(20, chosen.length * 2),
    });
  }

  function beginQuiz({ mode, title, instantFeedback, questionIds, minutes }) {
    quizState = {
      mode,
      title,
      instantFeedback,
      questionIds,
      currentIndex: 0,
      answers: {},
      flags: {},
      totalSeconds: minutes * 60,
      remainingSeconds: minutes * 60,
      paused: false,
      finished: false,
    };
    saveQuizSession();
    launchQuizUI();
  }

  // =========================================================================
  // QUIZ RUNNER
  // =========================================================================
  function launchQuizUI() {
    showOnlyView('view-quiz', false);
    $('quiz-mode-title').textContent = quizState.title;
    $('pause-overlay').classList.toggle('hidden', !quizState.paused);
    renderNavGrids();
    renderQuestion();
    startTimer();
  }

  function startTimer() {
    stopTimer();
    updateTimerDisplay();
    timerInterval = setInterval(() => {
      if (quizState.paused || quizState.finished) return;
      quizState.remainingSeconds--;
      if (quizState.remainingSeconds <= 0) {
        quizState.remainingSeconds = 0;
        updateTimerDisplay();
        finishQuiz();
        return;
      }
      if (quizState.remainingSeconds % 5 === 0) saveQuizSession();
      updateTimerDisplay();
    }, 1000);
  }

  function stopTimer() {
    if (timerInterval) {
      clearInterval(timerInterval);
      timerInterval = null;
    }
  }

  function updateTimerDisplay() {
    const sec = quizState.remainingSeconds;
    const h = Math.floor(sec / 3600);
    const m = Math.floor((sec % 3600) / 60);
    const s = sec % 60;
    const str = h > 0
      ? `${String(h).padStart(2, '0')}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
      : `${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`;
    const el = $('quiz-timer');
    el.textContent = str;
    el.classList.toggle('text-rose-600', sec <= 300);
    el.classList.toggle('text-[#1e3a8a]', sec > 300);
  }

  function togglePause() {
    quizState.paused = !quizState.paused;
    $('pause-overlay').classList.toggle('hidden', !quizState.paused);
    $('btn-pause').textContent = quizState.paused ? '▶ Lanjut' : '⏸ Jeda';
    saveQuizSession();
  }

  function renderQuestion() {
    const total = quizState.questionIds.length;
    const qId = quizState.questionIds[quizState.currentIndex];
    const q = getQuestionById(qId);
    if (!q) return;

    $('q-number-badge').textContent = `Soal ${quizState.currentIndex + 1} / ${total}`;
    $('q-chapter-badge').textContent = `${q.chapter} · Tingkat ${q.level}`;

    const clusterBadge = $('q-cluster-badge');
    if (q.cluster) {
      clusterBadge.textContent = q.cluster;
      clusterBadge.classList.remove('hidden');
    } else {
      clusterBadge.classList.add('hidden');
    }

    const aiBadge = $('q-ai-badge');
    if (aiBadge) {
      aiBadge.classList.toggle('hidden', q.source !== 'ai');
    }

    $('q-text').textContent = q.text;

    const userAns = quizState.answers[qId];
    const hasAnswered = userAns !== undefined;
    const showFeedback = quizState.instantFeedback && hasAnswered;
    const letters = ['A', 'B', 'C', 'D'];

    $('q-options').innerHTML = q.options.map((opt, idx) => {
      const isSelected = userAns === idx;
      const isCorrect = idx === q.answer;
      let cardCls = 'border-slate-200 bg-white hover:border-indigo-400 hover:bg-indigo-50/30 text-slate-800';
      let badgeCls = 'bg-slate-100 text-slate-700 border-slate-300';

      if (showFeedback) {
        if (isCorrect) {
          cardCls = 'border-emerald-500 bg-emerald-50 text-emerald-950 ring-1 ring-emerald-500';
          badgeCls = 'bg-emerald-600 text-white border-emerald-600';
        } else if (isSelected && !isCorrect) {
          cardCls = 'border-rose-500 bg-rose-50 text-rose-950 ring-1 ring-rose-500';
          badgeCls = 'bg-rose-600 text-white border-rose-600';
        }
      } else if (isSelected) {
        cardCls = 'border-[#1e3a8a] bg-indigo-50/70 text-slate-900 ring-1 ring-[#1e3a8a]';
        badgeCls = 'bg-[#1e3a8a] text-white border-[#1e3a8a]';
      }

      return `
        <button onclick="App.selectOption(${idx})" class="w-full text-left p-3.5 sm:p-4 rounded-xl border ${cardCls} transition flex items-start gap-3">
          <span class="w-7 h-7 rounded-lg border ${badgeCls} font-bold text-xs flex items-center justify-center shrink-0 mt-0.5">${letters[idx]}</span>
          <span class="text-sm leading-relaxed">${esc(opt)}</span>
        </button>
      `;
    }).join('');

    const fbBox = $('q-instant-feedback');
    if (showFeedback) {
      const correct = userAns === q.answer;
      fbBox.classList.remove('hidden', 'bg-emerald-50', 'border-emerald-200', 'bg-rose-50', 'border-rose-200');
      fbBox.classList.add(correct ? 'bg-emerald-50' : 'bg-rose-50', correct ? 'border-emerald-200' : 'border-rose-200');
      $('fb-status').textContent = correct ? '✓ Jawaban Benar' : `✕ Belum Tepat (Kunci: ${letters[q.answer]})`;
      $('fb-status').className = `font-bold text-xs mb-1 ${correct ? 'text-emerald-800' : 'text-rose-800'}`;
      $('fb-explanation').textContent = q.explanation;
    } else {
      fbBox.classList.add('hidden');
    }

    const isFlagged = !!quizState.flags[qId];
    const flagBtn = $('btn-flag');
    flagBtn.classList.toggle('bg-amber-200', isFlagged);
    flagBtn.classList.toggle('border-amber-500', isFlagged);
    $('flag-label').textContent = isFlagged ? 'Ditandai Ragu-Ragu' : 'Tandai Ragu-Ragu';

    $('btn-prev').disabled = quizState.currentIndex === 0;
    $('btn-next').textContent = quizState.currentIndex === total - 1 ? 'Selesai & Nilai ✓' : 'Berikutnya →';

    const answeredCount = Object.keys(quizState.answers).length;
    $('nav-summary').textContent = `${answeredCount}/${total}`;
    $('mobile-progress-label').textContent = `${answeredCount}/${total} Terjawab`;
    updateNavHighlights();
  }

  function selectOption(optIdx) {
    if (quizState.paused) return;
    const qId = quizState.questionIds[quizState.currentIndex];
    quizState.answers[qId] = optIdx;
    saveQuizSession();
    renderQuestion();
  }

  function toggleFlag() {
    if (quizState.paused) return;
    const qId = quizState.questionIds[quizState.currentIndex];
    if (quizState.flags[qId]) delete quizState.flags[qId];
    else quizState.flags[qId] = true;
    saveQuizSession();
    renderQuestion();
  }

  function prevQuestion() {
    if (quizState.currentIndex > 0) {
      quizState.currentIndex--;
      saveQuizSession();
      renderQuestion();
    }
  }

  function nextQuestion() {
    if (quizState.currentIndex < quizState.questionIds.length - 1) {
      quizState.currentIndex++;
      saveQuizSession();
      renderQuestion();
    } else {
      openConfirmFinish();
    }
  }

  function jumpToQuestion(idx) {
    quizState.currentIndex = idx;
    saveQuizSession();
    renderQuestion();
    toggleMobileNav(false);
  }

  function renderNavGrids() {
    const buildGrid = () => quizState.questionIds.map((qId, idx) => `
      <button data-nav-idx="${idx}" onclick="App.jumpToQuestion(${idx})" class="h-9 rounded-lg text-xs font-bold border transition flex items-center justify-center">
        ${idx + 1}
      </button>
    `).join('');
    $('nav-grid-desktop').innerHTML = buildGrid();
    $('nav-grid-mobile').innerHTML = buildGrid();
    updateNavHighlights();
  }

  function updateNavHighlights() {
    document.querySelectorAll('[data-nav-idx]').forEach((btn) => {
      const idx = Number(btn.getAttribute('data-nav-idx'));
      const qId = quizState.questionIds[idx];
      const q = getQuestionById(qId);
      const ans = quizState.answers[qId];
      const flagged = !!quizState.flags[qId];
      const isCurrent = idx === quizState.currentIndex;

      let cls = 'bg-slate-50 border-slate-200 text-slate-600 hover:bg-slate-100';
      if (flagged) {
        cls = 'bg-amber-400 border-amber-500 text-slate-900';
      } else if (ans !== undefined) {
        if (quizState.instantFeedback && q) {
          cls = ans === q.answer ? 'bg-emerald-600 border-emerald-700 text-white' : 'bg-rose-600 border-rose-700 text-white';
        } else {
          cls = 'bg-[#1e3a8a] border-[#1e3a8a] text-white';
        }
      }
      if (isCurrent) cls += ' ring-2 ring-offset-1 ring-indigo-500';
      btn.className = `h-9 rounded-lg text-xs font-bold border transition flex items-center justify-center ${cls}`;
    });
  }

  function toggleMobileNav(show) {
    $('mobile-nav-drawer').classList.toggle('hidden', !show);
  }

  // =========================================================================
  // FINISH & DIAGNOSIS
  // =========================================================================
  function finishQuiz() {
    stopTimer();
    quizState.finished = true;
    saveQuizSession();

    const total = quizState.questionIds.length;
    let correct = 0;
    let wrong = 0;
    let blank = 0;

    const chStats = {};
    CHAPTERS.forEach((c) => { chStats[c] = { total: 0, correct: 0 }; });
    const clStats = {};
    CLUSTERS.forEach((c) => { clStats[c] = { total: 0, correct: 0 }; });

    for (const qId of quizState.questionIds) {
      const q = getQuestionById(qId);
      if (!q) continue;
      const ans = quizState.answers[qId];
      if (!chStats[q.chapter]) chStats[q.chapter] = { total: 0, correct: 0 };
      chStats[q.chapter].total++;
      if (q.cluster) {
        if (!clStats[q.cluster]) clStats[q.cluster] = { total: 0, correct: 0 };
        clStats[q.cluster].total++;
      }

      if (ans === undefined) {
        blank++;
      } else {
        // Persist history
        const prev = historyMap[qId] || { attempts: 0, correct: 0, lastWrong: false };
        prev.attempts++;
        if (ans === q.answer) {
          correct++;
          prev.correct++;
          prev.lastWrong = false;
          chStats[q.chapter].correct++;
          if (q.cluster) clStats[q.cluster].correct++;
        } else {
          wrong++;
          prev.lastWrong = true;
        }
        historyMap[qId] = prev;
      }
    }
    saveJsonStorage(STORAGE_HISTORY, historyMap);

    const score = total > 0 ? Math.round((correct / total) * 100) : 0;
    const usedSec = quizState.totalSeconds - quizState.remainingSeconds;
    const usedMin = Math.floor(usedSec / 60);
    const usedRemSec = usedSec % 60;

    showOnlyView('view-result', false);

    const badge = $('res-status-badge');
    if (score >= 70) {
      badge.textContent = 'LULUS AMAN (>= 70)';
      badge.className = 'inline-block px-3 py-1 rounded-full text-xs font-bold mb-2 bg-emerald-100 text-emerald-800';
    } else if (score >= 60) {
      badge.textContent = 'LULUS PASSING GRADE (>= 60)';
      badge.className = 'inline-block px-3 py-1 rounded-full text-xs font-bold mb-2 bg-amber-100 text-amber-800';
    } else {
      badge.textContent = 'BELUM MENCAPAI PASSING GRADE (< 60)';
      badge.className = 'inline-block px-3 py-1 rounded-full text-xs font-bold mb-2 bg-rose-100 text-rose-800';
    }

    $('res-subtitle').textContent = `${quizState.title} · ${total} Soal`;
    $('res-score').textContent = score;
    $('res-correct').textContent = correct;
    $('res-wrong').textContent = wrong;
    $('res-blank').textContent = blank;
    $('res-time').textContent = `${String(usedMin).padStart(2, '0')}:${String(usedRemSec).padStart(2, '0')}`;

    $('res-chapter-breakdown').innerHTML = Object.entries(chStats)
      .filter(([, s]) => s.total > 0)
      .map(([ch, s]) => {
        const pct = Math.round((s.correct / s.total) * 100);
        const barColor = pct >= 70 ? 'bg-emerald-500' : pct >= 60 ? 'bg-amber-500' : 'bg-rose-500';
        return `
          <div>
            <div class="flex justify-between text-xs font-semibold text-slate-700 mb-1">
              <span>${esc(ch)}</span>
              <span>${s.correct}/${s.total} (${pct}%)</span>
            </div>
            <div class="w-full h-2.5 bg-slate-100 rounded-full overflow-hidden">
              <div class="h-full ${barColor} rounded-full" style="width:${pct}%"></div>
            </div>
          </div>
        `;
      }).join('');

    const clusterHtml = Object.entries(clStats)
      .filter(([, s]) => s.total > 0)
      .map(([cl, s]) => {
        const pct = Math.round((s.correct / s.total) * 100);
        const badgeCls = pct >= 70 ? 'bg-emerald-100 text-emerald-800' : pct >= 60 ? 'bg-amber-100 text-amber-800' : 'bg-rose-100 text-rose-800';
        return `
          <div class="flex items-center justify-between p-3 rounded-xl bg-slate-50 border border-slate-200">
            <span class="text-xs font-semibold text-slate-800">${esc(cl)}</span>
            <span class="px-2.5 py-1 rounded-lg text-xs font-bold ${badgeCls}">${s.correct}/${s.total} (${pct}%)</span>
          </div>
        `;
      }).join('');
    $('res-cluster-breakdown').innerHTML = clusterHtml || '<p class="text-xs text-slate-500">Tidak ada soal dari 5 klaster kelemahan pada sesi ini.</p>';

    const wrongCount = wrong + blank;
    $('btn-retry-wrong').disabled = wrongCount === 0;
    $('btn-retry-wrong').classList.toggle('opacity-40', wrongCount === 0);

    filterReview('all');
  }

  function retryWrongQuestions() {
    const wrongIds = quizState.questionIds.filter((qId) => {
      const q = getQuestionById(qId);
      return q && quizState.answers[qId] !== q.answer;
    });
    if (!wrongIds.length) return;
    beginQuiz({
      mode: 'retry',
      title: `Ulangi Soal Salah & Kosong (${wrongIds.length} Soal)`,
      instantFeedback: true,
      questionIds: wrongIds,
      minutes: Math.max(15, wrongIds.length * 2),
    });
  }

  function filterReview(type) {
    document.querySelectorAll('[data-rev-btn]').forEach((b) => {
      const active = b.getAttribute('data-rev-btn') === type;
      b.className = active
        ? 'px-3 py-1.5 rounded-lg text-xs font-semibold bg-[#1e3a8a] text-white'
        : 'px-3 py-1.5 rounded-lg text-xs font-semibold bg-slate-100 text-slate-700 hover:bg-slate-200';
    });

    const letters = ['A', 'B', 'C', 'D'];
    const items = quizState.questionIds
      .map((qId, idx) => ({ q: getQuestionById(qId), idx, userAns: quizState.answers[qId], flagged: !!quizState.flags[qId] }))
      .filter(({ q, userAns, flagged }) => {
        if (!q) return false;
        if (type === 'wrong') return userAns !== q.answer;
        if (type === 'flagged') return flagged;
        return true;
      });

    if (!items.length) {
      $('res-review-list').innerHTML = '<div class="bg-white rounded-2xl border border-slate-200 p-8 text-center text-sm text-slate-500">Tidak ada soal pada kategori filter ini.</div>';
      return;
    }

    $('res-review-list').innerHTML = items.map(({ q, idx, userAns, flagged }) => {
      const isCorrect = userAns === q.answer;
      const isBlank = userAns === undefined;
      const statusHtml = isCorrect
        ? '<span class="px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-100 text-emerald-800">Benar</span>'
        : isBlank
          ? '<span class="px-2.5 py-0.5 rounded-full text-xs font-bold bg-slate-200 text-slate-700">Kosong</span>'
          : '<span class="px-2.5 py-0.5 rounded-full text-xs font-bold bg-rose-100 text-rose-800">Salah</span>';

      return `
        <div class="bg-white rounded-2xl border border-slate-200 shadow-2xs p-5">
          <div class="flex flex-wrap items-center justify-between gap-2 mb-3">
            <div class="flex flex-wrap items-center gap-2">
              <span class="px-2.5 py-0.5 rounded-md bg-slate-100 text-slate-800 text-xs font-bold">No. ${idx + 1}</span>
              <span class="px-2.5 py-0.5 rounded-md bg-indigo-50 text-indigo-800 text-xs font-semibold">${esc(q.chapter)}</span>
              ${flagged ? '<span class="px-2 py-0.5 rounded-md bg-amber-100 text-amber-800 text-xs font-semibold">Ragu-Ragu</span>' : ''}
            </div>
            ${statusHtml}
          </div>
          <p class="text-sm font-medium text-slate-900 mb-3 leading-relaxed">${esc(q.text)}</p>
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-2 mb-3 text-xs">
            <div class="p-2.5 rounded-xl border ${isCorrect ? 'bg-emerald-50 border-emerald-200 text-emerald-900' : 'bg-rose-50 border-rose-200 text-rose-900'}">
              <span class="font-bold">Jawaban Kamu:</span> ${isBlank ? '<em>Tidak dijawab</em>' : `${letters[userAns]}. ${esc(q.options[userAns])}`}
            </div>
            <div class="p-2.5 rounded-xl border bg-emerald-50 border-emerald-200 text-emerald-900">
              <span class="font-bold">Kunci Jawaban:</span> ${letters[q.answer]}. ${esc(q.options[q.answer])}
            </div>
          </div>
          <div class="p-3 rounded-xl bg-slate-50 border border-slate-200 text-xs text-slate-700 leading-relaxed">
            <strong class="text-slate-900">Pembahasan:</strong> ${esc(q.explanation)}
          </div>
        </div>
      `;
    }).join('');
  }

  function exitQuizToHome() {
    stopTimer();
    switchTab('home');
  }

  // =========================================================================
  // DRILL HITUNGAN UNLIMITED (CLIENT-SIDE)
  // =========================================================================
  function initDrillUI() {
    const sel = $('drill-chapter-select');
    if (sel) {
      sel.innerHTML = '<option value="ALL">Semua Topik Hitungan (Acak)</option>' +
        window.DrillEngine.getChapters().map((c) => `<option value="${esc(c)}">${esc(c)}</option>`).join('');
    }
    nextDrillQuestion();
  }

  function nextDrillQuestion() {
    const ch = $('drill-chapter-select').value;
    drillState.current = window.DrillEngine.generate(ch);
    drillState.selected = null;
    renderDrillQuestion();
  }

  function renderDrillQuestion() {
    const q = drillState.current;
    if (!q) return;
    $('drill-stat-score').textContent = `${drillState.correct}/${drillState.total}`;
    $('drill-stat-streak').textContent = drillState.streak;
    $('drill-chapter-badge').textContent = `${q.chapter} · Tingkat ${q.level}`;
    $('drill-text').textContent = q.text;

    const letters = ['A', 'B', 'C', 'D'];
    const answered = drillState.selected !== null;
    $('drill-options').innerHTML = q.options.map((opt, idx) => {
      let cls = 'border-slate-200 bg-white hover:border-indigo-400 hover:bg-indigo-50/30 text-slate-800';
      let badgeCls = 'bg-slate-100 text-slate-700 border-slate-300';
      if (answered) {
        if (idx === q.answer) {
          cls = 'border-emerald-500 bg-emerald-50 text-emerald-950 ring-1 ring-emerald-500';
          badgeCls = 'bg-emerald-600 text-white border-emerald-600';
        } else if (idx === drillState.selected) {
          cls = 'border-rose-500 bg-rose-50 text-rose-950 ring-1 ring-rose-500';
          badgeCls = 'bg-rose-600 text-white border-rose-600';
        }
      }
      return `
        <button ${answered ? 'disabled' : ''} onclick="App.answerDrill(${idx})" class="w-full text-left p-3.5 rounded-xl border ${cls} transition flex items-start gap-3">
          <span class="w-7 h-7 rounded-lg border ${badgeCls} font-bold text-xs flex items-center justify-center shrink-0">${letters[idx]}</span>
          <span class="text-sm font-medium leading-relaxed">${esc(opt)}</span>
        </button>
      `;
    }).join('');

    const fb = $('drill-feedback');
    if (answered) {
      const ok = drillState.selected === q.answer;
      fb.classList.remove('hidden', 'bg-emerald-50', 'border-emerald-200', 'bg-rose-50', 'border-rose-200');
      fb.classList.add(ok ? 'bg-emerald-50' : 'bg-rose-50', ok ? 'border-emerald-200' : 'border-rose-200');
      $('drill-fb-title').textContent = ok ? '✓ Tepat! Lanjutkan ke soal angka baru' : `✕ Kurang Tepat (Jawaban benar: ${letters[q.answer]})`;
      $('drill-fb-title').className = `font-bold text-xs mb-1 ${ok ? 'text-emerald-800' : 'text-rose-800'}`;
      $('drill-fb-exp').textContent = q.explanation;
    } else {
      fb.classList.add('hidden');
    }
  }

  function answerDrill(idx) {
    if (drillState.selected !== null) return;
    drillState.selected = idx;
    drillState.total++;
    if (idx === drillState.current.answer) {
      drillState.correct++;
      drillState.streak++;
    } else {
      drillState.streak = 0;
    }
    renderDrillQuestion();
  }

  // =========================================================================
  // GEMINI AI GENERATOR & TUTOR
  // =========================================================================
  function initAiUI() {
    const key = window.GeminiClient.getApiKey();
    const prefs = window.GeminiClient.getPrefs();
    $('ai-api-key-input').value = key;
    updateApiKeyStatusBadge(key);

    const modelSel = $('ai-model-select');
    modelSel.innerHTML = window.GeminiClient.MODELS.map((m) =>
      `<option value="${m.id}">${esc(m.label)}</option>`
    ).join('');
    modelSel.value = prefs.model || 'gemini-4-hydrogen';
    $('ai-search-toggle').checked = prefs.useSearch !== false;

    const genCh = $('ai-gen-chapter');
    genCh.innerHTML = '<option value="Campuran Semua Bab">Campuran Semua Bab</option>' +
      CHAPTERS.map((c) => `<option value="${esc(c)}">${esc(c)}</option>`).join('');

    const savePrefsHandler = () => {
      window.GeminiClient.savePrefs({
        model: modelSel.value,
        useSearch: $('ai-search-toggle').checked,
      });
    };
    modelSel.addEventListener('change', savePrefsHandler);
    $('ai-search-toggle').addEventListener('change', savePrefsHandler);
    switchAiSubTab('generate');
  }

  function updateApiKeyStatusBadge(key) {
    const badge = $('ai-key-status');
    if (key && key.trim()) {
      badge.textContent = 'Tersimpan di Browser';
      badge.className = 'px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-100 text-emerald-800';
    } else {
      badge.textContent = 'Belum Diisi';
      badge.className = 'px-2.5 py-0.5 rounded-full text-xs font-bold bg-amber-100 text-amber-800';
    }
  }

  function saveApiKey() {
    const val = $('ai-api-key-input').value.trim();
    window.GeminiClient.setApiKey(val);
    updateApiKeyStatusBadge(val);
    const msg = $('ai-key-feedback');
    msg.textContent = val ? 'API Key tersimpan aman hanya di localStorage browser Anda.' : 'API Key dihapus dari browser.';
    msg.classList.remove('hidden');
    setTimeout(() => msg.classList.add('hidden'), 4000);
  }

  function switchAiSubTab(sub) {
    $('ai-panel-generate').classList.toggle('hidden', sub !== 'generate');
    $('ai-panel-tutor').classList.toggle('hidden', sub !== 'tutor');
    $('ai-subbtn-generate').className = sub === 'generate'
      ? 'flex-1 py-2.5 px-4 rounded-xl text-xs sm:text-sm font-bold bg-[#1e3a8a] text-white transition'
      : 'flex-1 py-2.5 px-4 rounded-xl text-xs sm:text-sm font-semibold bg-slate-100 text-slate-700 hover:bg-slate-200 transition';
    $('ai-subbtn-tutor').className = sub === 'tutor'
      ? 'flex-1 py-2.5 px-4 rounded-xl text-xs sm:text-sm font-bold bg-[#1e3a8a] text-white transition'
      : 'flex-1 py-2.5 px-4 rounded-xl text-xs sm:text-sm font-semibold bg-slate-100 text-slate-700 hover:bg-slate-200 transition';
  }

  async function runAiGenerate() {
    const apiKey = window.GeminiClient.getApiKey() || $('ai-api-key-input').value.trim();
    const model = $('ai-model-select').value;
    const useSearch = $('ai-search-toggle').checked;
    const chapter = $('ai-gen-chapter').value;
    const level = $('ai-gen-level').value;
    const count = Number($('ai-gen-count').value) || 5;
    const focusTopic = $('ai-gen-topic').value.trim();

    const btn = $('btn-ai-generate');
    const errBox = $('ai-gen-error');
    const statusBox = $('ai-gen-status');
    errBox.classList.add('hidden');
    statusBox.classList.remove('hidden');
    statusBox.textContent = `Sedang men-generate ${count} soal via ${model}${useSearch ? ' + Google Search' : ''}...`;
    btn.disabled = true;

    try {
      const { questions, citations } = await window.GeminiClient.generateQuestions({
        apiKey, model, useSearch, chapter, level, count, focusTopic,
      });
      let nextId = aiQuestions.reduce((max, q) => Math.max(max, q.id || 10000), 10000) + 1;
      const stamped = questions.map((q) => ({ ...q, id: nextId++ }));
      aiQuestions = [...stamped, ...aiQuestions];
      saveJsonStorage(STORAGE_AI_BANK, aiQuestions);
      rebuildPool();
      refreshHomeStats();
      renderAiBankList();

      statusBox.textContent = `Berhasil menambahkan ${stamped.length} soal AI baru ke Bank Soal Pribadi!`;
      renderCitations('ai-gen-citations', citations);
    } catch (e) {
      statusBox.classList.add('hidden');
      errBox.textContent = e.message;
      errBox.classList.remove('hidden');
    } finally {
      btn.disabled = false;
    }
  }

  async function runAiTutor() {
    const apiKey = window.GeminiClient.getApiKey() || $('ai-api-key-input').value.trim();
    const model = $('ai-model-select').value;
    const useSearch = $('ai-search-toggle').checked;
    const question = $('ai-tutor-input').value.trim();
    if (!question) return;

    const btn = $('btn-ai-tutor');
    const errBox = $('ai-tutor-error');
    const ansBox = $('ai-tutor-answer');
    errBox.classList.add('hidden');
    ansBox.classList.remove('hidden');
    ansBox.innerHTML = `<p class="text-xs text-slate-500 animate-pulse">Memproses dengan ${esc(model)}${useSearch ? ' + Google Search Grounding' : ''}...</p>`;
    btn.disabled = true;

    try {
      const { text, citations } = await window.GeminiClient.askTutor({ apiKey, model, useSearch, question });
      ansBox.innerHTML = window.MarkdownRender.renderMarkdown(text);
      renderCitations('ai-tutor-citations', citations);
    } catch (e) {
      ansBox.classList.add('hidden');
      errBox.textContent = e.message;
      errBox.classList.remove('hidden');
    } finally {
      btn.disabled = false;
    }
  }

  function renderCitations(containerId, citations) {
    const el = $(containerId);
    if (!el) return;
    if (!citations || citations.length === 0) {
      el.classList.add('hidden');
      el.innerHTML = '';
      return;
    }
    el.classList.remove('hidden');
    el.innerHTML = '<div class="text-xs font-bold text-slate-700 mb-1.5">Sumber Referensi Google Search:</div>' +
      '<div class="flex flex-wrap gap-1.5">' +
      citations.map((c) => `<a href="${esc(c.uri)}" target="_blank" rel="noopener" class="px-2.5 py-1 rounded-lg bg-slate-100 hover:bg-indigo-100 text-indigo-800 text-xs underline truncate max-w-xs">${esc(c.title)}</a>`).join('') +
      '</div>';
  }

  function renderAiBankList() {
    const listEl = $('ai-bank-list');
    const countEl = $('ai-bank-count');
    if (countEl) countEl.textContent = `${aiQuestions.length} soal`;
    if (!listEl) return;

    if (!aiQuestions.length) {
      listEl.innerHTML = '<p class="text-xs text-slate-500 py-4 text-center">Belum ada soal AI pribadi. Klik tombol "Generate Soal AI" di atas untuk membuat soal baru secara gratis.</p>';
      return;
    }

    listEl.innerHTML = aiQuestions.slice(0, 25).map((q) => `
      <div class="p-3.5 rounded-xl border border-slate-200 bg-slate-50/70">
        <div class="flex items-center justify-between gap-2 mb-1.5">
          <span class="text-[11px] font-bold text-indigo-800">${esc(q.chapter)} · Tingkat ${esc(q.level)}</span>
          <button onclick="App.deleteAiQuestion(${q.id})" class="text-[11px] text-rose-600 hover:underline font-semibold">Hapus</button>
        </div>
        <p class="text-xs text-slate-800 leading-relaxed">${esc(q.text)}</p>
      </div>
    `).join('') + (aiQuestions.length > 25 ? `<p class="text-xs text-slate-500 text-center pt-2">Menampilkan 25 soal AI terbaru dari total ${aiQuestions.length} soal.</p>` : '');
  }

  function startAiBankQuiz() {
    if (!aiQuestions.length) {
      alert('Belum ada soal di Bank Soal AI pribadi.');
      return;
    }
    const chosen = shuffleArray(aiQuestions).slice(0, 50);
    beginQuiz({
      mode: 'practice',
      title: `Latihan Bank Soal AI (${chosen.length} Soal)`,
      instantFeedback: true,
      questionIds: chosen.map((q) => q.id),
      minutes: Math.max(15, chosen.length * 2),
    });
  }

  function deleteAiQuestion(id) {
    aiQuestions = aiQuestions.filter((q) => q.id !== id);
    saveJsonStorage(STORAGE_AI_BANK, aiQuestions);
    rebuildPool();
    refreshHomeStats();
    renderAiBankList();
  }

  function clearAiBank() {
    showConfirm('Hapus Semua Soal AI?', 'Seluruh soal buatan AI di browser ini akan dihapus.', () => {
      aiQuestions = [];
      saveJsonStorage(STORAGE_AI_BANK, aiQuestions);
      rebuildPool();
      refreshHomeStats();
      renderAiBankList();
    });
  }

  function exportAiJson() {
    if (!aiQuestions.length) {
      alert('Belum ada soal AI untuk diekspor.');
      return;
    }
    const blob = new Blob([JSON.stringify(aiQuestions, null, 2)], { type: 'application/json' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(blob);
    a.download = `ukp-2026-soal-ai-${new Date().toISOString().slice(0, 10)}.json`;
    a.click();
    URL.revokeObjectURL(a.href);
  }

  function importAiJson(event) {
    const file = event.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const parsed = JSON.parse(String(reader.result));
        if (!Array.isArray(parsed)) throw new Error('File harus berupa JSON array');
        let nextId = aiQuestions.reduce((m, q) => Math.max(m, q.id || 10000), 10000) + 1;
        let added = 0;
        for (const item of parsed) {
          if (item && item.text && Array.isArray(item.options) && item.options.length === 4) {
            aiQuestions.unshift({
              chapter: CHAPTERS.includes(item.chapter) ? item.chapter : 'KUP, PPSP & Pengadilan Pajak',
              level: item.level === 'B' ? 'B' : 'A',
              type: item.type || 'kasus',
              cluster: item.cluster || '',
              text: String(item.text),
              options: item.options.map(String),
              answer: Number(item.answer) || 0,
              explanation: String(item.explanation || ''),
              source: 'ai',
              id: nextId++,
            });
            added++;
          }
        }
        saveJsonStorage(STORAGE_AI_BANK, aiQuestions);
        rebuildPool();
        refreshHomeStats();
        renderAiBankList();
        alert(`Berhasil mengimpor ${added} soal ke Bank Soal AI!`);
      } catch (e) {
        alert('Gagal impor JSON: ' + e.message);
      }
      event.target.value = '';
    };
    reader.readAsText(file);
  }

  // =========================================================================
  // STUDY MATERIALS READER
  // =========================================================================
  function initMateriUI() {
    if (!materials.length) return;
    activeMaterialId = materials[0].id;
    renderMateriSidebar('');
    selectMaterial(activeMaterialId);
    $('materi-search').addEventListener('input', (e) => {
      renderMateriSidebar(e.target.value.trim());
    });
  }

  function renderMateriSidebar(query) {
    const qLower = query.toLowerCase();
    const filtered = materials.filter((m) =>
      !qLower || m.title.toLowerCase().includes(qLower) || m.content.toLowerCase().includes(qLower)
    );
    const listHtml = filtered.map((m) => {
      const isAct = m.id === activeMaterialId;
      const isBookmarked = bookmarks.includes(m.id);
      return `
        <button onclick="App.selectMaterial('${esc(m.id)}')" class="w-full text-left p-3 rounded-xl border transition ${isAct ? 'bg-indigo-50 border-[#1e3a8a] text-[#1e3a8a]' : 'bg-white border-slate-200 hover:bg-slate-50 text-slate-700'}">
          <div class="flex items-center justify-between gap-2 text-[10px] font-bold uppercase tracking-wider mb-0.5">
            <span>${esc(m.category)} · ${esc(m.level)}</span>
            ${isBookmarked ? '<span class="text-amber-500">★</span>' : ''}
          </div>
          <div class="text-xs font-semibold leading-snug">${esc(m.title)}</div>
        </button>
      `;
    }).join('') || '<p class="text-xs text-slate-500 p-3">Tidak ada modul yang cocok.</p>';

    $('materi-list').innerHTML = listHtml;
    const mobileSel = $('materi-mobile-select');
    if (mobileSel) {
      mobileSel.innerHTML = filtered.map((m) =>
        `<option value="${esc(m.id)}" ${m.id === activeMaterialId ? 'selected' : ''}>[${esc(m.category)}] ${esc(m.title)}</option>`
      ).join('');
    }
  }

  function selectMaterial(id) {
    const m = materials.find((x) => x.id === id) || materials[0];
    if (!m) return;
    activeMaterialId = m.id;
    renderMateriSidebar($('materi-search').value.trim());
    $('materi-doc-meta').textContent = `${m.category} · Tingkat ${m.level}`;
    $('materi-doc-title').textContent = m.title;
    const isBm = bookmarks.includes(m.id);
    $('btn-materi-bookmark').textContent = isBm ? '★ Tersimpan' : '☆ Simpan Bookmark';
    $('materi-doc-body').innerHTML = window.MarkdownRender.renderMarkdown(m.content);
  }

  function toggleMateriBookmark() {
    if (!activeMaterialId) return;
    if (bookmarks.includes(activeMaterialId)) {
      bookmarks = bookmarks.filter((x) => x !== activeMaterialId);
    } else {
      bookmarks.push(activeMaterialId);
    }
    saveJsonStorage(STORAGE_BOOKMARKS, bookmarks);
    selectMaterial(activeMaterialId);
  }

  // =========================================================================
  // CALCULATOR & MODALS
  // =========================================================================
  function toggleCalculator(show) {
    $('modal-calc').classList.toggle('hidden', !show);
  }
  function calcInput(val) {
    calcBuffer += val;
    $('calc-display').textContent = calcBuffer || '0';
  }
  function calcClear() {
    calcBuffer = '';
    $('calc-expr').textContent = '';
    $('calc-display').textContent = '0';
  }
  function calcBack() {
    calcBuffer = calcBuffer.slice(0, -1);
    $('calc-display').textContent = calcBuffer || '0';
  }
  function calcEval() {
    if (!calcBuffer) return;
    try {
      const sanitized = calcBuffer.replace(/%/g, '/100');
      if (!/^[0-9+\-*/().\s]+$/.test(sanitized)) throw new Error('Invalid');
      const res = Function('"use strict";return (' + sanitized + ')')();
      $('calc-expr').textContent = calcBuffer + ' =';
      calcBuffer = String(Number.isFinite(res) ? Math.round(res * 10000) / 10000 : 0);
      $('calc-display').textContent = Number(calcBuffer).toLocaleString('id-ID');
    } catch (e) {
      $('calc-display').textContent = 'Error';
      calcBuffer = '';
    }
  }

  function showConfirm(title, msg, onOk) {
    $('confirm-title').textContent = title;
    $('confirm-msg').textContent = msg;
    confirmCallback = onOk;
    $('confirm-ok-btn').onclick = () => {
      closeConfirm();
      if (confirmCallback) confirmCallback();
    };
    $('modal-confirm').classList.remove('hidden');
  }
  function closeConfirm() {
    $('modal-confirm').classList.add('hidden');
  }
  function openConfirmFinish() {
    const unanswered = quizState.questionIds.length - Object.keys(quizState.answers).length;
    const msg = unanswered > 0
      ? `Masih ada ${unanswered} soal belum terjawab. Yakin ingin mengakhiri sesi dan menilai sekarang?`
      : 'Seluruh soal sudah terjawab. Yakin ingin mengakhiri sesi dan melihat hasil diagnosis?';
    showConfirm('Selesaikan Sesi?', msg, finishQuiz);
  }
  function openConfirmHome() {
    showConfirm('Kembali ke Beranda?', 'Progres pengerjaanmu tersimpan otomatis sehingga bisa dilanjutkan kapan saja.', exitQuizToHome);
  }
  function openConfirmReset() {
    showConfirm('Reset Progres Sesi?', 'Sesi ujian/latihan yang belum selesai akan dihapus.', () => {
      localStorage.removeItem(STORAGE_SESSION);
      checkSavedSession();
    });
  }

  // Keyboard shortcuts during active quiz
  document.addEventListener('keydown', (e) => {
    const quizVisible = !$('view-quiz').classList.contains('hidden');
    const modalOpen = !$('modal-calc').classList.contains('hidden') || !$('modal-confirm').classList.contains('hidden');
    if (!quizVisible || modalOpen || quizState.paused) return;
    const key = e.key.toLowerCase();
    if (key === 'a') selectOption(0);
    else if (key === 'b') selectOption(1);
    else if (key === 'c') selectOption(2);
    else if (key === 'd') selectOption(3);
    else if (e.key === 'ArrowRight') nextQuestion();
    else if (e.key === 'ArrowLeft') prevQuestion();
  });

  window.App = {
    switchTab,
    resumeSavedSession,
    openConfirmReset,
    startCatMode,
    startCustomPractice,
    startWeaknessMode,
    startChapterQuiz,
    startWrongReviewQuiz,
    selectOption,
    toggleFlag,
    prevQuestion,
    nextQuestion,
    jumpToQuestion,
    toggleMobileNav,
    togglePause,
    openConfirmFinish,
    openConfirmHome,
    retryWrongQuestions,
    filterReview,
    nextDrillQuestion,
    answerDrill,
    saveApiKey,
    switchAiSubTab,
    runAiGenerate,
    runAiTutor,
    startAiBankQuiz,
    deleteAiQuestion,
    clearAiBank,
    exportAiJson,
    importAiJson,
    selectMaterial,
    toggleMateriBookmark,
    toggleCalculator,
    calcInput,
    calcClear,
    calcBack,
    calcEval,
    closeConfirm,
  };

  window.addEventListener('DOMContentLoaded', init);
})();
