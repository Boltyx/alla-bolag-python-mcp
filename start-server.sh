#!/bin/bash
# Startup script for Alla Bolag MCP Server

set -e

# Get configuration from environment variables
FASTMCP_HOST="${FASTMCP_HOST:-0.0.0.0}"
FASTMCP_PORT="${FASTMCP_PORT:-8003}"
FASTMCP_PATH="${FASTMCP_PATH:-/sse}"

echo "Starting Alla Bolag MCP Server..."
echo "Host: ${FASTMCP_HOST}"
echo "Port: ${FASTMCP_PORT}"
echo "Path: ${FASTMCP_PATH}"

# Run the server
python -m alla_bolag_mcp.server

