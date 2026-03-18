# DCTIP Architecture

## High-Level Overview

DCTIP follows a modular, service-oriented architecture inside a single deployable backend. The React frontend communicates exclusively through the REST API gateway.

## Component Map

| Component | Responsibility |
|---|---|
| **Ingestion API** | Accepts threat telemetry from edge nodes and external feeds |
| **Feature Store** | Normalises and persists raw events for model consumption |
| **FL Coordinator** | Orchestrates federated learning rounds across registered nodes |
| **Local Trainer Workers** | Run model training on local data partitions and return updates |
| **Model Registry** | Versions aggregated models and tracks performance metrics |
| **Threat Scoring Service** | Scores incoming events using the latest model |
| **Autonomous Response Engine** | Applies policy rules to scored threats and executes actions |
| **Alerting Service** | Pushes real-time alerts to the dashboard and external channels |
| **Blockchain Ledger Service** | Records immutable audit events and verifies chain integrity |
| **Dashboard UI** | Operator interface for monitoring, investigation, and audit |

## Data Flow

1. **Ingest** – Edge agents POST telemetry to `/api/v1/threats/ingest`.
2. **Detect** – Events are normalised, scored by the latest FL model, and persisted as incidents.
3. **Respond** – The response engine evaluates policies; qualifying threats trigger automated actions.
4. **Audit** – Every model update, intelligence share, and response action is hashed and chained in the ledger.
5. **Monitor** – The dashboard streams alerts, incident timelines, federated round status, and ledger proofs.

## Technology Choices

- **Backend**: Python 3.11, FastAPI, SQLAlchemy (async), PostgreSQL / SQLite
- **ML**: scikit-learn, NumPy (lightweight simulation in Phase 1)
- **Blockchain**: Local hash-chain ledger simulator (swap for Hyperledger Fabric in Phase 2)
- **Frontend**: React 18, Vite, Tailwind CSS, Recharts
- **Infra**: Docker Compose for local development
