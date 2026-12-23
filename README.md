# Migratify

Переносит музыкальную библиотеку из CSV (Spotify и другие сервисы) в YouTube Music.

[English version](#english-version)

## Возможности

- Окно с вкладками: Обзор, Перенос, Папка, Ошибки, Настройки. Тёмная и светлая тема, свой фон, русский и английский.
- Читает CSV из Exportify, TuneMyMusic и Soundiiz.
- Сверяет название, артиста и длительность. Сомнительные совпадения не добавляет, а откладывает: вариант можно выбрать вручную.
- Переносит в «Понравившиеся», в новый или существующий плейлист, или целой папкой CSV.
- Помнит уже перенесённые треки: можно остановиться и продолжить, повторный запуск не создаёт дублей.
- Пробный прогон: только поиск, с отчётом `data/dry_run.csv`.

Место назначения только одно: YouTube Music.

## Запуск

1. Нужен Python 3.10+. В Windows: `winget install Python.Python.3.13`.
2. Windows: двойной клик по `start.bat`. Linux и macOS: `bash start.sh`.

При первом запуске создаётся окружение `.venv` и ставятся зависимости.

Окно открывается через Edge или Chrome без адресной строки (если их нет, то вкладкой в обычном браузере).
Программа работает только на вашем компьютере (`127.0.0.1`) и закрывается вместе с окном.

Консольный вариант: `start_console.bat` или `bash start.sh console`.

## 1. Получите CSV

- **Spotify:** [Exportify](https://exportify.net/), войдите и экспортируйте `Liked Songs` или плейлист.
- **Apple Music, SoundCloud и другие:** [TuneMyMusic](https://www.tunemymusic.com/ru/) или [Soundiiz](https://soundiiz.com/), экспорт в CSV.

На вкладке «Перенос» нажмите «Выбрать CSV» или перетащите файл в окно.

## 2. Войдите в YouTube Music

1. Откройте [music.youtube.com](https://music.youtube.com/) и войдите в аккаунт.
2. Нажмите `F12`, откройте вкладку Network (Сеть).
3. Введите `browse` в фильтре и обновите страницу.
4. Правой кнопкой по запросу `browse` → `Copy` → `Copy as cURL (bash)`.
5. На вкладке «Перенос» вставьте текст в поле и нажмите «Подключить».

Сессия сохраняется в `data/browser.json`. Это ключ к вашему аккаунту: никому его не отправляйте.

## 3. Перенесите

Выберите, куда переносить, и нажмите «Старт». Для первого раза включите «Пробный прогон»: в аккаунте ничего не изменится.

Чтобы перенести сразу несколько плейлистов, положите CSV в папку `csv_batch` и нажмите «Старт» на вкладке «Папка».

## Если что-то пошло не так

- **Сессия истекла:** вкладка «Перенос» → вставьте свежий cURL и снова нажмите «Старт». Прогресс не теряется.
- **YouTube ограничил аккаунт:** подождите несколько часов и продолжите.
- **Не все треки нашлись:** вкладка «Ошибки». Тот же список лежит в `failed_songs.csv`.
- **Окно не открылось:** причина записывается в `data/gui-error.log`. Консольный вариант покажет ошибки сразу.

## Для разработки

```
python -m pip install -r requirements.txt
python -m unittest discover -s tests
python gui.py
```

- `migratify/engine.py`: перенос. Не печатает и не спрашивает, им пользуются оба интерфейса.
- `migratify/web/`: окно. `controller.py` делает дело, `server.py` отдаёт страницу, `static/` это HTML, CSS и JS.
- `migratify/cli.py`: консоль.

Фирменные цвета `#30305B` и `#8C7DC2` заданы в начале `migratify/web/static/app.css`.

## Благодарности

- [ytmusicapi](https://github.com/sigma67/ytmusicapi), библиотека для работы с YouTube Music.
- Marseille и c1mcp2 помогли найти и исправить проблему с разбором cURL.

---

# English version

Moves a music library from a CSV export (Spotify and others) into YouTube Music.

## Features

- A window with tabs: Dashboard, Migrate, Batch, Fix errors, Settings. Dark and light theme, custom background,
  Russian and English.
- Reads CSV files from Exportify, TuneMyMusic and Soundiiz.
- Compares title, artist and length. Doubtful matches are not added: you can pick the right one by hand.
- Migrates into Liked Songs, a new or existing playlist, or a whole folder of CSVs.
- Remembers migrated tracks: you can stop and continue, and running again makes no duplicates.
- Dry run: search only, with a report in `data/dry_run.csv`.

YouTube Music is the only destination.

## Running

1. Python 3.10+ is required. On Windows: `winget install Python.Python.3.13`.
2. Windows: double-click `start.bat`. Linux and macOS: `bash start.sh`.

The first launch creates a `.venv` environment and installs the dependencies.

The window opens in Edge or Chrome without an address bar (otherwise as a tab of your browser).
The program only listens on your own computer (`127.0.0.1`) and quits when the window is closed.

Console version: `start_console.bat` or `bash start.sh console`.

## 1. Get a CSV

- **Spotify:** [Exportify](https://exportify.net/), log in and export `Liked Songs` or a playlist.
- **Apple Music, SoundCloud and others:** [TuneMyMusic](https://www.tunemymusic.com/) or
  [Soundiiz](https://soundiiz.com/), export to CSV.

On the Migrate tab press "Browse CSV" or drag the file into the window.

## 2. Sign in to YouTube Music

1. Open [music.youtube.com](https://music.youtube.com/) and log in.
2. Press `F12` and open the Network tab.
3. Type `browse` in the filter and reload the page.
4. Right-click a `browse` request → `Copy` → `Copy as cURL (bash)`.
5. On the Migrate tab paste it into the field and press "Link account".

The session is saved in `data/browser.json`. It gives access to your account: never share it.

## 3. Migrate

Choose the destination and press Start. Turn on "Dry run" the first time: nothing in the account changes.

To move several playlists at once, put CSV files into `csv_batch` and press Start on the Batch tab.

## Troubleshooting

- **Session expired:** paste a fresh cURL on the Migrate tab and press Start again. Progress is kept.
- **YouTube is limiting the account:** wait a few hours and continue.
- **Some tracks were not matched:** use the Fix errors tab. The same list is in `failed_songs.csv`.
- **The window did not open:** the reason is in `data/gui-error.log`. The console version shows errors directly.
