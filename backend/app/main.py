from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import (
    alerts, auth, collaboration, compliance, edge, federated, health,
    incidents, ledger, notifications, responses, system, threat_feeds, threats,
)
from app.core.config import settings
from app.core.database import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    description="Decentralized Cybersecurity Threat Intelligence Platform",
    version="0.3.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router, tags=["Health"])
app.include_router(auth.router, prefix="/api/v1", tags=["Authentication"])
app.include_router(threats.router, prefix="/api/v1", tags=["Threats"])
app.include_router(incidents.router, prefix="/api/v1", tags=["Incidents"])
app.include_router(federated.router, prefix="/api/v1", tags=["Federated Learning"])
app.include_router(ledger.router, prefix="/api/v1", tags=["Ledger"])
app.include_router(responses.router, prefix="/api/v1", tags=["Autonomous Response"])
app.include_router(alerts.router, prefix="/api/v1", tags=["Alerts"])
app.include_router(edge.router, prefix="/api/v1", tags=["Edge Computing"])
app.include_router(collaboration.router, prefix="/api/v1", tags=["Collaboration"])
app.include_router(threat_feeds.router, prefix="/api/v1", tags=["Threat Intelligence Feeds"])
app.include_router(system.router, prefix="/api/v1", tags=["System Health"])
app.include_router(notifications.router, prefix="/api/v1", tags=["Notifications"])
app.include_router(compliance.router, prefix="/api/v1", tags=["Compliance"])
