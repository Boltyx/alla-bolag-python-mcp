# How Dependencies Work - Explained

## Quick Answer

**If you're using Docker:** You DON'T need to install anything on your machine. Dependencies are installed INSIDE the Docker container.

**If you're developing locally:** Use a virtual environment and install dependencies there.

## Detailed Explanation

### Docker Workflow

1. **Build the image** (`docker-compose build`):
   - Docker reads the Dockerfile
   - Creates a container with Python 3.12
   - Installs all dependencies INSIDE the container using `uv pip install`
   - Dependencies are stored in the container's Python environment
   - Your host machine stays clean

2. **Run the container** (`docker-compose up`):
   - Starts the container
   - Mounts your source code as a volume (`./src:/app/src`)
   - Runs the server using Python from INSIDE the container
   - The container's Python has all dependencies installed

3. **Code changes**:
   - You edit files on your host machine
   - Changes are immediately visible in the container (volume mount)
   - No rebuild needed!

4. **Dependency changes**:
   - Update `pyproject.toml` with new dependencies
   - Rebuild: `docker-compose build`
   - Dependencies are installed in the container again

### Local Development Workflow

If you want to run the code outside Docker (for testing/debugging):

1. **Create virtual environment** (isolates dependencies):
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. **Install dependencies** (installs in virtual environment):
   ```bash
   pip install -e .
   ```

3. **Run the server**:
   ```bash
   python -m alla_bolag_mcp.server
   ```

4. **Deactivate when done**:
   ```bash
   deactivate
   ```

## Why This Setup?

- **Docker**: Isolated environment, no conflicts with system Python
- **Volume mounting**: Code changes without rebuild
- **Virtual environment (local)**: Keeps your system Python clean

## Summary

| Scenario | Install Dependencies? | Where? |
|----------|----------------------|--------|
| Using Docker | ❌ No | Container installs them |
| Local development | ✅ Yes | Virtual environment |
| Production | ❌ No | Container installs them |

**For your use case (hosting + sharing with friend):** Use Docker. No local installation needed!

