# DCTIP API Specification

Base URL: `http://localhost:8000/api/v1`

## Health

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Liveness check |

## Threats

| Method | Path | Description |
|---|---|---|
| POST | `/threats/ingest` | Submit threat telemetry events |
| GET | `/threats` | List detected threats with filters |
| GET | `/threats/{id}` | Get threat detail |

## Incidents

| Method | Path | Description |
|---|---|---|
| GET | `/incidents` | List incidents |
| GET | `/incidents/{id}` | Get incident detail with response log |
| PATCH | `/incidents/{id}` | Update incident status |

## Federated Learning

| Method | Path | Description |
|---|---|---|
| POST | `/fl/nodes/register` | Register a federated learning node |
| GET | `/fl/nodes` | List registered nodes |
| POST | `/fl/rounds/start` | Start a new training round |
| GET | `/fl/rounds` | List rounds with metrics |
| GET | `/fl/rounds/{id}` | Get round detail |
| GET | `/fl/models` | List model versions |
| GET | `/fl/models/{id}` | Get model metadata and metrics |

## Autonomous Response

| Method | Path | Description |
|---|---|---|
| GET | `/responses/policies` | List response policies |
| POST | `/responses/policies` | Create or update a policy |
| GET | `/responses/actions` | List executed actions |
| GET | `/responses/actions/{id}` | Get action detail |

## Ledger / Audit

| Method | Path | Description |
|---|---|---|
| GET | `/ledger/events` | List audit events |
| GET | `/ledger/events/{id}` | Get event detail with chain proof |
| GET | `/ledger/verify` | Verify full chain integrity |
| GET | `/ledger/verify/{id}` | Verify single event integrity |

## Alerts

| Method | Path | Description |
|---|---|---|
| GET | `/alerts` | List alerts |
| PATCH | `/alerts/{id}` | Acknowledge or dismiss alert |

## Authentication (Phase 1 – simple API key)

All endpoints require header `X-API-Key`. Default dev key is set in `.env`.
