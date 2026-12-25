## save_fixer.rpy
## Восстановление сохранений Ren'Py после обновления скриптов (6.99 / 7.x / 8.x).
## Совместимо с Python 2.7 и Python 3.
## Не создаёт пользовательских классов в store и default-переменных:
## исправленные сохранения продолжают загружаться даже после удаления этого файла.
## Принцип: безопасность важнее угадывания (никакого слепого прыжка +-10 строк).

style _save_fixer_frame is empty:
    xalign 0.5
    yalign 0.5
    xmaximum 860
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
    padding (18, 10)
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


screen _save_fixer_report_screen(title, message, details=u"", show_retry=False):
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
                    ymaximum 200
                    xfill True
                    vscrollbar_unscrollable "hide"
                    frame:
                        style "_save_fixer_details_frame"
                        text details:
                            style "_save_fixer_details_text"
                            substitute False

            hbox:
                style "_save_fixer_hbox"
                if show_retry:
                    textbutton u"Попробовать восстановить":
                        action Return("retry")
                        style "_save_fixer_button"
                        text_style "_save_fixer_button_text"
                        background Solid("#262D38")
                        hover_background Solid("#354052")
                        insensitive_background Solid("#1B2028")
                        text_color "#FFFFFF"
                        text_hover_color "#FFFFFF"
                        text_insensitive_color "#E6E9EF"
                textbutton u"В главное меню":
                    action Return("menu")
                    style "_save_fixer_button"
                    text_style "_save_fixer_button_text"
                    background Solid("#262D38")
                    hover_background Solid("#354052")
                    insensitive_background Solid("#1B2028")
                    text_color "#FFFFFF"
                    text_hover_color "#FFFFFF"
                    text_insensitive_color "#E6E9EF"


label _save_fixer_load_failed:
    scene expression Solid("#0a0d12") with fade
    $ _sf_last_slot = getattr(persistent, "_save_fixer_last_slot", None)
    $ _sf_intro_details = _save_fixer_format_report(u"Слот", _sf_last_slot or u"не определён")
    call screen _save_fixer_report_screen(u"Не удалось загрузить сохранение", u"Штатная загрузка не сработала. Возможно, после обновления игры изменились номера строк, метки или структура скриптов.", _sf_intro_details, True)
    if _return == "retry":
        $ _sf_ok, _sf_msg, _sf_details = _save_fixer_retry_load(_sf_last_slot)
        if not _sf_ok:
            call screen _save_fixer_report_screen(u"Восстановление не выполнено", _sf_msg, _sf_details, False)
        else:
            call screen _save_fixer_report_screen(u"Переход не завершён", u"Восстановление не завершило переход к сцене. Исходный слот сохранения не изменён.", _sf_details, False)
    $ _return = False
    return


init python:
    import inspect
    import io
    import os
    import pickle
    import re
    import zipfile
    import zlib

    try:
        _SAVE_FIXER_STR_TYPES = (basestring,)
        _SAVE_FIXER_TEXT_TYPE = unicode
    except NameError:
        _SAVE_FIXER_STR_TYPES = (str,)
        _SAVE_FIXER_TEXT_TYPE = str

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
        return bad_zip_tuple, tuple(io_err_list)

    _SAVE_FIXER_BAD_ZIP_ERRORS, _SAVE_FIXER_IO_ERRORS = _save_fixer_init_errors()
    del _save_fixer_init_errors

    config.load_failed_label = "_save_fixer_load_failed"
    _save_fixer_in_recovery = False

    _SAVE_FIXER_TAG_RE = re.compile(u"\\{[^{}]*\\}")
    _SAVE_FIXER_PUNCT_RE = re.compile(u"[^\\w\\s]", re.UNICODE)
    _SAVE_FIXER_SPACE_RE = re.compile(u"\\s+")

    # Критические метки: никогда не ремапим в них и не откатываемся на них вслепую.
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

    # Точечный denylist против явно опасных вызовов при десериализации pickle.
    # Внимание: это defence-in-depth, а НЕ полноценная песочница (sandbox).
    # Легитимные объекты Ren'Py (renpy.*, store.*, collections, copyreg и др.) разрешены.
    _SAVE_FIXER_DANGEROUS_MODULES = frozenset([
        "subprocess",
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
        ("os", "system"),
        ("os", "popen"),
        ("os", "popen2"),
        ("os", "popen3"),
        ("os", "popen4"),
        ("os", "execv"),
        ("os", "execl"),
        ("os", "execle"),
        ("os", "execlp"),
        ("os", "execlpe"),
        ("os", "execve"),
        ("os", "execvp"),
        ("os", "execvpe"),
        ("os", "spawnl"),
        ("os", "spawnle"),
        ("os", "spawnlp"),
        ("os", "spawnlpe"),
        ("os", "spawnv"),
        ("os", "spawnve"),
        ("os", "spawnvp"),
        ("os", "spawnvpe"),
        ("os", "startfile"),
        ("os", "fork"),
        ("os", "forkpty"),
        ("os", "remove"),
        ("os", "unlink"),
        ("os", "rmdir"),
        ("posix", "system"),
        ("posix", "popen"),
        ("posix", "execv"),
        ("posix", "execve"),
        ("posix", "fork"),
        ("nt", "system"),
        ("nt", "popen"),
        ("nt", "execv"),
        ("nt", "execve"),
        ("nt", "startfile"),
        ("builtins", "eval"),
        ("builtins", "exec"),
        ("builtins", "compile"),
        ("builtins", "__import__"),
        ("builtins", "open"),
        ("__builtin__", "eval"),
        ("__builtin__", "exec"),
        ("__builtin__", "execfile"),
        ("__builtin__", "compile"),
        ("__builtin__", "__import__"),
        ("__builtin__", "open"),
        ("__builtin__", "file"),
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
            except Exception:
                pass
        elif isinstance(ver_attr, _SAVE_FIXER_STR_TYPES) and ver_attr:
            return _save_fixer_to_text(ver_attr)
        elif isinstance(ver_attr, bytes) and ver_attr:
            return _save_fixer_to_text(ver_attr)
        return u"unknown"

    def _save_fixer_format_report(label_name, value):
        return u"Ren'Py: {0}\n{1}: {2}".format(
            _save_fixer_get_engine_version(),
            _save_fixer_to_text(label_name),
            _save_fixer_to_text(value),
        )

    def _save_fixer_build_error_details(slot):
        return _save_fixer_format_report(u"Слот", slot or u"не определён")

    def _save_fixer_norm_path(path):
        """Нормализует путь скрипта: слеши /, удаление ./, ведущих / и префикса game/."""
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
        return s.lstrip(u"/")

    def _save_fixer_basename(path):
        norm = _save_fixer_norm_path(path)
        return os.path.basename(norm) if norm else u""

    def _save_fixer_norm_text_keep_punct(text):
        """Убирает текстовые теги Ren'Py и лишние пробелы, сохраняя пунктуацию."""
        if text is None:
            return u""
        s = _save_fixer_to_text(text)
        s = _SAVE_FIXER_TAG_RE.sub(u"", s)
        s = s.lower()
        s = _SAVE_FIXER_SPACE_RE.sub(u" ", s).strip()
        return s

    def _save_fixer_norm_text(text):
        """Полная нормализация (без тегов и пунктуации) только для запасного поиска по контексту."""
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
        return obj is not None and hasattr(obj, "__contains__") and (hasattr(obj, "items") or hasattr(obj, "iteritems"))

    def _save_fixer_iter_items(mapping):
        if hasattr(mapping, "iteritems"):
            return mapping.iteritems()
        return mapping.items()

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
        """Определяет, похож ли элемент на идентификатор метки или AST-узла Ren'Py."""
        key = _save_fixer_node_key(node_id)
        if key is None:
            return False
        if isinstance(key, _SAVE_FIXER_STR_TYPES):
            return True
        if isinstance(key, tuple) and len(key) >= 1 and isinstance(key[0], _SAVE_FIXER_STR_TYPES):
            return True
        return False

    def _save_fixer_is_critical_label(node_id):
        """Проверяет, относится ли метка или имя узла к защищённым критическим меткам."""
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
            if len(node_id) >= 3 and isinstance(node_id[2], int):
                return node_id[2]
            if len(node_id) == 2 and isinstance(node_id[1], int):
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
        """Собирает управляющие исключения Ren'Py для обязательного повторного проброса."""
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
            if isinstance(cls, type) and issubclass(cls, BaseException) and cls not in found:
                found.append(cls)
        return tuple(found)

    def _save_fixer_is_dangerous_global(module, name):
        """Точечная проверка опасных (module, name) пар.
        Внимание: defence-in-depth, не полноценная изоляция pickle.
        """
        mod_s = _save_fixer_to_text(module)
        name_s = _save_fixer_to_text(name)
        top_mod = mod_s.split(u".")[0] if mod_s else u""
        if top_mod in _SAVE_FIXER_DANGEROUS_MODULES:
            return True
        if (str(mod_s), str(name_s)) in _SAVE_FIXER_DANGEROUS_GLOBALS:
            return True
        return False

    def _save_fixer_safe_loads(log_data):
        """Десериализует pickle с точечным denylist и переименованием модулей.
        Использует локальный класс внутри функции, чтобы не загрязнять store.
        """
        renamed_hits = []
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

                return base_unpickler.find_class(self, target_mod, name)

        obj = _LocalSafeUnpickler(io.BytesIO(log_data)).load()
        return obj, renamed_hits

    def _save_fixer_get_say_info(rb):
        stores = getattr(rb, "stores", None)
        if not _save_fixer_is_mapping(stores):
            return None, None
        st = stores.get("store")
        if not _save_fixer_is_mapping(st):
            return None, None
        raw_who = st.get("_last_say_who")
        who = _save_fixer_to_text(raw_who) if raw_who is not None else None
        if "_last_say_what" not in st:
            return who, None
        raw_what = st.get("_last_say_what")
        what = _save_fixer_to_text(raw_what) if raw_what is not None else None
        return who, what

    def _save_fixer_build_index(namemap):
        say_type = getattr(getattr(renpy, "ast", None), "Say", None)
        index = {
            "by_exact": {},
            "by_punct": {},
            "by_norm": {},
            "by_base_punct": {},
            "by_base_norm": {},
            "seq_by_file": {},
            "seq_by_base": {},
        }
        for k, v in _save_fixer_iter_items(namemap):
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
            base = _save_fixer_basename(fpath)
            raw_who = getattr(v, "who", None)
            who = _save_fixer_to_text(raw_who) if raw_who is not None else None
            what = _save_fixer_to_text(getattr(v, "what", u""))
            pwhat = _save_fixer_norm_text_keep_punct(what)
            nwhat = _save_fixer_norm_text(what)
            linenum = getattr(v, "linenumber", None)
            if not isinstance(linenum, int):
                linenum = _save_fixer_extract_line_hint(node_key) or 0

            entry = {
                "name": node_key,
                "file": fpath,
                "base": base,
                "who": who,
                "what": what,
                "pwhat": pwhat,
                "nwhat": nwhat,
                "line": linenum,
            }

            index["by_exact"].setdefault((fpath, who, what), []).append(entry)
            index["by_punct"].setdefault((fpath, who, pwhat), []).append(entry)
            index["by_norm"].setdefault((fpath, who, nwhat), []).append(entry)
            index["by_base_punct"].setdefault((base, who, pwhat), []).append(entry)
            index["by_base_norm"].setdefault((base, who, nwhat), []).append(entry)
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

    def _save_fixer_get_neighbors(log_entries, idx, radius=3):
        prev_ctx = []
        next_ctx = []
        start = max(0, idx - radius)
        for j in range(start, idx):
            w, t = _save_fixer_get_say_info(log_entries[j])
            if t is not None:
                item = (w, _save_fixer_norm_text_keep_punct(t))
                if not prev_ctx or prev_ctx[-1] != item:
                    prev_ctx.append(item)
        end = min(len(log_entries), idx + radius + 1)
        for j in range(idx + 1, end):
            w, t = _save_fixer_get_say_info(log_entries[j])
            if t is not None:
                item = (w, _save_fixer_norm_text_keep_punct(t))
                if not next_ctx or next_ctx[-1] != item:
                    next_ctx.append(item)
        return prev_ctx[-3:], next_ctx[:3]

    def _save_fixer_pick_candidate(candidates, seq, prev_ctx, next_ctx, pos_key="_pos", require_context=False):
        """Выбирает кандидата строго без угадывания:
        - критические метки отбрасываются;
        - при нескольких кандидатах требуется положительный уникальный счёт по контексту;
        - при ничьей или нулевом контексте возвращается None.
        """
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
            if seq is not None and isinstance(pos, int):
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

    def _save_fixer_window_match(seq, prev_ctx):
        """Ищет единственное строгое совпадение окна предыдущих реплик в файле."""
        if not seq or not prev_ctx:
            return None
        for win_len in range(min(3, len(prev_ctx)), 0, -1):
            window = prev_ctx[-win_len:]
            matches = []
            for pos in range(win_len, len(seq)):
                ok = True
                for k in range(win_len):
                    e = seq[pos - win_len + k]
                    if (e["who"], e["pwhat"]) != window[k]:
                        ok = False
                        break
                if ok and not _save_fixer_is_critical_label(seq[pos]["name"]):
                    matches.append(seq[pos])
            if len(matches) == 1:
                return matches[0]["name"]
        return None

    def _save_fixer_remap_log(log, namemap):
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
            }

        stats = {
            "remapped": 0,
            "valid": 0,
            "unresolved": 0,
            "return_cleaned": 0,
            "return_opaque_kept": 0,
            "rolled_back": 0,
        }
        resolved_map = {}

        for i, rb in enumerate(entries):
            ctx = getattr(rb, "context", None)
            if ctx is None:
                continue

            # Безопасная обработка return_stack:
            # непрозрачные и unhashable элементы сохраняются без падения и удаления.
            ret_stack = getattr(ctx, "return_stack", None)
            if _save_fixer_is_seq(ret_stack) and len(ret_stack) > 0:
                new_stack = []
                for ret_id in ret_stack:
                    if not _save_fixer_is_script_node_id(ret_id):
                        new_stack.append(ret_id)
                        stats["return_opaque_kept"] += 1
                    elif _save_fixer_is_valid_node_id(ret_id, namemap):
                        new_stack.append(ret_id)
                    else:
                        ret_key = _save_fixer_node_key(ret_id)
                        if ret_key is not None and _save_fixer_safe_in(ret_key, resolved_map):
                            target = resolved_map[ret_key]
                            if not _save_fixer_is_critical_label(target):
                                new_stack.append(target)
                                stats["return_cleaned"] += 1
                            else:
                                new_stack.append(ret_id)
                        else:
                            stats["return_cleaned"] += 1
                ctx.return_stack = new_stack

            current = getattr(ctx, "current", None)
            if _save_fixer_is_valid_node_id(current, namemap):
                stats["valid"] += 1
                continue

            cur_key = _save_fixer_node_key(current)
            if cur_key is None:
                stats["unresolved"] += 1
                continue

            # Критические метки никогда не ремапятся на случайные реплики.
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

            who, what = _save_fixer_get_say_info(rb)
            pwhat = _save_fixer_norm_text_keep_punct(what)
            nwhat = _save_fixer_norm_text(what)
            prev_ctx, next_ctx = _save_fixer_get_neighbors(entries, i)
            seq_file = index["seq_by_file"].get(fpath) if fpath else None
            seq_base = index["seq_by_base"].get(base) if base else None

            new_node = None

            if fpath and what is not None:
                cands = index["by_exact"].get((fpath, who, what))
                if cands:
                    new_node = _save_fixer_pick_candidate(cands, seq_file, prev_ctx, next_ctx)

            if new_node is None and fpath and pwhat:
                cands = index["by_punct"].get((fpath, who, pwhat))
                if cands:
                    new_node = _save_fixer_pick_candidate(cands, seq_file, prev_ctx, next_ctx)

            if new_node is None and fpath and nwhat:
                cands = index["by_norm"].get((fpath, who, nwhat))
                if cands:
                    new_node = _save_fixer_pick_candidate(cands, seq_file, prev_ctx, next_ctx, require_context=True)

            if new_node is None and seq_file and prev_ctx:
                new_node = _save_fixer_window_match(seq_file, prev_ctx)

            if new_node is None and base and pwhat:
                cands = index["by_base_punct"].get((base, who, pwhat))
                if cands:
                    new_node = _save_fixer_pick_candidate(cands, seq_base, prev_ctx, next_ctx, pos_key="_base_pos")

            if new_node is None and base and nwhat:
                cands = index["by_base_norm"].get((base, who, nwhat))
                if cands:
                    new_node = _save_fixer_pick_candidate(cands, seq_base, prev_ctx, next_ctx, pos_key="_base_pos", require_context=True)

            if new_node is not None and not _save_fixer_is_critical_label(new_node):
                if _save_fixer_is_hashable(cur_key):
                    resolved_map[cur_key] = new_node
                ctx.current = new_node
                stats["remapped"] += 1
            else:
                stats["unresolved"] += 1

        # Откат хвоста к последней валидной некритической точке (не к start/main_menu).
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
                    stats["rolled_back"] = len(entries) - 1 - valid_idx
                    del entries[valid_idx + 1:]

        return stats

    def _save_fixer_is_recoverable_load_error(exc):
        script_err = getattr(getattr(renpy, "script", None), "ScriptError", None)
        if script_err is not None and isinstance(exc, script_err):
            return True
        msg = _save_fixer_to_text(exc).lower()
        if u"couldn't find a place to stop rolling back" in msg:
            return True
        if u"could not find label" in msg:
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
        return u""

    def _save_fixer_retry_load(slot):
        slot = _save_fixer_resolve_slot(slot)
        details = _save_fixer_build_error_details(slot)
        if not slot:
            return False, u"Не удалось определить слот сохранения для восстановления.", details

        try:
            save_dump = renpy.loadsave.location.load(slot)
        except _SAVE_FIXER_IO_ERRORS as exc:
            return False, u"Не удалось прочитать файл сохранения: {0}".format(_save_fixer_to_text(exc)), details

        if isinstance(save_dump, tuple) and len(save_dump) == 2:
            log_data, signature = save_dump
        else:
            log_data = save_dump
            signature = u""

        savetoken = getattr(renpy, "savetoken", None)
        if signature and savetoken is not None and hasattr(savetoken, "check_load"):
            try:
                if not savetoken.check_load(log_data, signature):
                    return False, u"Проверка подписи сохранения не пройдена. Загрузка отменена из соображений безопасности.", details
            except Exception as exc:
                return False, u"Ошибка при проверке подписи сохранения: {0}".format(_save_fixer_to_text(exc)), details

        try:
            (roots, log), renamed_mods = _save_fixer_safe_loads(log_data)
        except ValueError as sec_exc:
            msg = _save_fixer_to_text(sec_exc)
            if u"Blocked unsafe pickle global" in msg:
                return False, u"Загрузка остановлена: обнаружен небезопасный объект в сохранении.", details
            return False, u"Файл сохранения повреждён: {0}".format(msg), details
        except (AttributeError, ImportError) as mod_exc:
            return False, u"Сохранение ссылается на удалённый класс или модуль: {0}".format(_save_fixer_to_text(mod_exc)), details
        except Exception as exc:
            return False, u"Файл сохранения повреждён: {0}".format(_save_fixer_to_text(exc)), details

        namemap = getattr(getattr(renpy.game, "script", None), "namemap", None)
        if not _save_fixer_is_namemap(namemap):
            return False, u"Не удалось получить карту скриптов Ren'Py (namemap: {0}).".format(_save_fixer_to_text(type(namemap).__name__)), details

        stats = _save_fixer_remap_log(log, namemap)

        summary = u""
        try:
            summary = u"Ren'Py {0}. Восстановлено точек: {1}. Удалено битых возвратов: {2}. Сохранено непрозрачных: {3}. Откат хвоста: {4}.".format(
                _save_fixer_get_engine_version(),
                stats["remapped"],
                stats["return_cleaned"],
                stats["return_opaque_kept"],
                stats["rolled_back"],
            )
            if renamed_mods:
                summary += u" Переименовано модулей: {0}.".format(u", ".join(renamed_mods))
            _sf_log_fn = getattr(renpy, "log", None)
            if callable(_sf_log_fn):
                _sf_log_fn(summary)
        except Exception:
            pass

        if summary:
            details = u"{0}\n{1}".format(details, summary)

        _sf_ctrl = _save_fixer_get_ctrl_exceptions()
        try:
            log.unfreeze(roots, label="_after_load")
        except _sf_ctrl:
            raise
        except Exception as exc:
            return False, u"Не удалось запустить игру после восстановления: {0}".format(_save_fixer_to_text(exc)), details
        return True, u"", details

    def _save_fixer_make_wrapper(orig_fn):
        def _save_fixer_load_wrapper(filename, *args, **kwargs):
            global _save_fixer_in_recovery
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

    _save_fixer_install_wrapper()
    del _save_fixer_install_wrapper
