# Changelog

## Обновление относительно предыдущей версии

### Что улучшено
- Добавлено изолированное модальное окно `_save_fixer_report_screen` с явными стилями (`_save_fixer_*`): тёмный полупрозрачный фон, контрастный светлый текст `#FFFFFF`/`#E6E9EF` на обеих кнопках в состояниях `idle`/`hover`/`insensitive`, аккуратный тёмно-серый фон кнопок и нейтральный тонкий скроллбар, который показывается только при реальном переполнении.
- Статистика восстановления (`summary`: восстановленные точки, удалённые битые возвраты, сохранённые непрозрачные элементы, откат хвоста и переименованные модули) теперь выводится не только в `renpy.log`, но и прямо в поле `details` окна отчёта при неудачном переходе.
- Усилена безопасность и предсказуемость загрузки: проверка подписи через `renpy.savetoken.check_load`, точечный `denylist` в локальном `Unpickler` (не засоряющем `store`) и переименование `pygame_sdl2` -> `renpy.pygame`.
- В `_save_fixer_safe_loads` проверка `compat_cls` переведена с `isinstance(compat_cls, type)` на `compat_cls is not None and inspect.isclass(compat_cls)`, чтобы корректно работать с old-style классом `renpy.compat.pickle.Unpickler` на Ren'Py 7.x.
- Добавлена защита критических меток (`start`, `main_menu`, `after_load` и др.): скрипт не перенаправляет на них и не откатывается к ним вслепую.
- Исправлен счётчик `stats["return_cleaned"]`: если критическая метка в `return_stack` осталась без замены, счётчик больше не увеличивается.
- Безопасная обработка непрозрачных и нехешируемых элементов в `return_stack` без падений и удаления.
- Добавлен обязательный повторный проброс управляющих исключений Ren'Py (`JumpException`, `CallException`, `QuitException` и др.).
- Учтены оба варианта исключений ZIP (`BadZipFile` и `BadZipfile`) и `zlib.error`.
- Временные переменные инициализации (`_sf_bad_zip_exc`, `_sf_exc_name`, `_sf_exc_cls`, `_sf_io_err_list`, `_sf_orig_*`, `_sf_wrapped`) вынесены в локальные функции с последующим `del`, чтобы не засорять `store`.
- Удалён мёртвый код (`_save_fixer_inspect_zip`, `_save_fixer_atomic_write`, `_save_fixer_backup_file`, `_SAVE_FIXER_OPTIONAL_ZIP_ENTRIES`, `_save_fixer_escape_text`) и неиспользуемые импорты (`shutil`, `tempfile`).
- Добавлен компактный набор тестов `Test Save Fixer.py` (эмуляция на Python 3 и AST-проверка совместимости с Python 2.7).

### Проверенные версии
- В живых играх: Ren'Py 8.3.2, 8.3.4 (со скриптами в `.rpa`), 8.5.3.
- Статический AST-анализ (без запуска в живой игре): Ren'Py 6.99 / 7.x (Python 2.7).

## Commit message / описание релиза

```text
Clean up save_fixer.rpy, isolate report UI styles, and surface recovery summary

- Remove dead helpers (_save_fixer_inspect_zip, _save_fixer_atomic_write,
  _save_fixer_backup_file, _SAVE_FIXER_OPTIONAL_ZIP_ENTRIES,
  _save_fixer_escape_text) and unused shutil/tempfile imports
- Return recovery summary in details for _save_fixer_report_screen on failed
  transitions in addition to renpy.log
- Use inspect.isclass for renpy.compat.pickle.Unpickler (Python 2.7 / Ren'Py 7.x)
- Do not increment return_cleaned when a critical label in return_stack is kept
- Wrap init-time temporaries in helper functions and delete them to keep store clean
- Isolate modal report screen styles with high-contrast buttons and a neutral thin scrollbar
- Update Test Save Fixer.py, README.md, and CHANGELOG.md
```
