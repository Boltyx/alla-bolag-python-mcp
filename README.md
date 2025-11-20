# Alla Bolag Python MCP Server

MCP server for Alla Bolag (Swedish company registry) with enhanced search capabilities. Built with FastMCP and SSE transport for network-based hosting.

## Features

- **List Industries**: Get all available industries (branscher) from Alla Bolag
- **Search by Name**: Search companies by name
- **Filtered Search**: Search companies by industry with optional location (county/län) filter
- **Company Details**: Get detailed information for specific companies

## Architecture

- **Framework**: FastMCP (Python)
- **Transport**: SSE (Server-Sent Events) over HTTP
- **Runtime**: Python 3.10+
- **Scraping**: BeautifulSoup4 + lxml

## Installation

### Option 1: Docker (Recommended - No Local Installation Needed)

**Dependencies are installed INSIDE the Docker container** - you don't need to install anything on your host machine!

1. Build the Docker image (installs dependencies in container):
```bash
docker-compose build
```

2. Start the server:
```bash
docker-compose up -d
```

3. View logs:
```bash
docker-compose logs -f
```

**How it works:**
- When you run `docker-compose build`, Docker builds an image
- The Dockerfile installs all Python dependencies INSIDE the container
- Your source code is mounted as a volume (so changes are reflected immediately)
- You only rebuild when dependencies change (update `pyproject.toml`)

### Option 2: Local Development (For Testing/Development)

If you want to run the code locally (outside Docker), use a virtual environment:

1. Create a virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. Install dependencies:
```bash
pip install -e .
```

Or using uv (faster):
```bash
uv pip install -e .
```

3. Run the server:
```bash
python -m alla_bolag_mcp.server
```

Or use the startup script:
```bash
./start-server.sh
```

**Note:** For production/hosting, use Docker. Local installation is only needed if you want to develop/test outside Docker.

### Docker (Recommended for Production)

The Docker setup uses **volume mounting** so code changes don't require rebuilding the image. Only rebuild when dependencies change.

1. Build the image:
```bash
docker-compose build
```

2. Start the server:
```bash
docker-compose up -d
```

3. View logs:
```bash
docker-compose logs -f
```

4. Stop the server:
```bash
docker-compose down
```

## Configuration

Set via environment variables:

- `FASTMCP_HOST` (default: `0.0.0.0`)
- `FASTMCP_PORT` (default: `8003`)
- `FASTMCP_PATH` (default: `/sse`)

## MCP Client Configuration

Add to your MCP client configuration (e.g., `~/.cursor/mcp.json`):

```json
{
  "mcpServers": {
    "alla-bolag": {
      "url": "http://localhost:8003/sse"
    }
  }
}
```

For remote access:
```json
{
  "mcpServers": {
    "alla-bolag": {
      "url": "http://YOUR_SERVER_IP:8003/sse"
    }
  }
}
```

## Available Tools

### `list-industries`
Get all available industries from Alla Bolag.

### `search-companies-by-name`
Search companies by name.

**Parameters:**
- `name` (required): Company name to search for

### `search-companies-filtered`
Search companies by industry with optional location filter.

**Parameters:**
- `industry` (required): Industry name (must match exactly from `list-industries`)
- `location` (optional): County/län name (e.g., "Stockholm", "Västra Götaland")

### `get-company-info`
Get detailed information for a specific company.

**Parameters:**
- `link` (required): Company page path from search results

## Development

### Code Updates Without Rebuild (Docker)

The Docker setup mounts the source code as a volume, so code changes are reflected immediately. Only rebuild when:
- Dependencies change (update `pyproject.toml`)
- Dockerfile changes

To rebuild:
```bash
docker-compose build
docker-compose up -d
```

### How Dependencies Work

**In Docker:**
- Dependencies are installed **inside the container** when you build the image
- The Dockerfile runs `uv pip install` which installs packages in the container's Python environment
- You don't need to install anything on your host machine
- Source code is mounted as a volume, so code changes don't require rebuild

**For Local Development:**
- Use a virtual environment to avoid polluting your system Python
- Install dependencies with `pip install -e .` or `uv pip install -e .`
- This is only needed if you want to run the code outside Docker

### Testing

Test the server locally:
```bash
python -m alla_bolag_mcp.server
```

Then test with an MCP client or curl:
```bash
curl http://localhost:8003/sse
```

## Notes

- The scraper may need updates if Alla Bolag changes their HTML structure
- Rate limiting: Consider adding delays between requests if making many calls
- Location filter: The exact URL parameter format may need adjustment based on testing

## License

MIT

