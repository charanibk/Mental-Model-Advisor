# Makefile for Mental Model Advisor

.PHONY: install playground test run-mcp clean

# Install dependencies and sync environment
install:
	uv sync

# Run the ADK web playground
playground:
	uv run adk web app --host 127.0.0.1 --port 18081

# Run unit tests
test:
	uv run pytest tests/unit

# Run the MCP server in stdio mode standalone
run-mcp:
	uv run python app/mcp_server.py

# Clean up cached Python files
clean:
	rm -rf .pytest_cache
	find . -type d -name "__pycache__" -exec rm -r {} +
