/* 想想的城市运转与生活社会馆 v1.0 · 零广告离线 PWA 交互引擎 */
(function () {
  "use strict";

  const DATA = window.LIFE_DATA;
  if (!DATA || !Array.isArray(DATA.buildings)) return;

  const BUILDINGS = DATA.buildings;
  const OCCUPATIONS = DATA.occupations;
  const RECIPES = DATA.recipes;
  const QUIZ = DATA.quiz;
  const SVG_ASSETS = DATA.svgAssets || [];
  const B_BY_ID = Object.fromEntries(BUILDINGS.map((b) => [b.id, b]));
  const O_BY_ID = Object.fromEntries(OCCUPATIONS.map((o) => [o.id, o]));

  const SHELL_CACHE = "xiangxiang-city-life-shell-v11";
  const MEDIA_CACHE = "xiangxiang-city-life-media-v2";
  const PROFILE_KEY = "xiangxiang_city_life_profile_v1";
  const IDB_NAME = "xiangxiang_city_life_photos_v1";
  const IDB_STORE = "community_photos";

  function loadProfile() {
    const base = {
      version: "1.0",
      age_band: "age3",
      night_mode: false,
      theme_mode: "day",
      font_size: "md",
      sfx_enabled: true,
      visited_buildings: {},
      favorite_heroes: {},
      quiz_score: { correct: 0, total: 0 },
      rainbow_done: {},
      recipe_done: {},
      shop_score: { correct: 0, total: 0 },
    };
    try {
      const raw = localStorage.getItem(PROFILE_KEY);
      if (!raw) return base;
      const saved = JSON.parse(raw);
      return {
        ...base,
        ...saved,
        visited_buildings: saved.visited_buildings && typeof saved.visited_buildings === "object" ? saved.visited_buildings : {},
        favorite_heroes: saved.favorite_heroes && typeof saved.favorite_heroes === "object" ? saved.favorite_heroes : {},
        rainbow_done: saved.rainbow_done && typeof saved.rainbow_done === "object" ? saved.rainbow_done : {},
        recipe_done: saved.recipe_done && typeof saved.recipe_done === "object" ? saved.recipe_done : {},
        quiz_score: saved.quiz_score && typeof saved.quiz_score === "object" ? saved.quiz_score : base.quiz_score,
      };
    } catch (_) {
      return base;
    }
  }
  const profile = loadProfile();
  function saveProfile() {
    try { localStorage.setItem(PROFILE_KEY, JSON.stringify(profile)); } catch (_) {}
  }

  let audioCtx = null;
  function playChime(kind) {
    if (!profile.sfx_enabled) return;
    try {
      const Ctx = window.AudioContext || window.webkitAudioContext;
      if (!Ctx) return;
      if (!audioCtx) audioCtx = new Ctx();
      const t0 = audioCtx.currentTime;
      const seq =
        kind === "win"
          ? [[523.25, 0], [659.25, 0.08], [783.99, 0.16]]
          : kind === "err"
            ? [[220, 0], [196, 0.1]]
            : [[659.25, 0]];
      seq.forEach(([f, d]) => {
        const osc = audioCtx.createOscillator();
        const gain = audioCtx.createGain();
        osc.type = "triangle";
        osc.frequency.value = f;
        gain.gain.setValueAtTime(0.12, t0 + d);
        gain.gain.exponentialRampToValueAtTime(0.001, t0 + d + 0.18);
        osc.connect(gain);
        gain.connect(audioCtx.destination);
        osc.start(t0 + d);
        osc.stop(t0 + d + 0.19);
      });
    } catch (_) {}
  }

  // ---------- Gentle Neural Voice + Smart Speech Engine ----------
  let voicePlayer = null;
  let cachedVoices = [];
  let speakSeq = 0;
  function refreshVoices() {
    if (!("speechSynthesis" in window)) return;
    try { cachedVoices = window.speechSynthesis.getVoices() || []; } catch (_) { cachedVoices = []; }
  }
  if ("speechSynthesis" in window) {
    refreshVoices();
    try { window.speechSynthesis.addEventListener("voiceschanged", refreshVoices); } catch (_) {}
  }
  function pickGentleVoice(lang) {
    if (!cachedVoices.length) refreshVoices();
    const pref = (lang || "zh-CN").toLowerCase().slice(0, 2);
    const pool = cachedVoices.filter((v) => (v.lang || "").toLowerCase().startsWith(pref));
    if (!pool.length) return null;
    const ranks = pref === "zh"
      ? [/xiaoxiao/i, /yunxi/i, /tingting.*enhanced|tingting.*premium/i, /ting-?ting/i, /siri/i, /google.*普通话|google.*中文/i, /meijia|sinji/i]
      : [/jenny/i, /aria/i, /samantha.*enhanced|samantha/i, /siri/i, /google us english/i];
    for (const rx of ranks) {
      const hit = pool.find((v) => rx.test(v.name || ""));
      if (hit) return hit;
    }
    return pool.find((v) => !/compact|novelty|bad|boing|albert/i.test(v.name || "")) || pool[0];
  }
  function playVoiceClip(stem, onEnd = null) {
    stopSpeak();
    try {
      voicePlayer = new Audio(`./audio/voice/${stem}.mp3`);
      voicePlayer.volume = 0.92;
      if (onEnd) { voicePlayer.onended = onEnd; voicePlayer.onerror = onEnd; }
      voicePlayer.play().catch(() => { if (onEnd) onEnd(); });
    } catch (_) { if (onEnd) onEnd(); }
  }
  function splitChunks(text) {
    const clean = String(text || "").replace(/\s+/g, " ").trim();
    if (!clean) return [];
    const parts = clean.split(/(?<=[。！？!?；;\n])/).map((s) => s.trim()).filter(Boolean);
    const out = [];
    for (const p of parts) {
      if (p.length <= 85) out.push(p);
      else for (let i = 0; i < p.length; i += 80) out.push(p.slice(i, i + 80));
    }
    return out.length ? out : [clean];
  }
  function speakText(text, lang = "zh-CN", rate = 0.88, onEnd = null) {
    stopSpeak();
    if (!("speechSynthesis" in window)) {
      if (onEnd) onEnd();
      return;
    }
    const chunks = splitChunks(text);
    if (!chunks.length) { if (onEnd) onEnd(); return; }
    const seq = ++speakSeq;
    const chosen = pickGentleVoice(lang);
    let idx = 0;
    const next = () => {
      if (seq !== speakSeq) return;
      if (idx >= chunks.length) { if (onEnd) onEnd(); return; }
      const u = new SpeechSynthesisUtterance(chunks[idx++]);
      u.lang = lang;
      if (chosen) u.voice = chosen;
      u.rate = rate;
      u.pitch = 1.0;
      u.onend = next;
      u.onerror = next;
      window.speechSynthesis.speak(u);
    };
    next();
  }
  function stopSpeak() {
    speakSeq += 1;
    if (voicePlayer) {
      try { voicePlayer.pause(); voicePlayer.currentTime = 0; } catch (_) {}
      voicePlayer = null;
    }
    try { if ("speechSynthesis" in window) window.speechSynthesis.cancel(); } catch (_) {}
  }

  function applyTheme() {
    if (window.XXCore) {
      const sh = window.XXCore.getShared();
      profile.theme_mode = sh.theme;
      profile.font_size = sh.font;
    }
    document.body.classList.toggle("night", profile.theme_mode === "night");
    document.body.classList.toggle("sepia", profile.theme_mode === "sepia");
    document.body.classList.toggle("font-lg", profile.font_size === "lg");
    document.body.classList.toggle("font-xl", profile.font_size === "xl");
    saveProfile();
  }
  function cycleTheme() {
    const seq = ["day", "sepia", "night"];
    const idx = seq.indexOf(profile.theme_mode);
    profile.theme_mode = seq[(idx + 1) % seq.length];
    if (window.XXCore) window.XXCore.setShared({ theme: profile.theme_mode });
    applyTheme();
    const names = { day: "☀️ 无波点暖纸", sepia: "🍑 暖杏护眼", night: "🌙 柔和暗夜" };
    announce(`已切换到 ${names[profile.theme_mode]}`);
  }
  function cycleFont() {
    const seq = ["md", "lg", "xl"];
    const idx = seq.indexOf(profile.font_size);
    profile.font_size = seq[(idx + 1) % seq.length];
    if (window.XXCore) window.XXCore.setShared({ font: profile.font_size });
    applyTheme();
    const names = { md: "标准", lg: "大字", xl: "特大" };
    announce(`已切换到 ${names[profile.font_size]}字号`);
  }
  function announce(text) {
    let el = document.getElementById("ann-banner");
    if (!el) {
      el = document.createElement("div");
      el.id = "ann-banner";
      el.style.cssText = "position:fixed;top:0;left:0;right:0;z-index:5000;background:var(--accent);color:#fff;font-weight:800;font-size:0.9rem;padding:0.42rem 1rem;text-align:center;opacity:0;transition:opacity 0.3s;";
      document.body.appendChild(el);
    }
    el.textContent = text;
    el.style.opacity = "1";
    setTimeout(() => { el.style.opacity = "0"; }, 1100);
  }

  const tabBtns = Array.from(document.querySelectorAll(".tab-btn"));
  const panels = Array.from(document.querySelectorAll(".panel"));
  function activateTab(id) {
    tabBtns.forEach((b) => b.classList.toggle("active", b.dataset.tab === id));
    panels.forEach((p) => p.classList.toggle("active", p.id === `panel-${id}`));
  }
  tabBtns.forEach((b) => b.addEventListener("click", () => activateTab(b.dataset.tab)));

  // ---------- Offline pack (dual-cache: shell + persistent media) ----------
  const offlineBtn = document.getElementById("btn-offline-pack");
  let offlineBusy = false;
  if (offlineBtn) {
    offlineBtn.addEventListener("click", async () => {
      if (offlineBusy) return;
      offlineBusy = true;
      const shellUrls = [
        "./", "./index.html", "./style.css", "./xx_core.css", "./xx_core.js",
        "./data.js", "./app.js", "./manifest.json",
        "./icons/icon.svg", "./icons/icon-192.png", "./icons/icon-512.png", "./icons/apple-touch-icon.png",
      ];
      const mediaUrls = [
        ...SVG_ASSETS,
        ...BUILDINGS.map((b) => b.photo),
      ];
      try {
        if (window.XXCore) {
          await window.XXCore.downloadOfflinePack({
            shellCacheName: SHELL_CACHE,
            mediaCacheName: MEDIA_CACHE,
            shellUrls,
            mediaUrls,
            button: offlineBtn,
            onDone: (r) => announce(`✅ 离线包已就绪（${r.okCount} 件），现在可以开飞行模式玩耍`),
          });
        }
      } finally {
        offlineBusy = false;
      }
    });
  }

  // ---------- Tonight strip 7 PM - 9 PM ----------
  function renderTonightStrip() {
    const strip = document.getElementById("tonight-strip");
    if (!strip) return;
    const now = new Date();
    const h = now.getHours();
    if (h < 19 || h > 21) { strip.style.display = "none"; return; }
    strip.style.display = "flex";
    const bIdx = (now.getDate() + now.getMonth() * 7) % BUILDINGS.length;
    const oIdx = (now.getDate() + now.getMonth() * 7) % OCCUPATIONS.length;
    const b = BUILDINGS[bIdx];
    const o = OCCUPATIONS[oIdx];
    strip.innerHTML = `
      <div>
        <strong style="font-size:0.92rem;">🌙 今晚 3 分钟城市奇妙夜</strong>
        <div style="font-size:0.82rem;color:var(--muted);margin-top:0.15rem;">
          看看《${b.name}》 · 认识一下 ${o.emoji} ${o.name} · 读一读今日的「城市小为什么」
        </div>
      </div>
      <div style="display:flex;gap:0.5rem;">
        <button class="pill-btn" id="btn-tonight-go" type="button">✨ 与爸爸妈妈开始 3 分钟</button>
      </div>`;
    document.getElementById("btn-tonight-go").addEventListener("click", () => {
      openDetail({ kind: "building", item: b });
      playChime("ok");
    });
  }

  // ---------- Community Map ----------
  const agePills = Array.from(document.querySelectorAll(".age-pill"));
  let filterState = { q: "", category: "all" };

  function renderCategoryChips() {
    const container = document.getElementById("category-chips");
    if (!container) return;
    const counts = {};
    BUILDINGS.forEach((b) => { counts[b.category] = (counts[b.category] || 0) + 1; });
    const cats = ["all", ...Object.keys(counts).sort()];
    container.innerHTML = cats
      .map((c) => `<button class="chip" data-cat="${c}" type="button">${c === "all" ? "全部 12" : `${c} (${counts[c]})`}</button>`)
      .join("");
    container.querySelectorAll(".chip").forEach((chip) => {
      chip.addEventListener("click", () => {
        filterState.category = chip.dataset.cat;
        container.querySelectorAll(".chip").forEach((c) => c.classList.toggle("active", c === chip));
        renderBuildings();
      });
    });
    container.querySelector(".chip[data-cat='all']")?.classList.add("active");
  }

  function buildingsFiltered() {
    let list = BUILDINGS.slice();
    if (filterState.category !== "all") {
      list = list.filter((b) => b.category === filterState.category);
    }
    if (filterState.q) {
      const q = filterState.q.toLowerCase();
      list = list.filter((b) => (b.name + b.category + b.age3 + b.age4).toLowerCase().includes(q));
    }
    return list;
  }

  function renderBuildings() {
    const grid = document.getElementById("building-grid");
    if (!grid) return;
    const list = buildingsFiltered();
    const age = profile.age_band;
    grid.innerHTML = list
      .map((b) => `
      <button class="entry-card" data-bid="${b.id}" type="button">
        <div class="entry-thumb-wrap">
          <img class="entry-thumb" src="${b.photo}" alt="${b.name}" loading="lazy">
          ${profile.visited_buildings[b.id] ? '<span class="stamp-badge">✅ 已到过</span>' : ""}
          <span class="code-badge">${b.code}</span>
        </div>
        <div class="entry-body">
          <div class="entry-title-row">
            <div class="entry-name">${b.name}</div>
          </div>
          <div class="entry-pinyin">${b.category}</div>
          <div class="entry-snippet">${b[age] || b.age3}</div>
          <div class="entry-tags">
            <span class="mini-tag">${b.category}</span>
          </div>
        </div>
      </button>`)
      .join("");
    grid.querySelectorAll(".entry-card").forEach((card) => {
      card.addEventListener("click", () => openDetail({ kind: "building", item: B_BY_ID[card.dataset.bid] }));
    });
    const countEl = document.getElementById("map-count");
    if (countEl) countEl.textContent = `共 ${list.length} 座 · 已到过 ${Object.keys(profile.visited_buildings).length} 座`;
  }

  // ---------- Detail Modal ----------
  let currentDetail = null;
  function openDetail(payload) {
    if (!payload) return;
    currentDetail = payload;
    const { kind, item } = payload;
    const isBuilding = kind === "building";
    const isRecipe = kind === "recipe";
    document.getElementById("modal-title").textContent = isBuilding
      ? `${item.name}`
      : isRecipe
      ? `🥗 ${item.name}`
      : `${item.emoji} ${item.name}`;
    document.getElementById("modal-sub").textContent = isBuilding
      ? `${item.category}`
      : isRecipe
      ? `${item.season}季亲子安全食谱 · ${item.age_label}岁+ · 零明火`
      : `${item.category} · 📍 ${item.building_id}`;

    const age = profile.age_band;
    const otherAges = ["age3", "age4", "age5"].filter((a) => a !== age);
    const otherHtml = !isRecipe
      ? otherAges
          .map((a) => {
            const label = { age3: "3 岁", age4: "4 岁", age5: "5-6 岁" }[a];
            return `<details class="other-ages"><summary>👶 ${label} · 指着看</summary><div style="margin-top:0.5rem;font-size:0.84rem;">${item[a]}</div></details>`;
          })
          .join("")
      : "";

    const deepHtml = (item.habitat || item.era_background)
      ? `<div class="info-grid" style="margin-top:0.55rem;">
          ${item.habitat ? `<div class="info-tile"><strong>🌏 现场氛围</strong><br>${item.habitat}</div>` : ""}
          ${item.era_background ? `<div class="info-tile"><strong>📜 时代背景</strong><br>${item.era_background}</div>` : ""}
        </div>`
      : "";
    const magHtml = Array.isArray(item.magnifier_3) && item.magnifier_3.length
      ? `<div class="info-tile" style="margin-top:0.55rem;"><strong>🔍 放大镜 3 个特征</strong><ul style="margin:0.35rem 0 0 1.1rem;padding:0;line-height:1.6;">${item.magnifier_3.map((x) => `<li>${x}</li>`).join("")}</ul></div>`
      : "";
    const moreHtml = (item.poem_or_song || item.hands_on || item.safety_tip)
      ? `<div class="info-grid" style="margin-top:0.55rem;">
          ${item.poem_or_song ? `<div class="info-tile"><strong>🎵 古诗与童谣</strong><br>${item.poem_or_song}</div>` : ""}
          ${item.hands_on ? `<div class="info-tile"><strong>🎨 亲子手工</strong><br>${item.hands_on}</div>` : ""}
        </div>
        ${item.safety_tip ? `<div class="info-tile" style="margin-top:0.55rem;"><strong>🛡️ 安全与城市文明</strong><br>${item.safety_tip}</div>` : ""}`
      : "";
    const qa = item.parent_qa && Array.isArray(item.parent_qa.options) && item.parent_qa.options.length === 3 ? item.parent_qa : null;
    const qaHtml = qa
      ? `<div class="info-tile" style="margin-top:0.65rem;border:1.5px dashed var(--accent);">
          <strong>❓ 亲子小问答：${qa.q}</strong>
          <div style="display:flex;flex-wrap:wrap;gap:0.45rem;margin-top:0.5rem;">
            ${qa.options.map((opt, idx) => `<button class="pill-btn modal-qa-opt" data-idx="${idx}" type="button">${["A", "B", "C"][idx]}. ${opt}</button>`).join("")}
          </div>
          <div id="modal-qa-res" style="margin-top:0.45rem;font-size:0.86rem;font-weight:700;"></div>
        </div>`
      : "";

    const heroVisual = isBuilding
      ? `<img class="modal-photo" src="${item.photo}" alt="${item.name}"><div class="credit-line">⭐ 图源：${item.credit}</div>`
      : item.card_svg
      ? `<img class="modal-photo" src="${item.card_svg}" alt="${item.name}" style="object-fit:contain;background:var(--surface-soft);">`
      : `<div style="width:100%;aspect-ratio:4/3;border-radius:14px;background:var(--accent-soft);display:flex;align-items:center;justify-content:center;font-size:5rem;">${item.emoji || "🥗"}</div>`;

    const rightPanel = isRecipe
      ? `<div class="age-box highlight"><strong>🥕 准备食材</strong><br>${(item.ingredients || []).join(" · ")}</div>
         <div class="info-tile" style="margin-top:0.55rem;"><strong>👩‍🍳 亲子安全分步做法（大人切配掌勺，孩子洗撕拌摆盘）</strong><ol style="margin:0.35rem 0 0 1.2rem;padding:0;line-height:1.7;">${(item.steps || []).map((st) => `<li>${st}</li>`).join("")}</ol></div>`
      : `<div class="age-box highlight"><strong>${age === "age3" ? "👶 3 岁" : age === "age4" ? "🤔 4 岁" : "🔬 5-6 岁"}</strong> ${item[age]}</div>
         ${otherHtml}
         <div class="info-grid">
           <div class="info-tile"><strong>✨ 哇！冷知识</strong><br>${item.fun_fact}</div>
           <div class="info-tile"><strong>🏠 亲子互动</strong><br>${item.interaction}</div>
         </div>`;

    const markLabel = isBuilding
      ? (profile.visited_buildings[item.id] ? "✅ 已到过" : "🔖 还没到过，去打卡！")
      : isRecipe
      ? (profile.recipe_done[item.id] ? "✅ 已做过这道菜" : "👩‍🍳 打卡：我做过这道菜！")
      : (profile.favorite_heroes[item.id] ? "💔 取消收藏" : "⭐ 收藏这位英雄");

    document.getElementById("modal-body").innerHTML = `
      <div class="modal-hero">
        <div>${heroVisual}</div>
        <div>${rightPanel}</div>
      </div>
      ${deepHtml}
      ${magHtml}
      ${moreHtml}
      ${qaHtml}
      <div style="display:flex;gap:0.5rem;flex-wrap:wrap;margin-top:0.75rem;">
        <button class="primary-btn" id="btn-toggle-mark" type="button">${markLabel}</button>
        <button class="pill-btn" id="btn-play" type="button">🔊 中文口播</button>
      </div>`;

    if (qa) {
      document.querySelectorAll(".modal-qa-opt").forEach((btn) => {
        btn.addEventListener("click", () => {
          const picked = Number(btn.dataset.idx);
          const ok = picked === qa.answer;
          const res = document.getElementById("modal-qa-res");
          if (res) {
            res.style.color = ok ? "var(--green, #15803d)" : "var(--coral, #c2410c)";
            res.textContent = ok ? `✅ ${qa.explain}` : `💡 正确答案是 ${["A", "B", "C"][qa.answer]}. ${qa.options[qa.answer]} —— ${qa.explain}`;
          }
          playChime(ok ? "win" : "err");
        });
      });
    }

    document.getElementById("btn-toggle-mark").addEventListener("click", () => {
      const key = isBuilding ? "visited_buildings" : isRecipe ? "recipe_done" : "favorite_heroes";
      if (profile[key][item.id]) delete profile[key][item.id];
      else profile[key][item.id] = 1;
      saveProfile();
      document.getElementById("btn-toggle-mark").textContent =
        isBuilding
          ? (profile[key][item.id] ? "✅ 已到过" : "🔖 还没到过，去打卡！")
          : isRecipe
          ? (profile[key][item.id] ? "✅ 已做过这道菜" : "👩‍🍳 打卡：我做过这道菜！")
          : (profile[key][item.id] ? "💔 取消收藏" : "⭐ 收藏这位英雄");
      playChime("ok");
      renderBuildings();
      renderHeroes();
      renderRecipes();
    });
    document.getElementById("btn-play").addEventListener("click", () => {
      const text = isRecipe
        ? `${item.name}。食材：${(item.ingredients || []).join("、")}。做法：${(item.steps || []).join(" ")}`
        : `${item.name}。${item[age]}${item.fun_fact}`;
      speakText(text);
      playChime("ok");
    });

    const modal = document.getElementById("detail-modal");
    modal.classList.add("open");
    document.body.style.overflow = "hidden";
  }

  function closeModal() {
    document.getElementById("detail-modal").classList.remove("open");
    document.body.style.overflow = "";
    stopSpeak();
  }

  // ---------- City Heroes ----------
  let heroCat = "all";
  function heroFiltered() {
    if (heroCat === "all") return OCCUPATIONS;
    return OCCUPATIONS.filter((o) => o.category === heroCat);
  }
  function renderHeroes() {
    const grid = document.getElementById("hero-grid");
    if (!grid) return;
    const list = heroFiltered();
    const age = profile.age_band;
    grid.innerHTML = list
      .map((o) => `
      <button class="entry-card" data-oid="${o.id}" type="button" style="text-align:left;">
        <div style="aspect-ratio:16/9;overflow:hidden;background:var(--surface-soft);display:flex;align-items:center;justify-content:center;">
          ${o.card_svg ? `<img src="${o.card_svg}" alt="${o.name}" loading="lazy" style="width:100%;height:100%;object-fit:contain;background:#ffffff;display:block;">` : `<span style="font-size:3.6rem;">${o.emoji}</span>`}
        </div>
        <div class="entry-body">
          <div class="entry-title-row">
            <div class="entry-name">${o.name}</div>
          </div>
          <div class="entry-pinyin">${o.category} · 📍 ${o.building_id}</div>
          <div class="entry-snippet">${o[age] || o.age3}</div>
          <div class="entry-tags">
            <span class="mini-tag">${o.category}</span>
          </div>
        </div>
        ${profile.favorite_heroes[o.id] ? '<span class="stamp-badge">⭐ 收藏</span>' : ""}
      </button>`)
      .join("");
    grid.querySelectorAll(".entry-card").forEach((card) => {
      card.addEventListener("click", () => openDetail({ kind: "occupation", item: O_BY_ID[card.dataset.oid] }));
    });
    const countEl = document.getElementById("heroes-count");
    if (countEl) countEl.textContent = `共 ${list.length} 位职业人 · 已收藏 ${Object.keys(profile.favorite_heroes).length} 位`;
  }

  // ---------- City Quiz ----------
  let quizState = { answer: null };
  function newQuizRound() {
    const scope = document.getElementById("quiz-scope").value;
    let pool = QUIZ.slice();
    const isSafetyQ = (q) => {
      const txt = q.q + " " + (q.options || []).join(" ") + " " + (q.expl || "");
      return /119|120|110|12345|地震|火灾|头盔|陌生人|停电|安全/.test(txt);
    };
    if (scope === "safety") pool = pool.filter(isSafetyQ);
    if (scope === "life") pool = pool.filter((q) => !isSafetyQ(q));
    if (!pool.length) pool = QUIZ.slice();
    const q = pool[Math.floor(Math.random() * pool.length)];
    quizState.answer = q;
    profile.quiz_score.total++;
    document.getElementById("quiz-score-line").textContent = `已玩 ${profile.quiz_score.total} 题 · 答对 ${profile.quiz_score.correct} 题`;
    document.getElementById("quiz-question").innerHTML = `
      <div style="font-size:0.92rem;font-weight:800;margin-bottom:0.3rem;">❓ ${q.q}</div>
      <div style="font-size:0.82rem;color:var(--muted);">选择正确的答案，让爸爸妈妈看看你有多了解身边的世界！</div>`;
    const optionsDiv = document.getElementById("quiz-options");
    const feedbackDiv = document.getElementById("quiz-feedback");
    feedbackDiv.textContent = "";
    optionsDiv.innerHTML = q.options.map((opt, i) => `
      <button class="game-opt" data-idx="${i}" type="button">
        <div style="font-size:1.6rem;line-height:1;">${i === 0 ? "🅰" : i === 1 ? "🅱" : "🅲"}</div>
        <div style="font-size:0.86rem;font-weight:800;text-align:center;">${opt}</div>
      </button>`).join("");
    optionsDiv.querySelectorAll(".game-opt").forEach((btn) => {
      btn.addEventListener("click", () => {
        const i = Number(btn.dataset.idx);
        const isCorrect = i === q.answer;
        btn.classList.add(isCorrect ? "correct" : "wrong");
        if (isCorrect) {
          profile.quiz_score.correct++;
          feedbackDiv.textContent = `✅ 太棒了！${q.expl}`;
          playChime("win");
        } else {
          feedbackDiv.textContent = `❌ 不是啦，应该是「${q.options[q.answer]}」。${q.expl}`;
          playChime("err");
        }
        saveProfile();
      });
    });
  }
  document.getElementById("btn-quiz-next")?.addEventListener("click", newQuizRound);

  // ---------- Virtual Shop ----------
  let shopState = { goods: null, paid: 0, change: 0, done: false };
  const GOODS_POOL = [
    { name: "胡萝卜", emoji: "🥕", price: 3 },
    { name: "黄瓜", emoji: "🥒", price: 2 },
    { name: "鸡蛋", emoji: "🥚", price: 5 },
    { name: "白菜叶", emoji: "🥬", price: 2 },
    { name: "豆腐", emoji: "🧈", price: 4 },
    { name: "苹果", emoji: "🍎", price: 3 },
    { name: "香蕉", emoji: "🍌", price: 2 },
    { name: "番茄酱", emoji: "🍅", price: 4 },
    { name: "面粉", emoji: "🌾", price: 5 },
    { name: "鸡蛋液", emoji: "🍳", price: 5 },
    { name: "蓝莓", emoji: "🫐", price: 6 },
    { name: "南瓜", emoji: "🎃", price: 5 },
    { name: "牛奶", emoji: "🥛", price: 5 },
    { name: "蜂蜜", emoji: "🍯", price: 8 },
    { name: "西兰花", emoji: "🥦", price: 4 },
    { name: "葡萄", emoji: "🍇", price: 7 },
  ];
  const MONEY = [
    { label: "1元", value: 1, count: 5 },
    { label: "5元", value: 5, count: 3 },
    { label: "10元", value: 10, count: 2 },
  ];

  function newShopRound() {
    const goodsCount = 2 + Math.floor(Math.random() * 2);
    const picks = GOODS_POOL.sort(() => Math.random() - 0.5).slice(0, goodsCount);
    const total = picks.reduce((sum, g) => sum + g.price, 0);
    shopState = { goods: picks, paid: 0, change: 0, done: false, total };
    profile.shop_score.total++;
    saveProfile();
    renderShop();
  }

  function renderShop() {
    const sceneEl = document.getElementById("shop-scene");
    const goodsEl = document.getElementById("shop-goods");
    const paymentEl = document.getElementById("shop-payment");
    const feedbackEl = document.getElementById("shop-feedback");
    if (!sceneEl) return;

    const { goods, total, paid, change, done } = shopState;
    const changeDue = paid - total;

    sceneEl.innerHTML = `
      <div style="font-size:0.92rem;font-weight:800;margin-bottom:0.3rem;">🧺 今天妈妈带想想去买菜</div>
      <div style="font-size:0.84rem;color:var(--muted);margin-bottom:0.4rem;">
        想想手里拿着妈妈给的 <strong style="color:var(--accent);">0 元</strong>
      </div>
      <div style="font-size:0.84rem;margin-bottom:0.4rem;">
        今天的菜单：<strong>${goods.map((g) => `${g.emoji}${g.name}`).join(" + ")}</strong>
      </div>
      <div style="font-size:0.9rem;font-weight:800;">
        应收总金额：<strong style="color:var(--coral);font-size:1.1rem;">${total} 元</strong>
        ${paid > 0 ? ` · 已付 <strong style="color:var(--accent);">${paid} 元</strong> · ${changeDue >= 0 ? `应找零 <strong style="color:var(--accent);">${changeDue} 元</strong>` : `还差 <strong style="color:var(--coral);">${-changeDue} 元</strong>`}` : ""}
      </div>`;

    goodsEl.innerHTML = goods.map((g, i) => `
      <button class="game-opt" type="button">
        <div style="font-size:1.6rem;">${g.emoji}</div>
        <div style="font-size:0.85rem;font-weight:800;text-align:center;">${g.name}</div>
        <div style="font-size:0.78rem;color:var(--coral);">${g.price} 元</div>
      </button>`).join("");

    if (done) {
      paymentEl.innerHTML = `<div style="background:var(--accent-soft);padding:0.7rem;border-radius:12px;text-align:center;">✅ 生意顺利完成！妈妈夸想想：「太棒了，你帮我们付账啦！」</div>`;
      feedbackEl.innerHTML = `<div style="color:var(--muted);text-align:center;">已完成，按「下一笔生意」继续！</div>`;
      return;
    }

    // Show money choices
    paymentEl.innerHTML = `
      <div style="font-weight:800;margin-bottom:0.4rem;">💰 请选择支付方式：</div>
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(90px,1fr));gap:0.5rem;">
        ${MONEY.map((m) => `
          <button class="pill-btn" data-money="${m.value}" type="button" style="aspect-ratio:1;display:flex;flex-direction:column;align-items:center;justify-content:center;">
            <div style="font-size:1.4rem;font-weight:800;color:var(--accent);">${m.label}</div>
            <div style="font-size:0.68rem;color:var(--muted);">现有 ${m.count} 张</div>
          </button>`).join("")}
      </div>`;
    paymentEl.querySelectorAll("[data-money]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const v = Number(btn.dataset.money);
        shopState.paid += v;
        if (shopState.paid >= shopState.total) {
          shopState.done = true;
          profile.shop_score.correct++;
          saveProfile();
          playChime("win");
        } else {
          playChime("ok");
        }
        renderShop();
      });
    });
    feedbackEl.innerHTML = `<div style="color:var(--muted);">提示：1 元是最小面值，需要点击相应次数凑齐金额。例如买 3 元的胡萝卜：点「1元」3次，或「1元」+「2元」，但我们这里只有「1/5/10」面额哦！</div>`;
  }

  document.getElementById("btn-shop-next")?.addEventListener("click", newShopRound);

  // ---------- Rainbow Plate ----------
  const RAINBOW_COLORS = [
    { code: "red", emoji: "🔴", label: "红", food: "西红柿 · 苹果 · 红椒" },
    { code: "orange", emoji: "🟠", label: "橙", food: "胡萝卜 · 南瓜 · 柑橘" },
    { code: "yellow", emoji: "🟡", label: "黄", food: "玉米 · 香蕉 · 黄椒" },
    { code: "green", emoji: "🥬", label: "绿", food: "青菜 · 青椒 · 黄瓜" },
    { code: "blue", emoji: "🔵", label: "蓝紫", food: "紫甘蓝 · 蓝莓 · 紫葡萄" },
  ];
  const RAINBOW_HEX = {
    red: "#DC2626", orange: "#EA580C", yellow: "#FBBF24", green: "#16A34A", blue: "#2563EB",
  };
  let rainbowState = { selected: new Set(), feedback: "" };

  function todayKey() {
    const d = new Date();
    return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  }

  function renderRainbow() {
    const plateEl = document.getElementById("rainbow-plate");
    const todayEl = document.getElementById("rainbow-today");
    const feedbackEl = document.getElementById("rainbow-feedback");
    if (!plateEl) return;
    const today = todayKey();
    plateEl.innerHTML = RAINBOW_COLORS.map((c) => {
      const isUsed = rainbowState.selected.has(c.code);
      const isDoneToday = profile.rainbow_done[today];
      const style = isUsed ? `background:${RAINBOW_HEX[c.code]};outline:3px solid var(--ink);` : `background:${RAINBOW_HEX[c.code]};`;
      return `<button class="rainbow-color ${isUsed ? "used" : ""}" data-code="${c.code}" type="button" style="${style}">
        <div class="emoji">${c.emoji}</div>
        <div class="label">${c.label}</div>
      </button>`;
    }).join("");
    plateEl.querySelectorAll(".rainbow-color").forEach((btn) => {
      btn.addEventListener("click", () => {
        const code = btn.dataset.code;
        if (rainbowState.selected.has(code)) rainbowState.selected.delete(code);
        else rainbowState.selected.add(code);
        playChime("ok");
        renderRainbow();
      });
    });

    const n = rainbowState.selected.size;
    todayEl.textContent = n === 5 ? "🎉 今天的彩虹完成了！" : `已选择 ${n}/5 种颜色`;
    const doneToday = profile.rainbow_done[today];
    feedbackEl.textContent = doneToday
      ? "今日已完成 ✓ 继续保持，每天 5 种颜色！"
      : n === 5
        ? "太棒了！点击「完成今日彩虹」让今天的彩虹带回家！"
        : `小提醒：每天 5 种颜色才能确保孩子营养均衡！还需要 ${5 - n} 种颜色。`;
  }

  document.getElementById("btn-rainbow-reset")?.addEventListener("click", () => {
    rainbowState = { selected: new Set(), feedback: "" };
    renderRainbow();
  });
  document.getElementById("btn-rainbow-save")?.addEventListener("click", () => {
    if (rainbowState.selected.size < 5) {
      announce("请先选中 5 种颜色哦！");
      return;
    }
    const today = todayKey();
    profile.rainbow_done[today] = 1;
    saveProfile();
    rainbowState = { selected: new Set(), feedback: "" };
    playChime("win");
    announce("🎉 完成今天的彩虹！");
    renderRainbow();
  });

  // ---------- Family Recipes ----------
  let recipeSeason = "all";
  function recipeFiltered() {
    if (recipeSeason === "all") return RECIPES;
    return RECIPES.filter((r) => r.season === recipeSeason);
  }
  function renderRecipes() {
    const grid = document.getElementById("recipe-list");
    if (!grid) return;
    const list = recipeFiltered();
    grid.innerHTML = list
      .map((r) => `
      <button class="entry-card" data-rid="${r.id}" type="button" style="text-align:left;">
        <div style="aspect-ratio:16/9;overflow:hidden;background:var(--surface-soft);display:flex;align-items:center;justify-content:center;">
          ${r.card_svg ? `<img src="${r.card_svg}" alt="${r.name}" loading="lazy" style="width:100%;height:100%;object-fit:contain;background:#ffffff;display:block;">` : `<span style="font-size:3.2rem;">🥗</span>`}
        </div>
        <div class="entry-body">
          <div class="entry-title-row">
            <div class="entry-name">${r.name}</div>
          </div>
          <div class="entry-pinyin">🍽️ ${r.season} · ${r.age_label}+</div>
          <div class="entry-snippet">${r.ingredients.join("、")}</div>
          <div class="entry-tags">
            <span class="mini-tag">${r.season}</span>
            <span class="mini-tag">${r.age_label}+</span>
            ${profile.recipe_done[r.id] ? '<span class="mini-tag" style="background:var(--amber-soft);color:var(--amber);">✓ 完成</span>' : ""}
          </div>
        </div>
        ${profile.recipe_done[r.id] ? '<span class="stamp-badge">⭐ 已完成</span>' : ""}
      </button>`)
      .join("");
    grid.querySelectorAll(".entry-card").forEach((card) => {
      card.addEventListener("click", () => {
        const r = RECIPES.find((x) => x.id === card.dataset.rid);
        if (!r) return;
        openDetail({ kind: "recipe", item: r });
      });
    });
    const countEl = document.getElementById("recipe-count");
    if (countEl) countEl.textContent = `共 ${list.length} 道食谱 · 已完成 ${Object.keys(profile.recipe_done).length} 道`;
  }

  // ---------- Print Center ----------
  let printMode = "heroes";
  function renderPrintSheet() {
    const wrap = document.getElementById("print-preview");
    if (!wrap) return;
    let html = '<div class="print-sheet">';
    if (printMode === "heroes") {
      html += `<div class="print-title">12 位城市安静的守护者迷你闪卡</div>`;
      html += `<div class="print-sub">和爸爸妈妈一起玩「闪卡猜人物」：「他是谁？为什么他的工作最重要？」</div>`;
      html += `<div class="flash-grid">`;
      OCCUPATIONS.slice(0, 12).forEach((o) => {
        html += `<div class="flash-card">
          <div style="background:var(--accent);color:#fff;padding:0.45rem;border-radius:8px;font-weight:800;text-align:center;margin-bottom:0.4rem;font-size:0.85rem;">${o.emoji} ${o.name}</div>
          <div style="text-align:center;font-size:0.72rem;color:var(--muted);padding-bottom:0.2rem;">${o.category}</div>
        </div>`;
      });
      html += `</div>`;
    } else if (printMode === "bingo") {
      const cells = BUILDINGS.slice(0, 9);
      html += `<div class="print-title">3×3 社区 Bingo 挑战卡</div>`;
      html += `<div class="print-sub">和爸爸妈妈玩社区环游：在每周走过的地方贴一张 Bunny 贴纸！</div>`;
      html += `<div class="bingo-grid">`;
      cells.forEach((b) => {
        html += `<div class="bingo-cell">
          <img src="${b.photo}" alt="${b.name}">
          <strong>${b.name}</strong>
          <span>${b.category}</span>
        </div>`;
      });
      html += `</div>`;
    } else {
      html += `<div class="print-title">🪙 玩具纸币切割卡（帮助小小商店找零）</div>`;
      html += `<div class="print-sub">用剪刀沿虚线剪下，让孩子练习一对一兑换与找零！</div>`;
      html += `<div class="bingo-grid" style="grid-template-columns:repeat(3,1fr);">`;
      for (let i = 0; i < 15; i++) {
        const amt = ["1 元", "1 元", "1 元", "5 元", "5 元", "5 元", "10 元", "10 元"][i % 8];
        const icon = ["💵", "💵", "💵", "💴", "💴", "💴", "💷", "💷"][i % 8];
        html += `<div class="bingo-cell" style="border-style:dashed;">
          <div style="font-size:2.4rem;text-align:center;">${icon}</div>
          <div style="text-align:center;font-weight:800;font-size:1rem;color:var(--accent);">${amt}</div>
          <div style="text-align:center;font-size:0.72rem;color:var(--muted);padding-top:0.2rem;">玩具纸钞 · 不是真钱</div>
        </div>`;
      }
      html += `</div>`;
    }
    html += `<div class="print-footer">想想的城市生活大百科 · A4 打印 · 每周一件亲子小事</div>`;
    html += `</div>`;
    wrap.innerHTML = html;
  }

  document.querySelectorAll("[data-print-mode]").forEach((btn) => {
    btn.addEventListener("click", () => {
      printMode = btn.dataset.printMode;
      document.querySelectorAll("[data-print-mode]").forEach((b) => b.classList.toggle("active", b === btn));
      renderPrintSheet();
    });
  });
  document.getElementById("btn-do-print")?.addEventListener("click", () => {
    renderPrintSheet();
    setTimeout(() => window.print(), 350);
  });

  // ---------- Eye reminder ----------
  let eyeTimer = null;
  function startEyeReminder() {
    if (eyeTimer) clearInterval(eyeTimer);
    eyeTimer = setInterval(() => {
      let el = document.querySelector(".xx-eye-banner");
      if (!el) {
        el = document.createElement("div");
        el.className = "xx-eye-banner";
        document.body.appendChild(el);
      }
      el.innerHTML = `
        <div>🌇 已经一起了解城市 15 分钟啦，现在陪想想走到窗边远眺 20 秒、喝一杯温水！</div>
        <button class="pill-btn" type="button" id="btn-eye-ok">好嘞，去玩一会</button>`;
      document.getElementById("btn-eye-ok").addEventListener("click", () => { el.remove(); });
      el.style.display = "flex";
      setTimeout(() => { el.style.display = "none"; }, 60_000);
    }, 15 * 60 * 1000);
  }

  // ---------- Wiring ----------
  document.getElementById("btn-night")?.addEventListener("click", cycleTheme);
  document.getElementById("btn-font-size")?.addEventListener("click", cycleFont);
  document.getElementById("btn-sfx")?.addEventListener("click", () => {
    profile.sfx_enabled = !profile.sfx_enabled;
    saveProfile();
    announce(profile.sfx_enabled ? "🔔 音效已开启" : "🔕 音效已关闭");
  });
  document.getElementById("btn-random")?.addEventListener("click", () => {
    const pick = OCCUPATIONS[Math.floor(Math.random() * OCCUPATIONS.length)];
    openDetail({ kind: "occupation", item: pick });
  });
  document.getElementById("btn-reset-filter")?.addEventListener("click", () => {
    filterState = { q: "", category: "all" };
    document.getElementById("search-input").value = "";
    renderCategoryChips();
    renderBuildings();
  });
  document.getElementById("search-input")?.addEventListener("input", (e) => {
    filterState.q = e.target.value;
    renderBuildings();
  });
  agePills.forEach((btn) => {
    btn.addEventListener("click", () => {
      profile.age_band = btn.dataset.age;
      saveProfile();
      agePills.forEach((b) => b.classList.toggle("active", b === btn));
      renderBuildings();
    });
  });
  document.getElementById("btn-close-modal")?.addEventListener("click", closeModal);
  document.getElementById("detail-modal")?.addEventListener("click", (e) => {
    if (e.target.id === "detail-modal") closeModal();
  });
  document.getElementById("btn-stop-speak")?.addEventListener("click", stopSpeak);

  // Hero category filter buttons
  document.querySelectorAll("[data-hero-cat]").forEach((btn) => {
    btn.addEventListener("click", () => {
      heroCat = btn.dataset.heroCat;
      document.querySelectorAll("[data-hero-cat]").forEach((b) => b.classList.toggle("active", b === btn));
      renderHeroes();
    });
  });

  // Recipe season filter buttons
  document.querySelectorAll("[data-recipe-season]").forEach((btn) => {
    btn.addEventListener("click", () => {
      recipeSeason = btn.dataset.recipeSeason;
      document.querySelectorAll("[data-recipe-season]").forEach((b) => b.classList.toggle("active", b === btn));
      renderRecipes();
    });
  });

  // ---------- TAB 2B: K1-K3 Daily Habits, Social Principles & Safety ----------
  const HABITS = [
    { id: "brush", icon: "🪥", title: "早晚洗脸刷牙", sub: "小班起 · 牙齿亮晶晶" },
    { id: "wipe", icon: "🧻", title: "自己会擦屁屁", sub: "小班起 · 独立上厕所" },
    { id: "dress", icon: "👕", title: "自己穿脱衣服", sub: "小班起 · 小手真能干" },
    { id: "tidy", icon: "🧸", title: "收拾整理玩具", sub: "小班起 · 玩完送回家" },
    { id: "swim", icon: "🏊", title: "运动放电打卡", sub: "游泳2次/周 · 跳绳/轮滑" },
  ];
  const SAFETY_SCENARIOS = [
    { tag: "🔥 安全规范", q: "在公园看到别人留下的打火机，或池塘边水清清的，想想应该怎么做？", opts: ["不玩火、不独自靠近深水，立刻告诉爸爸妈妈", "偷偷按一下打火机看看火苗", "自己蹲到池塘最边上捞小鱼"], ans: 0, tip: "牢记安全红线：不玩水、不玩火，遇到危险物件立刻远离并告诉大人！" },
    { tag: "🚫 防走失安全", q: "游乐场里一位不认识的叔叔笑着说「阿姨给你买草莓冰淇淋，跟我去门口找妈妈」，怎么回答？", opts: ["「我不跟陌生人走！」大声拒绝并退回人多的地方找穿制服工作人员", "他看起来很亲切，先拿一根冰淇淋", "跟他走到门口看看妈妈在不在"], ans: 0, tip: "真勇敢！任何时候都不跟陌生人走、不吃陌生人给的零食。" },
    { tag: "📞 安全记忆", q: "万一在超市和妈妈走散了，向穿制服的服务台阿姨求助时，最关键要说出什么？", opts: ["清楚报出家庭住址和爸爸的手机号，留在原地等爸妈", "一边哭一边自己跑出超市满大街找", "什么都不说躲进试衣间里"], ans: 0, tip: "大班前把家庭住址和爸爸手机号编成顺口溜背熟，遇事冷静最安全！" },
    { tag: "🤝 社交原则", q: "滑梯排队时，有个小朋友故意推了更小的宝宝，想想应该怎么做？", opts: ["尊老爱幼绝不欺负弱小，扶起小宝宝并提醒大家排队，必要时叫老师", "觉得好玩也跟着一起推", "假装没看见，自己抢到最前面"], ans: 0, tip: "尊老爱幼、不欺凌弱小，是闪闪发光的好品格！" },
    { tag: "💛 自我保护", q: "在幼儿园或外面，如果有人弄疼了想想、或者说了让想想心里非常委屈害怕的话，但威胁「不许告诉爸妈」，怎么办？", opts: ["绝对不替坏秘密保密！第一时间原原本本告诉爸爸妈妈", "因为害怕被说告状，忍在心里不说", "自己偷偷躲被窝里哭"], ans: 0, tip: "记牢家庭约定：无论受到任何委屈或伤害，第一时间告诉爸爸妈妈，爸妈永远站在你这边！" },
    { tag: "🌷 真诚善良", q: "不小心把好朋友最喜欢的彩笔弄断了，想想怎么做最真诚？", opts: ["真诚说「对不起，我不是故意的」，一起修好或用自己的彩笔分享", "偷偷藏起来假装不知道", "推给旁边的小朋友说是他弄断的"], ans: 0, tip: "犯错敢承认、待人真诚善良，大家都会更喜欢和想想做朋友！" },
  ];

  const habitTodayKey = new Date().toISOString().slice(0, 10);
  const HABIT_KEY = "xx_city_habits_v1";
  const SAFE_CARD_KEY = "xx_city_safe_card_v1";
  let safetyIdx = 0;
  let safetySolved = false;
  let safeMasked = false;

  function loadHabits() {
    try {
      const raw = JSON.parse(localStorage.getItem(HABIT_KEY) || "{}");
      return raw.date === habitTodayKey && Array.isArray(raw.done) ? raw.done : [];
    } catch { return []; }
  }
  function saveHabits(done) {
    try { localStorage.setItem(HABIT_KEY, JSON.stringify({ date: habitTodayKey, done })); } catch {}
  }
  function renderHabits() {
    const box = document.getElementById("habit-checklist");
    const sum = document.getElementById("habit-summary");
    if (!box) return;
    const done = loadHabits();
    box.innerHTML = HABITS.map((h) => {
      const isDone = done.includes(h.id);
      return `<button type="button" class="habit-btn${isDone ? " done" : ""}" data-hid="${h.id}">
        <span>${isDone ? "✅" : h.icon} ${h.title}</span>
        <small>${h.sub}</small>
      </button>`;
    }).join("");
    box.querySelectorAll("[data-hid]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const cur = loadHabits();
        const id = btn.dataset.hid;
        const idx = cur.indexOf(id);
        if (idx === -1) cur.push(id); else cur.splice(idx, 1);
        saveHabits(cur);
        renderHabits();
      });
    });
    if (sum) {
      sum.textContent = `⭐ 今日已点亮 ${done.length} / ${HABITS.length} 颗生活自理与运动小星星${done.length === HABITS.length ? " — 今日全满星大满贯！" : ""}`;
    }
  }

  function renderSafetyRound() {
    const qEl = document.getElementById("safety-question");
    const oEl = document.getElementById("safety-options");
    const fEl = document.getElementById("safety-feedback");
    const pEl = document.getElementById("safety-progress");
    if (!qEl || !oEl) return;
    safetySolved = false;
    const item = SAFETY_SCENARIOS[safetyIdx % SAFETY_SCENARIOS.length];
    if (pEl) pEl.textContent = `第 ${(safetyIdx % SAFETY_SCENARIOS.length) + 1} / ${SAFETY_SCENARIOS.length} 关 · ${item.tag}`;
    qEl.innerHTML = `<strong>${item.tag}：</strong>${item.q}`;
    if (fEl) fEl.textContent = "";
    oEl.innerHTML = "";
    const order = item.opts.map((t, i) => ({ t, ok: i === item.ans })).sort(() => Math.random() - 0.5);
    order.forEach((o) => {
      const b = document.createElement("button");
      b.type = "button";
      b.className = "game-opt";
      b.textContent = o.t;
      b.addEventListener("click", () => {
        if (safetySolved) return;
        if (o.ok) {
          safetySolved = true;
          b.classList.add("correct");
          if (fEl) fEl.textContent = "🎉 答对啦！" + item.tip;
          playVoiceClip(`safe_${safetyIdx % SAFETY_SCENARIOS.length}`);
        } else {
          b.classList.add("wrong");
          if (fEl) fEl.textContent = "💡 再想一想，哪一种做法更能保护自己和小伙伴？";
          playVoiceClip("try_again");
        }
      });
      oEl.appendChild(b);
    });
  }

  function renderSafeCard() {
    const addrIn = document.getElementById("safe-addr-input");
    const phoneIn = document.getElementById("safe-phone-input");
    const prev = document.getElementById("safe-card-preview");
    if (!prev) return;
    let saved = { addr: "", phone: "" };
    try { saved = JSON.parse(localStorage.getItem(SAFE_CARD_KEY) || '{"addr":"","phone":""}'); } catch {}
    if (addrIn && !addrIn.value && saved.addr) addrIn.value = saved.addr;
    if (phoneIn && !phoneIn.value && saved.phone) phoneIn.value = saved.phone;
    const addrShow = saved.addr ? (safeMasked ? "🙈 请想想大声背出家庭住址！" : saved.addr) : "（还没填写，填好后仅存自家本机）";
    const phoneShow = saved.phone ? (safeMasked ? "🙈 请想想大声背出爸爸手机号！" : saved.phone) : "（还没填写，大班前练熟更安心）";
    prev.innerHTML = `<div><strong>🏠 家庭住址：</strong>${addrShow}</div><div style="margin-top:0.35rem;"><strong>📱 爸爸手机号：</strong>${phoneShow}</div>`;
  }

  document.getElementById("btn-safety-next")?.addEventListener("click", () => {
    safetyIdx += 1;
    renderSafetyRound();
  });
  document.getElementById("btn-safe-save")?.addEventListener("click", () => {
    const addr = (document.getElementById("safe-addr-input")?.value || "").trim();
    const phone = (document.getElementById("safe-phone-input")?.value || "").trim();
    try { localStorage.setItem(SAFE_CARD_KEY, JSON.stringify({ addr, phone })); } catch {}
    safeMasked = false;
    renderSafeCard();
  });
  document.getElementById("btn-safe-mask")?.addEventListener("click", () => {
    safeMasked = !safeMasked;
    const btn = document.getElementById("btn-safe-mask");
    if (btn) btn.textContent = safeMasked ? "👀 翻开核对答案" : "🙈 遮起来考一考";
    renderSafeCard();
  });

  // ---------- Boot ----------
  applyTheme();
  renderCategoryChips();
  renderBuildings();
  renderTonightStrip();
  renderHeroes();
  renderHabits();
  renderSafetyRound();
  renderSafeCard();
  newQuizRound();
  newShopRound();
  renderRainbow();
  renderRecipes();
  renderPrintSheet();
  if (window.XXCore) {
    window.XXCore.startEyeTimer({
      pillContainer: document.querySelector(".topbar-actions"),
      tip: "抱想想走到窗边远眺 20 秒、喝一杯温水，或去厨房一起做道零明火亲子小食谱吧。",
    });
    window.XXCore.initKidMode({ container: document.querySelector(".topbar-actions") });
    window.XXCore.initMinimalChrome({ slug: "city-life", primaryTabs: ["map", "shop", "rainbow", "safety"] });
    const dl = window.XXCore.parseDeepLink();
    if (dl.tab && document.querySelector(`.tab-btn[data-tab="${dl.tab}"]`)) {
      activateTab(dl.tab);
    }
  } else {
    startEyeReminder();
  }

  if ("serviceWorker" in navigator && location.protocol.startsWith("http")) {
    navigator.serviceWorker.register("./sw.js").catch(() => {});
  }
})();
