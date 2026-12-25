from __future__ import annotations

import streamlit as st
from mesh.arena import AdversarialRubricArena
from mesh.ingest import SignalIngestor
from mesh.matrix import BuyerMatrix
from mesh.receipts import ReceiptLedger
from mesh.registry import ContentRegistry
from mesh.seed import seed_demo_data

DB_PATH = "data/mesh.db"

def get_services() -> tuple[ContentRegistry, BuyerMatrix, ReceiptLedger, SignalIngestor, AdversarialRubricArena]:
    reg = ContentRegistry(db_path=DB_PATH)
    if not reg.list_assets():
        seed_demo_data(db_path=DB_PATH, reset=True)
    return reg, BuyerMatrix(reg), ReceiptLedger(reg), SignalIngestor(reg), AdversarialRubricArena()

def apply_theme() -> None:
    st.markdown(
        """
        <style>
        .block-container { padding-top: 3.75rem; padding-bottom: 2rem; }
        .kpi-card {
            background: #161B22; border: 1px solid #30363D; border-radius: 8px;
            padding: 14px 18px; margin-bottom: 8px;
        }
        .kpi-label { color: #8B949E; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.05em; }
        .kpi-val { color: #F0F6FC; font-size: 1.6rem; font-weight: 700; margin-top: 2px; }
        .kanban-card {
            background: #161B22; border: 1px solid #30363D; border-left: 4px solid #2EA043;
            border-radius: 6px; padding: 10px 12px; margin-bottom: 10px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
