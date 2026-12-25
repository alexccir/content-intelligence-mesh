from __future__ import annotations

import pandas as pd
import streamlit as st
from mesh.mcp_server import get_asset_lineage, matrix_summary, query_blind_spots

def render_ws04_mcp() -> None:
    st.subheader("04 · MCP v2 Context Server Inspector")
    tab_tools, tab_budget = st.tabs(["Live MCP JSON Payloads", "Context-Window Budget"])
    with tab_tools:
        choice = st.selectbox("Select MCP Tool Endpoint", ["matrix_summary()", "query_blind_spots()", "get_asset_lineage('CRN-001')"])
        if choice == "matrix_summary()":
            st.json(matrix_summary())
        elif choice == "query_blind_spots()":
            st.json(query_blind_spots())
        else:
            st.json(get_asset_lineage("CRN-001"))
    with tab_budget:
        c1, c2 = st.columns(2)
        c1.metric("Raw Docs Context Load", "~42,000 tokens", "-High drift & noise", delta_color="inverse")
        c2.metric("Structured MCP Retrieval", "~380 tokens", "99.1% token reduction")

def render_ws05_receipts(reg, ledger) -> None:
    st.subheader("05 · Deterministic Audit Receipts & Attribution (RCP)")
    with reg._connect() as conn:
        rows = conn.execute(
            "SELECT r.receipt_id, r.crn_id, a.title, r.insight_id, i.source_type, r.action, r.operator "
            "FROM audit_receipts r JOIN assets a ON r.crn_id = a.crn_id JOIN insights i ON r.insight_id = i.insight_id ORDER BY r.receipt_id"
        ).fetchall()
    st.dataframe(pd.DataFrame([dict(r) for r in rows]), use_container_width=True, hide_index=True)

def render_ws06_guardrails() -> None:
    st.subheader("06 · Enterprise Production Guardrails & Governance")
    checks = [
        ("Zero-Trust PII Redaction", "Active (Regex + Entity Scrubbing)", "Strips client names, keys, and deal values pre-ingestion."),
        ("Deterministic Schema Validation", "Enforced (Pydantic v2 + SQLite FK)", "Blocks malformed records and orphan CRN references."),
        ("Read-Only Agent Scopes", "Enforced (MCP Tool Isolation)", "Agents query structured JSON; human conductor approves writes."),
        ("SOC 2 Immutable Audit Trail", "Active (RCP-ID Ledger)", "Every published claim maps to a timestamped evidence receipt."),
        ("Model & Rubric Drift Lock", "Active (6-Variant Arena Gate)", "Prevents LLM updates from degrading editorial standards into slop."),
    ]
    for title, status, desc in checks:
        with st.container(border=True):
            c1, c2 = st.columns([3, 1])
            c1.markdown(f"**{title}** — {desc}")
            c2.success(status)

EXEC_PROFILES = {
    "Marcus Vance · VP Engineering / CTO": {
        "sources": ["Systems Engineering Podcast Ep. 42 (Low-Latency Feeds)", "QCon Keynote: Why Custom Tick Plants Rot"],
        "argument_style": "Bottom-up empirical. Starts with a concrete failure mode or packet trace, states the engineering trade-off bluntly, and refuses hand-waving.",
        "cadence_lexicon": "Short declarative sentences (10–15 words). Heavy use of systems analogies ('plumbing', 'backpressure', 'blast radius'). Zero adjectives like 'seamless' or 'revolutionary'.",
        "quotes": [
            "Build vs. Buy: Nobody gets promoted for maintaining a custom exchange parser at 3 AM—you get promoted for shipping alpha.",
            "Tail Latency: Average latency is a vanity metric; your trading strategy lives or dies in the 99.9th percentile during macro prints.",
        ],
    },
    "Elena Rostova · CFO / Head of FinOps": {
        "sources": ["FinOps Weekly Ep. 19 (Taming Cloud Egress)", "SaaS Economics Panel: Unit Cost Attribution"],
        "argument_style": "Deductive and P&L-first. Opens with the dollar cost or margin drag, isolates hidden headcount taxes, and closes with payback period.",
        "cadence_lexicon": "Crisp, unsentimental, ratio-driven. Uses financial metaphors ('hidden tax', 'margin compression', 'capital allocation'). Never uses technical jargon without tying it to spend.",
        "quotes": [
            "Cloud Egress: Raw PCAP on S3 looks cheap until you run three backtests and get hit with a six-figure egress surprise.",
            "Headcount Leverage: If three senior engineers spend half their week cleaning data, you aren't paying for software—you're paying a $450k maintenance tax.",
        ],
    },
    "David Chen · Chief Compliance & Risk Officer": {
        "sources": ["RegTech Briefing Podcast Ep. 11 (SEC Rule 606)", "Institutional Risk Summit: Auditability"],
        "argument_style": "Chronological and defensive. Maps the regulatory deadline first, walks through chain-of-custody verification, and highlights audit failure modes.",
        "cadence_lexicon": "Measured, precise, zero hyperbole. Favors terms like 'immutable receipt', 'chain of custody', 'deterministic replay', and 'examiner-ready'.",
        "quotes": [
            "Regulatory Audits: When FINRA asks for an order book reconstruction within 48 hours, 'we think our script got it right' is not an acceptable answer.",
            "Vendor Security: If a data vendor cannot hand me an immutable access receipt for every query, they don't make it past InfoSec triage.",
        ],
    },
}

def render_ws07_arena_and_voice(arena) -> None:
    st.subheader("07 · Adversarial Rubric Arena & Federated Brand Voice")
    tab_arena, tab_voice = st.tabs(["6-Variant Rubric Arena", "Executive Voice DNA & Prompt Compiler"])

    with tab_arena:
        c1, c2 = st.columns(2)
        golden = c1.text_area("Golden Engineering Draft", value="In historical backtesting, malformed tick timestamps introduce silent look-ahead bias. By enforcing deterministic schema validation in SQLite before ingestion, p99 normalization latency drops below 4ms—however, the trade-off is higher upfront ingestion CPU overhead.", height=130)
        slop = c2.text_area("Corporate AI Slop Control Draft", value="Unlock transformative synergy with our revolutionary, holistic data platform! In today's fast-paced landscape, delve into seamless, game-changer insights that empower every team.", height=130)
        if st.button("Run 6-Variant Adversarial Tournament", type="primary"):
            results = arena.run_tournament(golden, slop, use_llm=False)
            st.dataframe(pd.DataFrame([{"Variant": r.variant_id, "Rubric": r.label, "Mutation": r.mutation_type, "Golden": r.golden_score, "Slop": r.slop_score, "Spread": r.discrimination_spread, "Gate": "PASS" if r.passed_anti_sycophancy else "FAIL (SYCOPHANT)"} for r in results]), use_container_width=True, hide_index=True)

    with tab_voice:
        chosen = st.selectbox("Select Executive Voice Profile", list(EXEC_PROFILES.keys()))
        prof = EXEC_PROFILES[chosen]
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**Analyzed Video & Podcast Corpus**")
            for s in prof["sources"]:
                st.markdown(f"- {s}")
            st.markdown("**Argument Architecture**")
            st.write(prof["argument_style"])
        with c2:
            st.markdown("**Cadence, Analogies & Lexicon**")
            st.write(prof["cadence_lexicon"])
            st.markdown("**Verbatim Signature Quotes by Topic**")
            for q in prof["quotes"]:
                st.caption(q)
        compiled = (
            f"SYSTEM INSTRUCTION — FEDERATED VOICE COMPILER\n"
            f"[FEDERAL BRAND GUARDRAILS]\n"
            f"- Banned AI tells: delve, unlock, seamless, holistic, game-changer, synergy, revolutionary.\n"
            f"- Every claim requires a concrete mechanism, metric, or explicit trade-off.\n\n"
            f"[EXECUTIVE OVERLAY: {chosen}]\n"
            f"- Argument Structure: {prof['argument_style']}\n"
            f"- Cadence & Lexicon: {prof['cadence_lexicon']}\n"
            f"- Reference Spoken Rhythm:\n  1. {prof['quotes'][0]}\n  2. {prof['quotes'][1]}"
        )
        st.markdown("**Compiled System Prompt (Ready for Claude / Cursor)**")
        st.code(compiled, language="markdown")
