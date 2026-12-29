# Single command surface for humans, hooks and CI.

default:
    @just --list

# Install the environment
sync:
    uv sync --all-groups

# Run the test suite
test *args:
    uv run pytest {{args}}

# Lint and format check
lint:
    uv run ruff check .
    uv run ruff format --check .

# Type check
typecheck:
    uv run ty check src tests

# Everything the Git hooks run: lint, typecheck and test
check: lint typecheck test

# Install the Git hooks
hooks:
    prek install --prepare-hooks

# Format and auto-fix
fmt:
    uv run ruff format .
    uv run ruff check --fix .

# Build the example bookmarks file
build:
    uv run bmac build examples/bookmarks.yaml -o dist/bookmarks.html

# Serve the docs locally with live reload
docs:
    uv run --group docs zensical serve

# Build the docs, failing on any warning (missing snippets included)
docs-build:
    uv run --group docs zensical build --strict
