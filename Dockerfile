# ------------------------------------------------------------
# Builder stage:
# Build Python dependency wheels here so the final image stays
# smaller and does not need compilers or dev packages.
# ------------------------------------------------------------
FROM docker.arvancloud.ir/python:3.10.12-slim AS builder

WORKDIR /build

# Debian mirror
ARG DEBIAN_MIRROR=mirror.arvancloud.ir
RUN echo 'Acquire::Check-Date "false";' > /etc/apt/apt.conf.d/99disable-date-check
RUN sed -i "s|deb.debian.org|${DEBIAN_MIRROR}|g" /etc/apt/sources.list.d/*.sources || true

# Python runtime behavior:
# - do not create .pyc files
# - send logs/output directly to stdout/stderr
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Install build-time system packages needed to compile Python dependencies.
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy Python dependency list and build wheels for all dependencies.
# Installing from wheels in the final image is usually faster and cleaner.
COPY app/requirements.txt ./requirements.txt

RUN pip install -i https://package-mirror.liara.ir/repository/pypi/simple --upgrade pip && \
    pip wheel -i https://package-mirror.liara.ir/repository/pypi/simple --no-cache-dir --wheel-dir /wheels -r requirements.txt



# ------------------------------------------------------------
# Runtime stage:
# Final production image with only the packages needed to run the application.
# ------------------------------------------------------------
FROM docker.arvancloud.ir/python:3.10.12-slim

WORKDIR /app

# Debian mirror
ARG DEBIAN_MIRROR=mirror.arvancloud.ir
RUN echo 'Acquire::Check-Date "false";' > /etc/apt/apt.conf.d/99disable-date-check
RUN sed -i "s|deb.debian.org|${DEBIAN_MIRROR}|g" /etc/apt/sources.list.d/*.sources || true

# Python runtime behavior
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# Install only runtime system libraries required by the app.
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*

# Copy prebuilt wheels from the builder stage and install them.
# This keeps the final image smaller and avoids shipping compilers.
COPY --from=builder /wheels /wheels
RUN pip install --no-cache /wheels/*

# Create a non-root user for better security.
RUN useradd --create-home --shell /bin/bash app && \
  chown -R app:app /app

USER app

# Copy application source code and make sure the non-root user owns it.
COPY --chown=app:app ./app ./app

EXPOSE 8000

# Start the app with Gunicorn + Uvicorn worker.
CMD ["uvicorn", "app.main:app", \
     "--host", "0.0.0.0", \
     "--port", "8000", \
     "--loop", "uvloop", \
     "--workers", "4"]
