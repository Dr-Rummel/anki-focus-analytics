(function() {
    var VIEW_STORAGE_KEY = "dctg_view_mode";

    var I18N = {
        de: {
            ease: {
                "1": "<span style='color:#ff7675;font-weight:600;'>Nochmal</span>",
                "2": "<span style='color:#f5b041;'>Schwer</span>",
                "3": "<span style='color:#cfd5de;'>Gut</span>",
                "4": "<span style='color:#5dade2;'>Einfach</span>"
            },
            retLbl: "Erfolg",
            card: "Karte",
            cards: "Karten",
            kindNew: "Neu",
            kindLearned: "Gelernt",
            timeLbl: "Zeit:",
            focused: "Konzentriert",
            unfocused: "Unkonzentriert",
            mpTitle: "Mikropause",
            mpBetween: "Zwischen Karte #",
            afterMin: "nach {m} Min.",
            newLbl: "Neu:",
            learnedLbl: "Gelernt:",
            totalLbl: "Gesamt:",
            activeLbl: "Aktiv:",
            avgMedLbl: "&Oslash; / Med:",
            focusLbl: "Fokus:",
            pausesLbl: "Pausen:",
            zoomInHint: "Klicken zum Zoomen",
            zoomOutHint: "Klicken f&uuml;r ganzen Tag",
            todEmpty: "Keine Karten in diesem Zeitraum",
            todBestHint: "&#9733; Beste Lernzeit im Monat",
            todMinHint: "Mind. 10 Karten f&uuml;r Bestwert n&ouml;tig",
            kpiFocus: "Fokus (&lt; {g}s):",
            kpiOutliers: "{n} Ausrei&szlig;er &gt; {c}s ausgeblendet",
            mEmpty: "Keine Karten gelernt",
            mAvgTime: "&Oslash; Zeit:",
            mClickHint: "Klicken f&uuml;r Tagesansicht",
            cardPerUnit: "s/K.",
            pctFmt: function(v) { return v + " %"; }
        },
        en: {
            ease: {
                "1": "<span style='color:#ff7675;font-weight:600;'>Again</span>",
                "2": "<span style='color:#f5b041;'>Hard</span>",
                "3": "<span style='color:#cfd5de;'>Good</span>",
                "4": "<span style='color:#5dade2;'>Easy</span>"
            },
            retLbl: "Retention",
            card: "card",
            cards: "cards",
            kindNew: "New",
            kindLearned: "Review",
            timeLbl: "Time:",
            focused: "Focused",
            unfocused: "Unfocused",
            mpTitle: "Micropause",
            mpBetween: "Between card #",
            afterMin: "after {m} min",
            newLbl: "New:",
            learnedLbl: "Review:",
            totalLbl: "Total:",
            activeLbl: "Active:",
            avgMedLbl: "Avg / Med:",
            focusLbl: "Focus:",
            pausesLbl: "Pauses:",
            zoomInHint: "Click to zoom",
            zoomOutHint: "Click for full day",
            todEmpty: "No cards in this time window",
            todBestHint: "&#9733; Best study time this month",
            todMinHint: "Min. 10 cards required for best rating",
            kpiFocus: "Focus (&lt; {g}s):",
            kpiOutliers: "{n} outlier(s) &gt; {c}s hidden",
            mEmpty: "No cards studied",
            mAvgTime: "Avg time:",
            mClickHint: "Click for day view",
            cardPerUnit: "s/card",
            pctFmt: function(v) { return v + "%"; }
        }
    };

    function getLang() {
        var root = document.getElementById("dctg-root");
        var l = root ? root.getAttribute("data-lang") : "de";
        return I18N[l] ? l : "de";
    }

    function t() {
        return I18N[getLang()];
    }

    function attr(el, name, fallback) {
        var v = el.getAttribute("data-" + name);
        return (v !== null && v !== "") ? v : (fallback || "");
    }

    function getSavedViewMode() {
        try {
            var v = window.localStorage.getItem(VIEW_STORAGE_KEY);
            if (v === "day" || v === "month" || v === "both") return v;
        } catch (e) {}
        return "day";
    }

    function scrollWidgetIntoView(root) {
        if (!root || !root.getBoundingClientRect) return;
        var rect = root.getBoundingClientRect();
        var viewH = window.innerHeight || document.documentElement.clientHeight || 0;
        if (!viewH) return;
        var bottomMargin = 16;
        var topMargin = 12;
        if (rect.bottom + bottomMargin > viewH) {
            var needed = rect.bottom + bottomMargin - viewH;
            var maxDown = Math.max(0, rect.top - topMargin);
            var delta = Math.min(needed, maxDown);
            if (delta > 4) {
                try {
                    window.scrollBy({ top: delta, behavior: "smooth" });
                } catch (e) {
                    window.scrollBy(0, delta);
                }
            }
        }
    }

    function applyViewMode(mode, persist) {
        var root = document.getElementById("dctg-root");
        if (!root) return;
        var hasMonth = !!document.getElementById("dctg-month-section");
        var effective = hasMonth ? mode : "day";
        root.classList.remove("dctg-view-day", "dctg-view-month", "dctg-view-both");
        root.classList.add("dctg-view-" + effective);
        root.querySelectorAll(".dctg-vtab").forEach(function(btn) {
            btn.classList.toggle("dctg-vtab-active", attr(btn, "view") === effective);
        });
        if (persist) {
            try { window.localStorage.setItem(VIEW_STORAGE_KEY, effective); } catch (e) {}
            if (effective === "month" || effective === "both") {
                requestAnimationFrame(function() { scrollWidgetIntoView(root); });
            }
        }
    }

    function positionTip(wrap, tip, e) {
        var rect = wrap.getBoundingClientRect();
        var x = e.clientX - rect.left;
        var y = e.clientY - rect.top;
        var tipW = tip.offsetWidth || 180;
        var tipH = tip.offsetHeight || 72;
        var left = (x + tipW + 16 > rect.width) ? (x - tipW - 12) : (x + 12);
        var top = y - tipH - 10;
        tip.style.left = Math.max(4, left) + "px";
        tip.style.top = (top < 4 ? y + 14 : top) + "px";
    }

    function bindHover(wrap, tip, selector, buildHtml, onEnterExtra, onLeaveExtra) {
        wrap.querySelectorAll(selector).forEach(function(hit) {
            hit.addEventListener("mouseenter", function(e) {
                if (onEnterExtra) onEnterExtra(hit);
                tip.innerHTML = buildHtml(hit);
                tip.style.display = "block";
                positionTip(wrap, tip, e);
            });
            hit.addEventListener("mousemove", function(e) {
                positionTip(wrap, tip, e);
            });
            hit.addEventListener("mouseleave", function() {
                tip.style.display = "none";
                if (onLeaveExtra) onLeaveExtra(hit);
            });
        });
    }

    function closePopover(popId, btnId) {
        var pop = document.getElementById(popId);
        var btn = document.getElementById(btnId);
        var wasOpen = !!(pop && pop.classList.contains("dctg-open"));
        if (pop) pop.classList.remove("dctg-open");
        if (btn) btn.classList.remove("dctg-active");
        return wasOpen;
    }

    function closeAllPopovers() {
        var a = closePopover("dctg-gear-popover", "dctg-gear-btn");
        var b = closePopover("dctg-layers-popover", "dctg-layers-btn");
        return a || b;
    }

    if (!window.__dctgDocListenerAdded) {
        window.__dctgDocListenerAdded = true;
        document.addEventListener("click", function(e) {
            var tEl = e.target;
            if (!(tEl && tEl.closest && tEl.closest(".dctg-gear-wrap"))) {
                closePopover("dctg-gear-popover", "dctg-gear-btn");
            }
            if (!(tEl && tEl.closest && tEl.closest(".dctg-layers-wrap"))) {
                closePopover("dctg-layers-popover", "dctg-layers-btn");
            }
        });
        document.addEventListener("keydown", function(e) {
            if (e.key === "Escape" && !closeAllPopovers()) {
                var dWrap = document.getElementById("dctg-daily-wrap");
                if (dWrap && dWrap.getAttribute("data-zoomed") === "1") {
                    pycmd("dctg_zoom_reset");
                }
            }
        });
    }

    function initDctgEvents() {
        var root = document.getElementById("dctg-root");
        if (!root) return;

        applyViewMode(getSavedViewMode(), false);

        root.querySelectorAll(".dctg-vtab").forEach(function(btn) {
            btn.addEventListener("click", function() {
                var mode = attr(btn, "view", "day");
                applyViewMode(mode, true);
            });
        });

        var gearBtn = document.getElementById("dctg-gear-btn");
        var gearPop = document.getElementById("dctg-gear-popover");
        if (gearBtn && gearPop) {
            gearBtn.addEventListener("click", function(e) {
                e.stopPropagation();
                closePopover("dctg-layers-popover", "dctg-layers-btn");
                var open = gearPop.classList.toggle("dctg-open");
                gearBtn.classList.toggle("dctg-active", open);
            });
        }

        var layersBtn = document.getElementById("dctg-layers-btn");
        var layersPop = document.getElementById("dctg-layers-popover");
        if (layersBtn && layersPop) {
            layersBtn.addEventListener("click", function(e) {
                e.stopPropagation();
                closePopover("dctg-gear-popover", "dctg-gear-btn");
                var open = layersPop.classList.toggle("dctg-open");
                layersBtn.classList.toggle("dctg-active", open);
            });
        }

        root.querySelectorAll(".dctg-cfg-check").forEach(function(cb) {
            cb.addEventListener("change", function() {
                var key = attr(cb, "key");
                if (key) pycmd("dctg_cfg:" + key + ":" + (cb.checked ? "1" : "0"));
            });
        });

        root.querySelectorAll(".dctg-select-input").forEach(function(sel) {
            sel.addEventListener("change", function() {
                var key = attr(sel, "key");
                if (key && sel.value) pycmd("dctg_cfg:" + key + ":" + sel.value);
            });
        });

        root.querySelectorAll(".dctg-num-input").forEach(function(inp) {
            inp.addEventListener("change", function() {
                var key = attr(inp, "key");
                if (key && inp.value !== "") pycmd("dctg_cfg:" + key + ":" + inp.value);
            });
            inp.addEventListener("keydown", function(e) {
                if (e.key === "Enter") inp.blur();
            });
        });

        var dWrap = document.getElementById("dctg-daily-wrap");
        var dTip = document.getElementById("dctg-daily-tooltip");
        var cross = document.getElementById("dctg-daily-crosshair");
        var active = document.getElementById("dctg-daily-active");
        if (dWrap && dTip) {
            var maxSec = attr(dWrap, "maxsec", "60");
            var trendWin = attr(dWrap, "trendwin", "20");
            var hideCross = function() {
                if (cross) cross.style.display = "none";
                if (active) active.style.display = "none";
            };

            bindHover(dWrap, dTip, ".dctg-daily-hit", function(hit) {
                var tr = t();
                var rawKind = attr(hit, "kind");
                var isNew = (rawKind === "new" || rawKind === "Neu");
                var kindLbl = rawKind ? (isNew ? tr.kindNew : tr.kindLearned) : "";
                var kindCol = isNew ? "#5dade2" : "#58d68d";
                var easeHtml = tr.ease[attr(hit, "ease")] || "";
                var sess = attr(hit, "session");
                var trend = attr(hit, "trend");
                var focus = attr(hit, "focus");
                var cardTitle = tr.card.charAt(0).toUpperCase() + tr.card.slice(1);
                var html =
                    "<strong>" + cardTitle + " #" + attr(hit, "idx") + "</strong> (" + attr(hit, "time") + ")" +
                    (sess ? " &middot; S" + sess : "") +
                    (kindLbl ? " &middot; <span style='color:" + kindCol + ";'>" + kindLbl + "</span>" : "") +
                    (easeHtml ? " &middot; " + easeHtml : "") + "<br>" +
                    tr.timeLbl + " <strong>" + attr(hit, "sec") + " s</strong>" +
                    (attr(hit, "capped") === "1" ? " (&gt;" + maxSec + "s)" : "");
                if (trend) html += "<br>Trend (" + trendWin + "): <strong>" + trend + " s</strong>";
                if (focus === "good") html += "<br><span style='color:#58d68d;'>&#9679; " + tr.focused + "</span>";
                else if (focus === "bad") html += "<br><span style='color:#ff7675;'>&#9679; " + tr.unfocused + "</span>";
                return html;
            }, function(hit) {
                var px = attr(hit, "x"), py = attr(hit, "y");
                if (cross) {
                    cross.setAttribute("x1", px);
                    cross.setAttribute("x2", px);
                    cross.style.display = "block";
                }
                if (active) {
                    active.setAttribute("cx", px);
                    active.setAttribute("cy", py);
                    active.setAttribute("fill", attr(hit, "dotcolor", "#4a90e2"));
                    active.style.display = "block";
                }
            }, hideCross);

            bindHover(dWrap, dTip, ".dctg-mp-hit", function(hit) {
                var tr = t();
                return "<span style='color:#f5b041;'>&#9662;</span> <strong>" + tr.mpTitle + "</strong> &middot; <strong>" +
                    attr(hit, "mpdur") + "</strong><br>" +
                    attr(hit, "mpstart") + " &ndash; " + attr(hit, "mpend") + "<br>" +
                    "<span style='opacity:0.78;'>" + tr.mpBetween + attr(hit, "carda") + " &amp; #" + attr(hit, "cardb") + "</span>";
            }, hideCross);

            bindHover(dWrap, dTip, ".dctg-session-hit", function(hit) {
                var tr = t();
                var cnt = attr(hit, "count");
                var newPct = attr(hit, "newpct", "0");
                var lrnPct = attr(hit, "learnedpct", "100");
                var actPct = attr(hit, "actpct");
                var mpCnt = parseInt(attr(hit, "mpcnt", "0"), 10);
                var pause = attr(hit, "pause");
                var ret = attr(hit, "ret");
                var again = attr(hit, "again", "0");
                var zoomHint = attr(hit, "zoomable") === "1"
                    ? "<div class='dctg-tip-hint'>" + (attr(hit, "iszoomed") === "1" ? tr.zoomOutHint : tr.zoomInHint) + "</div>"
                    : "";

                var actHtml = attr(hit, "active") +
                    (actPct ? " (<span style='color:" + attr(hit, "actcolor", "#79b8ff") + ";'><strong>" + tr.pctFmt(actPct) + "</strong></span>)" : "");
                var retHtml = ret
                    ? "<span style='color:" + attr(hit, "rcolor", "#79b8ff") + ";'><strong>" + tr.pctFmt(ret) + "</strong></span>" +
                      (parseInt(again, 10) > 0 ? " <span class='dctg-tip-sub'>(" + again + "&times;)</span>" : "")
                    : "&mdash;";
                var mpCell = mpCnt > 0
                    ? "<div class='dctg-tip-cell'><span class='dctg-tip-lbl'>" + tr.pausesLbl + "</span> <span style='color:#f5b041;'>" + mpCnt + "&times;</span> <span class='dctg-tip-sub'>(" + attr(hit, "mpdur") + ")</span></div>"
                    : "";

                return "<strong>Session " + attr(hit, "snum") + "</strong> (" + attr(hit, "range") + ")" +
                    (pause ? " <span style='opacity:0.75;'>&middot; " + tr.afterMin.replace("{m}", pause) + "</span>" : "") + "<br>" +
                    "<strong>" + cnt + " " + (cnt === "1" ? tr.card : tr.cards) + "</strong> &middot; " +
                    "<span style='color:#5dade2;'>" + tr.newLbl + " <strong>" + attr(hit, "new", "0") + "</strong> (" + tr.pctFmt(newPct) + ")</span> / " +
                    "<span style='color:#58d68d;'>" + tr.learnedLbl + " <strong>" + attr(hit, "learned", "0") + "</strong> (" + tr.pctFmt(lrnPct) + ")</span>" +
                    "<div class='dctg-ratio-bar'>" +
                        "<div class='dctg-ratio-new' style='width:" + newPct + "%;'></div>" +
                        "<div class='dctg-ratio-learned' style='width:" + lrnPct + "%;'></div>" +
                    "</div>" +
                    "<div class='dctg-tip-grid'>" +
                        "<div class='dctg-tip-cell'><span class='dctg-tip-lbl'>" + tr.totalLbl + "</span> <strong>" + attr(hit, "wall") + "</strong> <span class='dctg-tip-sub'>(" + attr(hit, "wallpc") + " " + tr.cardPerUnit + ")</span></div>" +
                        "<div class='dctg-tip-cell'><span class='dctg-tip-lbl'>" + tr.activeLbl + "</span> " + actHtml + "</div>" +
                        "<div class='dctg-tip-cell'><span class='dctg-tip-lbl'>" + tr.avgMedLbl + "</span> <strong>" + attr(hit, "avg") + " s</strong> / <strong>" + attr(hit, "med") + " s</strong></div>" +
                        "<div class='dctg-tip-cell'><span class='dctg-tip-lbl'>" + tr.focusLbl + "</span> <span style='color:" + attr(hit, "fcolor", "#79b8ff") + ";'><strong>" + tr.pctFmt(attr(hit, "focus")) + "</strong></span></div>" +
                        "<div class='dctg-tip-cell'><span class='dctg-tip-lbl'>" + tr.retLbl + ":</span> " + retHtml + "</div>" +
                        mpCell +
                    "</div>" +
                    zoomHint;
            }, hideCross);

            dWrap.querySelectorAll(".dctg-session-range").forEach(function(bar) {
                bar.addEventListener("click", function() {
                    var snum = attr(bar, "snum");
                    if (attr(bar, "zoomable") === "1" && snum) pycmd("dctg_zoom_session:" + snum);
                });
            });
        }

        var cardTip = document.getElementById("dctg-card-tooltip");
        if (cardTip) {
            bindHover(root, cardTip, ".dctg-rich-tip", function(el) {
                var tr = t();
                var kind = attr(el, "tip-kind");
                if (kind === "tod") {
                    var lbl = attr(el, "lbl");
                    var hrs = attr(el, "hrs");
                    var cnt = parseInt(attr(el, "cnt", "0"), 10);
                    var isBest = attr(el, "best") === "1";
                    var starHtml = isBest ? "<span style='color:#58d68d;'>&#9733;</span> " : "";
                    if (cnt <= 0) {
                        return "<strong>" + lbl + "</strong> <span class='dctg-tip-sub'>(" + hrs + ")</span><br>" +
                            "<span style='opacity:0.75;'>" + tr.todEmpty + "</span>";
                    }
                    var again = parseInt(attr(el, "again", "0"), 10);
                    var retSub = again > 0 ? " <span class='dctg-tip-sub'>(" + again + "&times;)</span>" : "";
                    var bestHint = isBest
                        ? "<div class='dctg-tip-hint' style='color:#58d68d;opacity:0.95;'>" + tr.todBestHint + "</div>"
                        : (cnt < 10 ? "<div class='dctg-tip-hint'>" + tr.todMinHint + "</div>" : "");
                    return starHtml + "<strong>" + lbl + "</strong> <span class='dctg-tip-sub'>(" + hrs + ")</span> &middot; <strong>" + cnt + " " + (cnt === 1 ? tr.card : tr.cards) + "</strong>" +
                        "<div class='dctg-tip-grid'>" +
                            "<div class='dctg-tip-cell'><span class='dctg-tip-lbl'>" + tr.kpiFocus.replace("{g}", attr(el, "good", "12")) + "</span> <span style='color:" + attr(el, "fcolor", "#79b8ff") + ";'><strong>" + attr(el, "focus") + "</strong></span></div>" +
                            "<div class='dctg-tip-cell'><span class='dctg-tip-lbl'>" + tr.retLbl + ":</span> <span style='color:" + attr(el, "rcolor", "#79b8ff") + ";'><strong>" + attr(el, "ret") + "</strong></span>" + retSub + "</div>" +
                            "<div class='dctg-tip-cell'><span class='dctg-tip-lbl'>" + tr.mAvgTime + "</span> <strong>" + attr(el, "avg") + "</strong></div>" +
                        "</div>" +
                        bestHint;
                }

                var title = attr(el, "title");
                var sub = attr(el, "sub");
                var actPct = attr(el, "actpct");
                var actHtml = attr(el, "active") +
                    (actPct ? " (<span style='color:" + attr(el, "actcolor", "#79b8ff") + ";'><strong>" + tr.pctFmt(actPct) + "</strong></span>)" : "");
                var focus = attr(el, "focus");
                var focusCell = focus
                    ? "<div class='dctg-tip-cell'><span class='dctg-tip-lbl'>" + tr.kpiFocus.replace("{g}", attr(el, "good", "12")) + "</span> <span style='color:" + attr(el, "fcolor", "#79b8ff") + ";'><strong>" + tr.pctFmt(focus) + "</strong></span></div>"
                    : "";
                var ret = attr(el, "ret");
                var againK = parseInt(attr(el, "again", "0"), 10);
                var retCell = ret
                    ? "<div class='dctg-tip-cell'><span class='dctg-tip-lbl'>" + tr.retLbl + ":</span> <span style='color:" + attr(el, "rcolor", "#79b8ff") + ";'><strong>" + tr.pctFmt(ret) + "</strong></span>" +
                      (againK > 0 ? " <span class='dctg-tip-sub'>(" + againK + "&times;)</span>" : "") + "</div>"
                    : "";
                var mpCnt = parseInt(attr(el, "mpcnt", "0"), 10);
                var mpCell = mpCnt > 0
                    ? "<div class='dctg-tip-cell'><span class='dctg-tip-lbl'>" + tr.pausesLbl + "</span> <span style='color:#f5b041;'>" + mpCnt + "&times;</span> <span class='dctg-tip-sub'>(" + attr(el, "mpdur") + ")</span></div>"
                    : "";
                var outCnt = parseInt(attr(el, "outliers", "0"), 10);
                var outHint = outCnt > 0
                    ? "<div class='dctg-tip-hint'>" + tr.kpiOutliers.replace("{n}", outCnt).replace("{c}", attr(el, "cutoff")) + "</div>"
                    : "";

                return "<strong>" + title + "</strong>" +
                    (sub ? " <span class='dctg-tip-sub'>&middot; " + sub + "</span>" : "") +
                    " &middot; <strong>" + attr(el, "cards") + "</strong>" +
                    "<div class='dctg-tip-grid'>" +
                        "<div class='dctg-tip-cell'><span class='dctg-tip-lbl'>" + tr.totalLbl + "</span> <strong>" + attr(el, "wall") + "</strong> <span class='dctg-tip-sub'>(" + attr(el, "wallpc") + " " + tr.cardPerUnit + ")</span></div>" +
                        "<div class='dctg-tip-cell'><span class='dctg-tip-lbl'>" + tr.activeLbl + "</span> " + actHtml + "</div>" +
                        "<div class='dctg-tip-cell'><span class='dctg-tip-lbl'>" + tr.avgMedLbl + "</span> <strong>" + attr(el, "avg") + " s</strong> / <strong>" + attr(el, "med") + " s</strong></div>" +
                        focusCell +
                        retCell +
                        mpCell +
                    "</div>" +
                    outHint;
            });
        }

        var mWrap = document.getElementById("dctg-month-wrap");
        var mTip = document.getElementById("dctg-month-tooltip");
        if (mWrap && mTip) {
            var toggleVol = function(hit, on) {
                var dayNum = attr(hit, "day");
                if (!dayNum) return;
                var vBar = mWrap.querySelector('.dctg-month-vol-bar[data-vol-day="' + dayNum + '"]');
                if (vBar) vBar.classList.toggle("dctg-vol-hover", on);
            };
            bindHover(mWrap, mTip, ".dctg-month-hit", function(hit) {
                var tr = t();
                var label = attr(hit, "label");
                var cnt = parseInt(attr(hit, "cnt", "0"), 10);
                if (cnt <= 0) {
                    return "<strong>" + label + "</strong><br><span style='opacity:0.75;'>" + tr.mEmpty + "</span>";
                }
                var act = attr(hit, "active"), actPct = attr(hit, "actpct");
                var actPart = actPct
                    ? " &middot; " + tr.activeLbl + " <span style='color:" + attr(hit, "actcolor", "#79b8ff") + ";'><strong>" + tr.pctFmt(actPct) + "</strong></span>" + (act && act !== "-" ? " (" + act + ")" : "")
                    : "";
                return "<strong>" + label + "</strong> (" + cnt + " " + (cnt === 1 ? tr.card : tr.cards) + ")<br>" +
                    tr.totalLbl + " <strong>" + attr(hit, "wall") + "</strong> (<strong>" + attr(hit, "wallpc") + " " + tr.cardPerUnit + "</strong>)" + actPart + "<br>" +
                    tr.mAvgTime + " <strong>" + attr(hit, "avg") + " s</strong> &middot; Med: <strong>" + attr(hit, "med") + " s</strong><br>" +
                    "<span style='color:" + attr(hit, "fcolor", "#79b8ff") + ";'>&#9679; " + tr.focusLbl + " <strong>" + tr.pctFmt(attr(hit, "focus")) + "</strong></span>" +
                    retSummary(attr(hit, "ret"), attr(hit, "rcolor", "#79b8ff"), attr(hit, "again")) + "<br>" +
                    "<span style='opacity:0.75;'>" + tr.mClickHint + "</span>";
            }, function(hit) { toggleVol(hit, true); }, function(hit) { toggleVol(hit, false); });

            mWrap.querySelectorAll(".dctg-month-hit").forEach(function(hit) {
                hit.addEventListener("click", function() {
                    var iso = attr(hit, "iso");
                    if (iso) {
                        if (getSavedViewMode() === "month") applyViewMode("day", true);
                        pycmd("dctg_date:" + iso);
                    }
                });
            });
        }
    }

    window.__dctgUpdate = function(innerHtml, lang, maxWidthPx) {
        var root = document.getElementById("dctg-root");
        if (!root) return false;
        var prevX = window.scrollX || document.documentElement.scrollLeft || 0;
        var prevY = window.scrollY || document.documentElement.scrollTop || 0;
        var oldPop = document.getElementById("dctg-gear-popover");
        var gearWasOpen = !!(oldPop && oldPop.classList.contains("dctg-open"));
        var oldLayers = document.getElementById("dctg-layers-popover");
        var layersWasOpen = !!(oldLayers && oldLayers.classList.contains("dctg-open"));

        if (lang === "de" || lang === "en") {
            root.setAttribute("data-lang", lang);
        }
        if (typeof maxWidthPx === "number" && maxWidthPx >= 480) {
            root.style.maxWidth = maxWidthPx + "px";
        }
        root.innerHTML = innerHtml;
        initDctgEvents();

        if (gearWasOpen) {
            var newPop = document.getElementById("dctg-gear-popover");
            var newBtn = document.getElementById("dctg-gear-btn");
            if (newPop) newPop.classList.add("dctg-open");
            if (newBtn) newBtn.classList.add("dctg-active");
        }
        if (layersWasOpen) {
            var newLayers = document.getElementById("dctg-layers-popover");
            var newLayersBtn = document.getElementById("dctg-layers-btn");
            if (newLayers) newLayers.classList.add("dctg-open");
            if (newLayersBtn) newLayersBtn.classList.add("dctg-active");
        }

        window.scrollTo(prevX, prevY);
        requestAnimationFrame(function() { window.scrollTo(prevX, prevY); });
        return true;
    };

    initDctgEvents();
})();
