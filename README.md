# renpy-save-fixer

Скрипт `save_fixer.rpy` помогает восстанавливать сохранения Ren'Py после обновления игры, когда изменились номера строк, удалены метки или обновилась структура скриптов.

Скрипт не создаёт пользовательских классов в `store` и `default`-переменных. Исправленные сохранения продолжают загружаться даже после удаления `save_fixer.rpy`.

## Установка

1. Скопируйте файл `save_fixer.rpy` в папку `game/` нужной игры.
2. Запустите игру и откройте нужное сохранение.
3. Если штатная загрузка завершится ошибкой из-за изменившихся скриптов, откроется окно восстановления с кнопкой «Попробовать восстановить».

## Как работает восстановление

- Перехватывает ошибки загрузки скрипта (`ScriptError`, `couldn't find a place to stop rolling back`, `could not find label`) и передаёт управление в изолированное окно отчёта.
- Использует безопасную десериализацию с точечным `denylist` (defence-in-depth, не является полноценной песочницей) и переименованием устаревшего модуля `pygame_sdl2` в `renpy.pygame`.
- Не делает слепых переходов по смещению строк: ищет точное совпадение реплики и контекста соседних реплик, при неоднозначности или отсутствии контекста ничего не угадывает.
- Не перенаправляет и не откатывает хвост истории на критические метки (`start`, `main_menu`, `after_load`, `splashscreen` и другие).
- Бережно обрабатывает `return_stack`: непрозрачные и нехешируемые элементы сохраняются без сбоев.
- Показывает статистику восстановления (восстановленные точки, удалённые битые возвраты, сохранённые непрозрачные элементы, откат хвоста и переименованные модули) прямо в окне отчёта при неудачном переходе и в `renpy.log`.
- Повторно пробрасывает управляющие исключения Ren'Py (`JumpException`, `CallException`, `QuitException` и др.), не перехватывая штатный поток выполнения.
- Проверяет подпись сохранения через `renpy.savetoken.check_load`, если подпись присутствует.
- Использует изолированные стили модального окна с тёмным полупрозрачным фоном, контрастным текстом на кнопках и нейтральным тонким скроллбаром (отображается только при переполнении).

## Совместимость

Проверено в живых играх:
- **Ren'Py 8.3.2**
- **Ren'Py 8.3.4** (в том числе со скриптами в `.rpa`)
- **Ren'Py 8.5.3**

Статическая проверка:
- **Ren'Py 6.99 / 7.x (Python 2.7)**: проверено только статическим AST-анализом синтаксиса (без запуска в живой игре).

## Тесты

Для локальной проверки логики и совместимости синтаксиса используется `Test Save Fixer.py`:

```bash
python3 "Test Save Fixer.py"
```

Тесты проверяют отсутствие мёртвого кода и неиспользуемых импортов, чистоту `store`, выбор `Unpickler` через `inspect.isclass`, обработку критических меток и `return_stack`, вывод статистики в `details`, `denylist` против легитимных объектов Ren'Py, обработку `BadZipFile`/`BadZipfile`, проброс flow-control исключений, изоляцию стилей и отсутствие синтаксиса только для Python 3.

---

## English Summary

`save_fixer.rpy` is a single-file Ren'Py add-on for recovering saves broken by game updates (shifted line numbers, removed labels, or restructured scripts). It creates no custom classes in `store` and no `default` variables, so fixed saves continue to load even after removing the file.

**Install:** drop `save_fixer.rpy` into the game's `game/` folder and load your save. When a recoverable load error happens, an isolated recovery dialog appears.

**Key behavior:**
- Exact/context-based node remapping without blind line-offset guessing.
- Protects critical labels (`start`, `main_menu`, `after_load`, etc.) from unintended remaps or rollbacks.
- Preserves opaque and unhashable entries in `return_stack`.
- Includes a targeted pickle `denylist` (defence-in-depth, not a full sandbox) and `pygame_sdl2` -> `renpy.pygame` module rename support.
- Propagates Ren'Py flow-control exceptions and respects `renpy.savetoken.check_load` when signatures exist.
- Shows recovery statistics directly in the report dialog on failed transitions as well as in `renpy.log`.
- Uses isolated dark UI styles with high-contrast button text and a neutral thin scrollbar shown only when needed.

**Tested in live games:** Ren'Py 8.3.2, 8.3.4 (including scripts packed in `.rpa`), and 8.5.3.
**Static AST check only (not live-tested yet):** Ren'Py 6.99 / 7.x (Python 2.7).
