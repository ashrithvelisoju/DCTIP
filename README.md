# DCTIP -- Decentralized Cybersecurity Threat Intelligence Platform

## Abstract

DCTIP is a full-stack cybersecurity platform that enables **real-time, privacy-preserving collaborative threat intelligence** across organizations without compromising data sovereignty. It integrates three core technologies:

- **Federated Learning (FL)** -- Organizations collaboratively train threat detection models by sharing only model gradients, never raw data. Differential privacy and simulated secure aggregation protect each participant's contributions.
- **Blockchain-Backed Audit Ledger** -- Every model update, intelligence share, response action, and playbook execution is recorded in an immutable SHA-256 hash chain with full integrity verification.
- **Autonomous AI-Driven Response Engine** -- A confidence-tiered response system (Tier 1: alert, Tier 2: isolate, Tier 3: auto-block) with configurable incident response playbooks executes automated actions and logs every decision to the audit ledger.

The platform is designed for sectors with strict data privacy requirements -- healthcare (HIPAA), finance (SOC 2), government (GDPR), education, e-commerce, and manufacturing -- and supports compliance tracking for GDPR, HIPAA, SOC 2, ISO 27001, and CCPA.

---

## Key Features

### Core Platform

| Feature | Description |
|---|---|
| **Threat Ingestion & Detection** | Ingest threat telemetry from edge nodes, score risks using severity/event-type weighted models, auto-map to MITRE ATT&CK techniques |
| **Federated Learning** | Node registration, round orchestration, FedAvg simulation with differential privacy (tunable epsilon/delta), gradient clipping, secure aggregation, model versioning |
| **Blockchain Audit Ledger** | Append-only SHA-256 hash chain, per-block and full-chain integrity verification, immutable records for all critical actions |
| **Autonomous Response Engine** | 3-tier confidence-based response (80-90%/90-95%/95%+), policy-driven actions (block IP, quarantine, escalate, notify, rate limit), dry-run mode |
| **Incident Response Playbooks** | Ordered-step playbook definitions (IF threat_type AND confidence THEN steps...), full execution engine, ledger-audited runs |
| **Edge Computing** | Edge node registration with heartbeat monitoring (CPU/memory), local threat detection simulation, auto-forwarding to central |

### Intelligence & Collaboration

| Feature | Description |
|---|---|
| **Collaborative Intelligence Sharing** | Cross-org threat intel sharing with upvotes, discussion threads, every share audited to ledger |
| **Threat Intelligence Feeds** | External feed management (STIX/TAXII/CSV/MISP), feed sync with IOC generation, manual IOC creation |
| **MITRE ATT&CK Mapping** | Auto-maps 10 threat types to tactics/techniques (T1486, T1566, T1110, T1498, etc.) on ingest |
| **Threat Heatmap** | Aggregated counts by event type and severity for visual heatmap rendering |

### Operations & Compliance

| Feature | Description |
|---|---|
| **Compliance Dashboard** | Per-framework tracking (GDPR/HIPAA/SOC2/ISO27001/CCPA), requirement status cycling, compliance events log, percentage summaries |
| **Notification Channels** | Email, Slack, PagerDuty, webhook channel configuration with severity filtering, auto-dispatch on alerts, test functionality |
| **System Health Monitoring** | Aggregated health metrics (uptime, DB status, all entity counts, active model version), auto-refreshing dashboard |
| **Privacy Settings** | Differential privacy tuning (epsilon, delta, noise multiplier, gradient clipping), secure aggregation toggle, privacy-accuracy trade-off visualization |
| **Role-Based Auth** | User registration with roles (analyst/admin/ciso), HMAC-based token authentication |
| **Executive Dashboard** | Board-level KPIs: MTTD, MTTR, prevention rate, threat distribution charts, MITRE ATT&CK coverage, compliance status |
| **Node Reputation & Incentives** | Per-node reputation scores updated after each FL round, contribution points, rounds participated tracking |

---

## System Architecture

```
                    ┌─────────────────────────────────────────────┐
                    │              React Dashboard                │
                    │  Overview | Executive | Threats | Incidents │
                    │  Federated | Response | Ledger | Alerts     │
                    │  Edge | Collaboration | Feeds | Compliance  │
                    │  System Health | Settings                   │
                    └────────────────────┬────────────────────────┘
                                         │ REST API (Vite proxy)
                    ┌────────────────────▼────────────────────────┐
                    │            FastAPI Backend (v0.3)           │
                    │                                             │
                    │  ┌──────────┐  ┌──────────┐  ┌──────────┐  │
                    │  │ Threats  │  │ Feder-   │  │ Response │  │
                    │  │ Ingest & │  │ ated     │  │ Engine & │  │
                    │  │ MITRE    │  │ Learning │  │ Playbooks│  │
                    │  │ Mapping  │  │ + Privacy│  │ + Tiers  │  │
                    │  └────┬─────┘  └────┬─────┘  └────┬─────┘  │
                    │       │             │             │         │
                    │  ┌────▼─────────────▼─────────────▼─────┐  │
                    │  │        Blockchain Audit Ledger        │  │
                    │  │   SHA-256 hash chain (append-only)    │  │
                    │  └──────────────────────────────────────┘  │
                    │                                             │
                    │  ┌──────────┐  ┌──────────┐  ┌──────────┐  │
                    │  │ Edge     │  │ Collab   │  │ Compli-  │  │
                    │  │ Computing│  │ Intel    │  │ ance     │  │
                    │  │ Nodes    │  │ Sharing  │  │ Tracking │  │
                    │  └──────────┘  └──────────┘  └──────────┘  │
                    │                                             │
                    │  ┌──────────┐  ┌──────────┐  ┌──────────┐  │
                    │  │ Notifi-  │  │ Threat   │  │ Auth &   │  │
                    │  │ cations  │  │ Feeds &  │  │ User     │  │
                    │  │ Channels │  │ IOCs     │  │ Mgmt     │  │
                    │  └──────────┘  └──────────┘  └──────────┘  │
                    └────────────────────┬────────────────────────┘
                                         │
                    ┌────────────────────▼────────────────────────┐
                    │          SQLite (async via aiosqlite)       │
                    │          24 ORM models, 21 tables           │
                    └─────────────────────────────────────────────┘
```

### Data Flow

```
Edge Agents ──► POST /threats/ingest
                    │
                    ├─► Risk scoring (severity + event-type weights)
                    ├─► MITRE ATT&CK auto-mapping
                    ├─► Incident + Alert creation
                    ├─► Response engine evaluation (tier-based)
                    │       ├─► Policy matching
                    │       ├─► Action execution (or dry-run)
                    │       └─► Ledger audit event
                    └─► Notification dispatch (enabled channels)
```

---

## Tech Stack

### Backend

| Technology | Version | Purpose |
|---|---|---|
| Python | 3.12 | Runtime |
| FastAPI | 0.115.6 | REST API framework |
| SQLAlchemy | 2.0.36 | Async ORM |
| aiosqlite | 0.20.0 | Async SQLite driver |
| Pydantic | 2.10.4 | Request/response validation |
| NumPy | 2.2.1 | Federated learning simulation |
| scikit-learn | 1.6.1 | ML utilities |
| Uvicorn | 0.34.0 | ASGI server |

### Frontend

| Technology | Version | Purpose |
|---|---|---|
| React | 19.2 | UI framework |
| Vite | 8.0 | Build tool and dev server |
| Tailwind CSS | 4.2 | Utility-first styling |
| Recharts | 3.8 | Charts and data visualization |
| React Router | 7.13 | Client-side routing |
| Lucide React | 0.577 | Icon library |

---

## Project Structure

```
DCTIP/
├── backend/
│   ├── app/
│   │   ├── api/              # 14 route modules (78 endpoints)
│   │   │   ├── alerts.py
│   │   │   ├── auth.py
│   │   │   ├── collaboration.py
│   │   │   ├── compliance.py
│   │   │   ├── edge.py
│   │   │   ├── federated.py
│   │   │   ├── health.py
│   │   │   ├── incidents.py
│   │   │   ├── ledger.py
│   │   │   ├── notifications.py
│   │   │   ├── responses.py
│   │   │   ├── system.py
│   │   │   ├── threat_feeds.py
│   │   │   └── threats.py
│   │   ├── core/             # Config, database, security
│   │   ├── models/           # 11 model files, 24 ORM models
│   │   ├── schemas/          # 12 Pydantic schema files
│   │   └── services/         # 12 service modules
│   ├── tests/                # 17 test files, 54 tests
│   ├── requirements.txt
│   └── pytest.ini
├── frontend/
│   ├── src/
│   │   ├── api/client.js     # API client (all 78 endpoints)
│   │   ├── components/       # 5 shared components
│   │   ├── layouts/          # Dashboard layout with sidebar
│   │   └── pages/            # 15 page components
│   ├── package.json
│   └── vite.config.js
├── infra/                    # Docker Compose, Dockerfiles, nginx
├── docs/                     # Architecture and API documentation
└── README.md
```

---

## Getting Started

### Prerequisites

- **Python 3.11+** (3.12 recommended)
- **Node.js 18+**
- **Git**

### Backend Setup

```bash
cd backend

# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Start the API server
uvicorn app.main:app --reload
```

The API server starts at **http://localhost:8000**. Interactive API docs are at **http://localhost:8000/docs**.

Default API key for development: `dctip-dev-key-2026` (set in `.env`, passed via `X-API-Key` header).

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start the dev server
npm run dev
```

The dashboard is served at **http://localhost:5173** with a proxy to the backend API.

### Running Tests

```bash
cd backend

# Run all 54 tests
python -m pytest tests/ -v
```

Tests cover: health, auth, threats, incidents, federated learning, ledger verification, response policies, tiers, playbooks, alerts, edge computing, collaboration, threat feeds, notifications, compliance, MITRE mapping, heatmap aggregation, privacy settings, and a full end-to-end flow.

### Docker (Optional)

```bash
cd infra
docker-compose up --build
```

Backend on port 8000, frontend on port 5173.

---

## API Overview

The backend exposes **78 REST API endpoints** across 14 route groups. All endpoints (except `/health` and `/api/v1/auth/*`) require the `X-API-Key` header.

| Group | Prefix | Endpoints | Key Operations |
|---|---|---|---|
| Health | `/health` | 1 | Liveness check |
| Auth | `/api/v1/auth` | 4 | Register, login, list users |
| Threats | `/api/v1/threats` | 5 | Ingest, list, heatmap, MITRE summary |
| Incidents | `/api/v1/incidents` | 3 | List, detail, update status |
| Federated Learning | `/api/v1/fl` | 10 | Nodes, rounds, models, privacy settings |
| Ledger | `/api/v1/ledger` | 4 | Events, chain/event verification |
| Response Engine | `/api/v1/responses` | 15 | Policies, tiers, playbooks, actions, executions |
| Alerts | `/api/v1/alerts` | 2 | List, acknowledge |
| Edge Computing | `/api/v1/edge` | 6 | Nodes, heartbeat, detections |
| Collaboration | `/api/v1/collaboration` | 6 | Intel shares, upvotes, discussions |
| Threat Feeds | `/api/v1/feeds` | 6 | Feeds, sync, IOCs |
| System Health | `/api/v1/system` | 1 | Aggregated system metrics |
| Notifications | `/api/v1/notifications` | 6 | Channels, test, delivery logs |
| Compliance | `/api/v1/compliance` | 8 | Policies, events, per-framework summary |

Full endpoint documentation is auto-generated at `/docs` (Swagger UI) when the server is running.

---

## Dashboard Pages

The React dashboard provides **15 pages** accessible via a persistent sidebar:

| Page | Route | Description |
|---|---|---|
| Overview | `/` | Platform summary cards, model accuracy chart, recent threats, threat heatmap |
| Executive | `/executive` | Board-level KPIs (MTTD, MTTR, prevention rate), threat/severity distribution charts, MITRE coverage, compliance status |
| Threats | `/threats` | Threat ingest form, filterable threats table with MITRE tags |
| Incidents | `/incidents` | Incidents table with click-through to detail view |
| Incident Detail | `/incidents/:id` | Full response timeline, risk score, MITRE mapping, ledger proof, action cards |
| Federated Learning | `/federated` | Node registration, training round trigger, accuracy/loss charts, reputation and contribution tracking |
| Response Engine | `/responses` | Policy CRUD with edit/delete, tier configuration, playbook management, executed actions |
| Audit Ledger | `/ledger` | Chain integrity verification, ledger events table with hash display |
| Alerts | `/alerts` | Alert table with click-to-acknowledge |
| Edge Computing | `/edge` | Edge node registration, heartbeat metrics, edge detections |
| Collaboration | `/collaboration` | Intel sharing with upvotes, threaded discussions |
| Threat Feeds | `/feeds` | Feed management with sync, IOC table |
| Compliance | `/compliance` | Per-framework progress bars, requirement tracking, compliance events |
| System Health | `/health` | Auto-refreshing health dashboard (5s interval), DB status, entity counts |
| Settings | `/settings` | Differential privacy tuning with epsilon-accuracy chart, FL privacy controls, notification channel management |

---

## Testing

The project includes **54 automated tests** covering all major subsystems:

| Test File | Tests | Coverage |
|---|---|---|
| `test_health.py` | 1 | Health endpoint |
| `test_auth.py` | 4 | Registration, login, duplicates, user listing |
| `test_threats.py` | 4 | Ingest, list, 404, auth requirement |
| `test_alerts.py` | 2 | Alert creation on ingest, acknowledgement |
| `test_federated.py` | 3 | Node registration, round execution, model listing |
| `test_ledger.py` | 3 | Ledger events on round, chain verification, single event verification |
| `test_responses.py` | 3 | Policy creation, policy-triggered action on ingest, dry-run |
| `test_tiers.py` | 3 | Default tier creation, tier update, tiered response on ingest |
| `test_playbooks.py` | 3 | Playbook CRUD, execution with ledger audit, delete |
| `test_edge.py` | 3 | Edge node creation, heartbeat, edge detection |
| `test_collaboration.py` | 2 | Intel share with discussion, listing |
| `test_feeds.py` | 3 | Feed creation and sync, IOC creation, IOC listing |
| `test_notifications.py` | 4 | Channel CRUD, test notification, logs, delete |
| `test_compliance.py` | 4 | Policy CRUD, summary calculation, events, policy update |
| `test_privacy.py` | 4 | Default settings, update, node reputation after round, policy edit/delete |
| `test_mitre_heatmap.py` | 5 | Auto-mapping (ransomware, phishing), summary endpoint, heatmap, unknown type |
| `test_system.py` | 1 | System health metrics |
| `test_e2e_flow.py` | 1 | Full flow: register nodes, train, create policies, ingest, verify response + ledger |

---

## License

Proprietary -- all rights reserved.
