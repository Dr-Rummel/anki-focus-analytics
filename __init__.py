import calendar
import json
from datetime import date, datetime, timedelta
from statistics import median as calc_median
from typing import Any, Dict, List, Optional, Tuple

from aqt import gui_hooks, mw

from .charts import build_widget_html, build_widget_inner_html
from .stats import (
    DEFAULT_CONFIG,
    TIME_OF_DAY_BUCKETS_BY_LANG,
    compute_active_pct,
    compute_focus_pct,
    compute_retention_stats,
    compute_rolling_avg,
    compute_wall_time_sec,
    empty_tod_stats,
    hour_to_tod_idx,
)

_state: Dict[str, Any] = {
    "selected_date": None,
    "month_year": None,
    "month_num": None,
    "monthly_collapsed": False,
    "zoomed_session_num": None,
}

_monthly_cache: Dict[str, Any] = {"key": None, "value": None}

_BOOL_CONFIG_KEYS = {
    "daily_auto_scale",
    "show_raw_line",
    "show_average_line",
    "show_median_line",
    "show_trend_line",
    "smooth_trend_line",
    "show_target_line",
    "show_sessions",
    "show_focus_zones",
    "show_again_markers",
    "show_micropause_markers",
    "show_area_fill",
    "show_monthly_chart",
    "show_monthly_volume_bars",
    "show_monthly_weekends",
    "monthly_auto_scale",
    "show_best_time_of_day",
}

# (kind, min_val, max_val)
_NUMERIC_CONFIG_SPECS: Dict[str, Tuple[str, float, float]] = {
    "trend_window": ("int", 2, 200),
    "target_seconds": ("float", 1.0, 300.0),
    "session_gap_minutes": ("int", 1, 240),
    "max_seconds": ("int", 10, 600),
    "outlier_cutoff_seconds": ("int", 0, 3600),
    "focus_good_seconds": ("float", 1.0, 300.0),
    "focus_bad_seconds": ("float", 2.0, 600.0),
    "micropause_threshold_seconds": ("int", 5, 300),
    "max_width_px": ("int", 480, 2400),
}


def _invalidate_monthly_cache() -> None:
    _monthly_cache["key"] = None
    _monthly_cache["value"] = None


def _resolve_language(cfg: Dict[str, Any]) -> str:
    raw = str(cfg.get("language", "auto")).strip().lower()
    if raw in ("de", "en"):
        return raw
    try:
        from aqt.lang import current_lang
        if current_lang:
            return "de" if str(current_lang).lower().startswith("de") else "en"
    except Exception:
        pass
    try:
        pm_lang = mw.pm.meta.get("defaultLang", "")
        if pm_lang:
            return "de" if str(pm_lang).lower().startswith("de") else "en"
    except Exception:
        pass
    return "de"


def _get_config() -> Dict[str, Any]:
    cfg = dict(DEFAULT_CONFIG)
    try:
        user_cfg = mw.addonManager.getConfig(__name__)
        if isinstance(user_cfg, dict):
            cfg.update(user_cfg)
    except Exception:
        pass
    return cfg


def _save_config(cfg: Dict[str, Any]) -> None:
    try:
        mw.addonManager.writeConfig(__name__, cfg)
    except Exception:
        pass


def _get_rollover_hour() -> int:
    try:
        rollover = mw.col.get_preferences().scheduling.rollover
        if 0 <= int(rollover) <= 23:
            return int(rollover)
    except Exception:
        pass
    try:
        rollover = mw.col.conf.get("rollover", 4)
        if 0 <= int(rollover) <= 23:
            return int(rollover)
    except Exception:
        pass
    return 4


def _get_anki_today() -> date:
    now = datetime.now()
    rollover = _get_rollover_hour()
    return now.date() - timedelta(days=1) if now.hour < rollover else now.date()


def _day_bounds_ms(target_date: date) -> Tuple[int, int]:
    rollover = _get_rollover_hour()
    start_dt = datetime(target_date.year, target_date.month, target_date.day, rollover, 0, 0)
    end_dt = start_dt + timedelta(days=1)
    return int(start_dt.timestamp() * 1000), int(end_dt.timestamp() * 1000)


def _fetch_day_reviews(target_date: date, outlier_cutoff_sec: int = 0) -> Tuple[List[Tuple[int, int, int, int, int]], int]:
    if not mw.col or not mw.col.db:
        return [], 0
    start_ms, end_ms = _day_bounds_ms(target_date)
    if outlier_cutoff_sec > 0:
        cutoff_ms = outlier_cutoff_sec * 1000
        rows = mw.col.db.all(
            "SELECT id, cid, time, ease, type FROM revlog WHERE id >= ? AND id < ? AND time > 0 AND time <= ? ORDER BY id ASC",
            start_ms,
            end_ms,
            cutoff_ms,
        )
        out_row = mw.col.db.first(
            "SELECT COUNT(*) FROM revlog WHERE id >= ? AND id < ? AND time > ?",
            start_ms,
            end_ms,
            cutoff_ms,
        )
        outliers = int(out_row[0]) if out_row else 0
    else:
        rows = mw.col.db.all(
            "SELECT id, cid, time, ease, type FROM revlog WHERE id >= ? AND id < ? AND time > 0 ORDER BY id ASC",
            start_ms,
            end_ms,
        )
        outliers = 0
    return [(int(r[0]), int(r[1]), int(r[2]), int(r[3]), int(r[4])) for r in rows], outliers


def _fetch_monthly_stats(
    year: int,
    month: int,
    trend_window: int,
    focus_good_sec: float,
    session_gap_min: int,
    outlier_cutoff_sec: int = 0,
    lang: str = "de",
) -> Tuple[List[Tuple[Any, ...]], Dict[str, Any], int]:
    days_in_month = calendar.monthrange(year, month)[1]
    empty_days = [(d, 0, None, None, None, 0.0, 0.0, None, 0) for d in range(1, days_in_month + 1)]
    empty_summary: Dict[str, Any] = {
        "total_cards": 0,
        "active_days": 0,
        "avg_sec": None,
        "med_sec": None,
        "focus_pct": None,
        "wall_sec": 0.0,
        "active_sec": 0.0,
        "active_pct": None,
        "retention_pct": None,
        "again_cnt": 0,
        "tod_stats": empty_tod_stats(lang),
    }
    if not mw.col or not mw.col.db:
        return empty_days, empty_summary, 0

    first_start_ms, _ = _day_bounds_ms(date(year, month, 1))
    _, last_end_ms = _day_bounds_ms(date(year, month, days_in_month))
    rollover = _get_rollover_hour()

    fp_row = mw.col.db.first(
        "SELECT COUNT(*), COALESCE(MAX(id), 0) FROM revlog WHERE id >= ? AND id < ? AND time > 0",
        first_start_ms,
        last_end_ms,
    )
    cache_key = (
        year, month, rollover, int(trend_window), round(float(focus_good_sec), 2),
        int(session_gap_min), int(outlier_cutoff_sec), lang,
        int(fp_row[0]) if fp_row else 0, int(fp_row[1]) if fp_row else 0,
    )
    if _monthly_cache["key"] == cache_key and _monthly_cache["value"] is not None:
        return _monthly_cache["value"]

    if outlier_cutoff_sec > 0:
        cutoff_ms = outlier_cutoff_sec * 1000
        rows = mw.col.db.all(
            "SELECT id, time, ease FROM revlog WHERE id >= ? AND id < ? AND time > 0 AND time <= ? ORDER BY id ASC",
            first_start_ms,
            last_end_ms,
            cutoff_ms,
        )
        out_row = mw.col.db.first(
            "SELECT COUNT(*) FROM revlog WHERE id >= ? AND id < ? AND time > ?",
            first_start_ms,
            last_end_ms,
            cutoff_ms,
        )
        outliers_ignored = int(out_row[0]) if out_row else 0
    else:
        rows = mw.col.db.all(
            "SELECT id, time, ease FROM revlog WHERE id >= ? AND id < ? AND time > 0 ORDER BY id ASC",
            first_start_ms,
            last_end_ms,
        )
        outliers_ignored = 0

    by_day: Dict[int, List[Tuple[int, int, int, int]]] = {d: [] for d in range(1, days_in_month + 1)}
    all_times: List[float] = []
    all_again_cnt = 0

    for rev_id, dur_ms, ease in rows:
        rev_id_i, dur_ms_i, ease_i = int(rev_id), int(dur_ms), int(ease)
        dt = datetime.fromtimestamp(rev_id_i / 1000.0)
        anki_d = dt.date() - timedelta(days=1) if dt.hour < rollover else dt.date()
        if anki_d.year == year and anki_d.month == month:
            by_day[anki_d.day].append((rev_id_i, dur_ms_i, dt.hour, ease_i))
            all_times.append(dur_ms_i / 1000.0)
            if ease_i == 1:
                all_again_cnt += 1

    tod_acc = [[0, 0.0, 0, 0] for _ in range(4)]  # [count, sum_sec, focused_cnt, again_cnt]
    daily_stats: List[Tuple[Any, ...]] = []
    active_days = 0
    total_focused_cards = 0
    total_wall_sec = 0.0

    for d in range(1, days_in_month + 1):
        day_entries = by_day[d]
        if day_entries:
            active_days += 1
            times = [dur / 1000.0 for _, dur, _, _ in day_entries]
            day_trend = compute_rolling_avg(times, trend_window)
            day_focused = sum(1 for v in day_trend if v < focus_good_sec)
            total_focused_cards += day_focused
            day_focus_pct = compute_focus_pct(day_trend, focus_good_sec)

            day_active_sec = sum(times)
            day_wall_sec = compute_wall_time_sec([(rid, dur) for rid, dur, _, _ in day_entries], session_gap_min)
            total_wall_sec += day_wall_sec

            day_ret_pct, day_again = compute_retention_stats(day_entries)

            for (_, dur_ms_i, hr, ease_i), t_val in zip(day_entries, day_trend):
                b = tod_acc[hour_to_tod_idx(hr)]
                b[0] += 1
                b[1] += dur_ms_i / 1000.0
                if t_val < focus_good_sec:
                    b[2] += 1
                if ease_i == 1:
                    b[3] += 1

            daily_stats.append((
                d, len(times), day_active_sec / len(times), float(calc_median(times)),
                day_focus_pct, day_wall_sec, day_active_sec, day_ret_pct, day_again,
            ))
        else:
            daily_stats.append((d, 0, None, None, None, 0.0, 0.0, None, 0))

    tod_stats: List[Dict[str, Any]] = []
    best_idx, best_score = None, -1.0
    buckets = TIME_OF_DAY_BUCKETS_BY_LANG.get(lang, TIME_OF_DAY_BUCKETS_BY_LANG["de"])
    for idx, (key, label, hours) in enumerate(buckets):
        cnt, sum_sec, foc_cnt, ag_cnt = tod_acc[idx]
        if cnt > 0:
            b_avg = sum_sec / float(cnt)
            b_foc = (foc_cnt / float(cnt)) * 100.0
            b_ret = ((cnt - ag_cnt) / float(cnt)) * 100.0
            if cnt >= 10:
                score = 0.65 * b_foc + 0.35 * b_ret
                if score > best_score:
                    best_score, best_idx = score, idx
        else:
            b_avg = b_foc = b_ret = None
        tod_stats.append({
            "key": key,
            "label": label,
            "hours": hours,
            "count": cnt,
            "avg_sec": b_avg,
            "focus_pct": b_foc,
            "retention_pct": b_ret,
            "again_cnt": ag_cnt,
            "is_best": False,
        })
    if best_idx is not None:
        tod_stats[best_idx]["is_best"] = True

    total_cards = len(all_times)
    total_active_sec = sum(all_times)
    summary: Dict[str, Any] = {
        "total_cards": total_cards,
        "active_days": active_days,
        "avg_sec": (total_active_sec / total_cards) if total_cards else None,
        "med_sec": float(calc_median(all_times)) if total_cards else None,
        "focus_pct": (total_focused_cards / float(total_cards)) * 100.0 if total_cards else None,
        "wall_sec": total_wall_sec,
        "active_sec": total_active_sec,
        "active_pct": compute_active_pct(total_active_sec, total_wall_sec) if total_cards else None,
        "retention_pct": ((total_cards - all_again_cnt) / float(total_cards)) * 100.0 if total_cards else None,
        "again_cnt": all_again_cnt,
        "tod_stats": tod_stats,
    }
    result = (daily_stats, summary, outliers_ignored)
    _monthly_cache["key"] = cache_key
    _monthly_cache["value"] = result
    return result


def _ensure_state(today: date) -> Tuple[date, int, int]:
    if _state["selected_date"] is None or _state["selected_date"] > today:
        _state["selected_date"] = today
    if _state["month_year"] is None or _state["month_num"] is None:
        _state["month_year"] = _state["selected_date"].year
        _state["month_num"] = _state["selected_date"].month
    if (_state["month_year"], _state["month_num"]) > (today.year, today.month):
        _state["month_year"], _state["month_num"] = today.year, today.month
    return _state["selected_date"], _state["month_year"], _state["month_num"]


def _shift_month(year: int, month: int, delta: int) -> Tuple[int, int]:
    total = year * 12 + (month - 1) + delta
    return total // 12, (total % 12) + 1


def _collect_render_data() -> Dict[str, Any]:
    today = _get_anki_today()
    sel_date, m_year, m_num = _ensure_state(today)
    cfg = _get_config()
    lang = _resolve_language(cfg)
    outlier_cutoff_sec = max(0, int(cfg.get("outlier_cutoff_seconds", DEFAULT_CONFIG["outlier_cutoff_seconds"])))
    day_rows, day_outliers = _fetch_day_reviews(sel_date, outlier_cutoff_sec)

    show_monthly = bool(cfg.get("show_monthly_chart", True))
    if show_monthly:
        trend_window = max(2, int(cfg.get("trend_window", DEFAULT_CONFIG["trend_window"])))
        focus_good_sec = max(1.0, float(cfg.get("focus_good_seconds", DEFAULT_CONFIG["focus_good_seconds"])))
        session_gap_min = max(1, int(cfg.get("session_gap_minutes", DEFAULT_CONFIG["session_gap_minutes"])))
        monthly_stats, month_summary, month_outliers = _fetch_monthly_stats(
            m_year, m_num, trend_window, focus_good_sec, session_gap_min, outlier_cutoff_sec, lang=lang
        )
    else:
        monthly_stats, month_summary, month_outliers = [], {
            "total_cards": 0, "active_days": 0, "avg_sec": None, "med_sec": None,
            "focus_pct": None, "wall_sec": 0.0, "active_sec": 0.0, "active_pct": None,
            "retention_pct": None, "again_cnt": 0, "tod_stats": empty_tod_stats(lang),
        }, 0

    return {
        "selected_date": sel_date,
        "today": today,
        "day_rows": day_rows,
        "month_year": m_year,
        "month_num": m_num,
        "monthly_stats": monthly_stats,
        "month_summary": month_summary,
        "monthly_collapsed": bool(_state["monthly_collapsed"]),
        "config": cfg,
        "day_outliers_ignored": day_outliers,
        "month_outliers_ignored": month_outliers,
        "zoomed_session_num": _state["zoomed_session_num"],
        "lang": lang,
    }


def _update_widget_in_place() -> None:
    if not mw.deckBrowser or not mw.deckBrowser.web:
        return
    try:
        render_data = _collect_render_data()
        inner_html = build_widget_inner_html(**render_data)
    except Exception:
        mw.deckBrowser.refresh()
        return

    max_width_px = max(480, int(render_data["config"].get("max_width_px", DEFAULT_CONFIG["max_width_px"])))
    js = f"(function(){{ return typeof window.__dctgUpdate === 'function' && window.__dctgUpdate({json.dumps(inner_html)}, {json.dumps(render_data['lang'])}, {max_width_px}); }})();"

    def _after_eval(ok: Any) -> None:
        if not ok and mw.deckBrowser:
            mw.deckBrowser.refresh()

    mw.deckBrowser.web.evalWithCallback(js, _after_eval)


def _apply_inline_config_change(key: str, raw_val: str) -> bool:
    cfg = _get_config()
    if key == "language":
        val = raw_val.strip().lower()
        if val not in ("auto", "de", "en"):
            return False
        cfg["language"] = val
        _invalidate_monthly_cache()
    elif key in _BOOL_CONFIG_KEYS:
        cfg[key] = raw_val in ("1", "true", "True")
    elif key in _NUMERIC_CONFIG_SPECS:
        kind, lo, hi = _NUMERIC_CONFIG_SPECS[key]
        try:
            num = float(raw_val.replace(",", "."))
        except ValueError:
            return False
        clamped = max(lo, min(hi, num))
        if kind == "int":
            cfg[key] = int(round(clamped))
        else:
            val = round(clamped, 1)
            cfg[key] = int(val) if val.is_integer() else val
            if key == "focus_good_seconds":
                bad = float(cfg.get("focus_bad_seconds", DEFAULT_CONFIG["focus_bad_seconds"]))
                if bad <= val:
                    new_bad = round(min(600.0, val + 1.0), 1)
                    cfg["focus_bad_seconds"] = int(new_bad) if new_bad.is_integer() else new_bad
            elif key == "focus_bad_seconds":
                good = float(cfg.get("focus_good_seconds", DEFAULT_CONFIG["focus_good_seconds"]))
                if val <= good:
                    val = round(min(600.0, good + 1.0), 1)
                    cfg[key] = int(val) if val.is_integer() else val
    else:
        return False

    _save_config(cfg)
    return True


def on_deck_browser_will_render_content(deck_browser: Any, content: Any) -> None:
    try:
        content.stats += build_widget_html(**_collect_render_data())
    except Exception as exc:
        content.stats += f'<div style="color:#c0392b;font-size:12px;margin:10px;">Focus &amp; Session Analytics Error: {exc}</div>'


def on_webview_did_receive_js_message(handled: Tuple[bool, Any], message: str, context: Any) -> Tuple[bool, Any]:
    if not message.startswith("dctg_"):
        return handled

    try:
        today = _get_anki_today()
        sel_date, m_year, m_num = _ensure_state(today)

        if message == "dctg_prev":
            new_date = sel_date - timedelta(days=1)
            _state.update(selected_date=new_date, month_year=new_date.year, month_num=new_date.month, zoomed_session_num=None)
        elif message == "dctg_next":
            new_date = min(today, sel_date + timedelta(days=1))
            _state.update(selected_date=new_date, month_year=new_date.year, month_num=new_date.month, zoomed_session_num=None)
        elif message == "dctg_today":
            _state.update(selected_date=today, month_year=today.year, month_num=today.month, zoomed_session_num=None)
        elif message == "dctg_m_prev":
            ny, nm = _shift_month(m_year, m_num, -1)
            _state.update(month_year=ny, month_num=nm)
        elif message == "dctg_m_next":
            ny, nm = _shift_month(m_year, m_num, +1)
            if (ny, nm) <= (today.year, today.month):
                _state.update(month_year=ny, month_num=nm)
        elif message == "dctg_m_today":
            _state.update(month_year=today.year, month_num=today.month)
        elif message == "dctg_m_toggle":
            _state["monthly_collapsed"] = not _state["monthly_collapsed"]
        elif message == "dctg_zoom_reset":
            _state["zoomed_session_num"] = None
        elif message.startswith("dctg_zoom_session:"):
            try:
                snum = int(message.split(":", 1)[1])
                _state["zoomed_session_num"] = None if _state["zoomed_session_num"] == snum else (snum if snum >= 1 else None)
            except ValueError:
                return (True, None)
        elif message.startswith("dctg_date:"):
            try:
                chosen = date.fromisoformat(message.split(":", 1)[1])
                if chosen <= today:
                    _state.update(selected_date=chosen, month_year=chosen.year, month_num=chosen.month, zoomed_session_num=None)
            except ValueError:
                return (True, None)
        elif message.startswith("dctg_cfg:"):
            parts = message.split(":", 2)
            if len(parts) != 3 or not _apply_inline_config_change(parts[1], parts[2]):
                return (True, None)
        elif message == "dctg_cfg_reset":
            _save_config(dict(DEFAULT_CONFIG))
            _state["zoomed_session_num"] = None
            _invalidate_monthly_cache()
        else:
            return handled

        _update_widget_in_place()
    except Exception:
        pass
    return (True, None)


def on_reviewer_did_answer_card(*args: Any, **kwargs: Any) -> None:
    _invalidate_monthly_cache()


def on_state_did_change(new_state: str, old_state: str) -> None:
    if new_state == "deckBrowser":
        _state["zoomed_session_num"] = None
        _invalidate_monthly_cache()


def on_profile_did_open() -> None:
    _state.update(
        selected_date=None,
        month_year=None,
        month_num=None,
        monthly_collapsed=False,
        zoomed_session_num=None,
    )
    _invalidate_monthly_cache()


gui_hooks.deck_browser_will_render_content.append(on_deck_browser_will_render_content)
gui_hooks.webview_did_receive_js_message.append(on_webview_did_receive_js_message)
gui_hooks.reviewer_did_answer_card.append(on_reviewer_did_answer_card)
gui_hooks.state_did_change.append(on_state_did_change)
if hasattr(gui_hooks, "profile_did_open"):
    gui_hooks.profile_did_open.append(on_profile_did_open)
