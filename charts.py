from datetime import date, datetime
from functools import lru_cache
from html import escape as html_escape
from pathlib import Path
from statistics import median as calc_median
from typing import Any, Dict, List, Optional, Tuple

from .stats import (
    DEFAULT_CONFIG,
    FOCUS_COLOR_BAD,
    FOCUS_COLOR_GOOD,
    FOCUS_COLOR_MID,
    LINE_COLOR_AGAIN,
    LINE_COLOR_AVG,
    LINE_COLOR_DAILY,
    LINE_COLOR_MEDIAN,
    LINE_COLOR_MICROPAUSE,
    LINE_COLOR_MONTHLY,
    LINE_COLOR_TARGET,
    LINE_COLOR_TREND,
    MONTH_NAMES,
    MONTH_NAMES_DE,
    MONTH_SHORT,
    MONTH_SHORT_DE,
    WEEKDAY_SHORT,
    WEEKDAY_SHORT_DE,
    build_smooth_bspline_path,
    compute_active_pct,
    compute_daily_y_max,
    compute_focus_pct,
    compute_focus_zones,
    compute_micropauses,
    compute_monthly_y_max,
    compute_retention_stats,
    compute_rolling_avg,
    compute_session_stats,
    compute_wall_time_sec,
    compute_x_ticks_range,
    fmt_duration,
    fmt_num_compact,
    fmt_pct,
    fmt_sec,
    format_day_label,
    pct_color,
    pct_css_class,
)

_ASSET_DIR = Path(__file__).resolve().parent

_STRINGS: Dict[str, Dict[str, str]] = {
    "de": {
        "widget_title": "Zeit pro Karte",
        "month_title": "Monatsübersicht",
        "avg_short": "Ø",
        "med_short": "Med",
        "target_short": "Ziel",
        "empty_day": "An diesem Tag wurden keine Karten wiederholt.",
        "empty_month": "In diesem Monat wurden keine Karten wiederholt.",
        "zero_cards": "0 Karten",
        "card_sg": "Karte",
        "card_pl": "Karten",
        "cards_short": "K.",
        "total_short": "Ges.",
        "focus_lbl": "Fokus",
        "retention_lbl": "Erfolg",
        "session_sg": "Session",
        "session_pl": "Sessions",
        "today_btn": "Heute",
        "current_btn": "Aktuell",
        "full_day_btn": "&larr; Ganzer Tag",
        "full_day_tip": "Zurück zur Tagesansicht (Esc)",
        "prev_day_tip": "Vorheriger Tag",
        "next_day_tip": "Nächster Tag",
        "prev_month_tip": "Vorheriger Monat",
        "next_month_tip": "Nächster Monat",
        "expand_lbl": "Aufklappen &#9662;",
        "collapse_lbl": "Einklappen &#9652;",
        "view_aria": "Ansicht wählen",
        "tab_day": "Tag",
        "tab_month": "Monat",
        "tab_both": "Beide",
        "leg_cards_day": "Karten/Tag",
        "leg_weekend": "Wochenende",
        "leg_focus_good": "&ge;65 % Fokus",
        "tod_title": "Beste Lernzeit",
        "tod_best": "Am besten:",
        "tod_hint": "ab 10 Karten pro Zeitraum für Bestwert",
        "gear_tip": "Parameter &amp; weitere Einstellungen",
        "pop_params_title": "Parameter &amp; Schwellen",
        "lang_lbl": "Sprache",
        "lang_tip": "Sprache des Widgets (Auto = Anki-Sprache übernehmen)",
        "lang_auto": "Auto",
        "p_trend_win": "Trend-Fenster",
        "p_trend_win_tip": "Anzahl Karten für gleitenden Durchschnitt (2–200)",
        "p_target": "Zielzeit",
        "p_target_tip": "Zielzeit pro Karte in Sekunden (1–300)",
        "p_sess_gap": "Session-Pause",
        "p_sess_gap_tip": "Ab dieser Pausenlänge beginnt eine neue Session (1–240 Min.)",
        "p_ymax": "Y-Achse max.",
        "p_ymax_tip": "Maximaler Y-Achsen-Wert der Grafiken (10–600 s)",
        "p_outlier": "Ausreißer ab",
        "p_outlier_tip": "Karten über diesem Wert ignorieren (0 = aus)",
        "p_fgood": "Fokus gut &lt;",
        "p_fgood_tip": "Trend unter diesem Wert gilt als konzentriert (grün)",
        "p_fbad": "Unkonz. &gt;",
        "p_fbad_tip": "Trend über diesem Wert gilt als unkonzentriert (rot)",
        "p_mp": "Mikropause ab",
        "p_mp_tip": "Mindestpause innerhalb einer Session für Mikropausen-Markierung (5–300 s)",
        "p_max_width": "Widget-Breite",
        "p_max_width_tip": "Maximale Breite des Widgets in Pixeln (480–2400)",
        "c_smooth": "Trendlinie glätten (Kurve)",
        "c_smooth_tip": "Trendlinie als weiche kubische B-Spline-Kurve zeichnen",
        "c_area": "Flächenfüllung unter Rohwerten",
        "c_area_tip": "Leichten Farbverlauf unter der blauen Rohwerte-Linie anzeigen",
        "c_dauto": "Tagesgrafik Auto-Y-Skala",
        "c_dauto_tip": "Y-Achse der Tagesgrafik automatisch an die höchsten Werte anpassen",
        "c_mchart": "Monatsgrafik aktivieren",
        "c_mchart_tip": "Monatsübersicht in der Ansichtsauswahl bereitstellen",
        "c_mauto": "Monat Auto-Y-Skala",
        "c_mauto_tip": "Y-Achse der Monatsgrafik automatisch skalieren",
        "c_mvol": "Monat: Karten-Balken",
        "c_mvol_tip": "Anzahl gelernter Karten pro Tag als Balken im Hintergrund anzeigen",
        "c_mwknd": "Monat: Wochenenden markieren",
        "c_mwknd_tip": "Samstag und Sonntag in der Monatsgrafik dezent hinterlegen",
        "c_mtod": "Monat: Beste Lernzeit",
        "c_mtod_tip": "Kompakte Auswertung nach Tageszeit (Morgens/Mittags/Abends/Nachts) anzeigen",
        "reset_btn": "Auf Standard zurücksetzen",
        "reset_tip": "Alle Einstellungen auf Standardwerte zurücksetzen",
        "pill_trend_tip": "Trendlinie ein-/ausblenden",
        "pill_avg_tip": "Durchschnittslinie ein-/ausblenden",
        "pill_focus_tip": "Fokus-Zonen ein-/ausblenden (Grün &lt; {good}s, Rot &gt; {bad}s)",
        "pill_pauses": "Pausen",
        "pill_pauses_tip": "Mikropausen (&ge; {mp}s innerhalb einer Session) ein-/ausblenden",
        "sec_raw": "Rohwerte",
        "sec_raw_tip": "Rohwerte ein-/ausblenden",
        "sec_med": "Median",
        "sec_med_tip": "Median-Linie ein-/ausblenden",
        "sec_target_tip": "Ziellinie ein-/ausblenden",
        "sec_sessions": "Sessions",
        "sec_sessions_tip": "Lern-Sessions ein-/ausblenden (blauer Rahmen = >75 % Neue Karten; Klick auf Balken zoomt)",
        "sec_again": "Nochmal",
        "sec_again_tip": "Nochmal-Markierungen am unteren Achsenrand ein-/ausblenden",
        "layers_btn": "Ebenen",
        "layers_btn_tip": "Weitere Diagramm-Ebenen ein-/ausblenden",
        "layers_title": "Weitere Ebenen",
        "min_unit": "Min.",
    },
    "en": {
        "widget_title": "Time per Card",
        "month_title": "Monthly Overview",
        "avg_short": "Avg",
        "med_short": "Med",
        "target_short": "Target",
        "empty_day": "No cards were reviewed on this day.",
        "empty_month": "No cards were reviewed this month.",
        "zero_cards": "0 cards",
        "card_sg": "card",
        "card_pl": "cards",
        "cards_short": "c.",
        "total_short": "Total",
        "focus_lbl": "Focus",
        "retention_lbl": "Retention",
        "session_sg": "Session",
        "session_pl": "Sessions",
        "today_btn": "Today",
        "current_btn": "Current",
        "full_day_btn": "&larr; Full Day",
        "full_day_tip": "Back to full day view (Esc)",
        "prev_day_tip": "Previous day",
        "next_day_tip": "Next day",
        "prev_month_tip": "Previous month",
        "next_month_tip": "Next month",
        "expand_lbl": "Expand &#9662;",
        "collapse_lbl": "Collapse &#9652;",
        "view_aria": "Choose view",
        "tab_day": "Day",
        "tab_month": "Month",
        "tab_both": "Both",
        "leg_cards_day": "Cards/day",
        "leg_weekend": "Weekend",
        "leg_focus_good": "&ge;65% Focus",
        "tod_title": "Best Study Time",
        "tod_best": "Best:",
        "tod_hint": "min. 10 cards per window for best rating",
        "gear_tip": "Parameters &amp; settings",
        "pop_params_title": "Parameters &amp; Thresholds",
        "lang_lbl": "Language",
        "lang_tip": "Widget language (Auto = follow Anki UI language)",
        "lang_auto": "Auto",
        "p_trend_win": "Trend window",
        "p_trend_win_tip": "Number of cards for rolling average (2–200)",
        "p_target": "Target time",
        "p_target_tip": "Target time per card in seconds (1–300)",
        "p_sess_gap": "Session gap",
        "p_sess_gap_tip": "Pause length in minutes that starts a new session (1–240 min)",
        "p_ymax": "Y-axis max",
        "p_ymax_tip": "Maximum Y-axis value of charts (10–600 s)",
        "p_outlier": "Outliers above",
        "p_outlier_tip": "Ignore cards above this duration (0 = off)",
        "p_fgood": "Focus good &lt;",
        "p_fgood_tip": "Trend below this value counts as focused (green)",
        "p_fbad": "Unfocused &gt;",
        "p_fbad_tip": "Trend above this value counts as unfocused (red)",
        "p_mp": "Micropause &ge;",
        "p_mp_tip": "Minimum pause inside a session to mark a micropause (5–300 s)",
        "p_max_width": "Widget width",
        "p_max_width_tip": "Maximum widget width in pixels (480–2400)",
        "c_smooth": "Smooth trend line (curve)",
        "c_smooth_tip": "Draw trend line as a smooth cubic B-spline curve",
        "c_area": "Area fill under raw values",
        "c_area_tip": "Show subtle gradient fill under the blue raw-time line",
        "c_dauto": "Daily chart auto Y-scale",
        "c_dauto_tip": "Automatically fit daily chart Y-axis to visible peaks",
        "c_mchart": "Enable monthly chart",
        "c_mchart_tip": "Show Monthly Overview in view selector",
        "c_mauto": "Monthly auto Y-scale",
        "c_mauto_tip": "Automatically scale monthly chart Y-axis",
        "c_mvol": "Month: card volume bars",
        "c_mvol_tip": "Show daily reviewed card count as background bars",
        "c_mwknd": "Month: highlight weekends",
        "c_mwknd_tip": "Subtly shade Saturdays and Sundays in monthly chart",
        "c_mtod": "Month: Best Study Time",
        "c_mtod_tip": "Show breakdown by time of day (Morning/Afternoon/Evening/Night)",
        "reset_btn": "Reset to defaults",
        "reset_tip": "Reset all settings to default values",
        "pill_trend_tip": "Toggle trend line",
        "pill_avg_tip": "Toggle average line",
        "pill_focus_tip": "Toggle focus zones (Green &lt; {good}s, Red &gt; {bad}s)",
        "pill_pauses": "Pauses",
        "pill_pauses_tip": "Toggle micropauses (&ge; {mp}s within a session)",
        "sec_raw": "Raw values",
        "sec_raw_tip": "Toggle raw per-card line",
        "sec_med": "Median",
        "sec_med_tip": "Toggle median line",
        "sec_target_tip": "Toggle target line",
        "sec_sessions": "Sessions",
        "sec_sessions_tip": "Toggle study sessions (blue border = >75% new cards; click bar to zoom)",
        "sec_again": "Again",
        "sec_again_tip": "Toggle 'Again' markers along the bottom axis",
        "layers_btn": "Layers",
        "layers_btn_tip": "Toggle additional chart layers",
        "layers_title": "Additional Layers",
        "min_unit": "min",
    },
}


@lru_cache(maxsize=4)
def _load_asset(filename: str) -> str:
    return (_ASSET_DIR / filename).read_text(encoding="utf-8")


def _data_attrs(attrs: Dict[str, Any]) -> str:
    return " ".join(
        f'data-{k}="{html_escape(str(v), quote=True)}"'
        for k, v in attrs.items()
        if v is not None
    )


def _build_y_grid_and_axes_svg(
    pad_l: int,
    pad_t: int,
    plot_w: int,
    plot_h: int,
    y_max: int,
    steps: int = 4,
) -> List[str]:
    parts: List[str] = []
    for i in range(steps + 1):
        val = (y_max / steps) * i
        gy = pad_t + plot_h - (val / float(y_max)) * plot_h
        lbl = f"{int(round(val))}s" if abs(val - round(val)) < 0.05 else f"{val:.1f}s"
        parts.append(
            f'<line x1="{pad_l}" y1="{gy:.1f}" x2="{pad_l + plot_w}" y2="{gy:.1f}" class="dctg-grid" />'
            f'<text x="{pad_l - 7}" y="{gy + 3.5:.1f}" text-anchor="end" class="dctg-axis-text">{lbl}</text>'
        )
    parts.append(
        f'<line x1="{pad_l}" y1="{pad_t}" x2="{pad_l}" y2="{pad_t + plot_h}" class="dctg-axis" />'
        f'<line x1="{pad_l}" y1="{pad_t + plot_h}" x2="{pad_l + plot_w}" y2="{pad_t + plot_h}" class="dctg-axis" />'
    )
    return parts


def _build_reference_lines_svg(
    pad_l: int,
    pad_t: int,
    plot_w: int,
    plot_h: int,
    y_max: int,
    show_avg: bool,
    avg_val: Optional[float],
    show_med: bool,
    med_val: Optional[float],
    show_target: bool,
    target_val: float,
    lang: str = "de",
) -> str:
    tr = _STRINGS.get(lang, _STRINGS["de"])
    specs: List[Tuple[str, float, str, str, str]] = []
    if show_avg and avg_val is not None:
        specs.append(("avg", avg_val, f"{tr['avg_short']} {fmt_sec(avg_val, lang)}s", "dctg-avg-line", "dctg-avg-label"))
    if show_med and med_val is not None:
        specs.append(("med", med_val, f"{tr['med_short']} {fmt_sec(med_val, lang)}s", "dctg-med-line", "dctg-med-label"))
    if show_target and target_val > 0:
        specs.append(("target", target_val, f"{tr['target_short']} {fmt_num_compact(target_val, lang)}s", "dctg-target-line", "dctg-target-label"))
    if not specs:
        return ""

    cap = float(y_max)
    items: List[Dict[str, Any]] = []
    for _, val, label, line_cls, lbl_cls in specs:
        ly = pad_t + plot_h - (min(val, cap) / cap) * plot_h
        items.append({
            "ly": ly,
            "label": label,
            "line_cls": line_cls,
            "lbl_cls": lbl_cls,
            "lbl_y": max(pad_t + 10.0, ly - 4.0),
            "side": "right",
        })

    items.sort(key=lambda it: it["ly"])
    right_y: List[float] = []
    left_y: List[float] = []
    for it in items:
        if any(abs(it["lbl_y"] - ry) < 12.0 for ry in right_y):
            it["side"] = "left"
            for ly_prev in left_y:
                if abs(it["lbl_y"] - ly_prev) < 12.0:
                    it["lbl_y"] = ly_prev + 12.0
            left_y.append(it["lbl_y"])
        else:
            right_y.append(it["lbl_y"])

    parts: List[str] = []
    for it in items:
        parts.append(
            f'<line x1="{pad_l}" y1="{it["ly"]:.1f}" x2="{pad_l + plot_w}" y2="{it["ly"]:.1f}" class="{it["line_cls"]}" />'
        )
        if it["side"] == "left":
            parts.append(
                f'<text x="{pad_l + 4}" y="{it["lbl_y"]:.1f}" text-anchor="start" '
                f'class="dctg-ref-label {it["lbl_cls"]}">{it["label"]}</text>'
            )
        else:
            parts.append(
                f'<text x="{pad_l + plot_w - 4}" y="{it["lbl_y"]:.1f}" text-anchor="end" '
                f'class="dctg-ref-label {it["lbl_cls"]}">{it["label"]}</text>'
            )
    return "\n".join(parts)


def _session_data_attrs(sess: Dict[str, Any], can_zoom: bool, is_zoomed: bool, lang: str = "de") -> str:
    return _data_attrs({
        "snum": sess["num"],
        "range": f'{sess["start_str"]}–{sess["end_str"]}',
        "count": sess["count"],
        "new": sess["new_cnt"],
        "learned": sess["learned_cnt"],
        "newpct": sess["new_pct"],
        "learnedpct": sess["learned_pct"],
        "dominant": sess["dominant"],
        "wall": fmt_duration(sess["wall_sec"], lang),
        "wallpc": fmt_sec(sess["wall_per_card"], lang),
        "active": fmt_duration(sess["active_sec"], lang),
        "actpct": int(round(sess["active_pct"])),
        "actcolor": pct_color(sess["active_pct"], "active"),
        "mpcnt": sess["mp_count"],
        "mpdur": fmt_duration(sess["mp_total_sec"], lang) if sess["mp_count"] > 0 else "0 s",
        "avg": fmt_sec(sess["avg_sec"], lang),
        "med": fmt_sec(sess["med_sec"], lang),
        "focus": int(round(sess["focus_pct"])),
        "fcolor": pct_color(sess["focus_pct"], "focus"),
        "ret": int(round(sess["retention_pct"])),
        "again": sess["again_cnt"],
        "rcolor": pct_color(sess["retention_pct"], "retention"),
        "pause": sess["pause_min"] if sess["pause_min"] is not None else "",
        "zoomable": "1" if can_zoom else "0",
        "iszoomed": "1" if is_zoomed else "0",
    })


def _build_kpi_strip_html(
    title: str,
    sub: str,
    cards_str: str,
    wall_sec: float,
    total_cards: int,
    active_sec: float,
    active_pct: Optional[float],
    avg_sec: float,
    med_sec: float,
    good_str: str,
    focus_pct: Optional[float],
    ret_pct: Optional[float],
    again_cnt: int,
    mp_cnt: int,
    mp_dur: str,
    outliers: int,
    cutoff_sec: int,
    lang: str,
) -> str:
    tr = _STRINGS.get(lang, _STRINGS["de"])
    wall_str = fmt_duration(wall_sec, lang)
    focus_kpi = (
        f' &middot; <span class="dctg-focus-badge {pct_css_class(focus_pct, "focus")}">{tr["focus_lbl"]} {fmt_pct(focus_pct, lang)}</span>'
        if focus_pct is not None else ""
    )
    attrs = _data_attrs({
        "tip-kind": "kpi",
        "title": title,
        "sub": sub,
        "cards": cards_str,
        "wall": wall_str,
        "wallpc": fmt_sec(wall_sec / float(total_cards), lang),
        "active": fmt_duration(active_sec, lang),
        "actpct": int(round(active_pct)) if active_pct is not None else "",
        "actcolor": pct_color(active_pct, "active"),
        "avg": fmt_sec(avg_sec, lang),
        "med": fmt_sec(med_sec, lang),
        "good": good_str,
        "focus": int(round(focus_pct)) if focus_pct is not None else "",
        "fcolor": pct_color(focus_pct, "focus"),
        "ret": int(round(ret_pct)) if ret_pct is not None else "",
        "again": again_cnt,
        "rcolor": pct_color(ret_pct, "retention"),
        "mpcnt": mp_cnt,
        "mpdur": mp_dur,
        "outliers": outliers if (outliers > 0 and cutoff_sec > 0) else 0,
        "cutoff": cutoff_sec,
    })
    return (
        f'<span class="dctg-kpi-strip dctg-rich-tip" {attrs}>'
        f'{cards_str} &middot; {tr["total_short"]} {wall_str} &middot; {tr["avg_short"]} {fmt_sec(avg_sec, lang)} s{focus_kpi}'
        f'</span>'
    )


def _build_daily_svg(
    rows: List[Tuple[int, ...]],
    trend_vals: List[float],
    session_ids: List[int],
    sessions: List[Dict[str, Any]],
    micropauses: List[Dict[str, Any]],
    y_max: int,
    show_raw_line: bool,
    show_avg_line: bool,
    avg_sec: float,
    show_median_line: bool,
    med_sec: float,
    show_trend_line: bool,
    smooth_trend_line: bool,
    show_target_line: bool,
    target_sec: float,
    show_sessions: bool,
    show_focus_zones: bool,
    focus_good_sec: float,
    focus_bad_sec: float,
    show_again_markers: bool,
    show_micropause_markers: bool,
    show_area_fill: bool,
    x_start_num: int = 1,
    total_sessions_day: int = 1,
    is_zoomed: bool = False,
    lang: str = "de",
) -> str:
    tr = _STRINGS.get(lang, _STRINGS["de"])
    width, height = 680, 224
    pad_l, pad_r, pad_b = 40, 14, 28
    pad_t = 34 if (show_sessions and sessions) else 16
    plot_w = width - pad_l - pad_r
    plot_h = height - pad_t - pad_b
    n = len(rows)

    def y_pos(sec: float) -> float:
        return pad_t + plot_h - (min(max(sec, 0.0), float(y_max)) / float(y_max)) * plot_h

    def x_pos(idx: int) -> float:
        return pad_l + plot_w / 2.0 if n == 1 else pad_l + (idx / float(n - 1)) * plot_w

    svg: List[str] = [
        f'<svg class="dctg-svg" viewBox="0 0 {width} {height}" preserveAspectRatio="xMidYMid meet">',
        f'  <defs>'
        f'    <linearGradient id="dctgAreaGrad" x1="0" y1="0" x2="0" y2="1">'
        f'      <stop offset="0%" stop-color="{LINE_COLOR_DAILY}" stop-opacity="0.22" />'
        f'      <stop offset="100%" stop-color="{LINE_COLOR_DAILY}" stop-opacity="0.01" />'
        f'    </linearGradient>'
        f'    <clipPath id="dctgPlotClip">'
        f'      <rect x="{pad_l}" y="{pad_t}" width="{plot_w}" height="{plot_h}" />'
        f'    </clipPath>'
        f'  </defs>',
    ]

    xs = [x_pos(i) for i in range(n)] if n > 0 else []

    if n > 0 and show_focus_zones and trend_vals:
        for xa, xb, ztype in compute_focus_zones(xs, trend_vals, focus_good_sec, focus_bad_sec, float(pad_l), float(plot_w)):
            zw = max(0.0, xb - xa)
            if zw >= 0.4:
                svg.append(
                    f'<rect x="{xa:.2f}" y="{pad_t}" width="{zw:.2f}" height="{plot_h}" '
                    f'class="{"dctg-zone-green" if ztype == "green" else "dctg-zone-red"}" />'
                )

    svg.extend(_build_y_grid_and_axes_svg(pad_l, pad_t, plot_w, plot_h, y_max))

    if n == 0:
        svg.append(
            f'<text x="{pad_l + plot_w / 2:.1f}" y="{pad_t + plot_h / 2 + 4:.1f}" '
            f'text-anchor="middle" class="dctg-empty">{tr["empty_day"]}</text></svg>'
        )
        return "\n".join(svg)

    # X-Ticks
    x_end_num = x_start_num + n - 1
    for card_num in compute_x_ticks_range(x_start_num, x_end_num, max_ticks=9):
        tx = x_pos(card_num - x_start_num)
        svg.append(
            f'<line x1="{tx:.1f}" y1="{pad_t + plot_h}" x2="{tx:.1f}" y2="{pad_t + plot_h + 4}" class="dctg-axis" />'
            f'<text x="{tx:.1f}" y="{pad_t + plot_h + 17}" text-anchor="middle" class="dctg-axis-text">#{card_num}</text>'
        )

    # Sessions
    if show_sessions and sessions:
        can_zoom = total_sessions_day > 1 or is_zoomed
        bar_y, bar_h = 6.0, 16.0
        for s_idx_in_list, sess in enumerate(sessions):
            s_i, e_i = sess["start_idx"], sess["end_idx"]
            data_attrs = _session_data_attrs(sess, can_zoom, is_zoomed, lang)

            if s_idx_in_list > 0:
                sep_x = (xs[s_i - 1] + xs[s_i]) / 2.0
                svg.append(
                    f'<line x1="{sep_x:.1f}" y1="{pad_t}" x2="{sep_x:.1f}" y2="{pad_t + plot_h}" class="dctg-session-line" />'
                    f'<rect x="{sep_x - 5:.1f}" y="{pad_t}" width="10" height="{plot_h}" fill="transparent" '
                    f'class="dctg-session-hit dctg-session-line-hit" {data_attrs} />'
                )

            left_x = float(pad_l) if s_i == 0 else (xs[s_i - 1] + xs[s_i]) / 2.0
            right_x = float(pad_l + plot_w) if e_i == n - 1 else (xs[e_i] + xs[e_i + 1]) / 2.0
            bx = left_x + (1.5 if s_i > 0 else 0.0)
            bw = max(4.0, (right_x - (1.5 if e_i < n - 1 else 0.0)) - bx)

            bar_cls = "dctg-session-bar"
            if sess["dominant"] == "new":
                bar_cls += " dctg-session-bar-new"
            if is_zoomed:
                bar_cls += " dctg-session-bar-zoomed"
            range_cls = "dctg-session-hit dctg-session-range" + (" dctg-session-zoomable" if can_zoom else "")

            dur_txt = fmt_duration(sess["wall_sec"], lang)
            if bw >= 122:
                bar_txt = f'S{sess["num"]} · {sess["start_str"]}–{sess["end_str"]} ({dur_txt})'
            elif bw >= 76:
                bar_txt = f'S{sess["num"]} · {sess["start_str"]} ({dur_txt})'
            elif bw >= 44:
                bar_txt = f'S{sess["num"]} · {dur_txt}'
            elif bw >= 20:
                bar_txt = f'S{sess["num"]}'
            else:
                bar_txt = ""

            svg.append(
                f'<g class="{range_cls}" {data_attrs}>'
                f'<rect x="{bx:.1f}" y="{bar_y:.1f}" width="{bw:.1f}" height="{bar_h:.1f}" rx="4" class="{bar_cls}" />'
                + (
                    f'<text x="{bx + bw / 2.0:.1f}" y="{bar_y + 11.2:.1f}" text-anchor="middle" '
                    f'class="dctg-session-label">{bar_txt}</text>'
                    if bar_txt else ""
                )
                + "</g>"
            )

    # Micropauses
    if show_micropause_markers and micropauses and n >= 2:
        for mp in micropauses:
            mx = (xs[mp["before_idx"]] + xs[mp["after_idx"]]) / 2.0
            svg.append(
                f'<line x1="{mx:.1f}" y1="{pad_t}" x2="{mx:.1f}" y2="{pad_t + plot_h}" class="dctg-mp-line" />'
                f'<polygon points="{mx - 3.0:.1f},{pad_t:.1f} {mx + 3.0:.1f},{pad_t:.1f} {mx:.1f},{pad_t + 5.0:.1f}" class="dctg-mp-marker" />'
            )

    # Raw & Trend curves
    raw_pts = [(xs[i], y_pos(rows[i][2] / 1000.0)) for i in range(n)]
    trend_pts = [(xs[i], y_pos(trend_vals[i])) for i in range(n)] if trend_vals else []

    if show_raw_line and n >= 2:
        pts_str = " ".join(f"{x:.1f},{y:.1f}" for x, y in raw_pts)
        if show_area_fill:
            area_pts = f"{raw_pts[0][0]:.1f},{pad_t + plot_h:.1f} {pts_str} {raw_pts[-1][0]:.1f},{pad_t + plot_h:.1f}"
            svg.append(f'<polygon points="{area_pts}" fill="url(#dctgAreaGrad)" />')
        raw_cls = "dctg-line-daily-soft" if show_trend_line else "dctg-line-daily"
        svg.append(f'<polyline fill="none" class="{raw_cls}" points="{pts_str}" />')

    if show_trend_line and n >= 2 and trend_pts:
        if smooth_trend_line:
            d_path = build_smooth_bspline_path(trend_pts)
            svg.append(
                f'<path d="{d_path}" fill="none" class="dctg-line-trend-halo" clip-path="url(#dctgPlotClip)" />'
                f'<path d="{d_path}" fill="none" class="dctg-line-trend" clip-path="url(#dctgPlotClip)" />'
            )
        else:
            t_str = " ".join(f"{x:.1f},{y:.1f}" for x, y in trend_pts)
            svg.append(
                f'<polyline fill="none" class="dctg-line-trend-halo" points="{t_str}" />'
                f'<polyline fill="none" class="dctg-line-trend" points="{t_str}" />'
            )

    ref_svg = _build_reference_lines_svg(
        pad_l, pad_t, plot_w, plot_h, y_max,
        show_avg_line, avg_sec, show_median_line, med_sec, show_target_line, target_sec, lang=lang,
    )
    if ref_svg:
        svg.append(ref_svg)

    # Again markers
    if show_again_markers and n > 0:
        tick_h, tick_y = 6.0, pad_t + plot_h - 6.0
        for i, r in enumerate(rows):
            if (r[3] if len(r) > 3 else 3) == 1:
                svg.append(
                    f'<rect x="{xs[i] - 1.1:.1f}" y="{tick_y:.1f}" width="2.2" height="{tick_h:.1f}" '
                    f'rx="1.0" class="dctg-again-tick" />'
                )

    if n == 1:
        px, py = raw_pts[0]
        svg.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4" fill="{LINE_COLOR_DAILY}" />')

    svg.append(
        f'<line id="dctg-daily-crosshair" x1="0" y1="{pad_t}" x2="0" y2="{pad_t + plot_h}" class="dctg-crosshair" style="display:none;" />'
        f'<circle id="dctg-daily-active" cx="0" cy="0" r="4" class="dctg-active-dot" fill="{LINE_COLOR_DAILY}" style="display:none;" />'
    )

    # Card hit areas
    dot_color = LINE_COLOR_TREND if (show_trend_line and not show_raw_line) else LINE_COLOR_DAILY
    for i, r in enumerate(rows):
        rev_id, dur_ms = r[0], r[2]
        ease = r[3] if len(r) > 3 else 3
        rev_type = r[4] if len(r) > 4 else 1
        sec = dur_ms / 1000.0
        px, py = (trend_pts[i] if (show_trend_line and not show_raw_line and trend_pts) else raw_pts[i])

        left_edge = float(pad_l) if i == 0 else (xs[i - 1] + xs[i]) / 2.0
        right_edge = float(pad_l + plot_w) if i == n - 1 else (xs[i] + xs[i + 1]) / 2.0
        t_val = trend_vals[i] if trend_vals else None
        hit_attrs = _data_attrs({
            "idx": x_start_num + i,
            "time": datetime.fromtimestamp(rev_id / 1000.0).strftime("%H:%M:%S"),
            "sec": fmt_sec(sec, lang),
            "capped": "1" if sec > y_max else "0",
            "trend": fmt_sec(t_val, lang) if t_val is not None else "",
            "focus": "good" if (t_val is not None and t_val < focus_good_sec) else ("bad" if (t_val is not None and t_val > focus_bad_sec) else ""),
            "session": session_ids[i] if i < len(session_ids) else 1,
            "kind": "new" if rev_type == 0 else "learned",
            "ease": ease,
            "x": f"{px:.1f}",
            "y": f"{py:.1f}",
            "dotcolor": dot_color,
        })
        svg.append(
            f'<rect class="dctg-daily-hit" x="{left_edge:.1f}" y="{pad_t}" '
            f'width="{max(2.0, right_edge - left_edge):.1f}" height="{plot_h}" fill="transparent" {hit_attrs} />'
        )

    # Micropause hit areas (above card hits)
    if show_micropause_markers and micropauses and n >= 2:
        for mp in micropauses:
            mx = (xs[mp["before_idx"]] + xs[mp["after_idx"]]) / 2.0
            mp_attrs = _data_attrs({
                "mpdur": fmt_duration(mp["pause_sec"], lang),
                "mpstart": mp["start_str"],
                "mpend": mp["end_str"],
                "carda": x_start_num + mp["before_idx"],
                "cardb": x_start_num + mp["after_idx"],
            })
            svg.append(
                f'<rect class="dctg-mp-hit" x="{mx - 5.0:.1f}" y="{pad_t - 2:.1f}" '
                f'width="10.0" height="14.0" fill="transparent" {mp_attrs} />'
            )

    svg.append("</svg>")
    return "\n".join(svg)


def _build_monthly_svg(
    year: int,
    month: int,
    daily_stats: List[Tuple[Any, ...]],
    selected_date: date,
    y_max: int,
    show_avg_line: bool,
    month_avg_sec: Optional[float],
    show_median_line: bool,
    month_med_sec: Optional[float],
    show_target_line: bool,
    target_sec: float,
    show_volume_bars: bool = True,
    show_weekends: bool = True,
    lang: str = "de",
) -> str:
    tr = _STRINGS.get(lang, _STRINGS["de"])
    wd_arr = WEEKDAY_SHORT.get(lang, WEEKDAY_SHORT_DE)
    m_short_arr = MONTH_SHORT.get(lang, MONTH_SHORT_DE)

    width, height = 680, 188
    pad_l, pad_r, pad_t, pad_b = 40, 14, 16, 28
    plot_w, plot_h = width - pad_l - pad_r, height - pad_t - pad_b
    days_in_month = len(daily_stats)

    def x_pos(day_num: int) -> float:
        return pad_l + plot_w / 2.0 if days_in_month <= 1 else pad_l + ((day_num - 1) / float(days_in_month - 1)) * plot_w

    def y_pos(sec: float) -> float:
        return pad_t + plot_h - (min(max(sec, 0.0), float(y_max)) / float(y_max)) * plot_h

    svg: List[str] = [
        f'<svg class="dctg-svg" viewBox="0 0 {width} {height}" preserveAspectRatio="xMidYMid meet">'
    ]

    if show_weekends and days_in_month > 0:
        half_step = (plot_w / float(days_in_month - 1)) / 2.0 if days_in_month > 1 else plot_w / 2.0
        for item in daily_stats:
            day_num = item[0]
            if date(year, month, day_num).weekday() >= 5:
                cx = x_pos(day_num)
                wx1 = max(float(pad_l), cx - half_step)
                wx2 = min(float(pad_l + plot_w), cx + half_step)
                if wx2 > wx1:
                    svg.append(
                        f'<rect x="{wx1:.1f}" y="{pad_t}" width="{wx2 - wx1:.1f}" height="{plot_h}" class="dctg-month-weekend" />'
                    )

    svg.extend(_build_y_grid_and_axes_svg(pad_l, pad_t, plot_w, plot_h, y_max))

    has_any_data = any(item[1] > 0 for item in daily_stats)

    # X-Ticks
    for d_tick in [1, 5, 10, 15, 20, 25, days_in_month]:
        if d_tick <= days_in_month and not (d_tick == 25 and days_in_month - 25 < 3):
            tx = x_pos(d_tick)
            tick_lbl = f"{d_tick}" if lang == "en" else f"{d_tick}."
            svg.append(
                f'<line x1="{tx:.1f}" y1="{pad_t + plot_h}" x2="{tx:.1f}" y2="{pad_t + plot_h + 4}" class="dctg-axis" />'
                f'<text x="{tx:.1f}" y="{pad_t + plot_h + 17}" text-anchor="middle" class="dctg-axis-text">{tick_lbl}</text>'
            )

    if not has_any_data:
        svg.append(
            f'<text x="{pad_l + plot_w / 2:.1f}" y="{pad_t + plot_h / 2 + 4:.1f}" '
            f'text-anchor="middle" class="dctg-empty">{tr["empty_month"]}</text></svg>'
        )
        return "\n".join(svg)

    # Volume bars
    if show_volume_bars:
        max_cnt = max((item[1] for item in daily_stats), default=0)
        if max_cnt > 0:
            step_x = plot_w / float(days_in_month - 1) if days_in_month > 1 else plot_w
            vol_w = max(5.0, min(14.0, step_x * 0.56))
            max_bar_h = plot_h * 0.44
            base_y = pad_t + plot_h
            for item in daily_stats:
                day_num, cnt = item[0], item[1]
                if cnt > 0:
                    bh = max(2.5, (cnt / float(max_cnt)) * max_bar_h)
                    svg.append(
                        f'<rect x="{x_pos(day_num) - vol_w / 2.0:.1f}" y="{base_y - bh:.1f}" '
                        f'width="{vol_w:.1f}" height="{bh:.1f}" rx="2" '
                        f'class="dctg-month-vol-bar" data-vol-day="{day_num}" />'
                    )

    # Selected day guide
    if selected_date.year == year and selected_date.month == month:
        sx = x_pos(selected_date.day)
        svg.append(f'<line x1="{sx:.1f}" y1="{pad_t}" x2="{sx:.1f}" y2="{pad_t + plot_h}" class="dctg-sel-guide" />')

    # Connecting lines
    valid_pts = [(item[0], x_pos(item[0]), y_pos(item[2])) for item in daily_stats if item[2] is not None]
    for i in range(1, len(valid_pts)):
        d1, x1, y1 = valid_pts[i - 1]
        d2, x2, y2 = valid_pts[i]
        cls = "dctg-line-monthly" if d2 - d1 == 1 else "dctg-line-monthly-gap"
        svg.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" class="{cls}" />')

    ref_svg = _build_reference_lines_svg(
        pad_l, pad_t, plot_w, plot_h, y_max,
        show_avg_line, month_avg_sec, show_median_line, month_med_sec, show_target_line, target_sec, lang=lang,
    )
    if ref_svg:
        svg.append(ref_svg)

    # Dots
    for item in daily_stats:
        day_num, avg = item[0], item[2]
        if avg is None:
            continue
        focus_pct = item[4] if len(item) > 4 else None
        px, py = x_pos(day_num), y_pos(avg)
        is_sel = selected_date.year == year and selected_date.month == month and selected_date.day == day_num
        dot_fill = pct_color(focus_pct, "focus") if focus_pct is not None else LINE_COLOR_MONTHLY
        if is_sel:
            svg.append(
                f'<circle cx="{px:.1f}" cy="{py:.1f}" r="6.5" class="dctg-dot-selected-ring" />'
                f'<circle cx="{px:.1f}" cy="{py:.1f}" r="4.0" fill="{dot_fill}" class="dctg-dot-monthly-sel" />'
            )
        else:
            svg.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.6" fill="{dot_fill}" class="dctg-dot-monthly" />')

    # Hit areas
    for idx, item in enumerate(daily_stats):
        day_num, cnt, avg, med = item[0], item[1], item[2], item[3]
        focus_pct = item[4] if len(item) > 4 else None
        wall_sec = item[5] if len(item) > 5 else 0.0
        active_sec = item[6] if len(item) > 6 else 0.0
        ret_pct = item[7] if len(item) > 7 else None
        again_cnt = item[8] if len(item) > 8 else 0

        cx = x_pos(day_num)
        left_edge = float(pad_l) if idx == 0 else (x_pos(day_num - 1) + cx) / 2.0
        right_edge = float(pad_l + plot_w) if idx == days_in_month - 1 else (cx + x_pos(day_num + 1)) / 2.0
        day_obj = date(year, month, day_num)
        if lang == "en":
            day_label = f"{wd_arr[day_obj.weekday()]}, {m_short_arr[month]} {day_num}, {year}"
        else:
            day_label = f"{wd_arr[day_obj.weekday()]}, {day_num}. {m_short_arr[month]} {year}"
        act_pct = compute_active_pct(active_sec, wall_sec) if (cnt > 0 and wall_sec > 0) else None

        m_attrs = _data_attrs({
            "day": day_num,
            "iso": day_obj.isoformat(),
            "label": day_label,
            "cnt": cnt,
            "avg": fmt_sec(avg, lang) if avg is not None else "-",
            "med": fmt_sec(med, lang) if med is not None else "-",
            "focus": int(round(focus_pct)) if focus_pct is not None else "-",
            "fcolor": pct_color(focus_pct, "focus") if focus_pct is not None else "#79b8ff",
            "wall": fmt_duration(wall_sec, lang) if cnt > 0 else "-",
            "wallpc": fmt_sec(wall_sec / float(cnt), lang) if cnt > 0 else "-",
            "active": fmt_duration(active_sec, lang) if cnt > 0 else "-",
            "actpct": int(round(act_pct)) if act_pct is not None else "",
            "actcolor": pct_color(act_pct, "active") if act_pct is not None else "#79b8ff",
            "ret": int(round(ret_pct)) if ret_pct is not None else "",
            "again": again_cnt,
            "rcolor": pct_color(ret_pct, "retention") if ret_pct is not None else "#79b8ff",
        })
        svg.append(
            f'<rect class="dctg-month-hit" x="{left_edge:.1f}" y="{pad_t}" '
            f'width="{max(2.0, right_edge - left_edge):.1f}" height="{plot_h}" fill="transparent" {m_attrs} />'
        )

    svg.append("</svg>")
    return "\n".join(svg)


def _build_time_of_day_html(tod_stats: List[Dict[str, Any]], focus_good_sec: float, lang: str = "de") -> str:
    if not tod_stats or not any(b.get("count", 0) > 0 for b in tod_stats):
        return ""

    tr = _STRINGS.get(lang, _STRINGS["de"])
    best_bucket = next((b for b in tod_stats if b.get("is_best")), None)
    good_str = fmt_num_compact(focus_good_sec, lang)
    header_right = (
        f'<span class="dctg-tod-best-summary">{tr["tod_best"]} '
        f'<strong class="dctg-tod-best-name">{best_bucket["label"]}</strong> ({best_bucket["hours"]})</span>'
        if best_bucket
        else f'<span class="dctg-tod-hint">{tr["tod_hint"]}</span>'
    )

    pills: List[str] = []
    for b in tod_stats:
        cnt = int(b.get("count", 0))
        is_best = bool(b.get("is_best", False))
        lbl, hrs = b["label"], b["hours"]

        if cnt <= 0:
            empty_attrs = _data_attrs({"tip-kind": "tod", "lbl": lbl, "hrs": hrs, "cnt": 0})
            pills.append(
                f'<div class="dctg-tod-pill dctg-tod-pill-empty dctg-rich-tip" {empty_attrs}>'
                f'<div class="dctg-tod-top"><span class="dctg-tod-lbl">{lbl}</span><span class="dctg-tod-cnt">0 {tr["cards_short"]}</span></div>'
                f'<div class="dctg-tod-vals">—</div></div>'
            )
            continue

        avg_sec, focus_pct, ret_pct, again_cnt = b.get("avg_sec"), b.get("focus_pct"), b.get("retention_pct"), int(b.get("again_cnt", 0))
        f_txt = fmt_pct(focus_pct, lang) if focus_pct is not None else "—"
        r_txt = fmt_pct(ret_pct, lang) if ret_pct is not None else "—"
        avg_txt = f"{fmt_sec(avg_sec, lang)}s" if avg_sec is not None else "—"
        f_cls = pct_css_class(focus_pct, "focus") if focus_pct is not None else ""
        r_cls = pct_css_class(ret_pct, "retention") if ret_pct is not None else ""
        pill_cls = "dctg-tod-pill dctg-tod-pill-best dctg-rich-tip" if is_best else "dctg-tod-pill dctg-rich-tip"
        star = '<span class="dctg-tod-star">&#9733;</span>' if is_best else ""
        pill_attrs = _data_attrs({
            "tip-kind": "tod",
            "lbl": lbl,
            "hrs": hrs,
            "cnt": cnt,
            "avg": avg_txt,
            "good": good_str,
            "focus": f_txt,
            "fcolor": pct_color(focus_pct, "focus") if focus_pct is not None else "#79b8ff",
            "ret": r_txt,
            "rcolor": pct_color(ret_pct, "retention") if ret_pct is not None else "#79b8ff",
            "again": again_cnt,
            "best": "1" if is_best else "0",
        })
        pills.append(
            f'<div class="{pill_cls}" {pill_attrs}>'
            f'<div class="dctg-tod-top">'
            f'<span class="dctg-tod-lbl">{star}{lbl}</span>'
            f'<span class="dctg-tod-cnt">{cnt} {tr["cards_short"]}</span>'
            f'</div>'
            f'<div class="dctg-tod-vals">'
            f'{tr["focus_lbl"]} <span class="{f_cls}" style="font-weight:600;">{f_txt}</span> · '
            f'{tr["retention_lbl"]} <span class="{r_cls}" style="font-weight:600;">{r_txt}</span> · '
            f'{tr["avg_short"]} {avg_txt}'
            f'</div></div>'
        )

    return (
        f'<div class="dctg-tod-section">'
        f'<div class="dctg-tod-header"><span class="dctg-tod-title">{tr["tod_title"]}</span>{header_right}</div>'
        f'<div class="dctg-tod-grid">{"".join(pills)}</div>'
        f'</div>'
    )


def _build_gear_popover_html(cfg: Dict[str, Any], lang: str = "de") -> str:
    tr = _STRINGS.get(lang, _STRINGS["de"])
    raw_lang = str(cfg.get("language", "auto")).strip().lower()
    if raw_lang not in ("auto", "de", "en"):
        raw_lang = "auto"

    lang_row = (
        f'<label class="dctg-pop-row" title="{tr["lang_tip"]}"><span>{tr["lang_lbl"]}</span>'
        f'<span class="dctg-pop-ctrl"><select class="dctg-select-input" data-key="language">'
        f'<option value="auto"{" selected" if raw_lang == "auto" else ""}>{tr["lang_auto"]}</option>'
        f'<option value="de"{" selected" if raw_lang == "de" else ""}>Deutsch</option>'
        f'<option value="en"{" selected" if raw_lang == "en" else ""}>English</option>'
        f'</select></span></label>'
    )

    core_rows = [
        ("trend_window", tr["p_trend_win"], int(cfg["trend_window"]), 2, 200, 1, tr["cards_short"], "", tr["p_trend_win_tip"]),
        ("target_seconds", tr["p_target"], fmt_num_compact(cfg["target_seconds"], "en"), 1, 300, 1, "s", "", tr["p_target_tip"]),
        ("session_gap_minutes", tr["p_sess_gap"], int(cfg["session_gap_minutes"]), 1, 240, 1, tr["min_unit"], "", tr["p_sess_gap_tip"]),
    ]
    num_rows = [
        ("max_seconds", tr["p_ymax"], int(cfg["max_seconds"]), 10, 600, 5, "s", "", tr["p_ymax_tip"]),
        ("outlier_cutoff_seconds", tr["p_outlier"], int(cfg["outlier_cutoff_seconds"]), 0, 3600, 10, "s", "dctg-num-wide", tr["p_outlier_tip"]),
        ("focus_good_seconds", tr["p_fgood"], fmt_num_compact(cfg["focus_good_seconds"], "en"), 1, 300, 1, "s", "", tr["p_fgood_tip"]),
        ("focus_bad_seconds", tr["p_fbad"], fmt_num_compact(cfg["focus_bad_seconds"], "en"), 2, 600, 1, "s", "", tr["p_fbad_tip"]),
        ("micropause_threshold_seconds", tr["p_mp"], int(cfg["micropause_threshold_seconds"]), 5, 300, 5, "s", "", tr["p_mp_tip"]),
        ("max_width_px", tr["p_max_width"], int(cfg["max_width_px"]), 480, 2400, 20, "px", "dctg-num-wide", tr["p_max_width_tip"]),
    ]

    def _render_num_rows(rows: List[Tuple[Any, ...]]) -> str:
        return "".join(
            f'<label class="dctg-pop-row" title="{tip}"><span>{lbl}</span>'
            f'<span class="dctg-pop-ctrl"><input type="number" class="dctg-num-input {extra_cls}" '
            f'data-key="{key}" value="{val}" min="{mn}" max="{mx}" step="{st}"> {unit}</span></label>'
            for key, lbl, val, mn, mx, st, unit, extra_cls, tip in rows
        )

    check_rows = [
        ("smooth_trend_line", tr["c_smooth"], tr["c_smooth_tip"], LINE_COLOR_TREND),
        ("show_area_fill", tr["c_area"], tr["c_area_tip"], LINE_COLOR_DAILY),
        ("daily_auto_scale", tr["c_dauto"], tr["c_dauto_tip"], LINE_COLOR_DAILY),
        ("show_monthly_chart", tr["c_mchart"], tr["c_mchart_tip"], LINE_COLOR_MONTHLY),
        ("monthly_auto_scale", tr["c_mauto"], tr["c_mauto_tip"], LINE_COLOR_MONTHLY),
        ("show_monthly_volume_bars", tr["c_mvol"], tr["c_mvol_tip"], LINE_COLOR_MONTHLY),
        ("show_monthly_weekends", tr["c_mwknd"], tr["c_mwknd_tip"], "#7f8c8d"),
        ("show_best_time_of_day", tr["c_mtod"], tr["c_mtod_tip"], FOCUS_COLOR_GOOD),
    ]
    check_html = "".join(
        f'<label class="dctg-pop-check" title="{tip}">'
        f'<input type="checkbox" class="dctg-cfg-check" data-key="{key}" style="--cb-color:{col};" '
        f'{"checked" if cfg[key] else ""}> <span>{lbl}</span></label>'
        for key, lbl, tip, col in check_rows
    )

    return (
        f'<div class="dctg-gear-wrap">'
        f'<button type="button" class="dctg-btn dctg-gear-btn" id="dctg-gear-btn" title="{tr["gear_tip"]}">&#9881;</button>'
        f'<div class="dctg-gear-popover" id="dctg-gear-popover">'
        f'<div class="dctg-pop-title">{tr["pop_params_title"]}</div>'
        f'<div class="dctg-pop-grid">{lang_row}{_render_num_rows(core_rows)}{_render_num_rows(num_rows)}</div>'
        f'<div class="dctg-pop-sep"></div>'
        f'<div class="dctg-pop-checks">{check_html}</div>'
        f'<div class="dctg-pop-footer">'
        f'<button type="button" class="dctg-pop-reset" onclick="pycmd(\'dctg_cfg_reset\')" '
        f'title="{tr["reset_tip"]}">{tr["reset_btn"]}</button>'
        f'</div></div></div>'
    )


def _build_controls_html(cfg: Dict[str, Any], lang: str = "de") -> str:
    tr = _STRINGS.get(lang, _STRINGS["de"])
    trend_window = int(cfg["trend_window"])
    target_sec = float(cfg["target_seconds"])
    focus_good_sec = float(cfg["focus_good_seconds"])
    focus_bad_sec = float(cfg["focus_bad_seconds"])
    mp_thresh_sec = int(cfg["micropause_threshold_seconds"])

    focus_tip = tr["pill_focus_tip"].format(
        good=fmt_num_compact(focus_good_sec, lang),
        bad=fmt_num_compact(focus_bad_sec, lang),
    )
    pauses_tip = tr["pill_pauses_tip"].format(mp=mp_thresh_sec)

    primary_items = [
        ("show_trend_line", LINE_COLOR_TREND, "", f'<span class="dctg-leg-line" style="background:{LINE_COLOR_TREND};"></span>', f"Trend ({trend_window})", tr["pill_trend_tip"]),
        ("show_average_line", LINE_COLOR_AVG, "", f'<span class="dctg-leg-dash" style="border-color:{LINE_COLOR_AVG};"></span>', tr["avg_short"], tr["pill_avg_tip"]),
        ("show_focus_zones", FOCUS_COLOR_GOOD, " dctg-cb-focus", '<span class="dctg-leg-zone"></span>', tr["focus_lbl"], focus_tip),
        ("show_micropause_markers", LINE_COLOR_MICROPAUSE, "", '<span class="dctg-leg-mp"></span>', tr["pill_pauses"], pauses_tip),
    ]
    secondary_items = [
        ("show_raw_line", LINE_COLOR_DAILY, "", f'<span class="dctg-leg-line" style="background:{LINE_COLOR_DAILY};"></span>', tr["sec_raw"], tr["sec_raw_tip"]),
        ("show_median_line", LINE_COLOR_MEDIAN, "", f'<span class="dctg-leg-dash" style="border-color:{LINE_COLOR_MEDIAN};"></span>', tr["sec_med"], tr["sec_med_tip"]),
        ("show_target_line", LINE_COLOR_TARGET, "", f'<span class="dctg-leg-dash" style="border-color:{LINE_COLOR_TARGET};"></span>', f"{tr['target_short']} ({fmt_num_compact(target_sec, lang)}s)", tr["sec_target_tip"]),
        ("show_sessions", "#5dade2", "", '<span class="dctg-leg-sess"></span>', tr["sec_sessions"], tr["sec_sessions_tip"]),
        ("show_again_markers", LINE_COLOR_AGAIN, "", '<span class="dctg-leg-again"></span>', tr["sec_again"], tr["sec_again_tip"]),
    ]

    pills_html = "".join(
        f'<label class="dctg-pill{" dctg-pill-on" if cfg[key] else " dctg-pill-off"}" title="{tip}">'
        f'<input type="checkbox" class="dctg-cfg-check{cb_extra}" data-key="{key}" '
        f'style="--cb-color:{col};" {"checked" if cfg[key] else ""}>'
        f'{swatch}<span>{lbl}</span></label>'
        for key, col, cb_extra, swatch, lbl, tip in primary_items
    )

    sec_active_cnt = sum(1 for key, *_ in secondary_items if cfg[key])
    sec_checks_html = "".join(
        f'<label class="dctg-pop-check{" " if cfg[key] else " dctg-leg-off"}" title="{tip}">'
        f'<input type="checkbox" class="dctg-cfg-check{cb_extra}" data-key="{key}" '
        f'style="--cb-color:{col};" {"checked" if cfg[key] else ""}>'
        f'{swatch}<span>{lbl}</span></label>'
        for key, col, cb_extra, swatch, lbl, tip in secondary_items
    )

    layers_menu_html = (
        f'<div class="dctg-layers-wrap">'
        f'<button type="button" class="dctg-pill dctg-layers-btn" id="dctg-layers-btn" title="{tr["layers_btn_tip"]}">'
        f'<span>{tr["layers_btn"]}</span><span class="dctg-layers-cnt">{sec_active_cnt}/{len(secondary_items)}</span><span class="dctg-caret">&#9662;</span>'
        f'</button>'
        f'<div class="dctg-layers-popover" id="dctg-layers-popover">'
        f'<div class="dctg-pop-title">{tr["layers_title"]}</div>'
        f'<div class="dctg-pop-checks">{sec_checks_html}</div>'
        f'</div></div>'
    )

    return (
        f'<div class="dctg-controls">'
        f'<div class="dctg-pills-row">{pills_html}{layers_menu_html}</div>'
        f'{_build_gear_popover_html(cfg, lang)}'
        f'</div>'
    )


def build_widget_inner_html(
    selected_date: date,
    today: date,
    day_rows: List[Tuple[int, ...]],
    month_year: int,
    month_num: int,
    monthly_stats: List[Tuple[Any, ...]],
    month_summary: Dict[str, Any],
    monthly_collapsed: bool,
    config: Dict[str, Any],
    day_outliers_ignored: int = 0,
    month_outliers_ignored: int = 0,
    zoomed_session_num: Optional[int] = None,
    lang: str = "de",
) -> str:
    cfg = {**DEFAULT_CONFIG, **config}
    if lang not in ("de", "en"):
        raw_l = str(cfg.get("language", "de")).strip().lower()
        lang = raw_l if raw_l in ("de", "en") else "de"
    tr = _STRINGS[lang]

    max_sec = max(10, int(cfg["max_seconds"]))
    daily_auto_scale = bool(cfg["daily_auto_scale"])
    outlier_cutoff_sec = max(0, int(cfg["outlier_cutoff_seconds"]))
    show_raw_line = bool(cfg["show_raw_line"])
    show_avg_line = bool(cfg["show_average_line"])
    show_median_line = bool(cfg["show_median_line"])
    show_trend_line = bool(cfg["show_trend_line"])
    smooth_trend_line = bool(cfg["smooth_trend_line"])
    trend_window = max(2, int(cfg["trend_window"]))
    show_target_line = bool(cfg["show_target_line"])
    target_sec = max(0.0, float(cfg["target_seconds"]))
    show_sessions = bool(cfg["show_sessions"])
    session_gap_min = max(1, int(cfg["session_gap_minutes"]))
    show_focus_zones = bool(cfg["show_focus_zones"])
    focus_good_sec = max(1.0, float(cfg["focus_good_seconds"]))
    focus_bad_sec = max(focus_good_sec + 1.0, float(cfg["focus_bad_seconds"]))
    show_again_markers = bool(cfg["show_again_markers"])
    show_micropause_markers = bool(cfg["show_micropause_markers"])
    mp_thresh_sec = max(5, int(cfg["micropause_threshold_seconds"]))
    show_area_fill = bool(cfg["show_area_fill"])
    show_monthly_chart = bool(cfg["show_monthly_chart"])
    show_monthly_volume_bars = bool(cfg["show_monthly_volume_bars"])
    show_monthly_weekends = bool(cfg["show_monthly_weekends"])
    monthly_auto_scale = bool(cfg["monthly_auto_scale"])
    show_best_time_of_day = bool(cfg["show_best_time_of_day"])

    # --- Full-day metrics & sessions ---
    full_times = [r[2] / 1000.0 for r in day_rows]
    full_trend = compute_rolling_avg(full_times, trend_window) if full_times else []
    full_session_ids, full_sessions = compute_session_stats(
        day_rows, full_trend, session_gap_min, focus_good_sec, mp_thresh_sec
    )
    total_sessions_day = len(full_sessions)

    zoomed_session: Optional[Dict[str, Any]] = None
    if zoomed_session_num is not None and total_sessions_day > 1:
        zoomed_session = next((s for s in full_sessions if s["num"] == zoomed_session_num), None)

    if zoomed_session is not None:
        s_i, e_i = zoomed_session["start_idx"], zoomed_session["end_idx"]
        disp_rows = day_rows[s_i : e_i + 1]
        disp_times = full_times[s_i : e_i + 1]
        disp_trend = full_trend[s_i : e_i + 1]
        disp_session_ids = [zoomed_session["num"]] * len(disp_rows)
        disp_sessions = [{**zoomed_session, "start_idx": 0, "end_idx": len(disp_rows) - 1}]
        x_start_num, is_zoomed = s_i + 1, True
    else:
        disp_rows, disp_times, disp_trend = day_rows, full_times, full_trend
        disp_session_ids, disp_sessions = full_session_ids, full_sessions
        x_start_num, is_zoomed = 1, False

    disp_mps = compute_micropauses(disp_rows, mp_thresh_sec, session_gap_min)
    card_count = len(disp_times)
    avg_sec = (sum(disp_times) / card_count) if card_count else 0.0
    med_sec = float(calc_median(disp_times)) if card_count else 0.0
    day_focus_pct = compute_focus_pct(disp_trend, focus_good_sec)
    day_ret_pct, day_again_cnt = compute_retention_stats(disp_rows)
    day_active_sec = sum(disp_times)
    day_wall_sec = (
        zoomed_session["wall_sec"]
        if zoomed_session is not None
        else compute_wall_time_sec([(r[0], r[2]) for r in disp_rows], session_gap_min)
    )
    day_active_pct = compute_active_pct(day_active_sec, day_wall_sec)

    daily_y_max = compute_daily_y_max(
        disp_times, disp_trend, max_sec, daily_auto_scale,
        show_raw_line, show_trend_line, show_avg_line, avg_sec,
        show_median_line, med_sec, show_target_line, target_sec,
    )

    daily_svg = _build_daily_svg(
        disp_rows, disp_trend, disp_session_ids, disp_sessions, disp_mps,
        daily_y_max, show_raw_line, show_avg_line, avg_sec,
        show_median_line, med_sec, show_trend_line, smooth_trend_line,
        show_target_line, target_sec, show_sessions, show_focus_zones,
        focus_good_sec, focus_bad_sec, show_again_markers, show_micropause_markers,
        show_area_fill, x_start_num=x_start_num,
        total_sessions_day=total_sessions_day, is_zoomed=is_zoomed, lang=lang,
    )

    # --- Day header ---
    is_today = selected_date >= today
    day_label = format_day_label(selected_date, today, lang)
    good_str = fmt_num_compact(focus_good_sec, lang)

    if card_count:
        card_word = tr["card_sg"] if card_count == 1 else tr["card_pl"]
        mp_cnt_day = len(disp_mps)
        mp_dur_day = fmt_duration(sum(m["pause_sec"] for m in disp_mps), lang) if mp_cnt_day > 0 else "0 s"
        sess_info = (
            f"Session {zoomed_session['num']} ({zoomed_session['start_str']}–{zoomed_session['end_str']})"
            if zoomed_session is not None
            else (f"{total_sessions_day} {tr['session_sg'] if total_sessions_day == 1 else tr['session_pl']}" if total_sessions_day > 0 else "")
        )
        day_meta = _build_kpi_strip_html(
            title=day_label,
            sub=sess_info,
            cards_str=f"{card_count} {card_word}",
            wall_sec=day_wall_sec,
            total_cards=card_count,
            active_sec=day_active_sec,
            active_pct=day_active_pct,
            avg_sec=avg_sec,
            med_sec=med_sec,
            good_str=good_str,
            focus_pct=day_focus_pct,
            ret_pct=day_ret_pct,
            again_cnt=day_again_cnt,
            mp_cnt=mp_cnt_day,
            mp_dur=mp_dur_day,
            outliers=0 if is_zoomed else day_outliers_ignored,
            cutoff_sec=outlier_cutoff_sec,
            lang=lang,
        )
    else:
        day_meta = tr["zero_cards"]

    day_title_html = (
        f'{tr["widget_title"]} <span class="dctg-zoom-pill">Session {zoomed_session["num"]}</span>'
        if zoomed_session is not None else tr["widget_title"]
    )
    today_btn = "" if is_today else f'<button type="button" class="dctg-btn dctg-btn-today" onclick="pycmd(\'dctg_today\')">{tr["today_btn"]}</button>'
    next_day_dis = " disabled" if is_today else ""
    if is_zoomed:
        day_nav_html = (
            f'<span class="dctg-zoom-date">{day_label}</span>'
            f'<button type="button" class="dctg-btn dctg-btn-zoom-reset" onclick="pycmd(\'dctg_zoom_reset\')" '
            f'title="{tr["full_day_tip"]}">{tr["full_day_btn"]}</button>'
        )
    else:
        day_nav_html = (
            f'{today_btn}'
            f'<button type="button" class="dctg-btn" onclick="pycmd(\'dctg_prev\')" title="{tr["prev_day_tip"]}">&#8249;</button>'
            f'<span class="dctg-date-pill">{day_label}</span>'
            f'<button type="button" class="dctg-btn" onclick="pycmd(\'dctg_next\')" title="{tr["next_day_tip"]}"{next_day_dis}>&#8250;</button>'
        )

    view_tabs_html = (
        f'<div class="dctg-view-tabs" id="dctg-view-tabs" role="tablist" aria-label="{tr["view_aria"]}">'
        f'<button type="button" class="dctg-vtab dctg-vtab-active" data-view="day">{tr["tab_day"]}</button>'
        f'<button type="button" class="dctg-vtab" data-view="month">{tr["tab_month"]}</button>'
        f'<button type="button" class="dctg-vtab" data-view="both">{tr["tab_both"]}</button>'
        f'</div>'
        if show_monthly_chart else ""
    )

    # --- Monthly section ---
    monthly_section_html = ""
    if show_monthly_chart:
        is_current_month = (month_year, month_num) >= (today.year, today.month)
        m_names = MONTH_NAMES.get(lang, MONTH_NAMES_DE)
        month_title = f"{m_names[month_num]} {month_year}"
        m_total = month_summary["total_cards"]
        m_days = month_summary["active_days"]
        m_avg = month_summary["avg_sec"]
        m_med = month_summary["med_sec"]

        if m_total > 0 and m_avg is not None and m_med is not None:
            m_days_sub = (
                f"{m_days} active {'day' if m_days == 1 else 'days'}"
                if lang == "en"
                else f"{m_days} aktive {'Tag' if m_days == 1 else 'Tage'}"
            )
            month_meta = _build_kpi_strip_html(
                title=month_title,
                sub=m_days_sub,
                cards_str=f"{m_total} {tr['card_sg'] if m_total == 1 else tr['card_pl']}",
                wall_sec=month_summary.get("wall_sec", 0.0),
                total_cards=m_total,
                active_sec=month_summary.get("active_sec", 0.0),
                active_pct=month_summary.get("active_pct"),
                avg_sec=m_avg,
                med_sec=m_med,
                good_str=good_str,
                focus_pct=month_summary.get("focus_pct"),
                ret_pct=month_summary.get("retention_pct"),
                again_cnt=month_summary.get("again_cnt", 0),
                mp_cnt=0,
                mp_dur="",
                outliers=month_outliers_ignored,
                cutoff_sec=outlier_cutoff_sec,
                lang=lang,
            )
        else:
            month_meta = tr["zero_cards"]

        m_today_btn = "" if is_current_month else f'<button type="button" class="dctg-btn dctg-btn-today" onclick="pycmd(\'dctg_m_today\')">{tr["current_btn"]}</button>'
        next_m_dis = " disabled" if is_current_month else ""
        toggle_lbl = tr["expand_lbl"] if monthly_collapsed else tr["collapse_lbl"]

        if monthly_collapsed:
            monthly_body = ""
        else:
            monthly_y_max = compute_monthly_y_max(monthly_stats, max_sec, monthly_auto_scale)
            monthly_svg = _build_monthly_svg(
                month_year, month_num, monthly_stats, selected_date, monthly_y_max,
                show_avg_line, m_avg, show_median_line, m_med, show_target_line, target_sec,
                show_volume_bars=show_monthly_volume_bars, show_weekends=show_monthly_weekends, lang=lang,
            )
            left_parts: List[str] = []
            if show_monthly_volume_bars:
                left_parts.append(f'<span class="dctg-mleg-volgroup"><span class="dctg-mleg-volbar"></span><span>{tr["leg_cards_day"]}</span></span>')
            if show_monthly_weekends:
                left_parts.append(f'<span class="dctg-mleg-volgroup"><span class="dctg-mleg-wknd"></span><span>{tr["leg_weekend"]}</span></span>')
            left_leg = f'<span class="dctg-mleg-leftgroup">{"".join(left_parts)}</span>' if left_parts else ""
            leg_cls = "dctg-month-legend dctg-month-legend-split" if left_parts else "dctg-month-legend"
            tod_html = _build_time_of_day_html(month_summary.get("tod_stats", []), focus_good_sec, lang=lang) if show_best_time_of_day else ""

            monthly_body = (
                f'<div class="dctg-chart-wrap" id="dctg-month-wrap">'
                f'{monthly_svg}<div class="dctg-tooltip" id="dctg-month-tooltip"></div>'
                f'<div class="{leg_cls}">{left_leg}'
                f'<span class="dctg-mleg-focusgroup">'
                f'<span class="dctg-mleg-item"><span class="dctg-mleg-dot" style="background:{FOCUS_COLOR_GOOD};"></span>{tr["leg_focus_good"]}</span>'
                f'<span class="dctg-mleg-item"><span class="dctg-mleg-dot" style="background:{FOCUS_COLOR_MID};"></span>35–64%</span>'
                f'<span class="dctg-mleg-item"><span class="dctg-mleg-dot" style="background:{FOCUS_COLOR_BAD};"></span>&lt;35%</span>'
                f'</span></div></div>{tod_html}'
            )

        month_sec_cls = "dctg-month-section dctg-month-collapsed" if monthly_collapsed else "dctg-month-section"
        monthly_section_html = (
            f'<div class="{month_sec_cls}" id="dctg-month-section">'
            f'<div class="dctg-divider dctg-both-only"></div>'
            f'<div class="dctg-header dctg-month-header">'
            f'  <div class="dctg-title-group"><span class="dctg-title">{tr["month_title"]}</span><span class="dctg-meta">{month_meta}</span></div>'
            f'  <div class="dctg-nav">'
            f'    {m_today_btn}'
            f'    <button type="button" class="dctg-btn" onclick="pycmd(\'dctg_m_prev\')" title="{tr["prev_month_tip"]}">&#8249;</button>'
            f'    <span class="dctg-date-pill">{month_title}</span>'
            f'    <button type="button" class="dctg-btn" onclick="pycmd(\'dctg_m_next\')" title="{tr["next_month_tip"]}"{next_m_dis}>&#8250;</button>'
            f'    <button type="button" class="dctg-btn dctg-btn-subtle dctg-both-only" onclick="pycmd(\'dctg_m_toggle\')">{toggle_lbl}</button>'
            f'  </div>'
            f'</div>'
            f'{monthly_body}'
            f'</div>'
        )

    return (
        f'<div class="dctg-day-section" id="dctg-day-section">'
        f'  <div class="dctg-header">'
        f'    <div class="dctg-title-group"><span class="dctg-title">{day_title_html}</span><span class="dctg-meta">{day_meta}</span></div>'
        f'    <div class="dctg-nav">{day_nav_html}</div>'
        f'  </div>'
        f'  <div class="dctg-chart-wrap" id="dctg-daily-wrap" data-maxsec="{daily_y_max}" data-trendwin="{trend_window}" data-zoomed="{"1" if is_zoomed else "0"}">'
        f'    {daily_svg}'
        f'    <div class="dctg-tooltip" id="dctg-daily-tooltip"></div>'
        f'  </div>'
        f'</div>'
        f'{monthly_section_html}'
        f'<div class="dctg-footer-bar">'
        f'  {view_tabs_html}'
        f'  {_build_controls_html(cfg, lang)}'
        f'</div>'
        f'<div class="dctg-tooltip" id="dctg-card-tooltip"></div>'
    )


def build_widget_html(
    selected_date: date,
    today: date,
    day_rows: List[Tuple[int, ...]],
    month_year: int,
    month_num: int,
    monthly_stats: List[Tuple[Any, ...]],
    month_summary: Dict[str, Any],
    monthly_collapsed: bool,
    config: Dict[str, Any],
    day_outliers_ignored: int = 0,
    month_outliers_ignored: int = 0,
    zoomed_session_num: Optional[int] = None,
    lang: str = "de",
) -> str:
    if lang not in ("de", "en"):
        raw_l = str(config.get("language", "de")).strip().lower()
        lang = raw_l if raw_l in ("de", "en") else "de"
    max_width_px = max(480, int(config.get("max_width_px", DEFAULT_CONFIG["max_width_px"])))
    inner_html = build_widget_inner_html(
        selected_date=selected_date,
        today=today,
        day_rows=day_rows,
        month_year=month_year,
        month_num=month_num,
        monthly_stats=monthly_stats,
        month_summary=month_summary,
        monthly_collapsed=monthly_collapsed,
        config=config,
        day_outliers_ignored=day_outliers_ignored,
        month_outliers_ignored=month_outliers_ignored,
        zoomed_session_num=zoomed_session_num,
        lang=lang,
    )
    return (
        f'<style>{_load_asset("widget.css")}</style>'
        f'<div class="dctg-card dctg-view-day" id="dctg-root" data-lang="{lang}" style="max-width:{max_width_px}px;">{inner_html}</div>'
        f'<script>{_load_asset("widget.js")}</script>'
    )
