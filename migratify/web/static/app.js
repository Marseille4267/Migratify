"use strict";

const STRINGS = {
  ru: {
    tab_dash: "Обзор", tab_migrate: "Перенос", tab_batch: "Папка", tab_fix: "Ошибки", tab_settings: "Настройки",
    conn_yes: "Подключено", conn_no: "Не подключено", conn_wait: "Подключаюсь…",
    btn_start: "Старт", btn_stop: "Стоп", stopping: "Останавливаю…",
    dash_title: "Обзор", dash_sub: "Как идёт твой перенос",
    stat_mig: "Перенесено", stat_fail: "Не найдено", stat_tot: "Всего в CSV",
    log_title: "Журнал", log_empty: "Пока тихо. Выбери CSV на вкладке «Перенос».",
    pl_title: "Твои плейлисты", pl_empty: "У тебя пока нет плейлистов.", pl_login: "Подключи аккаунт, чтобы увидеть плейлисты.",
    auth_title: "Аккаунт YouTube Music",
    auth_desc: "Вставь запрос cURL (bash) из браузера.", auth_connected: "Подключено: {name}",
    auth_howto: "Где взять cURL?",
    auth_step1: "Открой music.youtube.com и войди в аккаунт.",
    auth_step2: "Нажми F12, открой вкладку Network (Сеть).",
    auth_step3: "Введи browse в фильтре и обнови страницу.",
    auth_step4: "Правой кнопкой по запросу → Copy → Copy as cURL (bash).",
    auth_ph: "curl 'https://music.youtube.com/youtubei/v1/browse…'",
    btn_auth: "Подключить", btn_change: "Сменить", auth_checking: "Проверяю…",
    csv_none: "CSV не выбран", csv_hint: "Перетащи файл сюда. Выгрузка из Spotify: exportify.net",
    csv_count: "Треков: {count}", btn_browse: "Выбрать CSV",
    opt_smart: "Умный поиск", opt_smart_hint: "Сверяет артиста и длину, сомнительное откладывает",
    opt_rev: "Обратный порядок", opt_rev_hint: "Выключено: порядок будет как в файле",
    opt_dry: "Пробный прогон", opt_dry_hint: "Только поиск, в аккаунте ничего не меняется",
    dest_title: "Куда переносим", dest_like: "Понравившиеся", dest_new: "Новый плейлист", dest_exist: "Мой плейлист",
    playlist_ph: "Название плейлиста (пусто — как у файла)", playlist_choose: "Выбери плейлист…",
    batch_title: "Перенос папки", batch_sub: "Положи CSV в папку csv_batch: каждый файл станет плейлистом.",
    btn_batch_open: "Открыть папку", btn_refresh: "Обновить", batch_none: "В папке пока нет CSV-файлов.",
    batch_log_empty: "Здесь появится ход переноса. Нажми «Старт».", unreadable: "не читается",
    fix_title: "Ненайденные треки", fix_sub: "Выбери правильный вариант вручную.",
    btn_fix_load: "Обновить список", fix_none: "Всё чисто, разбирать нечего.",
    btn_find: "Найти", btn_drop: "Убрать", btn_pick: "Выбрать", searching: "Ищу…", nothing: "Ничего не нашлось.",
    "not sure": "нет уверенности", "not found": "не найдено",
    set_title: "Настройки", set_sub: "Под себя", set_lang: "Язык", set_theme: "Тема",
    theme_dark: "Тёмная", theme_light: "Светлая", set_bg: "Свой фон",
    btn_load_bg: "Выбрать картинку", btn_clear_bg: "Убрать фон", set_reset: "Сброс",
    btn_reset_prog: "Сбросить прогресс", btn_reset_auth: "Выйти из аккаунта", btn_reset_hist: "Очистить историю",
    confirm_progress: "Очистить журнал и список ненайденных треков?",
    confirm_auth: "Выйти из YouTube Music и удалить сохранённую сессию?",
    confirm_history: "Забыть, что уже перенесено? Эти треки можно будет добавить ещё раз.",
    btn_cancel: "Отмена", btn_yes: "Да",
    closed_title: "Migratify закрыт", closed_text: "Это окно можно закрыть.",
    eta: "осталось {time}",
    auth_ok: "Вошли как {name}", signed_out: "Вышли из аккаунта", csv_loaded: "Загружен {name}, треков: {count}",
    batch_file: "Файл {name}, треков: {count}", playlist_created: "Создан плейлист «{name}»",
    playlist_continued: "Продолжаю плейлист «{name}»", playlists_failed: "Не удалось получить список плейлистов",
    summary: "Готово {processed}/{total}: добавлено {added}, уже были {skipped}, не найдено {review}, ошибок {errors}",
    summary_dry: "Пробный прогон {processed}/{total}: найдено {found}, сомнительных {review}, ошибок {errors}",
    dry_report: "Отчёт: {path}", failed_saved: "Список ненайденных: {path}",
    progress_reset: "Прогресс сброшен", history_cleared: "История очищена",
    state_damaged: "Файл прогресса был повреждён и сохранён как {path}",
    stopped_user: "Остановлено. Нажми «Старт», чтобы продолжить.",
    stopped_session: "Сессия истекла. Подключи аккаунт заново и нажми «Старт».",
    stopped_blocked: "YouTube Music ограничил аккаунт. Подожди несколько часов.",
    stopped_offline: "Пропала связь с YouTube Music.",
    stopped_errors: "Слишком много ошибок подряд. {detail}",
    auth_saved_expired: "Сохранённая сессия истекла. Подключи аккаунт заново.",
    auth_rejected: "YouTube Music не принял эту сессию. Скопируй свежий запрос.",
    auth_offline: "Нет связи с YouTube Music. Проверь интернет или VPN.",
    auth_empty: "Поле пустое: вставь сюда cURL.", auth_url: "Это ссылка, а нужен Copy as cURL (bash).",
    auth_powershell: "Это вариант для PowerShell. Нужен Copy as cURL (bash).",
    auth_fetch: "Это вариант fetch, в нём нет cookie. Нужен Copy as cURL (bash).",
    auth_no_headers: "Не вижу заголовков запроса. Нужен Copy as cURL (bash).",
    auth_no_cookie: "В этом запросе нет cookie. Скопируй запрос browse.",
    auth_not_logged_in: "Сначала войди в YouTube Music, потом копируй запрос.",
    csv_empty: "Файл пустой.", csv_no_columns: "Не нахожу колонку с названием трека. Есть: {detail}",
    csv_no_tracks: "В файле нет треков.", err_auth_first: "Сначала подключи аккаунт.",
    err_csv_first: "Сначала выбери CSV-файл.", err_pick_playlist: "Выбери плейлист из списка.",
    batch_empty: "В папке csv_batch нет подходящих CSV.", busy: "Дождись конца переноса или нажми «Стоп».",
    bad_image: "Подойдёт картинка PNG, JPG или WebP.", too_big: "Файл слишком большой.",
    review_gone: "Этот трек уже убран из списка.", internal: "Что-то пошло не так. {detail}",
    offline_app: "Нет связи с программой.",
  },
  en: {
    tab_dash: "Dashboard", tab_migrate: "Migrate", tab_batch: "Batch", tab_fix: "Fix errors", tab_settings: "Settings",
    conn_yes: "Connected", conn_no: "Disconnected", conn_wait: "Connecting…",
    btn_start: "Start", btn_stop: "Stop", stopping: "Stopping…",
    dash_title: "Dashboard", dash_sub: "Overview of your migration progress",
    stat_mig: "Migrated", stat_fail: "Not matched", stat_tot: "Total in CSV",
    log_title: "Activity log", log_empty: "All quiet. Pick a CSV on the Migrate tab.",
    pl_title: "Your playlists", pl_empty: "You have no playlists yet.", pl_login: "Connect your account to see playlists.",
    auth_title: "YouTube Music account",
    auth_desc: "Paste a cURL (bash) request from your browser.", auth_connected: "Connected: {name}",
    auth_howto: "Where do I get the cURL?",
    auth_step1: "Open music.youtube.com and log in.",
    auth_step2: "Press F12 and open the Network tab.",
    auth_step3: "Type browse in the filter and reload the page.",
    auth_step4: "Right-click a request → Copy → Copy as cURL (bash).",
    auth_ph: "curl 'https://music.youtube.com/youtubei/v1/browse…'",
    btn_auth: "Link account", btn_change: "Change", auth_checking: "Checking…",
    csv_none: "No CSV selected", csv_hint: "Drop a file here. Spotify export: exportify.net",
    csv_count: "Tracks: {count}", btn_browse: "Browse CSV",
    opt_smart: "Smart search", opt_smart_hint: "Checks artist and length, sets doubtful ones aside",
    opt_rev: "Reverse order", opt_rev_hint: "Off: the same order as in the file",
    opt_dry: "Dry run", opt_dry_hint: "Search only, nothing in your account changes",
    dest_title: "Destination", dest_like: "Liked Songs", dest_new: "New playlist", dest_exist: "My playlist",
    playlist_ph: "Playlist name (empty: the file name)", playlist_choose: "Choose a playlist…",
    batch_title: "Batch migration", batch_sub: "Drop CSVs into csv_batch: each file becomes a playlist.",
    btn_batch_open: "Open folder", btn_refresh: "Refresh", batch_none: "No CSV files in the folder yet.",
    batch_log_empty: "Progress shows up here. Press Start.", unreadable: "unreadable",
    fix_title: "Fix failed songs", fix_sub: "Pick the correct track yourself.",
    btn_fix_load: "Reload list", fix_none: "All clear, nothing to fix.",
    btn_find: "Find", btn_drop: "Remove", btn_pick: "Pick", searching: "Searching…", nothing: "Nothing found.",
    "not sure": "not sure", "not found": "not found",
    set_title: "Settings", set_sub: "Make it yours", set_lang: "Language", set_theme: "Theme",
    theme_dark: "Dark", theme_light: "Light", set_bg: "Custom background",
    btn_load_bg: "Choose a picture", btn_clear_bg: "Remove background", set_reset: "Reset data",
    btn_reset_prog: "Reset progress", btn_reset_auth: "Sign out", btn_reset_hist: "Clear history",
    confirm_progress: "Clear the log and the list of unmatched tracks?",
    confirm_auth: "Sign out of YouTube Music and delete the saved session?",
    confirm_history: "Forget what was migrated? Those tracks can then be added again.",
    btn_cancel: "Cancel", btn_yes: "Yes",
    closed_title: "Migratify is closed", closed_text: "You can close this window.",
    eta: "{time} left",
    auth_ok: "Signed in as {name}", signed_out: "Signed out", csv_loaded: "Loaded {name}: {count} tracks",
    batch_file: "File {name}: {count} tracks", playlist_created: "Playlist “{name}” created",
    playlist_continued: "Continuing playlist “{name}”", playlists_failed: "Could not load your playlists",
    summary: "Done {processed}/{total}: added {added}, already there {skipped}, not matched {review}, errors {errors}",
    summary_dry: "Dry run {processed}/{total}: found {found}, doubtful {review}, errors {errors}",
    dry_report: "Report: {path}", failed_saved: "Unmatched tracks: {path}",
    progress_reset: "Progress reset", history_cleared: "History cleared",
    state_damaged: "The progress file was damaged and saved as {path}",
    stopped_user: "Stopped. Press Start to continue.",
    stopped_session: "The session expired. Link the account again and press Start.",
    stopped_blocked: "YouTube Music is limiting the account. Wait a few hours.",
    stopped_offline: "Lost the connection to YouTube Music.",
    stopped_errors: "Too many errors in a row. {detail}",
    auth_saved_expired: "The saved session expired. Link the account again.",
    auth_rejected: "YouTube Music did not accept this session. Copy a fresh request.",
    auth_offline: "Cannot reach YouTube Music. Check your connection or VPN.",
    auth_empty: "The field is empty: paste the cURL here.", auth_url: "That is a link; use Copy as cURL (bash).",
    auth_powershell: "That is the PowerShell variant. Use Copy as cURL (bash).",
    auth_fetch: "That is the fetch variant, it has no cookies. Use Copy as cURL (bash).",
    auth_no_headers: "No request headers found. Use Copy as cURL (bash).",
    auth_no_cookie: "This request has no cookies. Copy a browse request.",
    auth_not_logged_in: "Log in to YouTube Music first, then copy the request.",
    csv_empty: "The file is empty.", csv_no_columns: "No track title column. Columns: {detail}",
    csv_no_tracks: "No tracks in the file.", err_auth_first: "Link your account first.",
    err_csv_first: "Choose a CSV file first.", err_pick_playlist: "Choose a playlist from the list.",
    batch_empty: "No usable CSV files in csv_batch.", busy: "Wait for the migration to end, or press Stop.",
    bad_image: "Use a PNG, JPG or WebP picture.", too_big: "The file is too large.",
    review_gone: "This track is already off the list.", internal: "Something went wrong. {detail}",
    offline_app: "No connection to the program.",
  },
};

const $ = (selector) => document.querySelector(selector);
const $$ = (selector) => [...document.querySelectorAll(selector)];
const key = new URLSearchParams(location.hash.slice(1)).get("k") || "";

let state = null;
let lang = navigator.language.startsWith("ru") ? "ru" : "en";
let tab = "dashboard";
let shownBackground = 0;
let changingAccount = false;
let rendered = {};  // what each list was last drawn from
let reviewItems = null;
let wasRunning = false;

function t(name, params = {}) {
  const text = STRINGS[lang][name] ?? name;
  return text.replace(/\{(\w+)\}/g, (_, field) => params[field] ?? "").trim();
}

/** Build an element; text always goes in as text, never as HTML. */
function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

function button(className, label, onClick) {
  const node = el("button", className, label);
  node.addEventListener("click", onClick);
  return node;
}

function toast(message, bad = false) {
  const node = el("div", bad ? "toast bad" : "toast", message);
  $("#toasts").append(node);
  while ($("#toasts").children.length > 3) $("#toasts").firstChild.remove();
  setTimeout(() => node.remove(), 5000);
}

/** Call the program. Returns {ok, data, error}; failures are shown as toasts. */
async function api(name, body = {}, { quiet = false, headers = {} } = {}) {
  let reply;
  try {
    const raw = body instanceof Blob;
    const response = await fetch(`/api/${name}`, {
      method: "POST",
      headers: { "X-Migratify-Key": key, ...headers },
      body: raw ? body : JSON.stringify(body),
    });
    reply = await response.json();
  } catch {
    reply = { ok: false, error: "offline_app" };
  }
  if (!reply.ok && !quiet) toast(t(reply.error, { detail: reply.detail }), true);
  return reply;
}

// ── tabs ────────────────────────────────────────────────────
function showTab(name) {
  tab = name;
  $$(".tab").forEach((b) => b.classList.toggle("active", b.dataset.tab === name));
  $$(".page").forEach((p) => p.classList.toggle("active", p.id === `page-${name}`));
  $("main").scrollTop = 0;
  $$(".log").forEach((box) => { box.scrollTop = box.scrollHeight; });  // latest entries
  if (name === "fix") loadReview();
  if (name === "batch") api("refreshBatch", {}, { quiet: true });
  renderActionBar();
}
$$(".tab").forEach((b) => {
  b.addEventListener("click", () => showTab(b.dataset.tab));
});

// ── rendering ───────────────────────────────────────────────
function translatePage() {
  document.documentElement.lang = lang;
  $$("[data-i18n]").forEach((node) => { node.textContent = t(node.dataset.i18n); });
  $$("[data-i18n-ph]").forEach((node) => { node.placeholder = t(node.dataset.i18nPh); });
  $$(".tab").forEach((b) => { b.title = t(b.querySelector("span").dataset.i18n); });
  rendered = {};
  if (reviewItems) drawReview();
}

/** True when the data behind a list changed since it was last drawn. */
function changed(name, data) {
  const signature = JSON.stringify(data);
  if (rendered[name] === signature) return false;
  rendered[name] = signature;
  return true;
}

function entryNode(entry) {
  const node = el("div", `entry ${entry.kind}`);
  const text = el("div", "text");
  if (entry.code) {
    text.textContent = t(entry.code, entry.params);
  } else {
    text.textContent = entry.text;
    const same = entry.match.toLowerCase() === entry.text.toLowerCase();
    const detail = entry.match && !same ? `→ ${entry.match}` : "";
    const reason = entry.params.reason ? t(entry.params.reason) : "";
    const note = entry.kind === "added" || entry.kind === "found" ? detail : [reason, detail].filter(Boolean).join(" · ");
    if (note) text.append(el("small", "", note));
  }
  node.append(el("span", "dot"), text);
  return node;
}

function drawLog(box) {
  const stick = box.scrollHeight - box.scrollTop - box.clientHeight < 40;
  const entries = state.log;
  box.replaceChildren(...(entries.length ? entries.map(entryNode) : [el("div", "empty", t(box.dataset.empty))]));
  if (stick) box.scrollTop = box.scrollHeight;
}

function drawPlaylists() {
  const box = $("#playlists");
  if (!state.connected) box.replaceChildren(el("div", "empty", t("pl_login")));
  else if (!state.playlists.length) box.replaceChildren(el("div", "empty", t("pl_empty")));
  else {
    box.replaceChildren(...state.playlists.map((p) => {
      const row = el("div", "playlist");
      row.append(el("span", "", p.title), el("span", "", p.count ? t("csv_count", { count: p.count }) : ""));
      return row;
    }));
  }
  const pick = $("#playlist-pick");
  const chosen = pick.value;
  const first = el("option", "", t("playlist_choose"));
  first.value = "";
  pick.replaceChildren(first, ...state.playlists.map((p) => {
    const option = el("option", "", p.title);
    option.value = p.id;
    return option;
  }));
  pick.value = state.playlists.some((p) => p.id === chosen) ? chosen : "";
}

function formatDuration(seconds) {
  if (!seconds) return "";
  return `${Math.floor(seconds / 60)}:${String(seconds % 60).padStart(2, "0")}`;
}

function renderActionBar() {
  if (!state) return;
  const job = state.job;
  $("#actionbar").hidden = !job.running && (tab === "dashboard" || tab === "settings");
  $("#start").hidden = job.running;
  $("#stop").hidden = !job.running;
  $("#stop").disabled = job.stopping;
  $("#stop span").textContent = t(job.stopping ? "stopping" : "btn_stop");

  const ratio = job.total ? job.done / job.total : 0;
  $("#prog-fill").style.width = `${ratio * 100}%`;
  const last = [...state.log].reverse().find((e) => !e.code);
  $("#prog-label").textContent = job.running && last ? last.text : "";
  let side = job.total && (job.running || job.done) ? `${job.done} / ${job.total} · ${Math.floor(ratio * 100)}%` : "";
  if (job.running && job.done > 2 && job.elapsed > 0) {
    const left = Math.round((job.elapsed / job.done) * (job.total - job.done));
    side += ` · ${t("eta", { time: formatDuration(left) || "0:00" })}`;
  }
  $("#prog-side").textContent = side;
}

async function updateBackground(version) {
  if (version === shownBackground) return;
  shownBackground = version;
  if (!version) {
    document.body.classList.remove("has-bg");
    return;
  }
  const response = await fetch("/api/background", { headers: { "X-Migratify-Key": key } });
  if (!response.ok) return;
  const url = URL.createObjectURL(await response.blob());
  document.body.style.setProperty("--bg-image", `url("${url}")`);
  document.body.classList.add("has-bg");
}

function render() {
  const wanted = state.lang || lang;
  if (wanted !== lang || !rendered.page) {
    lang = wanted;
    translatePage();
    rendered.page = true;
  }
  document.documentElement.dataset.theme = state.theme;
  updateBackground(state.background);
  $("#bg-clear").hidden = !state.background;
  $$("#lang button").forEach((b) => b.classList.toggle("active", b.dataset.value === lang));
  $$("#theme button").forEach((b) => b.classList.toggle("active", b.dataset.value === state.theme));

  const chip = $("#conn");
  chip.className = `chip ${state.connecting ? "wait" : state.connected ? "on" : ""}`;
  chip.querySelector("span").textContent = state.connecting ? t("conn_wait")
    : state.connected ? state.account || t("conn_yes") : t("conn_no");

  const showForm = !state.connected || changingAccount;
  $("#auth-form").hidden = !showForm;
  $("#auth-change").hidden = showForm;
  $("#auth-desc").textContent = state.connected ? t("auth_connected", { name: state.account }) : t("auth_desc");

  $("#csv-name").textContent = state.csv ? state.csv.name : t("csv_none");
  $("#csv-info").textContent = state.csv ? t("csv_count", { count: state.csv.count }) : t("csv_hint");

  $("#stat-migrated").textContent = state.stats.migrated;
  $("#stat-failed").textContent = state.stats.review;
  $("#stat-total").textContent = state.csv ? state.csv.count : "—";

  const lastId = state.log.length ? state.log[state.log.length - 1].id : 0;
  if (changed("log", [lang, lastId, state.log.length])) {
    drawLog($("#log-main"));
    drawLog($("#log-batch"));
  }
  if (changed("playlists", [lang, state.connected, state.playlists])) drawPlaylists();
  if (changed("batch", [lang, state.batch])) {
    const chips = state.batch.map((file) => {
      const node = el("div", "file-chip", file.name);
      node.append(el("b", "", file.count ?? t("unreadable")));
      return node;
    });
    $("#batch-files").replaceChildren(...(chips.length ? chips : [el("p", "", t("batch_none"))]));
  }

  const busy = state.job.running;
  ["#browse", "#link", "#batch-refresh", "#fix-load", "#reset-progress", "#sign-out", "#reset-history"]
    .forEach((id) => { $(id).disabled = busy; });
  if (wasRunning && !busy && tab === "fix") loadReview();
  wasRunning = busy;
  renderActionBar();
}

// ── account ─────────────────────────────────────────────────
$("#auth-change").addEventListener("click", () => {
  changingAccount = true;
  render();
  $("#curl").focus();
});

$("#link").addEventListener("click", async () => {
  const status = $("#auth-status");
  status.className = "hint";
  status.textContent = t("auth_checking");
  $("#link").disabled = true;
  const reply = await api("link", { text: $("#curl").value }, { quiet: true });
  $("#link").disabled = false;
  if (reply.ok) {
    $("#curl").value = "";  // session cookies should not stay on screen
    status.textContent = "";
    changingAccount = false;
    if (state) render();
  } else {
    status.className = "hint bad";
    status.textContent = t(reply.error, { detail: reply.detail });
  }
});

// ── files ───────────────────────────────────────────────────
async function sendCsv(file) {
  if (file) await api("csv", file, { headers: { "X-Filename": encodeURIComponent(file.name) } });
}
$("#browse").addEventListener("click", () => $("#file").click());
$("#file").addEventListener("change", (event) => {
  sendCsv(event.target.files[0]);
  event.target.value = "";
});

// Without this, a file dropped anywhere would replace the app with its contents.
window.addEventListener("dragover", (event) => {
  event.preventDefault();
  $("#drop").classList.add("over");
});
window.addEventListener("dragleave", (event) => {
  if (!event.relatedTarget) $("#drop").classList.remove("over");
});
window.addEventListener("drop", (event) => {
  event.preventDefault();
  $("#drop").classList.remove("over");
  const file = event.dataTransfer.files[0];
  if (file && file.name.toLowerCase().endsWith(".csv")) {
    showTab("migrate");
    sendCsv(file);
  }
});

// ── migration ───────────────────────────────────────────────
function syncDestination() {
  const value = $('input[name="dest"]:checked').value;
  $("#playlist-name").hidden = value !== "new";
  $("#playlist-pick").hidden = value !== "existing";
}
$$('input[name="dest"]').forEach((radio) => radio.addEventListener("change", syncDestination));

$("#start").addEventListener("click", async () => {
  $("#start").disabled = true;
  let reply;
  if (tab === "batch") {
    reply = await api("startBatch", { smart: $("#batch-smart").checked });
  } else {
    reply = await api("start", {
      destination: $('input[name="dest"]:checked').value,
      name: $("#playlist-name").value,
      playlistId: $("#playlist-pick").value,
      smart: $("#opt-smart").checked,
      reverse: $("#opt-reverse").checked,
      dryRun: $("#opt-dry").checked,
    });
  }
  $("#start").disabled = false;
  if (reply.error === "err_auth_first") {
    showTab("migrate");
    $("#curl").focus();
  }
});
$("#stop").addEventListener("click", () => api("stop"));

$("#batch-open").addEventListener("click", () => api("openBatchFolder"));
$("#batch-refresh").addEventListener("click", () => api("refreshBatch"));

// ── fix errors ──────────────────────────────────────────────
async function loadReview() {
  if (state && state.job.running) return;
  const reply = await api("review", {}, { quiet: true });
  if (reply.ok) {
    reviewItems = reply.data;
    drawReview();
  }
}

function drawReview() {
  const list = $("#fix-list");
  if (!reviewItems.length) {
    list.replaceChildren(el("div", "card empty", t("fix_none")));
    return;
  }
  list.replaceChildren(...reviewItems.map(reviewNode));
}

function reviewNode(item) {
  const card = el("div", "card fix");
  const head = el("div", "head");
  const about = el("div");
  const where = item.where === "liked" ? t("dest_like") : item.where;
  const label = [item.artists.join(", "), item.title].filter(Boolean).join(" - ");
  about.append(el("b", "", label),
    el("small", "", [formatDuration(item.duration), where, t(item.reason)].filter(Boolean).join(" · ")));
  const found = el("div", "candidates");
  const id = { destination: item.destination, key: item.key };
  const forget = () => {
    reviewItems = reviewItems.filter((other) => other !== item);
    drawReview();
  };

  const find = button("btn small primary", t("btn_find"), async () => {
    find.disabled = true;
    found.replaceChildren(el("span", "hint", t("searching")));
    const reply = await api("find", id);
    find.disabled = false;
    if (!reply.ok) return found.replaceChildren();
    if (!reply.data.length) return found.replaceChildren(el("span", "hint", t("nothing")));
    found.replaceChildren(...reply.data.map((c) => {
      const row = el("div", "candidate");
      const pick = button("btn small", t("btn_pick"), async () => {
        pick.disabled = true;
        if ((await api("pick", { ...id, videoId: c.videoId })).ok) forget();
        else pick.disabled = false;
      });
      row.append(el("span", "", `${c.artists.join(", ")} - ${c.title}`), el("time", "", formatDuration(c.duration)), pick);
      return row;
    }));
  });
  const drop = button("btn small ghost", t("btn_drop"), async () => {
    if ((await api("drop", id)).ok) forget();
  });

  head.append(about, find, drop);
  card.append(head, found);
  return card;
}
$("#fix-load").addEventListener("click", loadReview);

// ── settings ────────────────────────────────────────────────
$$("#lang button").forEach((b) => b.addEventListener("click", () => api("settings", { lang: b.dataset.value })));
$$("#theme button").forEach((b) => b.addEventListener("click", () => api("settings", { theme: b.dataset.value })));
$("#bg-load").addEventListener("click", () => $("#bg-file").click());
$("#bg-file").addEventListener("change", (event) => {
  const file = event.target.files[0];
  if (file) api("background", file);
  event.target.value = "";
});
$("#bg-clear").addEventListener("click", () => api("clearBackground"));

function confirmThen(question, action) {
  const dialog = $("#confirm");
  dialog.querySelector("p").textContent = t(question);
  dialog.returnValue = "no";
  dialog.onclose = () => { if (dialog.returnValue === "yes") action(); };
  dialog.showModal();
}
$$("#confirm button").forEach((b) => b.addEventListener("click", () => $("#confirm").close(b.value)));
$("#reset-progress").addEventListener("click", () => confirmThen("confirm_progress", async () => {
  if ((await api("resetProgress")).ok) reviewItems = null;
}));
$("#sign-out").addEventListener("click", () => confirmThen("confirm_auth", () => api("signOut")));
$("#reset-history").addEventListener("click", () => confirmThen("confirm_history", () => api("clearHistory")));

// ── live state ──────────────────────────────────────────────
function showClosed() {
  translatePage();
  $("#closed").hidden = false;
  window.close();  // works for the app window; otherwise the message stays
}

/** The program pushes its state; the open request also tells it we are here. */
async function listen() {
  let failures = 0;
  while (failures < 4) {
    try {
      const response = await fetch("/api/stream", { headers: { "X-Migratify-Key": key } });
      if (!response.ok) break;
      const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
      let buffer = "";
      for (;;) {
        const { value, done } = await reader.read();
        if (done) break;
        failures = 0;
        buffer += value;
        const lines = buffer.split("\n");
        buffer = lines.pop();
        const fresh = lines.filter(Boolean).map((line) => JSON.parse(line));
        if (fresh.some((m) => m.bye)) return showClosed();
        if (fresh.length) {
          state = fresh[fresh.length - 1];
          render();
        }
      }
    } catch { /* retried below */ }
    failures += 1;
    await new Promise((resolve) => setTimeout(resolve, 700));
  }
  showClosed();
}

translatePage();
syncDestination();
listen();
