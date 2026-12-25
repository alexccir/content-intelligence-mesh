from __future__ import annotations

import pandas as pd
import streamlit as st
from mesh.models import AssetStatus, BuyerEmotion, BuyerTrigger, BuyingPersona, ContentAsset, UseCase

def render_ws01_registry(reg, ledger) -> None:
    st.subheader("01 · CRN Registry & Production Pipeline")
    tab_pipe, tab_new = st.tabs(["Asset Pipeline & Repurpose", "Mint New CRN Asset"])

    with tab_pipe:
        c1, c2, c3 = st.columns([2, 2, 1])
        persona_f = c1.selectbox("Filter Persona", ["All"] + [p.value for p in BuyingPersona])
        emotion_f = c2.selectbox("Filter Buyer Emotion", ["All"] + [e.value for e in BuyerEmotion])
        view_mode = c3.radio("View", ["Kanban", "Table"], horizontal=True)

        assets = reg.list_assets()
        if persona_f != "All":
            assets = [a for a in assets if a.persona.value == persona_f]
        if emotion_f != "All":
            assets = [a for a in assets if a.buyer_emotion.value == emotion_f]

        if view_mode == "Kanban":
            cols = st.columns(4)
            for idx, status in enumerate(AssetStatus):
                items = [a for a in assets if a.status == status]
                with cols[idx]:
                    st.markdown(f"**{status.value.upper()} ({len(items)})**")
                    for a in items:
                        st.markdown(
                            f"<div class='kanban-card'><b>{a.crn_id}</b> · <small>{a.persona.value}</small><br/>"
                            f"{a.title}<br/><small style='color:#8B949E'>{a.buyer_emotion.value}</small></div>",
                            unsafe_allow_html=True,
                        )
        else:
            df = pd.DataFrame([
                {
                    "CRN": a.crn_id, "Status": a.status.value, "Title": a.title,
                    "Use Case": a.use_case.value, "Trigger": a.buyer_trigger.value,
                    "Persona": a.persona.value, "Emotion": a.buyer_emotion.value,
                }
                for a in assets
            ])
            st.dataframe(df, use_container_width=True, hide_index=True)

        st.divider()
        st.markdown("#### Repurpose & Lineage Inspector")
        if assets:
            selected_id = st.selectbox("Select CRN Asset to Repurpose", [f"{a.crn_id} — {a.title}" for a in assets])
            crn_id = selected_id.split(" — ")[0]
            chosen = reg.get_asset(crn_id)
            if chosen:
                st.info(f"**Repurpose Brief ({chosen.crn_id}):** {chosen.summary or 'No summary yet.'}")
                slack_msg = (
                    f"*{chosen.crn_id}: {chosen.title}* (`{chosen.status.value}`)\n"
                    f"• *Target:* {chosen.persona.value} ({chosen.buyer_emotion.value})\n"
                    f"• *Summary & Hook:* {chosen.summary}"
                )
                st.code(slack_msg, language="markdown")

    with tab_new:
        with st.form("new_crn_form"):
            title = st.text_input("Asset Title")
            summary = st.text_area("Repurpose Summary & Proof Hook")
            c1, c2 = st.columns(2)
            atype = c1.selectbox("Asset Type", ["technical_deep_dive", "architecture_guide", "benchmark_report", "compliance_brief", "executive_brief"])
            status = c2.selectbox("Initial Status", [s.value for s in AssetStatus])
            uc = c1.selectbox("Use Case", [u.value for u in UseCase])
            bt = c2.selectbox("Buyer Trigger", [b.value for b in BuyerTrigger])
            pe = c1.selectbox("Buying Persona", [p.value for p in BuyingPersona])
            em = c2.selectbox("Buyer Emotion", [e.value for e in BuyerEmotion])
            if st.form_submit_button("Create Atomic CRN Asset") and title:
                created = reg.create_asset(
                    ContentAsset(
                        title=title, summary=summary, asset_type=atype,
                        use_case=UseCase(uc), buyer_trigger=BuyerTrigger(bt),
                        persona=BuyingPersona(pe), buyer_emotion=BuyerEmotion(em),
                        status=AssetStatus(status),
                    )
                )
                st.success(f"Minted {created.crn_id}: {created.title}")
                st.rerun()

def render_ws02_signals(reg, ingestor) -> None:
    st.subheader("02 · Customer Signal Ingestion (INS)")
    tab_extract, tab_vault = st.tabs(["Live Signal Extractor", "Customer Signal Vault (INS-001+)"])

    with tab_extract:
        with st.form("ingest_form"):
            src = st.selectbox("Signal Source", ["sales_call", "support_ticket", "eng_rfc", "win_loss_interview"])
            raw = st.text_area("Paste Raw Customer Quote or Engineering Note", height=110)
            if st.form_submit_button("Extract & Register INS Record") and raw.strip():
                rec = ingestor.ingest_from_text(raw.strip(), source_type=src)
                st.success(f"Registered {rec.insight_id} -> {rec.use_case.value} x {rec.buyer_trigger.value}")
                st.rerun()

    with tab_vault:
        with reg._connect() as conn:
            rows = conn.execute("SELECT * FROM insights ORDER BY insight_id DESC").fetchall()
        df = pd.DataFrame([dict(r) for r in rows])
        st.dataframe(df, use_container_width=True, hide_index=True)

def render_ws03_matrix(reg, matrix, ledger) -> None:
    st.subheader("03 · 60-Angle Buyer Matrix & Blind-Spot Radar")
    tab_grid, tab_blind = st.tabs(["4 x 15 Coverage Matrix", "High-Priority Blind Spots"])

    with tab_grid:
        cells = matrix.build_grid()
        rows = []
        triggers = [b.value for b in BuyerTrigger]
        use_cases = [u.value for u in UseCase]
        lookup = {(c.use_case.value, c.buyer_trigger.value): c for c in cells}

        for bt in triggers:
            row = {"Buyer Trigger": bt}
            for uc in use_cases:
                cell = lookup[(uc, bt)]
                if cell.is_blind_spot:
                    row[uc] = f"BLIND SPOT ({cell.insight_count} sig)"
                elif cell.asset_count > 0:
                    row[uc] = f"COVERED ({cell.asset_count} CRN)"
                else:
                    row[uc] = "—"
            rows.append(row)

        st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    with tab_blind:
        spots = matrix.blind_spots()
        if not spots:
            st.success("Zero uncovered blind spots! Every customer signal has mapped content.")
        for idx, spot in enumerate(spots):
            with st.container(border=True):
                c1, c2 = st.columns([3, 1])
                c1.markdown(
                    f"**{spot.use_case.value} × {spot.buyer_trigger.value}** "
                    f"({spot.insight_count} unaddressed signal)"
                )
                if c2.button("Promote to CRN Draft", key=f"promote_{idx}"):
                    new_asset = reg.create_asset(
                        ContentAsset(
                            title=f"Solving {spot.buyer_trigger.value.replace('_', ' ').title()} in {spot.use_case.value.replace('_', ' ').title()}",
                            summary="Auto-promoted from 60-Angle Matrix Blind-Spot Radar. Ready for SME discovery.",
                            asset_type="technical_deep_dive",
                            use_case=spot.use_case,
                            buyer_trigger=spot.buyer_trigger,
                            status=AssetStatus.DRAFTING,
                        )
                    )
                    st.success(f"Created {new_asset.crn_id}!")
                    st.rerun()
