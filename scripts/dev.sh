#!/usr/bin/env bash
set -euo pipefail

uv run uvicorn fast_api_starter.main:app \
  --app-dir src \
  --reload \
  --no-server-header
