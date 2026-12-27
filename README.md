# renpy-save-fixer

Скрипт `save_fixer.rpy` помогает восстанавливать сохранения Ren'Py после обновления игры, когда изменились номера строк, удалены метки, обновилась структура скриптов или пропали медиафайлы.

Скрипт не создаёт пользовательских классов в `store` и `default`-переменных. Исправленные сохранения продолжают загружаться даже после удаления `save_fixer.rpy`.

## Версии

- **v1.3** — текущая. Защита от пропавших медиафайлов (аудио, картинки, видео), безопасная работа с `config`, правки для Python 2.7 / 3.
- **v1.2** — предыдущая. `tl-fallback`, понятный UX, полная диагностика.
- **v1.1** — архивная.

## Установка

1. Скопируйте файл `save_fixer.rpy` в папку `game/` нужной игры.
2. Запустите игру и откройте нужное сохранение.
3. Если штатная загрузка завершится ошибкой из-за изменившихся скриптов, откроется окно восстановления с кнопкой «Попробовать восстановить».

## Как работает восстановление

- Перехватывает ошибки загрузки скрипта (`ScriptError`, `couldn't find a place to stop rolling back`, `could not find label`) и передаёт управление в изолированное окно отчёта.
- Перехватывает отсутствующие аудио, изображения и видео: игра не вылетает, а список пропавших файлов попадает в раздел `[Missing Media]` в `save_fixer_report.txt`.
- Использует безопасную десериализацию с точечным `denylist` (defence-in-depth, не является полноценной песочницей) и переименованием устаревшего модуля `pygame_sdl2` в `renpy.pygame`.
- Не делает слепых переходов по смещению строк: ищет точное совпадение реплики и контекста соседних реплик, при неоднозначности или отсутствии контекста ничего не угадывает.
- Не перенаправляет и не откатывает хвост истории на критические метки (`start`, `main_menu`, `after_load`, `splashscreen` и другие).
- Бережно обрабатывает `return_stack`: непрозрачные и нехешируемые элементы сохраняются без сбоев.
- Показывает статистику восстановления (восстановленные точки, удалённые битые возвраты, сохранённые непрозрачные элементы, откат хвоста и переименованные модули) прямо в окне отчёта при неудачном переходе и в `renpy.log`.
- Повторно пробрасывает управляющие исключения Ren'Py (`JumpException`, `CallException`, `QuitException` и др.), не перехватывая штатный поток выполнения.
- Проверяет подпись сохранения через `renpy.savetoken.check_load`, если подпись присутствует.
- Использует изолированные стили модального окна с тёмным полупрозрачным фоном, контрастным текстом на кнопках и нейтральным тонким скроллбаром (отображается только при переполнении).

## Что нового в v1.3

- **Защита от пропавшего аудио** — перехватывает отсутствующие аудиофайлы (включая теги `<from>`, `<loop>`, `<to>`, `<volume>`, `<silence>`) с тихим WAV-фолбэком и чистит битые каналы в `after_load`.
- **Защита от пропавших картинок и видео** — цепочкой оборачивает `config.missing_image_callback`, `missing_show`, `missing_scene` и `missing_hide`, проверяет источники `Movie` (`_play`, `play`, `mask`) и безопасно чистит списки сцен.
- **Раздел `[Missing Media]`** — отдельная секция в `save_fixer_report.txt` без дублирующихся записей.
- **Разделение ошибок** — ошибки отсутствующих медиафайлов больше не открывают окно восстановления скрипта.
- **Безопасная работа с `config`** — чтение и запись настроек (включая `missing_image_callback`) защищены фолбэками.
- **Очистка кода** — удалена неиспользуемая функция `_save_fixer_format_report`.
- **Совместимость и пути** — исправления очистки путей и совместимости с Python 2.7 / 3.

## Что нового в v1.2

- **tl-fallback (tier5)** — восстановление переведённых игр (`tl/russian`, `tl/<lang>`), возврат `tl->оригинал`.
- **Раздельные индексы** (оригинал vs tl) — без ложных ничьих.
- **`[Index Diagnostics]`** и **`[Roots Unknown Keys]`** — в `save_fixer_report.txt`.
- **Понятный UX** — окно восстановления без технических терминов: «что произошло», «что это значит», «что делать».
- **Предупреждение `unmatched > 50%`** — в окне и отчёте.
- **`_SaveFixerStubCallable`** с `__bool__`/`__nonzero__` → `False` — не включает лишний HUD.
- **`require_context`** — реальная проверка контекста в `_save_fixer_pick_tl_candidate`.
- **`all(e.get("identifier") ...)`** — защита от пустого `identifier`.
- **Read-only диагностика `roots`** — `[Roots Unknown Keys]` (до 30 ключей).
- **`ymaximum 300`** — весь текст `details` без прокрутки.
- **Удалена мёртвая `_save_fixer_context_score`**.
- **Завершающий `\n`** — есть.

## Совместимость

Проверено в играх:
- **Ren'Py 7.7.3** (Python 2.7.18) — `RECOVERED` (123/129, `tier5_tl_fallback`)
- **Ren'Py 8.1.2** — `LOADED` (пропавший аудиофайл перехвачен без вылета)
- **Ren'Py 8.3.2** (Python 3.9.10) — `RECOVERED` (63/63, `tier1_exact`)
- **Ren'Py 8.3.4** (Python 3.9.10) — `RECOVERED` (10/94, `tier5_tl_fallback`, частичное)
- **Ren'Py 8.5.3** (Python 3.12.7) — `RECOVERED` (5/5, `tier1_exact`)

Статическая проверка:
- **Ren'Py 6.99**: AST-анализ (без запуска в живой игре).

---

## English Summary

`save_fixer.rpy` is a single-file Ren'Py add-on for recovering saves broken by game updates (shifted line numbers, removed labels, restructured scripts, or missing media files). It creates no custom classes in `store` and no `default` variables, so fixed saves continue to load even after removing the file.

**Install:** drop `save_fixer.rpy` into the game's `game/` folder and load your save. When a recoverable load error happens, an isolated recovery dialog appears.

**Key behavior:**
- Exact/context-based node remapping without blind line-offset guessing.
- Protects against missing audio, images, and video files without crashing, logging them under `[Missing Media]` in `save_fixer_report.txt`.
- Protects critical labels (`start`, `main_menu`, `after_load`, etc.) from unintended remaps or rollbacks.
- Preserves opaque and unhashable entries in `return_stack`.
- Includes a targeted pickle `denylist` (defence-in-depth, not a full sandbox) and `pygame_sdl2` -> `renpy.pygame` module rename support.
- Propagates Ren'Py flow-control exceptions and respects `renpy.savetoken.check_load` when signatures exist.
- Shows recovery statistics directly in the report dialog on failed transitions as well as in `renpy.log`.
- Uses isolated dark UI styles with high-contrast button text and a neutral thin scrollbar shown only when needed.

**What's new in v1.3:**
- **Missing audio protection** — intercepts missing audio files (including `<from>`, `<loop>`, `<to>`, `<volume>`, and `<silence>` tags) with a silent WAV fallback and cleans up broken channels on `after_load`.
- **Missing image and video protection** — chains `config.missing_image_callback`, `missing_show`, `missing_scene`, and `missing_hide`, validates `Movie` sources (`_play`, `play`, `mask`), and cleans up scene lists safely.
- **`[Missing Media]` section** — deduplicated logging in `save_fixer_report.txt`.
- **Error separation** — media-missing errors no longer trigger the script-recovery modal.
- **Safe `config` access** — hardened reads and writes (including `missing_image_callback`) with fallbacks.
- **Cleanup** — removed unused `_save_fixer_format_report` helper.
- **Compatibility & paths** — path scrubbing and Python 2.7 / 3 compatibility fixes.

**What's new in v1.2:**
- **tl-fallback (tier5)** — recovery for translated games (`tl/russian`, `tl/<lang>`), `tl->orig` resolution.
- **Split indexes** (original vs tl) — no false ties.
- **`[Index Diagnostics]`** and **`[Roots Unknown Keys]`** — in `save_fixer_report.txt`.
- **Human-friendly UX** — recovery dialog without technical jargon: "what happened", "what it means", "what to do".
- **`unmatched > 50%` warning** — in dialog and report.
- **`_SaveFixerStubCallable`** with `__bool__`/`__nonzero__` → `False` — does not enable stray HUD.
- **`require_context`** — real context check in `_save_fixer_pick_tl_candidate`.
- **`all(e.get("identifier") ...)`** — guard against empty `identifier`.
- **Read-only `roots` diagnostics** — `[Roots Unknown Keys]` (up to 30 keys).
- **`ymaximum 300`** — full `details` text without scroll.
- **Removed dead `_save_fixer_context_score`**.
- **Trailing `\n`** — present.

**Tested in games:** Ren'Py 7.7.3 (Python 2.7), 8.1.2, 8.3.2, 8.3.4, 8.5.3.
**Static AST check only:** Ren'Py 6.99.
