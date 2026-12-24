## save_fixer.rpy
## Восстановление сохранений Ren'Py после обновления скриптов (6.99 / 7.x / 8.x).
## Не создаёт пользовательских классов в store и default-переменных — файл можно безопасно удалить.

label _save_fixer_load_failed:
    scene expression Solid("#000000") with fade
    "Не удалось загрузить сохранение штатным способом. Возможно, после обновления игры изменились номера строк, метки или структура скриптов."
    menu:
        "Попробовать восстановить":
            $ _sf_ok, _sf_msg = _save_fixer_retry_load(getattr(persistent, "_save_fixer_last_slot", None))
            if not _sf_ok:
                "[_sf_msg]"
                $ _return = False
                return
            else:
                "Восстановление не завершило переход к сцене."
                $ _return = False
                return
        "В главное меню":
            $ _return = False
            return


init python:
    import os
    import re
    import zipfile
    import zlib

    try:
        _SAVE_FIXER_STR_TYPES = (basestring,)
        _SAVE_FIXER_TEXT_TYPE = unicode
    except NameError:
        _SAVE_FIXER_STR_TYPES = (str,)
        _SAVE_FIXER_TEXT_TYPE = str

    config.load_failed_label = "_save_fixer_load_failed"
    _save_fixer_in_recovery = False

    _SAVE_FIXER_TAG_RE = re.compile(u"\\{[^{}]*\\}")
    _SAVE_FIXER_PUNCT_RE = re.compile(u"[^\\w\\s]", re.UNICODE)
    _SAVE_FIXER_SPACE_RE = re.compile(u"\\s+")

    _SAVE_FIXER_MODULE_RENAMES = (
        ("pygame_sdl2", "renpy.pygame"),
    )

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
                return r.decode("utf-8", "replace") if isinstance(r, bytes) else _SAVE_FIXER_TEXT_TYPE(r)
            except Exception:
                return u""

    def _save_fixer_norm_path(path):
        if not path:
            return u""
        return _save_fixer_to_text(path).replace(u"\\", u"/").lstrip(u"/")

    def _save_fixer_basename(path):
        norm = _save_fixer_norm_path(path)
        return os.path.basename(norm) if norm else u""

    def _save_fixer_norm_text(text):
        if text is None:
            return u""
        s = _save_fixer_to_text(text)
        s = _SAVE_FIXER_TAG_RE.sub(u"", s)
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

    def _save_fixer_node_key(node_id):
        if isinstance(node_id, _SAVE_FIXER_STR_TYPES):
            return node_id if node_id else None
        if isinstance(node_id, tuple):
            return node_id if len(node_id) >= 1 else None
        if isinstance(node_id, list):
            return tuple(node_id) if len(node_id) >= 1 else None
        return None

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
            return key in namemap
        if not isinstance(key[0], _SAVE_FIXER_STR_TYPES):
            return False
        return key in namemap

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
            "by_norm": {},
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
            fpath = _save_fixer_norm_path(node_key[0])
            base = _save_fixer_basename(fpath)
            raw_who = getattr(v, "who", None)
            who = _save_fixer_to_text(raw_who) if raw_who is not None else None
            what = _save_fixer_to_text(getattr(v, "what", u""))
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
                "nwhat": nwhat,
                "line": linenum,
            }

            index["by_exact"].setdefault((fpath, who, what), []).append(entry)
            index["by_norm"].setdefault((fpath, who, nwhat), []).append(entry)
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
                item = (w, _save_fixer_norm_text(t))
                if not prev_ctx or prev_ctx[-1] != item:
                    prev_ctx.append(item)
        end = min(len(log_entries), idx + radius + 1)
        for j in range(idx + 1, end):
            w, t = _save_fixer_get_say_info(log_entries[j])
            if t is not None:
                item = (w, _save_fixer_norm_text(t))
                if not next_ctx or next_ctx[-1] != item:
                    next_ctx.append(item)
        return prev_ctx[-3:], next_ctx[:3]

    def _save_fixer_pick_candidate(candidates, seq, prev_ctx, next_ctx, line_hint, pos_key="_pos"):
        if len(candidates) == 1:
            return candidates[0]["name"]

        best_entry = None
        best_score = None
        tied = False
        for entry in candidates:
            score = 0
            pos = entry.get(pos_key)
            if seq is not None and isinstance(pos, int):
                for offset, expected in enumerate(reversed(prev_ctx), 1):
                    p = pos - offset
                    if p >= 0:
                        actual = (seq[p]["who"], seq[p]["nwhat"])
                        if actual == expected:
                            score += 10 - offset
                for offset, expected in enumerate(next_ctx, 1):
                    p = pos + offset
                    if p < len(seq):
                        actual = (seq[p]["who"], seq[p]["nwhat"])
                        if actual == expected:
                            score += 10 - offset

            dist = abs(entry["line"] - line_hint) if isinstance(line_hint, int) else 0
            key = (score, -dist)
            if best_score is None or key > best_score:
                best_score = key
                best_entry = entry
                tied = False
            elif key == best_score:
                tied = True

        if best_entry is None or tied:
            return None
        return best_entry["name"]

    def _save_fixer_window_match(seq, prev_ctx):
        if not seq or not prev_ctx:
            return None
        for win_len in range(min(3, len(prev_ctx)), 0, -1):
            window = prev_ctx[-win_len:]
            matches = []
            for pos in range(win_len, len(seq)):
                ok = True
                for k in range(win_len):
                    e = seq[pos - win_len + k]
                    if (e["who"], e["nwhat"]) != window[k]:
                        ok = False
                        break
                if ok:
                    matches.append(seq[pos])
            if len(matches) == 1:
                return matches[0]["name"]
        return None

    def _save_fixer_remap_log(log, namemap):
        index = _save_fixer_build_index(namemap)
        entries = getattr(log, "log", None)
        if not _save_fixer_is_seq(entries):
            return {"remapped": 0, "valid": 0, "unresolved": 0, "return_cleaned": 0, "rolled_back": 0}

        stats = {
            "remapped": 0,
            "valid": 0,
            "unresolved": 0,
            "return_cleaned": 0,
            "rolled_back": 0,
        }
        resolved_map = {}

        for i, rb in enumerate(entries):
            ctx = getattr(rb, "context", None)
            if ctx is None:
                continue

            # Очистка return_stack от отсутствующих меток и узлов
            ret_stack = getattr(ctx, "return_stack", None)
            if _save_fixer_is_seq(ret_stack) and len(ret_stack) > 0:
                new_stack = []
                for ret_id in ret_stack:
                    ret_key = _save_fixer_node_key(ret_id)
                    if _save_fixer_is_valid_node_id(ret_id, namemap):
                        new_stack.append(ret_key)
                    elif ret_key is not None and ret_key in resolved_map:
                        new_stack.append(resolved_map[ret_key])
                        stats["return_cleaned"] += 1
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

            # Неизвестная строковая метка: ищем по контексту или откатываем хвост
            if isinstance(cur_key, _SAVE_FIXER_STR_TYPES):
                fpath = u""
                base = u""
                line_hint = None
            elif isinstance(cur_key[0], _SAVE_FIXER_STR_TYPES):
                fpath = _save_fixer_norm_path(cur_key[0])
                base = _save_fixer_basename(fpath)
                line_hint = _save_fixer_extract_line_hint(cur_key)
            else:
                stats["unresolved"] += 1
                continue

            who, what = _save_fixer_get_say_info(rb)
            nwhat = _save_fixer_norm_text(what)
            prev_ctx, next_ctx = _save_fixer_get_neighbors(entries, i)
            seq_file = index["seq_by_file"].get(fpath) if fpath else None
            seq_base = index["seq_by_base"].get(base) if base else None

            new_node = None

            if fpath and what is not None:
                cands = index["by_exact"].get((fpath, who, what))
                if cands:
                    new_node = _save_fixer_pick_candidate(cands, seq_file, prev_ctx, next_ctx, line_hint)

            if new_node is None and fpath and nwhat:
                cands = index["by_norm"].get((fpath, who, nwhat))
                if cands:
                    new_node = _save_fixer_pick_candidate(cands, seq_file, prev_ctx, next_ctx, line_hint)

            if new_node is None and seq_file and prev_ctx:
                new_node = _save_fixer_window_match(seq_file, prev_ctx)

            if new_node is None and base and nwhat:
                cands = index["by_base_norm"].get((base, who, nwhat))
                if cands:
                    new_node = _save_fixer_pick_candidate(cands, seq_base, prev_ctx, next_ctx, line_hint, pos_key="_base_pos")

            if new_node is not None:
                resolved_map[cur_key] = new_node
                ctx.current = new_node
                stats["remapped"] += 1
            else:
                stats["unresolved"] += 1

        # Откат хвоста к последней валидной точке
        if len(entries) > 0:
            last_ctx = getattr(entries[-1], "context", None)
            last_cur = getattr(last_ctx, "current", None) if last_ctx is not None else None
            if not _save_fixer_is_valid_node_id(last_cur, namemap):
                valid_idx = -1
                for j in range(len(entries) - 1, -1, -1):
                    c = getattr(entries[j], "context", None)
                    cur = getattr(c, "current", None) if c is not None else None
                    if _save_fixer_is_valid_node_id(cur, namemap):
                        valid_idx = j
                        break
                if valid_idx >= 0:
                    stats["rolled_back"] = len(entries) - 1 - valid_idx
                    del entries[valid_idx + 1:]

        return stats

    def _save_fixer_get_pickle_loads():
        try:
            from renpy.compat.pickle import loads as _sf_loads
            return _sf_loads
        except Exception:
            pass
        try:
            import cPickle
            return cPickle.loads
        except ImportError:
            import pickle
            return pickle.loads

    def _save_fixer_fallback_loads(log_data):
        """Локальный Unpickler для переименованных модулей (pygame_sdl2 -> renpy.pygame)."""
        import io
        import pickle

        renamed_hits = []

        class _LocalRenameUnpickler(pickle.Unpickler):
            def find_class(self, module, name):
                target_mod = module
                for old_prefix, new_prefix in _SAVE_FIXER_MODULE_RENAMES:
                    if module == old_prefix or module.startswith(old_prefix + "."):
                        target_mod = new_prefix + module[len(old_prefix):]
                        label = u"{0} -> {1}".format(_save_fixer_to_text(module), _save_fixer_to_text(target_mod))
                        if label not in renamed_hits:
                            renamed_hits.append(label)
                        break
                return pickle.Unpickler.find_class(self, target_mod, name)

        obj = _LocalRenameUnpickler(io.BytesIO(log_data)).load()
        return obj, renamed_hits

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
            return slot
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
        if not slot:
            return False, u"Не удалось определить слот сохранения для восстановления."

        try:
            save_dump = renpy.loadsave.location.load(slot)
        except (OSError, IOError, KeyError, ValueError, EOFError, zipfile.BadZipFile, zlib.error) as exc:
            return False, u"Не удалось прочитать файл сохранения: {0}".format(_save_fixer_to_text(exc))

        if isinstance(save_dump, tuple) and len(save_dump) == 2:
            log_data, signature = save_dump
        else:
            log_data = save_dump
            signature = u""

        savetoken = getattr(renpy, "savetoken", None)
        if signature and savetoken is not None and hasattr(savetoken, "check_load"):
            try:
                if not savetoken.check_load(log_data, signature):
                    return False, u"Проверка подписи сохранения не пройдена — загрузка отменена из соображений безопасности."
            except Exception as exc:
                return False, u"Ошибка при проверке подписи сохранения: {0}".format(_save_fixer_to_text(exc))

        _sf_loads = _save_fixer_get_pickle_loads()
        renamed_mods = []

        try:
            roots, log = _sf_loads(log_data)
        except (AttributeError, ImportError) as first_exc:
            try:
                (roots, log), renamed_mods = _save_fixer_fallback_loads(log_data)
            except Exception as fallback_exc:
                return False, u"Сохранение ссылается на удалённый класс или модуль: {0}".format(_save_fixer_to_text(fallback_exc))
        except Exception as exc:
            return False, u"Файл сохранения повреждён: {0}".format(_save_fixer_to_text(exc))

        namemap = getattr(getattr(renpy.game, "script", None), "namemap", None)
        if not _save_fixer_is_namemap(namemap):
            return False, u"Не удалось получить карту скриптов Ren'Py (namemap: {0}).".format(_save_fixer_to_text(type(namemap).__name__))

        stats = _save_fixer_remap_log(log, namemap)

        try:
            summary = u"Восстановлено точек: {0}. Удалено битых возвратов: {1}. Откат хвоста: {2}.".format(
                stats["remapped"], stats["return_cleaned"], stats["rolled_back"]
            )
            if renamed_mods:
                summary += u" Переименовано модулей: {0}.".format(u", ".join(renamed_mods))
            _sf_log_fn = getattr(renpy, "log", None)
            if callable(_sf_log_fn):
                _sf_log_fn(summary)
        except Exception:
            pass

        _sf_ctrl = tuple(
            c for c in (
                getattr(getattr(renpy, "game", None), "JumpException", None),
                getattr(getattr(renpy, "game", None), "CallException", None),
                getattr(getattr(renpy, "game", None), "FullRestartException", None),
                getattr(getattr(renpy, "game", None), "RestartContext", None),
                getattr(getattr(renpy, "game", None), "QuitException", None),
            )
            if isinstance(c, type) and issubclass(c, BaseException)
        )
        try:
            log.unfreeze(roots, label="_after_load")
        except _sf_ctrl:
            raise
        except Exception as exc:
            return False, u"Не удалось запустить игру после восстановления: {0}".format(_save_fixer_to_text(exc))
        return True, u""

    def _save_fixer_make_wrapper(orig_fn):
        def _save_fixer_load_wrapper(filename, *args, **kwargs):
            global _save_fixer_in_recovery
            try:
                persistent._save_fixer_last_slot = _save_fixer_to_text(filename) if filename is not None else u""
            except Exception:
                pass
            try:
                return orig_fn(filename, *args, **kwargs)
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
                    finally:
                        _save_fixer_in_recovery = False
                raise
        _save_fixer_load_wrapper._save_fixer_wrapped = True
        return _save_fixer_load_wrapper

    _sf_orig_renpy_load = getattr(renpy, "load", None)
    _sf_loadsave_mod = getattr(renpy, "loadsave", None)
    _sf_orig_ls_load = getattr(_sf_loadsave_mod, "load", None) if _sf_loadsave_mod is not None else None

    if callable(_sf_orig_renpy_load) and not getattr(_sf_orig_renpy_load, "_save_fixer_wrapped", False):
        _sf_wrapped = _save_fixer_make_wrapper(_sf_orig_renpy_load)
        renpy.load = _sf_wrapped
        if _sf_orig_ls_load is _sf_orig_renpy_load:
            renpy.loadsave.load = _sf_wrapped
        elif callable(_sf_orig_ls_load) and not getattr(_sf_orig_ls_load, "_save_fixer_wrapped", False):
            renpy.loadsave.load = _save_fixer_make_wrapper(_sf_orig_ls_load)
    elif callable(_sf_orig_ls_load) and not getattr(_sf_orig_ls_load, "_save_fixer_wrapped", False):
        renpy.loadsave.load = _save_fixer_make_wrapper(_sf_orig_ls_load)
