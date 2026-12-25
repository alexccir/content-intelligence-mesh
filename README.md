# Content Intelligence Mesh

> **Local-first Content Engineering infrastructure: atomic `CRN` asset registry, 60-angle buyer matrix, MCP v2 context server, federated executive voice compiler, and an adversarial 6-variant rubric arena to kill AI sycophancy.**

---

## Philosophy: The Conductor, Not the Autopilot

Most AI content tooling fails for a simple reason: **AI doesn't create editorial taste, it only multiplies the judgment already in the room.**

If a team thinks editorial strategy means copying competitor listicles and stuffing keywords, LLMs just let them ship unreadable slop ten times faster—and sycophantic models will cheer them on while they do it.

This repository is built on the opposite premise:
1. **The "Unplug the AI" Litmus Test:** If you turned off every LLM, MCP server, and Python script tomorrow, a senior strategist should still be able to execute the strategy manually—at 20% of the speed, with 100% of the rigor. Automation exists so **one senior strategist can conduct the entire orchestra** across dozens of technical buyer angles without losing voice or truth.
2. **Context Over Prompting:** Pasting raw 40-page documents into an LLM context window creates hallucination and drift. Exposing structured, atomic customer signals (`INS-xxx`) and verified content lineage (`CRN-xxx`) via **Model Context Protocol (MCP v2)** cuts context load by >99% while keeping outputs grounded in real customer pain.
3. **Kill the Office Yes-Man (`arena.py`):** Default LLMs are trained to be polite, which makes them terrible editors. Instead of trusting a single prompt, `AdversarialRubricArena` mutates scoring rubrics into **6 competing variants** (baseline, strict guardrails, subtractive, and sabotaged sycophant controls) and pits them against golden vs. corporate-slop drafts.

---

## 7-Layer System Architecture

```text
  [ Raw Customer Signals ]  ──▶  02. Signal Ingestor (ingest.py) ──▶ [ INS-001..N ]
  (Sales calls, RFCs, tickets)                                            │
                                                                          ▼
  [ 4 Use Cases x 15 Triggers ] ◀── 03. 60-Angle Buyer Matrix (matrix.py) ◀┘
  + 4 Personas & 5 Emotions         (Surfaces High-Priority Blind Spots)
                                                                          │
                                                                          ▼
  [ Atomic Content Registry ]   ◀── 01. Registry & Receipts (registry.py, receipts.py)
  (CRN-001..N + RCP-001..N)               │
                                          ├──▶ 04. MCP v2 Server (mcp_server.py) ──▶ Claude / Cursor
                                          ├──▶ 06. Enterprise Hardening (SECURITY.md)
                                          └──▶ 07. Rubric Arena & Voice DNA (arena.py + dashboard.py)
```


---

## The 4-Repo Content Engineering Ecosystem

`content-intelligence-mesh` serves as the **core system of record** within a four-part, MCP-connected Content Engineering architecture designed to eliminate content waste and cross-team duplication:

```text
  01. mesh-signal-hub             ──▶  Plug-and-play MCP connectors (Gong calls, HubSpot, social
      (Evidence & Question Box)        listening) mining what prospects ask—and what they don't.
                 │
                 ▼
  02. content-intelligence-mesh   ──▶  [THIS REPO] Atomic CRN registry, 60-angle buyer matrix,
      (Core System of Record)          audit receipts, MCP v2 server & adversarial rubric arena.
                 │
                 ▼
  03. content-repurpose-foundry   ──▶  The "Christmas Dinner" 360° engine: carves flagship CRNs into
      (360° Voice & Derivatives)       LinkedIn carousels, CFO ROI briefs & battlecards via Voice DNA.
                 │
                 ▼
  04. mesh-slack-mastermind       ──▶  Company-wide Slack front door for Sales, PMM, Execs & Content
      (GTM Triage & Distribution)      to query live proof and trigger repurposing in seconds.
```

---

## The 7 Layers (1-to-1 Code & Control Room Mapping)

| Layer | Module | Purpose |
| :--- | :--- | :--- |
| **01 · Atomic Registry** | `src/mesh/registry.py`, `models.py` | Collision-free `CRN-001` content IDs, repurpose summaries, and strict Pydantic v2 schemas. |
| **02 · Signal Ingestion** | `src/mesh/ingest.py` | Extracts structured `INS-001` pain signals tagged by Persona & Buyer Emotion (Claude Haiku + offline fallback). |
| **03 · 60-Angle Matrix** | `src/mesh/matrix.py` | Maps **4 Use Cases × 15 Buyer Triggers** and flags high-priority blind spots where signals exist without content. |
| **04 · MCP v2 Server** | `src/mesh/mcp_server.py` | Exposes `matrix_summary`, `query_blind_spots`, `create_content_asset`, and `get_asset_lineage` via `MCPServer`. |
| **05 · Audit Receipts** | `src/mesh/receipts.py` | Deterministic `RCP-001` ledger proving which customer signals shaped each published asset. |
| **06 · Guardrails** | `SECURITY.md` | Enterprise production hardening roadmap: PII scrubbing, RBAC, SOC 2 audit sinks, and schema drift locks. |
| **07 · Rubric Arena & Voice** | `src/mesh/arena.py`, `dashboard.py` | 6-variant adversarial rubric tournament + Federated Executive Voice DNA prompt compiler. |

---

## Quickstart (Runs Locally in 60 Seconds)

### 1. Install
```bash
git clone git@github.com:alexccir/content-intelligence-mesh.git
cd content-intelligence-mesh
python3 -m venv .venv
source .venv/bin/activate
pip install -e .
```

### 2. Seed Demo Data & Run the CLI
```bash
# Populate SQLite with 18 customer insights, 14 CRN assets, and 4 blind spots
python -m mesh.cli seed

# Inspect matrix coverage, blind spots, and run the 6-variant Rubric Arena
python -m mesh.cli status
python -m mesh.cli blind-spots
python -m mesh.cli arena
```

### 3. Launch the 7-Workspace Streamlit Control Room
```bash
streamlit run dashboard.py
```

### 4. Run the Automated Test Suite
```bash
pytest -v
```

---

## Project Structure

```text
content-intelligence-mesh/
├── dashboard.py                 # 7-Workspace Streamlit Control Room UI
├── SECURITY.md                  # Stage 6 Enterprise Production Hardening Roadmap
├── pyproject.toml               # Dependencies (pydantic, mcp>=2, anthropic, streamlit, pytest)
├── src/mesh/
│   ├── models.py                # Pydantic schemas (CRN, INS, RCP, Personas, Buyer Emotions)
│   ├── registry.py              # SQLite persistence & atomic sequence generator
│   ├── receipts.py              # Immutable audit lineage ledger
│   ├── ingest.py                # Customer signal extraction (Claude Haiku + offline rules)
│   ├── matrix.py                # 4x15 (60-angle) buyer matrix & blind-spot engine
│   ├── mcp_server.py            # Model Context Protocol v2 server
│   ├── arena.py                 # 6-variant adversarial rubric optimization engine
│   ├── seed.py                  # Deterministic B2B market-data demo seeder
│   ├── cli.py                   # Command-line runner
│   └── ui/                      # Modular Streamlit workspace components
└── tests/                       # End-to-end pytest suite
```
