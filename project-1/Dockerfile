FROM python:3.13-slim

# Get uv into the image
COPY --from=ghcr.io/astral-sh/uv:0.12.15 /uv /uvx /bin/

# Set the folder everything happens in
WORKDIR /app

# Copy ONLY the dependency files
COPY pyproject.toml /app/
COPY uv.lock /app/

# Install dependencies (but not your project yet)
RUN uv sync --frozen --no-install-project

# Copy your code, tests, and the sample data
COPY src/ /app/src/
COPY tests/ /app/tests/
COPY data/ /app/data/
COPY README.md /app/

# Install your project itself
RUN uv sync --frozen

# Default command = run the pipeline
CMD [ "uv", "run", "python", "src/project_1/pipeline.py" ]