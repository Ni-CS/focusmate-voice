#!/bin/bash
set -e

cd "$(dirname "$0")"

echo "🚀 Starting HAL 9000..."

echo "  → Starting backend containers..."
docker compose up -d

echo "  → Waiting for backend..."
until curl -s http://localhost:8000/ > /dev/null 2>&1; do
  sleep 2
done
echo "  ✓ Backend ready!"

echo "  → Launching HAL 9000 desktop app..."
cd electron && npx electron .