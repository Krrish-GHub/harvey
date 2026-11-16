# Harvey Local AI Sales Agent — Architecture Documentation

This document describes the technical architecture, data structures, multi-product orchestration, and local AI execution model of **Harvey Local AI Sales Agent**.

---

## 1. System Overview

Harvey is a fully local, multi-product AI sales agent for B2B technology companies. Unlike conventional sales platforms that rely on paid cloud inference APIs (OpenAI, Anthropic, Gemini) or third-party data broker subscriptions, Harvey runs 100% on the user's local silicon using open-weight models (Qwen3 / Qwen3.5) managed via Ollama, SQLite local persistence, and Scikit-Learn local vector representations.

```mermaid
flowchart TD
    subgraph Client["Frontend Presentation Layer"]
        UI["Harvey Web Dashboard (HTML5 / ES6 / CSS Grid)"]
        CLI["Harvey CLI (python3 -m harvey)"]
    end

    subgraph Backend["FastAPI Orchestration Layer"]
        API["FastAPI REST Endpoints (/api)"]
        Workflows["8 Core AI Sales Workflows Engine"]
        HWMgr["Hardware Awareness & Sizing Engine"]
        QueueMgr["Offline Task Queue & Failure Handler"]
        Embed["Semantic Vector Engine (TF-IDF / Cosine)"]
    end

    subgraph LocalStorage["Local Persistence Layer (Zero Cloud)"]
        SQLite["SQLite 3 Database (WAL Mode)"]
        Companies["companies"]
        Products["products"]
        Prospects["prospects"]
        Drafts["outreach_drafts"]
        Logs["inference_logs"]
    end

    subgraph LocalInference["Local Silicon Inference (Ollama)"]
        Ollama["Local Ollama Daemon (http://localhost:11434)"]
        Qwen["Qwen3:8b / Qwen3.5:4b GGUF Weights"]
        GPU["NVIDIA CUDA Acceleration (RTX 3050 6GB)"]
    end

    UI --> API
    CLI --> Workflows
    API --> Workflows
    Workflows --> HWMgr
    Workflows --> Embed
    Workflows --> Ollama
    Ollama --> Qwen
    Qwen --> GPU
    Workflows --> SQLite
    QueueMgr --> SQLite
    SQLite --> Companies
    SQLite --> Products
    SQLite --> Prospects
    SQLite --> Drafts
    SQLite --> Logs
```

---

## 2. Multi-Product Architecture

Conventional sales outreach platforms generate generic company-level messaging that fails when a company offers distinct products with different buyers, price points, and pain points.

Harvey introduces **Product-Specific Contextual Isolation**:

```mermaid
flowchart LR
    AetherOS["AetherOS Systems (Parent Portfolio)"]
    P1["Aether Shield Enterprise ($24k/yr)<br/>Target: CISO, VP Security"]
    P2["Aether Mock & Hub ($499/mo)<br/>Target: Lead Architect, QA Manager"]
    P3["Aether DocuGen ($199/mo)<br/>Target: DevRel, Technical Writer"]

    AetherOS --> P1
    AetherOS --> P2
    AetherOS --> P3

    P1 --> ICP1["Security Compliance ICP<br/>SOC2, PCI-DSS, Token Expiry"]
    P2 --> ICP2["Developer Velocity ICP<br/>Microservice Mocks, Staging Drifts"]
    P3 --> ICP3["Documentation ICP<br/>Outdated SDKs, Postman Collections"]
```

### Key Multi-Product Capabilities:
1. **Dynamic Semantic Routing**: When a prospect is loaded, Harvey's local embedding engine calculates cosine similarity across all product value propositions to identify the single best product fit.
2. **Product-Specific ICPs**: Each product maintains independent buyer personas, target titles, acute pain points, and disqualification criteria.
3. **Product-Specific Buying Signals**: Incoming signals (e.g. `SECURITY_AUDIT`, `HIRING_ENGINEERS`, `API_BREAKAGE`) are mapped to the corresponding product.
4. **Product-Specific Outreach Sequences**: Outreach emails reference product-specific value propositions, avoiding generic sales pitches.

---

## 3. The 8 Core Local AI Workflows

Every workflow executes strictly via local Ollama inference (`http://localhost:11434`) without external network access:

1. **`generate_business_profile`**: Extracts core competencies, value propositions, and positioning from locally stored company data.
2. **`generate_product_icp`**: Synthesizes target buyer titles, firmographics, triggers, and disqualifiers for a specific product.
3. **`research_prospect_data`**: Analyzes cached prospect intelligence (technographics, filings, job postings, tech stacks) to uncover strategic initiatives.
4. **`classify_buying_signals`**: Detects and categorizes buying triggers into structured categories (`SECURITY_AUDIT`, `HIRING_EXPANSION`, `CLOUD_MIGRATION`, `VENDOR_FATIGUE`).
5. **`generate_problem_statement`**: Crafts an acute, non-generic problem statement highlighting the economic cost of inaction.
6. **`generate_personalized_outreach`**: Generates high-converting 3-touch email sequences strictly obeying the **Harvey 35–55 Word Rule** (no fluff, crisp value proposition, singular low-friction CTA).
7. **`score_prospect`**: Computes a 100-point qualification score across 5 weighted dimensions (Industry Fit, Role Alignment, Signal Urgency, Company Size, Budget Probability), classifying prospects into P1 (Urgent), P2 (High), P3 (Medium), or P4 (Unqualified).
8. **`classify_reply`**: Analyzes incoming prospect responses, categorizing intent across 8 discrete classes (`INTERESTED`, `OBJECTION`, `QUESTION`, `WRONG_PERSON`, `TIMING_LATER`, `NOT_INTERESTED`, `UNSUBSCRIBE`, `COMPLIANCE_LEGAL`) and drafting contextual next actions.

---

## 4. Hardware Awareness & Zero-Cost Enforcement

- **Hardware Awareness**: Dynamically detects CPU cores, RAM, and GPU VRAM to select the optimal model size (`qwen3:8b` for workstations with $\ge$5GB VRAM, `qwen3.5:4b` for standard laptops).
- **Network Socket Guard**: Socket monkey-patching blocks any outbound network requests to non-localhost addresses, mathematically guaranteeing zero external cloud calls.
- **Offline Task Queue**: If Ollama is unavailable, tasks are queued into the SQLite `task_queue` table with status `PENDING` rather than failing or routing to a cloud service.
