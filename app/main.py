import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse

from app.config import get_settings
from app.db import Base, engine
from app.middleware.logging import StructuredLoggingMiddleware
from app import metrics
from app.routers import categories, health, items

logging.basicConfig(level=get_settings().log_level)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=get_settings().app_name,
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(StructuredLoggingMiddleware)

settings = get_settings()
api = FastAPI()
api.include_router(categories.router)
api.include_router(items.router)

app.mount(settings.api_prefix, api)
app.include_router(health.router)


@app.middleware("http")
async def count_requests(request: Request, call_next):
    response = await call_next(request)
    metrics.increment("http_requests_total")
    metrics.increment(f"http_status_{response.status_code}")
    return response


@app.get("/metrics")
def prometheus_metrics() -> PlainTextResponse:
    lines = []
    for name, value in sorted(metrics.snapshot().items()):
        lines.append(f"{name} {value}")
    body = "\n".join(lines) + "\n"
    return PlainTextResponse(body, media_type="text/plain; version=0.0.4")