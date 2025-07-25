# Dockerfile for SQLite MCP Server
FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    sqlite3 \
    && rm -rf /var/lib/apt/lists/*

# Copy application files
COPY sqlite_mcp_server_enhanced.py ./sqlite_mcp_server.py
COPY cli.py ./
COPY tools/ ./tools/
COPY config/ ./config/
COPY examples/ ./examples/

# Create directories
RUN mkdir -p /app/databases /app/logs /app/exports

# Set environment variables
ENV PYTHONPATH=/app
ENV SQLITE_MCP_DB_DIR=/app/databases
ENV SQLITE_MCP_LOG_LEVEL=INFO

# Create non-root user
RUN groupadd -r mcp && useradd -r -g mcp mcp
RUN chown -R mcp:mcp /app
USER mcp

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import sqlite3; conn = sqlite3.connect(':memory:'); conn.close(); print('OK')" || exit 1

# Default command
CMD ["python", "sqlite_mcp_server.py", "/app/databases"]

# Expose any ports if needed (MCP typically uses stdin/stdout)
# EXPOSE 8080

# Labels for metadata
LABEL org.opencontainers.image.title="SQLite MCP Server"
LABEL org.opencontainers.image.description="Production-ready SQLite Model Context Protocol server"
LABEL org.opencontainers.image.version="1.0.0"
LABEL org.opencontainers.image.authors="SQLite MCP Team"
LABEL org.opencontainers.image.source="https://github.com/yourusername/sqlite-mcp-backup"
LABEL org.opencontainers.image.licenses="MIT"
