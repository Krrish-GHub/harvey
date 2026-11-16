"""FastAPI Backend Server for Harvey Local Multi-Product AI Sales Agent.

Provides endpoints for:
- Hardware resource awareness & local model sizing.
- Multi-Product management & product-specific ICP generation.
- Prospect intelligence: research, signal classification, problem formulation, scoring.
- Personalized cold email sequence generation.
- Conversation & reply classification across 8 buyer intents.
- Local inference telemetry & offline task queue management.
- Offline acceptance test suite trigger.
"""

from __future__ import annotations

import json
import logging
import os
import uuid
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from harvey import db, hardware, local_llm, multi_product, workflows
from harvey.embeddings import embedding_engine

logger = logging.getLogger("harvey.api")

app = FastAPI(
    title="Harvey Local AI Sales Agent",
    description="Locally running, multi-product AI sales agent operating without cloud LLM dependencies.",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

WEB_DIR = Path(__file__).resolve().parent / "web"


# ==============================================================================
# Pydantic Request Models
# ==============================================================================
class BusinessProfileRequest(BaseModel):
    name: str
    content: str


class ProductCreateRequest(BaseModel):
    name: str
    slug: str
    category: str
    tier: str
    pricing_model: str
    description: str
    value_props: list[str] = []
    benefits: list[str] = []
    competitor_alternatives: list[str] = []


class ProspectCreateRequest(BaseModel):
    company_name: str
    domain: str
    industry: str
    employee_count: str = ""
    location: str = ""
    contact_name: str = ""
    contact_title: str = ""
    contact_email: str = ""
    matched_product_id: str | None = None
    raw_data: dict[str, Any] = {}


class ReplyClassifyRequest(BaseModel):
    reply_text: str
    prospect_name: str = "Prospect"
    product_name: str = "Our Solution"
    context: str = ""


# ==============================================================================
# Lifecycle & Health Endpoints
# ==============================================================================
@app.on_event("startup")
def startup_event():
    db.init_db()
    multi_product.seed_database()


@app.get("/api/health")
def get_health():
    is_avail = local_llm.local_llm.is_available()
    model = local_llm.local_llm.get_model()
    return {
        "status": "healthy",
        "zero_cost_compliance": True,
        "external_llm_calls_allowed": False,
        "ollama_available": is_avail,
        "ollama_url": local_llm.local_llm.base_url,
        "active_model": model,
        "offline_ready": is_avail,
    }


@app.get("/api/hardware")
def get_hardware():
    profile = hardware.detect_hardware(local_llm.local_llm.base_url)
    return profile.to_dict()


# ==============================================================================
# Company & Business Profile Endpoints
# ==============================================================================
@app.get("/api/company")
def get_company():
    comp = db.query("SELECT * FROM companies LIMIT 1", one=True)
    if not comp:
        raise HTTPException(status_code=404, detail="No company configured.")
    return comp


@app.post("/api/workflows/business-profile")
def run_business_profile(req: BusinessProfileRequest):
    try:
        profile = workflows.generate_business_profile(req.name, req.content)
        comp = db.query("SELECT id FROM companies WHERE name=? LIMIT 1", (req.name,), one=True)
        if comp:
            db.execute(
                "UPDATE companies SET industry=?, description=?, value_proposition=?, raw_context=?, updated_at=? WHERE id=?",
                (
                    profile.get("industry", ""),
                    profile.get("summary", ""),
                    profile.get("positioning", ""),
                    req.content,
                    db.now_iso(),
                    comp["id"],
                ),
            )
        return profile
    except local_llm.OllamaUnavailableError as e:
        task_id = local_llm.local_llm.queue_offline_task("business_profile", req.dict())
        return JSONResponse(
            status_code=503,
            content={"error": str(e), "task_queued": True, "task_id": task_id},
        )


# ==============================================================================
# Multi-Product Endpoints
# ==============================================================================
@app.get("/api/products")
def list_products():
    return multi_product.get_all_products()


@app.get("/api/products/{product_id}")
def get_product(product_id: str):
    p = db.query("SELECT * FROM products WHERE id=?", (product_id,), one=True)
    if not p:
        raise HTTPException(status_code=404, detail="Product not found.")
    for k in ("value_props", "benefits", "competitor_alternatives", "target_icp", "buying_signals", "problem_templates", "email_templates"):
        if p.get(k):
            try:
                p[k] = json.loads(p[k])
            except Exception:
                pass
    return p


@app.post("/api/products/{product_id}/generate-icp")
def generate_product_icp_endpoint(product_id: str):
    p = get_product(product_id)
    comp = get_company()
    try:
        icp = workflows.generate_product_icp(p, company_name=comp.get("name", "AetherOS"))
        db.execute(
            "UPDATE products SET target_icp=?, updated_at=? WHERE id=?",
            (json.dumps(icp), db.now_iso(), product_id),
        )
        p["target_icp"] = icp
        return p
    except local_llm.OllamaUnavailableError as e:
        task_id = local_llm.local_llm.queue_offline_task("generate_icp", {"product_id": product_id})
        return JSONResponse(status_code=503, content={"error": str(e), "task_queued": True, "task_id": task_id})


# ==============================================================================
# Prospect Intelligence Endpoints
# ==============================================================================
@app.get("/api/prospects")
def list_prospects(product_id: str | None = None):
    return multi_product.get_all_prospects(product_id)


@app.post("/api/prospects")
def create_prospect(req: ProspectCreateRequest):
    comp = get_company()
    pid = str(uuid.uuid4())
    db.execute(
        "INSERT INTO prospects (id, company_id, matched_product_id, company_name, domain, industry, employee_count, location, contact_name, contact_title, contact_email, raw_data, created_at, updated_at) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        (
            pid,
            comp["id"],
            req.matched_product_id,
            req.company_name,
            req.domain,
            req.industry,
            req.employee_count,
            req.location,
            req.contact_name,
            req.contact_title,
            req.contact_email,
            json.dumps(req.raw_data),
            db.now_iso(),
            db.now_iso(),
        ),
    )
    return {"id": pid, "status": "created"}


@app.post("/api/prospects/{prospect_id}/research")
def research_prospect_endpoint(prospect_id: str):
    prosp = db.query("SELECT * FROM prospects WHERE id=?", (prospect_id,), one=True)
    if not prosp:
        raise HTTPException(status_code=404, detail="Prospect not found.")
    raw_data = json.loads(prosp["raw_data"]) if prosp.get("raw_data") else {}

    try:
        research = workflows.research_prospect_data(prosp["company_name"], prosp["domain"], raw_data)
        raw_data["research_insights"] = research
        db.execute(
            "UPDATE prospects SET raw_data=?, status='researched', updated_at=? WHERE id=?",
            (json.dumps(raw_data), db.now_iso(), prospect_id),
        )
        return research
    except local_llm.OllamaUnavailableError as e:
        task_id = local_llm.local_llm.queue_offline_task("prospect_research", {"prospect_id": prospect_id})
        return JSONResponse(status_code=503, content={"error": str(e), "task_queued": True, "task_id": task_id})


@app.post("/api/prospects/{prospect_id}/classify-signals")
def classify_signals_endpoint(prospect_id: str):
    prosp = db.query("SELECT * FROM prospects WHERE id=?", (prospect_id,), one=True)
    if not prosp:
        raise HTTPException(status_code=404, detail="Prospect not found.")
    prod_id = prosp.get("matched_product_id") or "prod-aether-shield"
    prod = get_product(prod_id)

    try:
        prosp_dict = dict(prosp)
        if prosp_dict.get("raw_data"):
            prosp_dict["raw_data"] = json.loads(prosp_dict["raw_data"])
        signals_data = workflows.classify_buying_signals(prosp_dict, prod)
        signals = signals_data.get("signals", [])
        db.execute(
            "UPDATE prospects SET buying_signals=?, updated_at=? WHERE id=?",
            (json.dumps(signals), db.now_iso(), prospect_id),
        )
        return signals_data
    except local_llm.OllamaUnavailableError as e:
        task_id = local_llm.local_llm.queue_offline_task("classify_signals", {"prospect_id": prospect_id})
        return JSONResponse(status_code=503, content={"error": str(e), "task_queued": True, "task_id": task_id})


@app.post("/api/prospects/{prospect_id}/generate-problem")
def generate_problem_endpoint(prospect_id: str):
    prosp = db.query("SELECT * FROM prospects WHERE id=?", (prospect_id,), one=True)
    if not prosp:
        raise HTTPException(status_code=404, detail="Prospect not found.")
    prod_id = prosp.get("matched_product_id") or "prod-aether-shield"
    prod = get_product(prod_id)

    try:
        prosp_dict = dict(prosp)
        if prosp_dict.get("buying_signals"):
            prosp_dict["buying_signals"] = json.loads(prosp_dict["buying_signals"])
        problem_data = workflows.generate_problem_statement(prosp_dict, prod)
        exec_stmt = problem_data.get("executive_statement") or problem_data.get("core_problem", "")
        db.execute(
            "UPDATE prospects SET problem_statement=?, updated_at=? WHERE id=?",
            (exec_stmt, db.now_iso(), prospect_id),
        )
        return problem_data
    except local_llm.OllamaUnavailableError as e:
        task_id = local_llm.local_llm.queue_offline_task("generate_problem", {"prospect_id": prospect_id})
        return JSONResponse(status_code=503, content={"error": str(e), "task_queued": True, "task_id": task_id})


@app.post("/api/prospects/{prospect_id}/score")
def score_prospect_endpoint(prospect_id: str):
    prosp = db.query("SELECT * FROM prospects WHERE id=?", (prospect_id,), one=True)
    if not prosp:
        raise HTTPException(status_code=404, detail="Prospect not found.")
    prod_id = prosp.get("matched_product_id") or "prod-aether-shield"
    prod = get_product(prod_id)

    try:
        prosp_dict = dict(prosp)
        if prosp_dict.get("buying_signals"):
            prosp_dict["buying_signals"] = json.loads(prosp_dict["buying_signals"])
        score_data = workflows.score_prospect(prosp_dict, prod)

        total_score = float(score_data.get("total_score", 50))
        tier = score_data.get("priority_tier", "P3_NURTURE")

        db.execute(
            "UPDATE prospects SET score=?, score_breakdown=?, priority_tier=?, status='scored', updated_at=? WHERE id=?",
            (total_score, json.dumps(score_data), tier, db.now_iso(), prospect_id),
        )
        return score_data
    except local_llm.OllamaUnavailableError as e:
        task_id = local_llm.local_llm.queue_offline_task("score_prospect", {"prospect_id": prospect_id})
        return JSONResponse(status_code=503, content={"error": str(e), "task_queued": True, "task_id": task_id})


@app.post("/api/prospects/{prospect_id}/generate-outreach")
def generate_outreach_endpoint(prospect_id: str):
    prosp = db.query("SELECT * FROM prospects WHERE id=?", (prospect_id,), one=True)
    if not prosp:
        raise HTTPException(status_code=404, detail="Prospect not found.")
    prod_id = prosp.get("matched_product_id") or "prod-aether-shield"
    prod = get_product(prod_id)

    try:
        prosp_dict = dict(prosp)
        if prosp_dict.get("buying_signals"):
            prosp_dict["buying_signals"] = json.loads(prosp_dict["buying_signals"])

        outreach = workflows.generate_personalized_outreach(prosp_dict, prod)
        e1 = outreach.get("email_1", {})
        draft_id = str(uuid.uuid4())
        db.execute(
            "INSERT INTO outreach_drafts (id, prospect_id, product_id, sequence_step, subject, body, offer_made, word_count, status, created_at) "
            "VALUES (?, ?, ?, 1, ?, ?, ?, ?, 'draft', ?)",
            (
                draft_id,
                prospect_id,
                prod_id,
                e1.get("subject", "quick note"),
                e1.get("body", ""),
                e1.get("offer_used", ""),
                e1.get("word_count", len(e1.get("body", "").split())),
                db.now_iso(),
            ),
        )
        db.execute("UPDATE prospects SET status='drafted', updated_at=? WHERE id=?", (db.now_iso(), prospect_id))
        return outreach
    except local_llm.OllamaUnavailableError as e:
        task_id = local_llm.local_llm.queue_offline_task("generate_outreach", {"prospect_id": prospect_id})
        return JSONResponse(status_code=503, content={"error": str(e), "task_queued": True, "task_id": task_id})


@app.post("/api/prospects/{prospect_id}/match-product")
def match_product_endpoint(prospect_id: str):
    prosp = db.query("SELECT * FROM prospects WHERE id=?", (prospect_id,), one=True)
    if not prosp:
        raise HTTPException(status_code=404, detail="Prospect not found.")
    products = multi_product.get_all_products()

    prosp_summary = f"{prosp['company_name']} {prosp.get('industry', '')} {prosp.get('contact_title', '')} {prosp.get('raw_data', '')}"
    best_prod, sim = embedding_engine.match_best_product(prosp_summary, products)
    if best_prod:
        db.execute(
            "UPDATE prospects SET matched_product_id=?, updated_at=? WHERE id=?",
            (best_prod["id"], db.now_iso(), prospect_id),
        )
        return {
            "matched_product": best_prod["name"],
            "matched_product_id": best_prod["id"],
            "semantic_similarity": sim,
        }
    return {"matched_product": None, "semantic_similarity": 0.0}


# ==============================================================================
# Outreach Drafts Endpoints
# ==============================================================================
@app.get("/api/outreach")
def list_outreach_drafts():
    sql = (
        "SELECT o.*, p.company_name, p.contact_name, p.contact_email, prod.name as product_name "
        "FROM outreach_drafts o "
        "JOIN prospects p ON p.id = o.prospect_id "
        "JOIN products prod ON prod.id = o.product_id "
        "ORDER BY o.created_at DESC"
    )
    return db.query(sql)


@app.patch("/api/outreach/{draft_id}/status")
def update_draft_status(draft_id: str, status: str):
    if status not in ("draft", "approved", "sent", "rejected"):
        raise HTTPException(status_code=400, detail="Invalid status.")
    db.execute("UPDATE outreach_drafts SET status=? WHERE id=?", (status, draft_id))
    return {"id": draft_id, "status": status}


# ==============================================================================
# Conversations & Reply Classification Endpoints
# ==============================================================================
@app.get("/api/conversations")
def list_conversations():
    return db.query("SELECT * FROM conversations ORDER BY created_at DESC")


@app.post("/api/conversations/classify")
def classify_reply_endpoint(req: ReplyClassifyRequest):
    try:
        res = workflows.classify_reply(
            reply_text=req.reply_text,
            prospect_name=req.prospect_name,
            product_name=req.product_name,
            context=req.context,
        )
        cid = str(uuid.uuid4())
        db.execute(
            "INSERT INTO conversations (id, contact_name, incoming_message, classified_intent, sentiment, extracted_objection, suggested_action, draft_reply, status, created_at) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'classified', ?)",
            (
                cid,
                req.prospect_name,
                req.reply_text,
                res.get("intent"),
                res.get("sentiment"),
                res.get("extracted_objection"),
                res.get("suggested_action"),
                res.get("draft_reply"),
                db.now_iso(),
            ),
        )
        res["id"] = cid
        return res
    except local_llm.OllamaUnavailableError as e:
        task_id = local_llm.local_llm.queue_offline_task("classify_reply", req.dict())
        return JSONResponse(status_code=503, content={"error": str(e), "task_queued": True, "task_id": task_id})


# ==============================================================================
# Inference Logs & Offline Queue Endpoints
# ==============================================================================
@app.get("/api/logs/inference")
def list_inference_logs(limit: int = 50):
    return db.query("SELECT * FROM inference_logs ORDER BY created_at DESC LIMIT ?", (limit,))


@app.get("/api/queue")
def list_queued_tasks():
    return db.query("SELECT * FROM task_queue ORDER BY created_at DESC LIMIT 50")


@app.post("/api/queue/process")
def process_offline_queue():
    tasks = db.query("SELECT * FROM task_queue WHERE status='queued' ORDER BY created_at ASC")
    if not tasks:
        return {"processed": 0, "message": "No pending tasks in queue."}

    if not local_llm.local_llm.is_available():
        raise HTTPException(
            status_code=503,
            detail="Cannot process queue: Local Ollama server is still offline. Please start Ollama.",
        )

    processed_count = 0
    for t in tasks:
        tid = t["id"]
        ttype = t["task_type"]
        payload = json.loads(t["payload"])
        try:
            db.execute("UPDATE task_queue SET status='processing' WHERE id=?", (tid,))
            if ttype == "generate_icp":
                generate_product_icp_endpoint(payload["product_id"])
            elif ttype == "prospect_research":
                research_prospect_endpoint(payload["prospect_id"])
            elif ttype == "classify_signals":
                classify_signals_endpoint(payload["prospect_id"])
            elif ttype == "generate_problem":
                generate_problem_endpoint(payload["prospect_id"])
            elif ttype == "score_prospect":
                score_prospect_endpoint(payload["prospect_id"])
            elif ttype == "generate_outreach":
                generate_outreach_endpoint(payload["prospect_id"])
            elif ttype == "classify_reply":
                workflows.classify_reply(
                    reply_text=payload["reply_text"],
                    prospect_name=payload.get("prospect_name", "Prospect"),
                    product_name=payload.get("product_name", "Our Solution"),
                )
            db.execute("UPDATE task_queue SET status='completed', completed_at=? WHERE id=?", (db.now_iso(), tid))
            processed_count += 1
        except Exception as exc:
            db.execute("UPDATE task_queue SET status='failed', error_message=? WHERE id=?", (str(exc), tid))

    return {"processed": processed_count, "total_attempted": len(tasks)}


# ==============================================================================
# Offline Acceptance Test Runner Endpoint
# ==============================================================================
@app.post("/api/tests/run-offline-test")
def run_offline_test_endpoint():
    """Runs the 8 core local workflows and asserts zero external cloud API dependencies."""
    from scripts.offline_acceptance_test import run_full_acceptance_test
    result = run_full_acceptance_test()
    return result


# ==============================================================================
# Static Web Dashboard Frontend Mount
# ==============================================================================
@app.get("/")
def serve_index():
    index_file = WEB_DIR / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return {"message": "Harvey Local AI Sales Agent API is running. Dashboard HTML file is building."}


if WEB_DIR.exists():
    app.mount("/static", StaticFiles(directory=WEB_DIR), name="static")
