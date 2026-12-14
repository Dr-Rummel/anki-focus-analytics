from datetime import date, datetime
from statistics import median as calc_median
from typing import Any, Dict, List, Optional, Tuple

DEFAULT_CONFIG: Dict[str, Any] = {
    "language": "auto",
    "max_seconds": 60,
    "daily_auto_scale": True,
    "outlier_cutoff_seconds": 120,
    "show_raw_line": False,
    "show_average_line": True,
    "show_median_line": True,
    "show_trend_line": True,
    "smooth_trend_line": True,
    "trend_window": 20,
    "show_target_line": True,
    "target_seconds": 10,
    "show_sessions": True,
    "session_gap_minutes": 15,
    "show_focus_zones": True,
    "focus_good_seconds": 12,
    "focus_bad_seconds": 20,
    "show_again_markers": True,
    "show_micropause_markers": True,
    "micropause_threshold_seconds": 30,
    "show_area_fill": True,
    "show_monthly_chart": True,
    "show_monthly_volume_bars": True,
    "show_monthly_weekends": True,
    "monthly_auto_scale": True,
    "show_best_time_of_day": True,
    "max_width_px": 740,
}

LINE_COLOR_DAILY = "#4a90e2"
LINE_COLOR_MONTHLY = "#4a90e2"
LINE_COLOR_TREND = "#ff5252"
LINE_COLOR_AVG = "#e67e22"
LINE_COLOR_MEDIAN = "#a569bd"
LINE_COLOR_TARGET = "#2ecc71"
LINE_COLOR_AGAIN = "#e74c3c"
LINE_COLOR_MICROPAUSE = "#f39c12"
FOCUS_COLOR_GOOD = "#2ecc71"
FOCUS_COLOR_MID = "#4a90e2"
FOCUS_COLOR_BAD = "#e74c3c"

PCT_THRESHOLDS: Dict[str, Tuple[float, float]] = {
    "focus": (65.0, 35.0),
    "retention": (85.0, 70.0),
    "active": (80.0, 60.0),
}

_LEVEL_COLOR = {"good": FOCUS_COLOR_GOOD, "mid": FOCUS_COLOR_MID, "bad": FOCUS_COLOR_BAD}
_LEVEL_CLASS = {"good": "dctg-focus-good", "mid": "dctg-focus-mid", "bad": "dctg-focus-bad"}

MONTH_NAMES_DE = [
    "",
    "Januar", "Februar", "März", "April", "Mai", "Juni",
    "Juli", "August", "September", "Oktober", "November", "Dezember",
]
MONTH_NAMES_EN = [
    "",
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
]
MONTH_NAMES = {"de": MONTH_NAMES_DE, "en": MONTH_NAMES_EN}

MONTH_SHORT_DE = [
    "",
    "Jan", "Feb", "Mär", "Apr", "Mai", "Jun",
    "Jul", "Aug", "Sep", "Okt", "Nov", "Dez",
]
MONTH_SHORT_EN = [
    "",
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec",
]
MONTH_SHORT = {"de": MONTH_SHORT_DE, "en": MONTH_SHORT_EN}

WEEKDAY_SHORT_DE = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]
WEEKDAY_SHORT_EN = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
WEEKDAY_SHORT = {"de": WEEKDAY_SHORT_DE, "en": WEEKDAY_SHORT_EN}

TIME_OF_DAY_BUCKETS_BY_LANG: Dict[str, List[Tuple[str, str, str]]] = {
    "de": [
        ("morning", "Morgens", "05–12 Uhr"),
        ("afternoon", "Mittags", "12–17 Uhr"),
        ("evening", "Abends", "17–22 Uhr"),
        ("night", "Nachts", "22–05 Uhr"),
    ],
    "en": [
        ("morning", "Morning", "05:00–12:00"),
        ("afternoon", "Afternoon", "12:00–17:00"),
        ("evening", "Evening", "17:00–22:00"),
        ("night", "Night", "22:00–05:00"),
    ],
}


def hour_to_tod_idx(hour: int) -> int:
    if 5 <= hour < 12:
        return 0
    if 12 <= hour < 17:
        return 1
    if 17 <= hour < 22:
        return 2
    return 3


def empty_tod_stats(lang: str = "de") -> List[Dict[str, Any]]:
    buckets = TIME_OF_DAY_BUCKETS_BY_LANG.get(lang, TIME_OF_DAY_BUCKETS_BY_LANG["de"])
    return [
        {
            "key": k,
            "label": lbl,
            "hours": hrs,
            "count": 0,
            "avg_sec": None,
            "focus_pct": None,
            "retention_pct": None,
            "again_cnt": 0,
            "is_best": False,
        }
        for k, lbl, hrs in buckets
    ]


def fmt_sec(val: float, lang: str = "de") -> str:
    s = f"{val:.1f}"
    return s if lang == "en" else s.replace(".", ",")


def fmt_num_compact(val: float, lang: str = "de") -> str:
    return str(int(val)) if float(val).is_integer() else fmt_sec(val, lang)


def fmt_pct(val: float, lang: str = "de") -> str:
    return f"{int(round(val))}%" if lang == "en" else f"{int(round(val))} %"


def fmt_duration(seconds: float, lang: str = "de") -> str:
    sec = max(0.0, float(seconds))
    min_lbl = "min" if lang == "en" else "Min."
    hr_lbl = "hr" if lang == "en" else "Std."
    if sec < 60.0:
        return f"{int(round(sec))} s"
    if sec < 600.0:
        mins = sec / 60.0
        if abs(mins - round(mins)) < 0.05:
            return f"{int(round(mins))} {min_lbl}"
        num_s = f"{mins:.1f}" if lang == "en" else f"{mins:.1f}".replace(".", ",")
        return f"{num_s} {min_lbl}"
    total_min = int(round(sec / 60.0))
    if total_min < 60:
        return f"{total_min} {min_lbl}"
    h, m = divmod(total_min, 60)
    return f"{h} {hr_lbl}" if m == 0 else f"{h} {hr_lbl} {m} {min_lbl}"


def pct_level(pct: Optional[float], kind: str) -> str:
    if pct is None:
        return "mid"
    high, low = PCT_THRESHOLDS[kind]
    if pct >= high:
        return "good"
    if pct < low:
        return "bad"
    return "mid"


def pct_color(pct: Optional[float], kind: str) -> str:
    return _LEVEL_COLOR[pct_level(pct, kind)]


def pct_css_class(pct: Optional[float], kind: str) -> str:
    return _LEVEL_CLASS[pct_level(pct, kind)]


def compute_active_pct(active_sec: float, wall_sec: float) -> Optional[float]:
    if wall_sec <= 0.0:
        return None
    return min(100.0, max(0.0, (active_sec / wall_sec) * 100.0))


def compute_retention_stats(rows: List[Tuple[int, ...]]) -> Tuple[Optional[float], int]:
    if not rows:
        return None, 0
    again_cnt = sum(1 for r in rows if (r[3] if len(r) > 3 else 3) == 1)
    return ((len(rows) - again_cnt) / float(len(rows))) * 100.0, again_cnt


def compute_micropauses(
    rows: List[Tuple[int, ...]],
    threshold_sec: float,
    gap_minutes: float,
) -> List[Dict[str, Any]]:
    """Erkennt Mikropausen innerhalb derselben Session: threshold_sec <= Pause < gap_minutes * 60."""
    if len(rows) < 2:
        return []
    thresh_ms = max(5.0, float(threshold_sec)) * 1000.0
    gap_ms = max(1.0, float(gap_minutes)) * 60.0 * 1000.0
    if thresh_ms >= gap_ms:
        return []

    pauses: List[Dict[str, Any]] = []
    for i in range(1, len(rows)):
        prev_end_ms = rows[i - 1][0]
        curr_start_ms = rows[i][0] - rows[i][2]
        pause_ms = curr_start_ms - prev_end_ms
        if thresh_ms <= pause_ms < gap_ms:
            pauses.append(
                {
                    "before_idx": i - 1,
                    "after_idx": i,
                    "pause_sec": pause_ms / 1000.0,
                    "start_str": datetime.fromtimestamp(prev_end_ms / 1000.0).strftime("%H:%M:%S"),
                    "end_str": datetime.fromtimestamp(curr_start_ms / 1000.0).strftime("%H:%M:%S"),
                }
            )
    return pauses


def format_day_label(target: date, today: date, lang: str = "de") -> str:
    delta = (today - target).days
    m_short = MONTH_SHORT.get(lang, MONTH_SHORT_DE)[target.month]
    wd = WEEKDAY_SHORT.get(lang, WEEKDAY_SHORT_DE)[target.weekday()]
    if lang == "en":
        short_d = f"{m_short} {target.day}"
        if delta == 0:
            return f"Today, {short_d}"
        if delta == 1:
            return f"Yesterday, {short_d}"
        return f"{wd}, {short_d}" if target.year == today.year else f"{wd}, {short_d}, {target.year}"
    short_d = f"{target.day}. {m_short}"
    if delta == 0:
        return f"Heute, {short_d}"
    if delta == 1:
        return f"Gestern, {short_d}"
    return f"{wd}, {short_d}" if target.year == today.year else f"{wd}, {short_d} {target.year}"


def compute_x_ticks_range(start_num: int, end_num: int, max_ticks: int = 9) -> List[int]:
    count = end_num - start_num + 1
    if count <= 0:
        return []
    if count == 1:
        return [start_num]
    if count <= max_ticks:
        return list(range(start_num, end_num + 1))

    raw_step = (count - 1) / float(max_ticks - 1)
    nice_steps = (2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000)
    step = next((s for s in nice_steps if s >= raw_step), nice_steps[-1])

    ticks = [start_num]
    current = ((start_num // step) + 1) * step
    while current < end_num:
        if (current - start_num) >= step * 0.45 and (end_num - current) >= step * 0.45:
            ticks.append(current)
        current += step
    ticks.append(end_num)
    return ticks


def compute_rolling_avg(values: List[float], window: int) -> List[float]:
    w = max(2, int(window))
    result: List[float] = []
    running = 0.0
    for i, v in enumerate(values):
        running += v
        if i >= w:
            running -= values[i - w]
            result.append(running / float(w))
        else:
            result.append(running / float(i + 1))
    return result


def compute_focus_pct(trend_vals: List[float], good_sec: float) -> Optional[float]:
    if not trend_vals:
        return None
    return (sum(1 for v in trend_vals if v < good_sec) / float(len(trend_vals))) * 100.0


def build_smooth_bspline_path(points: List[Tuple[float, float]]) -> str:
    """Erzeugt einen C2-stetigen, eingespannten kubischen B-Spline als SVG-Path (ohne Überschwinger)."""
    n = len(points)
    if n < 2:
        return ""
    if n == 2:
        return f"M {points[0][0]:.2f} {points[0][1]:.2f} L {points[1][0]:.2f} {points[1][1]:.2f}"

    ctrl = [points[0], points[0]] + points + [points[-1], points[-1]]
    cmds = [f"M {points[0][0]:.2f} {points[0][1]:.2f}"]
    for i in range(len(ctrl) - 3):
        _, p1, p2, p3 = ctrl[i], ctrl[i + 1], ctrl[i + 2], ctrl[i + 3]
        cmds.append(
            f"C {(2.0 * p1[0] + p2[0]) / 3.0:.2f} {(2.0 * p1[1] + p2[1]) / 3.0:.2f}, "
            f"{(p1[0] + 2.0 * p2[0]) / 3.0:.2f} {(p1[1] + 2.0 * p2[1]) / 3.0:.2f}, "
            f"{(p1[0] + 4.0 * p2[0] + p3[0]) / 6.0:.2f} {(p1[1] + 4.0 * p2[1] + p3[1]) / 6.0:.2f}"
        )
    return " ".join(cmds)


def compute_focus_zones(
    xs: List[float],
    trend_vals: List[float],
    good_sec: float,
    bad_sec: float,
    pad_l: float,
    plot_w: float,
) -> List[Tuple[float, float, str]]:
    """Berechnet zusammenhängende X-Intervalle (x_start, x_end, 'green' | 'red') anhand der Trendlinie."""
    n = len(xs)
    if n == 0 or len(trend_vals) != n:
        return []

    def classify(v: float) -> Optional[str]:
        return "green" if v < good_sec else ("red" if v > bad_sec else None)

    if n == 1:
        z = classify(trend_vals[0])
        return [(pad_l, pad_l + plot_w, z)] if z else []

    merged: List[Tuple[float, float, str]] = []
    for i in range(n - 1):
        x1, x2 = xs[i], xs[i + 1]
        v1, v2 = trend_vals[i], trend_vals[i + 1]
        splits = (
            [t for th in (good_sec, bad_sec) if 0.0 < (t := (th - v1) / (v2 - v1)) < 1.0]
            if v1 != v2
            else []
        )
        ts = [0.0] + sorted(splits) + [1.0]
        for j in range(len(ts) - 1):
            ta, tb = ts[j], ts[j + 1]
            if tb - ta <= 1e-9:
                continue
            zone = classify(v1 + 0.5 * (ta + tb) * (v2 - v1))
            if zone is None:
                continue
            xa, xb = x1 + ta * (x2 - x1), x1 + tb * (x2 - x1)
            if merged and merged[-1][2] == zone and abs(merged[-1][1] - xa) <= 0.25:
                merged[-1] = (merged[-1][0], xb, zone)
            else:
                merged.append((xa, xb, zone))
    return merged


def compute_wall_time_sec(rev_pairs: List[Tuple[int, int]], gap_minutes: float) -> float:
    """Gesamte Session-Dauer (Wanduhr-Zeit ohne Pausen >= gap_minutes zwischen Sessions)."""
    if not rev_pairs:
        return 0.0

    gap_ms = max(1.0, float(gap_minutes)) * 60.0 * 1000.0
    total_wall_sec = 0.0
    seg_start_ms = rev_pairs[0][0] - rev_pairs[0][1]
    seg_end_ms = rev_pairs[0][0]
    seg_active_ms = rev_pairs[0][1]

    for i in range(1, len(rev_pairs)):
        prev_end_ms = rev_pairs[i - 1][0]
        curr_end_ms, curr_dur_ms = rev_pairs[i]
        curr_start_ms = curr_end_ms - curr_dur_ms
        if curr_start_ms - prev_end_ms >= gap_ms:
            total_wall_sec += max(seg_active_ms, seg_end_ms - seg_start_ms) / 1000.0
            seg_start_ms, seg_end_ms, seg_active_ms = curr_start_ms, curr_end_ms, curr_dur_ms
        else:
            if curr_end_ms > seg_end_ms:
                seg_end_ms = curr_end_ms
            seg_active_ms += curr_dur_ms

    return total_wall_sec + max(seg_active_ms, seg_end_ms - seg_start_ms) / 1000.0


def compute_session_stats(
    rows: List[Tuple[int, ...]],
    trend_vals: List[float],
    gap_minutes: float,
    focus_good_sec: float,
    micropause_threshold_sec: float = 30.0,
) -> Tuple[List[int], List[Dict[str, Any]]]:
    """Erkennt Lern-Sessions anhand der Pause zwischen Karten und berechnet Session-Metriken."""
    if not rows:
        return [], []

    gap_ms = max(1.0, float(gap_minutes)) * 60.0 * 1000.0
    session_ids: List[int] = [1]
    spans: List[Tuple[int, int, Optional[int]]] = []
    seg_start, seg_pause_min, current_session = 0, None, 1

    for i in range(1, len(rows)):
        pause_ms = (rows[i][0] - rows[i][2]) - rows[i - 1][0]
        if pause_ms >= gap_ms:
            spans.append((seg_start, i - 1, seg_pause_min))
            seg_start = i
            seg_pause_min = max(1, int(round(pause_ms / 60000.0)))
            current_session += 1
        session_ids.append(current_session)
    spans.append((seg_start, len(rows) - 1, seg_pause_min))

    sessions: List[Dict[str, Any]] = []
    for s_num, (s_idx, e_idx, p_min) in enumerate(spans, start=1):
        seg_rows = rows[s_idx : e_idx + 1]
        seg_times = [r[2] / 1000.0 for r in seg_rows]
        first_start_ms = seg_rows[0][0] - seg_rows[0][2]
        last_end_ms = seg_rows[-1][0]

        cnt = len(seg_times)
        active_sec = sum(seg_times)
        wall_sec = max(active_sec, (last_end_ms - first_start_ms) / 1000.0)
        active_pct = compute_active_pct(active_sec, wall_sec)
        seg_mps = compute_micropauses(seg_rows, micropause_threshold_sec, gap_minutes)
        ret_pct, again_cnt = compute_retention_stats(seg_rows)

        new_cnt = sum(1 for r in seg_rows if (r[4] if len(r) > 4 else 1) == 0)
        new_ratio = new_cnt / float(cnt)
        new_pct = int(round(new_ratio * 100.0))

        sessions.append(
            {
                "num": s_num,
                "start_idx": s_idx,
                "end_idx": e_idx,
                "count": cnt,
                "new_cnt": new_cnt,
                "learned_cnt": cnt - new_cnt,
                "new_pct": new_pct,
                "learned_pct": 100 - new_pct,
                "dominant": "new" if new_ratio > 0.75 else "neutral",
                "start_str": datetime.fromtimestamp(first_start_ms / 1000.0).strftime("%H:%M"),
                "end_str": datetime.fromtimestamp(last_end_ms / 1000.0).strftime("%H:%M"),
                "wall_sec": wall_sec,
                "wall_per_card": wall_sec / float(cnt),
                "active_sec": active_sec,
                "active_pct": active_pct if active_pct is not None else 100.0,
                "mp_count": len(seg_mps),
                "mp_total_sec": sum(mp["pause_sec"] for mp in seg_mps),
                "avg_sec": active_sec / float(cnt),
                "med_sec": float(calc_median(seg_times)),
                "focus_pct": compute_focus_pct(trend_vals[s_idx : e_idx + 1], focus_good_sec) or 0.0,
                "retention_pct": ret_pct if ret_pct is not None else 100.0,
                "again_cnt": again_cnt,
                "pause_min": p_min,
            }
        )

    return session_ids, sessions


def compute_daily_y_max(
    times_sec: List[float],
    trend_vals: List[float],
    max_sec: int,
    auto_scale: bool,
    show_raw_line: bool,
    show_trend_line: bool,
    show_avg_line: bool,
    avg_sec: float,
    show_median_line: bool,
    med_sec: float,
    show_target_line: bool,
    target_sec: float,
) -> int:
    if not auto_scale:
        return max_sec
    cap = float(max_sec)
    candidates: List[float] = []
    if show_raw_line and times_sec:
        candidates.extend(min(t, cap) for t in times_sec)
    if show_trend_line and trend_vals:
        candidates.extend(min(t, cap) for t in trend_vals)
    if not candidates and times_sec:
        candidates.extend(min(t, cap) for t in times_sec)

    for show, val in ((show_avg_line, avg_sec), (show_median_line, med_sec), (show_target_line, target_sec)):
        if show and val > 0:
            candidates.append(min(val, cap))

    if not candidates:
        return max_sec
    peak = max(candidates)
    for ceil_val in (12, 16, 20, 24, 30, 36, 40, 48, 60, 80, 100, 120, 160, 200, 240, 300, 400, 600):
        if ceil_val >= max_sec:
            return max_sec
        if peak <= ceil_val * 0.86:
            return ceil_val
    return max_sec


def compute_monthly_y_max(
    daily_stats: List[Tuple[Any, ...]],
    max_sec: int,
    auto_scale: bool,
) -> int:
    if not auto_scale:
        return max_sec
    avgs = [item[2] for item in daily_stats if item[2] is not None]
    if not avgs:
        return max_sec
    peak = max(avgs)
    for ceil_val in (16, 20, 24, 30, 40, 48, 60):
        if ceil_val >= max_sec:
            return max_sec
        if peak <= ceil_val * 0.85:
            return ceil_val
    return max_sec
