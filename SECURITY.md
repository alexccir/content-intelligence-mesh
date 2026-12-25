# Stage 6: Enterprise Production Hardening & Governance Roadmap

> **"Vibe coding a local prototype takes a weekend. Shipping compliant, zero-trust enterprise infrastructure takes engineering discipline."**

`content-intelligence-mesh` is intentionally architected as a **local-first, zero-bloat reference implementation** (Python + SQLite + MCP v2) so any strategist or engineer can clone and run it in 60 seconds with zero cloud spend.

When deploying this architecture inside a regulated enterprise environment (fintech, capital markets, healthcare, or multi-tenant B2B SaaS), the following **five production hardening gates** define the exact handoff boundary between Content Engineering prototypes and Production Infrastructure Engineering:

---

### 1. Pre-Ingestion PII & Secret Sanitization (Zero-Trust Boundary)
* **Local Prototype State:** Raw transcripts and notes are ingested directly into local SQLite (`data/mesh.db`).
* **Enterprise Hardening:** Route all inbound sales calls, support tickets, and RFCs through a deterministic redaction pipeline (e.g., Microsoft Presidio + regex secret scanners) **before** persistence or LLM extraction—stripping customer names, account IDs, API keys, and deal values.

### 2. Multi-Tenant Persistence, Encryption & RBAC
* **Local Prototype State:** Single-file SQLite database on local disk.
* **Enterprise Hardening:**
  * Migrate `ContentRegistry` to managed **PostgreSQL** with TLS 1.3 in transit and AES-256 encryption at rest.
  * Enforce **Row-Level Security (RLS)** and SSO/OIDC Role-Based Access Control (`Viewer`, `Editor`, `Conductor_Admin`) so sensitive win/loss signals remain scoped to authorized teams.

### 3. Least-Privilege MCP Server Scopes & Write Gates
* **Local Prototype State:** Local `MCPServer` exposes both read tools (`matrix_summary`, `query_blind_spots`) and write tools (`create_content_asset`).
* **Enterprise Hardening:**
  * Bind external AI agents (Claude, Cursor, internal Slack bots) to **read-only MCP scopes** by default.
  * Require cryptographic human-in-the-loop approval tokens (`operator` verification) before any external publishing webhook or CRM write executes.

### 4. SOC 2 Type II Immutable Audit Lineage (`receipts.py`)
* **Local Prototype State:** `ReceiptLedger` records `RCP-xxx` rows linking every `CRN-xxx` content asset back to its originating `INS-xxx` customer signal.
* **Enterprise Hardening:** Stream `audit_receipts` to an append-only, WORM-compliant log sink (e.g., AWS CloudTrail / immutable SIEM) with SHA-256 payload hashes so compliance teams can verify claim provenance during SOC 2 or regulatory audits.

### 5. Model Pinning & Anti-Sycophancy Drift Protection (`arena.py`)
* **Local Prototype State:** `AdversarialRubricArena` battles 6 rubric variants (`baseline`, `strict`, and `sabotaged`) against golden vs. slop control drafts.
* **Enterprise Hardening:** Pin exact model snapshot versions in CI/CD and run `arena.py` as an automated **pre-deploy regression gate**—blocking prompt or model updates if discrimination spread drops or sycophancy scores rise above threshold.
