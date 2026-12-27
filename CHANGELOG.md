# Changelog

Все значимые изменения в проекте `renpy-save-fixer`.

## [1.3] - 2026-12-27

### Added
- **Защита от пропавшего аудио** — перехватывает отсутствующие аудиофайлы (включая теги `<from>`, `<loop>`, `<to>`, `<volume>`, `<silence>`) с тихим WAV-фолбэком и чистит битые каналы в `after_load`.
- **Защита от пропавших картинок и видео** — цепочкой оборачивает `config.missing_image_callback`, `missing_show`, `missing_scene` и `missing_hide`, проверяет источники `Movie` (`_play`, `play`, `mask`) и безопасно чистит списки сцен.
- **Раздел `[Missing Media]`** — отдельная секция в `save_fixer_report.txt` без дублирующихся записей.

### Changed
- **Разделение ошибок** — ошибки отсутствующих медиафайлов больше не открывают окно восстановления скрипта.
- **Безопасная работа с `config`** — чтение и запись настроек (включая `missing_image_callback`) защищены фолбэками.
- **Очистка кода** — удалена неиспользуемая функция `_save_fixer_format_report`.

### Fixed
- **Коллбэк отсутствующих картинок** — `config.missing_image_callback` теперь возвращает прозрачный 1x1 PNG через `im.Data` вместо `Null()`, что убирает падение `AttributeError: 'Null' object has no attribute 'load'` в `im.Image.load()` и GUI-стилях.
- **Совместимость и пути** — исправления очистки путей и совместимости с Python 2.7 / 3.

### English
- **Added:** missing audio protection (`<from>`, `<loop>`, `<to>`, `<volume>`, `<silence>`) with a silent WAV fallback and `after_load` channel cleanup; missing image/video protection (`config.missing_image_callback`, `missing_show`, `missing_scene`, `missing_hide`, `Movie` `_play`/`play`/`mask` checks); deduplicated `[Missing Media]` section in `save_fixer_report.txt`.
- **Changed:** media-missing errors no longer trigger the script-recovery modal; hardened all `config` reads/writes with safe fallbacks; removed unused `_save_fixer_format_report`.
- **Fixed:** `config.missing_image_callback` now returns a 1x1 transparent `im.Data` PNG instead of `Null()`, preventing `AttributeError: 'Null' object has no attribute 'load'` in `im.Image.load()` and GUI styles (works as both `Displayable` and `ImageBase`); path scrubbing and Python 2.7 / 3 compatibility fixes.

## [1.2] — 2026-12-26

### Added
- **tl-fallback (tier5)** — восстановление переведённых игр (`tl/russian`, `tl/<lang>`), возврат `tl->оригинал`. Порядок: `tier1_exact` → `tier1_window` → `tier2_crossfile` → `tier3_fuzzy` → `tier5_tl_fallback` → `tier4_label`.
- **Раздельные индексы** — оригинал (`by_exact`, `by_punct`, `by_norm`, `by_base_*`, `by_global_*`) и tl (`by_tl_base_*`, `by_tl_global_*`) — без ложных ничьих.
- **`[Index Diagnostics]`** — `indexed_orig_say`, `indexed_tl_say`, `indexed_labels_count`, `non_empty_say_entries` в `save_fixer_report.txt`.
- **`[Roots Unknown Keys]`** — read-only диагностика (до 30 ключей), `hasattr(renpy.store, ...)`, префикс `store.` отрезается, подсторы пропускаются.
- **Предупреждение `unmatched > 50%`** — в окне восстановления и в отчёте.
- **Понятный UX** — окно восстановления без технических терминов: «что произошло», «что это значит», «что делать».
- **`_save_fixer_build_player_intro`** — понятный текст до восстановления (без терминов).
- **`_save_fixer_pick_tl_candidate`** — `require_context` реально проверяется (контекст не пуст); `all(e.get("identifier") ...)` — защита от пустого `identifier`.
- **`_save_fixer_collect_unknown_root_keys`** — read-only сбор ключей `roots`, которых нет в текущем `renpy.store`.
- **`_save_fixer_tl_lang_from_path`** — извлечение `<lang>` из `tl/<lang>/...`.
- **`_save_fixer_get_preferred_language`** — `renpy.game.preferences.language`.

### Changed
- **`_save_fixer_format_report_text`** — новые секции `[Index Diagnostics]`, `[Roots Unknown Keys]`; `tier5_tl_fallback` в `[Recovery Actions & Outcome]`.
- **`_save_fixer_prepare_recovery`** — `details` теперь человеческий текст; `report` — полная диагностика. Предупреждения: `tier2_crossfile`, `tier5_tl_fallback`, `stubbed_classes`, `unmatched > 50%`.
- **`_save_fixer_report_screen`** — `ymaximum 200` → `ymaximum 300` (весь текст `details` без прокрутки).
- **`_save_fixer_new_report_data`** — поля `roots_unknown_count`, `roots_unknown_samples`, `indexed_orig_say`, `indexed_tl_say`, `indexed_labels_count`, `non_empty_say_entries`.
- **`_save_fixer_get_ctrl_exceptions`** — `inspect.isclass` (было `isinstance(cls, type)`).
- **`_save_fixer_extract_say_table`** — оба формата ключей `roots` (`"store.var"` и `("store", "var")`).
- **`_save_fixer_write_report_text`** — возвращает фактический путь (`save_fixer_report.txt (в папке игры)` / `(в папке сохранений)`), логирует ошибки.
- **`_save_fixer_norm_path`** — коллапс `..` через `posixpath.normpath`.
- **`_save_fixer_extract_line_hint`** — `(int, long)` в Py2.
- **`_save_fixer_scrub_paths`** — Windows-пути с пробелами.
- **`_save_fixer_get_engine_version`** — tuple-версия (`(7, 7, 3)` → `"7.7.3"`).
- **`_save_fixer_resolve_slot`** — `loadsave.newest_slot`, `loadsave.get_newest_slot`.

### Removed
- **`_save_fixer_context_score`** — мёртвая функция (не вызывалась, не работала).
- **`b`-префиксы** у `_SaveFixerStub_` / `save_fixer_stub` — исправлен `TypeError: can't concat str to bytes` в Python 3.

### Fixed
- **`_save_fixer_make_missing_stub`** — `b`-префиксы → `TypeError` в Py3; `_SaveFixerStubCallable` с `__bool__`/`__nonzero__` → `False` (не включает лишний HUD).
- **`_save_fixer_clean_call_stacks`** — обрезает `dynamic_stack` и `call_location_stack` при `>= n` / `n+2`, а не только при точном `==`.
- **`_save_fixer_is_recoverable_load_error`** — ловит `"couldn't find a place to stop rolling back"` (3 варианта формулировки).
- **`_save_fixer_pick_tl_candidate`** — `require_context` реально проверяется; `all(e.get("identifier") ...)`.
- **`confirmed_slot`** — pop только при успехе/несовпадении.
- **`unmatched > 50%`** — предупреждение.
- **`\n` в конце файла** — добавлен.

### Tested
- **Ren'Py 7.7.3** (Python 2.7.18) — `RECOVERED` (123/129, `tier5_tl_fallback`)
- **Ren'Py 8.3.2** (Python 3.9.10) — `RECOVERED` (63/63, `tier1_exact`)
- **Ren'Py 8.3.4** (Python 3.9.10) — `RECOVERED` (10/94, `tier5_tl_fallback`, частичное)
- **Ren'Py 8.5.3** (Python 3.12.7) — `RECOVERED` (5/5, `tier1_exact`)
- **Ren'Py 6.99** — статическая AST-проверка (без запуска в живой игре)

## [1.1] — *(предыдущая версия)*

### Added
- Базовое восстановление (tier1–tier4), `tl->оригинал`, `denylist`, `stub`, `roots`-диагностика (только количество), предупреждения cross-file / stubs.
- `_save_fixer_safe_loads`, `_save_fixer_build_index`, `_save_fixer_remap_log`, `_save_fixer_prepare_recovery`, `_save_fixer_apply_recovery`.
- `save_fixer_report.txt` (полная диагностика), модальное окно `_save_fixer_report_screen`.

### Known limitations
- Нет `tier5_tl_fallback` — переведённые игры не восстанавливаются.
- Нет `[Index Diagnostics]`, `[Roots Unknown Keys]`.
- Нет человеческого UX — окно с техническими терминами.
- `b`-префиксы в `_save_fixer_make_missing_stub` — `TypeError` в Py3.
- `_SaveFixerStubCallable` отсутствует — `_noop` truthy → лишний HUD.
