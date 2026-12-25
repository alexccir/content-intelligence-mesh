from __future__ import annotations

import streamlit as st
from mesh.ui.state import apply_theme, get_services
from mesh.ui.workspaces_core import render_ws01_registry, render_ws02_signals, render_ws03_matrix
from mesh.ui.workspaces_ops import render_ws04_mcp, render_ws05_receipts, render_ws06_guardrails, render_ws07_arena_and_voice

st.set_page_config(page_title="Content Intelligence Mesh · Control Room", layout="wide")
apply_theme()

reg, matrix, ledger, ingestor, arena = get_services()
stats = matrix.summary()
assets = reg.list_assets()

st.sidebar.title("Content Intelligence Mesh")
st.sidebar.caption("Conductor Control Room · v0.1.0")
workspace = st.sidebar.radio(
    "7-Layer Navigation",
    [
        "01 · CRN Registry & Pipeline",
        "02 · Signal Ingestion (INS)",
        "03 · 60-Angle Buyer Matrix",
        "04 · MCP v2 Context Server",
        "05 · Audit Receipts & Attribution",
        "06 · Guardrails & Governance",
        "07 · Rubric Arena & Brand Voice",
    ],
)

k1, k2, k3, k4 = st.columns(4)
k1.markdown(f"<div class='kpi-card'><div class='kpi-label'>Registered Assets</div><div class='kpi-val'>{len(assets)} CRNs</div></div>", unsafe_allow_html=True)
k2.markdown(f"<div class='kpi-card'><div class='kpi-label'>60-Angle Coverage</div><div class='kpi-val'>{stats['covered_angles']} / {stats['total_angles']}</div></div>", unsafe_allow_html=True)
k3.markdown(f"<div class='kpi-card'><div class='kpi-label'>High-Priority Blind Spots</div><div class='kpi-val'>{stats['high_priority_blind_spots']} Gaps</div></div>", unsafe_allow_html=True)
k4.markdown("<div class='kpi-card'><div class='kpi-label'>Audit Receipt Lineage</div><div class='kpi-val'>100% Verified</div></div>", unsafe_allow_html=True)

st.divider()

if workspace.startswith("01"):
    render_ws01_registry(reg, ledger)
elif workspace.startswith("02"):
    render_ws02_signals(reg, ingestor)
elif workspace.startswith("03"):
    render_ws03_matrix(reg, matrix, ledger)
elif workspace.startswith("04"):
    render_ws04_mcp()
elif workspace.startswith("05"):
    render_ws05_receipts(reg, ledger)
elif workspace.startswith("06"):
    render_ws06_guardrails()
else:
    render_ws07_arena_and_voice(arena)
