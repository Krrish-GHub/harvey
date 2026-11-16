#!/usr/bin/env bash
# ==============================================================================
# Harvey Local AI Sales Agent Helper Script
# ==============================================================================

set -e

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" >/dev/null 2>&1 && pwd)"
cd "$DIR"

# Activate virtual environment if present
if [ -d ".venv" ]; then
    source .venv/bin/activate
fi

ACTION="${1:-start}"

case "$ACTION" in
    start)
        echo "Starting Harvey Local AI Sales Agent Dashboard..."
        python3 -m harvey start --host 0.0.0.0 --port 8000
        ;;
    test)
        echo "Running Final Offline Acceptance Test..."
        python3 scripts/offline_acceptance_test.py
        ;;
    hardware)
        echo "Detecting host hardware and model recommendations..."
        python3 -m harvey hardware
        ;;
    seed)
        echo "Seeding enterprise multi-product dataset..."
        python3 -m harvey seed
        ;;
    *)
        echo "Usage: ./run.sh [start|test|hardware|seed]"
        exit 1
        ;;
esac
