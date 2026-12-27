## save_fixer.rpy
## Восстановление сохранений Ren'Py после обновления скриптов (6.99 / 7.x / 8.x).
## Совместимо с Python 2.7 и Python 3.
## Не создаёт пользовательских классов в store и default-переменных:
## исправленные сохранения продолжают загружаться даже после удаления этого файла.
## Принцип: безопасность важнее угадывания (никакого слепого прыжка +-10 строк).

style _save_fixer_frame is empty:
    xalign 0.5
    yalign 0.5
    xmaximum 920
    xminimum 520
    padding (32, 26)
    background Solid("#11161ee6")

style _save_fixer_vbox is empty:
    spacing 16
    xfill True

style _save_fixer_title is default:
    size 26
    color "#FFFFFF"
    outlines []

style _save_fixer_text is default:
    size 19
    color "#E6E9EF"
    outlines []

style _save_fixer_details_frame is empty:
    xfill True
    padding (14, 12)
    background Solid("#090d12cc")

style _save_fixer_details_text is default:
    size 15
    color "#C9D1D9"
    outlines []

style _save_fixer_hbox is empty:
    spacing 16
    xalign 1.0

style _save_fixer_button is empty:
    background Solid("#262D38")
    hover_background Solid("#354052")
    insensitive_background Solid("#1B2028")
    padding (16, 10)
    yminimum 44

style _save_fixer_button_text is default:
    size 19
    color "#FFFFFF"
    hover_color "#FFFFFF"
    selected_color "#FFFFFF"
    insensitive_color "#E6E9EF"
    outlines []

style _save_fixer_vscrollbar is empty:
    xsize 6
    base_bar Solid("#21262d")
    thumb Solid("#586069")
    hover_thumb Solid("#8b949e")
    unscrollable "hide"


screen _save_fixer_report_screen(title, message, details=u"", show_retry=False, show_save_report=False, show_continue=False, status_text=u""):
    modal True
    zorder 200
    style_prefix "_save_fixer"

    add Solid("#00000099")

    frame:
        style "_save_fixer_frame"

        vbox:
            style "_save_fixer_vbox"

            text title:
                style "_save_fixer_title"
                substitute False

            text message:
                style "_save_fixer_text"
                substitute False

            if details:
                viewport:
                    scrollbars ("vertical" if (details.count(u"\n") >= 4 or len(details) > 260) else None)
                    mousewheel True
                    draggable True
                    ymaximum 300
                    xfill True
                    vscrollbar_unscrollable "hide"
                    frame:
                        style "_save_fixer_details_frame"
                        text details:
                            style "_save_fixer_details_text"
                            substitute False

            if status_text:
                text status_text:
                    style "_save_fixer_details_text"
                    color "#7EE787"
                    substitute False

            hbox:
                style "_save_fixer_hbox"
                if show_save_report:
                    textbutton u"Сохранить отчёт":
                        action Return("save_report")
                        style "_save_fixer_button"
                        text_style "_save_fixer_button_text"
                if show_retry:
                    textbutton u"Попробовать восстановить":
                        action Return("retry")
                        style "_save_fixer_button"
                        text_style "_save_fixer_button_text"
                if show_continue:
                    textbutton u"Продолжить игру":
                        action Return("continue_game")
                        style "_save_fixer_button"
                        text_style "_save_fixer_button_text"
                        background Solid("#238636")
                        hover_background Solid("#2EA043")
                        insensitive_background Solid("#1B2028")
                textbutton u"В главное меню":
                    action Return("menu")
                    style "_save_fixer_button"
                    text_style "_save_fixer_button_text"


label _save_fixer_load_failed:
    scene expression Solid("#0a0d12") with fade
    $ _sf_last_slot = getattr(persistent, "_save_fixer_last_slot", None)
    $ _sf_intro_details = _save_fixer_build_player_intro(_sf_last_slot)
    if _save_fixer_session_get("_save_fixer_recovery_attempted", False):
        $ _sf_has_rep = bool(_save_fixer_session_get("_save_fixer_last_report", u""))
        $ _sf_status = u""
        $ _sf_done = False
        while not _sf_done:
            call screen _save_fixer_report_screen(u"Восстановление не выполнено", u"Повторная попытка восстановления остановлена, чтобы избежать цикла ошибок. Исходный слот сохранения не изменён.", _sf_intro_details, False, _sf_has_rep, False, _sf_status)
            if _return == "save_report":
                $ _sf_sr_ok, _sf_sr_info = _save_fixer_save_last_report()
                $ _sf_status = (u"Отчёт сохранён: " + _sf_sr_info) if _sf_sr_ok else (u"Не удалось сохранить отчёт: " + _sf_sr_info)
            else:
                $ _sf_done = True
        $ _return = False
        return
    call screen _save_fixer_report_screen(u"Не удалось загрузить сохранение", u"Штатная загрузка не сработала. Возможно, после обновления игры изменились номера строк, метки или структура скриптов.", _sf_intro_details, True, False, False, u"")
    if _return == "retry":
        $ _save_fixer_session_set("_save_fixer_recovery_attempted", True)
        $ _sf_ok, _sf_msg, _sf_details, _sf_prepared = _save_fixer_prepare_recovery(_sf_last_slot)
        $ _sf_has_rep = bool(_save_fixer_session_get("_save_fixer_last_report", u""))
        $ _sf_status = u""
        $ _sf_done = False
        if _sf_ok:
            $ _sf_res_title = u"Сохранение восстановлено"
            $ _sf_res_msg = u"Сохранение удалось восстановить. Проверьте сцену и сохранитесь в новый слот."
            $ _sf_show_continue = _sf_prepared is not None
        else:
            $ _sf_res_title = u"Восстановление не выполнено"
            $ _sf_res_msg = _sf_msg
            $ _sf_show_continue = False
        while not _sf_done:
            call screen _save_fixer_report_screen(_sf_res_title, _sf_res_msg, _sf_details, False, _sf_has_rep, _sf_show_continue, _sf_status)
            if _return == "save_report":
                $ _sf_sr_ok, _sf_sr_info = _save_fixer_save_last_report()
                $ _sf_status = (u"Отчёт сохранён: " + _sf_sr_info) if _sf_sr_ok else (u"Не удалось сохранить отчёт: " + _sf_sr_info)
            elif _return == "continue_game" and _sf_show_continue and _sf_prepared is not None:
                $ _sf_apply_ok, _sf_apply_msg, _sf_details = _save_fixer_apply_recovery(_sf_prepared, _sf_details)
                $ _sf_prepared = None
                $ _sf_show_continue = False
                $ _sf_has_rep = bool(_save_fixer_session_get("_save_fixer_last_report", u""))
                $ _sf_status = u""
                if _sf_apply_ok:
                    $ _sf_res_title = u"Переход не завершён"
                    $ _sf_res_msg = u"Восстановление не завершило переход к сцене. Исходный слот сохранения не изменён."
                else:
                    $ _sf_res_title = u"Восстановление не выполнено"
                    $ _sf_res_msg = _sf_apply_msg
            else:
                $ _sf_prepared = None
                $ _sf_done = True
    $ _return = False
    return


init python:
    import datetime
    import inspect
    import io
    import os
    import pickle
    import re
    import sys
    import traceback
    import zipfile
    import zlib

    try:
        import posixpath as _save_fixer_posixpath
    except ImportError:
        _save_fixer_posixpath = None

    try:
        _SAVE_FIXER_STR_TYPES = (basestring,)
        _SAVE_FIXER_TEXT_TYPE = unicode
        _SAVE_FIXER_INT_TYPES = (int, long)
    except NameError:
        _SAVE_FIXER_STR_TYPES = (str,)
        _SAVE_FIXER_TEXT_TYPE = str
        _SAVE_FIXER_INT_TYPES = (int,)

    def _save_fixer_init_errors():
        bad_zip_exc = []
        for exc_name in ("BadZipFile", "BadZipfile"):
            exc_cls = getattr(zipfile, exc_name, None)
            if exc_cls is not None and exc_cls not in bad_zip_exc:
                bad_zip_exc.append(exc_cls)
        bad_zip_tuple = tuple(bad_zip_exc)

        io_err_list = [OSError, IOError, KeyError, ValueError, EOFError, zlib.error]
        for exc_cls in bad_zip_tuple:
            if exc_cls not in io_err_list:
                io_err_list.append(exc_cls)
        return tuple(io_err_list)

    _SAVE_FIXER_IO_ERRORS = _save_fixer_init_errors()
    del _save_fixer_init_errors

    _SAVE_FIXER_VERSION = u"4.1"
    config.load_failed_label = "_save_fixer_load_failed"
    _save_fixer_in_recovery = False
    _save_fixer_fallback_state = {}
    _save_fixer_deleted_sentinel_cache = [None, False]

    def _save_fixer_session_get(key, default=None):
        sess = getattr(renpy, "session", None)
        if isinstance(sess, dict):
            return sess.get(key, default)
        return _save_fixer_fallback_state.get(key, default)

    def _save_fixer_session_set(key, value):
        sess = getattr(renpy, "session", None)
        if isinstance(sess, dict):
            sess[key] = value
        else:
            _save_fixer_fallback_state[key] = value

    def _save_fixer_session_pop(key, default=None):
        sess = getattr(renpy, "session", None)
        if isinstance(sess, dict):
            return sess.pop(key, default)
        return _save_fixer_fallback_state.pop(key, default)

    def _save_fixer_log(msg):
        log_fn = getattr(renpy, "log", None)
        if callable(log_fn):
            try:
                log_fn(_save_fixer_to_text(msg))
            except Exception:
                pass

    _SAVE_FIXER_TAG_RE = re.compile(u"\\{[^{}]*\\}")
    _SAVE_FIXER_PUNCT_RE = re.compile(u"[^\\w\\s]", re.UNICODE)
    _SAVE_FIXER_SPACE_RE = re.compile(u"\\s+")

    _SAVE_FIXER_CRITICAL_LABELS = frozenset([
        u"start",
        u"main_menu",
        u"_main_menu",
        u"after_load",
        u"_after_load",
        u"splashscreen",
        u"_splashscreen",
        u"before_main_menu",
        u"_before_main_menu",
        u"main_menu_screen",
        u"quit",
        u"_quit",
        u"hide_windows",
        u"_save_fixer_load_failed",
    ])

    _SAVE_FIXER_MODULE_RENAMES = (
        ("pygame_sdl2", "renpy.pygame"),
    )

    _SAVE_FIXER_DANGEROUS_MODULES = frozenset([
        "commands",
        "pty",
        "pipes",
        "popen2",
        "runpy",
        "code",
        "codeop",
        "ctypes",
        "cffi",
        "webbrowser",
    ])

    _SAVE_FIXER_DANGEROUS_GLOBALS = frozenset([
        (u"os", u"system"),
        (u"os", u"popen"),
        (u"os", u"popen2"),
        (u"os", u"popen3"),
        (u"os", u"popen4"),
        (u"os", u"execv"),
        (u"os", u"execl"),
        (u"os", u"execle"),
        (u"os", u"execlp"),
        (u"os", u"execlpe"),
        (u"os", u"execve"),
        (u"os", u"execvp"),
        (u"os", u"execvpe"),
        (u"os", u"spawnl"),
        (u"os", u"spawnle"),
        (u"os", u"spawnlp"),
        (u"os", u"spawnlpe"),
        (u"os", u"spawnv"),
        (u"os", u"spawnve"),
        (u"os", u"spawnvp"),
        (u"os", u"spawnvpe"),
        (u"os", u"startfile"),
        (u"os", u"fork"),
        (u"os", u"forkpty"),
        (u"os", u"remove"),
        (u"os", u"unlink"),
        (u"os", u"rmdir"),
        (u"posix", u"system"),
        (u"posix", u"popen"),
        (u"posix", u"execv"),
        (u"posix", u"execve"),
        (u"posix", u"fork"),
        (u"nt", u"system"),
        (u"nt", u"popen"),
        (u"nt", u"execv"),
        (u"nt", u"execve"),
        (u"nt", u"startfile"),
        (u"subprocess", u"Popen"),
        (u"subprocess", u"call"),
        (u"subprocess", u"check_call"),
        (u"subprocess", u"check_output"),
        (u"subprocess", u"run"),
        (u"subprocess", u"getoutput"),
        (u"subprocess", u"getstatusoutput"),
        (u"builtins", u"eval"),
        (u"builtins", u"exec"),
        (u"builtins", u"compile"),
        (u"builtins", u"__import__"),
        (u"builtins", u"open"),
        (u"__builtin__", u"eval"),
        (u"__builtin__", u"exec"),
        (u"__builtin__", u"execfile"),
        (u"__builtin__", u"compile"),
        (u"__builtin__", u"__import__"),
        (u"__builtin__", u"open"),
        (u"__builtin__", u"file"),
    ])

    def _save_fixer_to_text(val):
        if val is None:
            return u""
        if isinstance(val, _SAVE_FIXER_TEXT_TYPE):
            return val
        if isinstance(val, bytes):
            try:
                return val.decode("utf-8", "replace")
            except Exception:
                return u""
        try:
            return _SAVE_FIXER_TEXT_TYPE(val)
        except Exception:
            try:
                r = repr(val)
                if isinstance(r, bytes):
                    return r.decode("utf-8", "replace")
                return _SAVE_FIXER_TEXT_TYPE(r)
            except Exception:
                return u""

    def _save_fixer_safe_ascii_name(val):
        """ASCII-безопасное имя класса. Возвращает str в обеих версиях Python
        (bytes-семантика в Py2.7, unicode-семантика в Py3) — этого достаточно
        для type(name, bases, dict) после снятия b-префикса у литерала.
        """
        s = _save_fixer_to_text(val)
        try:
            s = s.encode("ascii", "replace").decode("ascii")
        except Exception:
            pass
        s = re.sub(r"[^A-Za-z0-9_]", "_", s or u"")
        if not s:
            s = u"Stub"
        if s[0].isdigit():
            s = u"_" + s
        try:
            return str(s)
        except UnicodeEncodeError:
            return "Stub"

    def _save_fixer_safe_cfg_get(cfg, attr, default=None):
        """Безопасное чтение атрибута config/cfg (ловит Exception от кастомного __getattr__)."""
        if cfg is None:
            return default
        try:
            return getattr(cfg, attr)
        except Exception:
            return default

    def _save_fixer_get_engine_version():
        """Безопасно получает строковую версию Ren'Py (не repr функции)."""
        ver_only = getattr(renpy, "version_only", None)
        if isinstance(ver_only, _SAVE_FIXER_STR_TYPES) and ver_only:
            return _save_fixer_to_text(ver_only)
        ver_attr = getattr(renpy, "version", None)
        if callable(ver_attr):
            try:
                ver_res = ver_attr()
                if isinstance(ver_res, _SAVE_FIXER_STR_TYPES) and ver_res:
                    return _save_fixer_to_text(ver_res)
                if isinstance(ver_res, bytes) and ver_res:
                    return _save_fixer_to_text(ver_res)
                if isinstance(ver_res, tuple):
                    return u".".join(_save_fixer_to_text(p) for p in ver_res)
            except Exception:
                pass
        elif isinstance(ver_attr, _SAVE_FIXER_STR_TYPES) and ver_attr:
            return _save_fixer_to_text(ver_attr)
        elif isinstance(ver_attr, bytes) and ver_attr:
            return _save_fixer_to_text(ver_attr)
        return u"unknown"

    def _save_fixer_build_player_intro(slot):
        """Понятное сообщение для игрока в окне до восстановления.
        Без технических терминов — только то, что игроку нужно знать.
        """
        lines = []
        lines.append(u"Игра не смогла загрузить сохранение обычным способом.")
        lines.append(u"Это бывает после обновления игры: номера строк или меток в сценарии изменились.")
        lines.append(u"")
        lines.append(u"Что можно сделать:")
        lines.append(u"  • Нажмите «Попробовать восстановить» — программа попробует найти подходящее место.")
        lines.append(u"  • Если восстановление не сработает — вы вернётесь в главное меню.")
        lines.append(u"  • Исходный слот сохранения не будет изменён.")
        if slot:
            lines.append(u"")
            lines.append(u"Слот: {0}".format(_save_fixer_to_text(slot)))
        return u"\n".join(lines)

    def _save_fixer_scrub_paths(text):
        """Удаляет личные пути ОС из отчёта, сохраняя относительные пути game/..."""
        if not text:
            return u""
        s = _save_fixer_to_text(text)
        cfg = getattr(renpy, "config", None)
        for attr, tag in (("basedir", u"<BASEDIR>"), ("savedir", u"<SAVEDIR>")):
            val = _save_fixer_safe_cfg_get(cfg, attr, None)
            if val:
                vp = _save_fixer_to_text(val)
                s = s.replace(vp, tag)
                s = s.replace(vp.replace(u"\\", u"/"), tag)
        s = re.sub(u"[A-Za-z]:[\\\\/]Users[\\\\/][^\\\\/\\r\\n\"']+", u"<USER_DIR>", s)
        s = re.sub(u"[A-Za-z]:[\\\\/]Documents and Settings[\\\\/][^\\\\/\\r\\n\"']+", u"<USER_DIR>", s)
        s = re.sub(u"/home/[^/\\r\\n\"']+", u"<USER_DIR>", s)
        s = re.sub(u"/Users/[^/\\r\\n\"']+", u"<USER_DIR>", s)
        return s

    def _save_fixer_stack_lengths(ctx):
        if ctx is None:
            return None
        rv = {}
        for attr in ("return_stack", "call_location_stack", "dynamic_stack", "abnormal_stack"):
            st = getattr(ctx, attr, None)
            rv[attr] = len(st) if _save_fixer_is_seq(st) else None
        return rv

    def _save_fixer_format_report_text(data):
        """Форматирует структурированный AI-friendly отчёт save_fixer_report.txt."""
        lines = []
        lines.append(u"=== Save Fixer Diagnostic Report ===")
        lines.append(u"Timestamp: {0}".format(_save_fixer_to_text(data.get("timestamp", u""))))
        lines.append(u"Save Fixer Version: {0}".format(_SAVE_FIXER_VERSION))
        lines.append(u"Ren'Py Version: {0}".format(_save_fixer_to_text(data.get("renpy_version", u"unknown"))))
        lines.append(u"Game Name: {0}".format(_save_fixer_to_text(data.get("game_name", u"unknown"))))
        lines.append(u"Game Version: {0}".format(_save_fixer_to_text(data.get("game_version", u"unknown"))))
        lines.append(u"Developer Mode: {0}".format(data.get("developer", False)))
        lines.append(u"Python Version: {0}".format(_save_fixer_to_text(data.get("python_version", u"unknown"))))
        lines.append(u"")
        lines.append(u"[Slot & Signature]")
        lines.append(u"Slot: {0}".format(_save_fixer_to_text(data.get("slot", u"unknown"))))
        lines.append(u"Has Signatures: {0}".format(data.get("has_signatures", False)))
        lines.append(u"Savetoken Result: {0}".format(_save_fixer_to_text(data.get("savetoken_result", u"not_checked"))))
        lines.append(u"")
        lines.append(u"[Failure Reason & Traceback]")
        lines.append(u"Trigger: {0}".format(_save_fixer_to_text(data.get("trigger", u"unknown"))))
        lines.append(u"Error: {0}".format(_save_fixer_scrub_paths(data.get("error", u"none"))))
        tb = data.get("traceback", u"")
        if tb:
            lines.append(u"Traceback:")
            lines.append(_save_fixer_scrub_paths(tb))
        lines.append(u"")
        lines.append(u"[Log Structure]")
        lines.append(u"Total Entries (log.log): {0}".format(_save_fixer_to_text(data.get("total_entries", u"unknown"))))
        lines.append(u"rollback_limit: {0}".format(_save_fixer_to_text(data.get("rollback_limit", u"unknown"))))
        lines.append(u"rollback_block: {0}".format(_save_fixer_to_text(data.get("rollback_block", u"unknown"))))
        lines.append(u"roots Keys: {0}".format(_save_fixer_to_text(data.get("roots_count", u"unknown"))))
        lines.append(u"Stacks Before: {0}".format(_save_fixer_to_text(data.get("stacks_before", u"unknown"))))
        lines.append(u"Stacks After: {0}".format(_save_fixer_to_text(data.get("stacks_after", u"unknown"))))
        lines.append(u"")
        lines.append(u"[Index Diagnostics]")
        lines.append(u"indexed_orig_say: {0}".format(_save_fixer_to_text(data.get("indexed_orig_say", 0))))
        lines.append(u"indexed_tl_say: {0}".format(_save_fixer_to_text(data.get("indexed_tl_say", 0))))
        lines.append(u"indexed_labels_count: {0}".format(_save_fixer_to_text(data.get("indexed_labels_count", 0))))
        lines.append(u"non_empty_say_entries: {0}".format(_save_fixer_to_text(data.get("non_empty_say_entries", 0))))

        missing = data.get("missing_samples", [])
        if missing:
            lines.append(u"Missing ctx.current Samples ({0}):".format(len(missing)))
            for item in missing:
                lines.append(u"  - {0}".format(_save_fixer_scrub_paths(item)))

        remapped = data.get("remapped_samples", [])
        if remapped:
            lines.append(u"Recovered Mappings ({0}):".format(len(remapped)))
            for item in remapped:
                lines.append(u"  - {0}".format(_save_fixer_scrub_paths(item)))

        lines.append(u"")
        lines.append(u"[Roots Unknown Keys]")
        unknown_count = data.get("roots_unknown_count", 0)
        unknown_samples = data.get("roots_unknown_samples", [])
        lines.append(u"roots_unknown_count: {0}".format(_save_fixer_to_text(unknown_count)))
        if unknown_samples:
            lines.append(u"roots_unknown_samples ({0}):".format(len(unknown_samples)))
            for item in unknown_samples:
                lines.append(u"  - {0}".format(_save_fixer_scrub_paths(item)))

        lines.append(u"")
        lines.append(u"[Recovery Actions & Outcome]")
        tiers = data.get("tiers", {})
        lines.append(u"tier1_exact: {0}".format(_save_fixer_to_text(tiers.get("tier1_exact", 0))))
        lines.append(u"tier1_window: {0}".format(_save_fixer_to_text(tiers.get("tier1_window", 0))))
        lines.append(u"tier2_crossfile: {0}".format(_save_fixer_to_text(tiers.get("tier2_crossfile", 0))))
        lines.append(u"tier3_fuzzy: {0}".format(_save_fixer_to_text(tiers.get("tier3_fuzzy", 0))))
        lines.append(u"tier5_tl_fallback: {0}".format(_save_fixer_to_text(tiers.get("tier5_tl_fallback", 0))))
        lines.append(u"tier4_label: {0}".format(_save_fixer_to_text(tiers.get("tier4_label", 0))))
        lines.append(u"tl_resolved_count: {0}".format(_save_fixer_to_text(data.get("tl_resolved_count", 0))))
        lines.append(u"unmatched: {0}".format(_save_fixer_to_text(data.get("unmatched", 0))))
        lines.append(u"remapped_count: {0}".format(_save_fixer_to_text(data.get("remapped_count", 0))))
        lines.append(u"tail_trimmed_count: {0}".format(_save_fixer_to_text(data.get("tail_trimmed_count", 0))))
        lines.append(u"removed_bad_returns: {0}".format(_save_fixer_to_text(data.get("removed_bad_returns", 0))))
        lines.append(u"preserved_opaque: {0}".format(_save_fixer_to_text(data.get("preserved_opaque", 0))))
        renamed = data.get("renamed_modules", [])
        lines.append(u"renamed_modules: {0}".format(u", ".join(renamed) if renamed else u"none"))
        stubs = data.get("stubbed_classes", [])
        lines.append(u"stubbed_classes ({0}): {1}".format(len(stubs), u", ".join(stubs) if stubs else u"none"))
        missing_media = data.get("missing_media", [])
        lines.append(u"")
        lines.append(u"[Missing Media]")
        lines.append(u"missing_media_count: {0}".format(len(missing_media)))
        for item in missing_media:
            if isinstance(item, dict):
                kind = _save_fixer_to_text(item.get("kind", u"media"))
                mpath = _save_fixer_scrub_paths(item.get("path", u""))
                mdet = _save_fixer_scrub_paths(item.get("detail", u""))
                if mdet:
                    lines.append(u"  - [{0}] {1} ({2})".format(kind, mpath, mdet))
                else:
                    lines.append(u"  - [{0}] {1}".format(kind, mpath))
            else:
                lines.append(u"  - {0}".format(_save_fixer_scrub_paths(item)))
        lines.append(u"Final Outcome: {0}".format(_save_fixer_to_text(data.get("outcome", u"FAILED"))))
        lines.append(u"Reason: {0}".format(_save_fixer_scrub_paths(data.get("reason", u""))))
        lines.append(u"")
        return u"\n".join(lines)

    def _save_fixer_write_report_text(text):
        """Сохраняет save_fixer_report.txt рядом с traceback.txt (basedir) или в savedir.
        Возвращает фактическое место сохранения; при ошибках пишет причину в лог.
        """
        if not text:
            return False, u"отчёт пуст"
        cfg = getattr(renpy, "config", None)
        attempts = []
        basedir = _save_fixer_safe_cfg_get(cfg, "basedir", None)
        savedir = _save_fixer_safe_cfg_get(cfg, "savedir", None)
        if basedir:
            attempts.append((os.path.join(basedir, "save_fixer_report.txt"), u"save_fixer_report.txt (в папке игры)"))
        if savedir:
            attempts.append((os.path.join(savedir, "save_fixer_report.txt"), u"save_fixer_report.txt (в папке сохранений)"))
        for target, label in attempts:
            try:
                with io.open(target, "w", encoding="utf-8", newline="") as rf:
                    rf.write(text)
                return True, label
            except Exception as exc:
                _save_fixer_log(u"save_fixer: не удалось записать отчёт в {0}: {1}".format(
                    _save_fixer_to_text(target), _save_fixer_to_text(exc)
                ))
                continue
        return False, u"каталог недоступен для записи"

    def _save_fixer_save_last_report():
        """Записывает последний диагностический отчёт из памяти на диск по нажатию кнопки."""
        text = _save_fixer_session_get("_save_fixer_last_report", u"")
        return _save_fixer_write_report_text(text)

    def _save_fixer_new_report_data(slot):
        cfg = getattr(renpy, "config", None)
        try:
            ts = _save_fixer_to_text(datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        except Exception:
            ts = u"unknown"
        return {
            "timestamp": ts,
            "renpy_version": _save_fixer_get_engine_version(),
            "game_name": _save_fixer_to_text(_save_fixer_safe_cfg_get(cfg, "name", u"unknown")),
            "game_version": _save_fixer_to_text(_save_fixer_safe_cfg_get(cfg, "version", u"unknown")),
            "developer": bool(_save_fixer_safe_cfg_get(cfg, "developer", False)),
            "python_version": _save_fixer_to_text(sys.version.split()[0]),
            "slot": _save_fixer_to_text(slot or u"unknown"),
            "has_signatures": False,
            "savetoken_result": u"not_checked",
            "trigger": _save_fixer_session_get("_save_fixer_last_trigger", u"load_failed_label") or u"load_failed_label",
            "error": u"none",
            "traceback": _save_fixer_session_get("_save_fixer_last_exc_info", u"") or u"",
            "total_entries": 0,
            "rollback_limit": u"unknown",
            "rollback_block": u"unknown",
            "roots_count": 0,
            "roots_unknown_count": 0,
            "roots_unknown_samples": [],
            "stacks_before": None,
            "stacks_after": None,
            "indexed_orig_say": 0,
            "indexed_tl_say": 0,
            "indexed_labels_count": 0,
            "non_empty_say_entries": 0,
            "missing_samples": [],
            "remapped_samples": [],
            "tiers": {
                "tier1_exact": 0,
                "tier1_window": 0,
                "tier2_crossfile": 0,
                "tier3_fuzzy": 0,
                "tier5_tl_fallback": 0,
                "tier4_label": 0,
            },
            "tl_resolved_count": 0,
            "unmatched": 0,
            "remapped_count": 0,
            "tail_trimmed_count": 0,
            "removed_bad_returns": 0,
            "preserved_opaque": 0,
            "renamed_modules": [],
            "stubbed_classes": [],
            "missing_media": [],
            "outcome": u"FAILED",
            "reason": u"",
        }

    def _save_fixer_norm_path(path):
        """Нормализует путь скрипта: слеши /, удаление ./, ведущих /, префикса game/, коллапс .."""
        if not path:
            return u""
        s = _save_fixer_to_text(path).replace(u"\\", u"/")
        while u"//" in s:
            s = s.replace(u"//", u"/")
        s = s.lstrip(u"/")
        while s.startswith(u"./"):
            s = s[2:]
        if s.lower().startswith(u"game/"):
            s = s[5:]
        s = s.lstrip(u"/")
        if _save_fixer_posixpath is not None and s:
            try:
                s = _save_fixer_posixpath.normpath(s)
                if s == u".":
                    s = u""
            except Exception:
                pass
        return s

    def _save_fixer_basename(path):
        norm = _save_fixer_norm_path(path)
        return os.path.basename(norm) if norm else u""

    def _save_fixer_is_tl_path(fpath):
        """Возвращает True, если нормализованный путь относится к папке переводов tl/."""
        if not fpath:
            return False
        low = fpath.lower()
        return low.startswith(u"tl/") or u"/tl/" in low

    def _save_fixer_tl_lang_from_path(fpath):
        """Извлекает <lang> из tl/<lang>/...; если не получается — пустая строка."""
        if not fpath:
            return u""
        parts = fpath.split(u"/")
        if len(parts) >= 2 and parts[0].lower() == u"tl":
            return _save_fixer_to_text(parts[1])
        return u""

    def _save_fixer_resolve_tl_to_orig(node_key, namemap, tl_orig_map=None):
        if node_key is None or isinstance(node_key, _SAVE_FIXER_STR_TYPES):
            return node_key, False
        if not isinstance(node_key[0], _SAVE_FIXER_STR_TYPES):
            return node_key, False
        fpath = _save_fixer_norm_path(node_key[0])
        if not _save_fixer_is_tl_path(fpath):
            return node_key, False

        tl_node = namemap.get(node_key) if _save_fixer_is_mapping(namemap) else None
        if tl_node is None:
            return node_key, False
        ident = getattr(tl_node, "identifier", None)
        if not ident:
            return node_key, False

        orig_key = None
        try:
            script_obj = getattr(getattr(renpy, "game", None), "script", None)
            translator = getattr(script_obj, "translator", None) if script_obj is not None else None
            default_tl = getattr(translator, "default_translates", None) if translator is not None else None
            if _save_fixer_is_mapping(default_tl):
                orig_node = default_tl.get(ident)
                if orig_node is not None:
                    orig_key = _save_fixer_node_key(getattr(orig_node, "name", None))
        except Exception:
            orig_key = None

        if orig_key is None and tl_orig_map is not None:
            orig_key = tl_orig_map.get(ident)

        if orig_key is None or orig_key == node_key:
            return node_key, False
        if _save_fixer_is_critical_label(orig_key):
            return node_key, False
        if _save_fixer_is_entry_loadable(orig_key, namemap):
            return orig_key, True
        return node_key, False

    def _save_fixer_norm_text_keep_punct(text):
        if text is None:
            return u""
        s = _save_fixer_to_text(text)
        s = _SAVE_FIXER_TAG_RE.sub(u"", s)
        s = s.lower()
        s = _SAVE_FIXER_SPACE_RE.sub(u" ", s).strip()
        return s

    def _save_fixer_norm_text(text):
        if text is None:
            return u""
        s = _SAVE_FIXER_TAG_RE.sub(u"", _save_fixer_to_text(text))
        s = s.lower()
        s = _SAVE_FIXER_PUNCT_RE.sub(u" ", s)
        s = _SAVE_FIXER_SPACE_RE.sub(u" ", s).strip()
        return s

    def _save_fixer_is_mapping(obj):
        return obj is not None and hasattr(obj, "get") and hasattr(obj, "__contains__")

    def _save_fixer_is_namemap(obj):
        return obj is not None and hasattr(obj, "__contains__") and (hasattr(obj, "items") or hasattr(obj, "iteritems") or hasattr(obj, "__iter__"))

    def _save_fixer_iter_items(mapping):
        if hasattr(mapping, "iteritems"):
            return mapping.iteritems()
        if hasattr(mapping, "items"):
            return mapping.items()
        def _gen():
            for k in mapping:
                try:
                    yield k, mapping[k]
                except Exception:
                    continue
        return _gen()

    def _save_fixer_is_seq(obj):
        if obj is None or isinstance(obj, _SAVE_FIXER_STR_TYPES) or isinstance(obj, bytes):
            return False
        if _save_fixer_is_mapping(obj):
            return False
        return hasattr(obj, "__len__") and hasattr(obj, "__getitem__")

    def _save_fixer_is_hashable(obj):
        try:
            hash(obj)
            return True
        except TypeError:
            return False

    def _save_fixer_safe_in(key, container):
        if container is None or not _save_fixer_is_hashable(key):
            return False
        try:
            return key in container
        except TypeError:
            return False

    def _save_fixer_node_key(node_id):
        if isinstance(node_id, _SAVE_FIXER_STR_TYPES):
            return node_id if node_id else None
        if isinstance(node_id, tuple):
            return node_id if len(node_id) >= 1 and _save_fixer_is_hashable(node_id) else None
        if isinstance(node_id, list):
            if len(node_id) < 1:
                return None
            try:
                t = tuple(node_id)
            except TypeError:
                return None
            return t if _save_fixer_is_hashable(t) else None
        return None

    def _save_fixer_is_script_node_id(node_id):
        key = _save_fixer_node_key(node_id)
        if key is None:
            return False
        if isinstance(key, _SAVE_FIXER_STR_TYPES):
            return True
        if isinstance(key, tuple) and len(key) >= 1 and isinstance(key[0], _SAVE_FIXER_STR_TYPES):
            return True
        return False

    def _save_fixer_is_critical_label(node_id):
        key = _save_fixer_node_key(node_id)
        if key is None:
            return False
        if isinstance(key, _SAVE_FIXER_STR_TYPES):
            return _save_fixer_to_text(key) in _SAVE_FIXER_CRITICAL_LABELS
        if isinstance(key, tuple) and len(key) == 1 and isinstance(key[0], _SAVE_FIXER_STR_TYPES):
            return _save_fixer_to_text(key[0]) in _SAVE_FIXER_CRITICAL_LABELS
        return False

    def _save_fixer_extract_line_hint(node_id):
        if isinstance(node_id, (tuple, list)):
            if len(node_id) >= 3 and isinstance(node_id[2], _SAVE_FIXER_INT_TYPES):
                return node_id[2]
            if len(node_id) == 2 and isinstance(node_id[1], _SAVE_FIXER_INT_TYPES):
                return node_id[1]
        return None

    def _save_fixer_is_valid_node_id(node_id, namemap):
        key = _save_fixer_node_key(node_id)
        if key is None:
            return False
        if isinstance(key, _SAVE_FIXER_STR_TYPES):
            return _save_fixer_safe_in(key, namemap)
        if not isinstance(key[0], _SAVE_FIXER_STR_TYPES):
            return False
        return _save_fixer_safe_in(key, namemap)

    def _save_fixer_get_ctrl_exceptions():
        game_mod = getattr(renpy, "game", None)
        names = (
            "JumpException",
            "CallException",
            "RestartContext",
            "RestartTopContext",
            "FullRestartException",
            "UtterRestartException",
            "QuitException",
            "EndReplay",
        )
        found = []
        for exc_name in names:
            cls = getattr(game_mod, exc_name, None)
            if inspect.isclass(cls) and issubclass(cls, BaseException) and cls not in found:
                found.append(cls)
        return tuple(found)

    def _save_fixer_is_dangerous_global(module, name):
        mod_s = _save_fixer_to_text(module)
        name_s = _save_fixer_to_text(name)
        top_mod = mod_s.split(u".")[0] if mod_s else u""
        if top_mod in _SAVE_FIXER_DANGEROUS_MODULES:
            return True
        if (mod_s, name_s) in _SAVE_FIXER_DANGEROUS_GLOBALS:
            return True
        return False

    def _save_fixer_make_missing_stub(stub_cache, module, name):
        """Создаёт безопасный кэшируемый класс-заглушку для удалённого класса/модуля.

        Возвращаемый атрибут — callable-объект с __bool__/__nonzero__ == False:
          - obj.removed_method()  -> None (не падает TypeError);
          - if obj.removed_flag:  -> False (не включает лишний HUD/иконки/шкалы).
        """
        key = (_save_fixer_to_text(module), _save_fixer_to_text(name))
        if key in stub_cache:
            return stub_cache[key]

        rev_mod = getattr(renpy, "revertable", None)
        base_cls = getattr(rev_mod, "RevertableObject", None)
        if base_cls is None or not inspect.isclass(base_cls):
            base_cls = object

        def _stub_setstate(self, state):
            if isinstance(state, dict):
                try:
                    self.__dict__.update(state)
                except Exception:
                    self._sf_stub_state = state
            elif isinstance(state, tuple):
                for part in state:
                    if isinstance(part, dict):
                        try:
                            self.__dict__.update(part)
                        except Exception:
                            pass
                self._sf_stub_state = state
            else:
                self._sf_stub_state = state

        class _SaveFixerStubCallable(object):
            __slots__ = ("_sf_stub_attr", "_sf_stub_owner")

            def __init__(self, attr_name, owner):
                self._sf_stub_attr = attr_name
                self._sf_stub_owner = owner

            def __call__(self, *args, **kwargs):
                return None

            def __bool__(self):
                return False

            def __nonzero__(self):
                return False

            def __repr__(self):
                return "<SaveFixerStubCallable {0}>".format(
                    _save_fixer_to_text(self._sf_stub_attr)
                )

        def _stub_getattr(self, attr):
            if attr.startswith("__") and attr.endswith("__"):
                raise AttributeError(attr)
            if attr.startswith("_sf_"):
                raise AttributeError(attr)
            return _SaveFixerStubCallable(attr, self)

        def _stub_rollback(self, *args, **kwargs):
            if args and isinstance(args[0], dict):
                try:
                    self.__dict__.clear()
                    self.__dict__.update(args[0])
                except Exception:
                    pass

        def _stub_repr(self):
            return u"<SaveFixerStub {0}.{1}>".format(
                _save_fixer_to_text(module), _save_fixer_to_text(name)
            )

        safe_name = "_SaveFixerStub_" + _save_fixer_safe_ascii_name(name)
        mod_name = _save_fixer_safe_ascii_name(module) if module else "save_fixer_stub"

        stub_cls = type(safe_name, (base_cls,), {
            "__module__": mod_name,
            "__setstate__": _stub_setstate,
            "__getattr__": _stub_getattr,
            "__repr__": _stub_repr,
            "_rollback": _stub_rollback,
            "_sf_is_stub": True,
        })
        stub_cache[key] = stub_cls
        return stub_cls

    def _save_fixer_safe_loads(log_data, allow_stubs=True):
        renamed_hits = []
        stubbed_hits = []
        stub_cache = {}
        base_unpickler = pickle.Unpickler
        compat_mod = getattr(getattr(renpy, "compat", None), "pickle", None)
        compat_cls = getattr(compat_mod, "Unpickler", None) if compat_mod is not None else None
        if compat_cls is not None and inspect.isclass(compat_cls):
            base_unpickler = compat_cls

        class _LocalSafeUnpickler(base_unpickler):
            def find_class(self, module, name):
                target_mod = module
                for old_prefix, new_prefix in _SAVE_FIXER_MODULE_RENAMES:
                    if module == old_prefix or module.startswith(old_prefix + "."):
                        target_mod = new_prefix + module[len(old_prefix):]
                        hit = u"{0} -> {1}".format(_save_fixer_to_text(module), _save_fixer_to_text(target_mod))
                        if hit not in renamed_hits:
                            renamed_hits.append(hit)
                        break

                if _save_fixer_is_dangerous_global(module, name) or _save_fixer_is_dangerous_global(target_mod, name):
                    raise ValueError(u"Blocked unsafe pickle global: {0}.{1}".format(
                        _save_fixer_to_text(module), _save_fixer_to_text(name)
                    ))

                try:
                    return base_unpickler.find_class(self, target_mod, name)
                except TypeError:
                    try:
                        return base_unpickler.find_class(target_mod, name)
                    except (ImportError, AttributeError):
                        if not allow_stubs:
                            raise
                        stub_label = u"{0}.{1}".format(_save_fixer_to_text(module), _save_fixer_to_text(name))
                        if stub_label not in stubbed_hits:
                            stubbed_hits.append(stub_label)
                        return _save_fixer_make_missing_stub(stub_cache, target_mod, name)
                except (ImportError, AttributeError):
                    if not allow_stubs:
                        raise
                    stub_label = u"{0}.{1}".format(_save_fixer_to_text(module), _save_fixer_to_text(name))
                    if stub_label not in stubbed_hits:
                        stubbed_hits.append(stub_label)
                    return _save_fixer_make_missing_stub(stub_cache, target_mod, name)

        obj = _LocalSafeUnpickler(io.BytesIO(log_data)).load()
        return obj, renamed_hits, stubbed_hits

    def _save_fixer_get_deleted_sentinel():
        if _save_fixer_deleted_sentinel_cache[1]:
            return _save_fixer_deleted_sentinel_cache[0]
        rb_mod = getattr(renpy, "rollback", None)
        val = getattr(rb_mod, "deleted", None) if rb_mod is not None else None
        _save_fixer_deleted_sentinel_cache[0] = val
        _save_fixer_deleted_sentinel_cache[1] = True
        return val

    def _save_fixer_is_deleted(val, deleted_sentinel):
        if val is None:
            return False
        if deleted_sentinel is not None and val is deleted_sentinel:
            return True
        if type(val).__name__ == "Sentinel":
            if getattr(val, "name", None) in ("deleted", u"deleted"):
                return True
        return False

    def _save_fixer_get_say_info(rb, deleted_sentinel=None):
        if deleted_sentinel is None:
            deleted_sentinel = _save_fixer_get_deleted_sentinel()
        stores = getattr(rb, "stores", None)
        if not _save_fixer_is_mapping(stores):
            return False, None, False, None
        st = stores.get("store")
        if not _save_fixer_is_mapping(st):
            return False, None, False, None

        who_present = "_last_say_who" in st
        who = None
        if who_present:
            raw_who = st.get("_last_say_who")
            if _save_fixer_is_deleted(raw_who, deleted_sentinel):
                who_present = False
            elif raw_who is not None:
                who = _save_fixer_to_text(raw_who)

        what_present = "_last_say_what" in st
        what = None
        if what_present:
            raw_what = st.get("_last_say_what")
            if _save_fixer_is_deleted(raw_what, deleted_sentinel):
                what_present = False
            elif raw_what is not None:
                what = _save_fixer_to_text(raw_what)

        return who_present, who, what_present, what

    def _save_fixer_extract_say_table(entries, roots=None):
        deleted_sentinel = _save_fixer_get_deleted_sentinel()
        n = len(entries)
        result = [(None, None)] * n

        cur_who = None
        cur_what = None
        if _save_fixer_is_mapping(roots):
            rw = None
            rt = None
            if "store._last_say_who" in roots:
                rw = roots.get("store._last_say_who")
            else:
                try:
                    rw = roots.get(("store", "_last_say_who"))
                except Exception:
                    rw = None
            if "store._last_say_what" in roots:
                rt = roots.get("store._last_say_what")
            else:
                try:
                    rt = roots.get(("store", "_last_say_what"))
                except Exception:
                    rt = None
            if not _save_fixer_is_deleted(rw, deleted_sentinel) and rw is not None:
                cur_who = _save_fixer_to_text(rw)
            if not _save_fixer_is_deleted(rt, deleted_sentinel) and rt is not None:
                cur_what = _save_fixer_to_text(rt)

        for i in range(n - 1, -1, -1):
            result[i] = (cur_who, cur_what)
            who_present, who, what_present, what = _save_fixer_get_say_info(entries[i], deleted_sentinel)
            if who_present:
                cur_who = who
            if what_present:
                cur_what = what

        return result

    def _save_fixer_build_index(namemap):
        say_type = getattr(getattr(renpy, "ast", None), "Say", None)
        index = {
            "by_exact": {},
            "by_punct": {},
            "by_norm": {},
            "by_base_punct": {},
            "by_base_norm": {},
            "by_global_exact": {},
            "by_global_punct": {},
            "by_global_norm": {},
            "by_tl_base_punct": {},
            "by_tl_base_norm": {},
            "by_tl_global_exact": {},
            "by_tl_global_punct": {},
            "by_tl_global_norm": {},
            "seq_by_file": {},
            "seq_by_base": {},
            "labels": [],
            "tl_orig_map": {},
            "orig_say_count": 0,
            "tl_say_count": 0,
        }
        for k, v in _save_fixer_iter_items(namemap):
            if isinstance(k, _SAVE_FIXER_STR_TYPES) and k and not k.startswith("_save_fixer_"):
                if not _save_fixer_is_critical_label(k):
                    index["labels"].append(k)
            ident = getattr(v, "identifier", None)
            if ident and getattr(v, "language", None) is None:
                orig_k = _save_fixer_node_key(getattr(v, "name", k))
                if orig_k is not None and not isinstance(orig_k, _SAVE_FIXER_STR_TYPES):
                    index["tl_orig_map"][ident] = orig_k
            if say_type is not None and not isinstance(v, say_type):
                continue
            if say_type is None and not (hasattr(v, "name") and hasattr(v, "who") and hasattr(v, "what")):
                continue
            node_name = getattr(v, "name", k)
            node_key = _save_fixer_node_key(node_name)
            if node_key is None or isinstance(node_key, _SAVE_FIXER_STR_TYPES):
                continue
            if _save_fixer_is_critical_label(node_key):
                continue
            fpath = _save_fixer_norm_path(node_key[0])
            flow = fpath.lower()
            if flow.startswith(u"common/") or flow.startswith(u"renpy/common/") or flow.startswith(u"renpy/"):
                continue
            is_tl_node = _save_fixer_is_tl_path(fpath)
            base = _save_fixer_basename(fpath)
            raw_who = getattr(v, "who", None)
            who = _save_fixer_to_text(raw_who) if raw_who is not None else None
            what = _save_fixer_to_text(getattr(v, "what", u""))
            pwhat = _save_fixer_norm_text_keep_punct(what)
            nwhat = _save_fixer_norm_text(what)
            linenum = getattr(v, "linenumber", None)
            if not isinstance(linenum, _SAVE_FIXER_INT_TYPES):
                linenum = _save_fixer_extract_line_hint(node_key) or 0
            lang = getattr(v, "language", None)
            if lang is None:
                lang = _save_fixer_tl_lang_from_path(fpath)
            lang_s = _save_fixer_to_text(lang) if lang is not None else u""

            entry = {
                "name": node_key,
                "file": fpath,
                "base": base,
                "who": who,
                "what": what,
                "pwhat": pwhat,
                "nwhat": nwhat,
                "line": linenum,
                "identifier": _save_fixer_to_text(ident) if ident else u"",
                "lang": lang_s,
            }

            if is_tl_node:
                index["tl_say_count"] += 1
                index["by_tl_base_punct"].setdefault((base, who, pwhat), []).append(entry)
                index["by_tl_base_norm"].setdefault((base, who, nwhat), []).append(entry)
                index["by_tl_global_exact"].setdefault((who, what), []).append(entry)
                index["by_tl_global_punct"].setdefault((who, pwhat), []).append(entry)
                if len(nwhat) >= 8:
                    index["by_tl_global_norm"].setdefault((who, nwhat), []).append(entry)
            else:
                index["orig_say_count"] += 1
                index["by_exact"].setdefault((fpath, who, what), []).append(entry)
                index["by_punct"].setdefault((fpath, who, pwhat), []).append(entry)
                index["by_norm"].setdefault((fpath, who, nwhat), []).append(entry)
                index["by_base_punct"].setdefault((base, who, pwhat), []).append(entry)
                index["by_base_norm"].setdefault((base, who, nwhat), []).append(entry)
                index["by_global_exact"].setdefault((who, what), []).append(entry)
                index["by_global_punct"].setdefault((who, pwhat), []).append(entry)
                if len(nwhat) >= 8:
                    index["by_global_norm"].setdefault((who, nwhat), []).append(entry)

            say_filter = _save_fixer_safe_cfg_get(getattr(renpy, "config", None), "say_menu_text_filter", None)
            if callable(say_filter):
                try:
                    fwhat = _save_fixer_to_text(say_filter(what))
                except Exception:
                    fwhat = what
                if fwhat != what:
                    fpwhat = _save_fixer_norm_text_keep_punct(fwhat)
                    fnwhat = _save_fixer_norm_text(fwhat)
                    if is_tl_node:
                        index["by_tl_base_punct"].setdefault((base, who, fpwhat), []).append(entry)
                        index["by_tl_base_norm"].setdefault((base, who, fnwhat), []).append(entry)
                        index["by_tl_global_exact"].setdefault((who, fwhat), []).append(entry)
                        index["by_tl_global_punct"].setdefault((who, fpwhat), []).append(entry)
                        if len(fnwhat) >= 8:
                            index["by_tl_global_norm"].setdefault((who, fnwhat), []).append(entry)
                    else:
                        index["by_exact"].setdefault((fpath, who, fwhat), []).append(entry)
                        index["by_punct"].setdefault((fpath, who, fpwhat), []).append(entry)
                        index["by_norm"].setdefault((fpath, who, fnwhat), []).append(entry)
                        index["by_base_punct"].setdefault((base, who, fpwhat), []).append(entry)
                        index["by_base_norm"].setdefault((base, who, fnwhat), []).append(entry)
                        index["by_global_exact"].setdefault((who, fwhat), []).append(entry)
                        index["by_global_punct"].setdefault((who, fpwhat), []).append(entry)
                        if len(fnwhat) >= 8:
                            index["by_global_norm"].setdefault((who, fnwhat), []).append(entry)

            index["seq_by_file"].setdefault(fpath, []).append(entry)
            index["seq_by_base"].setdefault(base, []).append(entry)

        for seq in index["seq_by_file"].values():
            seq.sort(key=lambda e: e["line"])
        for seq in index["seq_by_base"].values():
            seq.sort(key=lambda e: (e["file"], e["line"]))

        for seq in index["seq_by_file"].values():
            for pos, entry in enumerate(seq):
                entry["_pos"] = pos
        for seq in index["seq_by_base"].values():
            for pos, entry in enumerate(seq):
                entry["_base_pos"] = pos

        return index

    def _save_fixer_get_neighbors(say_table, idx, radius=3):
        prev_ctx = []
        next_ctx = []
        n = len(say_table)
        start = max(0, idx - radius)
        for j in range(start, idx):
            w, t = say_table[j]
            if t is not None:
                item = (w, _save_fixer_norm_text_keep_punct(t))
                if not prev_ctx or prev_ctx[-1] != item:
                    prev_ctx.append(item)
        end = min(n, idx + radius + 1)
        for j in range(idx + 1, end):
            w, t = say_table[j]
            if t is not None:
                item = (w, _save_fixer_norm_text_keep_punct(t))
                if not next_ctx or next_ctx[-1] != item:
                    next_ctx.append(item)
        return prev_ctx[-3:], next_ctx[:3]

    def _save_fixer_pick_candidate(candidates, seq, prev_ctx, next_ctx, pos_key="_pos", require_context=False):
        safe_cands = [e for e in candidates if not _save_fixer_is_critical_label(e["name"])]
        if not safe_cands:
            return None

        if len(safe_cands) == 1 and not require_context:
            return safe_cands[0]["name"]

        best_entry = None
        best_score = 0
        tied = False

        for entry in safe_cands:
            score = 0
            pos = entry.get(pos_key)
            if seq is not None and isinstance(pos, _SAVE_FIXER_INT_TYPES):
                for offset, expected in enumerate(reversed(prev_ctx), 1):
                    p = pos - offset
                    if p >= 0:
                        actual = (seq[p]["who"], seq[p]["pwhat"])
                        if actual == expected:
                            score += 10 - offset
                for offset, expected in enumerate(next_ctx, 1):
                    p = pos + offset
                    if p < len(seq):
                        actual = (seq[p]["who"], seq[p]["pwhat"])
                        if actual == expected:
                            score += 10 - offset

            if score > best_score:
                best_score = score
                best_entry = entry
                tied = False
            elif score == best_score and score > 0:
                tied = True

        if best_entry is None or best_score <= 0 or tied:
            return None
        return best_entry["name"]

    def _save_fixer_pick_candidate_global(candidates, seq_by_file, prev_ctx, next_ctx, namemap, require_context=False):
        safe_cands = [
            e for e in candidates
            if not _save_fixer_is_critical_label(e["name"])
            and _save_fixer_is_entry_loadable(e["name"], namemap)
        ]
        if not safe_cands:
            return None
        if len(safe_cands) == 1 and not require_context:
            return safe_cands[0]["name"]

        best_entry = None
        best_score = 0
        tied = False

        for entry in safe_cands:
            seq = seq_by_file.get(entry.get("file"))
            pos = entry.get("_pos")
            score = 0
            if seq is not None and isinstance(pos, _SAVE_FIXER_INT_TYPES):
                for offset, expected in enumerate(reversed(prev_ctx), 1):
                    p = pos - offset
                    if p >= 0:
                        if (seq[p]["who"], seq[p]["pwhat"]) == expected:
                            score += 10 - offset
                for offset, expected in enumerate(next_ctx, 1):
                    p = pos + offset
                    if p < len(seq):
                        if (seq[p]["who"], seq[p]["pwhat"]) == expected:
                            score += 10 - offset
            if score > best_score:
                best_score = score
                best_entry = entry
                tied = False
            elif score == best_score and score > 0:
                tied = True

        if best_entry is None or best_score <= 0 or tied:
            return None
        return best_entry["name"]

    def _save_fixer_get_preferred_language():
        """Возвращает текущий язык игры (preferences.language) или пустую строку."""
        try:
            prefs = getattr(renpy.game, "preferences", None)
            lang = getattr(prefs, "language", None) if prefs is not None else None
            return _save_fixer_to_text(lang) if lang else u""
        except Exception:
            return u""

    def _save_fixer_pick_tl_candidate(candidates, namemap, prev_ctx=None, next_ctx=None, require_context=False):
        """Выбор tl-кандидата среди нескольких:
          - отбрасываем критические и не-loadable;
          - при require_context=True требуем, чтобы контекст был непуст (хотя бы одна соседняя реплика);
          - кандидаты с ОДИНАКОВЫМ НЕПУСТЫМ identifier — не ничья (один узел в разных языках);
          - при РАЗНЫХ identifier: если язык не задан — None (отказ), иначе предпочесть текущий язык;
          - если после этого остался один кандидат — вернуть его; если несколько — None.
        """
        if not candidates:
            return None
        safe_cands = [
            e for e in candidates
            if not _save_fixer_is_critical_label(e["name"])
            and _save_fixer_is_entry_loadable(e["name"], namemap)
        ]
        if not safe_cands:
            return None

        if require_context:
            ctx_prev = prev_ctx or []
            ctx_next = next_ctx or []
            if not ctx_prev and not ctx_next:
                return None

        if len(safe_cands) == 1:
            return safe_cands[0]["name"]

        idents = set()
        for e in safe_cands:
            ident = e.get("identifier") or u""
            if ident:
                idents.add(ident)
        if len(idents) == 1 and all(e.get("identifier") for e in safe_cands):
            pref_lang = _save_fixer_get_preferred_language()
            if pref_lang:
                for e in safe_cands:
                    if e.get("lang") == pref_lang:
                        return e["name"]
            return safe_cands[0]["name"]

        pref_lang = _save_fixer_get_preferred_language()
        if not pref_lang:
            return None
        lang_cands = [e for e in safe_cands if e.get("lang") == pref_lang]
        if len(lang_cands) == 1:
            return lang_cands[0]["name"]
        return None

    def _save_fixer_tier4_label_fallback(cur_key, ctx, index, namemap):
        """Tier 4: запасной поиск ближайшей существующей строковой метки
        по return_stack, базовому имени файла или префиксу старого имени метки.
        При неоднозначности возвращает None (отказ от угадывания).
        """
        labels = index.get("labels", [])
        if not labels:
            return None

        ret_stack = getattr(ctx, "return_stack", None)
        if _save_fixer_is_seq(ret_stack):
            for ret_id in reversed(ret_stack):
                if isinstance(ret_id, _SAVE_FIXER_STR_TYPES) and not _save_fixer_is_critical_label(ret_id):
                    if _save_fixer_is_entry_loadable(ret_id, namemap):
                        return ret_id

        stem = u""
        if isinstance(cur_key, tuple) and len(cur_key) >= 1 and isinstance(cur_key[0], _SAVE_FIXER_STR_TYPES):
            bname = _save_fixer_basename(cur_key[0])
            stem = os.path.splitext(bname)[0].lower()
        elif isinstance(cur_key, _SAVE_FIXER_STR_TYPES):
            stem = _save_fixer_to_text(cur_key).lower()

        if stem and len(stem) >= 4:
            exact_hits = []
            for lbl in labels:
                ll = _save_fixer_to_text(lbl).lower()
                if ll == stem or ll.startswith(stem + u"_") or (u"_" + stem) in ll:
                    if _save_fixer_is_entry_loadable(lbl, namemap):
                        exact_hits.append(lbl)
            if len(exact_hits) == 1:
                return exact_hits[0]
            if exact_hits:
                return None

        return None

    def _save_fixer_window_match(seq, prev_ctx, next_ctx=None):
        """Ищет единственное строгое совпадение окна предыдущих реплик в файле.
        Ужесточено:
          - min win_len = 2 (win_len=1 слишком легко даёт ложные совпадения);
          - если передан next_ctx, требует совпадения хотя бы одной реплики после кандидата.
        Возвращает name (str) или None.
        """
        if not seq or not prev_ctx or len(prev_ctx) < 2:
            return None
        max_win = min(3, len(prev_ctx))
        for win_len in range(max_win, 1, -1):
            window = prev_ctx[-win_len:]
            matches = []
            for pos in range(win_len, len(seq)):
                ok = True
                for k in range(win_len):
                    e = seq[pos - win_len + k]
                    if (e["who"], e["pwhat"]) != window[k]:
                        ok = False
                        break
                if not ok:
                    continue
                if _save_fixer_is_critical_label(seq[pos]["name"]):
                    continue
                if next_ctx:
                    expected_next = next_ctx[0]
                    if pos + 1 >= len(seq):
                        continue
                    actual_next = (seq[pos + 1]["who"], seq[pos + 1]["pwhat"])
                    if actual_next != expected_next:
                        continue
                matches.append(seq[pos])
            if len(matches) == 1:
                return matches[0]["name"]
        return None

    def _save_fixer_is_entry_loadable(node_id, namemap):
        script_obj = getattr(getattr(renpy, "game", None), "script", None)
        has_label_fn = getattr(script_obj, "has_label", None)
        if callable(has_label_fn):
            if node_id is None:
                return False
            try:
                return bool(has_label_fn(node_id))
            except Exception:
                return False
        return _save_fixer_is_valid_node_id(node_id, namemap)

    def _save_fixer_has_loadable_point(log, namemap):
        entries = getattr(log, "log", None)
        if not _save_fixer_is_seq(entries) or len(entries) == 0:
            return False
        for rb in entries:
            ctx = getattr(rb, "context", None)
            cur = getattr(ctx, "current", None) if ctx is not None else None
            if _save_fixer_is_entry_loadable(cur, namemap):
                return True
        return False

    def _save_fixer_clean_call_stacks(ctx, namemap, resolved_map):
        """Синхронно очищает return_stack и параллельные стеки Ren'Py:
        call_location_stack, dynamic_stack (длина len(return_stack) + 2) и abnormal_stack.
        При нарушенном инварианте длины обрезает/усекает безопасно, а не игнорирует.
        """
        ret_stack = getattr(ctx, "return_stack", None)
        if not _save_fixer_is_seq(ret_stack) or len(ret_stack) == 0:
            return 0, 0

        n = len(ret_stack)
        call_loc_stack = getattr(ctx, "call_location_stack", None)
        dyn_stack = getattr(ctx, "dynamic_stack", None)
        abn_stack = getattr(ctx, "abnormal_stack", None)

        has_call_loc = _save_fixer_is_seq(call_loc_stack) and len(call_loc_stack) >= n
        has_dyn = _save_fixer_is_seq(dyn_stack) and len(dyn_stack) >= n + 2
        has_abn = _save_fixer_is_seq(abn_stack) and len(abn_stack) >= n

        new_ret = []
        new_call_loc = [] if has_call_loc else None
        new_dyn = [dyn_stack[0], dyn_stack[1]] if has_dyn else None
        new_abn = [] if has_abn else None

        cleaned = 0
        opaque_kept = 0

        for idx, ret_id in enumerate(ret_stack):
            keep_item = None
            keep = False

            if not _save_fixer_is_script_node_id(ret_id):
                keep = True
                keep_item = ret_id
                opaque_kept += 1
            elif _save_fixer_is_valid_node_id(ret_id, namemap):
                keep = True
                keep_item = ret_id
            else:
                ret_key = _save_fixer_node_key(ret_id)
                if ret_key is not None and _save_fixer_safe_in(ret_key, resolved_map):
                    target = resolved_map[ret_key]
                    if not _save_fixer_is_critical_label(target):
                        keep = True
                        keep_item = target
                        cleaned += 1
                    else:
                        keep = True
                        keep_item = ret_id
                else:
                    cleaned += 1

            if keep:
                new_ret.append(keep_item)
                if has_call_loc:
                    new_call_loc.append(call_loc_stack[idx])
                if has_dyn:
                    new_dyn.append(dyn_stack[idx + 2])
                if has_abn:
                    new_abn.append(abn_stack[idx])

        ctx.return_stack = new_ret
        if has_call_loc:
            ctx.call_location_stack = new_call_loc
        if has_dyn:
            ctx.dynamic_stack = new_dyn
        if has_abn:
            ctx.abnormal_stack = new_abn

        return cleaned, opaque_kept

    def _save_fixer_rollback_roots_in_memory(removed_entries, roots):
        if not _save_fixer_is_mapping(roots) or not removed_entries:
            return
        deleted_sentinel = _save_fixer_get_deleted_sentinel()
        for rb in reversed(removed_entries):
            stores = getattr(rb, "stores", None)
            if not _save_fixer_is_mapping(stores):
                continue
            for store_name, changes in _save_fixer_iter_items(stores):
                if not _save_fixer_is_mapping(changes):
                    continue
                prefix = _save_fixer_to_text(store_name) + u"."
                for var_name, old_val in _save_fixer_iter_items(changes):
                    key = prefix + _save_fixer_to_text(var_name)
                    if _save_fixer_is_deleted(old_val, deleted_sentinel):
                        try:
                            if key in roots:
                                del roots[key]
                        except Exception:
                            pass
                    else:
                        try:
                            roots[key] = old_val
                        except Exception:
                            pass

    def _save_fixer_collect_unknown_root_keys(roots, max_samples=30):
        """Read-only: возвращает (count, samples) ключей roots, которых нет в текущем
        renpy.store. Префикс 'store.' отрезается; подсторы (store.sub.foo) пропускаются.
        Ничего в roots не изменяется и не удаляется.
        """
        samples = []
        count = 0
        if not _save_fixer_is_mapping(roots):
            return 0, samples
        for k in roots.keys():
            name = None
            if isinstance(k, _SAVE_FIXER_STR_TYPES):
                s = _save_fixer_to_text(k)
                if s.startswith(u"store."):
                    name = s[len(u"store."):]
                else:
                    continue
            elif isinstance(k, tuple) and len(k) == 2 and isinstance(k[0], _SAVE_FIXER_STR_TYPES):
                if _save_fixer_to_text(k[0]) == u"store":
                    name = _save_fixer_to_text(k[1])
                else:
                    continue
            else:
                continue
            if not name:
                continue
            if u"." in name:
                continue
            try:
                exists = hasattr(renpy.store, name)
            except Exception:
                exists = True
            if not exists:
                count += 1
                if len(samples) < max_samples:
                    samples.append(u"store." + name)
        return count, samples

    def _save_fixer_remap_log(log, namemap, roots=None):
        index = _save_fixer_build_index(namemap)
        entries = getattr(log, "log", None)
        if not _save_fixer_is_seq(entries):
            return {
                "remapped": 0,
                "valid": 0,
                "unresolved": 0,
                "return_cleaned": 0,
                "return_opaque_kept": 0,
                "rolled_back": 0,
                "tl_resolved_count": 0,
                "indexed_orig_say": index.get("orig_say_count", 0),
                "indexed_tl_say": index.get("tl_say_count", 0),
                "indexed_labels_count": len(index.get("labels", [])),
                "non_empty_say_entries": 0,
                "tiers": {
                    "tier1_exact": 0,
                    "tier1_window": 0,
                    "tier2_crossfile": 0,
                    "tier3_fuzzy": 0,
                    "tier5_tl_fallback": 0,
                    "tier4_label": 0,
                },
                "primary_tier": u"none",
                "stacks_before": None,
                "stacks_after": None,
                "missing_samples": [],
                "remapped_samples": [],
            }

        stats = {
            "remapped": 0,
            "valid": 0,
            "unresolved": 0,
            "return_cleaned": 0,
            "return_opaque_kept": 0,
            "rolled_back": 0,
            "tiers": {
                "tier1_exact": 0,
                "tier1_window": 0,
                "tier2_crossfile": 0,
                "tier3_fuzzy": 0,
                "tier5_tl_fallback": 0,
                "tier4_label": 0,
            },
            "primary_tier": u"none",
            "tl_resolved_count": 0,
            "indexed_orig_say": index.get("orig_say_count", 0),
            "indexed_tl_say": index.get("tl_say_count", 0),
            "indexed_labels_count": len(index.get("labels", [])),
            "non_empty_say_entries": 0,
            "stacks_before": None,
            "stacks_after": None,
            "missing_samples": [],
            "remapped_samples": [],
        }
        missing_seen = set()
        resolved_map = {}
        say_table = _save_fixer_extract_say_table(entries, roots)
        non_empty_count = 0
        for _w, _t in say_table:
            if _t is not None and _t != u"":
                non_empty_count += 1
        stats["non_empty_say_entries"] = non_empty_count
        if len(entries) > 0:
            stats["stacks_before"] = _save_fixer_stack_lengths(getattr(entries[-1], "context", None))

        for i, rb in enumerate(entries):
            ctx = getattr(rb, "context", None)
            if ctx is None:
                continue

            current = getattr(ctx, "current", None)
            if _save_fixer_is_valid_node_id(current, namemap):
                stats["valid"] += 1
                continue

            cur_key = _save_fixer_node_key(current)
            if cur_key is None:
                stats["unresolved"] += 1
                continue

            if _save_fixer_is_critical_label(cur_key):
                stats["unresolved"] += 1
                continue

            if isinstance(cur_key, _SAVE_FIXER_STR_TYPES):
                fpath = u""
                base = u""
            elif isinstance(cur_key[0], _SAVE_FIXER_STR_TYPES):
                fpath = _save_fixer_norm_path(cur_key[0])
                base = _save_fixer_basename(fpath)
            else:
                stats["unresolved"] += 1
                continue

            who, what = say_table[i]
            pwhat = _save_fixer_norm_text_keep_punct(what)
            nwhat = _save_fixer_norm_text(what)
            prev_ctx, next_ctx = _save_fixer_get_neighbors(say_table, i)
            seq_file = index["seq_by_file"].get(fpath) if fpath else None
            seq_base = index["seq_by_base"].get(base) if base else None

            new_node = None
            matched_tier = None

            if fpath and what is not None:
                cands = index["by_exact"].get((fpath, who, what))
                if cands:
                    new_node = _save_fixer_pick_candidate(cands, seq_file, prev_ctx, next_ctx)
                    if new_node is not None:
                        matched_tier = "tier1_exact"

            if new_node is None and fpath and pwhat:
                cands = index["by_punct"].get((fpath, who, pwhat))
                if cands:
                    new_node = _save_fixer_pick_candidate(cands, seq_file, prev_ctx, next_ctx)
                    if new_node is not None:
                        matched_tier = "tier1_exact"

            if new_node is None and seq_file and prev_ctx:
                new_node = _save_fixer_window_match(seq_file, prev_ctx, next_ctx)
                if new_node is not None:
                    matched_tier = "tier1_window"

            if new_node is None and base and pwhat:
                cands = index["by_base_punct"].get((base, who, pwhat))
                if cands:
                    new_node = _save_fixer_pick_candidate(cands, seq_base, prev_ctx, next_ctx, pos_key="_base_pos")
                    if new_node is not None:
                        matched_tier = "tier2_crossfile"

            if new_node is None and what is not None:
                cands = index["by_global_exact"].get((who, what))
                if cands:
                    new_node = _save_fixer_pick_candidate_global(cands, index["seq_by_file"], prev_ctx, next_ctx, namemap)
                    if new_node is not None:
                        matched_tier = "tier2_crossfile"

            if new_node is None and pwhat:
                cands = index["by_global_punct"].get((who, pwhat))
                if cands:
                    new_node = _save_fixer_pick_candidate_global(cands, index["seq_by_file"], prev_ctx, next_ctx, namemap)
                    if new_node is not None:
                        matched_tier = "tier2_crossfile"

            if new_node is None and fpath and nwhat and len(nwhat) >= 8:
                cands = index["by_norm"].get((fpath, who, nwhat))
                if cands:
                    new_node = _save_fixer_pick_candidate(cands, seq_file, prev_ctx, next_ctx, require_context=True)
                    if new_node is not None:
                        matched_tier = "tier3_fuzzy"

            if new_node is None and base and nwhat and len(nwhat) >= 8:
                cands = index["by_base_norm"].get((base, who, nwhat))
                if cands:
                    new_node = _save_fixer_pick_candidate(cands, seq_base, prev_ctx, next_ctx, pos_key="_base_pos", require_context=True)
                    if new_node is not None:
                        matched_tier = "tier3_fuzzy"

            if new_node is None and nwhat and len(nwhat) >= 8:
                cands = index["by_global_norm"].get((who, nwhat))
                if cands:
                    new_node = _save_fixer_pick_candidate_global(cands, index["seq_by_file"], prev_ctx, next_ctx, namemap, require_context=True)
                    if new_node is not None:
                        matched_tier = "tier3_fuzzy"

            if new_node is None and base and pwhat:
                cands = index["by_tl_base_punct"].get((base, who, pwhat))
                if cands:
                    new_node = _save_fixer_pick_tl_candidate(cands, namemap, prev_ctx=prev_ctx, next_ctx=next_ctx, require_context=False)
                    if new_node is not None:
                        matched_tier = "tier5_tl_fallback"
            if new_node is None and base and nwhat and len(nwhat) >= 8:
                cands = index["by_tl_base_norm"].get((base, who, nwhat))
                if cands:
                    new_node = _save_fixer_pick_tl_candidate(cands, namemap, prev_ctx=prev_ctx, next_ctx=next_ctx, require_context=True)
                    if new_node is not None:
                        matched_tier = "tier5_tl_fallback"
            if new_node is None and what is not None:
                cands = index["by_tl_global_exact"].get((who, what))
                if cands:
                    new_node = _save_fixer_pick_tl_candidate(cands, namemap, prev_ctx=prev_ctx, next_ctx=next_ctx, require_context=False)
                    if new_node is not None:
                        matched_tier = "tier5_tl_fallback"
            if new_node is None and pwhat:
                cands = index["by_tl_global_punct"].get((who, pwhat))
                if cands:
                    new_node = _save_fixer_pick_tl_candidate(cands, namemap, prev_ctx=prev_ctx, next_ctx=next_ctx, require_context=False)
                    if new_node is not None:
                        matched_tier = "tier5_tl_fallback"
            if new_node is None and nwhat and len(nwhat) >= 8:
                cands = index["by_tl_global_norm"].get((who, nwhat))
                if cands:
                    new_node = _save_fixer_pick_tl_candidate(cands, namemap, prev_ctx=prev_ctx, next_ctx=next_ctx, require_context=True)
                    if new_node is not None:
                        matched_tier = "tier5_tl_fallback"

            if new_node is None and i == len(entries) - 1:
                new_node = _save_fixer_tier4_label_fallback(cur_key, ctx, index, namemap)
                if new_node is not None:
                    matched_tier = "tier4_label"

            if new_node is not None and not _save_fixer_is_critical_label(new_node) and _save_fixer_is_entry_loadable(new_node, namemap):
                orig_node, tl_resolved = _save_fixer_resolve_tl_to_orig(new_node, namemap, index.get("tl_orig_map"))
                if tl_resolved:
                    new_node = orig_node
                    stats["tl_resolved_count"] += 1
                if _save_fixer_is_hashable(cur_key):
                    resolved_map[cur_key] = new_node
                ctx.current = new_node
                stats["remapped"] += 1
                if matched_tier in stats["tiers"]:
                    stats["tiers"][matched_tier] += 1
                if len(stats["remapped_samples"]) < 15:
                    tier_tag = _save_fixer_to_text(matched_tier or u"unknown")
                    if tl_resolved:
                        tier_tag = tier_tag + u"->orig"
                    stats["remapped_samples"].append(u"{0} -> {1} [{2}]".format(
                        _save_fixer_to_text(cur_key),
                        _save_fixer_to_text(new_node),
                        tier_tag,
                    ))
            else:
                stats["unresolved"] += 1
                cur_txt = _save_fixer_to_text(cur_key)
                if cur_txt not in missing_seen and len(stats["missing_samples"]) < 15:
                    missing_seen.add(cur_txt)
                    stats["missing_samples"].append(cur_txt)

        for rb in entries:
            ctx = getattr(rb, "context", None)
            if ctx is None:
                continue
            cleaned_n, opaque_n = _save_fixer_clean_call_stacks(ctx, namemap, resolved_map)
            stats["return_cleaned"] += cleaned_n
            stats["return_opaque_kept"] += opaque_n

        if len(entries) > 0:
            last_ctx = getattr(entries[-1], "context", None)
            last_cur = getattr(last_ctx, "current", None) if last_ctx is not None else None
            if not _save_fixer_is_valid_node_id(last_cur, namemap):
                valid_idx = -1
                for j in range(len(entries) - 1, -1, -1):
                    c = getattr(entries[j], "context", None)
                    cur = getattr(c, "current", None) if c is not None else None
                    if _save_fixer_is_valid_node_id(cur, namemap) and not _save_fixer_is_critical_label(cur):
                        valid_idx = j
                        break
                if valid_idx >= 0:
                    removed = entries[valid_idx + 1:]
                    removed_hard = 0
                    for rem_rb in removed:
                        if getattr(rem_rb, "hard_checkpoint", False):
                            removed_hard += 1
                    stats["rolled_back"] = len(removed)
                    _save_fixer_rollback_roots_in_memory(removed, roots)
                    del entries[valid_idx + 1:]
                    if removed_hard > 0:
                        rb_limit = getattr(log, "rollback_limit", None)
                        if isinstance(rb_limit, _SAVE_FIXER_INT_TYPES):
                            dec_limit = min(rb_limit, removed_hard)
                            log.rollback_limit = max(0, rb_limit - dec_limit)
                            leftover = removed_hard - dec_limit
                            if leftover > 0:
                                rb_block = getattr(log, "rollback_block", None)
                                if isinstance(rb_block, _SAVE_FIXER_INT_TYPES):
                                    log.rollback_block = max(0, rb_block - leftover)
                    if hasattr(log, "current") and len(entries) > 0:
                        log.current = entries[-1]

        if hasattr(log, "identifier_cache"):
            try:
                log.identifier_cache = None
            except Exception:
                pass

        best_t = u"none"
        best_c = 0
        for tname in ("tier1_exact", "tier1_window", "tier2_crossfile", "tier3_fuzzy", "tier5_tl_fallback", "tier4_label"):
            tc = stats["tiers"].get(tname, 0)
            if tc > best_c:
                best_c = tc
                best_t = _save_fixer_to_text(tname)
        stats["primary_tier"] = best_t
        if len(entries) > 0:
            stats["stacks_after"] = _save_fixer_stack_lengths(getattr(entries[-1], "context", None))
        return stats

    _SAVE_FIXER_MEDIA_EXTS = (
        u".mp3", u".ogg", u".opus", u".wav", u".flac", u".m4a", u".aac", u".wma",
        u".png", u".jpg", u".jpeg", u".webp", u".gif", u".bmp", u".tga", u".avif",
        u".webm", u".ogv", u".mp4", u".mkv", u".avi", u".mov", u".mpg", u".mpeg",
    )
    _SAVE_FIXER_MEDIA_EXT_RE = re.compile(
        u"(?:" + u"|".join(re.escape(e) for e in _SAVE_FIXER_MEDIA_EXTS) + u")(?=$|[\\s'\")\\]:;,!?])"
    )
    _SAVE_FIXER_MEDIA_DIR_PREFIXES = (
        u"audio/", u"music/", u"sound/", u"sfx/", u"voice/",
        u"images/", u"image/", u"bg/", u"sprites/", u"cg/", u"gui/",
        u"video/", u"videos/", u"movies/", u"movie/",
    )

    def _save_fixer_is_media_missing_error(msg):
        """Возвращает True, если сообщение об ошибке относится к отсутствующему медиафайлу."""
        s = _save_fixer_to_text(msg).lower().replace(u"\\", u"/")
        if _SAVE_FIXER_MEDIA_EXT_RE.search(s):
            return True
        for prefix in _SAVE_FIXER_MEDIA_DIR_PREFIXES:
            if (u"/" + prefix) in s or s.startswith(prefix) or (u"'" + prefix) in s or (u"\"" + prefix) in s or (u" " + prefix) in s:
                return True
        return False

    def _save_fixer_is_recoverable_load_error(exc):
        """Определяет, относится ли исключение к классу «сломано сохранение / откат некуда»."""
        script_err = getattr(getattr(renpy, "script", None), "ScriptError", None)
        if script_err is not None and isinstance(exc, script_err):
            return True
        try:
            if isinstance(exc, pickle.UnpicklingError):
                return True
        except Exception:
            pass
        msg = _save_fixer_to_text(exc).lower()
        if u"could not find label" in msg:
            return True
        if u"unknown label" in msg:
            return True
        if u"label" in msg and u"is not defined" in msg:
            return True
        if u"couldn't find a place to stop rolling back" in msg:
            return True
        if u"cannot find a place to stop rolling back" in msg:
            return True
        if u"could not find a place to stop rolling back" in msg:
            return True
        for file_phrase in (
            u"couldn't find file",
            u"could not find file",
            u"cannot find file",
            u"file not found",
            u"no such file",
        ):
            if file_phrase in msg:
                if _save_fixer_is_media_missing_error(msg):
                    return False
                return True
        if u"not a valid save" in msg:
            return True
        if u"cannot load save" in msg:
            return True
        if u"could not load save" in msg:
            return True
        if u"error loading save" in msg:
            return True
        return False

    def _save_fixer_resolve_slot(slot):
        if slot:
            return _save_fixer_to_text(slot)
        newest_fn = getattr(renpy, "newest_slot", None)
        if callable(newest_fn):
            try:
                found = newest_fn()
                if found:
                    return _save_fixer_to_text(found)
            except Exception:
                pass
        ls_mod = getattr(renpy, "loadsave", None)
        if ls_mod is not None:
            for fn_name in ("newest_slot", "get_newest_slot"):
                fn = getattr(ls_mod, fn_name, None)
                if callable(fn):
                    try:
                        found = fn()
                        if found:
                            return _save_fixer_to_text(found)
                    except Exception:
                        pass
        return u""

    def _save_fixer_prepare_recovery(slot):
        slot = _save_fixer_resolve_slot(slot)
        details = _save_fixer_build_player_intro(slot)
        report = _save_fixer_new_report_data(slot)

        confirmed = _save_fixer_session_get("_save_fixer_confirmed_slot", None)

        def _fail(msg, err_text=None, tb_text=None):
            report["outcome"] = u"FAILED"
            report["reason"] = msg
            if err_text is not None:
                report["error"] = err_text
            if tb_text is not None:
                report["traceback"] = tb_text
            _save_fixer_session_set("_save_fixer_last_report", _save_fixer_format_report_text(report))
            return False, msg, details, None

        if not slot:
            return _fail(u"Не удалось определить слот сохранения для восстановления.")

        location = getattr(getattr(renpy, "loadsave", None), "location", None)
        if location is None:
            return _fail(u"Хранилище сохранений Ren'Py недоступно.")

        newest_loc_fn = getattr(location, "newest", None)
        if callable(newest_loc_fn):
            try:
                if newest_loc_fn(slot) is None:
                    return _fail(u"Слот сохранения не найден или был удалён.")
            except Exception:
                pass
        else:
            can_load_fn = getattr(renpy, "can_load", None)
            if callable(can_load_fn):
                try:
                    if not can_load_fn(slot):
                        return _fail(u"Слот сохранения не найден или был удалён.")
                except Exception:
                    pass

        try:
            save_dump = location.load(slot)
        except (_SAVE_FIXER_IO_ERRORS + (AttributeError,)) as exc:
            return _fail(
                u"Не удалось прочитать файл сохранения: {0}".format(_save_fixer_to_text(exc)),
                _save_fixer_to_text(exc),
                _save_fixer_to_text(traceback.format_exc()),
            )

        if isinstance(save_dump, tuple) and len(save_dump) == 2:
            log_data, signature = save_dump
        else:
            log_data = save_dump
            signature = u""
        if signature is None:
            signature = u""
        report["has_signatures"] = bool(signature)

        if confirmed and confirmed == slot:
            report["savetoken_result"] = u"confirmed_by_renpy_load (duplicate prompt skipped)"
            _save_fixer_session_pop("_save_fixer_confirmed_slot", None)
        else:
            savetoken = getattr(renpy, "savetoken", None)
            if savetoken is not None and hasattr(savetoken, "check_load"):
                try:
                    if not savetoken.check_load(log_data, signature):
                        report["savetoken_result"] = u"rejected"
                        return _fail(u"Проверка подписи сохранения не пройдена. Загрузка отменена из соображений безопасности.")
                    report["savetoken_result"] = u"passed"
                except Exception as exc:
                    report["savetoken_result"] = u"error"
                    return _fail(
                        u"Ошибка при проверке подписи сохранения: {0}".format(_save_fixer_to_text(exc)),
                        _save_fixer_to_text(exc),
                        _save_fixer_to_text(traceback.format_exc()),
                    )
            else:
                report["savetoken_result"] = u"unavailable"

        try:
            (roots, log), renamed_mods, stubbed_cls = _save_fixer_safe_loads(log_data, allow_stubs=True)
        except ValueError as sec_exc:
            msg = _save_fixer_to_text(sec_exc)
            if u"Blocked unsafe pickle global" in msg:
                return _fail(u"Загрузка остановлена: обнаружен небезопасный объект в сохранении.", msg)
            return _fail(u"Файл сохранения повреждён: {0}".format(msg), msg, _save_fixer_to_text(traceback.format_exc()))
        except (AttributeError, ImportError) as mod_exc:
            return _fail(
                u"Сохранение ссылается на удалённый класс или модуль: {0}".format(_save_fixer_to_text(mod_exc)),
                _save_fixer_to_text(mod_exc),
                _save_fixer_to_text(traceback.format_exc()),
            )
        except Exception as exc:
            return _fail(
                u"Файл сохранения повреждён: {0}".format(_save_fixer_to_text(exc)),
                _save_fixer_to_text(exc),
                _save_fixer_to_text(traceback.format_exc()),
            )

        report["renamed_modules"] = list(renamed_mods)
        report["stubbed_classes"] = list(stubbed_cls)
        report["roots_count"] = len(roots) if _save_fixer_is_mapping(roots) else 0
        try:
            unknown_count, unknown_samples = _save_fixer_collect_unknown_root_keys(roots, max_samples=30)
        except Exception:
            unknown_count, unknown_samples = 0, []
        report["roots_unknown_count"] = unknown_count
        report["roots_unknown_samples"] = list(unknown_samples)
        entries_raw = getattr(log, "log", None)
        report["total_entries"] = len(entries_raw) if _save_fixer_is_seq(entries_raw) else 0
        report["rollback_limit"] = getattr(log, "rollback_limit", u"unknown")
        report["rollback_block"] = getattr(log, "rollback_block", u"unknown")

        namemap = getattr(getattr(renpy.game, "script", None), "namemap", None)
        if not _save_fixer_is_namemap(namemap):
            return _fail(u"Не удалось получить карту скриптов Ren'Py (namemap: {0}).".format(
                _save_fixer_to_text(type(namemap).__name__)
            ))

        stats = _save_fixer_remap_log(log, namemap, roots)
        report["stacks_before"] = stats.get("stacks_before")
        report["stacks_after"] = stats.get("stacks_after")
        report["indexed_orig_say"] = stats.get("indexed_orig_say", 0)
        report["indexed_tl_say"] = stats.get("indexed_tl_say", 0)
        report["indexed_labels_count"] = stats.get("indexed_labels_count", 0)
        report["non_empty_say_entries"] = stats.get("non_empty_say_entries", 0)
        report["missing_samples"] = stats.get("missing_samples", [])
        report["remapped_samples"] = stats.get("remapped_samples", [])
        report["tiers"] = dict(stats.get("tiers", {}))
        report["tl_resolved_count"] = stats.get("tl_resolved_count", 0)
        report["unmatched"] = stats.get("unresolved", 0)
        report["remapped_count"] = stats.get("remapped", 0)
        report["tail_trimmed_count"] = stats.get("rolled_back", 0)
        report["removed_bad_returns"] = stats.get("return_cleaned", 0)
        report["preserved_opaque"] = stats.get("return_opaque_kept", 0)

        human_lines = []
        if not _save_fixer_has_loadable_point(log, namemap):
            human_lines.append(u"Состояние игры не удалось привязать к текущей версии.")
            human_lines.append(u"")
            human_lines.append(u"Что делать:")
            human_lines.append(u"  • Нажмите «В главное меню» и попробуйте более старое сохранение.")
            human_lines.append(u"  • Если старого сохранения нет — начните новую игру.")
            human_lines.append(u"  • Исходный слот сохранения не будет изменён.")
            _fail_msg = u"В истории сохранения не осталось ни одной допустимой точки для возврата (has_label)."
            report["outcome"] = u"FAILED"
            report["reason"] = _fail_msg
            _save_fixer_session_set("_save_fixer_last_report", _save_fixer_format_report_text(report))
            return False, _fail_msg, u"\n".join(human_lines), None

        remapped_e = stats.get("remapped", 0)
        total_e = report.get("total_entries", 0)
        unmatched_e = stats.get("unresolved", 0)
        is_partial = (total_e > 0 and unmatched_e > 0.5 * total_e)

        if is_partial:
            human_lines.append(u"Игра обновилась, и часть старых диалогов не совпала с новой версией.")
            human_lines.append(u"Сохранение удалось привязать к ближайшему подходящему месту.")
            human_lines.append(u"")
            human_lines.append(u"Что это значит:")
            human_lines.append(u"  Вы продолжите с места, которое немного раньше того, где остановились.")
            human_lines.append(u"  Последние несколько диалогов или выборов, возможно, придётся пройти заново.")
        else:
            human_lines.append(u"Игра обновилась, но сохранение удалось привязать к нужному месту.")
            human_lines.append(u"Вы продолжите почти оттуда, где остановились.")
        human_lines.append(u"")
        human_lines.append(u"Что делать:")
        human_lines.append(u"  • Проверьте, что вы в правильной сцене и всё выглядит как надо.")
        human_lines.append(u"  • Сохранитесь в НОВЫЙ слот (не поверх старого), чтобы можно было откатиться.")
        human_lines.append(u"  • Если что-то странно — вернитесь в главное меню и загрузите старое сохранение.")
        if slot:
            human_lines.append(u"")
            human_lines.append(u"Слот: {0}".format(_save_fixer_to_text(slot)))
        details = u"\n".join(human_lines)

        summary = u""
        try:
            summary = (
                u"Ren'Py {0}. Восстановлено точек: {1}. Удалено битых возвратов: {2}. "
                u"Сохранено непрозрачных: {3}. Откат хвоста: {4}."
            ).format(
                _save_fixer_get_engine_version(),
                stats["remapped"],
                stats["return_cleaned"],
                stats["return_opaque_kept"],
                stats["rolled_back"],
            )
            if stats.get("primary_tier") and stats.get("primary_tier") != u"none":
                summary += u" Уровень подбора: {0}.".format(stats["primary_tier"])
            if stats.get("tl_resolved_count", 0) > 0:
                summary += u" Из tl->оригинал: {0}.".format(stats["tl_resolved_count"])
            if renamed_mods:
                summary += u" Переименовано модулей: {0}.".format(u", ".join(renamed_mods))
            if stubbed_cls:
                summary += (
                    u" Заглушек классов: {0} ({1}). Не перезаписывайте исходный слот поверх заглушек."
                ).format(len(stubbed_cls), u", ".join(stubbed_cls[:5]))
            _save_fixer_log(summary)
        except Exception:
            pass

        warning_parts = []
        if stats.get("tiers", {}).get("tier2_crossfile", 0) > 0:
            warning_parts.append(u"использован кросс-файловый ремап (tier2_crossfile)")
        if stats.get("tiers", {}).get("tier5_tl_fallback", 0) > 0:
            warning_parts.append(u"использован tl-fallback (tier5_tl_fallback)")
        if stubbed_cls:
            warning_parts.append(u"созданы заглушки классов ({0})".format(len(stubbed_cls)))
        if is_partial:
            warning_parts.append(u"восстановление частичное (unmatched > 50%)")
        if warning_parts:
            warn_text = (
                u"Предупреждение: {0}. Рекомендуется проверить интерфейс и сцену, "
                u"прежде чем перезаписывать исходный слот."
            ).format(u"; ".join(warning_parts))
            if summary:
                summary = summary + u" " + warn_text
            else:
                summary = warn_text
            _save_fixer_log(warn_text)

        report["missing_media"] = _save_fixer_get_missing_media()
        report["outcome"] = u"RECOVERED"
        report["reason"] = summary or u"Загрузка восстановлена."
        _save_fixer_session_set("_save_fixer_last_report", _save_fixer_format_report_text(report))
        return True, u"", details, (log, roots, report)

    def _save_fixer_apply_recovery(prepared, details=u""):
        if not prepared or len(prepared) != 3:
            return False, u"Данные восстановления отсутствуют.", details
        log, roots, report = prepared
        _sf_ctrl = _save_fixer_get_ctrl_exceptions()
        try:
            log.unfreeze(roots, label="_after_load")
        except _sf_ctrl:
            raise
        except Exception as exc:
            msg = u"Не удалось запустить игру после восстановления: {0}".format(_save_fixer_to_text(exc))
            report["outcome"] = u"FAILED"
            report["reason"] = msg
            report["error"] = _save_fixer_to_text(exc)
            report["traceback"] = _save_fixer_to_text(traceback.format_exc())
            _save_fixer_session_set("_save_fixer_last_report", _save_fixer_format_report_text(report))
            return False, msg, details
        return True, u"", details

    def _save_fixer_make_wrapper(orig_fn):
        def _save_fixer_load_wrapper(filename, *args, **kwargs):
            global _save_fixer_in_recovery
            if not _save_fixer_in_recovery:
                _save_fixer_session_set("_save_fixer_recovery_attempted", False)
                _save_fixer_session_set("_save_fixer_last_trigger", u"load_failed_label")
                _save_fixer_session_set("_save_fixer_last_exc_info", u"")
                _save_fixer_session_set("_save_fixer_last_report", u"")
                _save_fixer_session_set("_save_fixer_media_notified", False)
                _save_fixer_session_set(
                    "_save_fixer_confirmed_slot",
                    _save_fixer_to_text(filename) if filename is not None else u"",
                )
            _sf_ctrl = _save_fixer_get_ctrl_exceptions()
            try:
                persistent._save_fixer_last_slot = _save_fixer_to_text(filename) if filename is not None else u""
            except Exception:
                pass
            try:
                return orig_fn(filename, *args, **kwargs)
            except _sf_ctrl:
                raise
            except Exception as exc:
                if not _save_fixer_in_recovery and _save_fixer_is_recoverable_load_error(exc):
                    _save_fixer_session_set(
                        "_save_fixer_last_trigger",
                        u"exception: {0}".format(_save_fixer_to_text(type(exc).__name__)),
                    )
                    _save_fixer_session_set("_save_fixer_last_exc_info", _save_fixer_to_text(traceback.format_exc()))
                    _save_fixer_in_recovery = True
                    try:
                        call_new = getattr(renpy, "call_in_new_context", None)
                        if callable(call_new):
                            return call_new("_save_fixer_load_failed")
                        jump_fn = getattr(renpy, "jump", None)
                        if callable(jump_fn):
                            return jump_fn("_save_fixer_load_failed")
                    except _sf_ctrl:
                        raise
                    finally:
                        _save_fixer_in_recovery = False
                raise
        _save_fixer_load_wrapper._save_fixer_wrapped = True
        return _save_fixer_load_wrapper

    def _save_fixer_install_wrapper():
        orig_renpy_load = getattr(renpy, "load", None)
        loadsave_mod = getattr(renpy, "loadsave", None)
        orig_ls_load = getattr(loadsave_mod, "load", None) if loadsave_mod is not None else None

        if callable(orig_renpy_load) and not getattr(orig_renpy_load, "_save_fixer_wrapped", False):
            wrapped = _save_fixer_make_wrapper(orig_renpy_load)
            renpy.load = wrapped
            if orig_ls_load is orig_renpy_load:
                renpy.loadsave.load = wrapped
            elif callable(orig_ls_load) and not getattr(orig_ls_load, "_save_fixer_wrapped", False):
                renpy.loadsave.load = _save_fixer_make_wrapper(orig_ls_load)
        elif callable(orig_ls_load) and not getattr(orig_ls_load, "_save_fixer_wrapped", False):
            renpy.loadsave.load = _save_fixer_make_wrapper(orig_ls_load)


    # =========================================================================
    # Защита от потерянных медиафайлов (аудио / картинки / видео Movie) — v4.1
    # =========================================================================

    _SAVE_FIXER_AUDIO_TAG_RE = re.compile(u"^(?:\\s*<[^>]*>\\s*)+")
    _SAVE_FIXER_SILENT_WAV = (
        b"RIFF\x24\x00\x00\x00WAVEfmt "
        b"\x10\x00\x00\x00\x01\x00\x01\x00"
        b"\x40\x1f\x00\x00\x80\x3e\x00\x00"
        b"\x02\x00\x10\x00data\x00\x00\x00\x00"
    )
    _SAVE_FIXER_MAX_MISSING_MEDIA = 50

    def _save_fixer_record_missing_media(kind, path, detail=u""):
        """Дедуплицирует и записывает пропавший медиафайл в сессию и лог."""
        kind_s = _save_fixer_to_text(kind or u"media")
        path_s = _save_fixer_to_text(path or u"")
        detail_s = _save_fixer_to_text(detail or u"")
        if not path_s:
            return False
        seen = _save_fixer_session_get("_save_fixer_missing_media_seen", None)
        if not isinstance(seen, dict):
            seen = {}
            _save_fixer_session_set("_save_fixer_missing_media_seen", seen)
        key = (kind_s, path_s)
        if key in seen:
            return False
        seen[key] = True

        items = _save_fixer_session_get("_save_fixer_missing_media", None)
        if not isinstance(items, list):
            items = []
            _save_fixer_session_set("_save_fixer_missing_media", items)
        if len(items) < _SAVE_FIXER_MAX_MISSING_MEDIA:
            items.append({
                "kind": kind_s,
                "path": path_s,
                "detail": detail_s,
            })

        msg = u"save_fixer: missing {0}: {1}".format(kind_s, _save_fixer_scrub_paths(path_s))
        if detail_s:
            msg += u" ({0})".format(_save_fixer_scrub_paths(detail_s))
        _save_fixer_log(msg)
        return True

    def _save_fixer_get_missing_media():
        items = _save_fixer_session_get("_save_fixer_missing_media", None)
        if not isinstance(items, list):
            return []
        return list(items)

    def _save_fixer_parse_audio_filename(spec):
        """Отрезает ведущие аудио-теги Ren'Py (<from 1.0>, <loop 2.0>, <to 5.0>, <volume 0.5> и т.п.).
        Для не-строковых объектов (например AudioData) возвращает None.
        Для чистого <silence ...> возвращает пустую строку u"".
        """
        if spec is None:
            return u""
        if not isinstance(spec, _SAVE_FIXER_STR_TYPES) and not isinstance(spec, bytes):
            return None
        s = _save_fixer_to_text(spec)
        s = _SAVE_FIXER_AUDIO_TAG_RE.sub(u"", s).strip()
        return s

    def _save_fixer_check_loadable(path, directory=None):
        """Безопасная проверка renpy.loadable(path, directory=...) с fallback."""
        if not path:
            return True
        loadable_fn = getattr(renpy, "loadable", None)
        if not callable(loadable_fn):
            return True
        if directory:
            try:
                if loadable_fn(path, directory=directory):
                    return True
            except TypeError:
                pass
            except Exception:
                return True
        try:
            return bool(loadable_fn(path))
        except Exception:
            return True

    def _save_fixer_is_audio_loadable(spec):
        """Возвращает (is_ok, clean_filename)."""
        clean_fn = _save_fixer_parse_audio_filename(spec)
        if clean_fn is None:
            return True, u""
        if not clean_fn:
            return True, u""
        if spec is not None:
            raw = _save_fixer_to_text(spec).strip()
            if raw.lower().startswith(u"<silence"):
                return True, u""
        return _save_fixer_check_loadable(clean_fn, directory="audio"), clean_fn

    def _save_fixer_is_missing_file_error(exc):
        msg = _save_fixer_to_text(exc).lower()
        for needle in (
            u"couldn't find file",
            u"could not find file",
            u"cannot find file",
            u"no such file",
            u"file not found",
        ):
            if needle in msg:
                return True
        return False

    def _save_fixer_sanitize_audio_channels():
        """Проверяет все аудиоканалы (music, sound, voice и пользовательские).
        Останавливает или фильтрует только отсутствующие файлы, не задевая рабочие.
        """
        found = 0
        audio_pkg = getattr(renpy, "audio", None)
        audio_mod = getattr(audio_pkg, "audio", None) if audio_pkg is not None else None
        channels = getattr(audio_mod, "channels", None) if audio_mod is not None else None
        if not _save_fixer_is_mapping(channels):
            return 0

        music_mod = getattr(renpy, "music", None)
        stop_fn = getattr(music_mod, "stop", None) if music_mod is not None else None

        for ch_name, ch_obj in _save_fixer_iter_items(channels):
            if ch_obj is None:
                continue

            queue = getattr(ch_obj, "queue", None)
            if isinstance(queue, list) and len(queue) > 0:
                new_queue = []
                changed_q = False
                for item in queue:
                    fn = getattr(item, "filename", None)
                    ok, clean_fn = _save_fixer_is_audio_loadable(fn)
                    if ok:
                        new_queue.append(item)
                    else:
                        changed_q = True
                        if _save_fixer_record_missing_media(u"audio", clean_fn, u"channel={0} queue".format(_save_fixer_to_text(ch_name))):
                            found += 1
                if changed_q:
                    try:
                        del queue[:]
                        queue.extend(new_queue)
                    except Exception:
                        try:
                            ch_obj.queue = new_queue
                        except Exception:
                            pass

            playing = getattr(ch_obj, "playing", None)
            if playing is not None:
                fn = getattr(playing, "filename", None)
                ok, clean_fn = _save_fixer_is_audio_loadable(fn)
                if not ok:
                    if _save_fixer_record_missing_media(u"audio", clean_fn, u"channel={0} playing".format(_save_fixer_to_text(ch_name))):
                        found += 1
                    stopped = False
                    if callable(stop_fn):
                        try:
                            stop_fn(channel=ch_name, fadeout=0.0)
                            stopped = True
                        except Exception:
                            stopped = False
                    if not stopped:
                        ch_stop = getattr(ch_obj, "stop", None)
                        if callable(ch_stop):
                            try:
                                ch_stop()
                                stopped = True
                            except Exception:
                                pass
                    if not stopped:
                        try:
                            ch_obj.playing = None
                        except Exception:
                            pass
        return found

    def _save_fixer_make_audio_load_wrapper(orig_fn):
        def _save_fixer_audio_load_wrapper(fn, *args, **kwargs):
            try:
                return orig_fn(fn, *args, **kwargs)
            except (IOError, OSError) as exc:
                ok_check, clean_fn = _save_fixer_is_audio_loadable(fn)
                if _save_fixer_is_missing_file_error(exc) or (clean_fn and not ok_check):
                    target = clean_fn or _save_fixer_to_text(fn)
                    _save_fixer_record_missing_media(u"audio", target, _save_fixer_to_text(exc))
                    return io.BytesIO(_SAVE_FIXER_SILENT_WAV)
                raise
        _save_fixer_audio_load_wrapper._save_fixer_wrapped = True
        return _save_fixer_audio_load_wrapper

    def _save_fixer_install_audio_wrapper():
        audio_pkg = getattr(renpy, "audio", None)
        audio_mod = getattr(audio_pkg, "audio", None) if audio_pkg is not None else None
        if audio_mod is None:
            return
        orig_load = getattr(audio_mod, "load", None)
        if callable(orig_load) and not getattr(orig_load, "_save_fixer_wrapped", False):
            audio_mod.load = _save_fixer_make_audio_load_wrapper(orig_load)

    _SAVE_FIXER_TRANSPARENT_PNG = (
        b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR\x00\x00\x00\x01\x00\x00\x00\x01'
        b'\x08\x06\x00\x00\x00\x1f\x15\xc4\x89\x00\x00\x00\x0bIDATx\x9cc`\x00\x02\x00'
        b'\x00\x05\x00\x01z^\xab?\x00\x00\x00\x00IEND\xaeB`\x82'
    )

    def _save_fixer_make_missing_image_data(label_text=u""):
        """Возвращает im.Data с прозрачным 1x1 PNG.
        im.Data наследуется от im.ImageBase -> Displayable, поэтому безопасно работает
        и в im.Image.load() (требует .load()), и как обычный Displayable
        (render/visit/get_placement) в show/scene/screens/GUI-стилях.
        """
        disp_mod = getattr(renpy, "display", None)
        im_mod = getattr(disp_mod, "im", None) if disp_mod is not None else None
        data_cls = getattr(im_mod, "Data", None) if im_mod is not None else None
        if callable(data_cls):
            safe_part = _save_fixer_safe_ascii_name(label_text) if label_text else "missing"
            png_name = "_save_fixer_missing_" + safe_part + ".png"
            try:
                return data_cls(_SAVE_FIXER_TRANSPARENT_PNG, png_name)
            except Exception:
                pass
        return _save_fixer_make_missing_placeholder(label_text)

    def _save_fixer_make_missing_placeholder(label_text=u""):
        """Возвращает безопасный placeholder-displayable.
        В developer-режиме рисует полупрозрачную карточку с именем файла;
        в обычной игре возвращает Null() / прозрачный Solid.
        """
        cfg = getattr(renpy, "config", None)
        is_dev = bool(_save_fixer_safe_cfg_get(cfg, "developer", False))
        disp_mod = getattr(renpy, "display", None)
        layout_mod = getattr(disp_mod, "layout", None) if disp_mod is not None else None
        null_cls = getattr(layout_mod, "Null", None) if layout_mod is not None else None
        im_mod = getattr(disp_mod, "im", None) if disp_mod is not None else None
        solid_cls = getattr(layout_mod, "Solid", None) if layout_mod is not None else None
        if solid_cls is None:
            solid_cls = getattr(im_mod, "Solid", None) if im_mod is not None else None
        if solid_cls is None:
            solid_cls = getattr(renpy, "store", None)
            solid_cls = getattr(solid_cls, "Solid", None) if solid_cls is not None else None

        if is_dev and label_text:
            fixed_cls = getattr(layout_mod, "Fixed", None) if layout_mod is not None else None
            text_mod = getattr(renpy, "text", None)
            text_cls = getattr(text_mod, "text", None) if text_mod is not None else None
            text_cls = getattr(text_cls, "Text", None) if text_cls is not None else None
            if callable(fixed_cls) and callable(solid_cls) and callable(text_cls):
                try:
                    return fixed_cls(
                        solid_cls("#11161ecc"),
                        text_cls(u"Missing: " + _save_fixer_to_text(label_text), size=16, color="#FF7B72", substitute=False),
                    )
                except Exception:
                    pass

        if callable(null_cls):
            try:
                return null_cls()
            except Exception:
                pass
        if callable(solid_cls):
            try:
                return solid_cls("#00000000")
            except Exception:
                pass
        return None

    def _save_fixer_install_image_callbacks():
        cfg = getattr(renpy, "config", None)
        if cfg is None:
            return

        try:
            prev_cb = getattr(cfg, "missing_image_callback")
        except Exception:
            prev_cb = None
            has_mic = False
        else:
            has_mic = True

        if has_mic and not getattr(prev_cb, "_save_fixer_wrapped", False):
            def _sf_missing_image_cb(name):
                if callable(prev_cb):
                    try:
                        res = prev_cb(name)
                        if res is not None:
                            return res
                    except Exception:
                        pass
                name_s = _save_fixer_to_text(name)
                _save_fixer_record_missing_media(u"image", name_s, u"missing_image_callback")
                return _save_fixer_make_missing_image_data(name_s)
            _sf_missing_image_cb._save_fixer_wrapped = True
            try:
                cfg.missing_image_callback = _sf_missing_image_cb
            except Exception:
                pass

        for attr in ("missing_show", "missing_scene", "missing_hide"):
            try:
                prev_fn = getattr(cfg, attr)
            except Exception:
                continue
            if getattr(prev_fn, "_save_fixer_wrapped", False):
                continue

            def _make_missing_stmt_cb(_attr, _prev):
                def _sf_missing_stmt_cb(*args, **kwargs):
                    if callable(_prev):
                        try:
                            res = _prev(*args, **kwargs)
                            if res is not None:
                                return res
                        except Exception:
                            pass
                    raw_name = args[0] if args else u"unknown"
                    _save_fixer_record_missing_media(u"image", _save_fixer_to_text(raw_name), _attr)
                    return None
                _sf_missing_stmt_cb._save_fixer_wrapped = True
                return _sf_missing_stmt_cb

            try:
                setattr(cfg, attr, _make_missing_stmt_cb(attr, prev_fn))
            except Exception:
                pass

    def _save_fixer_is_movie_displayable(d):
        if d is None:
            return False
        disp_mod = getattr(renpy, "display", None)
        video_mod = getattr(disp_mod, "video", None) if disp_mod is not None else None
        movie_cls = getattr(video_mod, "Movie", None) if video_mod is not None else None
        if movie_cls is not None and inspect.isclass(movie_cls):
            try:
                if isinstance(d, movie_cls):
                    return True
            except Exception:
                pass
        return type(d).__name__ == "Movie"

    def _save_fixer_resolve_movie_fallback(d):
        """Проверяет start_image / image у Movie и возвращает безопасный fallback displayable."""
        for attr in ("start_image", "image"):
            val = getattr(d, attr, None)
            if val is None:
                continue
            if isinstance(val, _SAVE_FIXER_STR_TYPES):
                if _save_fixer_check_loadable(val, directory="images"):
                    return val
            else:
                return val
        return _save_fixer_make_missing_placeholder(u"movie")

    def _save_fixer_check_displayable(d):
        """Возвращает (is_ok, replacement_displayable)."""
        if d is None:
            return True, d

        if _save_fixer_is_movie_displayable(d):
            missing_paths = []
            for attr in ("_play", "play", "mask"):
                val = getattr(d, attr, None)
                if isinstance(val, _SAVE_FIXER_STR_TYPES) and val:
                    if not _save_fixer_check_loadable(val):
                        if val not in missing_paths:
                            missing_paths.append(val)
                elif isinstance(val, (list, tuple)):
                    for item in val:
                        if isinstance(item, _SAVE_FIXER_STR_TYPES) and item:
                            if not _save_fixer_check_loadable(item):
                                if item not in missing_paths:
                                    missing_paths.append(item)
            if missing_paths:
                for mp in missing_paths:
                    _save_fixer_record_missing_media(u"video", mp, u"Movie")
                return False, _save_fixer_resolve_movie_fallback(d)
            return True, d

        fn = getattr(d, "filename", None)
        if isinstance(fn, _SAVE_FIXER_STR_TYPES) and fn:
            if not fn.startswith(u"#") and not fn.startswith(u"<"):
                if not _save_fixer_check_loadable(fn, directory="images"):
                    _save_fixer_record_missing_media(u"image", fn, type(d).__name__)
                    return False, _save_fixer_make_missing_placeholder(fn)
        return True, d

    def _save_fixer_sanitize_scene_lists():
        """Проверяет активные displayable в scene_lists на пропавшие Movie и картинки."""
        found = 0
        game_mod = getattr(renpy, "game", None)
        ctx_fn = getattr(game_mod, "context", None) if game_mod is not None else None
        if not callable(ctx_fn):
            return 0
        try:
            ctx = ctx_fn()
        except Exception:
            return 0
        sl = getattr(ctx, "scene_lists", None) if ctx is not None else None
        layers = getattr(sl, "layers", None) if sl is not None else None
        if not _save_fixer_is_mapping(layers):
            return 0

        for layer_name, entries in _save_fixer_iter_items(layers):
            if not isinstance(entries, list):
                continue
            for idx, entry in enumerate(entries):
                d = getattr(entry, "displayable", None)
                if d is None:
                    if isinstance(entry, (tuple, list)) and len(entry) >= 1:
                        d = entry[0]
                        if d is None:
                            continue
                        ok, replacement = _save_fixer_check_displayable(d)
                        if not ok:
                            found += 1
                            try:
                                if isinstance(entry, tuple):
                                    new_entry = (replacement,) + entry[1:]
                                    entries[idx] = new_entry
                                else:
                                    entry[0] = replacement
                            except Exception:
                                pass
                    continue
                ok, replacement = _save_fixer_check_displayable(d)
                if not ok:
                    found += 1
                    try:
                        entry.displayable = replacement
                    except Exception:
                        pass
        return found

    def _save_fixer_after_load_media_check():
        """Колбэк config.after_load_callbacks: чистит пропавшее аудио, картинки и Movie."""
        before = len(_save_fixer_get_missing_media())
        audio_n = 0
        scene_n = 0
        try:
            audio_n = _save_fixer_sanitize_audio_channels()
        except Exception as exc:
            _save_fixer_log(u"save_fixer: audio sanitize error: {0}".format(_save_fixer_to_text(exc)))
        try:
            scene_n = _save_fixer_sanitize_scene_lists()
        except Exception as exc:
            _save_fixer_log(u"save_fixer: scene_lists sanitize error: {0}".format(_save_fixer_to_text(exc)))
        total_new = audio_n + scene_n
        after = len(_save_fixer_get_missing_media())
        if total_new > 0 or after > before:
            if not _save_fixer_session_get("_save_fixer_media_notified", False):
                _save_fixer_session_set("_save_fixer_media_notified", True)
                notify_fn = getattr(renpy, "notify", None)
                if callable(notify_fn):
                    try:
                        notify_fn(u"Save Fixer: пропущены отсутствующие медиафайлы ({0}).".format(max(total_new, after - before)))
                    except Exception:
                        pass

    def _save_fixer_install_media_guards():
        _save_fixer_install_audio_wrapper()
        _save_fixer_install_image_callbacks()
        cfg = getattr(renpy, "config", None)
        if cfg is not None:
            callbacks = _save_fixer_safe_cfg_get(cfg, "after_load_callbacks", None)
            if isinstance(callbacks, list):
                if _save_fixer_after_load_media_check not in callbacks:
                    callbacks.append(_save_fixer_after_load_media_check)

    _save_fixer_install_wrapper()
    _save_fixer_install_media_guards()
    del _save_fixer_install_wrapper
    del _save_fixer_install_media_guards
