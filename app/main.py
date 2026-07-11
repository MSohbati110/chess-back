from contextlib import asynccontextmanager

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware
from opentelemetry import trace
from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor
from opentelemetry.instrumentation.httpx import HTTPXClientInstrumentor
from opentelemetry.instrumentation.psycopg2 import Psycopg2Instrumentor
from opentelemetry.instrumentation.redis import RedisInstrumentor
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from prometheus_fastapi_instrumentator import Instrumentator

from app.api.health import router as health
from app.core.config import settings
from app.core.logging import configure_logging
from app.middleware.request_id import RequestIDMiddleware
from app.middleware.security_headers import SecurityHeadersMiddleware

# from app.infrastructure.db.session import database
from app.infrastructure.db.session import engine, Base

# Logging
configure_logging()

# Otel
# Using the service.name and instance.id to distinguish instances in Grafana/Jaeger
resource = Resource.create({"service.name": "fastapi-otel", "instance.id": settings.web_port})

# Tracing
provider = TracerProvider(resource=resource)
processor = BatchSpanProcessor(OTLPSpanExporter(endpoint=settings.otel_exporter_otlp_endpoint, insecure=True))
provider.add_span_processor(processor)
trace.set_tracer_provider(provider)

# Instrument libraries
HTTPXClientInstrumentor().instrument()
Psycopg2Instrumentor().instrument()
RedisInstrumentor().instrument()

logger = structlog.get_logger()


@asynccontextmanager
async def lifespan(app: FastAPI):
  async with engine.begin() as conn:
    await conn.run_sync(Base.metadata.create_all)
  # await database.connect()
  # await database.execute("""
  #               CREATE TABLE IF NOT EXISTS tenant_setting (
  #                   id SERIAL PRIMARY KEY,
  #                   phone VARCHAR(25),
  #                   sms_provider VARCHAR(50),
  #                   is_active Boolean
  #               )
  #           """)
  logger.info("Application started")

  yield

  logger.info("Application shutting down")
  await engine.dispose()
  # await database.disconnect()
  processor.shutdown()


app = FastAPI(
  title=settings.app_name, version=settings.app_version, docs_url="/docs", redoc_url="/redoc", lifespan=lifespan
)


# --- Prometheus Metrics ---
Instrumentator().instrument(app).expose(app)


# Setup Middlewares
app.add_middleware(
  CORSMiddleware,
  allow_origins=settings.cors_allowed_origins,
  allow_credentials=settings.cors_allow_credentials,
  allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
  allow_headers=[
    "accept",
    "authorization",
    "content-type",
    "origin",
    "user-agent",
    "x-request-id",
  ],
)
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(RequestIDMiddleware)
if not settings.debug:
  app.add_middleware(HTTPSRedirectMiddleware)


# Setup Routers
app.include_router(health)


FastAPIInstrumentor.instrument_app(app)
