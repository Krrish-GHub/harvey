"""Command-Line Interface for Harvey Local Multi-Product AI Sales Agent.

Usage:
    python -m harvey start          # Launch local server & dashboard on http://localhost:8000
    python -m harvey test           # Run 8-workflow offline acceptance test
    python -m harvey hardware       # Detect host hardware & recommended local model
    python -m harvey seed           # Seed SQLite database with multi-product catalog
"""

from __future__ import annotations

import argparse
import json
import sys


def cmd_start(args):
    import uvicorn
    from harvey import db, multi_product
    db.init_db()
    multi_product.seed_database()
    print("\n" + "=" * 65)
    print("HARVEY LOCAL MULTI-PRODUCT AI SALES AGENT")
    print("=" * 65)
    print("Zero-Cost Constraint : Active (100% Local Inference via Ollama)")
    print(f"Host URL             : http://{args.host}:{args.port}")
    print("=" * 65 + "\n")
    uvicorn.run("harvey.api:app", host=args.host, port=args.port, reload=args.reload)


def cmd_test(args):
    from scripts.offline_acceptance_test import run_full_acceptance_test
    run_full_acceptance_test()


def cmd_hardware(args):
    from harvey import hardware
    hw = hardware.detect_hardware()
    print(json.dumps(hw.to_dict(), indent=2))


def cmd_seed(args):
    from harvey import db, multi_product
    db.init_db()
    multi_product.seed_database()
    print("Database initialized and seeded successfully at:", db.DB_PATH)


def main():
    parser = argparse.ArgumentParser(
        prog="harvey",
        description="Harvey: Local Multi-Product AI Sales Agent operating with zero external LLM API costs.",
    )
    subparsers = parser.add_subparsers(dest="command")

    # start
    p_start = subparsers.add_parser("start", aliases=["run"], help="Start the local server and web dashboard")
    p_start.add_argument("--host", default="0.0.0.0", help="Host interface to bind to (default: 0.0.0.0)")
    p_start.add_argument("--port", type=int, default=8000, help="Port to listen on (default: 8000)")
    p_start.add_argument("--reload", action="store_true", help="Enable auto-reload on code change")

    # test
    subparsers.add_parser("test", aliases=["offline-test"], help="Execute the final offline acceptance test")

    # hardware
    subparsers.add_parser("hardware", help="Inspect system hardware and recommended model")

    # seed
    subparsers.add_parser("seed", help="Initialize and seed local database")

    args = parser.parse_args()
    if not args.command:
        # Default action when no subcommand is given: start the dashboard
        class DefaultArgs:
            host = "0.0.0.0"
            port = 8000
            reload = False
        cmd_start(DefaultArgs())
        return

    if args.command in ("start", "run"):
        cmd_start(args)
    elif args.command in ("test", "offline-test"):
        cmd_test(args)
    elif args.command == "hardware":
        cmd_hardware(args)
    elif args.command == "seed":
        cmd_seed(args)


if __name__ == "__main__":
    main()
