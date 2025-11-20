FROM python:3.12-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    libxml2-dev \
    libxslt-dev \
    && rm -rf /var/lib/apt/lists/*

# Install uv for faster dependency management
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Set working directory
WORKDIR /app

# Copy dependency files first (for better caching)
COPY pyproject.toml ./

# Install dependencies (but NOT the source code - that will be mounted as volume)
# Dependencies are installed in the container's Python environment
RUN --mount=type=cache,target=/root/.cache/uv \
    uv pip install --system \
    fastmcp>=2.10.1 \
    requests>=2.31.0 \
    beautifulsoup4>=4.12.0 \
    lxml>=5.0.0

# Create a non-root user
RUN useradd -m -u 1000 mcpuser && chown -R mcpuser:mcpuser /app
USER mcpuser

# Set PYTHONPATH so Python can find the mounted source code
ENV PYTHONPATH=/app/src:$PYTHONPATH

# Note: Source code will be mounted as volume at runtime
# This allows code changes without rebuilding the image
# Only rebuild when dependencies change

# Set entrypoint
ENTRYPOINT ["python", "-m", "alla_bolag_mcp.server"]

