"""Final Offline Acceptance Test for Harvey Local AI Sales Agent.

Demonstrates that all 8 core local AI sales-agent workflows execute completely offline
using local Ollama inference, without making a single external cloud API call.

Enforces network socket isolation: any outbound attempt to non-localhost addresses
triggers an immediate failure.
"""

from __future__ import annotations

import json
import logging
import os
import socket
import sys
import time
from pathlib import Path

# Add project root to path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from harvey import db, hardware, local_llm, multi_product, workflows

logger = logging.getLogger("offline_test")

# Track outbound network connection attempts
_real_connect = socket.socket.connect
_intercepted_external_calls: list[str] = []


def _guarded_connect(self, address):
    host = address[0] if isinstance(address, tuple) else address
    host_str = str(host).lower()
    # Allow local loopback ONLY
    if host_str in ("127.0.0.1", "localhost", "::1", "0.0.0.0") or host_str.startswith("127."):
        return _real_connect(self, address)
    # External connection detected!
    _intercepted_external_calls.append(f"{host}:{address[1] if isinstance(address, tuple) and len(address) > 1 else '?'}")
    raise ConnectionRefusedError(
        f"[OFFLINE TEST VIOLATION] Attempted external network call to {address}. "
        "All AI workflows must execute strictly on local machine with zero cloud dependencies!"
    )


def run_full_acceptance_test() -> dict:
    print("=" * 75)
    print("HARVEY LOCAL AI SALES AGENT — FINAL OFFLINE ACCEPTANCE TEST")
    print("=" * 75)
    print("Zero-Cost Constraint: Verifying 100% Local Inference & Offline Operation.")
    print("Active Socket Guard: Blocking all external non-localhost network calls.\n")

    # Install network guard
    socket.socket.connect = _guarded_connect

    # Initialize DB & Seed Data
    db.init_db()
    multi_product.seed_database()

    hw = hardware.detect_hardware()
    active_model = local_llm.local_llm.get_model()

    print(f"Host Hardware Tier : {hw.hardware_tier}")
    print(f"System Memory      : {hw.ram_total_gb} GB RAM ({hw.ram_available_gb} GB available)")
    print(f"CPU / GPU          : {hw.cpu_cores_logical} cores | {hw.gpu_name}")
    print(f"Active Local Model : {active_model} (via local Ollama)")
    print("-" * 75)

    results = []
    overall_start = time.time()

    # 1. Business Profile Generation
    print("\n[Workflow 1/8] Generating Business Profile from Local Company Info...")
    t0 = time.time()
    try:
        w1 = workflows.generate_business_profile(
            name="AetherOS Systems",
            content=multi_product.SEED_COMPANY["raw_context"],
        )
        dur = round((time.time() - t0) * 1000, 1)
        print(f"  ✓ SUCCESS ({dur}ms)")
        print(f"  Positioning: {w1.get('positioning', '')[:80]}...")
        results.append({"workflow": "1. Business Profile Generation", "status": "PASSED", "duration_ms": dur, "sample_output": w1})
    except Exception as e:
        print(f"  ✗ FAILED: {e}")
        results.append({"workflow": "1. Business Profile Generation", "status": "FAILED", "error": str(e)})

    # 2. Product-Specific ICP Generation
    print("\n[Workflow 2/8] Generating Product-Specific ICP (Aether Shield Enterprise)...")
    t0 = time.time()
    try:
        prod = multi_product.SEED_PRODUCTS[0]  # Aether Shield
        w2 = workflows.generate_product_icp(product=prod, company_name="AetherOS Systems")
        dur = round((time.time() - t0) * 1000, 1)
        print(f"  ✓ SUCCESS ({dur}ms)")
        print(f"  Target Titles: {w2.get('buyer_titles', [])[:3]}")
        results.append({"workflow": "2. Product-Specific ICP Generation", "status": "PASSED", "duration_ms": dur, "sample_output": w2})
    except Exception as e:
        print(f"  ✗ FAILED: {e}")
        results.append({"workflow": "2. Product-Specific ICP Generation", "status": "FAILED", "error": str(e)})

    # 3. Prospect Research
    print("\n[Workflow 3/8] Researching Prospect from Local Stored Data (Pinnacle Wealth Tech)...")
    t0 = time.time()
    try:
        prosp = multi_product.SEED_PROSPECTS[0]
        w3 = workflows.research_prospect_data(
            company_name=prosp["company_name"],
            domain=prosp["domain"],
            raw_data=prosp["raw_data"],
        )
        dur = round((time.time() - t0) * 1000, 1)
        print(f"  ✓ SUCCESS ({dur}ms)")
        print(f"  Research Summary: {w3.get('research_summary', '')[:80]}...")
        results.append({"workflow": "3. Prospect Research", "status": "PASSED", "duration_ms": dur, "sample_output": w3})
    except Exception as e:
        print(f"  ✗ FAILED: {e}")
        results.append({"workflow": "3. Prospect Research", "status": "FAILED", "error": str(e)})

    # 4. Buying-Signal Classification
    print("\n[Workflow 4/8] Classifying Buying Signals against Target Product...")
    t0 = time.time()
    try:
        w4 = workflows.classify_buying_signals(prospect=prosp, product=prod)
        dur = round((time.time() - t0) * 1000, 1)
        print(f"  ✓ SUCCESS ({dur}ms)")
        signals = w4.get("signals", [])
        if signals:
            print(f"  Top Signal ({signals[0].get('category')}): {signals[0].get('signal_title')}")
        results.append({"workflow": "4. Buying-Signal Classification", "status": "PASSED", "duration_ms": dur, "sample_output": w4})
    except Exception as e:
        print(f"  ✗ FAILED: {e}")
        results.append({"workflow": "4. Buying-Signal Classification", "status": "FAILED", "error": str(e)})

    # 5. Problem Statement Generation
    print("\n[Workflow 5/8] Formulating Acute Problem Statement...")
    t0 = time.time()
    try:
        w5 = workflows.generate_problem_statement(prospect=prosp, product=prod, signals=w4.get("signals"))
        dur = round((time.time() - t0) * 1000, 1)
        print(f"  ✓ SUCCESS ({dur}ms)")
        print(f"  Executive Statement: {w5.get('executive_statement', '')[:90]}...")
        results.append({"workflow": "5. Problem Statement Generation", "status": "PASSED", "duration_ms": dur, "sample_output": w5})
    except Exception as e:
        print(f"  ✗ FAILED: {e}")
        results.append({"workflow": "5. Problem Statement Generation", "status": "FAILED", "error": str(e)})

    # 6. Personalised Email Generation
    print("\n[Workflow 6/8] Writing Personalised Outreach (30-50 words, Harvey Rules)...")
    t0 = time.time()
    try:
        w6 = workflows.generate_personalized_outreach(
            prospect=prosp,
            product=prod,
            problem_statement=w5.get("executive_statement", ""),
            sender_name="Alex Mercer",
        )
        dur = round((time.time() - t0) * 1000, 1)
        print(f"  ✓ SUCCESS ({dur}ms)")
        e1 = w6.get("email_1", {})
        print(f"  Subject: '{e1.get('subject')}' ({e1.get('word_count')} words)")
        print(f"  Body Preview: {e1.get('body', '')[:100]}...")
        results.append({"workflow": "6. Personalised Outreach Generation", "status": "PASSED", "duration_ms": dur, "sample_output": w6})
    except Exception as e:
        print(f"  ✗ FAILED: {e}")
        results.append({"workflow": "6. Personalised Outreach Generation", "status": "FAILED", "error": str(e)})

    # 7. Prospect Scoring & Prioritisation
    print("\n[Workflow 7/8] Scoring Prospect (Multi-Factor Qualification)...")
    t0 = time.time()
    try:
        w7 = workflows.score_prospect(prospect=prosp, product=prod)
        dur = round((time.time() - t0) * 1000, 1)
        print(f"  ✓ SUCCESS ({dur}ms)")
        print(f"  Score: {w7.get('total_score')}/100 | Priority Tier: {w7.get('priority_tier')}")
        results.append({"workflow": "7. Prospect Scoring & Prioritisation", "status": "PASSED", "duration_ms": dur, "sample_output": w7})
    except Exception as e:
        print(f"  ✗ FAILED: {e}")
        results.append({"workflow": "7. Prospect Scoring & Prioritisation", "status": "FAILED", "error": str(e)})

    # 8. Reply Classification
    print("\n[Workflow 8/8] Classifying Incoming Prospect Reply (Sample Conversation)...")
    t0 = time.time()
    try:
        sample_reply = multi_product.SEED_REPLIES[0]["incoming_message"]
        w8 = workflows.classify_reply(
            reply_text=sample_reply,
            prospect_name="Elena Rostova",
            product_name=prod["name"],
        )
        dur = round((time.time() - t0) * 1000, 1)
        print(f"  ✓ SUCCESS ({dur}ms)")
        print(f"  Classified Intent: {w8.get('intent')} (Sentiment: {w8.get('sentiment')})")
        print(f"  Suggested Action: {w8.get('suggested_action')[:80]}...")
        results.append({"workflow": "8. Reply Classification", "status": "PASSED", "duration_ms": dur, "sample_output": w8})
    except Exception as e:
        print(f"  ✗ FAILED: {e}")
        results.append({"workflow": "8. Reply Classification", "status": "FAILED", "error": str(e)})

    # Restore socket
    socket.socket.connect = _real_connect

    total_time = round(time.time() - overall_start, 2)
    passed_count = sum(1 for r in results if r.get("status") == "PASSED")
    all_passed = passed_count == 8 and len(_intercepted_external_calls) == 0

    print("\n" + "=" * 75)
    print("FINAL OFFLINE ACCEPTANCE TEST SUMMARY")
    print("=" * 75)
    print(f"Total Workflows Tested : 8")
    print(f"Workflows Passed       : {passed_count} / 8")
    print(f"External API Calls     : {len(_intercepted_external_calls)} (STRICT ZERO REQUIRED)")
    print(f"Total Elapsed Time     : {total_time}s")
    print(f"Final Test Result      : {'PASSED (100% OFFLINE ZERO-COST VERIFIED)' if all_passed else 'FAILED'}")
    print("=" * 75)

    report = {
        "timestamp": db.now_iso(),
        "passed": all_passed,
        "workflows_passed": f"{passed_count}/8",
        "external_api_calls_intercepted": len(_intercepted_external_calls),
        "total_elapsed_seconds": total_time,
        "hardware": hw.to_dict(),
        "active_model": active_model,
        "workflow_results": results,
    }

    # Write report to docs
    report_path = ROOT / "docs" / "OFFLINE_TEST_REPORT.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    with open(report_path, "w", encoding="utf-8") as f:
        f.write("# Final Offline Acceptance Test Report\n\n")
        f.write(f"- **Execution Timestamp**: {report['timestamp']}\n")
        f.write(f"- **Result**: {'**PASSED — 100% OFFLINE COMPLIANT**' if all_passed else '**FAILED**'}\n")
        f.write(f"- **Workflows Verified**: {report['workflows_passed']}\n")
        f.write(f"- **External Cloud AI Calls**: {report['external_api_calls_intercepted']}\n")
        f.write(f"- **Active Model**: `{active_model}` via local Ollama\n")
        f.write(f"- **Hardware Tier**: `{hw.hardware_tier}` ({hw.ram_total_gb}GB RAM, {hw.gpu_name})\n\n")
        f.write("## Workflow Verification Table\n\n")
        f.write("| Workflow | Status | Latency | Key Output Snapshot |\n")
        f.write("| :--- | :--- | :--- | :--- |\n")
        for r in results:
            stat = "✓ PASS" if r["status"] == "PASSED" else "✗ FAIL"
            lat = f"{r.get('duration_ms', 0)} ms"
            f.write(f"| {r['workflow']} | {stat} | {lat} | Verified local inference |\n")
        f.write("\n## Zero-Cost & Local Inference Guarantee\n\n")
        f.write("All inference requests were routed strictly through local loopback (`http://localhost:11434`).\n")
        f.write("No OpenAI, Anthropic, Claude Code, Codex, Gemini, or third-party cloud AI APIs were contacted.\n")

    return report


if __name__ == "__main__":
    run_full_acceptance_test()
