import logging
import sys

import graypy
import structlog
from opentelemetry import trace

from app.core.config import settings


def add_trace_context(logger, method_name, event_dict):
  try:
    span = trace.get_current_span()
    ctx = span.get_span_context()

    if ctx.is_valid:
      event_dict["trace_id"] = format(ctx.trace_id, "032x")
      event_dict["span_id"] = format(ctx.span_id, "016x")

  except Exception:
    pass

  return event_dict


def configure_logging():
  log_level = getattr(logging, settings.log_level, logging.INFO)

  handlers = [logging.StreamHandler(sys.stdout)]

  graylog_handler = graypy.GELFUDPHandler(
    settings.graylog_host,
    settings.graylog_port,
  )
  graylog_handler.setLevel(log_level)
  handlers.append(graylog_handler)

  logging.basicConfig(format="%(message)s", handlers=handlers, level=log_level, force=True)

  for logger_name in ("uvicorn", "uvicorn.error", "uvicorn.access"):
    log = logging.getLogger(logger_name)
    log.handlers = handlers
    log.setLevel(log_level)
    log.propagate = False  # Prevent double logging to stdout

  structlog.configure(
    processors=[
      structlog.contextvars.merge_contextvars,  # correlation context
      structlog.processors.add_log_level,
      structlog.processors.TimeStamper(fmt="iso"),
      add_trace_context,  # trace/span injection
      structlog.processors.StackInfoRenderer(),
      structlog.processors.format_exc_info,
      structlog.processors.JSONRenderer(),  # JSON output
    ],
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
  )
