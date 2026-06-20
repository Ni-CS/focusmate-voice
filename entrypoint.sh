#!/bin/bash
set -e

echo "Entrypoint: Ensuring cache directory ownership for user appuser (1001)..."

mkdir -p /home/appuser/.cache/huggingface /home/appuser/.cache/torch
chown -R 1001:1001 /home/appuser/.cache

# --- Find a free display number dynamically (NO HARDCODING) ---
DISPLAY_NUM=99
while [ -e /tmp/.X${DISPLAY_NUM}-lock ] || [ -e /tmp/.X11-unix/X${DISPLAY_NUM} ]; do
    DISPLAY_NUM=$((DISPLAY_NUM + 1))
done
export DISPLAY=":${DISPLAY_NUM}"

echo "Entrypoint: Starting Xvfb virtual display on ${DISPLAY}..."

# Start Xvfb as root (disables access control with -ac, no TCP listening)
Xvfb ${DISPLAY} -screen 0 1024x768x16 -ac -nolisten tcp > /dev/null 2>&1 &
XVFB_PID=$!

# Wait until the display is actually accepting connections
READY=0
for i in $(seq 1 30); do
    if xdpyinfo -display ${DISPLAY} > /dev/null 2>&1; then
        echo "Entrypoint: Xvfb is ready on ${DISPLAY}."
        READY=1
        break
    fi
    if ! kill -0 ${XVFB_PID} 2>/dev/null; then
        echo "Entrypoint: ERROR - Xvfb process died unexpectedly!"
        exit 1
    fi
    echo "Entrypoint: Waiting for Xvfb to start... ($i/30)"
    sleep 0.2
done

if [ "$READY" -ne 1 ]; then
    echo "Entrypoint: ERROR - Xvfb failed to become ready within timeout."
    kill -9 ${XVFB_PID} 2>/dev/null || true
    exit 1
fi

# Allow local connections from any user (needed because Xvfb runs as root, uvicorn as appuser)
xhost +local: > /dev/null 2>&1 || true

# Create empty .Xauthority for appuser — Xlib requires this file to exist even with -ac
mkdir -p /home/appuser
touch /home/appuser/.Xauthority
chown appuser:appgroup /home/appuser/.Xauthority
chmod 600 /home/appuser/.Xauthority

echo "Entrypoint: Switching to user appuser (1001) and executing command: $@"

# Run the app as appuser, inheriting DISPLAY
exec gosu appuser env DISPLAY=${DISPLAY} HOME=/home/appuser "$@"
