# Focus & Session Analytics (Time per Card) – Configuration

All options can be adjusted directly inside the widget on Anki's home screen (including the gear menu **⚙**) and are automatically saved here.

- **language** *(Default: "auto")*: UI language (`"auto"` detects Anki's interface language automatically, `"en"` = English, `"de"` = German).
- **max_seconds** *(Default: 60)*: Upper limit of the Y-axis in seconds. Durations between `max_seconds` and `outlier_cutoff_seconds` are capped visually at the top edge while still showing their exact duration in the tooltip.
- **daily_auto_scale** *(Default: true)*: Automatically scales the daily chart Y-axis to fit the visible curves (up to `max_seconds`) so trend and reference lines remain easy to read.
- **outlier_cutoff_seconds** *(Default: 120)*: Outliers above this duration (in seconds, default: 2 minutes) are completely excluded from the chart, average, median, and trend line. Set to `0` to disable.
- **show_raw_line** *(Default: false)*: Displays the blue per-card raw line in the daily chart (hidden by default for a cleaner trend-focused view).
- **show_average_line** *(Default: true)*: Displays a dashed foreground line for the arithmetic mean (Avg).
- **show_median_line** *(Default: true)*: Displays a dashed foreground line for the median (resistant to outliers).
- **show_trend_line** *(Default: true)*: Plots a rolling average (trend line) across the day's reviews.
- **smooth_trend_line** *(Default: true)*: Draws the trend line as a smooth clamped cubic B-spline curve (without overshoot). Underlying trend values, focus zones, and tooltip figures remain exact.
- **trend_window** *(Default: 20)*: Number of cards used to compute the rolling average trend line (minimum 2).
- **show_target_line** *(Default: true)*: Displays your personal target time as a horizontal foreground line.
- **target_seconds** *(Default: 10)*: Target time per card in seconds.
- **show_sessions** *(Default: true)*: Displays study sessions as shaded bars (20% opacity) above the chart with subtle dividers (blue outline when >75% new cards, neutral outline otherwise). Hovering reveals session metrics including New/Review ratio, retention rate, total time, and total time per card. Clicking a session bar zooms directly into that session.
- **session_gap_minutes** *(Default: 15)*: Minimum pause in minutes between two reviews that starts a new study session.
- **show_focus_zones** *(Default: true)*: Shades the daily chart background based on the trend line (green = focused, red = unfocused, neutral in between; 20% opacity).
- **focus_good_seconds** *(Default: 12)*: Upper threshold in seconds for the green focused zone on the trend line (`< 12 s`) and basis for the Focus score.
- **focus_bad_seconds** *(Default: 20)*: Lower threshold in seconds for the red unfocused zone on the trend line (`> 20 s`).
- **show_again_markers** *(Default: true)*: Shows subtle red markers along the bottom axis of the daily chart for cards rated "Again".
- **show_micropause_markers** *(Default: true)*: Marks micropauses inside a session (pauses ≥ `micropause_threshold_seconds` and shorter than `session_gap_minutes`) with a subtle dotted line and top marker.
- **micropause_threshold_seconds** *(Default: 30)*: Minimum duration in seconds for a micropause between two cards within the same session (5–300 s).
- **show_area_fill** *(Default: true)*: Draws a subtle semi-transparent gradient fill beneath the raw per-card line.
- **show_monthly_chart** *(Default: true)*: Enables or disables the Monthly Overview chart.
- **show_monthly_volume_bars** *(Default: true)*: Shows daily reviewed card counts as subtle background bars in the monthly chart.
- **show_monthly_weekends** *(Default: true)*: Highlights weekends (Saturday & Sunday) in the monthly chart with subtle vertical background bands.
- **monthly_auto_scale** *(Default: true)*: Automatically scales the monthly chart Y-axis to fit your daily averages.
- **show_best_time_of_day** *(Default: true)*: Displays a compact time-of-day breakdown (Morning, Afternoon, Evening, Night) for the selected month and highlights your most focused window.
- **max_width_px** *(Default: 740)*: Maximum width of the widget on the home screen in pixels (480–2400).

---

# Zeit pro Karte – Konfiguration

Alle Optionen lassen sich direkt im Widget auf dem Anki-Startbildschirm (inklusive Zahnrad-Menü **⚙**) umstellen und werden automatisch hier gespeichert.

- **language** *(Standard: "auto")*: Sprache der Benutzeroberfläche (`"auto"` erkennt die Anki-Sprache automatisch, `"de"` = Deutsch, `"en"` = Englisch).
- **max_seconds** *(Standard: 60)*: Obergrenze der Y-Achse in Sekunden. Zeiten zwischen `max_seconds` und `outlier_cutoff_seconds` werden an der Oberkante gekappt dargestellt, im Tooltip aber exakt angezeigt.
- **daily_auto_scale** *(Standard: true)*: Skaliert die Y-Achse des Tagesdiagramms automatisch passend zu den sichtbaren Kurven (bis maximal `max_seconds`), damit Trend- und Referenzlinien klarer erkennbar sind.
- **outlier_cutoff_seconds** *(Standard: 120)*: Ausreißer über dieser Dauer (in Sekunden, Standard: 2 Minuten) werden komplett ausgeblendet und fließen weder in das Diagramm noch in Durchschnitt, Median oder Trendlinie ein. Mit `0` deaktivierbar.
- **show_raw_line** *(Standard: false)*: Zeigt die blaue Einzelkarten-Kurve im Tagesdiagramm an (standardmäßig ausgeblendet für eine ruhigere Ansicht mit Trendlinie).
- **show_average_line** *(Standard: true)*: Zeigt eine gestrichelte Linie für den arithmetischen Durchschnitt (Ø) im Vordergrund an.
- **show_median_line** *(Standard: true)*: Zeigt eine gestrichelte Linie für den Median im Vordergrund an (unempfindlich gegen Ausreißer).
- **show_trend_line** *(Standard: true)*: Zeichnet einen gleitenden Durchschnitt (Trendlinie) über die Karten des Tages.
- **smooth_trend_line** *(Standard: true)*: Zeichnet die Trendlinie als weiche kubische B-Spline-Kurve (ohne Überschwinger). Die berechneten Trendwerte, Fokus-Zonen und Tooltip-Zahlen bleiben dabei exakt unverändert.
- **trend_window** *(Standard: 20)*: Anzahl der Karten, über die der gleitende Durchschnitt (Trendlinie) berechnet wird (mindestens 2).
- **show_target_line** *(Standard: true)*: Zeigt deine persönliche Zielzeit als horizontale Linie im Vordergrund an.
- **target_seconds** *(Standard: 10)*: Zielzeit pro Karte in Sekunden.
- **show_sessions** *(Standard: true)*: Stellt Lern-Sessions als graue Bereiche (20 % Deckkraft) über dem Diagramm mit dezenten Trennlinien dar (blaue Kontur bei >75 % neuen Karten, sonst neutrale Kontur). Beim Hovern werden Session-Statistiken inkl. Neu-/Gelernt-Verhältnis, Erfolgsquote, Gesamtzeit und Gesamtzeit pro Karte angezeigt. Ein Klick auf einen Session-Balken zoomt direkt in diese Session hinein.
- **session_gap_minutes** *(Standard: 15)*: Mindestpause in Minuten zwischen zwei Karten, ab der eine neue Lern-Session beginnt.
- **show_focus_zones** *(Standard: true)*: Färbt den Hintergrund des oberen Diagramms anhand der Trendlinie ein (grün = konzentriert, rot = unkonzentriert, dazwischen neutral; 20 % Deckkraft).
- **focus_good_seconds** *(Standard: 12)*: Obergrenze in Sekunden für den grünen Konzentrationsbereich auf der Trendlinie (`< 12 s`) sowie Grundlage für die Fokus-Quote.
- **focus_bad_seconds** *(Standard: 20)*: Untergrenze in Sekunden für den roten Unkonzentriertheitsbereich auf der Trendlinie (`> 20 s`).
- **show_again_markers** *(Standard: true)*: Zeigt sehr dezente rote Markierungen am unteren Rand des Tagesdiagramms für Karten, die mit „Nochmal“ bewertet wurden.
- **show_micropause_markers** *(Standard: true)*: Markiert Mikropausen innerhalb einer Session (Pausen ab `micropause_threshold_seconds` unterhalb der Session-Pause) mit einer sehr dezenten gepunkteten Linie und einem kleinen Marker am oberen Rand des Tagesdiagramms.
- **micropause_threshold_seconds** *(Standard: 30)*: Mindestdauer in Sekunden für eine Mikropause zwischen zwei Karten innerhalb derselben Session (5–300 s).
- **show_area_fill** *(Standard: true)*: Zeichnet eine dezente halbtransparente Fläche unter der Kurve.
- **show_monthly_chart** *(Standard: true)*: Blendet das Diagramm der Tagesdurchschnittswerte über den Monat ein oder aus.
- **show_monthly_volume_bars** *(Standard: true)*: Zeigt die tägliche Kartenanzahl als dezente Hintergrund-Balken im Monatsdiagramm an.
- **show_monthly_weekends** *(Standard: true)*: Markiert Wochenenden (Samstag & Sonntag) im Monatsdiagramm durch dezente vertikale Hintergrundstreifen.
- **monthly_auto_scale** *(Standard: true)*: Skaliert die Y-Achse des Monatsdiagramms automatisch passend zu deinen Werten.
- **show_best_time_of_day** *(Standard: true)*: Zeigt eine kompakte Tageszeit-Auswertung (Morgens, Mittags, Abends, Nachts) für den gewählten Monat an und hebt die konzentrierteste Tageszeit hervor.
- **max_width_px** *(Standard: 740)*: Maximale Breite der Grafik auf dem Startbildschirm in Pixeln (480–2400).
