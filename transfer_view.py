"""
Transfer to four-year colleges, from aggregate_snapshot.json's "transfers" block
(student_data_tool/transfers.py; National Student Clearinghouse).

Shows only the cohorts this dashboard tracks (today: Fall 2024 -- the NSC files
have no Fall 2025 or Fall 2026 data yet). Older NSC cohorts stay in the snapshot
but are not drawn (F. Mixson, 12/02/2026: keep the dashboard focused).

Counts only, with small-cell suppression already applied. A snapshot without a
"transfers" block for a tracked cohort draws nothing.

    transfer_view.section(snapshot)
"""

from __future__ import annotations

import html

import streamlit as st

NAVY, GRAY, INK, BORDER = "#1E2761", "#6B6B6B", "#2A2A2A", "#E3E3E3"
SECTORS = ["UC", "CSU", "CA private", "Out of state"]


def _tile(col, label: str, n, total, note: str) -> None:
    val = f"{n / total:.1%}" if n is not None and total else "—"
    col.markdown(
        f"<div style='border:1px solid {BORDER};border-radius:10px;padding:0.9rem 1rem;background:white;"
        f"height:100%;margin-bottom:0.6rem'><div style='font-size:0.85rem;color:{INK};font-weight:600'>{label}</div>"
        f"<div style='font-size:1.9rem;font-weight:700;color:{NAVY};line-height:1.3'>{val}</div>"
        f"<div style='font-size:0.78rem;color:{GRAY}'>{note}</div></div>", unsafe_allow_html=True)


def section(snapshot: dict | None) -> bool:
    t = (snapshot or {}).get("transfers")
    tracked = set(((snapshot or {}).get("cohorts") or {}).keys())
    rows = [r for r in (t or {}).get("cohorts", []) if r.get("cohort") in tracked]
    if not rows:
        return False
    asof = html.escape(t.get("search_term_inferred", ""))
    st.subheader("Transfer to Four-Year Colleges")
    st.caption(f"First-time students who have enrolled at a four-year college, from the National Student "
               f"Clearinghouse (data through {asof}). Reported separately from the Students First Framework "
               "completion rate, which doesn't count transfer.")
    for r in sorted(rows, key=lambda r: r["cohort"], reverse=True):
        n, tr = r["students"], r["transferred"]
        w2 = (r.get("within_years") or {}).get("2")
        c = st.columns(3)
        _tile(c[0], f"Transferred so far · {r['cohort']} cohort", tr, n,
              f"{tr:,} of {n:,} · as of {asof}" if tr is not None else "withheld")
        _tile(c[1], "Within 2 years", w2, n,
              f"{w2:,} of {n:,} transferred by the end of year 2" if w2 is not None else "not yet available")
        top = max(SECTORS, key=lambda s: r["sectors"].get(s) or 0)
        _tile(c[2], f"Went to a {top}" if top in ("UC", "CSU") else f"Went {top.lower()}",
              r["sectors"].get(top), tr, "share of the students who transferred")
        cells = "".join(
            f"<td style='padding:0.5rem 0.8rem;text-align:center;border-left:1px solid {BORDER}'>"
            f"<div style='font-size:0.78rem;color:{GRAY}'>{s}</div>"
            + (f"<div style='font-weight:700;color:{NAVY}'>{r['sectors'][s] / tr:.0%}</div>"
               f"<div style='font-size:0.75rem;color:{GRAY}'>{r['sectors'][s]:,}</div>"
               if r["sectors"].get(s) is not None and tr else f"<div style='color:{GRAY}'>—</div>")
            + "</td>" for s in SECTORS)
        st.markdown(f"<div style='overflow-x:auto;border:1px solid {BORDER};border-radius:8px;margin:0.2rem 0 0.6rem'>"
                    f"<table style='border-collapse:collapse;width:100%'><tr>"
                    f"<td style='padding:0.5rem 0.8rem;font-size:0.85rem;color:{INK};font-weight:600'>Where they "
                    f"transferred</td>{cells}</tr></table></div>", unsafe_allow_html=True)
    st.caption("UC / CSU / CA private / out of state = first four-year college, as a share of the students who "
               "transferred. — = not yet available, or withheld because fewer than 10 students sit behind it. "
               + html.escape(t.get("definition", "")))
    return True
